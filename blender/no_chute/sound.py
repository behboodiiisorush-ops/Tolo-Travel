"""Sound of «بدون چتر»: only real ElevenLabs sound effects (el/*.mp3), each placed on its moment.
Effects are ducked ~13 dB under every line so the user's voices sit clearly on top.
    out/nochute_story_sfx.wav   story timeline (0 = first story frame) + question card
    out/nochute_sfx.wav         delivered timeline: 1 s cover hit + 3 s hook + story + card
    out/nochute_voice.wav       the same with the user's voices (voice/placed.json from voice.py), if present
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, END  # noqa: E402
from post import HOOK, CARD, BLACK  # noqa: E402

EL, OUT = os.path.join(HERE, "el"), os.path.join(HERE, "out")
SR = 48000
TAIL = CARD + BLACK
DOOR_OPEN, PUSH, EXIT = 18.4, 30.7, 31.0


def load(name, trim=True):
    cmd = ["ffmpeg", "-v", "error", "-i", os.path.join(EL, name + ".mp3")]
    if trim:
        cmd += ["-af", "silenceremove=start_periods=1:start_threshold=-45dB"]
    raw = subprocess.run(cmd + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True,
                         check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    loud = np.abs(x) > 1e-4
    return x / max(1e-6, np.sqrt(np.mean(x[loud] ** 2))) * 0.1 if loud.any() else x


def put(buf, x, t, gain=1.0, pan=0.0, length=None, fade=0.05, fade_in=None, loop=False):
    if loop and length:
        x = np.tile(x, int(np.ceil(length * SR / len(x))) + 1)
    if length is not None:
        x = x[:int(length * SR)]
    x = x * gain
    nf = min(len(x) // 2, int(fade * SR))
    ni = min(len(x) // 2, int((fade_in if fade_in is not None else fade) * SR))
    if ni:
        x[:ni] *= np.linspace(0, 1, ni)
    if nf:
        x[-nf:] *= np.linspace(1, 0, nf)
    i = int(t * SR)
    j = min(buf.shape[0], i + len(x))
    if j > i:
        buf[i:j, 0] += x[:j - i] * (1 - max(0, pan))
        buf[i:j, 1] += x[:j - i] * (1 + min(0, pan))


def effects(b):
    # the cabin in flight
    put(b, load("cabin_1", trim=False), 0.0, 0.55, length=DOOR_OPEN + 1.0, fade=1.0, fade_in=0.3, loop=True)
    put(b, load("ding_1"), 7.0 - 1.4, 0.8)                         # the pilot keys the intercom
    put(b, load("pack_1"), 12.6, 1.0)                              # the bodyguard hands over the parachute
    put(b, load("steps_1"), 16.9, 0.9, length=2.4, fade=0.4)       # Kian gets up, goes to the door
    # the door opens: the wind roars in and stays
    put(b, load("door_1"), DOOR_OPEN - 0.1, 1.2)
    put(b, load("wind_1", trim=False), DOOR_OPEN + 0.6, 0.75, length=EXIT - DOOR_OPEN, fade=0.2, fade_in=1.2,
        loop=True)
    put(b, load("steps_1"), 21.0, 0.8, length=2.4, fade=0.4)       # Arin walks to the door
    put(b, load("heart_1", trim=False), 26.0, 0.55, length=PUSH - 26.0, fade=0.1, fade_in=1.5, loop=True)
    put(b, load("riser_1", trim=False), PUSH - 4.6, 0.6, length=4.6, fade=0.05, fade_in=1.0)
    put(b, load("push_1"), PUSH - 0.05, 1.3)
    put(b, load("fall_1"), EXIT - 0.1, 1.3, length=END - EXIT + 0.4, fade=0.3)
    put(b, load("hit_1"), END - 0.05, 1.1, fade=0.6)


def duck(fx, win):
    env = np.ones(fx.shape[0], np.float32)
    for a, b in win:
        env[max(0, int((a - 0.15) * SR)):int((b + 0.15) * SR)] = 0.22          # about -13 dB
    env = np.convolve(env, np.ones(2400) / 2400, mode="same")
    return fx * env[:, None]


def write(path, buf, peak=0.89):
    buf = buf / max(1e-9, np.abs(buf).max()) * peak
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype("<i2").tobytes())
    print(path)


def deliver(s):
    """cover (1 s) + hook copy + story"""
    head = np.zeros((SR, 2), np.float32)
    put(head, load("hit_2"), 0.0, 1.5, fade=0.2)
    hook = s[int(HOOK[0] * SR):int(HOOK[1] * SR)].copy()
    n = int(0.08 * SR)
    hook[-n:] *= np.linspace(1, 0, n)[:, None]
    return np.concatenate([head, hook, s])


def main():
    os.makedirs(OUT, exist_ok=True)
    s = np.zeros((int((END + TAIL) * SR), 2), np.float32)
    effects(s)
    i = int(END * SR)
    s[i:] *= np.linspace(1.0, 0.0, len(s) - i)[:, None] ** 0.5      # the card: everything dies away to black
    s = duck(s, [(a, b) for a, b, *_ in LINES])
    write(os.path.join(OUT, "nochute_story_sfx.wav"), s.copy())
    write(os.path.join(OUT, "nochute_sfx.wav"), deliver(s))
    pl = os.path.join(HERE, "voice", "placed.json")
    if os.path.exists(pl):
        v = np.zeros_like(s)
        for n, (st, en) in json.load(open(pl)).items():
            x = np.fromfile(os.path.join(HERE, "voice", "lines", f"l{int(n):02d}.f32"), np.float32)
            j = min(len(v), int(st * SR) + len(x))
            v[int(st * SR):j] += x[:j - int(st * SR), None]
        on = np.abs(v[:, 0]) > 1e-3
        v *= np.sqrt(np.mean(s[on] ** 2)) * 4.0 / (np.sqrt(np.mean(v[on] ** 2)) + 1e-9)
        # extra ducking where an effect is still loud: effects stay >= 13 dB under each line (0.25 s chunks)
        env = np.ones(len(s), np.float32)
        c = int(0.25 * SR)
        for st, en in json.load(open(pl)).values():
            i, j = int(st * SR), int(en * SR)
            g0 = np.sqrt(np.mean(v[i:j] ** 2))
            for a in range(max(0, i - int(0.2 * SR)), j + int(0.2 * SR), c):
                g = min(1.0, g0 / (np.sqrt(np.mean(s[a:a + c] ** 2)) * 4.5 + 1e-9))
                env[a:a + c] = np.minimum(env[a:a + c], g)
        env = np.convolve(env, np.ones(4800) / 4800, mode="same")
        write(os.path.join(OUT, "nochute_voice.wav"), deliver(s * env[:, None] + v))


if __name__ == "__main__":
    main()
