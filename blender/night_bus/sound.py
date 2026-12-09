"""Sound for «قانون‌ها — اتوبوس شب»: ambience, brakes, police siren coming closer, megaphone voice, phone ping,
heartbeat, and a tension score that tightens with the film. Voices: the user's picks (ElevenLabs, voices/).
    out/night_bus_mix.wav   full mix (voices + sfx + music)
    out/night_bus_sfx.wav   sfx + music only
Times follow captions.py.
"""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, END  # noqa: E402

SR = 48000
N = int(SR * END)
rng = np.random.default_rng(7)
T = np.arange(N) / SR

# voices: (file, start time, gain, megaphone?)
VOICES = [("arian_1a.mp3", 1.30, 0.9, False), ("cop_a.mp3", 3.05, 1.0, True), ("arian_2a.mp3", 8.40, 0.9, False)]


def tt(n):
    return np.arange(n) / SR


def noise(n):
    return rng.standard_normal(n)


def band(x, lo, hi):
    f = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    f[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(f, len(x))


def norm(x):
    m = np.abs(x).max()
    return x / m if m > 0 else x


def smooth(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


L = np.zeros(N)
R = np.zeros(N)


def put(x, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N:
        return
    x = x[: N - i] * gain
    L[i:i + len(x)] += x * (1 - max(0, pan))
    R[i:i + len(x)] += x * (1 + min(0, pan))


def load(path):
    a = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(a, dtype=np.float32).astype(np.float64)


def megaphone(x):
    """Outside loudspeaker: band-limited, clipped, a short slap echo off the bus, muffled by the glass."""
    y = band(x, 350, 3200)
    y = np.tanh(norm(y) * 3.5) * 0.8
    d = int(0.085 * SR)
    y = y + 0.35 * np.pad(y, (d, 0))[: len(y)] + 0.18 * np.pad(y, (2 * d, 0))[: len(y)]
    return band(y, 300, 2600)


def bus_ambience():
    """Engine idle rumble that drops when the bus brakes, road noise, a faint air vent hiss."""
    run = 1 - smooth(0.9, 1.6, T)                       # moving until ~1.2 s
    eng_f = 38 + 10 * run
    ph = 2 * np.pi * np.cumsum(eng_f) / SR
    eng = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * (0.06 + 0.04 * run)
    road = band(noise(N), 60, 700) * 0.05 * run
    vent = band(noise(N), 2500, 7000) * 0.006
    return eng + road + vent


def brake():
    n = int(1.1 * SR)
    t = tt(n)
    f = 2400 - 500 * t
    sq = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-((t - 0.45) ** 2) / 0.08) * 0.25
    hiss = band(noise(n), 1500, 8000) * np.exp(-((t - 0.95) ** 2) / 0.01) * 0.5   # air brake release
    return sq + hiss


def thud(size=1.0):
    n = int(0.6 * SR)
    t = tt(n)
    return (np.sin(2 * np.pi * 55 * t) * np.exp(-t * 9) + 0.4 * band(noise(n), 80, 900) * np.exp(-t * 30)) * size


def siren(t0, t1):
    """Wail that comes from far (quiet, dull) to right outside the window (loud, bright)."""
    n = int((t1 - t0) * SR)
    t = tt(n)
    f = 700 + 450 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.55 * t - 1.2))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    near = smooth(0, 2.2, t)
    far = band(x, 200, 1200)
    x = far * (1 - near) + x * near
    return x * (0.03 + 0.12 * near) * np.minimum(1, (t1 - t0 - t) / 0.3)


def ping():
    n = int(0.6 * SR)
    t = tt(n)
    return (np.sin(2 * np.pi * 1318 * t) * np.exp(-t * 9) + 0.6 * np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 7)
            * (t > 0.09)) * 0.25


def buzz(length=0.5):
    n = int(length * SR)
    t = tt(n)
    on = ((t % 0.25) < 0.17).astype(float)
    return band(np.sign(np.sin(2 * np.pi * 160 * t)), 100, 2000) * on * 0.08


