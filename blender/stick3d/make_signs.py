# Persian shop and street signs for the Iranian street of «یخ‌زدگی» (made-up names, no logos).
# Run with system python3 (Pillow + raqm):  python3 make_signs.py  -> signs/*.png
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "signs"); os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
def font(s): return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)

SHOPS = [  # (file, big text, small text, background, text colour, accent)
    ("shop_super", "سوپرمارکت ستاره", "لبنیات · نوشیدنی · تنقلات", (196, 32, 36), (255, 255, 255), (255, 214, 0)),
    ("shop_bread", "نانوایی سنگک", "نان تازه هر روز", (120, 72, 30), (255, 238, 200), (255, 200, 90)),
    ("shop_pharm", "داروخانه نیکان", "شبانه‌روزی", (20, 120, 80), (255, 255, 255), (255, 255, 255)),
    ("shop_sweet", "قنادی گل‌ها", "شیرینی تر و خشک", (230, 120, 150), (255, 255, 255), (120, 30, 60)),
    ("shop_book", "لوازم‌التحریر مهتاب", "کتاب · دفتر · کپی", (30, 70, 150), (255, 255, 255), (255, 214, 0)),
    ("shop_fruit", "میوه و تره‌بار سبز", "میوه تازه", (60, 140, 40), (255, 255, 255), (255, 230, 60)),
    ("shop_barber", "آرایشگاه آرش", "اصلاح سر و صورت", (25, 25, 30), (240, 200, 90), (240, 200, 90)),
    ("shop_mobile", "تعمیرات موبایل پارسا", "فروش لوازم جانبی", (240, 140, 20), (20, 20, 30), (255, 255, 255)),
    ("shop_cafe", "کافه باران", "قهوه · چای · کیک", (70, 45, 35), (250, 230, 200), (250, 230, 200)),
    ("shop_nuts", "آجیل و خشکبار شیرین", "", (150, 30, 30), (255, 220, 120), (255, 220, 120)),
    ("shop_clean", "خشکشویی سپید", "اتوشویی", (40, 150, 200), (255, 255, 255), (255, 255, 255)),
    ("shop_kebab", "کبابی و چلوکبابی برادران", "", (200, 90, 20), (255, 255, 255), (255, 240, 180)),
]

def board(fn, big, small, bg, fg, acc, W=1600, H=360):
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    d.rectangle((10, 10, W - 11, H - 11), outline=acc, width=8)
    if small:
        d.text((W / 2, H * 0.40), big, font=font(150), fill=fg, anchor="mm", direction="rtl")
        d.text((W / 2, H * 0.80), small, font=font(62), fill=acc, anchor="mm", direction="rtl")
    else:
        d.text((W / 2, H * 0.50), big, font=font(150), fill=fg, anchor="mm", direction="rtl")
    im.save(os.path.join(OUT, fn + ".png"))

for s in SHOPS: board(*s)

def street(fn, top, num):
    """the blue Iranian street-name plate with a white border"""
    W, H = 900, 300
    im = Image.new("RGB", (W, H), (20, 60, 150)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 12, W - 13, H - 13), 24, outline=(255, 255, 255), width=10)
    d.text((W / 2, H * 0.42), top, font=font(110), fill=(255, 255, 255), anchor="mm", direction="rtl")
    d.text((W / 2, H * 0.78), num, font=font(52), fill=(255, 255, 255), anchor="mm", direction="rtl")
    im.save(os.path.join(OUT, fn + ".png"))
street("street_main", "خیابان بهار", "منطقه ۶")
street("street_alley", "کوچه یاس", "پلاک ۱ تا ۲۴")

def plate(fn, num):
    """an apartment number plate (blue, white digits)"""
    im = Image.new("RGB", (300, 200), (20, 60, 150)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, 291, 191), 18, outline=(255, 255, 255), width=6)
    d.text((150, 105), num, font=font(110), fill=(255, 255, 255), anchor="mm", direction="rtl")
    im.save(os.path.join(OUT, fn + ".png"))
for k, n in enumerate(["۱۲", "۱۴", "۱۶", "۱۸", "۲۰", "۲۲", "۹", "۱۱", "۱۳", "۱۵", "۱۷", "۱۹"]): plate(f"plate_{k}", n)

def carplate(fn):
    """car number plate: white with the blue strip at the left, digits only (no real codes)"""
    im = Image.new("RGB", (520, 115), (245, 245, 245)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 60, 114), fill=(20, 60, 160)); d.rectangle((0, 0, 519, 114), outline=(20, 20, 20), width=5)
    d.line((420, 0, 420, 114), fill=(20, 20, 20), width=4)
    d.text((240, 60), "۴۷ ب ۵۱۸", font=font(70), fill=(15, 15, 15), anchor="mm", direction="rtl")
    d.text((470, 60), "۲۲", font=font(58), fill=(15, 15, 15), anchor="mm")
    im.save(os.path.join(OUT, fn + ".png"))
carplate("carplate")

def taxi(fn):
    im = Image.new("RGB", (400, 120), (255, 220, 30)); d = ImageDraw.Draw(im)
    d.text((200, 62), "تاکسی", font=font(80), fill=(20, 20, 20), anchor="mm", direction="rtl")
    im.save(os.path.join(OUT, fn + ".png"))
taxi("taxi")
print("signs ->", OUT, len(os.listdir(OUT)))
