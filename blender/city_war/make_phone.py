"""The emergency-alert phone screen texture (Persian, Vazirmatn + raqm) -> tex/phone_alert.png"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
W, H = 420, 888


def f(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


img = Image.new("RGB", (W, H), (20, 22, 30))
d = ImageDraw.Draw(img)
for y in range(H):                                     # dark lock screen
    k = y / H
    d.line((0, y, W, y), fill=(int(25 + 20 * k), int(28 + 10 * k), int(45 + 15 * k)))
d.text((W // 2, 120), "۷:۴۲", font=f(92), fill=(235, 235, 240), anchor="mm")
# the alert card
d.rounded_rectangle((22, 250, W - 22, 640), radius=34, fill=(205, 30, 32), outline=(255, 210, 210), width=5)
d.polygon([(W // 2, 285), (W // 2 - 62, 390), (W // 2 + 62, 390)], fill=(255, 230, 90))
d.text((W // 2, 360), "!", font=f(70), fill=(150, 20, 20), anchor="mm")
d.text((W // 2, 440), "هشدار اضطراری", font=f(44), fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa")
d.multiline_text((W // 2, 545), "انفجار در مرکز شهر.\nاز خانه خارج نشوید.", font=f(32), fill=(255, 240, 240),
                 anchor="mm", align="center", direction="rtl", language="fa", spacing=12)
img.save(os.path.join(HERE, "tex", "phone_alert.png"))
