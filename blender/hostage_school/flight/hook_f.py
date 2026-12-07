"""4-second hook in front of every delivered version of «پرواز بی‌بازگشت» (the user, 2026-12-07): the brace —
«سرها پایین!», the masks, the screams — with the name big on it, then the whole film.  -> out/*_hook.mp4"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
from brand import prepend_hook  # noqa: E402
T0 = 159.6
for n in ("f_final", "f_clean", "f_captions", "f_sfx_captions", "f_short", "f_short_clean"):
    src = os.path.join(HERE, "out", n + ".mp4")
    print(prepend_hook(src, T0, os.path.join(HERE, "out", n + "_hook.mp4"), "پرواز بی‌بازگشت", "سوخت تموم شد..."))
