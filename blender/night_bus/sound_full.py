"""Sound for the full film (captions_full.py): the chosen ElevenLabs voices (voices/), ambience, brakes, sirens,
megaphone, door hiss, the crowd's footsteps, torches, heartbeat, phone pings / ringtone, Kian on the phone,
engine off / on, drive-off, and a tension score that follows the story. -> out/night_bus_full_mix.wav, _sfx.wav
"""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import captions_full as C  # noqa: E402

SR = 48000
DUR = C.END
N = int(SR * DUR)
T = np.arange(N) / SR
rng = np.random.default_rng(7)
L = np.zeros(N)
R = np.zeros(N)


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


def sm(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def put(x, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N or i + len(x) <= 0:
        return
    if i < 0:
        x, i = x[-i:], 0
    x = x[: N - i] * gain
    L[i:i + len(x)] += x * (1 - max(0, pan))
    R[i:i + len(x)] += x * (1 + min(0, pan))


def both(x):
    L[:] += x
    R[:] += x


def load(path):
    a = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(a, dtype=np.float32).astype(np.float64)


def megaphone(x):
    y = np.tanh(norm(band(x, 350, 3200)) * 3.5) * 0.8
    d = int(0.085 * SR)
    y = y + 0.35 * np.pad(y, (d, 0))[: len(y)] + 0.18 * np.pad(y, (2 * d, 0))[: len(y)]
    return band(y, 300, 2600)


def telephone(x):
    return np.tanh(norm(band(x, 400, 3000)) * 1.8) * 0.7


def room(x):
    d = int(0.03 * SR)
    return x + 0.2 * np.pad(x, (d, 0))[: len(x)]


# ----- effects
def brake():
    n = int(1.1 * SR)
    t = tt(n)
    sq = np.sin(2 * np.pi * np.cumsum(2400 - 500 * t) / SR) * np.exp(-((t - 0.45) ** 2) / 0.08) * 0.25
    return sq + band(noise(n), 1500, 8000) * np.exp(-((t - 0.95) ** 2) / 0.01) * 0.5


def thud(size=1.0, f0=55):
    n = int(0.6 * SR)
    t = tt(n)
    return (np.sin(2 * np.pi * f0 * t) * np.exp(-t * 9) + 0.4 * band(noise(n), 80, 900) * np.exp(-t * 30)) * size


def hiss(length=0.9):
    n = int(length * SR)
    t = tt(n)
    return band(noise(n), 1200, 9000) * np.exp(-t * 3.5) * (1 - np.exp(-t * 60)) * 0.5


def click():
    n = int(0.05 * SR)
    return band(noise(n), 1500, 7000) * np.exp(-tt(n) * 120)


def step(heavy=1.0):
    n = int(0.18 * SR)
    t = tt(n)
    return (band(noise(n), 60, 1800) * np.exp(-t * 40) + 0.5 * np.sin(2 * np.pi * 80 * t) * np.exp(-t * 35)) * heavy


def ping():
    n = int(0.6 * SR)
    t = tt(n)
    return (np.sin(2 * np.pi * 1318 * t) * np.exp(-t * 9) + 0.6 * np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 7) * (t > 0.09)) * 0.25


def buzz(length=0.5):
    n = int(length * SR)
    t = tt(n)
    return band(np.sign(np.sin(2 * np.pi * 160 * t)), 100, 2000) * ((t % 0.25) < 0.17) * 0.08


def ringtone(length):
    n = int(length * SR)
    t = tt(n)
    pat = ((t % 2.0) < 1.2) * ((t % 0.2) < 0.13)
    return (np.sin(2 * np.pi * 988 * t) + 0.5 * np.sin(2 * np.pi * 1319 * t)) * pat * 0.12 + buzz(length) * 0.8


def siren_env(t, start, near_at, stop):
    """Wail from far -> near while the police car catches up, then it winds down (pitch drops) and stops once the
    bus has stopped: after that only the lights flash."""
    wind = sm(stop, stop + 0.8, t)                                    # 0 -> 1 while it winds down
    f = (700 + 450 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.55 * (t - start) - 1.2))) * (1 - 0.55 * wind)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    near = sm(start, near_at, t)
    on = (t >= start).astype(float) * (1 - wind)
    far = band(x, 200, 1200)
    return (far * (1 - near) + x * near) * (0.02 + 0.05 * near) * on


