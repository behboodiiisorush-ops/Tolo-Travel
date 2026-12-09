"""Transcribe the user's recording (one file, all lines) with word timestamps -> takes_raw/words.json"""
import json, subprocess, sys, os
import numpy as np
from faster_whisper import WhisperModel
src = sys.argv[1]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32)
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(a, language="fa", word_timestamps=True, beam_size=5)
out = []
for s in segs:
    print(f"{s.start:7.2f} {s.end:7.2f} {s.text}", flush=True)
    out.append(dict(start=s.start, end=s.end, text=s.text, words=[dict(w=w.word, s=w.start, e=w.end) for w in s.words]))
json.dump(out, open(os.path.join(os.path.dirname(src), "words.json"), "w"), ensure_ascii=False, indent=0)
