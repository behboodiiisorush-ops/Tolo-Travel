"""Sound of «صدای طبقه‌ی بالا»: only real ElevenLabs effects (el/fx_*.mp3), each on its beat (events.json from
scene.py), ducked about 13 dB under every line; then, when the user's recording is cut (voice/lines/<key>.f32 +
voice/placed.json from voice_fit.py), the voiced mix with speech >= 10 dB over the effects.
    out/up_story_sfx.wav     story timeline + card (effects only)
    out/up_story_voice.wav   the same + the user's voices (when voice/placed.json exists)
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import END, KEY_OF  # noqa: E402

EL, OUT, V = os.path.join(HERE, "el"), os.path.join(HERE, "out"), os.path.join(HERE, "voice")
SR = 48000
CARD, BLACK = 5.0, 1.0
EV = json.load(open(os.path.join(HERE, "events.json")))


def at(k, i=0):
    return KEY_OF[k][i]


def load(name, trim=True):
    cmd = ["ffmpeg", "-v", "error", "-i", os.path.join(EL, name + ".mp3")]
    if trim:
        cmd += ["-af", "silenceremove=start_periods=1:start_threshold=-45dB"]
    x = np.frombuffer(subprocess.run(cmd + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True,
                                     check=True).stdout, np.float32).copy()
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
    i = max(0, int(t * SR))
    j = min(buf.shape[0], i + len(x))
    if j > i:
        buf[i:j, 0] += x[:j - i] * (1 - max(0, pan))
        buf[i:j, 1] += x[:j - i] * (1 + min(0, pan))


def effects(b):
    e = EV
    st = END + CARD
    # night 1 + night 3: the bedroom
    put(b, load("room_night", False), 0.0, 0.45, length=e["cut1"], fade=0.3, fade_in=0.5, loop=True)
    for th in e["thumps"]:
        put(b, load("thump"), th - 0.02, 1.1)
    put(b, load("phone_pick"), e["phone"] + 0.1, 0.8, pan=0.3)
    put(b, load("pillow"), e["pillow"] - 0.5, 1.0)
    put(b, load("blanket_up"), e["up"] - 0.4, 1.0)
    put(b, load("steps_room"), e["up"] + 0.7, 0.8)
    put(b, load("bedroom_door"), e["cut1"] - 1.3, 0.9)
    # the stairwell
    put(b, load("stair_amb", False), e["cut1"], 0.6, length=e["aside"] + 1.4 - e["cut1"], fade=0.8, fade_in=0.3,
        loop=True)
    put(b, load("stair_steps"), e["cut1"] + 0.4, 0.8, length=e["top"] - e["cut1"] - 0.3, fade=0.3)
    put(b, load("light_off"), e["loff"], 1.0)
    put(b, load("light_on"), e["lon"] - 0.12, 1.0, pan=-0.3)
    put(b, load("knock"), e["knock"], 1.2)
    put(b, load("steps_behind_door"), e["open"] - 2.7, 0.7)
    put(b, load("front_door_open"), e["open"], 0.9)
    # the living room
    put(b, load("living_amb", False), e["open"], 0.45, length=e["cut2"] - e["open"], fade=0.6, fade_in=0.6, loop=True)
    put(b, load("sting"), e["aside"] + 0.9, 0.8)
    put(b, load("rip"), e["rip"] - 0.03, 1.5)
    put(b, load("sofa_lift"), e["lift"] + 0.4, 0.9)
    put(b, load("walker_step"), e["step"] + 0.1, 0.9)
    put(b, load("walker_step"), e["step"] + 2.0, 0.9)
    piano = load("hope_piano", False)
    put(b, piano, at("n6") - 1.2, 0.45, length=30.0, fade=1.5, fade_in=2.5)
    put(b, piano, e["cut2"] + 2.0, 0.4, length=st - e["cut2"] - 2.0, fade=1.5, fade_in=3.0)
    # the next night: back in bed
    put(b, load("room_night", False), e["cut2"], 0.45, length=st - e["cut2"], fade=1.5, fade_in=0.3, loop=True)
    put(b, load("hit"), END - 0.3, 0.6)                     # the card


def duck(fx, wins):
    env = np.ones(fx.shape[0], np.float32)
    for a, b in wins:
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


def main():
    os.makedirs(OUT, exist_ok=True)
    s = np.zeros((int((END + CARD + BLACK) * SR), 2), np.float32)
    effects(s)
    i = int((END + CARD) * SR)
    s[i:] *= np.linspace(1.0, 0.0, len(s) - i)[:, None]
    pl = os.path.join(V, "placed.json")
    wins = list(json.load(open(pl)).values()) if os.path.exists(pl) else [v for v in KEY_OF.values()]
    s = duck(s, wins)
    write(os.path.join(OUT, "up_story_sfx.wav"), s.copy())
    if os.path.exists(pl):
        v = np.zeros_like(s)
        for k, (st, en) in json.load(open(pl)).items():
            x = np.fromfile(os.path.join(V, "lines", f"{k}.f32"), np.float32)
            j = min(len(v), int(st * SR) + len(x))
            v[int(st * SR):j] += x[:j - int(st * SR), None]
        on = np.abs(v[:, 0]) > 1e-3
        v *= np.sqrt(np.mean(s[on] ** 2)) * 4.0 / (np.sqrt(np.mean(v[on] ** 2)) + 1e-9)
        env = np.ones(len(s), np.float32)
        c = int(0.25 * SR)
        for st, en in json.load(open(pl)).values():
            i, j = int(st * SR), int(en * SR)
            g0 = np.sqrt(np.mean(v[i:j] ** 2))
            for a in range(max(0, i - int(0.2 * SR)), j + int(0.2 * SR), c):
                g = min(1.0, g0 / (np.sqrt(np.mean(s[a:a + c] ** 2)) * 4.5 + 1e-9))
                env[a:a + c] = np.minimum(env[a:a + c], g)
        env = np.convolve(env, np.ones(4800) / 4800, mode="same")
        fx = s * env[:, None]
        for k, (st, en) in json.load(open(pl)).items():
            i, j = int(st * SR), int(en * SR)
            print(f"{k}: {10 * np.log10(np.mean(v[i:j] ** 2) / (np.mean(fx[i:j] ** 2) + 1e-12)):5.1f} dB")
        write(os.path.join(OUT, "up_story_voice.wav"), fx + v)


if __name__ == "__main__":
    main()
