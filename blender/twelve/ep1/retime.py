"""Fit the line times to the real ElevenLabs takes: each take is placed at its wished start or 0.3 s after the
previous line ends (whichever is later); writes timing.json {file: [start, end_of_speech]} for lines_t1.py."""
import json, os, subprocess
import numpy as np
import lines_t1 as L
HERE = os.path.dirname(os.path.abspath(__file__))


def speech_end(p):
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                                     capture_output=True).stdout, np.int16).astype(np.float32) / 32768
    env = np.convolve(np.abs(a), np.ones(400) / 400, "same")
    idx = np.where(env > 0.02 * env.max())[0]
    return idx[-1] / 16000 + 0.05, idx[0] / 16000


tm, prev = {}, 0.0
for t0, who, text, fn, tags in L.SCRIPT:
    e, s = speech_end(os.path.join(HERE, "voices", fn + ".mp3"))
    a = max(t0, prev + 0.3 - s)
    tm[fn] = [round(a, 2), round(a + e, 2)]
    prev = a + e
    print(f"{fn:22s} {a:7.2f} {a + e:7.2f}  (wish {t0})")
json.dump(tm, open(os.path.join(HERE, "timing.json"), "w"), indent=1)
