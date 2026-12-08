"""4-second hook in front of every delivered version of «پرواز بی‌بازگشت ۲» (the user, 2026-12-07): Bardia steps out
of the dark and turns — with the name big on it, then the whole film.  -> out/*_hook.mp4"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
from brand import prepend_hook  # noqa: E402
T0 = float(sys.argv[1]) if len(sys.argv) > 1 else 150.6      # Bardia comes out of the dark (T_BARDIA 150.77)
for n in ("f2_final", "f2_clean", "f2_captions", "f2_sfx_captions", "f2_short", "f2_short_clean"):
    src = os.path.join(HERE, "out", n + ".mp4")
    clean = os.path.join(HERE, "out", ("f2_short_clean" if "short" in n else "f2_clean") + ".mp4")
    print(prepend_hook(src, T0, os.path.join(HERE, "out", n + "_hook.mp4"), "پرواز بی‌بازگشت ۲", "خیلی وقته منتظرتون بودیم...",
                       hook_src=clean))
