"""Mix «واگن آخر ۸ — سه ضربه»: ElevenLabs sound effects (el/*.mp3), placed on the story beats of part8.py.
    out/sfx.wav     effects only (the delivered sound: the user records the voices)
    out/voiced.wav  only if the user's own recording has been cut into voices/user/<key>.wav
"""
import os, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, END, KEY_OF, CT  # noqa: E402
EL, OUT, USER = os.path.join(HERE, "el"), os.path.join(HERE, "out"), os.path.join(HERE, "voices", "user")
SR = 48000
TOTAL = END + 4.0


def at(k, i=0):
    return KEY_OF[k][i]


KNOCK0 = at("lena2") - 3.4
HORN0 = at("lena3") - 2.2
HORN1 = at("gran5") - 2.6
BREAK_T = at("lena4") - 2.2
PULL0, PULL1 = at("gran3") + 0.2, at("n4") - 0.6
FALL_T = at("n4") - 0.4
WALK_A0, WALK_A1 = at("gran1", 1) + 0.2, at("lena3") - 2.2
WALK_B0, WALK_B1 = at("n4", 1) - 1.2, at("gran4") - 2.2
CUT_FAR = at("gran4") - 2.0
RUN0 = at("lena5") - 0.4
LIGHTS = [HORN1 + 0.9 + 0.7 * k for k in range(4)]
BLACK_T = at("n6", 1) + 0.4


def load(name, af=None, trim=True, path=None):
    flt = ("silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
           "silenceremove=start_periods=1:start_threshold=-50dB,areverse") if trim else "anull"
    if af:
        flt += "," + af
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path or os.path.join(EL, name + ".mp3"), "-af", flt,
                          "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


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
    if j <= i or i < 0:
        return
    buf[i:j, 0] += x[:j - i] * (1 - max(0, pan))
    buf[i:j, 1] += x[:j - i] * (1 + min(0, pan))


def effects(buf):
    put(buf, load("5_river", trim=False), 0.0, 0.35, length=CUT_FAR + 0.3, fade=1.0, loop=True)
    put(buf, load("5_river", trim=False, af="lowpass=f=1500"), CUT_FAR, 0.18, length=BLACK_T - CUT_FAR, fade=1.0, loop=True)
    put(buf, load("wind", trim=False), 0.0, 0.4, length=BLACK_T, fade=1.5, loop=True)
    put(buf, load("lantern"), 0.6, 0.35, 0.2)
    put(buf, load("groan"), 3.0, 0.45)
    put(buf, load("knock"), KNOCK0 + 0.3, 0.9, 0.1)
    put(buf, load("steps_rail"), WALK_A0, 0.5, length=WALK_A1 - WALK_A0 + 0.3, fade=0.3)
    for k in range(4):                                  # Rahim's horn, again and again ... then nothing
        t = HORN0 + 3.2 * k
        if t < HORN1 - 1.0:
            put(buf, load("7_train_horn"), t, 0.55 if k == 0 else 0.45, length=min(3.0, HORN1 - t), fade=0.08)
    put(buf, load("crowd_steps"), at("n3") - 0.5, 0.45, length=FALL_T - at("n3") + 1.0, fade=0.5)
    put(buf, load("groan"), BREAK_T - 1.2, 0.5)
    put(buf, load("6_plank_break"), BREAK_T - 0.1, 1.0)
    put(buf, load("hit"), BREAK_T, 0.5)
    put(buf, load("rope"), PULL0, 0.8, length=PULL1 - PULL0 + 0.4, loop=True, fade=0.2)
    put(buf, load("tear"), FALL_T - 0.2, 1.0)
    put(buf, load("steps_rail"), WALK_B0, 0.45, length=WALK_B1 - WALK_B0, fade=0.3)
    put(buf, load("reeds"), RUN0, 0.75)
    put(buf, load("lights_off"), LIGHTS[0] - 0.05, 0.6, 0.2)
    put(buf, load("lights_off"), LIGHTS[2] - 0.05, 0.45, 0.2)
    put(buf, load("hit"), BLACK_T - 0.1, 0.6)


def voices(buf):
    win = []
    for key, who, _ in LINES:
        p = os.path.join(USER, key + ".wav")
        if os.path.exists(p):
            x = load(None, "loudnorm=I=-16:TP=-1.5", trim=False, path=p)
            put(buf, x, CT[key][0], 1.0, 0.0, fade=0.01)
            win.append((CT[key][0], CT[key][0] + len(x) / SR))
    return win


def duck(fx, win):
    d = np.ones(fx.shape[0], np.float32)
    for a, b in win:
        d[max(0, int((a - 0.2) * SR)):int((b + 0.2) * SR)] = 0.22
    d = np.convolve(d, np.ones(4800) / 4800, mode="same").astype(np.float32)
    return fx * d[:, None]


def write(path, buf):
    buf = buf / max(1e-9, np.abs(buf).max()) * 0.89
    e = int(END * SR); tail = int(1.5 * SR)
    buf[e:e + tail] *= np.linspace(1, 0, min(tail, len(buf) - e))[:, None]
    buf[e + tail:] = 0
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((buf * 32767).astype("<i2").tobytes())
    print(path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    n = int(TOTAL * SR)
    fx = np.zeros((n, 2), np.float32); effects(fx)
    write(os.path.join(OUT, "sfx.wav"), fx.copy())
    v = np.zeros((n, 2), np.float32); win = voices(v)
    if win:
        write(os.path.join(OUT, "voiced.wav"), duck(fx, win) + v)
