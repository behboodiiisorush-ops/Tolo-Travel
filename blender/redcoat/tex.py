"""Textures with Persian text for «مرد کاپشن قرمز» (system python3 with Pillow/raqm): tex/*.png, used by scene.py."""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
os.makedirs(os.path.join(HERE, "tex"), exist_ok=True)


def f(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


def text_png(name, text, size=(600, 200), bg=(20, 40, 90), fg=(255, 255, 255), fs=110):
    img = Image.new("RGB", size, bg)
    ImageDraw.Draw(img).text((size[0] // 2, size[1] // 2), text, font=f(fs), fill=fg, anchor="mm", direction="rtl", language="fa")
    img.save(os.path.join(HERE, "tex", name + ".png"))


def phone_png(name, lines_, bg=(14, 16, 22)):
    img = Image.new("RGB", (360, 720), bg)
    d = ImageDraw.Draw(img)
    for y, txt, fs, col in lines_:
        d.text((180, y), txt, font=f(fs), fill=col, anchor="mm", direction="rtl", language="fa")
    img.save(os.path.join(HERE, "tex", name + ".png"))


text_png("gate", "گیت ۱۲", bg=(250, 200, 40), fg=(20, 20, 20))
text_png("hotel", "هتل", bg=(30, 30, 40), fg=(255, 210, 120))
text_png("room", "۲۰۷", (300, 150), (40, 30, 20), (230, 190, 110), 90)
phone_png("ringing", [(220, "شماره ناشناس", 46, (255, 255, 255)), (300, "در حال تماس...", 30, (170, 180, 200)),
                      (600, "●", 90, (80, 220, 110))])
phone_png("home", [(90, "۲۱:۴۷", 60, (255, 255, 255)), (180, "پیام‌ها", 30, (170, 180, 200))], (30, 40, 70))
phone_png("call", [(220, "شماره ناشناس", 46, (255, 255, 255)), (300, "در حال تماس...", 30, (170, 180, 200)),
                   (600, "●", 90, (80, 220, 110))], (12, 14, 20))
print("tex ok")
