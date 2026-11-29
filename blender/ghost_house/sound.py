"""Sound of «خونه‌ی مادربزرگ»: every effect is a real ElevenLabs sound effect (el/*.mp3), placed on its frame.
    out/gh_sfx.wav     effects only
    out/gh_voice.wav   voices + effects (voices: the user's recordings in el_user/ when present, else the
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
VOICE = ["kaz1", "kaz2", "moh1", "moh2", "moh3", "sara1", "sara2"]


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
    # A  front door, rain
    put(buf, fx("rain_door"), 0.0, 0.55, length=11.45, fade=0.4, loop=True)
    put(buf, fx("thunder_far"), 3.0, 0.4)
    put(buf, fx("key"), 1.6, 0.8)
    put(buf, fx("door_slam"), 11.3, 1.0)
    put(buf, fx("rain_in"), 11.35, 0.32, length=58.65, fade=0.3, loop=True)
    # B  kitchen
    put(buf, fx("creak"), 12.0, 0.35, length=58.0, fade=1.0, loop=True)
    put(buf, fx("tick"), 12.0, 0.18, length=55.6, fade=1.0, loop=True)
    put(buf, fx("whoosh"), 16.5, 0.55)
    put(buf, fx("heart"), 17.5, 0.35, length=11.0, fade=1.0, loop=True)
    put(buf, fx("curtain"), 20.55, 0.6)
    put(buf, fx("breath"), 21.1, 0.45, length=6.0, fade=0.6)
    put(buf, fx("steps"), 27.4, 0.5, length=1.6, fade=0.2, loop=True)
    # C  power cut, stairs, clock
    put(buf, fx("power_cut"), 28.45, 0.9)
    put(buf, fx("thunder"), 29.0, 1.0)
    put(buf, fx("drone"), 29.2, 0.35, length=38.4, fade=2.0, loop=True)
    put(buf, fx("click"), 30.1, 0.8)
    put(buf, fx("steps"), 30.4, 0.55, length=3.0, fade=0.2, loop=True)
    put(buf, fx("thunder_far"), 33.1, 0.55)
    put(buf, fx("heart"), 33.6, 0.5, length=8.0, fade=0.8, loop=True)
    put(buf, fx("whoosh"), 35.8, 0.75)
    put(buf, fx("breath"), 38.4, 0.55, length=3.0, fade=0.4)
    put(buf, fx("chime"), 41.35, 1.0)
    put(buf, fx("rocking"), 41.5, 0.5, length=6.0, fade=0.8, loop=True)
    put(buf, fx("thunder"), 44.6, 0.8)
    put(buf, fx("steps"), 44.7, 0.5, length=3.1, fade=0.2, loop=True)
    # D  sofa
    put(buf, fx("thunder_far"), 52.4, 0.5)
    put(buf, fx("whoosh"), 56.4, 0.55)
    put(buf, fx("heart"), 57.5, 0.45, length=4.0, fade=0.6, loop=True)
    # E  upstairs, the face
    put(buf, fx("steps"), 61.9, 0.55, length=1.9, fade=0.2, loop=True)
    put(buf, fx("door_creak"), 63.85, 0.8)
    put(buf, fx("heart"), 64.0, 0.6, length=3.6, fade=0.3, loop=True)
    put(buf, fx("breath"), 65.0, 0.55, length=2.6, fade=0.3)
    put(buf, fx("thunder"), 66.3, 0.7)
    put(buf, fx("scare"), 67.25, 1.0)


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
        af = {"sara_far": "aecho=0.8:0.6:90|200:0.35|0.2,lowpass=f=5000," + N}.get(who, N)   # from upstairs
        if os.path.exists(user):          # the user's own recording: as recorded (only the upstairs echo on Sara's far line)
            x = load(path, af if who == "sara_far" else None)
            put(buf, x, a, 1.0, 0.0, fade=0.01)
        else:
            x = load(path, af)
            dur, room = len(x) / SR, (b - a) + 0.5
            if dur > room:
                x = load(path, af + f",rubberband=tempo={min(1.3, dur / room):.3f}")
            put(buf, x, a, 0.8 if who == "sara_far" else 1.0, 0.0)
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
    f = np.zeros((n, 2), np.float32); effects(f); f[int(67.65 * SR):] *= 0.0; put(f, fx("rain_in"), 67.7, 0.08, length=2.3, fade=0.5, loop=True)
    write(os.path.join(OUT, "gh_sfx.wav"), f.copy())
    if not os.path.isdir(USER) or not os.listdir(USER):
        print("no recordings yet: effects only"); sys.exit(0)
    v = np.zeros((n, 2), np.float32); win = voices(v)
    write(os.path.join(OUT, "gh_voice.wav"), duck(f, win) + v)
