"""Textures for «صدای طبقه‌ی بالا» (Iran, a Tehran apartment block at night): Persian rug, پشتی cushions, a Persian
calendar, the physio's exercise sheet, the building manager's notice, door plates, a night city view for the
window, a framed landscape, a plaid blanket, stairwell tiles.  Pillow + raqm, Vazirmatn.  No logos, no flags."""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "textures")
FB = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
os.makedirs(OUT, exist_ok=True)


def f(s):
    return ImageFont.truetype(FB, s, layout_engine=ImageFont.Layout.RAQM)


def t(d, xy, s, size, fill, anchor="mm"):
    d.text(xy, s, font=f(size), fill=fill, anchor=anchor, direction="rtl", language="fa")


def save(im, name):
    im.save(os.path.join(OUT, name))


R = random.Random(7)

# ---- Persian rug: red field, navy borders, a central medallion, corner pieces, small flowers everywhere
W, H = 1024, 1536
im = Image.new("RGB", (W, H), (128, 24, 30))
d = ImageDraw.Draw(im)
for k, (m, c) in enumerate([(0, (24, 30, 70)), (60, (200, 160, 90)), (72, (24, 30, 70)), (120, (200, 160, 90)),
                            (128, (128, 24, 30))]):
    d.rectangle((m, m, W - m, H - m), fill=c)
for y in range(140, H - 140, 46):                       # field: tiny flowers in rows
    for x in range(140 + (y // 46 % 2) * 23, W - 140, 46):
        c = R.choice([(220, 190, 120), (40, 60, 110), (235, 225, 200), (90, 130, 90)])
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=c)
        d.line((x - 12, y, x + 12, y), fill=(90, 14, 20), width=2)
cx, cy = W // 2, H // 2
for r, c in [(330, (24, 30, 70)), (300, (220, 190, 120)), (270, (200, 70, 50)), (200, (24, 30, 70)),
             (150, (235, 225, 200)), (100, (128, 24, 30)), (50, (24, 30, 70))]:
    pts = []
    for a in range(0, 360, 10):
        rr = r * (1 + 0.12 * math.cos(math.radians(a * 8)))
        pts.append((cx + rr * 0.8 * math.sin(math.radians(a)), cy + rr * 1.1 * math.cos(math.radians(a))))
    d.polygon(pts, fill=c)
for sx in (0, 1):                                        # corner quarter medallions
    for sy in (0, 1):
        x0, y0 = 128 + sx * (W - 256), 128 + sy * (H - 256)
        d.pieslice((x0 - 180, y0 - 180, x0 + 180, y0 + 180), 0, 360, fill=(24, 30, 70))
        d.pieslice((x0 - 120, y0 - 120, x0 + 120, y0 + 120), 0, 360, fill=(220, 190, 120))
        d.rectangle((0, 0, 128, H), fill=(24, 30, 70)) if False else None
for m, c in [(0, (24, 30, 70)), (60, (200, 160, 90))]:   # redraw the borders over the corner pieces
    pass
d.rectangle((0, 0, W, 120), fill=(24, 30, 70)); d.rectangle((0, H - 120, W, H), fill=(24, 30, 70))
d.rectangle((0, 0, 120, H), fill=(24, 30, 70)); d.rectangle((W - 120, 0, W, H), fill=(24, 30, 70))
for x in range(20, W, 50):                               # border motifs
    for y in (60, H - 60):
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(200, 160, 90))
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(128, 24, 30))
for y in range(20, H, 50):
    for x in (60, W - 60):
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(200, 160, 90))
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(128, 24, 30))
d.rectangle((120, 120, W - 120, H - 120), outline=(220, 190, 120), width=10)
im = im.filter(ImageFilter.GaussianBlur(1.2))
save(im, "rug.png")

