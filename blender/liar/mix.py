"""«یکی دروغ می‌گه» sound -> fx.wav (ElevenLabs effects only) and, when voices exist in user_voice/l{i}.wav
(the user's recordings, i = index in caps.LINES) or el_voice/l{i}.mp3, mix.wav (voices + effects ducked under lines).
Every sound is a real ElevenLabs clip in sfx/ (eleven_text_to_sound_v3)."""
import os, json, subprocess, numpy as np
import caps as C

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TAIL = 4.0
END = C.END
N = int((END + TAIL) * SR)


def load(path, af="anull"):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", af, "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).copy()


def put(bus, x, t, db=0.0, fade_in=0.0, fade_out=0.05, length=None, loop=False, skip=0.0):
    i0 = int(t * SR)
    x = x[int(skip * SR):]
    if length is not None:
        n = int(length * SR)
        if loop and len(x) < n:
            x = np.tile(x, n // len(x) + 1)
        x = x[:n].copy()
    else:
        x = x.copy()
    fi, fo = int(fade_in * SR), int(fade_out * SR)
    if fi:
        x[:fi] *= np.linspace(0, 1, fi)
    if fo and fo < len(x):
        x[-fo:] *= np.linspace(1, 0, fo)
    x *= 10 ** (db / 20)
    i1 = min(len(bus), i0 + len(x))
    if i1 > i0:
        bus[i0:i1] += x[:i1 - i0]


def load_arr(x, af):
    out = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", af,
                          "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).copy()


_c = {}


def S(name, af="anull"):
    k = (name, af)
    if k not in _c:
        _c[k] = load(os.path.join(HERE, "sfx", name + ".mp3"), af + ",loudnorm=I=-20:TP=-2:LRA=11")
    return _c[k]


fx = np.zeros(N, np.float32)
R0, R1 = C.ROOF
cues = [
    # the roof: rain, thunder, my steps, the far ambulance
    ("rain_roof", 0.0, -6, dict(length=R1 + 0.4, loop=True, fade_out=0.4)),
    ("thunder", 0.2, -8, dict(length=9.0, fade_out=2.0)),
    ("click", 0.5, -6, {}),                                                         # my flashlight
    ("steps_roof", 0.1, -9, dict(length=4.4, fade_out=0.3)),
    ("ambulance", 4.0, -20, dict(length=R1 - 4.0 + 0.4, fade_in=2.0, fade_out=0.4)),
    ("drone", 10.4, -15, dict(length=R1 - 10.4 + 0.4, fade_in=1.5, fade_out=0.4)),  # the sign
    ("whoosh", 0.3, -12, {}),                                                       # location card
    # the lobby
    ("rain_inside", R1, -14, dict(length=END + TAIL - R1, loop=True, fade_in=0.2, fade_out=2.0)),
    ("ambulance", R1, -28, dict(length=30.0, skip=10.0, fade_out=6.0), "lowpass=f=900"),
    ("drone", 15.0, -19, dict(length=C.FREEZE[0] - 15.0, loop=True, fade_in=2.0, fade_out=0.1)),
    ("whoosh", 15.3, -10, {}), ("whoosh", 15.65, -12, {}), ("whoosh", 16.0, -12, {}),  # suspect cards
    ("boom", 16.6, -12, dict(fade_out=1.5)),                                          # «۱ نفر دروغ می‌گه»
    ("steps_lobby", 18.2, -11, dict(length=2.0, fade_out=0.3)),
    ("pencil", 23.0, -13, {}), ("pencil", 24.8, -14, {}),
    ("boom", 26.0, -10, dict(fade_out=1.2)),                                          # dry shoes
    ("steps_lobby", 34.6, -11, dict(length=2.0, skip=3.0, fade_out=0.3)),
    ("tv_crowd", 34.6, -21, dict(length=17.8, fade_in=1.0, fade_out=1.5)),            # the guard's TV
    ("tv_crowd", 46.6, -14, dict(length=3.8, skip=6.0, fade_in=0.3, fade_out=0.6)),  # I look at the TV
    ("pencil", 46.9, -13, {}),
    ("stamp", 49.9, -6, {}),                                                          # «راست می‌گه»
    ("steps_lobby", 52.4, -11, dict(length=2.0, skip=6.0, fade_out=0.3)),
    ("whoosh", 59.8, -12, {}), ("pencil", 61.0, -14, {}),
    ("boom", C.FREEZE[0], -6, dict(fade_out=2.0)),                                    # freeze
    ("whoosh", C.FREEZE[0] + 0.6, -12, {}),
    ("ticks", C.FREEZE[0] + 3.0, -6, dict(length=4.0, fade_out=0.2)),
    ("drone", C.FREEZE[1], -18, dict(length=92.6 - C.FREEZE[1], loop=True, fade_in=1.0, fade_out=0.1)),
    ("steps_lobby", 75.0, -11, dict(length=1.8, fade_out=0.3)),
    ("pencil", 77.0, -14, {}),
    ("steps_lobby", 86.4, -11, dict(length=2.6, skip=3.0, fade_out=0.3)),
    ("boom", 92.7, -4, dict(fade_out=2.0)),                                           # green palm
    ("rewind", 94.75, -8, dict(fade_out=0.2)),
    ("rain_roof", 95.0, -13, dict(length=4.0, fade_in=0.3, fade_out=0.3), "lowpass=f=2500"),  # flashback
    ("whoosh", 96.0, -12, {}),
    ("rewind", 98.85, -10, dict(length=0.5, fade_out=0.2)),
    ("drone", 99.0, -16, dict(length=END - 99.0 + TAIL, loop=True, fade_in=1.0, fade_out=2.5)),
    ("steps_lobby", 104.2, -12, dict(length=2.4, fade_out=0.3)),
    ("cuffs", 106.6, -5, {}),
    ("stamp", 107.6, -4, {}),
    ("boom", 107.6, -12, dict(fade_out=2.0)),
    ("ambulance", 100.0, -26, dict(length=END - 100.0, fade_in=3.0, fade_out=1.5)),
]
for c in cues:
    name, t, db, kw = c[:4]
    put(fx, S(name, c[4] if len(c) > 4 else "anull"), t, db, **kw)

voice = np.zeros(N, np.float32)
missing = []
SLOTS = C.LINES_SLOT
times = []
t_free = 0.0
for i, (a, b, who, txt) in enumerate(SLOTS):
    p = os.path.join(HERE, "user_voice", f"l{i}.wav")
    if not os.path.exists(p):
        p = os.path.join(HERE, "el_voice", f"l{i}.mp3")
    if not os.path.exists(p):
        missing.append(i)
        times.append((a, b))
        continue
    x = load(p, "loudnorm=I=-16:TP=-1.5")
    # trim v3 silence / breath tails: speech = 30 ms windows above -32 dBFS rms
    w = int(0.03 * SR)
    rms = np.sqrt(np.convolve(x * x, np.ones(w) / w, mode="same"))
    nz = np.nonzero(rms > 10 ** (-32 / 20))[0]
    if len(nz):
        x = x[max(0, nz[0] - int(0.04 * SR)):nz[-1] + int(0.12 * SR)]
    start = max(a, t_free)
    nxt = SLOTS[i + 1][0] if i + 1 < len(SLOTS) else END
    avail = nxt - 0.15 - start
    L = len(x) / SR
    if L > avail and avail > 0.3:
        r = min(L / avail, 1.25)
        x = load_arr(x, f"atempo={r:.3f}")
        L = len(x) / SR
    if start + L > nxt - 0.15:          # still long: start a little early if the gap before allows
        start = max(t_free, a - 0.35, nxt - 0.15 - L)
    x[-int(0.04 * SR):] *= np.linspace(1, 0, int(0.04 * SR))
    put(voice, x, start, 0.0, fade_out=0.02)
    times.append((round(start, 3), round(start + L, 3)))
    t_free = start + L + 0.12
json.dump(times, open(os.path.join(HERE, "voice_times.json"), "w"))

env = np.zeros(N, np.float32)
for i, (a, b) in enumerate(times):
    if i not in missing:
        env[int(a * SR):int((b + 0.15) * SR)] = 1.0
k = int(0.12 * SR)
env = np.convolve(env, np.ones(k) / k, mode="same")
fxd = fx * 10 ** (-13 * env / 20)

outs = [(fx.copy(), "fx.wav")]
if len(missing) < len(C.LINES):
    outs.append((voice + fxd, "mix.wav"))
for bus, name in outs:
    pk = np.max(np.abs(bus))
    if pk > 0.97:
        bus *= 0.97 / pk
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-af", "loudnorm=I=-15:TP=-1.5:LRA=14", "-ar", str(SR), os.path.join(HERE, name)],
                   input=bus.astype(np.float32).tobytes(), check=True)
print("ok", round(N / SR, 2), "s; lines without a voice:", missing)
