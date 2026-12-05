"""Story time -> real time. The script (captions.py, scene.py) is written in story seconds; the voices decide how long
each line really is (PERSIAN_VOICE_SYSTEM manifest). W() stretches every line's slot to its recording, keeps the gaps.
    W(t_story) -> t_real, Winv(t_real) -> t_story, LINES_REAL, BEATS_REAL, PARTS_REAL, END_REAL"""
import json, os, bisect
from captions import LINES, BEATS, PARTS, END
HERE = os.path.dirname(os.path.abspath(__file__))
MAN = os.path.join(HERE, "..", "..", "PERSIAN_VOICE_SYSTEM", "AUDIO_OUTPUT", "HOTEL_1000_ROOMS", "S01_E01", "manifest.json")
_m = {x["line"]: x for x in json.load(open(MAN))}
PAD = 0.15
XS, YS = [0.0], [0.0]
for i, (a, b, who, text) in enumerate(LINES, 1):
    dur = max(b - a, _m[i]["duration"] + PAD)
    ya = YS[-1] + (a - XS[-1])
    XS += [a, b]
    YS += [ya, ya + dur]
XS.append(END)
YS.append(YS[-1] + END - XS[-2])


def _interp(x, xs, ys):
    if x <= xs[0]:
        return ys[0] + (x - xs[0])
    if x >= xs[-1]:
        return ys[-1] + (x - xs[-1])
    k = bisect.bisect_right(xs, x) - 1
    u = (x - xs[k]) / max(1e-9, xs[k + 1] - xs[k])
    return ys[k] + u * (ys[k + 1] - ys[k])


def W(t):
    return _interp(t, XS, YS)


def Winv(t):
    return _interp(t, YS, XS)


LINES_REAL = [(round(W(a), 3), round(W(a) + _m[i]["duration"], 3), who, text, _m[i]["file"])
              for i, (a, b, who, text) in enumerate(LINES, 1)]
BEATS_REAL = {k: round(W(v), 3) for k, v in BEATS.items()}
PARTS_REAL = {k: (round(W(a), 3), round(W(b), 3)) for k, (a, b) in PARTS.items()}
END_REAL = round(W(END), 3)
if __name__ == "__main__":
    print("END", END, "->", END_REAL)
    for k, v in PARTS_REAL.items():
        print(k, PARTS[k], "->", v)
    json.dump(dict(end=END_REAL, parts=PARTS_REAL, beats=BEATS_REAL, lines=LINES_REAL), open(os.path.join(HERE, "timing.json"), "w"),
              ensure_ascii=False, indent=1)
