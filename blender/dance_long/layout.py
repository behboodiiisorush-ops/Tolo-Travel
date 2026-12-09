"""Lay the lines out on the 6-minute timeline: each line after the previous one + a story pause (EXTRA) for the
action before it. Uses the user's recordings (takes/<key>.wav) when they exist, otherwise an estimate.
Writes times.py (read by captions.py)."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from script import SCRIPT  # noqa: E402
GAP = 0.35
EXTRA = {   # seconds of action BEFORE the line
    "m01": 7.0,    # opening: night outside the window, the train rocking, Lena with her bunny
    "m02": 0.6, "s01": 14.0,   # we walk through the vestibule into the bistro car
    "a02": 1.2, "l02": 2.5,    # Mom pays, hands Lena a roll
    "m04": 0.8, "a03": 16.0,   # walking back to wagon 8, sitting down; the man across the aisle taps the window
    "d01": 3.0, "g01": 1.0, "d02": 3.5,
    "l03": 7.0,    # he stands up and dances, wilder and wilder
    "y01": 1.5, "g02": 5.0,    # he dances down the aisle to her, lunges
    "y02": 0.3, "p01": 6.0,    # the struggle, the young man pulls him off; the chime
    "m06": 1.2, "m07": 1.0, "a05": 1.5, "y03": 3.0, "y04": 2.0,
    "k01": 6.0,    # the young man starts dancing too; panic; the conductor comes through the door
    "a06": 2.5, "m09": 0.8, "l06": 3.0, "a07": 0.5, "d03": 2.5, "g03": 3.5,
    "k02": 2.0, "a08": 1.0, "m11": 1.0, "k03": 1.0, "a09": 1.0, "m12": 0.6,
    "a10": 3.0, "l07": 2.0, "m14": 0.8, "g05": 2.5, "m15": 3.0, "k05": 2.0, "a11": 0.3,
    "a12": 7.0,    # the lever, the clunk, the lights die; I pull the door open — the gap
    "g06": 1.5, "k06": 1.2, "m16": 2.0, "l08": 0.8, "g07": 1.5, "m17": 1.5, "l09": 1.5, "a13": 2.0, "m18": 1.2,
}
TAIL = 6.0       # the gap keeps growing before the question card


def dur(key, text=""):
    p = os.path.join(HERE, "takes", key + ".wav")
    if not os.path.exists(p):
        return 0.6 + 0.07 * len(text)
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


if __name__ == "__main__":
    t, times = 0.0, {}
    for key, who, text, _ in SCRIPT:
        s = t + GAP + EXTRA.get(key, 0.0)
        e = s + dur(key, text)
        times[key] = (round(s, 2), round(e, 2))
        t = e
    with open(os.path.join(HERE, "times.py"), "w") as f:
        f.write("# written by layout.py\nTIMES = {\n")
        for k, (s, e) in times.items():
            f.write(f"    {k!r}: ({s}, {e}),\n")
        f.write(f"}}\nEND = {round(t + TAIL, 2)}\n")
    print("speech ends", round(t, 1), "film", round(t + TAIL, 1))
