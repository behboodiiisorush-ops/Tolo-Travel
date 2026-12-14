"""Sound for «شبی که صبح نشد»: ElevenLabs effects (sfx/) placed on their frames + the santur score + ambience.
Voices: voices/Lnn.wav (ElevenLabs eleven_v3 fa, voice.py), ducking the rest under every line.
    python3 sound.py  -> out/yalda_mix.wav  (film time, before the 4 s hook)"""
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


# beds
put("music", 0.0, -17, fade_in=1.5, fade_out=2.5, length=C.WHITE[0] + 0.5)
put("amb", 0.0, -14, fade_in=1.0, fade_out=1.5, length=C.WHITE[0] + 0.8, loop=True)
put("morning", C.MORNING - 0.2, -16, fade_in=1.5, fade_out=1.5, length=C.FILM_END - C.MORNING + 0.3, loop=True)
put("music", C.FILM_END, -15, fade_in=0.8, fade_out=1.5, length=C.END - C.FILM_END)       # under the question

# events
put("power", C.POWER_CUT - 1.0, -2)
for a, b, n, _ in C.MSGS:
    put("vibrate", a - 0.35, -4)
put("steps", C.KIAN_UP + 0.6, -6)
put("slide", C.KIAN_OUT - 1.2, -5)
put("slide", C.KIAN_OUT + 0.6, -7)                 # closes behind him by itself
put("tap", C.KIAN_TAP - 0.2, -2)
put("slide", C.KIAN_IN - 0.3, -5)
put("steps", C.KIAN_IN + 0.3, -8, length=3.0)
put("clock", C.CLOCK_BACK[0] - 0.5, -1)
put("knock", C.KNOCK - 0.1, 0)
put("call", C.CALL[0] + 0.1, -8)
put("hit", C.HOOK - 0.1, -4)
put("handle", C.HANDLE[0] - 0.1, 0)
put("steps", C.ARIN_DOOR + 0.6, -5, length=2.6)
put("slam", C.ARIN_DOOR + 2.3, 0)
put("candles", C.CANDLES_OUT[0] - 0.2, -2)
put("slide", C.WHITE[0] - 0.8, -5)
put("white", C.WHITE[0] - 0.4, -3, fade_out=0.6, length=C.MORNING - C.WHITE[0] + 0.5)
put("tray", C.MOM_TRAY - 0.2, -4)
put("hit", C.FILM_END + 0.15, -6)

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
out = os.path.join(HERE, "out", "yalda_mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", raw,
                "-af", "loudnorm=I=-16:TP=-1.5", "-ar", str(SR), out], check=True)
os.remove(raw)
print(out)
