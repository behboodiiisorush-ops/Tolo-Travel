"""Thumbnails (1080x1920, for Shorts) of «بدل ۲» from the rendered frames.  python3 thumbnail.py -> out/thumb_*.jpg"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import post  # noqa: E402  (fonts, Persian text drawing, branding)
W, H = 1080, 1920


def frame(n, crop=None):
    im = Image.open(os.path.join(HERE, "frames", f"f_{n:04d}.png")).convert("RGB")
    if crop:
        im = im.crop(crop)
    return im


def fit(im, w, h):
    r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r + 1), int(im.height * r + 1)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def grade(im, red=0.18, dark=0.85):
    im = ImageEnhance.Contrast(im).enhance(1.25)
    im = ImageEnhance.Brightness(im).enhance(dark)
    return Image.blend(im, Image.new("RGB", im.size, (120, 0, 10)), red)


def vignette(im, k=0.75):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse((-W * 0.25, -H * 0.12, W * 1.25, H * 1.12), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(160))
    return Image.composite(im, Image.blend(im, Image.new("RGB", im.size, (0, 0, 0)), k), m)


def tear(d, y, amp=38, n=14, w=16, col=(200, 10, 20)):
    pts = [(int(i * W / n), y + (amp if i % 2 else -amp)) for i in range(n + 1)]
    d.line(pts, fill=(0, 0, 0), width=w + 14)
    d.line(pts, fill=col, width=w)


# A: split - top: Mom with red eyes; bottom: the false Lena's face splitting open
top = grade(fit(frame(1691, (0, 170, 540, 650)), W, H // 2), 0.12)
bot = grade(fit(frame(863, (0, 40, 540, 520)), W, H // 2), 0.22, 0.95)
A = Image.new("RGB", (W, H))
A.paste(top, (0, 0))
A.paste(bot, (0, H // 2))
A = vignette(A, 0.6)
d = ImageDraw.Draw(A)
tear(d, H // 2)
post.draw_text(d, (W // 2, H // 2 - 4), "کدومشون آدمه؟", 110, fill=(255, 235, 120), stroke=14)
post.draw_text(d, (W // 2, 1800), "بدل ۲", 150, fill=(255, 255, 255), stroke=16)
A = post.brand(A, post.FILM)
A.save(os.path.join(HERE, "out", "thumb_A.jpg"), quality=93)

# B: Mom alone, red eyes, close - «مامان... پلک نمی‌زنه»
B = vignette(grade(fit(frame(1697, (30, 40, 510, 900)), W, H), 0.14, 0.9), 0.7)
d = ImageDraw.Draw(B)
post.draw_text(d, (W // 2, 1420), "مامان...\nپلک نمی‌زنه", 150, fill=(255, 235, 120), stroke=15)
post.draw_text(d, (W // 2, 1740), "بدل ۲", 170, fill=(255, 255, 255), stroke=15)
B = post.brand(B, post.FILM)
B.save(os.path.join(HERE, "out", "thumb_B.jpg"), quality=93)
print("ok")
