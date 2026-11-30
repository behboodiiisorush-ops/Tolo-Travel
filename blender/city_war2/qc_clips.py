"""Whisper each clean clip (before mixing) and compare with its caption -> out/qc_clips.txt"""
import difflib, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
from faster_whisper import WhisperModel  # noqa: E402
m = WhisperModel("small", device="cpu", compute_type="int8")


def norm(s):
    s = re.sub(r"[^؀-ۿ ]", " ", s.replace("‌", "").replace("ي", "ی").replace("ك", "ک"))
    return " ".join(s.split())


rows, bad = [], []
for k, who, text in LINES:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voices", "clips", k + ".wav"), "-ac", "1",
                          "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    out = " ".join(s.text for s in m.transcribe(np.frombuffer(raw, np.float32), language="fa", beam_size=5)[0])
    r = difflib.SequenceMatcher(None, norm(text), norm(out)).ratio()
    rows.append(f"{k:7s} {r:.2f} | {norm(text)} -> {norm(out)}")
    if r < 0.6:
        bad.append(k)
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
rep = "\n".join(rows) + f"\n\nlow: {bad}\n"
open(os.path.join(HERE, "out", "qc_clips.txt"), "w").write(rep)
print(rep)
