"""Free stills drawn with Pillow + raqm: 02 title card, 33 phone screen, 35 closing question.  python3 cards.py"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")
F = os.path.join(HERE, "..", "..", "fonts")
W, H = 1920, 1080


def font(size, bold=True):
    name = "Vazirmatn-FD-ExtraBold.ttf" if bold else "Vazirmatn-FD-Regular.ttf"
    p = os.path.join(F, name)
    if not os.path.exists(p):
        p = os.path.join(F, "Vazirmatn-FD-ExtraBold.ttf")
    return ImageFont.truetype(p, size, layout_engine=ImageFont.Layout.RAQM)


def text(d, xy, s, size, fill, anchor="mm", bold=True):
    d.text(xy, s, font=font(size, bold), fill=fill, anchor=anchor, direction="rtl", language="fa")


def title():
    bg = Image.open(os.path.join(IMG, "01.png")).convert("RGB").resize((W, H), Image.LANCZOS)
    bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(6))).enhance(0.35)
    d = ImageDraw.Draw(bg)
    text(d, (W / 2, H / 2 - 60), "کوله‌پشتی", 190, (245, 240, 230))
    d.line([(W / 2 - 260, H / 2 + 75), (W / 2 + 260, H / 2 + 75)], fill=(200, 160, 90), width=4)
    text(d, (W / 2, H / 2 + 150), "قسمت اول: بلیط یک‌طرفه", 72, (225, 215, 195))
    bg.save(os.path.join(IMG, "02.png"))


def phone():
    im = Image.new("RGB", (W, H), (8, 10, 16))
    d = ImageDraw.Draw(im)
    # phone body
    pw, ph = 620, 1000
    x0, y0 = (W - pw) // 2, (H - ph) // 2 + 40
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph + 80], 70, fill=(25, 25, 28))
    sx0, sy0, sx1, sy1 = x0 + 22, y0 + 22, x0 + pw - 22, y0 + ph + 60
    d.rounded_rectangle([sx0, sy0, sx1, sy1], 54, fill=(236, 229, 221))
    # top bar: contact + one bar of signal
    d.rectangle([sx0, sy0 + 40, sx1, sy0 + 170], fill=(40, 52, 70))
    text(d, (sx1 - 40, sy0 + 105), "مامان", 52, (255, 255, 255), anchor="rm")
    for i in range(4):
        c = (255, 255, 255) if i == 0 else (90, 100, 115)
        d.rectangle([sx0 + 40 + i * 16, sy0 + 30 - i * 7 + 20, sx0 + 50 + i * 16, sy0 + 50], fill=c)
    # bubble «رسیدم»
    bx1, by0 = sx1 - 40, sy0 + 640
    d.rounded_rectangle([bx1 - 250, by0, bx1, by0 + 110], 30, fill=(205, 238, 190))
    text(d, (bx1 - 125, by0 + 52), "رسیدم.", 56, (30, 40, 30))
    text(d, (bx1 - 30, by0 + 140), "۰۵:۴۷ ✓", 30, (120, 120, 120), anchor="rm", bold=False)
    im.save(os.path.join(IMG, "33.png"))


def question():
    im = Image.new("RGB", (W, H), (6, 7, 10))
    d = ImageDraw.Draw(im)
    text(d, (W / 2, H / 2 - 70), "تو اگر جای آرش بودی،", 78, (235, 230, 220))
    text(d, (W / 2, H / 2 + 50), "در بسته را قبول می‌کردی، یا از دیوار رد می‌شدی؟", 64, (235, 230, 220))
    text(d, (W / 2, H - 120), "کوله‌پشتی", 40, (160, 150, 130))
    im.save(os.path.join(IMG, "35.png"))


if __name__ == "__main__":
    title(); phone(); question()
    print("ok")
