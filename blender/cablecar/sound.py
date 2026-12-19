"""Sound for «آخرین تله‌کابین»: ElevenLabs effects (sfx/, one per action) on their film times + the generated voices
(voices/Lnn.wav) on the caption times, effects ducked under every line. -> out/cable_mix.wav, out/cable_sfx.wav
    python3 sound.py"""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import captions as C  # noqa: E402
SR = 48000
SFX = os.path.join(HERE, "sfx")
VD = os.path.join(HERE, "voices")
N = int(C.FILM_END * SR)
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
tt = np.arange(N) / SR


def bed(name, t0, t1, gain, fi=0.8, fo=0.8, s0=0.0):
    """a looping ambience bed from t0 to t1"""
    a = clip(name, s0, loop_to=t1 - t0 + 2)[:int((t1 - t0) * SR)]
    place(mix, a, t0, gain, fi, fo)


# the mountain station, the doors, leaving
bed("station", 0.0, 5.5, -18, 0.05, 2.0)
sfx("doors_shut", C.DOORS_SHUT[0], -9)
sfx("depart", C.LEAVE - 0.3, -10, fo=1.0)
# riding: wind and hanger creak; over the pylon; the gust; the emergency stop
bed("ride", C.LEAVE + 0.5, C.STOP + 0.4, -17, 2.0, 0.3)
sfx("pylon", C.PYLON - 0.6, -8, fo=0.6)
sfx("gust", C.GUST - 0.3, -10, fo=1.0)
sfx("stop", C.STOP - 0.1, -4, fo=0.8)
sfx("lights_die", C.LIGHTS_OFF - 0.2, -11)
# hanging still: wind around us, breathing
bed("still_wind", C.STOP + 0.3, C.DOORS_BANG[1] + 1.5, -17, 1.0, 1.5)
bed("breathing", 44.8, C.FILM_END, -24, 1.5, 2.0)
for t_c in C.COUGHS:                                    # v2: Arin is sick (off-screen coughs)
    sfx("cough", t_c - 0.5, -15, fo=0.4)
sfx("intercom", C.NOTRUF - 0.1, -12, fo=0.5)
sfx("creak", C.CREAK - 0.1, -10, fo=0.6)
sfx("creak", 40.4, -9, s0=1.0, s1=3.2, fo=0.4)
sfx("hit", C.CRACK - 0.05, -5)
sfx("crack", C.CRACK - 0.02, -3)
sfx("door_gap", C.DOOR_GAP[0] - 0.05, -7, fo=1.5)
sfx("phone_fall", C.PHONE_DROP - 0.05, -9)
sfx("crack", 46.5, -13, s0=0.0, s1=1.2, fo=0.4)
# v2: the doors bang open, Kian slides out, Arin holds him, they fall, the power dies
sfx("doors_bang", C.DOORS_BANG[1] - 0.17, -4, s0=3.3, fo=0.8)
sfx("body_slide", 47.9 - (3.24 - 2.2), -7, s0=2.2, fo=0.4)
bed("open_door_wind", C.DOORS_BANG[1] - 0.2, C.FILM_END, -15, 0.6, 1.5)
sfx("cough", 59.0, -12, s1=1.6, fo=0.3)
sfx("grip_slip", C.SLIP[0], -6, s0=2.0, fo=0.5)
sfx("fall_screams", C.FALL - 0.22, -3, fo=1.5)
sfx("hit", C.FALL - 0.05, -14)
sfx("power_down", C.POWER_OFF - 0.28, -6, fo=1.0)
sfx("torch_on", C.TORCH - 0.3, -9)
sfx("hit", C.FILM_END - 0.05, -6)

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
finish(mix.copy(), os.path.join(HERE, "out", "cable_sfx.wav"))
act = (np.abs(vox).max(1) > 0.01).astype(np.float32)
w = int(0.25 * SR)
act = np.convolve(act, np.ones(w, np.float32) / w, mode="same") > 0.02
gd = np.where(act, db(-13), 1.0).astype(np.float32)
k_ = int(0.12 * SR)
gd = np.convolve(gd, np.ones(k_, np.float32) / k_, mode="same")
finish(mix * gd[:, None] + vox, os.path.join(HERE, "out", "cable_mix.wav"))

# QC: speech level over the ducked effects in every line (the rule: >= 10 dB)
eff = mix * gd[:, None]
for n, (a, b, who, text) in enumerate(C.LINES, 1):
    i, j = int(a * SR), int(b * SR)
    sv, se = np.sqrt(np.mean(vox[i:j] ** 2)) + 1e-9, np.sqrt(np.mean(eff[i:j] ** 2)) + 1e-9
    print(f"QC L{n:02d} speech over effects {20 * np.log10(sv / se):5.1f} dB")
