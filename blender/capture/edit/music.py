"""A short modern house/lo-fi beat for the reel (synthesised, no samples): 120 bpm, 8 bars = 16 s + 1 s tail.
Kick on every beat, clap on 2 and 4, off-beat hats, sub bass, minor-7th chord stabs, a riser into bar 3,
vinyl crackle. -> out/music.wav"""
import os, wave
import numpy as np
SR, BPM = 48000, 120
BEAT = 60 / BPM
BARS = 8
TOTAL = BARS * 4 * BEAT + 1.0
N = int(TOTAL * SR)
rng = np.random.default_rng(3)
L = np.zeros(N); R = np.zeros(N)
t_ = lambda n: np.arange(n) / SR


def put(x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    x = x[:max(0, N - i)]
    L[i:i + len(x)] += x * g * (1 - pan) ** 0.5
    R[i:i + len(x)] += x * g * (1 + pan) ** 0.5


def kick():
    n = int(0.45 * SR); t = t_(n)
    f = 45 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * 1.2


def clap():
    n = int(0.25 * SR); t = t_(n)
    x = rng.standard_normal(n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR); X[(fr < 900) | (fr > 6000)] = 0
    x = np.fft.irfft(X, n)
    env = np.exp(-t * 22) + 0.6 * np.exp(-((t - 0.012) * 300) ** 2) + 0.5 * np.exp(-((t - 0.024) * 300) ** 2)
    return x / np.abs(x).max() * env * 0.5


def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR); t = t_(n)
    x = rng.standard_normal(n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR); X[fr < 7000] = 0
    x = np.fft.irfft(X, n)
    return x / np.abs(x).max() * np.exp(-t * (14 if open_ else 70)) * 0.25


def chord(freqs, dur):
    n = int(dur * SR); t = t_(n)
    x = sum(np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 5 * t)) + 0.35 * np.sin(4 * np.pi * f * t) for f in freqs)
    env = np.minimum(1, t / 0.01) * np.exp(-t * 3.2)
    return x / len(freqs) * env * 0.35


def bass(f, dur):
    n = int(dur * SR); t = t_(n)
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    return x * np.minimum(1, t / 0.005) * np.exp(-t * 1.5) * 0.55


# progression (one chord per bar): Am7 - Fmaj7 - Cmaj7 - G6, twice
CH = [(220.0, 261.63, 329.63, 392.0), (174.61, 220.0, 261.63, 329.63), (261.63, 329.63, 392.0, 493.88),
      (196.0, 246.94, 293.66, 329.63)]
BASS = [55.0, 43.65, 65.41, 49.0]
for bar in range(BARS):
    t0 = bar * 4 * BEAT
    c = CH[bar % 4]
    for st in (0, 1.5, 2.5):                     # syncopated stabs
        put(chord(c, 0.6), t0 + st * BEAT, 1.0, 0.15)
    for st, d in ((0, 1.4), (1.5, 0.9), (2.5, 1.3)):
        put(bass(BASS[bar % 4], d * BEAT), t0 + st * BEAT, 1.0)
    full = bar >= 1                              # bar 1 is the intro (no kick)
    for b in range(4):
        tb = t0 + b * BEAT
        if full:
            put(kick(), tb, 1.0)
        put(hat(), tb + BEAT / 2, 1.0, 0.3)
        if full and b in (1, 3):
            put(clap(), tb, 1.0, -0.1)
        if bar >= 2 and b == 3:
            put(hat(True), tb + BEAT / 2, 0.8, 0.3)
# riser + reverse cymbal into bar 2 (the drop at 4 s)
n = int(2 * BEAT * SR); t = t_(n)
x = rng.standard_normal(n)
put(x * (t / t[-1]) ** 2.5 * 0.12, 4 * 4 * BEAT / 2 - 2 * BEAT if False else 2 * BEAT, 1.0)
# vinyl crackle
crk = np.zeros(N)
for i in rng.integers(0, N - 50, int(TOTAL * 30)):
    crk[i:i + 30] += rng.standard_normal(30) * rng.uniform(0.02, 0.08)
L += crk; R += crk
# sidechain-ish pump on the pads/bass from the kick
pump = np.ones(N)
for bar in range(1, BARS):
    for b in range(4):
        i = int((bar * 4 + b) * BEAT * SR)
        k = int(0.25 * SR)
        pump[i:i + k] = np.minimum(pump[i:i + k], 0.45 + 0.55 * np.linspace(0, 1, k) ** 0.6)
L *= pump; R *= pump
out = np.stack([L, R], 1)
fade = int(1.0 * SR)
out[-fade:] *= np.linspace(1, 0, fade)[:, None]
out /= np.abs(out).max() / 0.9
os.makedirs("out", exist_ok=True)
with wave.open("out/music.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("out/music.wav", round(TOTAL, 1), "s")
