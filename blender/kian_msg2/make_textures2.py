"""Kian's phone screens + signs -> textures/*.png"""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FB = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
OUT = os.path.join(HERE, "textures")
os.makedirs(OUT, exist_ok=True)
PW, PH = 600, 1200


def f(s):
    return ImageFont.truetype(FB, s, layout_engine=ImageFont.Layout.RAQM)


def rtl(d, xy, s, size, fill, anchor="rm"):
    d.text(xy, s, font=f(size), fill=fill, anchor=anchor, direction="rtl", language="fa")


def bg(top=(14, 18, 40), bot=(34, 36, 80)):
    img = Image.new("RGB", (PW, PH))
    d = ImageDraw.Draw(img)
    for y in range(PH):
        k = y / PH
        d.line((0, y, PW, y), fill=tuple(int(a + (b - a) * k) for a, b in zip(top, bot)))
    return img, d


def notif(d, y, app, who, text):
    d.rounded_rectangle((24, y, PW - 24, y + 150), 34, fill=(248, 248, 250))
    d.rounded_rectangle((PW - 100, y + 22, PW - 48, y + 74), 14, fill=(40, 170, 90))
    rtl(d, (PW - 116, y + 48), app, 30, (110, 110, 118))
    rtl(d, (PW - 60, y + 110), who + ": " + text, 40 if len(text) < 16 else 32, (20, 20, 26))


def lock(name, time, items, silent=False, big=False):
    img, d = bg()
    d.text((PW // 2, 140), time, font=f(118), fill=(240, 242, 248), anchor="mm")
    rtl(d, (PW // 2, 235), "پنج‌شنبه ۱۴ آذر", 36, (200, 205, 220), anchor="mm")
    y = 330
    for it in items:
        if big:
            d.rounded_rectangle((20, y, PW - 20, y + 190), 34, fill=(250, 250, 252))
            rtl(d, (PW - 50, y + 50), it[0] + " • " + it[1], 34, (110, 110, 118))
            rtl(d, (PW // 2, y + 130), it[2], 62, (20, 20, 26), anchor="mm")
            y += 210
        else:
            notif(d, y, *it)
            y += 170
    if silent:
        d.rounded_rectangle((120, 1000, PW - 120, 1090), 45, fill=(60, 60, 70))
        rtl(d, (PW // 2, 1045), "بی‌صدا", 42, (255, 255, 255), anchor="mm")
    img.save(os.path.join(OUT, name + ".png"))


S1 = ("پیام", "سارا", "کیان کجایی؟؟")
S2 = ("گروه کلاس", "امیر", "صدای تیر بود؟؟")
S3 = ("پیام", "سارا", "تو دستشویی‌ای؟ جواب بده")
lock("ph_lock", "۰۹:۴۱", [])
lock("ph_msg1", "۰۹:۴۲", [S1])
lock("ph_msg2", "۰۹:۴۳", [S1, S2, S3])
lock("ph_silent", "۰۹:۴۳", [S1, S2, S3], silent=True)


def chat(name, typed="", sent=False):
    img, d = bg((236, 229, 221), (236, 229, 221))
    d.rectangle((0, 0, PW, 150), fill=(30, 80, 70))
    d.ellipse((PW - 130, 35, PW - 50, 115), fill=(200, 150, 90))
    rtl(d, (PW - 150, 60), "آرین", 48, (255, 255, 255))
    rtl(d, (PW - 150, 115), "آنلاین", 28, (190, 220, 210))
    y = 240
    d.rounded_rectangle((30, y, 360, y + 90), 26, fill=(255, 255, 255))
    rtl(d, (335, y + 45), "کجایی؟؟", 38, (20, 30, 20))
    if sent:
        d.rounded_rectangle((PW - 330, 600, PW - 30, 720), 30, fill=(215, 245, 200))
        rtl(d, (PW - 55, 660), "باز نکن", 64, (200, 15, 25))
        d.text((PW - 320, 690), "✓", font=f(30), fill=(120, 120, 120))
    d.rectangle((0, 1060, PW, PH), fill=(250, 250, 250))
    d.rounded_rectangle((90, 1080, PW - 20, 1170), 45, fill=(255, 255, 255), outline=(200, 200, 200), width=3)
    if typed:
        rtl(d, (PW - 50, 1125), typed + "|", 50, (20, 20, 26))
    d.ellipse((10, 1085, 80, 1155), fill=(30, 140, 100))
    img.save(os.path.join(OUT, name + ".png"))


chat("ph_t0")
chat("ph_t1", "باز")
chat("ph_t2", "باز نکن")
chat("ph_t3", "", sent=True)
# the phone on the floor (seen from a distance: big text)
lock("ph_f0", "۰۹:۵۲", [("پیام", "سارا", "کیان؟")], big=True)
lock("ph_f1", "۰۹:۵۲", [("پیام", "سارا", "کیان؟"), ("پیام", "سارا", "جواب بده تو رو خدا")], big=True)
lock("ph_f2", "۰۹:۵۲", [("پیام", "سارا", "کیان؟"), ("پیام", "سارا", "جواب بده تو رو خدا"), ("پیام", "آرین", "خودتی؟؟")], big=True)

# signs (no real names)
for name, txt, col in (("plate104", "کلاس ۱۰۴", (40, 70, 120)), ("plate103", "کلاس ۱۰۳", (40, 70, 120)),
                       ("plate102", "کلاس ۱۰۲", (40, 70, 120)), ("plate101", "کلاس ۱۰۱", (40, 70, 120)),
                       ("wc", "سرویس بهداشتی", (40, 110, 90))):
    img = Image.new("RGB", (400, 200), col)
    d = ImageDraw.Draw(img)
    rtl(d, (200, 100), txt, 70 if len(txt) < 10 else 52, (255, 255, 255), anchor="mm")
    img.save(os.path.join(OUT, name + ".png"))
img = Image.new("RGB", (300, 300), (200, 20, 25))
d = ImageDraw.Draw(img)
rtl(d, (150, 90), "آتش", 80, (255, 255, 255), anchor="mm")
d.rectangle((90, 150, 210, 260), fill=(255, 255, 255))
rtl(d, (150, 205), "بکشید", 34, (200, 20, 25), anchor="mm")
img.save(os.path.join(OUT, "pull.png"))
print("ok")
