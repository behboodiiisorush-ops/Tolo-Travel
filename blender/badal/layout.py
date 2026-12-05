"""Lines -> timeline (story order, gaps, pauses for the action) -> times.py.
Uses voices/clips/<key>.wav when the user's recording is cut, otherwise guesses from the words."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
GAP, TITLE, TAIL = 0.35, 2.0, 2.5
EXTRA = {"n1": TITLE + 1.5,   # the street below: the thing crouched over a body under a flickering lamp
         "n2": 0.6,
         "rahim1": 2.2,       # it stands up as Rahim, looks up at our window... then knocks on our door
         "mom1": 0.3, "lena1": 0.4,
         "n3": 0.8,           # to the door, the peephole
         "rahim2": 0.8,       # he tilts his head, doesn't blink
         "mom2": 0.4,
         "n4": 1.8,           # dip: the bedroom, the lights die
         "fake1": 1.2, "mom3": 0.6, "me1": 0.8, "mom4": 0.8,
         "fake2": 0.7,
         "n5": 2.2,           # the face splits open, it lunges; out of the window
         "me2": 1.6, "lena2": 0.3,
         "lena3": 1.4}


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
