"""Lines on the timeline -> times.py.  Uses voices/clips/<key>.wav when they exist, else estimates from the text."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
GAP = 0.6
EXTRA = {"tv1": 0.45,          # the hook: cartoon for a blink, then the beep and the red screen
         "n1": 0.5, "tv2": 0.9,
         "n2": 0.6,            # the lamp clicks off; the strip of white light on the carpet
         "tv3": 0.9,
         "st1": 2.2,           # three knocks first
         "n3": 0.8, "st2": 1.2,  # the handle moves
         "n4": 0.6,
         "tv4": 1.6,           # the TV goes black... and comes back by itself
         "n5": 0.9,
         "n6": 2.4}            # the curtain is open; the moon opens its eye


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
