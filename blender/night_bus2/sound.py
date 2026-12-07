"""Sound for «اتوبوس شب ۲»: ElevenLabs voices (police + Kian's recording phone-coloured), music bed (music.py),
ElevenLabs effects placed on their frames; music/effects ducked ~-13 dB under every line.  -> out/night_bus2_mix.wav"""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import captions_full as C  # noqa: E402
SR = 48000
N = int((C.FILM_END + 0.1) * SR)
FX = os.path.join(HERE, "sfx")


def load(path, af=None):
    a = ["ffmpeg", "-v", "error", "-i", path]
    if af:
        a += ["-af", af]
    raw = subprocess.run(a + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def put(buf, x, t, db=0.0, fin=0.0, fout=0.0):
    x = x * 10 ** (db / 20)
    if fin:
        k = min(len(x), int(fin * SR)); x[:k] *= np.linspace(0, 1, k)
    if fout:
        k = min(len(x), int(fout * SR)); x[-k:] *= np.linspace(1, 0, k)
    i = int(t * SR)
    if i >= N:
        return
    x = x[:N - i]
    buf[i:i + len(x)] += x


PHONE = "highpass=f=300,lowpass=f=3400,acompressor=threshold=0.1:ratio=3"
voice, bg = np.zeros(N, np.float32), np.zeros(N, np.float32)
for a, b, who, _, fn in C.LINES:
    p = os.path.normpath(os.path.join(HERE, "voices", fn))
    if who in ("police", "kian_rec"):
        light = "highpass=f=220,lowpass=f=5000" if who == "kian_rec" else PHONE    # a phone speaker, kept clear
        x = load(p, "silenceremove=start_periods=1:start_threshold=-45dB,loudnorm=I=-16:TP=-1.5," + light)
        put(voice, x, a, -1.0 if who == "police" else 1.0)
    else:
        put(voice, load(p), a)

# music bed (already cut to the film by music.py)
music = load(os.path.join(FX, "music_full.wav"))
put(bg, music, 0.0, -5.0)
# ambience: the 20 s take looped with crossfades
amb = load(os.path.join(FX, "amb.mp3"))
t = 0.0
while t < C.FILM_END:
    put(bg, amb.copy(), t, -4.0, fin=1.5, fout=1.5)
    t += len(amb) / SR - 1.5


def steps(t0, t1, names, db, gap=0.95):
    clips = [load(os.path.join(FX, n + ".mp3")) for n in names]
    k, t = 0, t0
    while t < t1:
        put(bg, clips[k % len(clips)].copy(), t, db, fin=0.03, fout=0.15)
        k += 1
        t += gap


steps(C.ME_WALK, C.PICK, ["steps_bus", "steps_bus2"], -2.0)
steps(C.MAHSA_WALK + 0.4, 15.6, ["steps_bus2", "steps_bus"], -6.0)
steps(C.SIT_DOWN[0], C.SIT_DOWN[1], ["steps_bus"], -4.0)
steps(C.MAHSA_UP + 2.3, 108.4, ["steps_bus", "steps_bus2"], -4.0)
steps(108.3, C.FILM_END, ["steps_road2", "steps_road"], 0.0, gap=1.6)
T_LOW = C.PICK + 2.25
put(bg, load(os.path.join(FX, "tape.mp3")), T_LOW - 0.35, 2.0)
put(bg, load(os.path.join(FX, "sit.mp3")), C.SIT_DOWN[1] + 1.6, 0.0)
put(bg, load(os.path.join(FX, "sit.mp3")), C.MAHSA_SIT[1] + 1.6, -3.0)
rb = load(os.path.join(FX, "ringback.mp3"), PHONE)
for tt in (C.CALL[0] + 0.2, C.CALL[0] + 1.4):
    put(bg, rb.copy(), tt, -14.0, fout=0.1)
ring = load(os.path.join(FX, "ring.mp3"))
for tt in (C.CALL_BACK[0], C.CALL_BACK[0] + 1.0):
    put(bg, ring.copy(), tt, -12.0, fout=0.05)
# the patrol car: the take slowed to a long, far pass, fading in and out
pat = load(os.path.join(FX, "patrol.mp3"), "atempo=0.5,atempo=0.5,asetrate=48000*0.8,aresample=48000")
reps = np.concatenate([pat] * int(np.ceil(9.0 * SR / len(pat))))[:int(9.0 * SR)]
env = np.sin(np.linspace(0, np.pi, len(reps))) ** 1.5
put(bg, reps * env, C.PATROL[0], 6.0)
put(bg, load(os.path.join(FX, "ping.mp3")), C.PHONE[0][0] - 0.1, -4.0)
put(bg, load(os.path.join(FX, "door.mp3")), C.DOOR_OPEN - 0.1, 0.0)

# duck the background under speech (~-13 dB), smooth attack / release
env = np.abs(voice)
win = int(0.05 * SR)
env = np.convolve(env, np.ones(win) / win, mode="same")
talk = (env > 0.01).astype(np.float32)
k = np.ones(int(0.4 * SR)) / int(0.4 * SR)
talk = np.clip(np.convolve(talk, k, mode="same") * 1.5, 0, 1)
gain = 10 ** (-13 * talk / 20)
mix = voice + bg * gain
fade = np.ones(N, np.float32)
fade[:int(0.4 * SR)] = np.linspace(0, 1, int(0.4 * SR))
fade[-int(1.2 * SR):] = np.linspace(1, 0, int(1.2 * SR))
mix *= fade
mix /= max(1.0, np.abs(mix).max() / 0.95)
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
out = os.path.join(HERE, "out", "night_bus2_mix.wav")
tmp = out + ".raw"
np.stack([mix, mix], 1).astype(np.float32).tofile(tmp)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp,
                "-af", "loudnorm=I=-15:TP=-1.5", "-ar", str(SR), out], check=True)
os.remove(tmp)
print(out)
