"""Synthesised score + sound design for the «Dojo» edit (no credits used). -> audio/mix.wav"""
import numpy as np, wave, os
from timeline import plan, hits, SHOTS, FPS

SR = 48000
FR = plan(); N = len(FR); DUR = N / FPS + 0.6
L = int(DUR * SR)
t = np.arange(L) / SR
mix = np.zeros((L, 2))
rng = np.random.default_rng(3)

def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); s = sig[:max(0, L - i)] * gain
    mix[i:i + len(s), 0] += s * (1 - pan) ** .5 if pan > 0 else s
    mix[i:i + len(s), 1] += s * (1 + pan) ** .5 if pan < 0 else s

def env(n, a=0.005, d=0.3):
    x = np.arange(n) / SR
    return np.minimum(1, x / a) * np.exp(-x / d)

def lp(x, k):
    """one-pole low pass, k in (0,1]"""
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += k * (x[i] - acc); y[i] = acc
    return y

def lp_fast(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / cutoff) ** 4), len(x))

BEAT = 0.5  # 120 BPM
t_letters = SHOTS[1]['start'] / FPS
t_act = SHOTS[2]['start'] / FPS
t_mtn = SHOTS[5]['start'] / FPS
t_fast = SHOTS[6]['start'] / FPS
t_out = SHOTS[8]['start'] / FPS

# --- pad: A minor, warm saw stack, low-passed
def note(m): return 440 * 2 ** ((m - 69) / 12)
chords = [[57, 60, 64], [53, 57, 60], [48, 55, 60], [55, 59, 62]]
pad = np.zeros(L)
for ci in range(int(DUR / 2) + 1):
    t0 = ci * 2.0; n = int(2.2 * SR); tt = np.arange(n) / SR
    s = np.zeros(n)
    for m in chords[ci % 4]:
        for det in (-0.08, 0.08):
            ph = 2 * np.pi * note(m) * (1 + det / 100) * tt
            s += (2 * ((ph / (2 * np.pi)) % 1) - 1) * 0.5
    s *= np.minimum(1, tt / 0.4) * np.minimum(1, (2.2 - tt) / 0.4)
    i = int(t0 * SR); e = min(L, i + n); pad[i:e] += s[:e - i]
pad = lp_fast(pad, 900) * 0.05
padenv = np.ones(L)
padenv[(t > t_act) & (t < t_mtn)] = 0.6
add(pad * padenv, 0)

# --- sub bass on root
bass = np.zeros(L)
for ci in range(int(DUR / 2) + 1):
    r = chords[ci % 4][0] - 24
    for b in range(4):
        t0 = ci * 2 + b * BEAT
        if t0 < t_letters or t0 > DUR - 1: continue
        n = int(0.45 * SR); tt = np.arange(n) / SR
        s = np.sin(2 * np.pi * note(r) * tt) * env(n, 0.01, 0.25)
        i = int(t0 * SR); e = min(L, i + n); bass[i:e] += s[:e - i]
add(bass, 0, 0.32)

# --- drums
def kick():
    n = int(0.5 * SR); tt = np.arange(n) / SR
    f = 50 + 110 * np.exp(-tt / 0.04)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.18)
def hat(d=0.04):
    n = int(0.15 * SR); s = rng.normal(0, 1, n)
    s = s - lp_fast(s, 7000)
    return s * env(n, 0.001, d)
def snare():
    n = int(0.4 * SR); tt = np.arange(n) / SR
    s = rng.normal(0, 1, n); s = s - lp_fast(s, 1200)
    return s * env(n, 0.001, 0.12) * 0.7 + np.sin(2 * np.pi * 190 * tt) * env(n, 0.001, 0.06) * 0.5
def taiko():
    n = int(1.2 * SR); tt = np.arange(n) / SR
    f = 70 + 40 * np.exp(-tt / 0.05)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.35)
    nz = rng.normal(0, 1, n); nz = lp_fast(nz, 500) * env(n, 0.001, 0.05)
    return s + nz * 0.8

