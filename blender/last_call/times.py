"""Start/end time of every line: real clip length when voices/clips/<key>.wav exists, else an estimate."""
import os, subprocess
from captions import LINES

HERE = os.path.dirname(os.path.abspath(__file__))


FROZEN = True      # the film is rendered on these slots; recorded lines are fitted to them (fit_voices.py)


def dur(key, text):
    p = os.path.join(HERE, "voices", "clips", key + ".wav")
    if os.path.exists(p) and not FROZEN:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                             capture_output=True, text=True).stdout
        return float(out)
    return 0.45 + len(text.replace("\n", " ")) / 13.0


T = {}
t = 0.0
for k, who, text, pause in LINES:
    t += pause
    d = dur(k, text)
    T[k] = (t, t + d, who)
    t += d
SHOT = T["o4"][1] + 0.7
BLACK = SHOT + 0.05
END = SHOT + 5.0          # silence, far horn, «۰۲:۱۳»; the question card is added in post
CAPTIONS = [(a, b, w, next(x for kk, _, x, _ in LINES if kk == k)) for k, (a, b, w) in T.items()]


def at(k, i=0):
    return T[k][i]


if __name__ == "__main__":
    for k, (a, b, w) in T.items():
        print(f"{k:4s} {w:9s} {a:7.2f} {b:7.2f}")
    print("END", round(END, 2), "frames", int(END * 24))
