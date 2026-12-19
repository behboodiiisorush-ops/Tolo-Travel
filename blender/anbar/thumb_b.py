"""Short thumbnail for «انبار آتش‌گرفته» v2: my phone at 2 % in the burning warehouse (a post frame, UI drawn)
    python3 thumb_b.py [frame index]  -> out/anbarb_thumb.png"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from thumb import thumb  # noqa: E402
import post_b  # noqa: E402
i = int(sys.argv[1]) if len(sys.argv) > 1 else 975
img = post_b.frame(i, i / post_b.FPS)
thumb(img, os.path.join(HERE, "out/anbarb_thumb.png"), "داستان‌های POV", "انبار آتش‌گرفته", "گوشیم فقط ۲٪ شارژ داره...",
      "۲٪", focus=0.5, focus_y=0.5)
print("out/anbarb_thumb.png")
