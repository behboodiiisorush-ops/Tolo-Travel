"""Sound of «۳۰ ثانیه»: ElevenLabs effects + the user's takes (takes/<key>.wav) -> out/sfx.wav, out/voice.wav"""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import T, E, END  # noqa: E402
SR, N = 48000, int((END + 0.5) * 48000)


def load(p, af=None):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p] + (["-af", af] if af else []) +
                         ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    return x / max(1e-6, np.abs(x).max())


def put(b, x, t, g=1.0, fade=0.05, length=None, ramp=None):
    if length:
        x = x[:int(length * SR)]
    x = x * g
    if ramp:
        x = x * np.linspace(ramp[0], ramp[1], len(x)).astype(np.float32)
    n = min(len(x) // 2, int(fade * SR))
    if n:
        x[:n] *= np.linspace(0, 1, n)
        x[-n:] *= np.linspace(1, 0, n)
    i = int(t * SR)
    j = min(len(b), i + len(x))
    b[i:j] += x[:j - i]


fx = lambda n: load(os.path.join(HERE, "fx", n + ".mp3"))
b = np.zeros(N, np.float32)
put(b, fx("amb"), 0.0, 0.35, fade=0.5)
put(b, fx("train"), 1.6, 0.9, fade=0.3, ramp=(0.5, 1.2))
put(b, fx("heart"), 2.5, 0.55, fade=1.0, ramp=(0.4, 1.0))
put(b, fx("jump"), 9.0, 0.9, fade=0.01)
put(b, fx("shoe"), 9.9, 0.8, fade=0.05, length=3.2)
put(b, fx("sting"), 21.6, 1.0, fade=0.01)
v, mask = np.zeros(N, np.float32), np.zeros(N, np.float32)
for k, a in T.items():
    p = os.path.join(HERE, "takes", k + ".wav")
    if os.path.exists(p):
        x = load(p, "loudnorm=I=-16:TP=-1.5")
        put(v, x * 0.9, a, fade=0.01)
        mask[int((a - 0.1) * SR):int((a + len(x) / SR + 0.2) * SR)] = 1
mask = np.convolve(mask, np.ones(4800) / 4800, mode="same")[:N]
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
for name, x in (("sfx", b * 0.6), ("voice", b * 0.6 * (1 - 0.78 * mask) + v)):
    x = np.clip(x / max(1.0, np.abs(x).max() / 0.95), -1, 1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ac", "2",
                    os.path.join(HERE, "out", name + ".wav")], input=x.astype(np.float32).tobytes(), check=True)
print("mix ok")
