# Sound track of the Persian tutorial: narration (Arash, ElevenLabs), the lantern short's own mix during «نتیجه»,
# the ElevenLabs lo-fi bed (ducked under the voice, out during the result) and ElevenLabs UI effects on the cards.
# Run with system python3 (needs numpy + ffmpeg): python3 sound.py  ->  out/tutorial_audio.wav
import os, subprocess, sys
import numpy as np
sys.argv = sys.argv[:1]
import tutorial as tu

SR = 48000
HERE, STUDIO = tu.HERE, tu.STUDIO
SFX = os.path.join(STUDIO, "sfx")

def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def db(x): return 10 ** (x / 20)

N = int((tu.TOTAL + 0.5) * SR)
voice = np.zeros((N, 2), np.float32); bed = np.zeros((N, 2), np.float32); fx = np.zeros((N, 2), np.float32)

def add(buf, clip, t, gain=1.0):
    i = int(t * SR); j = min(N, i + len(clip))
    if j > i: buf[i:j] += clip[: j - i] * gain

def fade(c, a=0.05, b=0.05):
    c = c.copy(); na, nb = int(a * SR), int(b * SR)
    if na: c[:na] *= np.linspace(0, 1, na)[:, None]
    if nb: c[-nb:] *= np.linspace(1, 0, nb)[:, None]
    return c

# voice
add(voice, load(os.path.join(HERE, "audio", "main.mp3")), 0.0)
add(voice, load(os.path.join(HERE, "audio", "outro.mp3")), tu.OUTRO_T0)

# the lantern short (its own voice + music + effects) during the result
lan = load(os.path.join(STUDIO, "public", "audio", "lantern.wav"))[: int(tu.RESULT_LEN * SR)]
add(voice, fade(lan, 0.3, 1.0), tu.RESULT_IN, db(-1))

# music bed: first part until the result, then it comes back for the outro
mus = load(os.path.join(SFX, "el_music_tutorial.wav"))
a = mus[: int((tu.RESULT_IN + 0.6) * SR)]
add(bed, fade(a, 0.8, 1.2), 0.0)
rest = mus[int(tu.RESULT_IN * SR):]
need = int((tu.TOTAL - tu.OUTRO_T0 + 1.0) * SR)
if len(rest) < need: rest = np.concatenate([rest, mus[: need - len(rest)]])
add(bed, fade(rest[:need], 0.8, 2.0), tu.OUTRO_T0 - 0.5)

# duck the bed under the voice (envelope of the voice, smoothed)
env = np.abs(voice).max(1)
win = int(0.25 * SR); k = np.ones(win, np.float32) / win
env = np.convolve(env, k, "same")
on = np.clip(env / 0.03, 0, 1)
duck = db(-20) * (1 - on) + db(-27) * on          # bed sits ~20 dB down, ~27 dB under speech
res = np.zeros(N, bool); res[int(tu.RESULT_IN * SR): int(tu.OUTRO_T0 * SR)] = True
duck[res] = 0
bed *= duck[:, None]

# effects
T, TO = tu.T, tu.TO
whoosh, pop, typing = load(os.path.join(SFX, "el_whoosh.wav")), load(os.path.join(SFX, "el_pop.wav")), load(os.path.join(SFX, "el_typing.wav"))
for t in (T(32), T(81), T(174), T(240), tu.RESULT_IN, tu.OUTRO_T0):
    add(fx, whoosh, t - 0.25, db(-14))
pops = [T(i) for i in (4, 9, 11, 14, 15, 18, 44, 57, 62, 71, 91, 98, 120, 131, 149, 157, 172, 185, 191, 194, 225, 227, 231, 233,
                       245, 256, 271, 286, 297, 327, 338, 344, 363)]
pops += [TO(i) for i in (3, 6, 10, 13, 22)]
for t in pops: add(fx, pop, t, db(-16))
for wi in range(263, 271):
    if any(n[0] == wi for n in tu.NAMES): add(fx, pop, T(wi), db(-20))
add(fx, typing, T(114), db(-12)); add(fx, typing, T(348) - 0.1, db(-12))

mix = voice + bed + fx
peak = np.abs(mix).max()
if peak > 0.95: mix *= 0.95 / peak
out = os.path.join(HERE, "out", "tutorial_audio.wav"); os.makedirs(os.path.dirname(out), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", out],
               input=mix.astype(np.float32).tobytes(), check=True)
print("wrote", out, f"{N / SR:.1f} s, peak {peak:.2f}")
