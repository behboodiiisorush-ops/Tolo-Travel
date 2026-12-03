"""Lay the cut lines (voices/clips/<key>.wav) out on the timeline -> times.py.  EXTRA = seconds of action before a line."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402

GAP = 0.35
EXTRA = {"lena1": 3.2,    # in the lift: the doors close, I press 7, we start to rise
         "lena2": 2.6,    # 7 goes by... 8, 9, 10, the light flickers, 13
         "n1": 2.2,       # ding; the doors open on a grey copy of our floor
         "lena3": 1.0,
         "voice1": 1.4,   # our door down the corridor, half open, dark
         "n2": 1.6,       # my phone buzzes: a message from Mom
         "me3": 1.0,      # a tall shadow comes out of our door
         "lena5": 3.2,    # the doors close on grey hands, the lift drops, 7, ding, light
         "lena6": 1.0,
         "voice3": 1.8}   # behind the closed lift doors


def dur(key):
    if not os.path.exists(os.path.join(HERE, "voices", "clips", key + ".wav")):     # before the recording: estimate
        text = [t for k, w, t in LINES if k == key][0]
        return round(0.9 + 0.075 * len(text), 2)
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          os.path.join(HERE, "voices", "clips", key + ".wav")], capture_output=True, text=True).stdout
    return float(out)


if __name__ == "__main__":
    t, times = 0.0, {}
    for key, who, text in LINES:
        s = t + (GAP if times else 0) + EXTRA.get(key, 0)
        e = s + dur(key)
        times[key] = (round(s, 2), round(e, 2))
        t = e
    with open(os.path.join(HERE, "times.py"), "w") as f:
        f.write("# written by layout.py from voices/clips\nTIMES = {\n")
        for k, (s, e) in times.items():
            f.write(f"    {k!r}: ({s}, {e}),\n")
        f.write("}\n")
    for k, v in times.items():
        print(k, v)
