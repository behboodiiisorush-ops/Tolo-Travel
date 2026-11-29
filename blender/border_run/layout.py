"""Lay the lines out on the timeline -> times.py.  Uses voices/clips/<key>.wav when the user's recording has been
cut, otherwise an estimate from the text length.  EXTRA = seconds of action before a line."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402

GAP = 0.35
EXTRA = {"r1": 1.5,      # night highway, the needle on 140
         "r2": 1.4,      # rotor noise from above; the searchlight hits us
         "r3": 1.0,      # lights of the checkpoint ahead
         "g1": 0.6,
         "n3": 0.2,
         "r5": 2.0,      # shots: three bullets hit the windscreen
         "n4": 1.6,      # through the barrier
         "r6": 0.8, "r7": 1.4,
         "r8": 4.0,      # lights off, turn onto the dirt road, brake among the trees
         "n5": 3.6,      # out of the car, running into the forest
         "r9": 4.0,      # a forest house with a lit window
         "n6": 0.6}


def dur(key, text):
    p = os.path.join(HERE, "voices", "clips", key + ".wav")
    if os.path.exists(p):
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                    capture_output=True, text=True).stdout)
    return 0.45 + 0.072 * len(text.replace("\n", " "))


if __name__ == "__main__":
    t, times = 0.0, {}
    for key, who, text in LINES:
        s = t + (GAP if times else 0) + EXTRA.get(key, 0)
        e = s + dur(key, text)
        times[key] = (round(s, 2), round(e, 2))
        t = e
    with open(os.path.join(HERE, "times.py"), "w") as f:
        f.write("# written by layout.py\nTIMES = {\n")
        for k, (s, e) in times.items():
            f.write(f"    {k!r}: ({s}, {e}),\n")
        f.write("}\n")
    for k, v in times.items():
        print(k, v)
