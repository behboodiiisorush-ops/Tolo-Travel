"""Textures for «پناهگاه ۸» (Iran, a forest road in the north): the petrol station's Persian signs, pump faces,
the kiosk's shop sign, road signs, a blank number plate, and a grime texture.  Pillow + raqm, Vazirmatn.
No company names or logos (made-up / generic words only)."""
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


def grime(im, k=0.35, seed=1):
    """dirt streaks and faded patches: an old, abandoned look"""
    rnd = random.Random(seed)
    W, H = im.size
    g = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(g)
    for _ in range(int(W * H / 2500)):
        x, y = rnd.randrange(W), rnd.randrange(H)
        r = rnd.randint(3, max(4, W // 40))
        d.ellipse((x - r, y - r, x + r, y + r), fill=rnd.randint(40, 140))
    for _ in range(W // 25):
        x = rnd.randrange(W)
        d.line((x, rnd.randrange(H // 3), x + rnd.randint(-4, 4), H), fill=rnd.randint(30, 90), width=rnd.randint(1, 4))
    g = g.filter(ImageFilter.GaussianBlur(3))
    dark = Image.new("RGB", (W, H), (45, 38, 30))
    return Image.composite(dark, im, g.point(lambda v: int(v * k)))


def save(im, name):
    im.save(os.path.join(OUT, name))


def fascia():
    """the canopy band: «جایگاه سوخت» (generic: «fuel station»), white on green, with a thin red line"""
    W, H = 2400, 300
    im = Image.new("RGB", (W, H), (22, 110, 70))
    d = ImageDraw.Draw(im)
    d.rectangle((0, H - 40, W, H - 24), fill=(200, 30, 30))
    t(d, (W // 2, 135), "جایگاه عرضه‌ی سوخت", 170, (245, 245, 240))
    save(grime(im, 0.5, 2), "fascia.png")


def pump_face(kind):
    """front of a pump: the fuel word, a dead display with zeros, price window"""
    W, H = 600, 1100
    im = Image.new("RGB", (W, H), (226, 224, 214))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 210), fill=(22, 110, 70) if kind == "بنزین" else (40, 70, 150))
    t(d, (W // 2, 110), kind, 130, (250, 250, 245))
    for k, label in enumerate(("مبلغ (ریال)", "لیتر")):
        y = 290 + k * 260
        t(d, (W - 50, y), label, 46, (40, 40, 40), anchor="rm")
        d.rectangle((50, y + 40, W - 50, y + 190), fill=(18, 22, 20))
        t(d, (W // 2, y + 117), "۰۰۰٬۰۰۰" if k == 0 else "۰٫۰۰", 96, (60, 90, 70))
    d.rectangle((50, 860, W - 50, 1040), fill=(30, 30, 32))
    t(d, (W // 2, 950), "سوپر" if kind == "بنزین" else "یورو ۴", 80, (200, 200, 190))
    save(grime(im, 0.6, hash(kind) % 50), f"pump_{'benzin' if kind == 'بنزین' else 'gasoil'}.png")


def price_board():
    """the tall board by the road: fuel names with (blank) prices"""
    W, H = 700, 1300
    im = Image.new("RGB", (W, H), (22, 110, 70))
    d = ImageDraw.Draw(im)
    t(d, (W // 2, 150), "سوخت", 150, (250, 250, 245))
    for k, s in enumerate(("بنزین معمولی", "بنزین سوپر", "نفت گاز")):
        y = 380 + k * 300
        d.rectangle((40, y - 110, W - 40, y + 110), fill=(245, 244, 236))
        t(d, (W - 70, y - 40), s, 70, (20, 60, 40), anchor="rm")
        d.rectangle((70, y + 10, 330, y + 90), fill=(25, 25, 25))
        t(d, (200, y + 52), "----", 60, (200, 60, 50))
    save(grime(im, 0.6, 7), "price_board.png")


def shop():
    """the kiosk's sign: «سوپرمارکت» and a small «تعطیل» (closed) card on the door"""
    W, H = 1800, 320
    im = Image.new("RGB", (W, H), (200, 40, 36))
    d = ImageDraw.Draw(im)
    t(d, (W // 2, 160), "سوپرمارکت و کافه‌ی جاده", 160, (255, 250, 235))
    save(grime(im, 0.55, 3), "shop_sign.png")
    im = Image.new("RGB", (500, 300), (250, 248, 240))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 490, 290), outline=(200, 30, 30), width=10)
    t(d, (250, 150), "تعطیل", 150, (200, 30, 30))
    save(grime(im, 0.4, 4), "closed.png")


def road_signs():
    """a yellow warning sign («احتیاط: جاده‌ی جنگلی»), a speed sign «۶۰», the station-ahead sign"""
    im = Image.new("RGBA", (800, 800), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.regular_polygon((400, 400, 380), 4, rotation=45, fill=(240, 190, 20), outline=(20, 20, 20), width=24)
    t(d, (400, 320), "احتیاط", 140, (15, 15, 15))
    t(d, (400, 500), "جاده‌ی جنگلی", 95, (15, 15, 15))
    save(im, "sign_warning.png")
    im = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 590, 590), fill=(250, 250, 250), outline=(210, 25, 25), width=70)
    t(d, (300, 300), "۶۰", 250, (15, 15, 15))
    save(im, "sign_60.png")
    im = Image.new("RGB", (1200, 600), (20, 70, 150))
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, 1186, 586), outline=(245, 245, 245), width=14)
    t(d, (600, 200), "جایگاه سوخت", 150, (250, 250, 250))
    t(d, (600, 420), "۵۰۰ متر", 130, (250, 250, 250))
    save(grime(im, 0.4, 5), "sign_station.png")


def plate():
    """a blank-ish Iranian-style plate: white, a blue strip on the left, made-up digits"""
    W, H = 1040, 230
    im = Image.new("RGB", (W, H), (245, 245, 245))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(10, 10, 10), width=8)
    d.rectangle((8, 8, 110, H - 8), fill=(20, 60, 160))
    d.line((W - 200, 8, W - 200, H - 8), fill=(10, 10, 10), width=6)
    t(d, (520, 120), "۱۲ ب ۳۴۵", 150, (10, 10, 10))
    t(d, (W - 100, 120), "۰۰", 110, (10, 10, 10))
    save(grime(im, 0.5, 6), "plate.png")


if __name__ == "__main__":
    fascia()
    pump_face("بنزین")
    pump_face("نفت گاز")
    price_board()
    shop()
    road_signs()
    plate()
    print("textures:", sorted(os.listdir(OUT)))
