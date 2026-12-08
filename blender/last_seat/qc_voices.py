"""Whisper QC of the voice lines (PERSIAN LOCK): every speaker's lines joined -> language must be fa; transcript per line."""
import os, subprocess, sys, collections
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
from faster_whisper import WhisperModel
import numpy as np


def wav(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768.0

HERE = os.path.dirname(os.path.abspath(__file__))
m = WhisperModel("small", device="cpu", compute_type="int8")
by = collections.defaultdict(list)
for f in sorted(os.listdir(os.path.join(HERE, "voices"))):
    by[f.split("_")[1].split(".")[0]].append(os.path.join(HERE, "voices", f))
    segs, info = m.transcribe(wav(os.path.join(HERE, "voices", f)), language="fa")
    print(f, "|", " ".join(s.text for s in segs), flush=True)
for who, fs in by.items():
    out = f"/tmp/qc_{who}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + sum([["-i", x] for x in fs], []) +
                   ["-filter_complex", "".join(f"[{i}:a]" for i in range(len(fs))) + f"concat=n={len(fs)}:v=0:a=1", out], check=True)
    _, info = m.transcribe(wav(out))
    print("LANG", who, info.language, round(info.language_probability, 2), flush=True)