# ---- پشتی (Persian floor cushion): deep red with a geometric diamond (gabbeh-style)
im = Image.new("RGB", (512, 512), (150, 28, 32))
d = ImageDraw.Draw(im)
d.rectangle((0, 0, 512, 40), fill=(30, 30, 60)); d.rectangle((0, 472, 512, 512), fill=(30, 30, 60))
d.polygon([(256, 70), (440, 256), (256, 442), (72, 256)], fill=(30, 30, 60))
d.polygon([(256, 120), (390, 256), (256, 392), (122, 256)], fill=(225, 190, 110))
d.polygon([(256, 180), (330, 256), (256, 332), (182, 256)], fill=(150, 28, 32))
for x in range(16, 512, 32):
    d.polygon([(x, 8), (x + 10, 20), (x, 32), (x - 10, 20)], fill=(225, 190, 110))
    d.polygon([(x, 480), (x + 10, 492), (x, 504), (x - 10, 492)], fill=(225, 190, 110))
save(im.filter(ImageFilter.GaussianBlur(1)), "cushion.png")

# ---- Persian wall calendar
im = Image.new("RGB", (600, 840), (250, 248, 240))
d = ImageDraw.Draw(im)
d.rectangle((0, 0, 600, 330), fill=(90, 140, 170))
d.polygon([(0, 330), (180, 140), (300, 250), (420, 110), (600, 300), (600, 330)], fill=(60, 95, 120))
d.ellipse((440, 40, 520, 120), fill=(245, 225, 150))
t(d, (300, 390), "آذر ۱۴۰۵", 64, (40, 40, 50))
days = "شیدسچپج"
for i, ch in enumerate(["ش", "ی", "د", "س", "چ", "پ", "ج"]):
    t(d, (555 - i * 80, 470), ch, 34, (200, 40, 40) if ch == "ج" else (60, 60, 70))
fa = "۰۱۲۳۴۵۶۷۸۹"
n = 1
for row in range(5):
    for col in range(7):
        if n > 30:
            break
        s = "".join(fa[int(c)] for c in str(n))
        t(d, (555 - col * 80, 540 + row * 64), s, 32, (200, 40, 40) if col == 6 else (50, 50, 60))
        n += 1
save(im, "calendar.png")

# ---- the physio's exercise sheet (taped to the wall above the mat)
im = Image.new("RGB", (620, 860), (252, 252, 248))
d = ImageDraw.Draw(im)
t(d, (310, 70), "برنامه‌ی تمرین روزانه", 46, (30, 60, 120))
d.line((60, 115, 560, 115), fill=(30, 60, 120), width=4)
rows = ["۱. صاف کردن زانو — ۱۰ بار", "۲. بالا آوردن پا — ۱۰ بار", "۳. فشار دادن پنجه — ۲۰ بار",
        "۴. ایستادن با واکر — ۲ دقیقه", "۵. چسب‌ها هر شب عوض شوند!"]
for i, r in enumerate(rows):
    t(d, (570, 190 + i * 82), r, 34, (200, 30, 30) if i == 4 else (30, 30, 40), anchor="rm")
for i in range(3):                                       # little stick drawings of the exercises
    x = 120 + i * 190
    d.line((x, 650, x + 90, 650), fill=(60, 60, 60), width=5)
    d.ellipse((x - 18, 632, x + 18, 668), outline=(60, 60, 60), width=4)
    d.line((x + 90, 650, x + 120, 620 - i * 25), fill=(60, 60, 60), width=5)
t(d, (310, 790), "دکتر: هر روز، بدون استثنا", 30, (90, 90, 100))
save(im, "exercise.png")

# ---- the building manager's notice in the stairwell
im = Image.new("RGB", (700, 500), (255, 252, 235))
d = ImageDraw.Draw(im)
d.rectangle((10, 10, 690, 490), outline=(200, 40, 40), width=8)
t(d, (350, 80), "قابل توجه ساکنین محترم", 44, (200, 30, 30))
t(d, (350, 190), "لطفاً بعد از ساعت ۱۱ شب", 40, (30, 30, 40))
t(d, (350, 260), "سکوت را رعایت فرمایید.", 40, (30, 30, 40))
t(d, (350, 340), "درب ورودی را ببندید.", 36, (30, 30, 40))
t(d, (350, 430), "مدیریت ساختمان", 32, (90, 90, 100))
save(im, "notice.png")

# ---- door number plates (brass)
for n, s in (("2", "۲"), ("4", "۴")):
    im = Image.new("RGB", (300, 200), (196, 160, 80))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, 292, 192), 24, outline=(120, 90, 30), width=8)
    t(d, (150, 100), "واحد " + s, 70, (70, 50, 15))
    save(im, f"plate_{n}.png")

