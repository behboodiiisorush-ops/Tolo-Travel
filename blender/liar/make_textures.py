"""Persian signs and screens for «یکی دروغ می‌گه» -> textures/*.png"""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "textures")
os.makedirs(OUT, exist_ok=True)
FB = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")


def f(s):
    return ImageFont.truetype(FB, s, layout_engine=ImageFont.Layout.RAQM)


def T(d, xy, s, size, fill, anchor="mm"):
    d.text(xy, s, font=f(size), fill=fill, anchor=anchor, direction="rtl", language="fa")


def save(im, name):
    im.save(os.path.join(OUT, name))


# 1) paper sign on the roof door: «رنگ تازه — دست نزنید» (taped, a little wet)
im = Image.new("RGB", (800, 560), (238, 234, 222))
d = ImageDraw.Draw(im)
d.rectangle((18, 18, 782, 542), outline=(200, 30, 30), width=14)
T(d, (400, 170), "رنگ تازه", 150, (200, 25, 25))
T(d, (400, 345), "دست نزنید!", 110, (30, 30, 30))
T(d, (400, 470), "تأسیسات خوابگاه — امروز", 46, (90, 90, 90))
for i in range(40):                                   # rain spots
    x, y, r = random.randint(0, 800), random.randint(0, 560), random.randint(4, 16)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(222, 218, 205))
d.rectangle((330, 0, 470, 40), fill=(220, 215, 180))  # tape
save(im.filter(ImageFilter.GaussianBlur(0.6)), "sign_paint.png")

# 2) dorm name over the entrance (outside, seen from the roof across the courtyard) and in the lobby
im = Image.new("RGB", (1400, 260), (24, 60, 92))
d = ImageDraw.Draw(im)
T(d, (700, 105), "خوابگاه دانشجویی شماره‌ی ۳", 92, (245, 245, 240))
T(d, (700, 205), "ساختمان ب", 52, (200, 215, 230))
save(im, "dorm_name.png")

# 3) notice board sheets in the lobby
notes = [
    ("اطلاعیه", "ساعت ورود به خوابگاه\nحداکثر ۲۳:۰۰\nتأخیر = کمیته‌ی انضباطی", (250, 250, 245)),
    ("قابل توجه دانشجویان", "دسترسی به پشت‌بام\nممنوع است", (255, 246, 200)),
    ("فروش کتاب", "ریاضی عمومی ۲\nتماس: اتاق ۲۰۴", (225, 240, 255)),
    ("آب‌گرمکن", "از ساعت ۲۲ تا ۶\nآب گرم قطع است", (240, 255, 235)),
]
for i, (h, body, bg) in enumerate(notes):
    im = Image.new("RGB", (600, 800), bg)
    d = ImageDraw.Draw(im)
    T(d, (300, 110), h, 64, (170, 20, 20) if i < 2 else (30, 30, 60))
    d.line((60, 180, 540, 180), fill=(120, 120, 120), width=4)
    for k, ln in enumerate(body.split("\n")):
        T(d, (300, 290 + k * 110), ln, 54 if len(ln) < 18 else 44, (25, 25, 25))
    save(im, f"note{i}.png")

# 4) the guard's TV: football highlight, score 2-1, minute 90
im = Image.new("RGB", (640, 400), (40, 120, 50))
d = ImageDraw.Draw(im)
for k in range(8):
    d.rectangle((k * 80, 0, k * 80 + 40, 400), fill=(46, 132, 56))
d.line((320, 0, 320, 400), fill=(230, 240, 230), width=5)
d.ellipse((250, 130, 390, 270), outline=(230, 240, 230), width=5)
d.rectangle((0, 120, 70, 280), outline=(230, 240, 230), width=5)
d.rectangle((570, 120, 640, 280), outline=(230, 240, 230), width=5)
for x, y, c in ((520, 200, (230, 40, 40)), (480, 160, (230, 40, 40)), (560, 230, (240, 240, 240)),
                (430, 250, (240, 240, 240)), (600, 190, (250, 210, 40))):
    d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=c)
d.ellipse((598, 196, 612, 210), fill=(255, 255, 255))
d.rectangle((14, 14, 300, 66), fill=(15, 15, 30))
T(d, (157, 40), "قرمز ۲ - ۱ سفید   ۹۰'", 34, (255, 255, 255))
d.rectangle((400, 330, 630, 385), fill=(200, 20, 20))
T(d, (515, 357), "گـــــل!", 40, (255, 255, 255))
save(im, "tv.png")

# 5) the door sign of the lobby: «ورود و خروج: ۶ تا ۲۳»
im = Image.new("RGB", (900, 300), (250, 250, 250))
d = ImageDraw.Draw(im)
d.rectangle((10, 10, 890, 290), outline=(20, 80, 140), width=10)
T(d, (450, 110), "ساعت ورود و خروج", 76, (20, 60, 120))
T(d, (450, 220), "۶ صبح تا ۲۳", 80, (200, 30, 30))
save(im, "hours.png")

# 6) booth window sign
im = Image.new("RGB", (700, 200), (245, 245, 245))
d = ImageDraw.Draw(im)
T(d, (350, 100), "نگهبانی", 110, (25, 25, 25))
save(im, "booth.png")
print("ok")
