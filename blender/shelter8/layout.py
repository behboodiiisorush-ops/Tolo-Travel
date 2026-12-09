"""Lines on the timeline -> times.py.  Uses voices/clips/<key>.wav when they exist, else estimates from the text."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
GAP = 0.5
EXTRA = {"n1": 0.6,            # the bus on the dark road; the engine coughs
         "resc1": 0.5, "resc2": 0.7,   # we roll in under the dead canopy
         "resc3": 0.3,
         "n2": 1.8,            # he walks out with the can
         "lena1": 2.2,         # the hose, the crickets ... then silence
         "n3": 0.8, "lena2": 0.7,      # the eyes; Lena bangs on the glass
         "me1": 0.3, "n4": 0.2,        # I jump into the driver's seat; every switch
         "n5": 1.0,            # the beam; the scream
         "resc4": 0.6,
         "n6": 2.2,            # driving again; his glove
         "lena3": 0.5, "resc5": 0.4, "n7": 0.6, "n8": 0.6}


def dur(k, text):
    p = os.path.join(HERE, "voices", "clips", k + ".wav")
    if os.path.exists(p):
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                    capture_output=True, text=True).stdout)
    return 0.075 * len(text.replace("\n", "")) + 0.9


t, times = 0.0, {}
for k, who, text in LINES:
    s = t + (GAP if times else 0) + EXTRA.get(k, 0)
    times[k] = (round(s, 2), round(s + dur(k, text), 2))
    t = times[k][1]
with open(os.path.join(HERE, "times.py"), "w") as f:
    f.write("# written by layout.py\nTIMES = {\n" + "".join(f"    {k!r}: {v},\n" for k, v in times.items()) + "}\n")
print("end", round(t, 2))
