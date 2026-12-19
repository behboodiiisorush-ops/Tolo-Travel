# Sound: original strike sounds only (gated), cinematic synth score (drone, heartbeat drum,
# taiko on each word, booms on slow-motion hits, riser into the end card).
import numpy as np, scipy.signal as ss, scipy.io.wavfile as wf, subprocess
from timeline import TL, NF, HITS, HITS_SRC, SLOW, WORD_AT, END0, EDIT, FPS

SR = 48000
N = int(NF / FPS * SR) + SR
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(9)
T = lambda f: int(f / FPS * SR)


def add(s, at, g=1.0, pan=0.0):
    at = int(at)
    if at < 0:
        s = s[-at:]; at = 0
    n = min(len(s), N - at)
    if n <= 0:
        return
    L[at:at + n] += s[:n] * g * (1 - pan) ** .5; R[at:at + n] += s[:n] * g * (1 + pan) ** .5


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def bp(x, lo, hi):
    b, a = ss.butter(2, [lo, hi], 'band', fs=SR); return ss.lfilter(b, a, x)


def lp(x, hi):
    b, a = ss.butter(2, hi, 'low', fs=SR); return ss.lfilter(b, a, x)


# original sound, gated around the strikes
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'src/clip.mp4', '-vn', '-ac', '2', '-ar', str(SR),
                'audio/orig48.wav'], check=True)
_, o = wf.read('audio/orig48.wav'); o = o.astype(np.float32) / 32768
b, a = ss.butter(2, 90, 'high', fs=SR); o = ss.lfilter(b, a, o, axis=0)
gate = np.zeros(len(o))
for t in HITS_SRC:
    i0 = int((t - .06) * SR)
    g = np.concatenate([np.linspace(0, 1, int(.01 * SR)), np.ones(int(.1 * SR)), np.exp(-np.arange(int(.4 * SR)) / (.08 * SR))])
    g = g[:max(0, min(len(g), len(gate) - i0))]
    gate[i0:i0 + len(g)] = np.maximum(gate[i0:i0 + len(g)], g)
og = o * gate[:, None] * 2.0
of = 0
for e in EDIT:
    if e[0] == 'seg':
        s0, s1 = int(e[1] / 30 * SR), int(e[2] / 30 * SR)
        add(og[s0:s1, 0], T(of), 1, -.3); add(og[s0:s1, 1], T(of), 1, .3)
        of += e[2] - e[1]
    elif e[0] == 'slow':
        of += int(round((e[2] - e[1]) * e[3]))


def impact(slow=1.0, g=1.0):
    n = int(.7 * slow * SR); t = np.arange(n) / SR
    th = np.sin(2 * np.pi * np.cumsum((58 / slow) * (1 + 1.3 * np.exp(-t / (.02 * slow)))) / SR) * env(n, .001, .16 * slow)
    cr = bp(rng.normal(size=n), 1400 / slow, min(7000 / slow, 20000)) * env(n, .0005, .03 * slow)
    return np.tanh((th + cr * 1.3) * 1.5) * .5 * g


def boom(dur=2.5, f0=46, g=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(f0 + 40 * np.exp(-t / .08)) / SR) * env(n, .002, dur * .3) * g


def taiko():
    n = int(1.2 * SR); t = np.arange(n) / SR
    b = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t / .2) + 55) / SR) * env(n, .002, .25)
    skin = bp(rng.normal(size=n), 200, 1200) * env(n, .001, .05)
    return np.tanh((b + skin * .8) * 1.4) * .7


def riser(dur):
    n = int(dur * SR); t = np.linspace(0, 1, n)
    x = rng.normal(size=n); out = np.zeros(n)
    for i in range(0, n, 2048):
        c = 200 + 6000 * t[i] ** 2
        out[i:i + 2048] = bp(x[i:i + 2048], c * .7, min(c * 1.4, 20000))
    tone = np.sin(2 * np.pi * np.cumsum(80 + 300 * t ** 2) / SR) * .3
    return (out + tone) * t ** 2.5 * .6


for f, t in HITS:
    if f in SLOW:
        add(impact(2.6, 1.3), T(f)); add(boom(3, 40, 1.0), T(f))
        add(riser(1.2) * .7, T(f) - int(1.2 * SR) - int(.6 * SR))   # rises into the slow part
    else:
        add(impact(1, .9), T(f) - int(.005 * SR), 1, rng.uniform(-.2, .2))
for f, w in WORD_AT:
    add(taiko(), T(f), 1.0); add(boom(1.6, 50, .5), T(f))

# score: low drone + heartbeat drum (70 bpm), dropping out for the slow parts
t = np.arange(N) / SR
drone = (np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 82.4 * t + .3) + .3 * np.sin(2 * np.pi * 110.3 * t)) \
    * (.6 + .4 * np.sin(2 * np.pi * .13 * t))
drone = lp(drone + .15 * bp(rng.normal(size=N), 200, 900), 900)
fade = np.minimum(1, t / 1.5)
add(drone * fade * .16, 0)
beat = 60 / 70
x = .2
while x < END0 / FPS - .3:
    fi = int(x * FPS)
    if TL[min(fi, NF - 1)]['part'] != 'slow':
        n = int(.4 * SR); tt = np.arange(n) / SR
        hb = np.sin(2 * np.pi * np.cumsum(60 * np.exp(-tt / .04) + 42) / SR) * env(n, .002, .09)
        add(hb, int(x * SR), .45); add(hb, int((x + .2) * SR), .3)
    x += beat
# end card: riser, big boom on «ترس», taiko on the rest, long tail
add(riser(1.6), T(END0) - int(1.6 * SR), 1.0)
add(boom(4, 38, 1.3), T(END0 + 6)); add(taiko(), T(END0 + 6), 1.2)
add(taiko(), T(END0 + 16), .9); add(taiko(), T(END0 + 24), 1.1); add(boom(3, 44, .8), T(END0 + 24))
n = int(2.6 * SR); tt = np.arange(n) / SR
add(lp(np.sin(2 * np.pi * 220 * tt) + .5 * np.sin(2 * np.pi * 330 * tt), 2000) * env(n, .4, 1.2) * .25, T(END0 + 34))

mix = np.stack([L, R], 1)[:int(NF / FPS * SR)]
mix = np.tanh(mix * 1.1) * .9
wf.write('audio/mix.wav', SR, (mix * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'audio/mix.wav', '-af', 'loudnorm=I=-13:TP=-1:LRA=9',
                '-ar', str(SR), 'audio/final.wav'], check=True)
print('audio ok')
