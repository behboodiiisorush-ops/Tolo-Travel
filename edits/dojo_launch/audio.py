"""120 BPM hard phonk-style score + SFX for the DOJO launch edit, synced to render.EV. -> audio/mix.wav"""
import numpy as np, wave, os
import render as R

SR = 48000; DUR = R.NF / R.FPS + 0.8; L = int(DUR * SR)
BEAT = 0.5; S16 = BEAT / 4
mix = np.zeros((L, 2)); rev_send = np.zeros(L)
rng = np.random.default_rng(5)
def T(f): return f / R.FPS

def add(sig, at, g=1.0, pan=0.0, rev=0.0):
    i = int(at * SR)
    if i >= L or i + len(sig) <= 0: return
    s = sig[:L - i] * g
    mix[i:i + len(s), 0] += s * min(1, 1 - pan); mix[i:i + len(s), 1] += s * min(1, 1 + pan)
    if rev: rev_send[i:i + len(s)] += s * rev

def env(n, a=0.002, d=0.2): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4)), len(x))
def note(m): return 440 * 2 ** ((m - 69) / 12)
def sat(x, d=3): return np.tanh(x * d) / np.tanh(d)

# ---- instruments
def k808(freq=55, d=0.55, drive=4):
    n = int(d * SR); t = np.arange(n) / SR
    f = freq + 160 * np.exp(-t / 0.03)
    return sat(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, d * .45), drive)
def clap():
    n = int(.35 * SR); s = rng.normal(0, 1, n); s = bp(s, 900, 6000)
    e = sum(env(n, .0005, .012) * (np.arange(n) >= int(k * .011 * SR)) for k in range(3)) + env(n, .001, .09)
    return s * e * .8
def hat(d=.03, open_=False):
    n = int((.3 if open_ else .08) * SR); s = bp(rng.normal(0, 1, n), 7000, 16000)
    return s * env(n, .0005, .12 if open_ else d)
def cowbell(m, d=.22):
    n = int(d * 1.6 * SR); t = np.arange(n) / SR; r = note(m) / note(69)
    s = np.sign(np.sin(2 * np.pi * 540 * r * t)) + np.sign(np.sin(2 * np.pi * 800 * r * t))
    return bp(s, 450 * r, 4000) * env(n, .001, d) * .5
def impact():
    n = int(1.6 * SR); t = np.arange(n) / SR
    body = sat(np.sin(2 * np.pi * np.cumsum(45 + 200 * np.exp(-t / .04)) / SR) * env(n, .001, .5), 3)
    crack = bp(rng.normal(0, 1, n), 1500, 12000) * env(n, .0003, .04)
    return body + crack * 1.1
def boom():
    n = int(2.6 * SR); t = np.arange(n) / SR
    s = sat(np.sin(2 * np.pi * np.cumsum(32 + 90 * np.exp(-t / .12)) / SR) * env(n, .002, 1.1), 2.5)
    return s + bp(rng.normal(0, 1, n), 60, 900) * env(n, .001, .3) * .6
def whoosh(d=.4, rev=False):
    n = int(d * SR); t = np.arange(n) / SR; s = rng.normal(0, 1, n)
    sweep = np.linspace(400, 5000, n) if not rev else np.linspace(5000, 400, n)
    out = bp(s, 300, 6000) * np.sin(np.pi * t / d) ** 2
    return out * (sweep / 5000)
def riser(d):
    n = int(d * SR); t = np.arange(n) / SR; u = t / d
    s = bp(rng.normal(0, 1, n), 800, 12000) * u ** 2 * .6
    s += np.sin(2 * np.pi * np.cumsum(150 + 1400 * u ** 2) / SR) * u ** 2 * .25
    return s
def glitch_sfx():
    n = int(.25 * SR); t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * (300 + 2000 * rng.random()) * t)) * (np.floor(t * 60) % 2)
    return s * env(n, .001, .1) * .35
def click():
    n = int(.06 * SR); return bp(rng.normal(0, 1, n), 2000, 9000) * env(n, .0002, .008) * 1.5
def tap():
    n = int(.25 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(180 + 400 * np.exp(-t / .01)) / SR) * env(n, .001, .05) 
def shimmer(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * note(m) * t) * env(n, .01, .5) for m in (81, 84, 88, 93)) * .15
def splash():
    n = int(1.0 * SR); s = bp(rng.normal(0, 1, n), 300, 7000)
    t = np.arange(n) / SR
    return s * env(n, .01, .3) * (1 + .5 * np.sin(2 * np.pi * 14 * t)) * .7
def crack():
    n = int(.6 * SR); s = rng.normal(0, 1, n) * (rng.random(n) > .7)
    return bp(s, 200, 5000) * env(n, .001, .15) * 1.3
def chime():
    n = int(1.8 * SR); t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * note(m) * t) * env(n, .002, .8) * a for m, a in ((76, .3), (81, .25), (88, .15)))

# ---- groove
K, C = k808(), clap()
riff = [69, 69, 72, 69, 76, 74, 72, 67, 69, 69, 72, 69, 79, 76, 74, 72]
bassn = [45, 45, 41, 43]
def bar_groove(t0, intensity):
    # kick pattern (16ths): 0, 3, 6, 10
    for s in (0, 3, 6, 10, 11 if intensity > 1 else -1):
        if s >= 0: add(K, t0 + s * S16, .95)
    add(C, t0 + 4 * S16, .55, rev=.2); add(C, t0 + 12 * S16, .55, rev=.2)
    for s in range(16):
        if s % 2 == 0 or intensity > 1: add(hat(), t0 + s * S16, .16 if s % 4 == 2 else .1, .3)
    if intensity > 1:  # hat roll
        for r in range(6): add(hat(.015), t0 + 14 * S16 + r * S16 / 3, .1, -.3)
    for s in range(16):
        if s % 2 == 0 or intensity > 1:
            add(cowbell(riff[s] + (0 if intensity < 2 else 0)), t0 + s * S16, .28 if s % 2 == 0 else .18, -.2 if s % 2 else .2, rev=.15)