def heartbeat(t0, t1, bpm0, bpm1, gain):
    t = t0
    while t < t1:
        u = (t - t0) / (t1 - t0)
        for dt, k in ((0, 1.0), (0.16, 0.7)):
            n = int(0.25 * SR)
            tb = tt(n)
            put(np.sin(2 * np.pi * 48 * tb) * np.exp(-tb * 22) * k, t + dt, gain * (0.5 + 0.5 * u))
        t += 60 / (bpm0 + (bpm1 - bpm0) * u)


def engine():
    """Idle rumble: running, off at 22.8 (driver turns the key), on again 80.4, roaring off at 81.6."""
    moving = 1 - sm(0.9, 1.6, T) + sm(C.DRIVE_OFF, C.DRIVE_OFF + 3, T)
    on = (1 - sm(22.6, 23.0, T)) + sm(80.3, 80.8, T)
    f = 38 + 14 * moving + 10 * sm(C.DRIVE_OFF, C.DRIVE_OFF + 2.0, T) * (1 - sm(C.DRIVE_OFF + 2.5, C.DRIVE_OFF + 5, T))
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * (0.06 + 0.05 * moving) * on
    road = band(noise(N), 60, 700) * 0.05 * np.clip(moving, 0, 1)
    vent = band(noise(N), 2500, 7000) * 0.006 * on
    return e + road + vent


def score():
    m = np.zeros(N)
    tension = (0.3 * sm(1.0, 3.0, T) + 0.2 * sm(20, 24, T) + 0.15 * sm(40, 44, T) + 0.25 * sm(58, 70, T)
               - 0.25 * sm(80.5, 84, T) + 0.3 * sm(96, 104, T))
    dr = tension * 0.18
    m += dr * (np.sin(2 * np.pi * 55 * T) + 0.7 * np.sin(2 * np.pi * 58.3 * T) + 0.3 * np.sin(2 * np.pi * 110 * T))
    rate = 1.5 + 6.0 * np.clip(tension, 0, 1)
    ph = np.cumsum(rate) / SR
    pulse = np.exp(-(ph % 1.0) * 10)
    tone = np.sin(2 * np.pi * 220 * T) + 0.5 * np.sin(2 * np.pi * 233 * T)
    gate = sm(2.6, 3.4, T) * (1 - sm(8.35, 8.45, T) * (1 - sm(10.0, 11.0, T)))
    gate *= 1 - 0.85 * (sm(71.4, 71.6, T) * (1 - sm(79.6, 80.2, T)))        # almost silence while we hide
    m += pulse * tone * 0.05 * gate
    # rising whine at every rule
    for a, b, _, _ in C.PHONE:
        f = 600 * 2 ** (sm(a, b + 1.5, T))
        m += np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.02 * sm(a, a + 0.8, T) * (1 - sm(b + 1.2, b + 1.8, T))
    # ticking while we count the torches
    for k in np.arange(59.5, 71.4, 0.25):
        i = int(k * SR)
        m[i:i + 400] += band(noise(400), 3000, 9000) * np.exp(-np.arange(400) / 60) * 0.08
    # hits: lights out, three torches, drive off, the voice on the phone, the jacket, the end
    for t_hit, g in ((C.LIGHTS_OFF, 0.35), (69.6, 0.45), (C.DRIVE_OFF, 0.3), (101.8, 0.4), (105.6, 0.55), (114.3, 0.6)):
        n = int(3.0 * SR)
        th = tt(n)
        hit = (np.sin(2 * np.pi * 42 * th) * np.exp(-th * 2.0) + band(noise(n), 40, 400) * np.exp(-th * 3.5) * 0.6) * g
        i = int(t_hit * SR)
        m[i:i + n] += hit[: N - i]
    m *= 1 - sm(C.FILM_END + 0.2, C.FILM_END + 1.0, T) * (1 - sm(C.FILM_END + 1.2, C.FILM_END + 2.0, T)) * 0.0
    return m


