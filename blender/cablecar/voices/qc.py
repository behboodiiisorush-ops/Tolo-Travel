"""Whisper QC of the generated lines: per speaker joined language detection + transcript of every line."""
import os, subprocess, numpy as np, sys
os.environ["HF_HUB_DISABLE_XET"] = "1"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from faster_whisper import WhisperModel
from captions import LINES
def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32)
m = WhisperModel("small", device="cpu", compute_type="int8")
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
by = {}
for i, l in enumerate(LINES):
    a = load(f"{D}/L{i+1:02d}.mp3")
    by.setdefault(l[2], []).append(a)
    segs, _ = m.transcribe(a, language="fa")
    print(f"L{i+1:02d} {l[2]:5s} | {l[3]} | {''.join(s.text for s in segs).strip()}")
for k, v in by.items():
    a = np.concatenate(v + [np.zeros(8000, np.float32)])
    _, info = m.transcribe(a)
    print("LANG", k, info.language, round(info.language_probability, 3))
