"""Textures for «فقط یک صدا»: the phone's emergency alert, the library sign, the exit sign, book spines."""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "textures")
FB = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FR = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-Regular.ttf")


def f(p, s):
    return ImageFont.truetype(p if os.path.exists(p) else FB, s, layout_engine=ImageFont.Layout.RAQM)


def t(d, xy, s, font, fill, anchor="mm"):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, direction="rtl", language="fa")


def phone():
    W, H = 540, 1100
    im = Image.new("RGB", (W, H), (8, 10, 16))
    d = ImageDraw.Draw(im)
    t(d, (W // 2, 120), "۲۰:۱۳", f(FB, 120), (230, 235, 245))
    t(d, (W // 2, 205), "سه‌شنبه", f(FR, 40), (160, 170, 185))
    d.rounded_rectangle((28, 330, W - 28, 860), 34, fill=(250, 248, 246))
    d.rounded_rectangle((28, 330, W - 28, 450), 34, fill=(205, 22, 28))
    d.rectangle((28, 410, W - 28, 450), fill=(205, 22, 28))
    t(d, (W // 2, 392), "⚠ هشدار اضطراری", f(FB, 54), (255, 255, 255))
    for i, (s, sz, col) in enumerate((("ساکت بمانید.", 62, (20, 20, 22)),
                                       ("آن‌ها با صدا شکار می‌کنند.", 46, (40, 40, 44)),
                                       ("فقط یک صدا کافی است.", 52, (190, 20, 26)))):
        t(d, (W // 2, 530 + i * 105), s, f(FB, sz), col)
    t(d, (W // 2, 820), "همین حالا", f(FR, 34), (120, 120, 128))
    im.save(os.path.join(OUT, "phone_alert.png"))


def sign():
    im = Image.new("RGB", (1600, 360), (18, 22, 30))
    d = ImageDraw.Draw(im)
    t(d, (800, 185), "کتابخانه", f(FB, 230), (235, 240, 250))
    im.save(os.path.join(OUT, "library_sign.png"))
    im = Image.new("RGB", (600, 240), (10, 120, 60))
    d = ImageDraw.Draw(im)
    t(d, (300, 125), "خروج", f(FB, 150), (240, 255, 245))
    im.save(os.path.join(OUT, "exit_sign.png"))


def books():
    rnd = random.Random(5)
    W, H = 1024, 512
    im = Image.new("RGB", (W, H), (40, 28, 20))
    d = ImageDraw.Draw(im)
    for row in range(4):
        y0 = row * 128 + 10
        x = 0
        while x < W:
            w = rnd.randint(14, 34)
            h = rnd.randint(85, 115)
            c = rnd.choice([(120, 30, 30), (30, 60, 110), (40, 90, 50), (150, 120, 40), (90, 50, 90), (170, 160, 140),
                            (60, 60, 64), (130, 70, 30)])
            d.rectangle((x, y0 + 118 - h, x + w - 2, y0 + 118), fill=c)
            d.line((x + 3, y0 + 118 - h + 12, x + w - 5, y0 + 118 - h + 12), fill=tuple(min(255, v + 50) for v in c), width=2)
            x += w
        d.rectangle((0, y0 + 118, W, y0 + 128), fill=(70, 48, 32))
    im.save(os.path.join(OUT, "books.png"))


def fog():
    rnd = random.Random(9)
    W, H = 1024, 256
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for _ in range(120):
        x, y, r = rnd.randrange(W), rnd.randrange(40, H), rnd.randint(30, 110)
        d.ellipse((x - r * 2, y - r, x + r * 2, y + r), fill=rnd.randint(40, 140))
    im = im.filter(ImageFilter.GaussianBlur(28))
    g = Image.linear_gradient("L").resize((W, H))            # denser at the ground
    im = Image.composite(im, Image.new("L", (W, H), 0), g)
    im.save(os.path.join(OUT, "fog.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    phone(); sign(); books(); fog()
    print("ok")
