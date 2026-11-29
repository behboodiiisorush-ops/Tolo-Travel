"""Textures for «پرواز ۴۱۷»: phone lock screen (no service, Friday 14:07) and the old wreck's number 417."""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
OUT = os.path.join(HERE, "tex")
os.makedirs(OUT, exist_ok=True)


def f(sz):
    return ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)


def phone():
    W, H = 540, 1170
    im = Image.new("RGB", (W, H))
    px = im.load()
    for y in range(H):                      # dark blue-violet wallpaper gradient
        for x in range(W):
            k = y / H
            px[x, y] = (int(18 + 30 * k), int(22 + 12 * k), int(48 + 40 * (1 - k)))
    d = ImageDraw.Draw(im)
    d.text((W - 40, 40), "بدون آنتن", font=f(30), fill=(255, 120, 110), anchor="ra", direction="rtl")
    d.text((40, 40), "۱۲٪", font=f(30), fill=(255, 90, 80), anchor="la")
    d.rectangle((110, 48, 150, 70), outline=(255, 90, 80), width=3); d.rectangle((113, 51, 118, 67), fill=(255, 90, 80))
    d.text((W / 2, 300), "۱۴:۰۷", font=f(150), fill=(240, 240, 245), anchor="mm")
    d.text((W / 2, 430), "جمعه", font=f(48), fill=(220, 220, 230), anchor="mm", direction="rtl")
    box = (40, 560, W - 40, 700)
    d.rounded_rectangle(box, 26, fill=(60, 60, 75))
    d.text((W - 70, 595), "فقط تماس اضطراری", font=f(30), fill=(235, 235, 240), anchor="ra", direction="rtl")
    d.text((W - 70, 645), "شبکه‌ای پیدا نشد", font=f(26), fill=(190, 190, 200), anchor="ra", direction="rtl")
    im.save(os.path.join(OUT, "phone.png"))


def number():
    im = Image.new("RGBA", (1024, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((512, 256), "417", font=f(330), fill=(25, 25, 28, 255), anchor="mm")
    im = im.transpose(Image.Transpose.ROTATE_180)   # the panel shows it turned around
    im.save(os.path.join(OUT, "num417.png"))


phone()
number()
print("ok")
