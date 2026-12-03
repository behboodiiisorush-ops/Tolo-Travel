"""Lines on the timeline -> times.py.  Uses voices/clips/<key>.wav when they exist, else estimates from the text."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
GAP = 0.6
EXTRA = {"n1": 1.4,           # the hook: across the river a torch blinks in the dark locomotive
         "gran1": 0.4, "mom1": 0.4, "lena1": 0.2,
         "n2": 1.0,            # cut: we push the old boat into the water
         "lena2": 0.8,
         "n3": 1.2,            # cut: the boat bumps against the near bank
         "lena3": 0.6, "rahim1": 1.2,   # the torch blinks inside the cab
         "n4": 0.6, "rahim2": 1.2,      # the door gives
         "n5": 0.8, "lena4": 0.6,
         "n6": 1.4,            # cut: the boat pulls away; the shadows stop at the water
         "rahim3": 0.8, "n7": 1.0,
         "lena5": 1.2}            # the curtain is open; the moon opens its eye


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
end_at = ""
if "--locked" in sys.argv:     # the frames are rendered: each recorded line starts on its rendered beat
    from times_rendered import TIMES as R, END_AT
    keys = [k for k, _, _ in LINES]
    for n, k in enumerate(keys):
        d = dur(k, "")
        nxt = R[keys[n + 1]][0] if n + 1 < len(keys) else END_AT
        assert R[k][0] + d <= nxt - 0.3, f"{k} does not fit its rendered slot"
        times[k] = (R[k][0], round(R[k][0] + d, 2))
    t, end_at = END_AT, f"END_AT = {END_AT}\n"
with open(os.path.join(HERE, "times.py"), "w") as f:
    f.write("# written by layout.py\n" + end_at + "TIMES = {\n" +
            "".join(f"    {k!r}: {v},\n" for k, v in times.items()) + "}\n")
print("end", round(t, 2))
