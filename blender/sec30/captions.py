"""Line times of «۳۰ ثانیه» (seconds). Fixed beats; the user's takes are fitted into these slots."""
import os, subprocess
from script import SCRIPT, NAMES
HERE = os.path.dirname(os.path.abspath(__file__))
START = {"l1": 0.3, "a1": 1.6, "l2": 5.4, "a2": 8.6, "l3": 11.2, "m1": 13.4, "a3": 17.7, "a4": 21.0, "l4": 22.5}
PERSON = {"arian": "Me", "lena": "Lena", "man": "Man"}


def dur(k, text):
    p = os.path.join(HERE, "takes", k + ".wav")
    if os.path.exists(p):
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                    capture_output=True, text=True).stdout)
    return 0.4 + 0.065 * len(text)


CAPTIONS = [(START[k], START[k] + dur(k, x), PERSON[w], x) for k, w, x, d in SCRIPT]
T = {k: START[k] for k, *_ in SCRIPT}
E = {k: START[k] + dur(k, x) for k, w, x, d in SCRIPT}
WHO = {k: w for k, w, *_ in SCRIPT}
END = 24.6        # the hand from the empty platform: freeze + «دست کی بود؟»
TITLE = "۳۰ ثانیه"
