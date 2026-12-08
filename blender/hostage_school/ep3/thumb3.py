"""Short thumbnail for ep3 «پدر» -> out/s3_thumb.jpg (father in the yard between the attackers, seen from the window).
Uses the final frame if it is rendered, else the test still."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
from thumb import thumb  # noqa: E402
F = 829
src = os.path.join(HERE, "frames", f"f_{F:04d}.png")
if not os.path.exists(src):
    src = os.path.join(HERE, "test", f"s_{F:04d}.png")
print(thumb(src, os.path.join(HERE, "out", "s3_thumb.jpg"), series="مدرسه‌ی گروگان‌ها", title="پدر",
            hook="بابام اینجا چی کار می‌کنه؟", badge="قسمت ۳", focus=0.5, focus_y=0.56, zoom=1.8))
