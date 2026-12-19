"""PERSIAN LOCK check: every speaker's generated lines joined together must be detected as fa (>= 0.9)."""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
from faster_whisper import WhisperModel  # noqa: E402
m = WhisperModel("small", device="cpu", compute_type="int8")
for who in ("Me", "Majid", "Nasrin"):
    parts = []
    for k, w, _ in LINES:
        if w == who:
            p = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voice", "el", k + ".mp3"), "-ac", "1",
                                "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
            parts += [np.frombuffer(p, np.float32), np.zeros(8000, np.float32)]
    a = np.concatenate(parts)
    segs, info = m.transcribe(a, beam_size=5)
    print(who, info.language, round(info.language_probability, 3), "|", " ".join(s.text for s in segs)[:160])
