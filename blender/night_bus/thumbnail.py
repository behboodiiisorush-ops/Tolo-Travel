"""Thumbnail options for the Short «قانون‌ها — اتوبوس شب» (1080x1920) -> out/thumb_A/B/C.jpg
    python3 thumbnail.py
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
W, H = 1080, 1920


def font(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


def base(frame, crop=None, zoom=1.0):
    im = Image.open(os.path.join(HERE, "frames", f"f_{frame:04d}.png")).convert("RGB")
    if zoom > 1:
        w, h = im.size
        cw, ch = int(w / zoom), int(h / zoom)
        cx, cy = crop or (w // 2, h // 2)
        x0, y0 = max(0, min(w - cw, cx - cw // 2)), max(0, min(h - ch, cy - ch // 2))
        im = im.crop((x0, y0, x0 + cw, y0 + ch))
    im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 80, 2))
    im = ImageEnhance.Contrast(im).enhance(1.15)
    return im


def shade(im, top=0.0, bottom=0.75):
    g = Image.new("L", (1, H))
    for y in range(H):
        u = y / H
        g.putpixel((0, y), int(255 * max(top * (1 - u / 0.3) if u < 0.3 else 0, bottom * max(0, (u - 0.5) / 0.5))))
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.composite(dark, im, g.resize((W, H)))


def text(d, xy, s, size, fill, stroke=(0, 0, 0), sw=6):
    d.text(xy, s, font=font(size), fill=fill, anchor="mm", direction="rtl", language="fa", stroke_width=sw, stroke_fill=stroke)


def card(d, xy, title, body):
    x, y = xy
    d.rounded_rectangle((x - 470, y - 95, x + 470, y + 95), 34, fill=(245, 245, 248))
    d.ellipse((x + 380, y - 70, x + 430, y - 20), fill=(120, 120, 130))
    text(d, (x + 240, y - 45), "ناشناس", 34, (90, 90, 100), sw=0)
    text(d, (x, y + 25), body, 50, (200, 20, 30), sw=0)


RED, WHITE, YEL = (235, 30, 40), (255, 255, 255), (255, 214, 40)
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)

# A: Arian frightened in the red light + the rule
a = shade(base(2380, (300, 600), 1.25), top=0.6)
d = ImageDraw.Draw(a)
card(d, (W // 2, 230), "ناشناس", "قانون ۸: از صندلیت بلند نشو.")
text(d, (W // 2, 1560), "همه پیاده شدن...", 110, WHITE)
text(d, (W // 2, 1720), "جز ما سه نفر", 130, YEL)
a.save(os.path.join(HERE, "out", "thumb_A.jpg"), quality=92)

# B: Kian standing up in red under the police light
b = shade(base(1232, (270, 420), 1.15), top=0.5)
d = ImageDraw.Draw(b)
text(d, (W // 2, 200), "پلیس نیستن.", 120, RED)
text(d, (W // 2, 1560), "تو از صندلیت", 115, WHITE)
text(d, (W // 2, 1720), "بلند می‌شدی؟", 130, YEL)
b.save(os.path.join(HERE, "out", "thumb_B.jpg"), quality=92)

# C: the dark empty bus, the wet red jacket at the back
c = shade(base(2580, (270, 440), 1.6), top=0.5, bottom=0.8)
d = ImageDraw.Draw(c)
text(d, (W // 2, 220), "من پشت سرتونم...", 105, WHITE)
text(d, (W // 2, 360), "توی همین اتوبوس", 90, RED)
text(d, (W // 2, 1650), "قانون‌ها — اتوبوس شب", 95, YEL)
c.save(os.path.join(HERE, "out", "thumb_C.jpg"), quality=92)
print("done")
