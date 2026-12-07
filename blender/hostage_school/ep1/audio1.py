"""Sound for ep1 scene 1: ElevenLabs voices (eleven_multilingual_v2, exactly as generated, loudness-matched) and
ElevenLabs effects + music; effects/music ~13 dB under every line. -> out/s1_mix.wav, out/s1_voice.wav"""
import os, sys, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines1 import LINES, END  # noqa: E402
SR = 48000


def decode(path, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path] + (["-af", ",".join(af)] if af else []) + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()


def add(tr, x, t, g=1.0, fade_in=0.0, fade_out=0.0, max_len=None, src_from=0.0):
    x = x[int(src_from * SR):].copy()
    if max_len:
        x = x[:int(max_len * SR)]
    if fade_in:
        n = min(len(x), int(fade_in * SR)); x[:n] *= np.linspace(0, 1, n)
    if fade_out:
        n = min(len(x), int(fade_out * SR)); x[-n:] *= np.linspace(1, 0, n)
    i = int(t * SR); j = min(len(tr), i + len(x))
    if j > i:
        tr[i:j] += g * x[:j - i]


def S(n):
    x = decode(os.path.join(HERE, "sfx", n + ".mp3"))
    return x / max(1e-4, np.abs(x).max())


def lead(x):
    return np.argmax(np.abs(x) > 0.03 * np.abs(x).max()) / SR


def tracks():
    n = int((END + 1.0) * SR)
    v = np.zeros(n, np.float32)
    for a, b, who, text, fn in LINES:
        x = decode(os.path.join(HERE, "voices", fn + ".mp3"), ["loudnorm=I=-16:TP=-1.5"])
        x /= max(1e-4, np.sqrt((x ** 2).mean()) * 8)
        add(v, x, max(0.0, a - lead(x)))
    fx = np.zeros_like(v)
    add(fx, S("yard_morning"), 0.0, 0.5, fade_in=0.5, fade_out=0.6, max_len=8.3)
    add(fx, S("corridor"), 7.8, 0.45, fade_in=0.3, fade_out=0.5, max_len=7.5)
    room = S("classroom")
    add(fx, room, 14.8, 0.35, fade_in=0.4, max_len=30.0)
    add(fx, room, 44.6, 0.3, src_from=2.0, fade_out=1.0, max_len=END - 44.6)
    add(fx, S("chalk"), 15.2, 0.55, max_len=7.8, fade_out=0.4)
    add(fx, S("clock"), 56.8, 0.7, fade_in=0.2, max_len=4.4, fade_out=0.3)
    add(fx, S("suvs"), 60.5, 0.6, fade_in=1.5, max_len=END - 60.5)
    music = S("music_tension")
    add(fx, music, 55.0, 0.32, fade_in=3.0, max_len=END - 55.0 + 1.0, fade_out=0.6)
    env = np.convolve(np.abs(v), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    duck = 1.0 - 0.78 * np.clip(env / (env.max() * 0.15 + 1e-6), 0, 1)
    return v, fx * duck


def write(path, x):
    x = x / max(1e-6, np.abs(x).max()) * 0.89
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", path],
                   input=np.stack([x, x], 1).astype(np.float32).tobytes(), check=True)


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    v, fx = tracks()
    write(os.path.join(HERE, "out", "s1_mix.wav"), v + fx)
    write(os.path.join(HERE, "out", "s1_voice.wav"), v)
    print("ok", len(v) / SR)