def heartbeat(t0, t1, bpm0, bpm1, gain):
    t = t0
    while t < t1:
        u = (t - t0) / (t1 - t0)
        g = gain * (0.5 + 0.5 * u)
        for dt, k in ((0, 1.0), (0.16, 0.7)):
            n = int(0.25 * SR)
            tb = tt(n)
            put(np.sin(2 * np.pi * 48 * tb) * np.exp(-tb * 22) * k, t + dt, g)
        t += 60 / (bpm0 + (bpm1 - bpm0) * u)


def score():
    """Tension music: low drone from the stop; pulsing strings that speed up as the police get closer;
    after the message a rising shepard-like whine and ticking; hit + cut at the last line."""
    m = np.zeros(N)
    # low drone (minor second rub) grows through the film
    dr = smooth(1.0, 3.0, T) * (0.06 + 0.06 * smooth(5.5, 9.0, T))
    m += dr * (np.sin(2 * np.pi * 55 * T) + 0.7 * np.sin(2 * np.pi * 58.3 * T) + 0.3 * np.sin(2 * np.pi * 110 * T))
    # pulsing ostinato: rate rises with the siren approach, then with the message
    rate = 2.0 + 2.5 * smooth(2.8, 5.0, T) + 2.5 * smooth(5.6, 8.4, T)
    ph = np.cumsum(rate) / SR
    pulse = np.exp(-((ph % 1.0)) * 10)
    tone = np.sin(2 * np.pi * 220 * T) + 0.5 * np.sin(2 * np.pi * 233 * T)
    m += pulse * tone * 0.05 * smooth(2.6, 3.4, T) * (1 - smooth(8.35, 8.45, T))
    # rising whine after the phone message
    f = 600 * 2 ** (smooth(5.6, 8.4, T) * 1.0)
    m += np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.025 * smooth(5.6, 6.5, T) * (1 - smooth(8.35, 8.45, T))
    # ticking clock
    tick = np.zeros(N)
    for k in np.arange(5.8, 8.35, 0.25):
        i = int(k * SR)
        tick[i:i + 400] += band(noise(400), 3000, 9000) * np.exp(-np.arange(400) / 60)
    m += tick * 0.08
    # silence at 8.4 (the whisper), then a low hit + boom tail at the end
    hit_t = 9.75
    n = N - int(hit_t * SR)
    th = tt(n)
    hit = (np.sin(2 * np.pi * 42 * th) * np.exp(-th * 2.5) + band(noise(n), 40, 400) * np.exp(-th * 4) * 0.6) * 0.35
    m[int(hit_t * SR):] += hit
    return m


def main():
    amb = bus_ambience()
    L[:] += amb
    R[:] += amb
    put(brake(), 0.85, 0.8, 0.1)
    put(thud(1.0), 1.25, 0.6)
    put(siren(2.7, END), 2.7, 1.0, -0.5)          # comes from the left windows (police car)
    put(ping(), 5.55, 0.9, 0.2)
    put(buzz(), 5.6, 0.8, 0.2)
    heartbeat(5.9, 9.7, 78, 120, 0.35)
    sc = score()
    L[:] += sc
    R[:] += sc
    sfx = np.stack([L.copy(), R.copy()], 1)
    for f, t0, g, meg in VOICES:
        v = load(os.path.join(HERE, "voices", f))
        if meg:
            v = megaphone(v)
            put(v * 0.7, t0, g, -0.4)
        else:
            put(norm(v) * 0.75, t0, g, -0.15)       # Arian sits to my right... slightly off-centre
    mix = np.stack([L, R], 1)
    fade = np.minimum(1, np.minimum(T / 0.3, (END - T) / 0.15))[:, None]
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    for name, x in (("night_bus_mix.wav", mix), ("night_bus_sfx.wav", sfx)):
        x = x * fade
        x = x / max(1e-6, np.abs(x).max()) * 0.89
        p = os.path.join(HERE, "out", name)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", p],
                       input=x.astype(np.float64).tobytes(), check=True)
        print(p)


if __name__ == "__main__":
    main()
