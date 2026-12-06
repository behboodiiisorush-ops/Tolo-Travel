"""Thumbnails for «هتل هزار اتاق» ep. 1: the knife shadow of room 199 above the crowd of suspects.
    python3 thumbnail.py   -> out/thumb_short.jpg (1080x1920) and out/thumb_wide.jpg (1280x720)"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FR = lambda n: Image.open(os.path.join(HERE, "frames", f"f_{n:04d}.png")).convert("RGB")   # noqa: E731
RED, WHITE = (214, 24, 32), (245, 240, 232)


def font(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


def text(im, xy, s, size, fill, stroke=0, glow=None, anchor="mm"):
    if glow:                                         # soft dark halo so the words read on any picture
        g = Image.new("L", im.size, 0)
        ImageDraw.Draw(g).text(xy, s, font=font(size), fill=255, anchor=anchor, direction="rtl", language="fa",
                               stroke_width=stroke + glow // 2)
        g = g.filter(ImageFilter.GaussianBlur(glow))
        im.paste((0, 0, 0), (0, 0), g)
    ImageDraw.Draw(im).text(xy, s, font=font(size), fill=fill, anchor=anchor, direction="rtl", language="fa",
                            stroke_width=stroke, stroke_fill=(0, 0, 0))


def cover(img, w, h, cx=0.5, cy=0.5):
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = int((img.width - w) * cx)
    y = int((img.height - h) * cy)
    return img.crop((x, y, x + w, y + h))


def grade(img, contrast=1.25, warm=True):
    img = ImageEnhance.Contrast(img).enhance(contrast)
    if warm:
        r, g, b = img.split()
        img = Image.merge("RGB", (r.point(lambda v: min(255, int(v * 1.05))), g, b.point(lambda v: int(v * 0.88))))
    return img


def vignette(im, k=0.75):
    w, h = im.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).ellipse((-w * 0.25, -h * 0.15, w * 1.25, h * 1.15), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(min(w, h) * 0.18))
    dark = Image.new("RGB", (w, h), (0, 0, 0))
    return Image.composite(im, Image.blend(im, dark, k), m)


def fade(a, b, y0, y1):
    """b below a, blended between y0..y1"""
    m = Image.new("L", a.size, 0)
    d = ImageDraw.Draw(m)
    for y in range(a.height):
        v = 0 if y < y0 else 255 if y > y1 else int(255 * (y - y0) / (y1 - y0))
        d.line((0, y, a.width, y), fill=v)
    return Image.composite(b, a, m)


if __name__ == "__main__":
    knife = grade(FR(199), 1.3)          # the shadow lifting the knife, room 199
    crowd = grade(FR(1201), 1.2)         # the lobby: the masked man, Dr Elena, the judge and the guests

    # ---- vertical (Shorts) 1080x1920
    W, H = 1080, 1920
    top = cover(knife, W, 1280, 0.62, 0.30)
    bot = cover(ImageEnhance.Brightness(crowd).enhance(1.35), W, 900, 0.45, 0.70)
    im = Image.new("RGB", (W, H))
    im.paste(top, (0, 0))
    low = Image.new("RGB", (W, H))
    low.paste(bot, (0, H - 900))
    im = fade(im, low, 1080, 1300)
    im = vignette(im, 0.6)
    text(im, (W // 2, 150), "هتل هزار اتاق", 150, RED, stroke=4, glow=22)
    text(im, (W // 2, 300), "اتاق ۱۹۹ — نیمه‌شب", 62, WHITE, stroke=2, glow=14)
    text(im, (W // 2, 1090), "یکی از این‌ها قاتله", 92, WHITE, stroke=3, glow=18)
    text(im, (W // 2, 1790), "کی؟", 190, RED, stroke=5, glow=24)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    im.save(os.path.join(HERE, "out", "thumb_short.jpg"), quality=93)

    # ---- wide 1280x720: shadow on the right, the crowd on the left
    W, H = 1280, 720
    k = cover(knife, 640, H, 0.62, 0.28)
    c = cover(ImageEnhance.Brightness(crowd).enhance(1.4), 760, H, 0.35, 0.62)
    im = Image.new("RGB", (W, H))
    im.paste(c, (0, 0))
    right = Image.new("RGB", (W, H))
    right.paste(k, (W - 640, 0))
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for x in range(W):
        v = 0 if x < 560 else 255 if x > 720 else int(255 * (x - 560) / 160)
        d.line((x, 0, x, H), fill=v)
    im = Image.composite(right, im, m)
    im = vignette(im, 0.55)
    text(im, (370, 110), "هتل هزار اتاق", 96, RED, stroke=3, glow=16)
    text(im, (370, 600), "یکی از این‌ها قاتله... کی؟", 58, WHITE, stroke=3, glow=14)
    im.save(os.path.join(HERE, "out", "thumb_wide.jpg"), quality=93)
    print("thumbs ok")
