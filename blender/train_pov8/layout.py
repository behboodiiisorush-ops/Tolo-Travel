"""Lay the cut lines (voices/clips/<key>.wav) out on the timeline -> times.py.  EXTRA = seconds of action before a line."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402

GAP = 0.35
EXTRA = {"n1": 1.6,       # in the middle of the rails; the shadow with a lantern on the far deck
         "n2": 0.6,       # I look back: only the train in the dark
         "lena2": 3.6,    # three taps of a stick on the rail
         "lena3": 2.4,    # the train horn, again and again
         "gran2": 0.8,
         "lena4": 2.6,    # a sleeper breaks under Lena; she drops, the rope holds
         "n4": 2.6,       # we pull her up; the rails behind us fall into the river
         "gran4": 2.4,    # off the bridge on the far bank
         "lena5": 0.4,
         "mom1": 1.4,     # Mom by the fallen helicopter, her leg under the skid
         "n5": 1.0,       # the hug
         "gran5": 2.8,    # the horn stops; the train lights go out one by one
         "n6": 0.8}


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
