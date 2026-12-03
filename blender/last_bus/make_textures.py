"""Textures for «ایستگاه آخر»: LED destination signs and the fogged bus window with the two names.
Run with: python3 make_textures.py"""

import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
OUT = os.path.join(HERE, "textures")


def f(size):
    return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)


def led(text, name, col=(255, 150, 20)):
    im = Image.new("RGB", (1024, 160), (8, 8, 8))
    d = ImageDraw.Draw(im)
    d.text((512, 80), text, font=f(92), fill=col, anchor="mm", direction="rtl", language="fa")
    # dot-matrix look: black grid lines
    for x in range(0, 1024, 8):
        d.line((x, 0, x, 160), fill=(8, 8, 8), width=2)
    for y in range(0, 160, 8):
        d.line((0, y, 1024, y), fill=(8, 8, 8), width=2)
    im.save(os.path.join(OUT, name))


def fog_names():
    W, H = 1024, 640
    rnd = random.Random(4)
    im = Image.new("RGB", (W, H), (150, 160, 168))
    d = ImageDraw.Draw(im)
    for _ in range(900):  # condensation drops
        x, y, r = rnd.randrange(W), rnd.randrange(H), rnd.uniform(1, 4)
        c = rnd.randint(170, 200)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(c, c + 4, c + 8))
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    # names wiped by a finger: dark, sharp strokes where the fog is gone, a few drips running down
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for text, (x, y) in (("آرین", (W * 0.34, H * 0.42)), ("نینا", (W * 0.68, H * 0.6))):
        md.text((x, y), text, font=f(165), fill=255, anchor="mm", direction="rtl", language="fa")
        bbox = md.textbbox((x, y), text, font=f(165), anchor="mm", direction="rtl", language="fa")
        for _ in range(5):
            dx = rnd.uniform(bbox[0] + 20, bbox[2] - 20)
            y0 = bbox[3] - 30
            md.line((dx, y0, dx + rnd.uniform(-3, 3), y0 + rnd.uniform(60, 180)), fill=255, width=7)
    mask = mask.filter(ImageFilter.GaussianBlur(1.5))
    dark = Image.new("RGB", (W, H), (20, 26, 34))
    im = Image.composite(dark, im, mask)
    im.save(os.path.join(OUT, "fog_names.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    led("ایستگاه بعد: پایانه", "led_next.png")
    led("ایستگاه آخر", "led_last.png", (255, 60, 40))
    fog_names()
    print("textures ok")


if __name__ == "__main__":
    main()
