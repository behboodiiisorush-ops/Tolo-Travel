"""Synthesised sound for «آتش: اولین جرقه» (no voices): effects + a quiet score, 85 s, 48 kHz stereo.
    out/fire_sfx.wav    effects + music
    out/fire_mix.wav    + the narrator (out/fire_voice.wav from voice.py), music ducked under the voice
"""
import math, os, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SR, TOTAL = 48000, 85.0
N = int(SR * TOTAL)
rng = np.random.default_rng(11)
FX = np.zeros((2, N))
MU = np.zeros((2, N))
STRIKES = [48.29, 48.83, 49.67, 50.0, 50.17, 50.92, 51.5, 51.83, 52.13, 52.58, 53.67, 53.88, 54.21]
T_STRIKE, GRAB = 10.6, 22.92


def tt(n):
    return np.arange(n) / SR


def noise(n):
    return rng.standard_normal(n)


def band(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def norm(x):
    m = np.max(np.abs(x))
    return x / m if m > 0 else x


def env(n, a=0.01, r=0.3):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def curve(points):
    ts, vs = zip(*points)
    return np.interp(tt(N), ts, vs)


def put(buf, x, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N:
        return
    x = x[: N - i]
    buf[0, i:i + len(x)] += x * gain * math.sqrt((1 - pan) / 2)
    buf[1, i:i + len(x)] += x * gain * math.sqrt((1 + pan) / 2)


# ---------------------------------------------------------------- effects

def crackle(level):
    """Fire: soft roar + random pops, loudness follows level(t) (array 0..1)."""
    roar = band(noise(N), 60, 900) * 0.25
    pops = np.zeros(N)
    pop = band(noise(int(0.012 * SR)), 800, 7000) * np.exp(-tt(int(0.012 * SR)) * 400)
    for _ in range(int(TOTAL * 22)):
        i = rng.integers(0, N - len(pop))
        pops[i:i + len(pop)] += pop * rng.uniform(0.2, 1.0)
    return (roar + pops) * level


def thunder(length, crack=True):
    n = int(length * SR)
    t = tt(n)
    x = band(noise(n), 25, 300) * np.exp(-t * 1.2) * (1 + 0.6 * np.sin(2 * np.pi * 1.7 * t))
    if crack:
        x += 1.6 * band(noise(n), 300, 6000) * np.exp(-t * 18)
    return norm(x) * env(n, 0.005, 1.0)


def growl(length=1.4, f0=70):
    n = int(length * SR)
    t = tt(n)
    f = f0 * (1 + 0.1 * np.sin(2 * np.pi * 2.3 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1) - 1
    return norm(band(saw * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) + 0.5 * noise(n), 60, 700)) * env(n, 0.3, 0.6)


def steps(t0, t1, rate, gain, pan=0.0):
    st = band(noise(int(0.09 * SR)), 80, 2200) * np.exp(-tt(int(0.09 * SR)) * 40)
    t = t0
    while t < t1:
        put(FX, st, t, gain * rng.uniform(0.6, 1.0), pan)
        t += 1.0 / rate * rng.uniform(0.9, 1.1)


def clack():
    n = int(0.25 * SR)
    t = tt(n)
    x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((1850, 40), (2930, 55), (4100, 70)))
    return norm(x + 1.5 * band(noise(n), 1000, 8000) * np.exp(-t * 90))


def sparkle():
    n = int(0.4 * SR)
    x = np.zeros(n)
    for _ in range(14):
        i = rng.integers(0, n - 200)
        x[i:i + 200] += band(noise(200), 5000, 12000) * rng.uniform(0.2, 1)
    return x * np.exp(-tt(n) * 6)


def whoosh(length=1.2, lo=100, hi=1500):
    n = int(length * SR)
    t = tt(n)
    return norm(band(noise(n), lo, hi)) * np.sin(np.pi * t / length) ** 2


def build_fx():
    t = tt(N)
    # night: crickets + low wind in A, D, G, H; dawn wind in C
    night = curve([(0, 1), (8.0, 1), (8.6, 0.2), (16, 0.2), (16.5, 0), (26, 0), (26.6, 1), (36, 1), (36.6, 0.5),
                   (48, 0.5), (48.3, 0.25), (58, 0.25), (58.6, 0.8), (85, 0.8)])
    cr = band(noise(N), 3800, 5200) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * t))) * \
        (0.5 + 0.5 * np.sin(2 * np.pi * 0.6 * t) ** 2)
    FX[0] += cr * night * 0.05
    FX[1] += np.roll(cr, 9000) * night * 0.05
    wind = curve([(0, 0.35), (8, 0.35), (9, 0.9), (16, 1.0), (16.5, 0.5), (26, 0.45), (26.5, 0.3), (36, 0.3),
                  (36.5, 0.12), (58, 0.12), (70, 0.2), (74, 0.6), (80, 0.5), (85, 0.2)])
    w = band(noise(N), 80, 600) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * t))
    FX[0] += w * wind * 0.12
    FX[1] += np.roll(w, 20000) * wind * 0.12
    # A: something growls in the dark
    put(FX, growl(1.6, 62), 2.6, 0.35, -0.6)
    put(FX, growl(1.2, 75), 5.8, 0.28, 0.6)
    # B: storm, distant rumble at the first flash, the strike, the tree catches
    put(FX, thunder(4.0, crack=False), 9.15, 0.5, -0.2)
    put(FX, thunder(5.5), T_STRIKE, 1.0, 0.1)
    put(FX, whoosh(1.6, 80, 900), T_STRIKE + 0.2, 0.5)
    rain = band(noise(N), 1500, 9000) * curve([(0, 0), (8.5, 0), (10, 0.5), (15.5, 0.5), (16.3, 0)])
    FX[0] += rain * 0.06
    FX[1] += np.roll(rain, 3000) * 0.06
    # fire level over the film
    lvl = curve([(0, 0), (T_STRIKE, 0), (T_STRIKE + 0.5, 0.5), (16, 1.0), (16.3, 0.35), (22.9, 0.35), (23.2, 0.6),
                 (26, 0.6), (26.3, 0.55), (36, 0.55), (36.3, 0.8), (48, 0.8), (48.3, 0.0), (54.0, 0.0), (55.5, 0.45),
                 (58, 0.6), (58.3, 0.75), (70, 0.75), (72, 0.3), (80, 0.15), (80.6, 0)])
    c = crackle(lvl)
    FX[0] += c * 0.35
    FX[1] += np.roll(c, 4000) * 0.35
    # C: bare feet on dry ground, then the branch comes up
    steps(16.4, 20.6, 1.9, 0.22, 0.1)
    put(FX, whoosh(0.9, 150, 2500), GRAB - 0.2, 0.35)
    # D: walking with the torch; the eyes back away (low growls, rustle)
    steps(26.2, 35.8, 1.8, 0.2)
    steps(26.4, 35.8, 1.6, 0.13, 0.4)
    steps(26.6, 35.8, 2.2, 0.1, -0.4)
    for i in range(6):
        a = 27.5 + i * 0.9
        pan = -0.7 if i % 2 == 0 else 0.7
        put(FX, growl(1.0, 80 + 8 * i), a, 0.18, pan)
        put(FX, band(noise(int(0.7 * SR)), 300, 3000) * env(int(0.7 * SR), 0.1, 0.4), a + 0.4, 0.06, pan)
    # E: meat sizzling over the pit
    siz = band(noise(int(12 * SR)), 3000, 9000) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * tt(int(12 * SR))))
    put(FX, siz * env(len(siz), 0.8, 1.0), 36.1, 0.05, -0.3)
    # F: stone on stone, sparks, the tinder catches
    for s in STRIKES:
        put(FX, clack(), s, 0.55, rng.uniform(-0.2, 0.2))
        put(FX, sparkle(), s + 0.02, 0.25)
    put(FX, whoosh(1.4, 100, 1200), 54.0, 0.4)
    # H: wind swell as the camera rises, distant fires
    put(FX, whoosh(6.0, 60, 500), 70.5, 0.25)
    # card: last embers
    put(FX, sparkle(), 80.3, 0.12)


