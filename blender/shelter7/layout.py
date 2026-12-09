"""Lines on the timeline -> times.py.  Uses voices/clips/<key>.wav when they exist, else estimates from the text."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
GAP = 0.5
EXTRA = {"radio1": 0.3,        # the hook: the radio crackles in the dark bus at once
         "lena1": 0.3, "n1": 0.6, "resc1": 0.5, "resc2": 0.0, "me1": 0.3,
         "n2": 0.5,            # he pushes up his sleeve: the scar of a white band, number one
         "resc3": 0.6,
         "radio2": 1.2,        # the radio again
         "n3": 1.0,            # the engine dies; one headlight
         "resc4": 0.5, "n4": 1.4,       # out of the dark they come
         "lena2": 0.6, "n5": 0.8,
         "n6": 0.8,            # she stands in front of them and pushes them back
         "lena3": 1.0, "n7": 0.6,
         "resc5": 1.2,         # the engine catches
         "lena4": 1.2}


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
