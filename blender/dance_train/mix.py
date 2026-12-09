"""Sound of «تب رقص»: ElevenLabs effects (fx/) + the user's own voice takes (takes/<key>.wav) when they arrive.
    python3 mix.py -> out/sfx.wav (effects only), out/voice.wav (voices + effects ducked -13 dB under lines)"""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines import LINES, END, T_PA, T_RUN, T_DOOR, T_LEVER, T_CLUNK, T_OPEN  # noqa: E402
FX, OUT, TK = os.path.join(HERE, "fx"), os.path.join(HERE, "out"), os.path.join(HERE, "takes")
SR = 48000
CARD = 6.0
N = int((END + CARD) * SR)


def load(path, af=None):
    flt = "aformat=channel_layouts=mono" + ("," + af if af else "")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", flt, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    return x / max(1e-6, np.abs(x).max())


def fx(name, af=None):
    return load(os.path.join(FX, name + ".mp3"), af)


def put(buf, x, t, gain=1.0, length=None, fade=0.02):
    if length is not None:
        x = x[:int(length * SR)]
    x = x * gain
    nf = min(len(x) // 2, int(fade * SR))
    if nf:
        x[:nf] *= np.linspace(0, 1, nf)
        x[-nf:] *= np.linspace(1, 0, nf)
    i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    j = min(len(buf), i + len(x))
    if j > i:
        buf[i:j] += x[:j - i]


def peak(x):
    env = np.convolve(np.abs(x), np.ones(480) / 480, mode="same")
    return int(np.argmax(env)) / SR


def bed(buf, x, t0, t1, gain, fade=1.5, ramp=None):
    n, cf = int((t1 - t0) * SR), int(1.0 * SR)
    if n <= 0:
        return
    out = np.zeros(n + len(x), np.float32)
    i = 0
    while i < n:
        s = x.copy()
        s[:cf] *= np.linspace(0, 1, cf)
        s[-cf:] *= np.linspace(1, 0, cf)
        out[i:i + len(s)] += s
        i += len(x) - cf
    out = out[:n]
    if ramp:
        out *= np.linspace(ramp[0], ramp[1], n).astype(np.float32)
    put(buf, out, t0, gain, fade=fade)


def effects():
    b = np.zeros(N, np.float32)
    bed(b, fx("amb"), 0.0, T_OPEN + 0.3, 0.42)                           # the train rumbling along
    bed(b, fx("amb"), T_OPEN, END + CARD, 0.25)
    bed(b, fx("drone"), 3.0, END, 0.28, fade=3.0, ramp=(0.4, 1.0))       # the tension
    put(b, fx("dance"), 0.6, 0.5, length=9.0, fade=0.6)                  # the dancer stomping
    put(b, fx("bite"), 6.35 - peak(fx("bite")), 0.85, fade=0.005)
    put(b, fx("chime"), T_PA, 0.8)
    put(b, fx("panic"), 19.2, 0.45, fade=1.0)
    put(b, fx("run"), T_RUN, 0.75, fade=0.3)
    put(b, fx("dance"), 24.0, 0.3, length=6.0, fade=1.0)                 # they are coming
    put(b, fx("door_shut"), T_DOOR - 0.1, 0.9, fade=0.01)
    put(b, fx("glass_bang"), 30.3, 0.75, fade=0.01)
    put(b, fx("glass_bang"), 42.4, 0.35, length=2.0, fade=0.2)
    put(b, fx("dance"), 33.0, 0.18, length=9.0, fade=1.5)
    put(b, fx("lever"), T_LEVER - 0.15, 0.85, fade=0.01)
    c = fx("clunk")
    put(b, c, T_CLUNK - peak(c), 1.0, fade=0.005)
    put(b, fx("flicker"), T_CLUNK + 0.3, 0.45, fade=0.3)
    put(b, fx("door_open"), T_OPEN - 0.1, 0.9, fade=0.01)
    bed(b, fx("wind"), T_OPEN + 0.5, END + 0.5, 0.75, fade=1.0, ramp=(0.8, 1.0))
    put(b, fx("dance"), 61.0, 0.3, length=10.0, fade=1.5)
    return b


def voices():
    v = np.zeros(N, np.float32)
    mask = np.zeros(N, np.float32)
    for a, e, who, text, key in LINES:
        p = os.path.join(TK, key + ".wav")
        if not os.path.exists(p):
            continue
        x = load(p, "loudnorm=I=-16:TP=-1.5")
        if who == "pa":
            x = load(p, "highpass=f=350,lowpass=f=3800,aecho=0.8:0.6:40:0.25,loudnorm=I=-18")
        put(v, x, a, 0.95, fade=0.01)
        i, j = int((a - 0.15) * SR), int((a + len(x) / SR + 0.25) * SR)
        mask[max(0, i):min(N, j)] = 1.0
    k = np.ones(int(0.12 * SR)) / int(0.12 * SR)
    mask = np.convolve(mask, k, mode="same")
    return v, mask


def write(path, x):
    x = np.clip(x / max(1.0, np.abs(x).max() / 0.95), -1, 1)
    st = np.repeat(x[:, None], 2, axis=1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", path],
                   input=st.astype(np.float32).tobytes(), check=True)
    print(path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    e = effects()
    write(os.path.join(OUT, "sfx.wav"), e)
    v, mask = voices()
    if mask.any():
        duck = 1.0 - mask * (1 - 10 ** (-13 / 20))
        write(os.path.join(OUT, "voice.wav"), e * duck + v)
