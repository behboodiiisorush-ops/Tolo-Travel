"""Synthesised sound effects for «دوباره» (no voices) -> out/again_sfx.wav (film + question card).
Night flat: room tone, the TV, Nina's phone, the flicker and the power cut, the gas hiss, the lighter, the vision,
the knob, the power coming back, the second power cut, the knocks, the empty landing, the knocks again."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "school_pov"))
sys.path.insert(0, HERE)
import sfx as S          # noqa: E402
from captions import END, BEATS as B0  # noqa: E402
B = dict(B0, to_kitchen=37.8)
TOTAL = END + 4.0
S.N = int(TOTAL * S.SR)
S.L = np.zeros(S.N)
S.R = np.zeros(S.N)
SR = S.SR


def ring(length, f=(988, 1480), rate=6.0):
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


def babble(length):
    """A TV voice far away: band-passed noise with a syllable rhythm."""
    n = int(length * SR)
    t = S.tt(n)
    x = S.band(S.noise(n), 250, 2500)
    syl = 0.5 + 0.5 * np.sin(2 * np.pi * 4.3 * t + 2 * np.sin(2 * np.pi * 0.7 * t))
    return S.norm(x * syl ** 2)


def click(gain=1.0):
    n = int(0.06 * SR)
    return S.band(S.noise(n), 1500, 8000) * np.exp(-S.tt(n) * 90) * gain


def hiss(length):
    n = int(length * SR)
    return S.norm(S.band(S.noise(n), 2500, 9000)) * S.env(n, 0.5, 0.2)


def thunk():
    n = int(0.6 * SR)
    t = S.tt(n)
    return S.norm(np.sin(2 * np.pi * 70 * t) * np.exp(-t * 12) + 0.4 * S.band(S.noise(n), 200, 1500) * np.exp(-t * 25))


def doorbell():
    n = int(1.6 * SR)
    t = S.tt(n)
    a = np.sin(2 * np.pi * 659 * t) * np.exp(-t * 3) * (t < 0.7)
    b = np.sin(2 * np.pi * 523 * (t - 0.7)) * np.exp(-(t - 0.7) * 2.5) * (t >= 0.7)
    return S.norm(a + b + 0.3 * np.sin(2 * np.pi * 1318 * t) * np.exp(-t * 6))


def creak(length=1.0):
    n = int(length * SR)
    t = S.tt(n)
    f = 300 + 80 * np.sin(2 * np.pi * 1.3 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 38 * t)))
    return S.norm(S.band(x, 200, 2500)) * S.env(n, 0.1, 0.3)


def whoosh(length=0.6, up=True):
    n = int(length * SR)
    u = S.tt(n) / length
    return S.norm(S.band(S.noise(n), 300, 5000) * (u if up else 1 - u) ** 2)


def build():
    n = S.N
    # room tone + the fridge hum (stops with the power, comes back)
    on = S.curve([(0, 1), (B["dark"], 1), (B["dark"] + 0.05, 0), (B["power_back"], 0), (B["power_back"] + 0.3, 1),
                  (B["dark2"], 1), (B["dark2"] + 0.05, 0), (TOTAL, 0)], n)
    t = S.tt(n)
    hum = (np.sin(2 * np.pi * 50 * t) + 0.5 * np.sin(2 * np.pi * 100 * t)) * 0.012 * on
    room = S.band(S.noise(n), 60, 500) * 0.02
    S.L += hum + room
    S.R += hum + room * 0.95
    # the TV (news murmur, then the weather jingle) until the power goes
    tv = babble(B["dark"]) * 0.05
    S.put(tv * S.env(len(tv), 0.5, 0.05), 0.0, 1.0, 0.45)
    for k, f in enumerate((784, 988, 1175)):
        S.put(S.tone(f, 0.25, 0.4) * S.env(int(0.25 * SR), 0.01, 0.1), B["tv"] - 0.5 + k * 0.18, 0.35, 0.45)
    # Nina's phone
    S.put(ring(B["answer"] - B["ring1"] + 0.1), B["ring1"], 0.35, 0.4)
    # flicker buzz, the power cut
    S.put(S.band(S.noise(int(0.9 * SR)), 100, 800) * 0.5, B["flicker"], 0.3, 0.0)
    S.put(thunk(), B["dark"], 0.6, 0.0)
    # gas hiss in the kitchen (heard once it is quiet), stops at the knob
    S.put(hiss(B["knob"] - 36.0), 36.0, 0.05, -0.3)
    # footsteps: Nina to the kitchen, me after her, me running in, both to the door
    S.footsteps(B["to_kitchen"], B["to_kitchen"] + 5.4, 1.7, 0.18, -0.2)
    S.footsteps(41.6, 43.4, 1.7, 0.22, 0.0)
    S.footsteps(44.6, 45.8, 2.6, 0.3, 0.0)
    S.footsteps(65.8, 67.9, 1.7, 0.2, 0.0)
    # the vision: heartbeat, a whoosh, a white blast that is only a memory
    S.heartbeat(B["vision"] - 0.4, 47.5, 104, 0.32)
    S.put(whoosh(0.5), B["vision"] - 0.45, 0.6)
    S.put(S.tone(60, 1.6, 0.6) * S.env(int(1.6 * SR), 0.01, 1.2), B["vision"], 0.55)
    # the lighter (two dry clicks), my grab, the knob
    for k in (B["lighter"] + 0.6, B["lighter"] + 1.4):
        S.put(click(), k, 0.6, -0.3)
    S.put(S.knock(0.4), B["grab"], 0.3, -0.2)
    S.put(click(1.5), B["knob"] + 0.35, 0.7, -0.2)
    # power comes back, the clock ticks on
    S.put(thunk(), B["power_back"], 0.4, 0.0)
    for k in np.arange(B["clock"] - 1.0, B["clock"] + 3.0, 1.0):
        S.put(click(0.6), k, 0.25, 0.6)
    # the power goes again, someone knocks: I never saw this part
    S.put(S.band(S.noise(int(0.5 * SR)), 100, 800) * 0.5, B["dark2"] - 0.5, 0.25, 0.0)
    S.put(thunk(), B["dark2"], 0.6, 0.0)
    for k in range(3):
        S.put(S.knock(1.0), B["knock1"] + k * 0.32, 0.7, 0.0)
    S.heartbeat(B["knock1"] + 0.6, B["black"], 92, 0.3)
    S.footsteps(B["to_door"], B["to_door"] + 2.0, 1.5, 0.2, 0.0)
    # I open: nobody. I close it.
    S.put(click(), B["open"] - 0.2, 0.45, 0.0)
    S.put(creak(1.0), B["open"], 0.3, 0.0)
    S.put(S.band(S.noise(int(1.5 * SR)), 200, 1200) * 0.05, B["open"] + 0.3, 1.0, 0.0)   # the empty stairwell
    S.put(thunk(), B["close"] + 0.45, 0.5, 0.0)
    # ... and it knocks again
    for k in range(3):
        S.put(S.knock(1.0), B["knock2"] + k * 0.3, 0.85, 0.0)
    S.put(S.tone(55, 2.6, 0.5) * S.env(int(2.6 * SR), 0.01, 2.0), B["black"], 0.6)
    S.put(S.tone(55, 4.0, 0.25) * S.env(int(4.0 * SR), 0.8, 1.5), END, 1.0)
    out = np.stack([S.L, S.R], axis=1)
    out /= max(1e-9, np.max(np.abs(out))) / 0.89
    return out


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    p = os.path.join(HERE, "out", "again_sfx.wav")
    S.write(p, build())
    print(p)
