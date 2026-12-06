"""Shorts thumbnail for «واگن آخر ۶»: the unmarked helicopter in the window above Lena hiding.
    python3 thumbnail.py  -> out/thumb_short.jpg (1080x1920)"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hotel"))
from thumbnail import text, cover, vignette, fade, RED, WHITE   # noqa: E402  (same helpers as «هتل»)
FR = lambda n: Image.open(os.path.join(HERE, "frames", f"f_{n:04d}.png")).convert("RGB")   # noqa: E731
W, H = 1080, 1920
heli = ImageEnhance.Contrast(FR(45)).enhance(1.25)
lena = ImageEnhance.Brightness(ImageEnhance.Contrast(FR(int(sys.argv[1]) if len(sys.argv) > 1 else 913)).enhance(1.2)).enhance(1.15)
top = cover(heli, W, 1150, 0.5, 0.45)
bot = cover(lena, W, 1000, 0.3, 0.45)
im = Image.new("RGB", (W, H))
im.paste(top, (0, 0))
low = Image.new("RGB", (W, H))
low.paste(bot, (0, H - 1000))
im = fade(im, low, 900, 1100)
im = vignette(im, 0.55)
text(im, (W // 2, 140), "واگن آخر ۶", 150, RED, stroke=4, glow=22)
text(im, (W // 2, 290), "بالگردِ بی‌نشون", 70, WHITE, stroke=3, glow=14)
text(im, (W // 2, 1010), "صدای مامان بود...", 90, WHITE, stroke=3, glow=18)
text(im, (W // 2, 1760), "یا تله؟", 170, RED, stroke=5, glow=24)
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
im.save(os.path.join(HERE, "out", "thumb_short.jpg"), quality=93)
print("thumb ok")
