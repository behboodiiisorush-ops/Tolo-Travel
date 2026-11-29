"""Sound of «پرواز ۴۱۷»: every effect is a real ElevenLabs sound effect (el/*.mp3), placed on its frame.
    out/f417_sfx.wav     effects only
    out/f417_voice.wav   voices + effects (voices: the user's recordings in el_user/ when present, else the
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
VOICE = ["kaz1", "capt1", "moh1", "sara1", "sara2", "moh2", "kaz2", "kaz3", "moh3", "sara3", "moh4", "moh5", "mimic1", "kaz4"]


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
    # cabin 0–14
    put(buf, fx("amb_cabin"), 0.0, 0.55, length=13.0, fade=0.3, loop=True)
    put(buf, fx("alarm"), 0.7, 0.4, length=5.0)
    put(buf, fx("alarm"), 9.4, 0.35, length=2.5)
    put(buf, fx("pa_static"), 3.55, 0.5, length=0.9, fade=0.08)        # the cabin speaker crackles on, then the captain
    put(buf, fx("masks"), 2.9, 0.6, length=4.0, fade=0.3)
    put(buf, fx("engine_fire"), 5.6, 0.55, pan=-0.4, length=6.0, fade=0.4)
    put(buf, fx("dive"), 9.4, 0.85, length=3.4, fade=0.2)
    put(buf, fx("impact"), 12.65, 1.0, length=1.4, fade=0.05)
    # beach 14–38
    put(buf, fx("tinnitus"), 14.0, 0.45, length=4.5, fade=1.0)
    put(buf, fx("amb_beach"), 14.6, 0.45, length=23.4, fade=1.5, loop=True)
    put(buf, fx("fire"), 14.8, 0.35, pan=-0.35, length=23.2, fade=1.5, loop=True)
    put(buf, fx("belt"), 17.3, 0.85, length=3.6)
    put(buf, fx("boom"), 32.7, 0.75)
    put(buf, fx("heart"), 33.0, 0.4, length=5.0, fade=0.6, loop=True)
    # jungle 38–70
    put(buf, fx("amb_jungle"), 38.0, 0.5, length=20.0, fade=1.0, loop=True)
    put(buf, fx("amb_jungle"), 58.0, 0.22, length=10.6, fade=1.0, loop=True)
    put(buf, fx("steps"), 38.0, 0.5, length=16.0, fade=0.5, loop=True)
    put(buf, fx("canopy"), 54.05, 0.95)
    put(buf, fx("scream"), 54.2, 0.95, pan=0.0)
    put(buf, fx("breath"), 56.0, 0.5, length=8.0, fade=0.5)
    put(buf, fx("heart"), 58.0, 0.45, length=10.5, fade=0.6, loop=True)
    put(buf, fx("boom"), 64.1, 0.85)


def voices(buf):
    win = []
    for k, (a, b, who, _) in enumerate(LINES):
        user = os.path.join(USER, VOICE[k] + ".wav")
        path = user if os.path.exists(user) else os.path.join(EL, VOICE[k] + ".mp3")
        N = "loudnorm=I=-16:TP=-1.5:LRA=7"
        af = {"captain": "highpass=f=300,lowpass=f=4200,aecho=0.8:0.5:30:0.2," + N,          # cabin speaker, light
              "mimic": "aecho=0.8:0.7:120|260:0.35|0.2,lowpass=f=6000," + N}.get(who, N)   # far in the trees
        if os.path.exists(user):          # the user's own recording: placed exactly as recorded, no processing
            x = load(path)
            put(buf, x, a, 1.0, 0.0, fade=0.01)
        else:
            x = load(path, af)
            dur, room = len(x) / SR, (b - a) + 0.5
            if dur > room:
                x = load(path, af + f",rubberband=tempo={min(1.3, dur / room):.3f}")
            put(buf, x, a, 0.8 if who == "mimic" else 1.0, -0.3 if who == "mimic" else 0.0)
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
    f = np.zeros((n, 2), np.float32); effects(f)
    write(os.path.join(OUT, "f417_sfx.wav"), f.copy())
    v = np.zeros((n, 2), np.float32); win = voices(v)
    write(os.path.join(OUT, "f417_voice.wav"), duck(f, win) + v)