def bar_bass(t0, root):
    n = int(2.0 * SR); t = np.arange(n) / SR
    f = note(root - 12)
    s = sat(np.sin(2 * np.pi * f * t) * .9 * np.exp(-t / 1.4), 3) * np.minimum(1, t / .01)
    add(s, t0, .42)
def halftime(t0):
    add(K, t0, .9); add(C, t0 + 8 * S16, .6, rev=.35)
    for s in range(0, 16, 2): add(hat(), t0 + s * S16, .08)
def pad(t0, d, root):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in (root, root + 3, root + 7, root + 12):
        for det in (-.1, .1):
            s += 2 * ((note(m) * (1 + det / 100) * t) % 1) - 1
    s = bp(s, 100, 1500) * np.minimum(1, t / .5) * np.minimum(1, (d - t) / .5) * .05
    add(s, t0, 1, rev=.3)

bars = int(DUR / 2) + 1
for b in range(bars):
    t0 = b * 2.0; f0 = t0 * R.FPS
    root = bassn[b % 4]
    if f0 < 72:                         # intro: only slams + drone
        pad(t0, 2.1, root + 12)
    elif f0 < 330:                      # drop 1 (bar starting at 60f covers 72 drop)
        if t0 >= T(72) - .01: bar_groove(t0, 1); bar_bass(t0, root)
        else: pad(t0, 2.1, root + 12)
    elif f0 < 480:                      # breakdown
        pad(t0, 2.1, root + 12)
        for s in range(0, 16, 4): add(cowbell(riff[s] + 12, .15), t0 + s * S16, .12, rev=.5)
    elif f0 < 630:                      # half-time
        halftime(t0); bar_bass(t0, root)
    elif f0 < 930:                      # drop 2, max (+ trophy)
        bar_groove(t0, 2); bar_bass(t0, root)
    else:
        pad(t0, 2.1, root + 12)
# the bar that holds 2.4 s drop: start groove exactly from the drop beat
for tb in (2.5, 3.0, 3.5, 3.75):          # fill from the drop (2.4 s) to the first full bar
    add(K, tb, .9); add(cowbell(76 if tb < 3.6 else 79), tb, .25, rev=.2)
add(C, 3.0, .55, rev=.2); add(C, 3.5, .5)

# ---- events
for f, k in sorted(R.EV):
    t = T(f)
    if k == 'slam': add(impact(), t, .7); add(K, t, .6)
    elif k == 'slam2': add(impact(), t, .9); add(boom(), t, .4)
    elif k == 'hit': add(impact(), t, 1.0, rev=.25); add(whoosh(.25, True), t - .25, .4)
    elif k == 'boom': add(boom(), t, 1.0, rev=.2); add(impact(), t, .7)
    elif k == 'pop': add(tap(), t, .6); add(cowbell(81, .1), t, .2)
    elif k == 'whoosh': add(whoosh(), t - .2, .55, rng.uniform(-.6, .6))
    elif k == 'glitch': add(glitch_sfx(), t, .7); add(whoosh(.2), t - .1, .3)
    elif k == 'riser_s': add(riser(1.4), t, .55)
    elif k == 'split': add(whoosh(.5), t, .7); add(impact(), t, .4)
    elif k == 'click': add(click(), t, 1.0)
    elif k == 'wave': add(shimmer(), t, 1.0, rev=.6); add(whoosh(.8), t, .5)
    elif k == 'splash': add(splash(), t, .8, rev=.4); add(impact(), t, .5)
    elif k in ('crack', 'crack2'): add(crack(), t, .9); add(impact(), t, .5)
    elif k == 'bloom': add(chime(), t, .9, rev=.6); add(impact(), t, .4)
    elif k == 'tap': add(tap(), t, .9); add(click(), t, .5)
    elif k == 'trophy_in': add(boom(), t, .8, rev=.3); add(whoosh(.5, True), t - .3, .6); add(shimmer(1.6), t + .4, .9, rev=.6)
    elif k == 'spin':
        for j in range(5): add(whoosh(.18), t + j * .09, .45, (-1) ** j * .7)
    elif k == 'shine': add(shimmer(1.4), t, 1.0, rev=.6)
    elif k == 'type':
        for j in range(17): add(click(), t + j * 14 / 17 / R.FPS, .35)
add(riser(2.2), T(72) - 2.2, .6)
add(riser(1.5), T(810) - 1.5, .6)
add(riser(1.5), T(930) - 1.5, .5)
# stutter before drop 2 and before slogan
for j in range(8): add(hat(.02), T(615) + j * S16 / 2, .12)

# reverb send
n = int(1.8 * SR); ir = rng.normal(0, 1, n) * np.exp(-np.arange(n) / SR / .5)
Rv = np.fft.irfft(np.fft.rfft(rev_send, L + n) * np.fft.rfft(ir, L + n))[:L] * .02
mix[:, 0] += Rv; mix[:, 1] += np.roll(Rv, 300)

# glue + limiter-ish
mix = sat(mix / np.abs(mix).max() * 1.6, 1.4)
fade = np.ones(L); fo = int(1.0 * SR); fade[-fo:] = np.linspace(1, 0, fo)
mix *= fade[:, None]; mix /= np.abs(mix).max() * 1.05
os.makedirs('audio', exist_ok=True)
with wave.open('audio/mix.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok', DUR)
