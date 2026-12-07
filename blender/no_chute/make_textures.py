"""Ground seen from 4 km up for «بدون چتر»: patchwork fields, a river and roads (cartoon colours)."""
import os
import random

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "textures")


def fields():
    rnd = random.Random(3)
    W = 2048
    im = Image.new("RGB", (W, W), (110, 160, 80))
    d = ImageDraw.Draw(im)
    cols = [(120, 170, 70), (160, 190, 90), (200, 185, 110), (95, 140, 65), (180, 160, 90), (140, 175, 95),
            (210, 200, 130), (80, 125, 60)]
    y = 0
    while y < W:
        h = rnd.randint(60, 180)
        x = 0
        while x < W:
            w = rnd.randint(70, 220)
            c = rnd.choice(cols)
            d.rectangle((x, y, x + w, y + h), fill=c)
            for k in range(0, w, 12):  # furrows
                d.line((x + k, y, x + k, y + h), fill=tuple(max(0, v - 12) for v in c), width=2)
            x += w
        y += h
    for _ in range(140):  # little tree clumps
        x, y, r = rnd.randrange(W), rnd.randrange(W), rnd.randint(8, 22)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(50, 95, 45))
    pts = [(0, 700)]
    for k in range(1, 12):
        pts.append((k * W / 11, 700 + rnd.randint(-220, 220)))
    d.line(pts, fill=(70, 140, 200), width=34)
    d.line([(0, 1500), (W, 1300)], fill=(150, 150, 150), width=12)
    d.line([(900, 0), (1100, W)], fill=(150, 150, 150), width=10)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    im.save(os.path.join(OUT, "fields.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fields()
    print("textures ok")