# ---------------------------------------------------------------- score

def pad(freqs, length, gain):
    n = int(length * SR)
    t = tt(n)
    x = np.zeros(n)
    for f in freqs:
        for det in (-0.6, 0.6):
            ff = f + det
            x += np.sin(2 * np.pi * ff * t) + 0.3 * np.sin(2 * np.pi * 2 * ff * t) + 0.12 * np.sin(2 * np.pi * 3 * ff * t)
    return norm(x) * env(n, length * 0.35, length * 0.4) * gain


def drum(size=1.0):
    n = int(0.9 * SR)
    t = tt(n)
    f = 70 * np.exp(-t * 3) + 48
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)
    return norm(x + 0.3 * band(noise(n), 100, 900) * np.exp(-t * 30)) * size


def build_music():
    A, C, D, E, F, G = 110.0, 130.81, 146.83, 164.81, 174.61, 196.0
    chords = [  # (start, length, notes): A minor drone that slowly opens up towards the end
        (0.0, 9.0, (A / 2, A, E)), (8.0, 9.0, (F / 2, A, C)), (16.0, 10.5, (A / 2, A, E, C * 2)),
        (25.5, 11.0, (D / 2, D, A, F)), (36.0, 12.5, (F / 2, F, A, C * 2)), (47.5, 11.0, (E / 2, E, G * 1.0, D * 2)),
        (58.0, 12.5, (A / 2, A, C * 2, E)), (69.5, 11.5, (C / 2, G, C * 2, E * 2)), (80.0, 5.0, (A / 2, A, E, C * 2)),
    ]
    for t0, ln, notes in chords:
        put(MU, pad(notes, ln, 0.5), t0, 1.0)
    # a soft frame drum walks with her in D and returns in the last shot
    t = 26.0
    while t < 35.8:
        put(MU, drum(0.6), t, 0.5, -0.1)
        put(MU, drum(0.35), t + 0.55, 0.35, 0.1)
        t += 1.1
    t = 70.0
    while t < 79.5:
        put(MU, drum(0.5 + 0.05 * (t - 70)), t, 0.55)
        t += 1.1
    # a high bell-like note on the big moments: the strike, the pick-up, the first spark that catches, the end
    for t0, f in ((T_STRIKE, 880.0), (GRAB, 659.25), (54.0, 880.0), (78.6, 1318.5)):
        n = int(3.0 * SR)
        x = (np.sin(2 * np.pi * f * tt(n)) + 0.4 * np.sin(2 * np.pi * 2.76 * f * tt(n))) * np.exp(-tt(n) * 1.5)
        put(MU, x, t0, 0.12)
    MU[:] *= curve([(0, 0), (1.5, 1), (78, 1), (85, 0.4)])
    MU[:, -int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))


def load_voice():
    p = os.path.join(HERE, "out", "fire_voice.wav")
    if not os.path.exists(p):
        return None
    with wave.open(p) as w:
        v = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).T / 32767.0
    out = np.zeros((2, N))
    out[:, :min(N, v.shape[1])] = v[:, :N]
    return out


def write(path, x):
    x = x / (max(1e-9, np.max(np.abs(x))) / 0.89)
    pcm = (np.clip(x.T, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print(path)


def main():
    build_fx()
    build_music()
    fx = FX / np.max(np.abs(FX))
    mu = MU / np.max(np.abs(MU))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    write(os.path.join(HERE, "out", "fire_sfx.wav"), fx * 0.7 + mu * 0.35)
    v = load_voice()
    if v is not None:
        e = np.abs(v[0])
        win = int(0.3 * SR)
        e = np.convolve(e, np.ones(win) / win, "same")
        duck = 1.0 - 0.55 * np.clip(e / (e.max() * 0.15), 0, 1)
        write(os.path.join(HERE, "out", "fire_mix.wav"), v * 1.0 + (fx * 0.42 + mu * 0.26) * duck)


if __name__ == "__main__":
    main()
