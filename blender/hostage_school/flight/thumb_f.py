"""Short thumbnail for «پرواز بی‌بازگشت» -> out/f_thumb.jpg (oxygen masks dangling over the cabin).
Pass a frame number to try another one: thumb_f.py 3420"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
from thumb import thumb  # noqa: E402
F = int(sys.argv[1]) if len(sys.argv) > 1 else 3430
from PIL import Image, ImageFilter  # noqa: E402
fr = Image.open(os.path.join(HERE, "frames", f"f_{F:04d}.png")).convert("RGB")
sq = fr.crop((520, 0, 1240, 720)).resize((1080, 1080), Image.LANCZOS)  # masks + the woman looking up
src = fr.resize((3413, 1920)).crop((1166, 0, 2246, 1920)).filter(ImageFilter.GaussianBlur(30))
src.paste(sq, (0, 140))
print(thumb(src, os.path.join(HERE, "out", "f_thumb.jpg"), series="مدرسه‌ی گروگان‌ها", title="پرواز بی‌بازگشت",
            hook="ماسک‌ها افتادن… یعنی داریم سقوط می‌کنیم؟", badge="ویژه", focus=0.5, focus_y=0.5, zoom=1.0))