def main():
    both(engine())
    put(brake(), 0.85, 0.8, 0.1)
    put(thud(1.0), 1.25, 0.6)
    both(siren_env(T, 0.2, 2.2, 3.0))               # stops when the bus has stopped, before the loudspeaker
    put(click() * 2, 22.75, 0.4)                     # key turned
    put(thud(0.6, 40), 23.2, 0.5)                    # the lights clunk off
    for t_ in (C.DOOR_OPEN, C.DOOR_OPEN + 1.0):
        put(hiss(), t_, 0.6, 0.6)
    for t_ in (C.DOOR_CLOSE, C.DOOR_CLOSE - 1.0):
        put(hiss(0.7), t_, 0.5, 0.6)
        put(thud(0.4, 90), t_ + 0.7, 0.4, 0.6)
    put(click() * 2, 40.6, 0.5, 0.5)                 # torch on
    # the crowd's footsteps in the aisle, shuffling, bags
    for t_ in np.arange(42.6, 58.5, 0.21):
        put(step(rng.uniform(0.5, 1.0)), t_ + rng.uniform(-0.05, 0.05), rng.uniform(0.12, 0.3), rng.uniform(-0.6, 0.6))
    for t_ in np.arange(43.0, 57.0, 1.3):
        put(band(noise(int(0.4 * SR)), 400, 4000) * np.exp(-tt(int(0.4 * SR)) * 8) * 0.15, t_ + rng.uniform(0, 0.6), 1.0,
            rng.uniform(-0.5, 0.5))
    for a, b, _, _ in C.PHONE:
        put(ping(), a - 0.05, 0.9, 0.2)
        put(buzz(), a, 0.8, 0.2)
    put(ringtone(C.CALL[1] - C.CALL[0]), C.CALL[0], 0.9, 0.2)
    heartbeat(59.0, 71.4, 80, 128, 0.35)
    heartbeat(71.6, 80.0, 70, 90, 0.5)               # loud while we hide: only my heart
    heartbeat(101.8, 114.5, 90, 130, 0.4)
    put(click(), 69.5, 0.6, 0.7)                     # the third torch
    put(thud(1.2, 45), C.DRIVE_OFF, 0.6)
    sc_ = score()
    both(sc_)
    sfx = np.stack([L.copy(), R.copy()], 1)
    for a, b, who, _, f in C.LINES:
        if not f:
            continue
        v = load(os.path.join(HERE, "voices", f))
        if who == "cop":
            far = 0.6 if a > C.DRIVE_OFF else 1.0
            put(megaphone(v) * 0.7 * far, a - 0.05, 1.0, -0.4)
        elif who == "kian_phone":
            put(telephone(v) * 0.8, a - 0.05, 1.0, 0.5)
        elif who == "officer":
            put(room(norm(v)) * 0.75, a - 0.05, 1.0, 0.4)
        elif who == "driver":
            put(room(norm(v)) * 0.7, a - 0.05, 1.0, -0.3)
        else:
            pan = {"arian": 0.35, "mahsa": -0.1, "kian": -0.5, "me": 0.0}.get(who, 0.0)
            put(norm(v) * 0.75, a - 0.05, 1.0, pan)
    mix = np.stack([L, R], 1)
    fade = np.minimum(1, np.minimum(T / 0.3, (DUR - T) / 0.5))[:, None]
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    for name, x in (("night_bus_full_mix.wav", mix), ("night_bus_full_sfx.wav", sfx)):
        x = x * fade
        x = x / max(1e-6, np.abs(x).max()) * 0.89
        p = os.path.join(HERE, "out", name)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", p],
                       input=x.astype(np.float64).tobytes(), check=True)
        print(p)


if __name__ == "__main__":
    main()
