"""Sound for «کی انگشتر رو برداشت؟»: ElevenLabs effects (sfx/, one per action) placed on their film times, and the
user's own voices (voices/Lnn.wav = LINES[n-1], voices/L00.wav = intro) used exactly as recorded, on the caption times.
-> out/gold_mix.wav (voices + sound), out/gold_sfx.wav (sound only), out/gold_intro_{mix,sfx}.wav
    python3 sound.py"""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import captions as C  # noqa: E402
SR = 48000
SFX = os.path.join(HERE, "sfx")
VD = os.path.join(HERE, "voices")
N = int(C.END * SR)
_cache = {}


def load(name):
    if name not in _cache:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(SFX, name + ".mp3"), "-f", "f32le", "-ac", "2",
                              "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.float32).reshape(-1, 2)
        _cache[name] = a / max(1e-6, np.abs(a).max())          # every effect peak-normalised; gains below
    return _cache[name].copy()


def wav(path):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def db(x):
    return 10 ** (x / 20)


def place(buf, a, t, gain_db=0.0, fade_in=0.0, fade_out=0.05):
    a = a * db(gain_db)
    fi, fo = int(fade_in * SR), int(fade_out * SR)
    if fi:
        a[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fo and len(a) > fo:
        a[-fo:] *= np.linspace(1, 0, fo)[:, None]
    s = int(t * SR)
    if s < 0:
        a, s = a[-s:], 0
    e = min(len(buf), s + len(a))
    if e > s:
        buf[s:e] += a[:e - s]


def clip(name, s0, s1=None, loop_to=None):
    a = load(name)
    if loop_to:
        a = np.concatenate([a] * (int(loop_to / (len(a) / SR)) + 1))
    return a[int(s0 * SR):int(s1 * SR) if s1 else None]


def sfx(name, t, gain, s0=0.0, s1=None, fi=0.0, fo=0.08):
    """effect `name` whose sound starts s0 seconds into the file, heard from film time t"""
    place(mix, clip(name, s0, s1), t, gain, fi, fo)


mix = np.zeros((N, 2), np.float32)
# the arcade outside: always there through the glass, louder while the door is open, fainter after the lock
amb = clip("arcade", 0, loop_to=C.END + 5)
g = np.full(N, db(-27), np.float32)
tt = np.arange(N) / SR
g *= 1 + (db(9) - 1) * np.clip(np.minimum((tt - 30.1) / 0.6, (33.9 - tt) / 0.6), 0, 1)
g *= 1 - 0.6 * np.clip((tt - C.LOCK) / 3.0, 0, 1)
mix += amb[:N] * g[:, None]
# the door: courier + woman come in
sfx("door_open", 29.95, -12, s0=2.8, fo=0.4)
sfx("chime", 30.3, -13, s0=0.2)
sfx("door_close", 33.6, -15, s0=2.6, fo=0.5)
sfx("steps", 30.2, -20, s0=2.0, s1=6.0, fo=0.6)
# trays down on the glass, the bangle Mahsa tries
for td in (10.95, 20.75, 27.75):
    sfx("tray", td - 0.12, -14, s0=1.85, fo=0.3)
sfx("bangles", 27.0, -16, s0=1.0)
sfx("bangles", 28.95, -18, s0=1.0)
# Mr Rezaei's steps behind the counter
for a, d in ((8.1, 1.1), (18.3, 1.0), (24.8, 1.6), (29.3, 1.7), (31.6, 1.9), (39.6, 1.6), (83.7, 1.8)):
    sfx("steps", a, -21, s0=2.0, s1=2.0 + d, fo=0.25)
sfx("pen", 37.4, -15, s0=0.35)
# the discovery: the drone creeps in while he counts, the hit on «یکیش نیست», everyone gasps
place(mix, clip("drone", 3.0, loop_to=60)[:int((C.FILM_END - 41.5) * SR)], 41.5, -19, 3.0, 0.4)
sfx("hit", 45.45, -5)
sfx("gasp", 45.9, -14, s0=0.4, fo=1.0)
sfx("lock", C.LOCK, -7)
sfx("rattle", 48.85, -10, s0=0.5)
sfx("rattle", 49.6, -12, s0=0.5)
# the end: his heartbeat, the monitor wakes up, cut to the card on a hit
sfx("heart", 83.5, -15, fi=0.8, fo=0.3, s1=C.FILM_END - 83.5)
sfx("monitor", 84.4, -16, s0=0.6, fo=0.3, s1=0.6 + C.FILM_END - 84.4)
sfx("hit", C.FILM_END - 0.05, -6)
place(mix, clip("drone", 12.0, loop_to=60)[:int((C.END - C.FILM_END) * SR)], C.FILM_END, -17, 0.3, 1.2)

# voices: placed as recorded; effects ducked ~13 dB under every line
vox = np.zeros_like(mix)
for n, (a, b, who, text) in enumerate(C.LINES, 1):
    p = os.path.join(VD, f"L{n:02d}.wav")
    if os.path.exists(p):
        place(vox, wav(p).copy(), a, 0.0, 0.0, 0.0)


def finish(buf, out):
    buf = buf * min(1.0, db(-1) / max(np.abs(buf).max(), 1e-6))
    raw = out + ".f32"
    buf.astype(np.float32).tofile(raw)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", raw,
                    "-af", "loudnorm=I=-16:TP=-1.5", "-ar", str(SR), out], check=True)
    os.remove(raw)
    print(out)


os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
finish(mix.copy(), os.path.join(HERE, "out", "gold_sfx.wav"))
act = (np.abs(vox).max(1) > 0.01).astype(np.float32)
w = int(0.25 * SR)
act = np.convolve(act, np.ones(w, np.float32) / w, mode="same") > 0.02
gd = np.where(act, db(-13), 1.0).astype(np.float32)
k_ = int(0.12 * SR)
gd = np.convolve(gd, np.ones(k_, np.float32) / k_, mode="same")
finish(mix * gd[:, None] + vox, os.path.join(HERE, "out", "gold_mix.wav"))

# the intro card: comments pop in, the stamp lands, a low drone; the intro voice L00 on top
NI = int(C.INTRO * SR)
for withv in (True, False):
    im = np.zeros((NI, 2), np.float32)
    place(im, clip("drone", 5.0), 0.0, -22, 0.4, 0.5)
    for k in range(len(C.COMMENTS)):
        place(im, clip("pops", 0.25, 0.55), 0.55 + 0.42 * k, -14)
    place(im, clip("stamp", 0.55), 3.55, -6)
    p = os.path.join(VD, "L00.wav")
    if withv and os.path.exists(p):
        im *= db(-8)
        place(im, wav(p).copy(), 0.25)
    finish(im, os.path.join(HERE, "out", "gold_intro_mix.wav" if withv else "gold_intro_sfx.wav"))

# QC: speech level over the ducked effects in every line (the rule: >= 10 dB)
eff = mix * gd[:, None]
for n, (a, b, who, text) in enumerate(C.LINES, 1):
    i, j = int(a * SR), int(b * SR)
    sv, se = np.sqrt(np.mean(vox[i:j] ** 2)) + 1e-9, np.sqrt(np.mean(eff[i:j] ** 2)) + 1e-9
    print(f"QC L{n:02d} speech over effects {20 * np.log10(sv / se):5.1f} dB")
