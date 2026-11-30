"""Sound of «روستای مه»: every effect is a real ElevenLabs sound effect (el/*.mp3), placed on its frame.
    out/vl_sfx.wav     effects only
    out/vl_voice.wav   voices + effects (voices: the user's recordings in el_user/ when present, else the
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
VOICE = ["me1", "ari1", "me2", "kaz1", "vil1", "ari2", "ari3", "ari4", "ariz1"]   # LINES order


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
    out_end, barn = 51.0, 51.4
    put(buf, fx("wind"), 0.0, 0.38, length=out_end, fade=1.0, loop=True)
    put(buf, fx("wind", "lowpass=f=1800"), barn - 0.5, 0.14, length=75.6 - barn, fade=1.0, loop=True)
    # A  walking up the track; the bell
    put(buf, fx("steps"), 0.0, 0.5, length=15.0, fade=0.3)
    put(buf, fx("steps"), 15.0, 0.42, length=5.2, fade=0.5)
    put(buf, fx("bell"), 1.5, 0.42, pan=0.2)
    # B  the old man chopping; he turns
    put(buf, fx("chop"), 12.8, 0.5, length=6.6, fade=0.3, pan=-0.15)
    put(buf, fx("riser"), 18.2, 0.4)
    put(buf, fx("breath_old"), 20.5, 0.5, pan=-0.1)
    put(buf, fx("hit"), 23.0, 0.6)
    # C  the doors, the villagers
    for t, g, p in ((29.2, 0.55, 0.6), (30.4, 0.5, -0.6), (31.6, 0.4, 0.3), (32.4, 0.38, -0.3), (33.4, 0.45, -0.7)):
        put(buf, fx("creak"), t, g, pan=p)
    put(buf, fx("shuffle"), 30.8, 0.5, length=11.4, fade=0.6)
    put(buf, fx("groan"), 32.8, 0.38, length=9.4, fade=0.8)
    put(buf, fx("heart"), 36.2, 0.5)
    # D  run, the barn
    put(buf, fx("hit"), 42.1, 0.45)
    put(buf, fx("run"), 42.3, 0.62, length=9.1, fade=0.2)
    put(buf, fx("barn_amb"), barn, 0.3, length=75.6 - barn, fade=0.8, loop=True)
    put(buf, fx("slam"), 52.85, 0.95)
    put(buf, fx("bar"), 53.6, 0.85)
    put(buf, fx("pant"), 52.4, 0.42, length=6.8, fade=0.6)
    put(buf, fx("pound"), 54.2, 0.85, length=6.3, fade=0.15)
    put(buf, fx("groan", "lowpass=f=2200"), 54.4, 0.3, length=6.0, fade=0.5)
    # E  silence, the bell far away
    put(buf, fx("bell", "lowpass=f=2500"), 60.8, 0.38)
    put(buf, fx("shuffle", "lowpass=f=2000"), 61.4, 0.28, length=4.0, fade=0.8)
    # F  Arian
    put(buf, fx("heart"), 65.4, 0.5)
    put(buf, fx("veins"), 66.6, 0.7)
    put(buf, fx("riser"), 69.6, 0.38)
    put(buf, fx("breath_old"), 70.2, 0.32)
    put(buf, fx("lunge"), 74.7, 1.0)
    put(buf, fx("hit"), 75.55, 0.95)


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
        COLOUR = {"villagers": "aecho=0.8:0.75:90|170|260:0.5|0.4|0.3," + N}       # many mouths at once
        af = COLOUR.get(who, N)
        if os.path.exists(user):          # the user's own recording: as recorded (only the distance/whisper colour)
            x = load(path, af if who in COLOUR else None)
            put(buf, x, a, 1.0, 0.0, fade=0.01)
        else:
            x = load(path, af)
            dur, room = len(x) / SR, (b - a) + 0.5
            if dur > room:
                x = load(path, af + f",rubberband=tempo={min(1.3, dur / room):.3f}")
            put(buf, x, a, 1.0, 0.0)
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
    f = np.zeros((n, 2), np.float32); effects(f); f[int(75.6 * SR):] *= 0.0; put(f, fx("hit"), 75.55, 0.95)   # black: only the hit rings out
    write(os.path.join(OUT, "vl_sfx.wav"), f.copy())
    if not os.path.isdir(USER) or not os.listdir(USER):
        print("no recordings yet: effects only"); sys.exit(0)
    v = np.zeros((n, 2), np.float32); win = voices(v)
    write(os.path.join(OUT, "vl_voice.wav"), duck(f, win) + v)
