"""Sound of «بختک»: every effect is a real ElevenLabs sound effect (el/*.mp3), placed on its frame.
    out/bk_sfx.wav     effects only
    out/bk_voice.wav   voices + effects (voices: the user's recordings in el_user/ when present, else the
                         temporary ElevenLabs takes in el/), effects ducked ~13 dB under every line.
"""
import os, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, END  # noqa: E402
EL, USER, OUT = os.path.join(HERE, "el"), os.path.join(HERE, "el_user"), os.path.join(HERE, "out")
SR = 48000
TOTAL = END + 5.0
VOICE = ["mom1", "moh1", "mom2", "moh2", "moh3", "moh4", "bak1", "mom3", "moh5", "momfar"]   # LINES order


def load(path, af=None):
    flt = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
    if af:
        flt += "," + af
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", flt, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def fx(name, af=None):
    return load(os.path.join(EL, name + ".mp3"), af)


def put(buf, x, t, gain=1.0, pan=0.0, length=None, fade=0.05, loop=False):
    if loop and length:
        x = np.tile(x, int(np.ceil(length * SR / len(x))) + 1)
    if length is not None:
        x = x[:int(length * SR)]
    x = x * gain
    nf = min(len(x) // 2, int(fade * SR))
    if nf:
        x[:nf] *= np.linspace(0, 1, nf); x[-nf:] *= np.linspace(1, 0, nf)
    i = int(t * SR); j = min(buf.shape[0], i + len(x))
    if j <= i:
        return
    buf[i:j, 0] += x[:j - i] * (1 - max(0, pan))
    buf[i:j, 1] += x[:j - i] * (1 + min(0, pan))


def effects(buf):
    put(buf, fx("room"), 0.0, 0.3, length=67.6, fade=0.8, loop=True)
    # A  mom at the door, the light, she goes; he lies back laughing
    put(buf, fx("switch"), 11.3, 0.9)
    put(buf, fx("steps"), 11.9, 0.55)
    put(buf, fx("blanket"), 12.5, 0.6)
    put(buf, fx("bed_lie"), 12.7, 0.5)
    # B  03:00, he can't move, the thing in the corner
    put(buf, fx("tick"), 16.8, 0.25, length=26.8, fade=0.5, loop=True)
    put(buf, fx("drone"), 19.6, 0.5, length=24.0, fade=1.5, loop=True)
    put(buf, fx("breath"), 20.8, 0.5, length=22.7, fade=0.6, loop=True)
    put(buf, fx("hit"), 23.3, 0.55)
    put(buf, fx("bones"), 24.0, 0.45, length=6.5, fade=0.5)
    # C  on the ceiling, gliding to above his face; mom's voice out of it
    put(buf, fx("ceiling"), 32.3, 0.6, length=9.0, fade=0.4)
    put(buf, fx("riser"), 33.5, 0.45, length=10.0, fade=0.3)
    if os.path.exists(os.path.join(EL, "heart.mp3")):
        put(buf, fx("heart"), 36.5, 0.45, length=7.0, fade=0.5, loop=True)
        put(buf, fx("heart"), 62.5, 0.5, length=5.1, fade=0.3, loop=True)
    put(buf, fx("whisper_breath"), 38.4, 0.6)
    put(buf, fx("bones"), 39.0, 0.35, length=3.0, fade=0.4)
    # D  the light snaps on; mom; he laughs it off; light off; the scratches
    put(buf, fx("jolt"), 43.5, 1.0)
    put(buf, fx("switch"), 53.1, 0.9)
    put(buf, fx("bed_lie"), 54.0, 0.5)
    put(buf, fx("blanket"), 54.2, 0.5)
    put(buf, fx("hit"), 55.6, 0.45)
    put(buf, fx("drone"), 55.8, 0.35, length=11.8, fade=1.5, loop=True)
    # E  the real mom, far away; the tall one in the door
    put(buf, fx("hit"), 64.5, 0.85)
    put(buf, fx("whisper_breath"), 65.2, 0.5)
    put(buf, fx("hit"), 67.5, 1.0)


def cut_after(buf, t, keep=0.12):
    """Hard cut to near-silence when the picture goes black (the rain stays, very low)."""
    i = int(t * SR)
    n = int(0.05 * SR)
    env = np.ones(buf.shape[0], np.float32)
    env[i:i + n] = np.linspace(1, keep, n)
    env[i + n:] = keep
    return buf * env[:, None]


def voices(buf):
    win = []
    for k, (a, b, who, _) in enumerate(LINES):
        user = os.path.join(USER, VOICE[k] + ".wav")
        path = user if os.path.exists(user) else os.path.join(EL, VOICE[k] + ".mp3")
        N = "loudnorm=I=-16:TP=-1.5:LRA=7"
        COLOUR = {"mom_far": "aecho=0.8:0.6:110|240:0.35|0.22,lowpass=f=4200," + N,       # from her room down the hall
                  "bakhtak": "aecho=0.8:0.7:60|140:0.4|0.3,lowpass=f=6500," + N}       # a whisper right above him
        af = COLOUR.get(who, N)
        if os.path.exists(user):          # the user's own recording: as recorded (only the distance/whisper colour)
            x = load(path, af if who in COLOUR else None)
            put(buf, x, a, 0.75 if who == "mom_far" else 1.0, 0.0, fade=0.01)
        else:
            x = load(path, af)
            dur, room = len(x) / SR, (b - a) + 0.5
            if dur > room:
                x = load(path, af + f",rubberband=tempo={min(1.3, dur / room):.3f}")
            put(buf, x, a, 0.75 if who == "mom_far" else 1.0, 0.0)
        win.append((a, a + len(x) / SR))
    return win


def duck(fxbuf, win):
    env = np.ones(fxbuf.shape[0], np.float32)
    for a, b in win:
        env[max(0, int((a - 0.15) * SR)):int((b + 0.15) * SR)] = 0.22      # about -13 dB
    env = np.convolve(env, np.ones(2400) / 2400, mode="same")
    return fxbuf * env[:, None]


def write(path, buf):
    buf = buf / max(1e-9, np.abs(buf).max()) * 0.89
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((buf * 32767).astype("<i2").tobytes())
    print(path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    n = int(TOTAL * SR)
    f = np.zeros((n, 2), np.float32); effects(f); f[int(67.7 * SR):] *= 0.0; put(f, fx("laugh"), 67.75, 0.9)   # in the black: it laughs
    write(os.path.join(OUT, "bk_sfx.wav"), f.copy())
    if not os.path.isdir(USER) or not os.listdir(USER):
        print("no recordings yet: effects only"); sys.exit(0)
    v = np.zeros((n, 2), np.float32); win = voices(v)
    write(os.path.join(OUT, "bk_voice.wav"), duck(f, win) + v)
