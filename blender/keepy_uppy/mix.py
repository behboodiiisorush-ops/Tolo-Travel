"""Sound of «روپایی»: ElevenLabs effects only (no voices yet) -> out/sfx.wav
Every touch from events.json gets its own ElevenLabs hit (foot / knee / header / big kick / catch), placed on the
frame of the touch; small pitch and level changes so no two touches sound copied; a courtyard ambience bed."""
import json, os, random, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
EL, OUT = os.path.join(HERE, "el"), os.path.join(HERE, "out")
SR = 48000
END = 12.5
N = int(END * SR)
E = json.load(open(os.path.join(HERE, "events.json")))
random.seed(3)
ONSET = {"big_kick": 0.37, "catch": 0.31}          # where the hit sits inside each clip


def load(name, af=None):
    flt = "aformat=channel_layouts=mono" + ("," + af if af else "")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(EL, f"fx_{name}.mp3"), "-af", flt, "-ac", "1",
                          "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    return x / max(1e-6, np.abs(x).max())


def put(buf, x, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    j = min(len(buf), i + len(x))
    buf[i:j, 0] += x[:j - i] * gain * (1 - max(0, pan))
    buf[i:j, 1] += x[:j - i] * gain * (1 + min(0, pan))


b = np.zeros((N, 2), np.float32)
amb = load("ambience")
amb = amb[:N] if len(amb) >= N else np.pad(amb, (0, N - len(amb)))
f = np.ones(N, np.float32)
f[:SR] = np.linspace(0, 1, SR)
f[-SR:] = np.linspace(1, 0, SR)
put(b, amb * f, 0, 0.22)
touches = E["touches"]
for n, (t, part) in enumerate(touches):
    last = n == len(touches) - 1
    name = "big_kick" if last else {"f": "foot", "k": "knee", "H": "header"}[part[-1]]
    cents = random.uniform(-90, 90)
    x = load(name, f"asetrate={SR}*{2 ** (cents / 1200):.5f},aresample={SR}")
    pan = 0.12 if part.startswith("R") else (-0.12 if part.startswith("L") else 0.0)
    put(b, x, t - ONSET.get(name, 0.0) - 0.01, (0.9 if last else random.uniform(0.62, 0.75)), pan)
put(b, load("catch"), E["catch"] - ONSET["catch"] - 0.01, 0.8)
os.makedirs(OUT, exist_ok=True)
b = b / max(1e-6, np.abs(b).max()) * 0.89
pcm = (np.clip(b, -1, 1) * 32767).astype(np.int16)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), os.path.join(OUT, "sfx.wav")], input=pcm.tobytes(),
               check=True)
print("out/sfx.wav")
