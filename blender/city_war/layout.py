"""Lines on the timeline -> times.py.  Uses voices/clips/<key>.wav when they exist, else estimates from the text."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
GAP, TAIL = 0.35, 3.0
EXTRA = {"arian1": 1.2,     # phone buzzes, the alert slides in
         "me1": 1.6,        # the explosion: flash, boom, windows shake
         "n1": 0.8, "news1": 1.0, "me2": 0.6,
         "me3": 1.2,        # at the window: the street below
         "rez1": 1.0,       # banging on the door
         "rez3": 0.3, "news3": 0.4,
         "rez4": 2.6,       # down the stairs into the basement
         "arm1": 1.0,       # the lobby door is smashed upstairs
         "arm2": 0.8, "me6": 0.2,
         "str1": 2.4,       # out the back door into the alley, a stranger runs with us
         "arian5": 0.5,     # the shot: he falls beside us
         "me8": 2.0,        # out of the alley into the street fight
         "rez5": 0.5, "me9": 0.4, "me10": 0.8,
         "arian6": 2.0,     # a fighter falls by a burnt car; his rifle at Arian's feet
         "n4": 0.6, "n5": 0.5}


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
