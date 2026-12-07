"""The user's rule (7 Dec): every delivered version starts with the film's most exciting 4 s (picture + sound) with
the film's name on it, then the whole film.  python3 hook.py  -> out/badal2_*_hook.mp4"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
sys.path.insert(0, HERE)
from brand import prepend_hook  # noqa: E402
from captions import KEY_OF  # noqa: E402
T0 = KEY_OF["lenaA2"][1] - 0.2      # the heart on the real one -> the false Lena's face splits open and lunges
for v in ("voice", "sfx", "captions", "clean"):
    src = os.path.join(HERE, "out", f"badal2_{v}.mp4")
    if os.path.exists(src):
        print(prepend_hook(src, T0, os.path.join(HERE, "out", f"badal2_{v}_hook.mp4"), "بدل ۲", "کدومشون آدمه؟"))
