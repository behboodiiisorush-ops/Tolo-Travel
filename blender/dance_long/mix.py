"""Sound of «تب رقص» (long): ElevenLabs effects (fx/) + the user's own recorded lines (takes/<key>.wav, as they are,
loudness-matched), effects ducked -13 dB under every line. Timeline = the film (0 .. END + card).
    python3 mix.py -> out/sfx.wav, out/voice.wav"""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import T, E, END, CARD_SECONDS, WHO  # noqa: E402
from times import TIMES  # noqa: E402
FX, OUT, TK = os.path.join(HERE, "fx"), os.path.join(HERE, "out"), os.path.join(HERE, "takes")
SR = 48000
N = int((END + CARD_SECONDS) * SR)
SIT_BACK = E["m04"] + 13.0
CLUNK = E["a11"] + 0.25
OPEN = CLUNK + 2.2
DOOR_SHUT = T["k02"] - 0.2


def load(path, af=None, norm=True):
    flt = "aformat=channel_layouts=mono" + ("," + af if af else "")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", flt, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    return x / max(1e-6, np.abs(x).max()) if norm else x


def fx(name):
    return load(os.path.join(FX, name + ".mp3"))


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
    bed(b, fx("amb"), 0.0, OPEN + 0.3, 0.4)
    bed(b, fx("amb"), OPEN, END + CARD_SECONDS, 0.22)
    bed(b, fx("calm"), 0.0, T["d02"], 0.3, fade=2.0)
    bed(b, fx("bistro"), T["s01"] - 4.0, E["m04"] + 3.0, 0.45, fade=1.5)
    put(b, fx("auto_door"), E["m02"] + 8.3, 0.6, length=3.0)
    put(b, fx("auto_door"), E["m04"] + 3.3, 0.6, length=3.0)
    put(b, fx("tap"), T["a03"] - 3.0, 0.5, fade=0.3)
    put(b, fx("tap"), T["a03"] + 2.0, 0.4, fade=0.3)
    bed(b, fx("drone"), T["d01"], END, 0.25, fade=4.0, ramp=(0.3, 1.0))
    put(b, fx("dance"), T["d02"] - 1.0, 0.55, length=10.0, fade=0.6)
    put(b, fx("dance"), E["d02"] + 9.0, 0.5, length=10.0, fade=0.6)
    put(b, fx("bite"), T["g02"] - 0.3 - peak(fx("bite")), 0.85, fade=0.005)
    put(b, fx("thud"), E["y02"] - peak(fx("thud")), 0.8, fade=0.005)
    put(b, fx("panic"), T["g02"] + 1.0, 0.4, fade=1.0)
    put(b, fx("chime"), T["p01"] - 2.2, 0.8)
    put(b, fx("dance"), E["y04"], 0.45, length=10.0, fade=1.0)
    put(b, fx("panic"), T["k01"] - 3.0, 0.4, fade=1.0)
    put(b, fx("run"), E["k01"] + 0.8, 0.7, fade=0.3)
    put(b, fx("run"), E["d03"] + 0.4, 0.7, fade=0.3)
    put(b, fx("dance"), T["d03"] - 2.0, 0.35, length=8.0, fade=1.0)
    put(b, fx("door_shut"), DOOR_SHUT - 0.1, 0.9, fade=0.01)
    put(b, fx("glass_bang"), T["k02"] + 1.3, 0.75, fade=0.01)
    put(b, fx("glass_bang"), T["l07"] - 0.5, 0.3, length=2.0, fade=0.2)
    put(b, fx("dance"), T["m11"], 0.2, length=10.0, fade=1.5)
    put(b, fx("bag_hit"), T["m15"] - 0.3, 0.8, fade=0.01)
    put(b, fx("lever"), E["a11"] - 0.15, 0.85, fade=0.01)
    c = fx("clunk")
    put(b, c, CLUNK - peak(c), 1.0, fade=0.005)
    put(b, fx("flicker"), CLUNK + 0.3, 0.45, fade=0.3)
    put(b, fx("door_open"), OPEN - 0.1, 0.9, fade=0.01)
    bed(b, fx("wind"), OPEN + 0.5, END + 0.5, 0.7, fade=1.0, ramp=(0.8, 1.0))
    put(b, fx("dance"), T["g07"] - 2.0, 0.3, length=10.0, fade=1.5)
    return b


def voices():
    v = np.zeros(N, np.float32)
    mask = np.zeros(N, np.float32)
    for k, (a, e) in TIMES.items():
        p = os.path.join(TK, k + ".wav")
        if not os.path.exists(p):
            continue
        if WHO[k] == "pa":            # the train loudspeaker: narrow band + a little room
            x = load(p, "highpass=f=350,lowpass=f=3800,aecho=0.8:0.6:40:0.25", norm=False)
        else:
            x = load(p, None, norm=False)
        put(v, x, a, 1.0, fade=0.01)
        i, j = int((a - 0.15) * SR), int((a + len(x) / SR + 0.25) * SR)
        mask[max(0, i):min(N, j)] = 1.0
    k = np.ones(int(0.12 * SR)) / int(0.12 * SR)
    return v, np.convolve(mask, k, mode="same")


def write(path, x):
    x = np.clip(x / max(1.0, np.abs(x).max() / 0.95), -1, 1)
    st = np.repeat(x[:, None], 2, axis=1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", path],
                   input=st.astype(np.float32).tobytes(), check=True)
    print(path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    e = effects()
    v, mask = voices()
    eg = e * 0.5                                         # effects sit well under the voices
    write(os.path.join(OUT, "sfx.wav"), eg)
    duck = 1.0 - mask * (1 - 10 ** (-13 / 20))
    write(os.path.join(OUT, "voice.wav"), eg * duck + v * 0.9)