# ---- night city view (Tehran-like apartments, distant mountain ridge, a few lights)
W, H = 2048, 1024
im = Image.new("RGB", (W, H))
d = ImageDraw.Draw(im)
for y in range(H):
    k = y / H
    d.line((0, y, W, y), fill=(int(8 + 30 * k), int(12 + 26 * k), int(30 + 40 * k)))
d.polygon([(0, 520), (300, 380), (520, 450), (800, 330), (1100, 440), (1400, 360), (1700, 450), (2048, 380),
           (2048, 600), (0, 600)], fill=(20, 22, 38))
R = random.Random(3)
x = 0
while x < W:
    w = R.randint(110, 260)
    h = R.randint(220, 640)
    top = H - h
    col = R.choice([(24, 24, 32), (30, 28, 36), (22, 26, 34)])
    d.rectangle((x, top, x + w, H), fill=col)
    for wy in range(top + 20, H - 10, 34):
        for wx in range(x + 12, x + w - 20, 30):
            if R.random() < 0.28:
                c = R.choice([(255, 200, 120), (255, 230, 170), (200, 220, 255), (255, 170, 90)])
                d.rectangle((wx, wy, wx + 14, wy + 18), fill=c)
    x += w + R.randint(0, 30)
for _ in range(60):                                      # street lights far below
    sx, sy = R.randrange(W), R.randrange(H - 60, H)
    d.ellipse((sx - 3, sy - 3, sx + 3, sy + 3), fill=(255, 190, 90))
save(im.filter(ImageFilter.GaussianBlur(1.5)), "city.png")

# ---- framed landscape painting (lake + mountain), Persian-calendar-style
im = Image.new("RGB", (800, 560))
d = ImageDraw.Draw(im)
for y in range(560):
    d.line((0, y, 800, y), fill=(int(240 - y * 0.15), int(180 + y * 0.05), int(140 + y * 0.12)))
d.polygon([(0, 330), (220, 140), (380, 260), (560, 110), (800, 320), (800, 360), (0, 360)], fill=(90, 100, 130))
d.polygon([(220, 140), (260, 175), (180, 175)], fill=(245, 245, 250))
d.polygon([(560, 110), (610, 155), (510, 155)], fill=(245, 245, 250))
d.rectangle((0, 360, 800, 560), fill=(70, 120, 150))
for k in range(12):
    d.line((R.randrange(800), 380 + k * 15, R.randrange(800), 380 + k * 15), fill=(150, 190, 210), width=2)
save(im.filter(ImageFilter.GaussianBlur(1)), "painting.png")

# ---- plaid blanket
im = Image.new("RGB", (512, 512), (40, 70, 120))
d = ImageDraw.Draw(im)
for k in range(0, 512, 64):
    d.rectangle((k, 0, k + 18, 512), fill=(170, 60, 50))
    d.rectangle((0, k, 512, k + 18), fill=(170, 60, 50))
    d.rectangle((k + 30, 0, k + 34, 512), fill=(220, 210, 180))
    d.rectangle((0, k + 30, 512, k + 34), fill=(220, 210, 180))
save(im, "blanket.png")

# ---- stairwell wall tiles (small cream tiles with grout)
im = Image.new("RGB", (512, 512), (170, 165, 150))
d = ImageDraw.Draw(im)
for y in range(0, 512, 64):
    for x in range(0, 512, 64):
        c = 214 + R.randint(-8, 8)
        d.rectangle((x + 3, y + 3, x + 61, y + 61), fill=(c, c - 6, c - 20))
save(im, "tiles.png")

# ---- phone lock screen: 00:13, a dark wallpaper
im = Image.new("RGB", (540, 1080), (10, 14, 30))
d = ImageDraw.Draw(im)
for y in range(1080):
    d.line((0, y, 540, y), fill=(10 + y // 40, 14 + y // 50, 30 + y // 25))
d.text((270, 260), "00:13", font=ImageFont.truetype(FB, 150), fill=(240, 240, 250), anchor="mm")
t(d, (270, 390), "جمعه، ۱۴ آذر", 40, (200, 200, 215))
save(im, "phone_lock.png")
print("textures ok")
