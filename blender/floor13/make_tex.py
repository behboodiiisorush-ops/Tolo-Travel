"""Mom's message on my phone (Persian, RTL) -> textures/phone_msg.png   (python3 make_tex.py)"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import PHONE_MSG  # noqa: E402
font = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
W, H = 360, 760


def F(s):
    return ImageFont.truetype(font, s, layout_engine=ImageFont.Layout.RAQM)


img = Image.new("RGB", (W, H), (245, 245, 248))
d = ImageDraw.Draw(img)
d.rectangle((0, 0, W, 110), fill=(30, 120, 90))
d.text((W // 2, 62), PHONE_MSG[0], font=F(34), fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa")
d.rounded_rectangle((30, 170, W - 30, 400), radius=26, fill=(255, 255, 255), outline=(200, 200, 205), width=3)
d.multiline_text((W - 55, 280), PHONE_MSG[1], font=F(30), fill=(20, 20, 20), anchor="rm", align="right",
                 direction="rtl", language="fa", spacing=14)
d.text((W - 55, 372), "الان", font=F(22), fill=(140, 140, 145), anchor="rm", direction="rtl", language="fa")
os.makedirs(os.path.join(HERE, "textures"), exist_ok=True)
img.save(os.path.join(HERE, "textures", "phone_msg.png"))
print("ok")