K, Hh, Sn, Tk = kick(), hat(), snare(), taiko()
bt = t_letters
while bt < t_out + 1.0:
    in_mtn = t_mtn <= bt < t_fast
    if in_mtn:   # half-time, taiko
        if round((bt - t_mtn) / BEAT) % 2 == 0: add(Tk, bt, 0.55)
        add(Hh, bt + BEAT / 2, 0.10, 0.3)
    else:
        add(K, bt, 0.75)
        k = round((bt - t_letters) / BEAT)
        if k % 2 == 1 and bt >= t_act: add(Sn, bt, 0.35)
        add(Hh, bt + BEAT / 2, 0.16, -0.3)
        if bt >= t_fast: add(Hh, bt + BEAT / 4, 0.1, 0.3); add(Hh, bt + 3 * BEAT / 4, 0.1, 0.3)
    bt += BEAT

# --- riser into the letters zoom, then boom
rs = SHOTS[1]['start'] / FPS + 38 / FPS - 0.6
n = int((t_act - rs) * SR); tt = np.arange(n) / SR
noise = rng.normal(0, 1, n); noise = noise - lp_fast(noise, 2500)
riser = noise * (tt / tt[-1]) ** 2 * 0.25 + np.sin(2 * np.pi * np.cumsum(200 + 900 * (tt / tt[-1]) ** 2) / SR) * (tt / tt[-1]) ** 2 * 0.08
add(riser, rs)

def boom(d=1.6):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 38 + 90 * np.exp(-tt / 0.08)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.6)
    nz = rng.normal(0, 1, n); nz = lp_fast(nz, 3000) * env(n, 0.001, 0.12)
    return s + nz * 0.5
add(boom(), t_act, 0.9)

# --- whooshes on every action cut
def whoosh(d=0.35):
    n = int(d * SR); tt = np.arange(n) / SR
    s = rng.normal(0, 1, n)
    s = lp_fast(s, 1800) - lp_fast(s, 300)
    return s * np.sin(np.pi * tt / d) ** 2 * 1.2
for s in SHOTS:
    if s['kind'] in ('action', 'mountain', 'outro'):
        add(whoosh(), s['start'] / FPS - 0.18, 0.5, rng.uniform(-.5, .5))

# --- impacts on every freeze + short duck
def impact():
    n = int(1.4 * SR); tt = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(60 + 160 * np.exp(-tt / 0.03)) / SR) * env(n, 0.001, 0.22)
    crack = rng.normal(0, 1, n); crack = (crack - lp_fast(crack, 1500)) * env(n, 0.0005, 0.03)
    tail = rng.normal(0, 1, n); tail = lp_fast(tail, 2500) * env(n, 0.01, 0.5) * 0.25
    ring = np.sin(2 * np.pi * 880 * tt) * env(n, 0.002, 0.5) * 0.06 + np.sin(2 * np.pi * 1320 * tt) * env(n, 0.002, 0.35) * 0.04
    return body + crack * 0.9 + tail + ring
duck = np.ones(L)
for h in hits():
    th = h / FPS
    add(impact(), th, 0.8)
    i = int(th * SR); n = int(0.5 * SR)
    duck[i:i + n] = np.minimum(duck[i:i + n], 0.45 + 0.55 * np.linspace(0, 1, len(duck[i:i + n])))

# --- outro: bell + soft tail
def bell(f0, d=3.0):
    n = int(d * SR); tt = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f0 * r * tt) * env(n, 0.002, d / (1 + k)) for k, (r, a) in enumerate([(1, .5), (2.76, .2), (5.4, .1)]))
add(bell(note(69)), t_out + 26 / FPS, 0.35)
add(bell(note(76)), t_out + 33 / FPS, 0.25)

mix[:, 0] *= duck; mix[:, 1] *= duck
fade = np.ones(L); fo = int(1.2 * SR); fade[-fo:] = np.linspace(1, 0, fo)
mix *= fade[:, None]
mix /= np.abs(mix).max() * 1.12
os.makedirs('audio', exist_ok=True)
with wave.open('audio/mix.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok', DUR)
