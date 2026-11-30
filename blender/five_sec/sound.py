"""Synthesised sound effects for «پنج ثانیه بعد» (no voices) -> out/five_sec_sfx.wav (film + question card).
Street ambience, footsteps, the woman's phone, bucket + splash, two cars passing, brakes + bump, doors,
the vision (heartbeat + whoosh), the car that misses Arian, my phone at the end."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "school_pov"))
sys.path.insert(0, HERE)
import sfx as S          # noqa: E402
from captions import END, BEATS  # noqa: E402

TOTAL = END + 4.0
S.N = int(TOTAL * S.SR)
S.L = np.zeros(S.N)
S.R = np.zeros(S.N)
SR = S.SR


def ring(length, f=(880, 1320), rate=6.0):
    """A plain phone ringtone: two-tone bursts."""
    n = int(length * SR)
    t = S.tt(n)
    x = np.zeros(n)
    k = 0.0
    while k < length:
        a, b = int(k * SR), int(min(length, k + 1.0) * SR)
        seg = t[a:b] - t[a]
        tone = np.sin(2 * np.pi * f[0] * seg) + 0.6 * np.sin(2 * np.pi * f[1] * seg)
        tone *= 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * rate * seg))
        x[a:b] += tone * S.env(b - a, 0.01, 0.05)
        k += 1.6
    return S.norm(x)


def engine(length, f0=38, rev=None):
    n = int(length * SR)
    t = S.tt(n)
    f = f0 * (1 + 0.04 * np.sin(2 * np.pi * 0.8 * t)) if rev is None else rev
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.5 + np.sin(2 * ph)
    return S.norm(S.band(x + 0.6 * S.noise(n), 30, 900))


def pass_by(t_close, length=4.0, speed=1.0, gain=0.6, pan_from=-0.6, pan_to=0.6):
    """A car approaching and leaving: loudness and pitch peak at t_close (Doppler-ish)."""
    n = int(length * SR)
    t = S.tt(n) - length / 2
    f = 42 * (1 + 0.12 * speed * -np.tanh(t * 2))
    e = engine(length, rev=f) + 0.8 * S.band(S.noise(n), 300, 3000) * speed     # tyres on asphalt
    vol = 1.0 / (1.0 + (t * 2.2 / speed) ** 2)
    x = S.norm(e * vol) * S.env(n, 0.3, 0.6)
    half = n // 2
    S.put(x[:half], t_close - length / 2, gain, pan_from)
    S.put(x[half:], t_close, gain, pan_to)


def screech(length=1.2, f0=1900):
    n = int(length * SR)
    t = S.tt(n)
    f = f0 + 250 * np.sin(2 * np.pi * 5 * t) + 400 * (1 - t / length)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.6 * S.band(S.noise(n), 1500, 6000)
    return S.norm(x) * S.env(n, 0.03, 0.3)


def bump():
    n = int(0.9 * SR)
    t = S.tt(n)
    thud = np.sin(2 * np.pi * 60 * t) * np.exp(-t * 9)
    crunch = S.band(S.noise(n), 400, 5000) * np.exp(-t * 14)
    glass = S.band(S.noise(n), 4000, 11000) * np.exp(-t * 6) * 0.3
    return S.norm(thud + 0.7 * crunch + glass)


def door():
    n = int(0.4 * SR)
    t = S.tt(n)
    click = S.band(S.noise(n), 1500, 6000) * np.exp(-t * 60)
    return S.norm(click + 0.6 * np.sin(2 * np.pi * 120 * t) * np.exp(-t * 25))


def horn(length=0.9):
    n = int(length * SR)
    t = S.tt(n)
    x = np.sign(np.sin(2 * np.pi * 410 * t)) + np.sign(np.sin(2 * np.pi * 515 * t))
    return S.norm(S.band(x, 300, 3000)) * S.env(n, 0.02, 0.1)


def splash():
    n = int(1.4 * SR)
    t = S.tt(n)
    x = S.band(S.noise(n), 200, 7000) * np.exp(-t * 4) + 0.5 * S.band(S.noise(n), 80, 600) * np.exp(-t * 10)
    for k in range(14):                                     # drops landing after the main splash
        d = S.band(S.noise(int(0.05 * SR)), 1500, 6000) * np.exp(-S.tt(int(0.05 * SR)) * 80)
        i = int(S.rng.uniform(0.25, 1.2) * SR)
        x[i:i + len(d)] += d * S.rng.uniform(0.1, 0.35)
    return S.norm(x)


def whoosh(length=0.6, up=True):
    n = int(length * SR)
    t = S.tt(n) / length
    x = S.band(S.noise(n), 300, 5000) * (t if up else 1 - t) ** 2
    return S.norm(x)


def build():
    n = S.N
    t = S.tt(n)
    # city: low traffic rumble, far voices, the odd bird
    city = S.band(S.noise(n), 40, 400) * 0.05 + S.band(S.noise(n), 600, 2500) * 0.012
    city *= S.curve([(0, 0), (1.0, 1), (BEATS["dark"], 1), (END, 0.3), (TOTAL, 0.0)], n)
    S.L += city
    S.R += city * 0.95
    for k in np.arange(3.0, END - 4, 6.5):
        S.chirp(k + S.rng.uniform(0, 2), 0.05, S.rng.uniform(-0.8, 0.8))
    # our footsteps (two of us) while we walk
    for a, b in ((0.0, 10.4), (17.0, 22.4), (31.0, 36.4)):
        S.footsteps(a, b, 1.8, 0.22, -0.1)
        S.footsteps(a + 0.27, b, 1.8, 0.18, -0.4)
    # the woman's phone on the bench (right)
    S.put(ring(BEATS["answer1"] - BEATS["ring1"] + 0.1, (988, 1480)), BEATS["ring1"], 0.32, 0.5)
    # bucket tips, water falls and splashes on Rezaei
    w = BEATS["water"]
    S.put(S.knock(0.6), w - 0.45, 0.35, 0.4)
    S.put(S.scrape(0.25), w - 0.4, 0.2, 0.4)
    S.put(splash(), w + 0.05, 0.8, 0.35)
    # the two cars pass us, A brakes, B bumps into it
    c = BEATS["crash"]
    pass_by(c - 4.2, 5.0, 1.0, 0.45, -0.7, -0.2)
    pass_by(c - 3.4, 5.0, 1.1, 0.45, -0.7, -0.2)
    S.put(screech(1.3, 1700), c - 1.4, 0.45, -0.25)
    S.put(screech(0.7, 2100), c - 0.6, 0.35, -0.25)
    S.put(bump(), c, 0.9, -0.25)
    S.put(engine(5.0) * S.env(int(5.0 * SR), 0.2, 1.5) * 0.25, c + 0.3, 0.6, -0.25)   # idling
    for k in (BEATS["doors"], BEATS["doors"] + 0.15):
        S.put(door(), k, 0.5, -0.25)
    S.put(horn(0.7), BEATS["doors"] + 3.3, 0.25, -0.5)                             # someone behind honks
    # the vision: a heartbeat and a rising whoosh, then the car that misses Arian
    S.heartbeat(53.6, 63.5, 96, 0.35)
    S.put(whoosh(0.5), BEATS["vision"] - 0.4, 0.6)
    S.put(S.tone(62, 1.4, 0.5) * S.env(int(1.4 * SR), 0.01, 1.0), BEATS["vision"], 0.6)
    cp = BEATS["car_pass"]
    S.put(horn(1.2), cp - 1.3, 0.6, 0.7)
    pass_by(cp, 3.0, 1.6, 0.95, 0.9, -0.9)
    S.put(screech(0.9, 2300), cp - 0.4, 0.25, 0.3)
    S.put(whoosh(0.45, up=False), cp, 0.5, -0.3)
    # quiet after: city fades back, then my phone
    S.put(ring(END - BEATS["ring2"], (880, 1320), 7.0), BEATS["ring2"], 0.5, 0.15)
    S.heartbeat(BEATS["ring2"] + 1.0, END, 84, 0.3)
    S.put(S.tone(55, 4.0, 0.25) * S.env(int(4.0 * SR), 0.8, 1.5), END, 1.0)
    out = np.stack([S.L, S.R], axis=1)
    out /= max(1e-9, np.max(np.abs(out))) / 0.89
    return out


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    p = os.path.join(HERE, "out", "five_sec_sfx.wav")
    S.write(p, build())
    print(p)
