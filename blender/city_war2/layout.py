"""Lines on the timeline -> times.py.  Uses voices/clips/<key>.wav when they exist, else estimates from the text."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
GAP, TAIL = 0.35, 3.0
EXTRA = {"me1": 1.0,        # behind the burnt car, gunfire all round
         "rez1": 0.5, "me2": 0.3,
         "n1": 2.2,         # we drag Rezaei across the street into the pharmacy
         "arian2": 0.5, "me3": 0.3,
         "rez2": 1.5,       # the belt is pulled tight
         "radio1": 1.2,     # the pocket radio crackles on
         "radio2": 0.2,
         "me4": 1.5,        # silence... the shop door creaks
         "arian3": 0.4, "me5": 0.2, "fa2": 0.5,
         "me6": 0.8,        # a box of pills from the shelf
         "fa3": 0.5, "fa4": 0.4,
         "n2": 1.2,         # he slips out
         "me7": 0.8, "me8": 0.3, "arian4": 0.4, "arian5": 0.3, "rez3": 0.6, "rez4": 0.6,
         "n3": 1.5,         # out through the back streets, carrying Rezaei
         "sol1": 2.5,       # the bridge: soldiers behind sandbags
         "sol2": 0.3,
         "me9": 1.2,        # I put my rifle down on the road
         "arian6": 0.8, "me10": 0.5, "sol3": 0.6, "n4": 1.0}


def dur(k, text):
    p = os.path.join(HERE, "voices", "clips", k + ".wav")
    if os.path.exists(p):
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                    capture_output=True, text=True).stdout)
    return 0.075 * len(text.replace("\n", "")) + 0.6


t, times = 0.0, {}
for k, who, text in LINES:
    s = t + (GAP if times else 0) + EXTRA.get(k, 0)
    times[k] = (round(s, 2), round(s + dur(k, text), 2))
    t = times[k][1]
with open(os.path.join(HERE, "times.py"), "w") as f:
    f.write("# written by layout.py\nTIMES = {\n" + "".join(f"    {k!r}: {v},\n" for k, v in times.items()) +
            f"}}\nTAIL = {TAIL}\nTITLE = 0.0\n")
print("end", round(t, 2))
