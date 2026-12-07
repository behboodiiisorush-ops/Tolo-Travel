"""School map for «مدرسه‌ی گروگان‌ها» -> sheets/school_map.png (ground floor, first floor, the yard).
The same coordinates (metres, x east, y north) are used by the set builder (set_school.py)."""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
S = 18                                    # pixels per metre
W, H = 1920, 1080


def F(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


ROOMS_G = [  # (name, x0, y0, x1, y1, colour)
    ("ورودی و لابی", 18, 0, 30, 8, (236, 220, 170)), ("دفتر مدیر", 30, 0, 38, 8, (220, 190, 160)),
    ("کلاس ۱۰۱", 0, 0, 9, 8, (190, 215, 235)), ("کلاس ۱۰۲", 9, 0, 18, 8, (190, 215, 235)),
    ("کلاس ۱۰۳", 38, 0, 47, 8, (190, 215, 235)), ("راهروی پایین", 0, 8, 47, 11, (235, 235, 230)),
    ("پله‌ها", 0, 11, 6, 17, (200, 200, 200)), ("سالن ورزش", 6, 11, 30, 23, (205, 230, 200)),
    ("سرویس‌ها", 30, 11, 36, 17, (215, 215, 220)), ("پله‌ی اضطراری", 41, 11, 47, 17, (200, 200, 200)),
]
ROOMS_1 = [
    ("کلاس ۲۰۱", 0, 0, 9, 8, (190, 215, 235)), ("کلاس ۲۰۲", 9, 0, 18, 8, (190, 215, 235)),
    ("کلاس ۲۰۳ (کلاس آرین)", 18, 0, 30, 8, (250, 200, 160)), ("دفتر معلم‌ها", 30, 0, 38, 8, (220, 190, 160)),
    ("کلاس ۲۰۴", 38, 0, 47, 8, (190, 215, 235)), ("راهروی بالا", 0, 8, 47, 11, (235, 235, 230)),
    ("پله‌ها", 0, 11, 6, 17, (200, 200, 200)), ("کتابخانه", 6, 11, 30, 17, (225, 210, 235)),
    ("انبار", 30, 11, 41, 17, (215, 215, 220)), ("پله‌ی اضطراری", 41, 11, 47, 17, (200, 200, 200)),
]


def plan(d, ox, oy, rooms, title):
    d.text((ox + 47 * S / 2, oy - 40), title, font=F(34), fill=(30, 30, 30), anchor="mm", direction="rtl", language="fa")
    for name, x0, y0, x1, y1, c in rooms:
        box = (ox + x0 * S, oy + (23 - y1) * S, ox + x1 * S, oy + (23 - y0) * S)
        d.rectangle(box, fill=c, outline=(40, 40, 40), width=3)
        d.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), name, font=F(17), fill=(25, 25, 25), anchor="mm",
               direction="rtl", language="fa")


img = Image.new("RGB", (W, H), (248, 246, 240))
d = ImageDraw.Draw(img)
d.text((W // 2, 40), "نقشه‌ی مدرسه — «مدرسه‌ی گروگان‌ها»", font=F(44), fill=(20, 20, 20), anchor="mm",
       direction="rtl", language="fa")
plan(d, 60, 150, ROOMS_G, "طبقه‌ی همکف")
plan(d, 1010, 150, ROOMS_1, "طبقه‌ی اول")
# the yard and the gate in front (south) of the ground floor
oy = 150 + 23 * S
d.rectangle((60, oy + 10, 60 + 47 * S, oy + 10 + 12 * S), fill=(200, 200, 195), outline=(60, 60, 60), width=3)
d.text((60 + 47 * S / 2, oy + 10 + 5 * S), "حیاط و پارکینگ — سه خودروی سیاه اینجا می‌ایستند", font=F(20),
       fill=(30, 30, 30), anchor="mm", direction="rtl", language="fa")
d.rectangle((60 + 20 * S, oy + 10 + 11 * S, 60 + 28 * S, oy + 10 + 12 * S), fill=(90, 90, 90))
d.text((60 + 24 * S, oy + 10 + 13 * S), "دروازه", font=F(18), fill=(30, 30, 30), anchor="mm", direction="rtl", language="fa")
d.ellipse((60 + 40 * S, oy + 10 + 8 * S, 60 + 43 * S, oy + 10 + 11 * S), fill=(240, 120, 40))
d.text((60 + 41.5 * S, oy + 10 + 7 * S), "انفجار", font=F(18), fill=(160, 50, 10), anchor="mm", direction="rtl", language="fa")
notes = ["۱ متر = ۱۸ پیکسل · شمال بالا", "ورودی اصلی رو به حیاط (جنوب)",
         "کلاس ۲۰۳: پنجره‌ها رو به حیاط، در رو به راهروی بالا", "پله‌ها در غرب، پله‌ی اضطراری در شرق"]
for k, t in enumerate(notes):
    d.text((1010 + 47 * S, 640 + k * 38), t, font=F(22), fill=(40, 40, 40), anchor="ra", direction="rtl", language="fa")
img.save(os.path.join(HERE, "sheets", "school_map.png"))
print("ok")
