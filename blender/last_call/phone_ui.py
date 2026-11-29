"""Phone screens (540x1170 PNG) for «آخرین تماس»: lock screen + message, the incoming call from my own number,
the call in progress.  python3 phone_ui.py  ->  ui/*.png"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
OUT = os.path.join(HERE, "ui")
W, H = 540, 1170
MY_NUMBER = "۰۹۱۲ ۴۷۳ ۰۲۱۳"


def f(size):
    return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)


def fa(d, xy, s, size, fill=(255, 255, 255), anchor="mm"):
    d.text(xy, s, font=f(size), fill=fill, anchor=anchor, direction="rtl", language="fa")


def wallpaper():
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(12 + 18 * k), int(16 + 10 * k), int(32 + 24 * (1 - k))))
    return im


def status(d, clock):
    fa(d, (40, 30), clock, 26, anchor="lm")
    d.rectangle([W - 70, 20, W - 30, 40], outline=(255, 255, 255), width=2)
    d.rectangle([W - 68, 22, W - 50, 38], fill=(255, 255, 255))


def lock(clock, message=None):
    im = wallpaper()
    d = ImageDraw.Draw(im)
    status(d, "")
    fa(d, (W / 2, 250), clock, 150)
    fa(d, (W / 2, 360), "یکشنبه", 34, (210, 215, 230))
    if message:
        card = Image.new("RGBA", (W - 60, 170), (255, 255, 255, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle([0, 0, W - 61, 169], 30, fill=(235, 238, 245, 225))
        fa(cd, (W - 100, 42), "ناشناس", 30, (20, 20, 30), anchor="rm")
        fa(cd, (60, 42), "الان", 24, (90, 90, 100), anchor="lm")
        fa(cd, (W - 100, 110), message, 34, (10, 10, 15), anchor="rm")
        cd.ellipse([W - 92, 22, W - 72, 42], fill=(60, 170, 90))
        im.paste(card, (30, 520), card)
    return im


def call(state, seconds=0):
    im = wallpaper().filter(ImageFilter.GaussianBlur(4))
    d = ImageDraw.Draw(im)
    status(d, "۰۲:۴۱")
    fa(d, (W / 2, 170), "تماس ورودی" if state == "ring" else f"۰۰:{seconds:02d}".translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")),
       30, (200, 205, 220))
    d.ellipse([W / 2 - 95, 230, W / 2 + 95, 420], fill=(70, 75, 95))
    fa(d, (W / 2, 325), "م", 100, (230, 230, 240))
    fa(d, (W / 2, 490), "من", 64)
    fa(d, (W / 2, 565), MY_NUMBER, 36, (210, 215, 230))
    if state == "ring":
        for x, col, lab in ((130, (220, 50, 50), "رد"), (W - 130, (50, 190, 90), "پاسخ")):
            d.ellipse([x - 55, 900, x + 55, 1010], fill=col)
            fa(d, (x, 1045), lab, 28)
    else:
        d.ellipse([W / 2 - 55, 930, W / 2 + 55, 1040], fill=(220, 50, 50))
        for k, lab in enumerate(("بلندگو", "بی‌صدا", "صفحه‌کلید")):
            x = 110 + 160 * k
            d.ellipse([x - 45, 720, x + 45, 810], fill=(80, 85, 105))
            fa(d, (x, 840), lab, 24)
    return im


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    lock("۰۲:۱۲", "سوار اون قطار نشو.").save(os.path.join(OUT, "lock_msg.png"))
    lock("۰۲:۱۳").save(os.path.join(OUT, "lock_0213.png"))
    call("ring").save(os.path.join(OUT, "call_ring.png"))
    for s in range(0, 12):
        call("talk", s).save(os.path.join(OUT, f"call_talk_{s:02d}.png"))
    print("ok")
