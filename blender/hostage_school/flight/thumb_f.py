"""Short thumbnail for «پرواز بی‌بازگشت» -> out/f_thumb.jpg (oxygen masks dangling over the cabin).
Pass a frame number to try another one: thumb_f.py 3420"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
from thumb import thumb  # noqa: E402
F = int(sys.argv[1]) if len(sys.argv) > 1 else 3400
src = os.path.join(HERE, "frames", f"f_{F:04d}.png")
print(thumb(src, os.path.join(HERE, "out", "f_thumb.jpg"), series="داستان‌های POV", title="پرواز بی‌بازگشت",
            hook="ماسک‌ها افتادن… یعنی داریم سقوط می‌کنیم؟", badge="قسمت ۱", focus=0.5, focus_y=0.45, zoom=1.5))
