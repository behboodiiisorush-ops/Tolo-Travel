# Sound for the fight Short: only the original strike sounds (gated), synthesized impact layers,
# a synthesized crowd (murmur, cheers, claps, whistles), whooshes into the replays.
import numpy as np, scipy.signal as ss, scipy.io.wavfile as wf, subprocess
from timeline import TL, NF, HITS, EST, STRIKES_SRC, SLOW_HITS, FPS, SFPS, EDIT

SR = 48000
N = int(NF / FPS * SR) + SR
rng = np.random.default_rng(3)
L = np.zeros(N); R = np.zeros(N)


def T(f):
    return int(f / FPS * SR)


def add(sig, at, gain=1.0, pan=0.0):
    at = int(at)
    if at >= N:
        return
    if at < 0:
        sig = sig[-at:]; at = 0
    n = min(len(sig), N - at)
    L[at:at + n] += sig[:n] * gain * (1 - pan) ** .5 * 1.0
    R[at:at + n] += sig[:n] * gain * (1 + pan) ** .5 * 1.0


def bp(x, lo, hi, order=2):
    b, a = ss.butter(order, [lo, hi], 'band', fs=SR)
    return ss.lfilter(b, a, x)


def lp(x, hi, order=2):
    b, a = ss.butter(order, hi, 'low', fs=SR)
    return ss.lfilter(b, a, x)


def env(n, att, dec):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(att, 1e-4)) * np.exp(-t / dec)


# ---------- original sound: keep only the strikes -------------------------------------
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'src/fight.mov', '-vn', '-ac', '2', '-ar', str(SR),
                'audio/orig48.wav'], check=True)
sr, o = wf.read('audio/orig48.wav'); o = o.astype(np.float32) / 32768
b, a = ss.butter(2, 90, 'high', fs=SR); o = ss.lfilter(b, a, o, axis=0)
gate = np.zeros(len(o))
for t, k in STRIKES_SRC:
    i0 = int((t - .06) * SR); n = int(.42 * SR)
    g = np.concatenate([np.linspace(0, 1, int(.012 * SR)), np.ones(int(.12 * SR)),
                        np.exp(-np.arange(n) / (0.09 * SR))])
    g = g[:max(0, min(len(g), len(gate) - i0))]
    gate[i0:i0 + len(g)] = np.maximum(gate[i0:i0 + len(g)], g)
og = o * gate[:, None] * 2.2

of = 0
for e in EDIT:
    if e[0] == 'seg':
        s0 = int(e[1] / SFPS * SR); s1 = int((e[2] + 1) / SFPS * SR)
        seg = og[s0:s1]
        L[T(of):T(of) + len(seg)] += seg[:, 0][:N - T(of)]
        R[T(of):T(of) + len(seg)] += seg[:, 1][:N - T(of)]
        of += e[2] - e[1] + 1
    elif e[0] == 'slow':
        of += int(round((e[2] - e[1]) * e[3]))
    else:
        of += e[1]


# ---------- synthesized impacts -----------------------------------------------------------
def impact(F, kick, slow=1.0):
    n = int(.6 * slow * SR); t = np.arange(n) / SR
    f0 = (62 if kick else 80) / slow
    ph = 2 * np.pi * np.cumsum(f0 * (1 + 1.2 * np.exp(-t / (.02 * slow)))) / SR
    thump = np.sin(ph) * env(n, .001, .14 * slow)
    crack = bp(rng.normal(size=n), 1200 / slow, min(7000 / slow, 20000), 2) * env(n, .0005, .03 * slow)
    slap = bp(rng.normal(size=n), 250 / slow, 2200 / slow, 2) * env(n, .001, .07 * slow)
    s = thump * 1.0 + crack * (1.6 if not kick else 1.1) + slap * 1.3
    return np.tanh(s * 1.4) * (F / 5500) * .55


for f, k in HITS:
    kind = STRIKES_SRC[k][1]
    add(impact(EST[k]['F'], kind in ('LK', 'MK', 'KN')), T(f) - int(.005 * SR), 1.0, rng.uniform(-.2, .2))

# slow-motion impacts: deep, long, with a boom
for f, k, part in SLOW_HITS:
    add(impact(EST[k]['F'], True, slow=2.4), T(f), 1.3)
    n = int(2.2 * SR); t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(48 * np.exp(-t / 1.5) + 28) / SR) * env(n, .003, .6)
    add(boom, T(f), .65 if part != 'hook' else .45)


# ---------- whooshes into slow-mo / end -------------------------------------------------------
def whoosh(dur=.7, rev=False):
    n = int(dur * SR); t = np.linspace(0, 1, n)
    x = rng.normal(size=n)
    out = np.zeros(n); step = 2048
    for i in range(0, n, step):
        c = 300 + 5000 * (t[i] ** 2)
        seg = bp(x[i:i + step], c * .6, min(c * 1.6, 20000), 2)
        out[i:i + len(seg)] = seg
    e = np.sin(np.pi * t) ** 2 if not rev else t ** 3
    return out * e * .5


parts_start = {}
for i, d in enumerate(TL):
    if i == 0 or d['part'] != TL[i - 1]['part']:
        parts_start.setdefault(d['part'], []).append(i)
for p in ('replay1', 'replay2', 'end'):
    for s in parts_start.get(p, []):
        add(whoosh(.6, rev=True), T(s) - int(.6 * SR), .9)
        add(whoosh(.8), T(s), .4)
