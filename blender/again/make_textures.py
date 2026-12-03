"""Screens for «دوباره»: the TV (news, then tomorrow's rain) and Nina's phone (incoming call: «مامان»)."""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")


def font(s):
    return ImageFont.truetype(F, s, layout_engine=ImageFont.Layout.RAQM)


def fa(d, xy, txt, s, fill, anchor="mm"):
    d.text(xy, txt, font=font(s), fill=fill, anchor=anchor, direction="rtl", language="fa")


# TV 1: a news desk (an anchor silhouette, no logos)
im = Image.new("RGB", (960, 540), (30, 60, 110))
d = ImageDraw.Draw(im)
d.rectangle((0, 380, 960, 540), fill=(18, 30, 60))
d.ellipse((400, 120, 560, 280), fill=(235, 195, 165))
d.rectangle((360, 270, 600, 400), fill=(40, 40, 50))
d.rectangle((0, 440, 960, 500), fill=(200, 40, 50))
fa(d, (480, 470), "اخبار شب", 40, "white")
im.save(os.path.join(HERE, "textures", "tv_news.png"))
# TV 2: the weather: a cloud with rain and «فردا: بارانی»
im = Image.new("RGB", (960, 540), (40, 70, 120))
d = ImageDraw.Draw(im)
for cx, cy, r in ((400, 220, 90), (500, 190, 110), (600, 230, 85), (480, 250, 95)):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(225, 230, 240))
for k in range(9):
    x = 360 + k * 32
    d.line((x, 330, x - 18, 400), fill=(120, 190, 255), width=8)
d.rectangle((0, 440, 960, 500), fill=(30, 120, 200))
fa(d, (480, 470), "فردا: بارانی", 44, "white")
im.save(os.path.join(HERE, "textures", "tv_rain.png"))
# phone: incoming call from «مامان»
im = Image.new("RGB", (340, 725), (22, 24, 32))
d = ImageDraw.Draw(im)
d.ellipse((110, 150, 230, 270), fill=(120, 125, 140))
d.ellipse((145, 170, 195, 220), fill=(200, 205, 215))
d.pieslice((125, 215, 215, 300), 180, 360, fill=(200, 205, 215))
fa(d, (170, 330), "مامان", 52, "white")
fa(d, (170, 390), "در حال تماس...", 26, (170, 175, 190))
d.ellipse((60, 560, 140, 640), fill=(220, 50, 50))
d.ellipse((200, 560, 280, 640), fill=(50, 190, 90))
im.save(os.path.join(HERE, "textures", "call_mom.png"))
print("ok")
