"""Put the recorded lines on the timeline (story order, short gaps, pauses for the action) -> times.py.
Before the recording exists, a line's length is guessed from its words (so the scene can be built and tested)."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
GAP, TITLE, TAIL = 0.35, 2.0, 3.5
EXTRA = {"n1": TITLE + 0.3,
         "lena1": 0.6,   # through the back door, into the corridor
         "me1": 0.2,
         "n2": 0.8,      # along the corridor to the blue door
         "n3": 1.6,      # dip -> the adults' hall, look round
         "lena2": 0.6, "mom1": 0.5, "me2": 0.4, "mom2": 0.3,
         "n4": 0.6,      # the hand, the eyes
         "mom3": 0.3, "lena3": 0.3,
         "spk1": 1.0,    # red light, siren
         "n5": 0.4,
         "mom4": 0.5,    # she pulls off her band
         "me3": 0.2, "mom5": 0.3,
         "n6": 0.8,      # two white suits in the doorway
         "str1": 0.3,
         "n7": 0.8,      # Mom turns; we run for the vent
         "n8": 1.6,      # dip -> the vent, crawl; dip -> outside the wall
         "resc1": 0.6, "lena4": 1.0,   # into the bus
         "n9": 0.8, "lena5": 0.4}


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
