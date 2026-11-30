"""Put the recorded lines on the timeline (story order, short gaps, pauses for the action) -> times.py.
Before the recording exists, a line's length is guessed from its words (so the scene can be built and tested)."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
GAP, TITLE, TAIL = 0.35, 2.0, 3.5
EXTRA = {"n1": TITLE + 0.3,
         "resc1": 0.2,
         "n2": 1.4,      # the one headlight flickers on; the eyes back off
         "mom1": 0.3,
         "n3": 1.0,      # dip to black -> dawn, the bus rolls towards the wall
         "old1": 0.6,
         "str2a": 0.5,   # look up at the loudspeaker
         "resc2": 0.3,
         "n4": 1.6,      # dip -> on foot at the gate; it starts to open
         "me1": 1.0,     # walk in, look round the street
         "str1a": 0.4, "str1b": 0.3, "mom2": 0.2, "str1c": 0.3, "old2": 0.3,
         "n5": 0.6,      # the bands
         "n6": 1.6,      # dip -> night, the children's hall
         "me2": 0.8, "lena1": 0.3, "me3": 0.3, "lena2": 0.3,
         "n7": 0.8,      # walk to the window at the end of the hall
         "me4": 0.4, "n8": 0.5,
         "str2b": 1.0,   # the lamp over the door turns red, a chime
         "lena3": 0.6, "me5": 0.4}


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
print("end", round(t, 2))
