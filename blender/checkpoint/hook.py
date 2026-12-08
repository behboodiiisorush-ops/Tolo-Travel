"""4-second hook in front of every version of «ایست بازرسی» (user rule): «تو. باید با ما بیای.» -> «من؟ چرا؟»"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
sys.path.insert(0, HERE)
from brand import prepend_hook  # noqa: E402
import captions_cp as C  # noqa: E402
for v in ("voice", "sfx", "captions", "clean"):
    src = os.path.join(HERE, "out", f"cp_{v}.mp4")
    if os.path.exists(src):
        print(prepend_hook(src, C.HOOK[0], os.path.join(HERE, "out", f"cp_{v}_hook.mp4"), C.FILM, "می‌خوان کیان رو ببرن..."))
