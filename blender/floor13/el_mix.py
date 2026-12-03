"""Mix «طبقه‌ی ۱۳»: ElevenLabs sound effects (el/*.mp3), placed on the story beats of part13.py.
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


CLOSE0 = 0.6
PRESS7 = 1.4
RIDE0 = CLOSE0 + 1.6
PASS7 = at("me1") - 0.4
TO13 = at("lena2", 1) + 0.5
OPEN13 = at("n1") - 1.6
STEP0, STEP1 = at("lena4") - 0.3, at("lena4") + 0.9
PHONE0 = at("n2") - 1.2
SHADOW0 = at("me3") - 0.9
PULL0 = at("me3")
PRESS0 = at("me3", 1)
CLOSE13 = at("voice2", 1) + 0.4
DROP0, DROP1 = CLOSE13 + 0.3, at("lena5") - 1.2
OPEN7 = at("lena5") - 0.9
OUT0, OUT1 = at("lena6", 1) + 0.2, at("voice3") - 0.9
CLOSE7 = at("voice3") - 0.7
LAMP13 = at("voice3", 1) - 0.2
BLACK_T = at("voice3", 1) + 1.4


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
    put(buf, load("corridor7", trim=False), 0.0, 0.35, length=CLOSE0 + 1.2, fade=0.4)
    put(buf, load("bags"), 0.1, 0.45)
    put(buf, load("door_close"), CLOSE0 - 0.1, 0.8)
    put(buf, load("button"), PRESS7 - 0.05, 0.8)
    put(buf, load("hum", trim=False), RIDE0 - 0.3, 0.45, length=TO13 - RIDE0 + 0.6, fade=0.4, loop=True)
    put(buf, load("flicker", trim=False), TO13 - 1.8, 0.5, length=2.0, fade=0.1)
    put(buf, load("ding"), TO13 + 0.1, 0.55)
    put(buf, load("door_open"), OPEN13 - 0.1, 0.8)
    put(buf, load("drone", trim=False), OPEN13, 0.55, length=DROP0 - OPEN13, fade=1.2, loop=True)
    put(buf, load("flicker", trim=False, af="volume=0.6"), OPEN13 + 0.5, 0.3, length=DROP0 - OPEN13, fade=1.0, loop=True)
    put(buf, load("kid_run"), STEP0, 0.7)
    put(buf, load("phone"), PHONE0 - 0.1, 0.8)
    put(buf, load("heavy_steps"), SHADOW0 - 0.4, 0.8, length=PRESS0 - SHADOW0 + 1.5, fade=0.3)
    put(buf, load("kid_run"), PULL0, 0.5, length=1.2, fade=0.2)
    put(buf, load("panic_clicks"), PRESS0, 0.85, length=CLOSE13 - PRESS0, loop=True, fade=0.05)
    put(buf, load("scrape"), CLOSE13 - 2.8, 0.7, length=2.9, fade=0.2)
    put(buf, load("door_close"), CLOSE13 - 1.4, 0.85)
    put(buf, load("hit"), CLOSE13 - 0.05, 0.7)
    put(buf, load("drop"), DROP0, 1.0, length=DROP1 - DROP0 + 0.8, fade=0.15)
    put(buf, load("ding"), OPEN7 - 0.35, 0.5)
    put(buf, load("door_open"), OPEN7 - 0.1, 0.7)
    put(buf, load("corridor7", trim=False), OPEN7, 0.4, length=BLACK_T - OPEN7, fade=1.0, loop=True)
    put(buf, load("kid_run"), OUT0, 0.45, length=OUT1 - OUT0 + 0.3, fade=0.2)
    put(buf, load("door_close"), CLOSE7 - 0.1, 0.7)
    put(buf, load("drone", trim=False), CLOSE7 + 0.8, 0.35, length=BLACK_T - CLOSE7, fade=1.2)
    put(buf, load("ding", af="asetrate=48000*0.84,aresample=48000"), LAMP13 - 0.1, 0.55)
    put(buf, load("hit"), BLACK_T - 0.1, 0.7)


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
