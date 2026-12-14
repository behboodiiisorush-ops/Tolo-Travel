"""Sound for «کی گردنبند رو برداشت؟»: ElevenLabs effects + score (sfx/), placed on their frames.
Voices: the user's recordings cut to voices/Lnn.wav (one per caption line) -> out/necklace_mix.wav (ducked);
without them -> out/necklace_sfx.wav (effects + score only).    python3 sound.py"""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import captions as C  # noqa: E402
SR = 48000
SFX = os.path.join(HERE, "sfx")
N = int(C.END * SR)


def load(name):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(SFX, name + ".mp3"), "-f", "f32le", "-ac", "2",
                          "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def db(x):
    return 10 ** (x / 20)


mix = np.zeros((N, 2), np.float32)


def put(name, t, gain_db=0.0, fade_in=0.0, fade_out=0.05, length=None, loop=False):
    a = load(name)
    if loop and length:
        reps = int(length * SR / len(a)) + 1
        a = np.concatenate([a] * reps)
    if length:
        a = a[:int(length * SR)]
    a = a * db(gain_db)
    fi, fo = int(fade_in * SR), int(fade_out * SR)
    if fi:
        a[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fo:
        a[-fo:] *= np.linspace(1, 0, fo)[:, None]
    s = int(t * SR)
    e = min(N, s + len(a))
    if e > s:
        mix[s:e] += a[:e - s]


# beds: the score only while the light is on (the dark is bare: breathing, chairs, the phone)
def put_src(name, t, src0, src1, gain_db, fade_in=0.3, fade_out=0.4):
    a = load(name)[int(src0 * SR):int(src1 * SR)] * db(gain_db)
    fi, fo = int(fade_in * SR), int(fade_out * SR)
    if fi:
        a[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fo:
        a[-fo:] *= np.linspace(1, 0, fo)[:, None]
    s = int(t * SR)
    e = min(N, s + len(a))
    mix[s:e] += a[:e - s]


put("amb", 0.0, -22, fade_in=0.8, fade_out=1.0, length=C.END, loop=True)
put_src("music", 0.0, 0.0, C.POWER_CUT + 0.2, -15, fade_in=0.5, fade_out=0.25)
put_src("music", 11.8, 16.0, 38.0, -16, fade_in=1.5, fade_out=1.5)
put_src("music", C.FILM_END, 26.0, 32.0, -13, fade_in=0.4, fade_out=1.2)

# events
put("power", C.POWER_CUT - 0.75, -2)
put("dark", C.DARK[0] + 0.1, -4)
put("buzz", C.FLASH[0] - 0.04, -3)
put("lights_on", C.LIGHTS_ON - 0.3, -3)
put("hit", C.LIGHTS_ON + 0.15, -7)
put("hit", C.FILM_END + 0.02, -5)

# voices (voices/Lnn.wav from voice.py, placed on the caption times); music/effects ducked ~13 dB under every line
vox = np.zeros_like(mix)
VD = os.path.join(HERE, "voices")
for k, (a, b, who, text) in enumerate(C.LINES, 1):
    p = os.path.join(VD, f"L{k:02d}.wav")
    if not os.path.exists(p):
        continue
    raw_ = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                          capture_output=True, check=True).stdout
    v = np.frombuffer(raw_, np.float32).reshape(-1, 2)
    s0 = int(a * SR); e0 = min(N, s0 + len(v))
    vox[s0:e0] += v[:e0 - s0]
if np.abs(vox).max() > 0:
    act = (np.abs(vox).max(1) > 0.01).astype(np.float32)
    w = int(0.25 * SR)                                   # hold + smooth the ducking envelope
    act = np.convolve(act, np.ones(w, np.float32) / w, mode="same") > 0.02
    g = np.where(act, db(-13), 1.0).astype(np.float32)
    k_ = int(0.12 * SR)
    g = np.convolve(g, np.ones(k_, np.float32) / k_, mode="same")
    mix = mix * g[:, None] + vox * db(-4)

peak = np.abs(mix).max()
mix *= min(1.0, db(-1) / max(peak, 1e-6))
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
raw = os.path.join(HERE, "out", "mix_raw.f32")
mix.astype(np.float32).tofile(raw)
out = os.path.join(HERE, "out", "necklace_mix.wav" if np.abs(vox).max() > 0 else "necklace_sfx.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", raw,
                "-af", "loudnorm=I=-16:TP=-1.5", "-ar", str(SR), out], check=True)
os.remove(raw)
print(out)