# hook: heartbeat
for i in range(3):
    n = int(.35 * SR); t = np.arange(n) / SR
    hb = np.sin(2 * np.pi * 50 * t) * env(n, .004, .08)
    add(hb, T(4 + i * 16), .8); add(hb, T(4 + i * 16) + int(.22 * SR), .55)


# ---------- crowd ------------------------------------------------------------------------
def murmur(n):
    """crowd bed: many band-limited noise 'voices' with syllable-rate wobble."""
    out = np.zeros(n); t = np.arange(n) / SR
    for v in range(24):
        f1 = rng.uniform(350, 900); f2 = rng.uniform(1000, 2400)
        x = rng.normal(size=n)
        y = bp(x, f1 * .8, f1 * 1.25) + .6 * bp(x, f2 * .85, f2 * 1.15)
        rate = rng.uniform(2.5, 6)
        am = np.clip(np.sin(2 * np.pi * rate * t + rng.uniform(0, 6)) + rng.uniform(-.2, .6), 0, None)
        am = lp(am, 12)
        out += y * am
    return out / 24


def cheer(dur, pitch_up=1.0, nvoices=26):
    """'ohhh / yeah' swell: sawtooth voices through vowel formants."""
    n = int(dur * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    for v in range(nvoices):
        st = rng.uniform(0, .25)
        f0 = rng.uniform(140, 330) * pitch_up
        glide = 1 + .25 * np.minimum(1, t / .3) * np.exp(-np.maximum(0, t - .4) / 1.0)
        vib = 1 + .02 * np.sin(2 * np.pi * rng.uniform(4, 7) * t)
        ph = np.cumsum(f0 * glide * vib) / SR
        saw = 2 * (ph % 1) - 1
        F1, F2 = [(750, 1200), (600, 1000), (500, 1700), (700, 1100)][v % 4]
        y = bp(saw, F1 * .85, F1 * 1.2) * 1.2 + bp(saw, F2 * .88, F2 * 1.15) * .8
        y += .25 * bp(rng.normal(size=n), 900, 3000)
        e = np.clip((t - st) / .12, 0, 1) * np.exp(-np.maximum(0, t - st - .25) / (dur * .35))
        out += y * e * rng.uniform(.6, 1)
    return out / nvoices * 3


def claps(dur, rate):
    n = int(dur * SR); out = np.zeros(n)
    k = int(rate * dur)
    for _ in range(k):
        p = int(rng.uniform(0, n - 3000))
        m = 1800
        c = bp(rng.normal(size=m), rng.uniform(900, 1500), rng.uniform(2500, 4500)) * env(m, .0003, .009)
        out[p:p + m] += c * rng.uniform(.4, 1)
    fade = np.minimum(1, np.linspace(0, 6, n)) * np.minimum(1, np.linspace(dur / .7, 0, n))
    return out * fade


def whistle(dur=.7):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 2600 + 500 * np.minimum(1, t / .15) - 300 * np.maximum(0, t - .4)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + .15 * rng.normal(size=n)
    return lp(s, 6000) * env(n, .03, .35) * .25


mur = murmur(N)
lvl = np.full(N, .55)
add(mur * lvl, 0, .55, -.1)
add(np.roll(mur, SR // 3) * lvl, 0, .45, .15)

for f, k in HITS:
    F = EST[k]['F']; big = F > 4500
    c = cheer(2.2 if big else 1.5, 1.1 if big else 1.0)
    add(c, T(f) + int(.12 * SR), .55 * (F / 5500) ** 1.2, rng.uniform(-.4, .4))
    add(claps(1.6, 30 if big else 14), T(f) + int(.3 * SR), .35, rng.uniform(-.3, .3))
    if big and rng.random() < .6:
        add(whistle(), T(f) + int(rng.uniform(.25, .6) * SR), .9, rng.uniform(-.7, .7))
for f, k, part in SLOW_HITS:
    if part != 'hook':
        add(cheer(3.0, 1.15, 34), T(f) + int(.3 * SR), .7, 0)
        add(claps(2.5, 40), T(f) + int(.5 * SR), .4)
# end: big cheer + applause
for s in parts_start.get('end', []):
    add(cheer(4.2, 1.2, 40), T(s), .9)
    add(claps(4.4, 60), T(s) + int(.2 * SR), .55)
    add(whistle(.9), T(s) + int(.5 * SR), 1.0, -.5)
    add(whistle(.8), T(s) + int(1.1 * SR), .9, .6)
    n = int(2.5 * SR); t = np.arange(n) / SR
    add(np.sin(2 * np.pi * np.cumsum(55 * np.exp(-t / 1.2) + 30) / SR) * env(n, .002, .7), T(s), .8)

# ---------- low arena drum pulse (quiet, keeps the pace) ------------------------------------
beat = 60 / 96
t0 = parts_start['seg'][0] / FPS
x = t0
while x < NF / FPS - 4.5:
    n = int(.5 * SR); t = np.arange(n) / SR
    d = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t / .05) + 48) / SR) * env(n, .002, .16)
    add(d, int(x * SR), .22)
    x += beat

# ---------- mix -----------------------------------------------------------------------------
mix = np.stack([L, R], 1)[:int(NF / FPS * SR)]
mix = np.tanh(mix * 1.1) * .9
wf.write('audio/mix.wav', SR, (mix * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'audio/mix.wav', '-af', 'loudnorm=I=-13:TP=-1.0:LRA=9',
                '-ar', str(SR), 'audio/final.wav'], check=True)
print('audio ok', mix.shape[0] / SR)
