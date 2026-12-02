"""Clips -> timeline (story order, gaps, pauses for the action) -> times.py"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
GAP, TITLE, TAIL = 0.4, 2.5, 3.0
EXTRA = {"shahrokh1": TITLE + 2.5,  # establishing: village, spring; Shahrokh walks in and nails the scroll
         "jafar1": 0.2, "bahram1": 0.5, "shahrokh2": 0.4, "bahram2": 0.3,
         "sadegh1": 0.6,
         "shahrokh3": 2.2,   # cut to night: the pit, Shahrokh pours oil
         "jafar2": 0.4,
         "bahram3": 3.0,     # cut to match day: crowd noise, the two step in, Bahram slips
         "shahrokh4": 0.6, "jafar3": 0.3,
         "bahram4": 0.6,     # Bahram stops, thinks
         "jafar4": 0.3,
         "shahrokh5": 5.0,   # sack flies, sand spread, lift, throw, splash
         "sadegh2": 0.6, "bahram5": 0.5}


def dur(k):
    p = os.path.join(HERE, "clips", k + ".wav")
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


t, times = 0.0, {}
for k, who, text in LINES:
    s = t + (GAP if times else 0) + EXTRA.get(k, 0)
    times[k] = (round(s, 2), round(s + dur(k), 2))
    t = times[k][1]
with open(os.path.join(HERE, "times.py"), "w") as f:
    f.write("# written by layout.py\nTIMES = {\n" + "".join(f"    {k!r}: {v},\n" for k, v in times.items()) +
            f"}}\nTAIL = {TAIL}\nTITLE = {TITLE}\n")
print("end", round(t + TAIL, 2))
