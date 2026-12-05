"""Lines -> timeline (story order, gaps, pauses for the action) -> times.py.
Uses voices/clips/<key>.wav when the user's recording is cut, otherwise guesses from the words."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
GAP, TITLE, TAIL = 0.35, 2.0, 3.0
EXTRA = {"n1": TITLE + 1.5,   # the neighbour's balcony: Lena in Mom's arms, the second Lena in the dark door
         "lenaA1": 0.3, "lenaB1": 0.4, "mom1": 0.3,
         "n2": 0.8, "n3": 0.3, "me1": 0.6,
         "lenaB2": 1.2,       # both raise a palm
         "lenaA2": 0.6,       # the heart on the real one
         "mom2": 2.0,         # the false Lena's face splits, it lunges
         "momah": 0.6,        # Mom shoves it back through the door, it bites her hand
         "n4": 1.6,           # (dip) through the neighbour's kitchen door: the bloody flat
         "n5": 2.6,           # out of their front door ... (dip) the stairwell at dawn
         "mom3": 1.4, "me2": 0.4,
         "n6": 1.2,           # my eyes go down to her hand
         "lena3": 0.8, "mom4": 0.8}


def dur(k, text):
    p = os.path.join(HERE, "voices", "clips", k + ".wav")
    if os.path.exists(p):
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                     p], capture_output=True, text=True).stdout)
    return 0.6 + 0.36 * len(text.split()) + 0.35 * text.count("...")


t, times = 0.0, {}
for k, who, text in LINES:
    s = t + (GAP if times else 0) + EXTRA.get(k, 0)
    times[k] = (round(s, 2), round(s + dur(k, text), 2))
    t = times[k][1]
with open(os.path.join(HERE, "times.py"), "w") as f:
    f.write("# written by layout.py\nTIMES = {\n" + "".join(f"    {k!r}: {v},\n" for k, v in times.items()) +
            f"}}\nTAIL = {TAIL}\nTITLE = {TITLE}\n")
print("end", round(t + TAIL, 2))
