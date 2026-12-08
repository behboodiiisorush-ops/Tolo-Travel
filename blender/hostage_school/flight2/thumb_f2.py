"""Thumbnails for «پرواز بی‌بازگشت ۲» -> out/f2_thumb.jpg (Short, 1080x1920) + out/f2_thumb_long.jpg (16:9):
Bardia, missing since the landing, back out of the dark in front of the broken plane at night.
Pass a frame number to try another one: thumb_f2.py 3740"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
from thumb import thumb  # noqa: E402
import thumb as TH  # noqa: E402
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter  # noqa: E402
F = int(sys.argv[1]) if len(sys.argv) > 1 else 3720
BX = 630                                                     # Bardia's x in the frame
HOOK = ("بردیا گم شده بود…", "حالا از کجا پیداش شد؟")
fr = Image.open(os.path.join(HERE, "frames", f"f_{F:04d}.png")).convert("RGB")
sq = fr.crop((BX - 250, 120, BX + 250, 620)).resize((1080, 1080), Image.LANCZOS)   # Bardia close
src = fr.resize((3413, 1920)).crop((1166, 0, 2246, 1920)).filter(ImageFilter.GaussianBlur(30))
src.paste(sq, (0, 200))
print(thumb(src, os.path.join(HERE, "out", "f2_thumb.jpg"), series="", title="پرواز بی‌بازگشت",
            hook=" ".join(HOOK), badge="قسمت ۲", focus=0.5, focus_y=0.5, zoom=1.0))

# the long (16:9) thumbnail: Bardia moved to the left third, title + hook on the right
LW, LH = 1280, 720
im = Image.new("RGB", (LW, LH), fr.getpixel((1270, 10)))
im.paste(fr, (330 - BX, 0))
im = ImageEnhance.Contrast(im).enhance(1.15)
im = ImageEnhance.Color(im).enhance(1.25)
sh = Image.new("L", (LW, LH))
px = sh.load()
for x in range(LW):
    a = int(225 * max(0.0, (x - 560) / 720) ** 1.1)
    for y in range(LH):
        px[x, y] = a
im = Image.composite(Image.new("RGB", (LW, LH)), im, sh)
d = ImageDraw.Draw(im)
lg = Image.open(TH.LOGO).convert("RGBA").resize((110, 110), Image.LANCZOS)
im.paste(lg, (26, 22), lg)
cx = 985
f, b = TH._fit(d, "قسمت ۲", 50, 400)
bw, bh = b[2] - b[0] + 46, b[3] - b[1] + 26
d.rounded_rectangle((cx - bw / 2, 110, cx + bw / 2, 110 + bh), radius=14, fill=(220, 30, 40))
d.text((cx - (b[2] - b[0]) / 2 - b[0], 123 - b[1]), "قسمت ۲", font=f, fill="white", direction="rtl", language="fa")
y = 110 + bh + 24
for line in ("پرواز", "بی‌بازگشت"):
    f, b = TH._fit(d, line, 124, 560)
    d.text((cx - (b[2] - b[0]) / 2 - b[0], y - b[1]), line, font=f, fill="white", stroke_width=10, stroke_fill="black",
           direction="rtl", language="fa")
    y += b[3] - b[1] + 28
for line in HOOK:
    f, b = TH._fit(d, line, 48, 560)
    d.text((cx - (b[2] - b[0]) / 2 - b[0], y + 10 - b[1]), line, font=f, fill=(255, 222, 40), stroke_width=6,
           stroke_fill="black", direction="rtl", language="fa")
    y += b[3] - b[1] + 22
im.save(os.path.join(HERE, "out", "f2_thumb_long.jpg"), quality=93)
print(os.path.join(HERE, "out", "f2_thumb_long.jpg"))
