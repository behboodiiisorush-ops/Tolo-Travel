"""Sound for «سکه‌های عروس»: ElevenLabs music + effects (sfx/), placed on their frames, and the user's own voices
(voices/Lnn.wav, used exactly as recorded: no pitch, no per-line loudness change) on the caption times.
-> out/wedding_mix.wav (voices + sound), out/wedding_sfx.wav (sound only), out/wedding_intro_{mix,sfx}.wav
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


def load(name, af=None):
    key = (name, af)
    if key not in _cache:
        cmd = ["ffmpeg", "-v", "error", "-i", os.path.join(SFX, name + ".mp3")]
        if af:
            cmd += ["-af", af]
        raw = subprocess.run(cmd + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        _cache[key] = np.frombuffer(raw, np.float32).reshape(-1, 2)
    return _cache[key].copy()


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
    e = min(len(buf), s + len(a))
    if e > s:
        buf[s:e] += a[:e - s]


def clip(name, s0, s1, af=None, loop_to=None):
    a = load(name, af)
    if loop_to:
        a = np.concatenate([a] * (int(loop_to / (len(a) / SR)) + 1))
    return a[int(s0 * SR):int(s1 * SR)]


mix = np.zeros((N, 2), np.float32)
D0, D1 = C.DANCE
SCR = C.SCREAM
# hall murmur: full before the dance, under the music while dancing, a hush after the scream
place(mix, clip("crowd", 0, D0 + 0.5, loop_to=40), 0.0, -19, 0.6, 0.6)
place(mix, clip("crowd", 3, 3 + (SCR - D0)), D0, -25, 0.3, 0.2)
place(mix, clip("crowd", 5, 5 + C.END - 30.0, loop_to=80), 30.0, -33, 2.0, 1.0)
# music: gentle bed, then the dance at full volume, cut dead by the DJ when she screams
place(mix, clip("music", 0, D0), 0.0, -21, 1.0, 0.4)
place(mix, clip("music", D0, SCR + 0.15), D0, -9, 0.25, 0.04)
place(mix, load("cheer"), D0 + 0.1, -11, 0.05, 0.6)
place(mix, load("boxdown"), C.BOX_ON_TABLE - 0.05, -4)
place(mix, load("scream"), SCR - 0.25, -6)
place(mix, load("stop"), SCR, -7)
place(mix, load("gasp"), SCR + 0.9, -12, 0.1, 0.8)
place(mix, load("steps"), 27.6, -11)
PHONE_AF = "highpass=f=280,lowpass=f=6500,aecho=0.8:0.5:30:0.25"
# the three phone clips: the dance as a phone hears it (thin, a bit of room); a swipe as each one starts
for (a, b, who, _), src in zip(C.PHONES, (19.0, 22.0, 25.0)):
    place(mix, clip("swipe", 0, 0.9), a - 0.15, -8)
    place(mix, clip("music", src - 0.2, src - 0.2 + (b - a), af=PHONE_AF), a, -12, 0.1, 0.15)
    place(mix, clip("crowd", src - 10, src - 10 + (b - a), loop_to=40), a, -24, 0.1, 0.15)
# the mystery score: from my first question, rising to the end card; the end hit
place(mix, clip("mystery", 0, C.END - 30.5), 30.5, -21, 2.0, 1.5)
place(mix, clip("mystery", 40, 40 + C.END - C.FILM_END), C.FILM_END, -15, 0.5, 1.2)
place(mix, load("hit"), C.FILM_END - 0.1, -6)

# voices: placed as recorded; music + effects ducked ~13 dB under every line
vox = np.zeros_like(mix)
for (a, b, who, text), n in zip(C.LINES, C.VOICE_FILE):
    p = os.path.join(VD, f"L{n:02d}.wav")
    if os.path.exists(p):
        place(vox, wav(p).copy(), a, 0.0, 0.0, 0.0)


def finish(buf, out):
    buf = buf * min(1.0, db(-1) / max(np.abs(buf).max(), 1e-6))
    raw = os.path.join(HERE, "out", "raw.f32")
    buf.astype(np.float32).tofile(raw)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", raw,
                    "-af", "loudnorm=I=-16:TP=-1.5", "-ar", str(SR), out], check=True)
    os.remove(raw)
    print(out)


os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
finish(mix.copy(), os.path.join(HERE, "out", "wedding_sfx.wav"))
act = (np.abs(vox).max(1) > 0.01).astype(np.float32)
w = int(0.25 * SR)
act = np.convolve(act, np.ones(w, np.float32) / w, mode="same") > 0.02
g = np.where(act, db(-13), 1.0).astype(np.float32)
k_ = int(0.12 * SR)
g = np.convolve(g, np.ones(k_, np.float32) / k_, mode="same")
finish(mix * g[:, None] + vox, os.path.join(HERE, "out", "wedding_mix.wav"))

# the intro card (answer of the previous film): the cell door slams, a light score, the intro voice L00
NI = int(C.INTRO * SR)
for withv in (True, False):
    im = np.zeros((NI, 2), np.float32)
    place(im, clip("mystery", 0, C.INTRO), 0.0, -20, 0.3, 0.4)
    place(im, load("jail"), 0.05, -5)
    p = os.path.join(VD, "L00.wav")
    if withv and os.path.exists(p):
        im *= db(-8)
        place(im, wav(p).copy(), 0.25)
    finish(im, os.path.join(HERE, "out", "wedding_intro_mix.wav" if withv else "wedding_intro_sfx.wav"))
