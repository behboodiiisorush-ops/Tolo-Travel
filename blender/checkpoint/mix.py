"""Sound of «ایست بازرسی»: voices (vt/*.wav, ElevenLabs v3, fa) + ElevenLabs effects (fx/*.mp3).
    python3 mix.py  -> out/cp_mix.wav (voices+fx), out/cp_sfx.wav (fx only)
Effects ducked ~13 dB under every line."""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import captions_cp as C  # noqa: E402
SR = 48000
N = int(C.END * SR) + SR


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def env(n, a, b, t0, fi=0.3, fo=0.3):
    t = t0 + np.arange(n) / SR
    e = np.ones(n, np.float32)
    if fi > 0:
        e *= np.clip((t - a) / fi, 0, 1)
    if fo > 0:
        e *= np.clip((b - t) / fo, 0, 1)
    return e


def put(buf, x, t, gain=1.0, a=None, b=None, fi=0.0, fo=0.0, loop=False):
    i = int(t * SR)
    if loop:
        L = int(((b if b else C.END) - t) * SR)
        reps = int(np.ceil(L / len(x)))
        x = np.tile(x, reps)[:L]
    x = x[: max(0, len(buf) - i)]
    e = env(len(x), a if a is not None else t, b if b is not None else t + len(x) / SR, t, fi, fo)
    buf[i:i + len(x)] += x * e * gain


fx = {k: load(os.path.join(HERE, "fx", k + ".mp3")) for k in
      ("drive", "brake", "idle", "wind", "steps", "door", "cards", "drone", "heart", "hit")}
db = lambda d: 10 ** (d / 20)     # noqa: E731
S = np.zeros(N, np.float32)
put(S, fx["drive"], 0.0, db(-14), 0.0, C.SLOW + 1.0, 0.4, 1.2, loop=True)
put(S, fx["brake"], C.SLOW - 0.2, db(-12), fi=0.2, fo=0.6)
put(S, fx["idle"], C.STOP - 1.5, db(-20), C.STOP - 1.5, C.END, 1.5, 1.0, loop=True)
put(S, fx["wind"], C.STOP - 1.0, db(-26), C.STOP - 1.0, C.END, 2.0, 1.0, loop=True)
put(S, fx["steps"], 28.4, db(-16), fi=0.1, fo=0.6)
put(S, fx["cards"], 34.6, db(-15))
put(S, fx["cards"], 39.0, db(-17))
put(S, fx["door"], C.DOOR_OPEN - 0.15, db(-8))
put(S, fx["drone"], 20.0, db(-24), 20.0, C.END, 4.0, 2.5, loop=True)
put(S, fx["drone"], 43.0, db(-22), 43.0, C.END, 3.0, 2.5, loop=True)
put(S, fx["heart"], 43.8, db(-20), 43.8, C.FILM_END + 0.5, 2.0, 0.8, loop=True)
put(S, fx["hit"], 43.35, db(-12))
put(S, fx["hit"], C.FILM_END - 0.3, db(-10))
# voices + ducking
V = np.zeros(N, np.float32)
duck = np.zeros(N, np.float32)
for a, b, who, text, f in C.LINES:
    x = load(os.path.join(HERE, getattr(C, "VDIR", "vt"), f + ".wav"))
    g = db(-1.5) if who != "me" else db(-0.5)
    put(V, x, a, g)
    i0, i1 = int((a - 0.15) * SR), int((a + len(x) / SR + 0.15) * SR)
    duck[max(0, i0):i1] = 1
k = int(0.12 * SR)
duck = np.convolve(duck, np.ones(k) / k, mode="same")
Sd = S * (1 - duck * (1 - db(-13)))
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)


def save(x, name):
    x = x[: int(C.END * SR)]
    x = x / max(1.0, np.abs(x).max() / 0.95)
    p = os.path.join(HERE, "out", name)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ac", "2", p],
                   input=x.astype(np.float32).tobytes(), check=True)
    print(p)


save(V + Sd, "cp_mix.wav")
save(S, "cp_sfx.wav")
