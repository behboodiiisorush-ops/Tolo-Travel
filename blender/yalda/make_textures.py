"""Textures for the Yalda living room (Pillow, system python3):  python3 make_textures.py  -> tex/*.png
Persian carpet, termeh paisley cloth, floral curtain, wallpaper, the view from the balcony (night / snowy morning),
the wall clock face. No logos, no real places."""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tex"); os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
R = random.Random(5)


def carpet(W=1600, H=2200):
    """a red Persian carpet: borders, a central medallion, corner pieces, floral field"""
    im = Image.new("RGB", (W, H), (128, 22, 28)); d = ImageDraw.Draw(im)
    navy, ivory, gold, rose, green = (22, 32, 70), (232, 220, 190), (205, 160, 70), (190, 70, 70), (40, 80, 60)
    for k, (m, c) in enumerate([(0, navy), (60, ivory), (75, (128, 22, 28)), (175, navy), (190, ivory)]):
        d.rectangle((m, m, W - 1 - m, H - 1 - m), outline=c, width=14 if c == ivory else 60)
    for y in range(80, H - 80, 46):                                   # border flowers
        for x in (30, W - 30):
            d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=gold); d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=rose)
    for x in range(80, W - 80, 46):
        for y in (30, H - 30):
            d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=gold); d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=rose)
    for k in range(900):                                              # field: small flowers and vines
        x, y = R.randint(220, W - 220), R.randint(220, H - 220); r = R.randint(5, 13)
        c = R.choice([navy, ivory, gold, rose, green])
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
        if R.random() < 0.5: d.line((x, y, x + R.randint(-30, 30), y + R.randint(-30, 30)), fill=green, width=4)
    cx, cy = W // 2, H // 2                                           # medallion
    for k, (rx, ry, c) in enumerate([(430, 560, navy), (400, 530, ivory), (370, 500, navy), (300, 410, (150, 30, 36)),
                                     (220, 300, gold), (160, 220, navy), (90, 120, ivory), (40, 55, rose)]):
        pts = []
        for i in range(48):
            a = i / 48 * 2 * math.pi; s = 1 + 0.08 * math.cos(8 * a)
            pts.append((cx + rx * s * math.sin(a), cy + ry * s * math.cos(a)))
        d.polygon(pts, fill=c)
    for (sx, sy) in ((1, 1), (-1, 1), (1, -1), (-1, -1)):              # corner pieces
        ox, oy = (220 if sx > 0 else W - 220), (220 if sy > 0 else H - 220)
        d.pieslice((ox - 260, oy - 260, ox + 260, oy + 260), 0, 360, fill=navy)
        d.pieslice((ox - 200, oy - 200, ox + 200, oy + 200), 0, 360, fill=(150, 30, 36))
        d.pieslice((ox - 90, oy - 90, ox + 90, oy + 90), 0, 360, fill=gold)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    px = im.load()
    for k in range(120000):                                           # wool knots
        x, y = R.randrange(W), R.randrange(H); r, g, b = px[x, y]; v = R.randint(-18, 12)
        px[x, y] = (max(0, min(255, r + v)), max(0, min(255, g + v)), max(0, min(255, b + v)))
    im.save(os.path.join(OUT, "carpet.png"))


def paisley(d, x, y, s, c, inner):
    pts = []
    for i in range(40):
        a = i / 40 * 2 * math.pi
        r = s * (0.55 + 0.45 * math.cos(a / 2) ** 2)
        pts.append((x + r * math.cos(a) * 0.7, y + r * math.sin(a)))
    pts.append((x + s * 0.2, y - s * 1.3))
    d.polygon(pts, fill=c); d.ellipse((x - s * 0.25, y - s * 0.2, x + s * 0.25, y + s * 0.4), fill=inner)


def termeh(W=1400, H=1400):
    """the korsi cover: dark red termeh with boteh (paisley) rows and a gold border"""
    im = Image.new("RGB", (W, H), (110, 16, 24)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(200, 150, 60), width=70)
    d.rectangle((90, 90, W - 91, H - 91), outline=(20, 60, 50), width=26)
    for j, y in enumerate(range(200, H - 150, 140)):
        for i, x in enumerate(range(200 + (j % 2) * 70, W - 150, 140)):
            paisley(d, x, y, 42, R.choice([(200, 150, 60), (30, 90, 80), (230, 210, 170)]), (150, 30, 40))
    im.filter(ImageFilter.GaussianBlur(0.8)).save(os.path.join(OUT, "termeh.png"))


def curtain(W=800, H=1600):
    im = Image.new("RGB", (W, H), (178, 150, 110)); d = ImageDraw.Draw(im)
    for y in range(0, H, 160):
        for x in range((y // 160 % 2) * 80, W, 160):
            for k in range(6):
                a = k / 6 * 2 * math.pi
                d.ellipse((x + 22 * math.cos(a) - 14, y + 22 * math.sin(a) - 14, x + 22 * math.cos(a) + 14, y + 22 * math.sin(a) + 14),
                          fill=(140, 60, 55))
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(210, 180, 90))
            d.line((x, y + 30, x - 20, y + 75), fill=(80, 100, 60), width=5)
    im.filter(ImageFilter.GaussianBlur(1.0)).save(os.path.join(OUT, "curtain.png"))


def wallpaper(W=1024, H=1024):
    im = Image.new("RGB", (W, H), (226, 214, 190)); d = ImageDraw.Draw(im)
    for y in range(0, H, 128):
        for x in range((y // 128 % 2) * 64, W, 128):
            d.ellipse((x - 18, y - 30, x + 18, y + 30), outline=(206, 192, 165), width=4)
            d.line((x, y - 30, x, y + 30), fill=(210, 197, 170), width=2)
    im.filter(ImageFilter.GaussianBlur(1.5)).save(os.path.join(OUT, "wallpaper.png"))


def view(morning):
    """what you see from the balcony door: Tehran-like flat roofs with coolers and water tanks, lit windows,
    mountains far away. Night (dark blue, a few lit windows) or the white snowy morning."""
    W, H = 2400, 1300
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    top, bot = ((150, 175, 205), (235, 238, 240)) if morning else ((6, 9, 22), (28, 34, 60))
    for y in range(H):
        u = y / H; d.line((0, y, W, y), fill=tuple(int(a + (b - a) * u) for a, b in zip(top, bot)))
    mcol = (205, 212, 222) if morning else (18, 22, 40)
    pts = [(0, 620)] + [(x, 620 - 170 * abs(math.sin(x / 260 + 1.3)) - 60 * abs(math.sin(x / 90))) for x in range(0, W + 40, 40)] + [(W, 620), (W, H), (0, H)]
    d.polygon(pts, fill=mcol)
    if morning:
        for x in range(0, W, 40): d.line((x, 610 - 150 * abs(math.sin(x / 260 + 1.3)), x + 20, 640), fill=(240, 242, 246), width=10)
    x = -30
    while x < W:
        w = R.randint(160, 340); h = R.randint(220, 560); y0 = H - h
        wall = R.choice([(196, 170, 130), (210, 200, 180), (176, 140, 100)]) if morning else R.choice([(30, 30, 40), (36, 34, 44), (26, 27, 36)])
        d.rectangle((x, y0, x + w, H), fill=wall)
        roof = (245, 247, 250) if morning else (40, 40, 52)
        d.rectangle((x - 4, y0 - 10, x + w + 4, y0), fill=roof)
        for k in range(R.randint(1, 3)):                              # coolers, tanks on the roof
            cx = x + R.randint(15, max(16, w - 50))
            d.rectangle((cx, y0 - 46, cx + 38, y0 - 10), fill=(225, 228, 232) if morning else (55, 56, 66))
            if morning: d.rectangle((cx, y0 - 50, cx + 38, y0 - 44), fill=(250, 250, 252))
        for wy in range(y0 + 30, H - 20, 70):
            for wx in range(x + 18, x + w - 30, 52):
                lit = (not morning) and R.random() < 0.35
                c = R.choice([(255, 200, 120), (255, 225, 160), (190, 210, 255)]) if lit else ((120, 140, 160) if morning else (20, 22, 30))
                d.rectangle((wx, wy, wx + 26, wy + 38), fill=c)
        x += w + R.randint(4, 30)
    if morning:
        for k in range(2500):
            sx, sy = R.randrange(W), R.randrange(H); d.ellipse((sx, sy, sx + 3, sy + 3), fill=(255, 255, 255))
    im = im.filter(ImageFilter.GaussianBlur(2.2))
    im.save(os.path.join(OUT, "view_morning.png" if morning else "view_night.png"))


def clockface(S=800):
    im = Image.new("RGB", (S, S), (240, 232, 214)); d = ImageDraw.Draw(im)
    d.ellipse((10, 10, S - 10, S - 10), outline=(70, 50, 30), width=24)
    f = ImageFont.truetype(FONT, 70, layout_engine=ImageFont.Layout.RAQM)
    for h in range(1, 13):
        a = h / 12 * 2 * math.pi; r = S * 0.37
        d.text((S / 2 + r * math.sin(a), S / 2 - r * math.cos(a)), "۰۱۲۳۴۵۶۷۸۹"[h % 10] if h < 10 else ("۱" + "۰۱۲"[h - 10]),
               font=f, fill=(40, 30, 20), anchor="mm")
    for m in range(60):
        a = m / 60 * 2 * math.pi; r0 = S * 0.44 if m % 5 else S * 0.42
        d.line((S / 2 + r0 * math.sin(a), S / 2 - r0 * math.cos(a), S / 2 + S * 0.46 * math.sin(a), S / 2 - S * 0.46 * math.cos(a)),
               fill=(60, 45, 30), width=4 if m % 5 else 8)
    im.save(os.path.join(OUT, "clockface.png"))


def hafez(W=600, H=800):
    """the cover of the diwan: dark green leather with a gold frame and a gold calligraphic title (no real edition)"""
    im = Image.new("RGB", (W, H), (20, 60, 45)); d = ImageDraw.Draw(im)
    d.rectangle((30, 30, W - 31, H - 31), outline=(200, 160, 70), width=12)
    d.rectangle((60, 60, W - 61, H - 61), outline=(200, 160, 70), width=4)
    f = ImageFont.truetype(FONT, 78, layout_engine=ImageFont.Layout.RAQM)
    d.text((W / 2, H / 2), "دیوان حافظ", font=f, fill=(225, 185, 90), anchor="mm", direction="rtl")
    im.save(os.path.join(OUT, "hafez.png"))


def painting(W=900, H=600):
    """a framed landscape painting for the wall: hills, a river, poplars at sunset"""
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        u = y / H; d.line((0, y, W, y), fill=(int(240 - 80 * u), int(170 - 40 * u), int(110 + 30 * u)))
    d.polygon([(0, 380), (200, 260), (420, 350), (650, 240), (900, 330), (900, 600), (0, 600)], fill=(90, 110, 70))
    d.polygon([(0, 470), (300, 420), (600, 470), (900, 430), (900, 600), (0, 600)], fill=(70, 90, 55))
    d.polygon([(380, 600), (470, 430), (520, 430), (640, 600)], fill=(120, 150, 190))
    for x in (120, 160, 700, 740, 780):
        d.ellipse((x - 14, 300, x + 14, 450), fill=(40, 70, 40)); d.line((x, 440, x, 480), fill=(60, 40, 20), width=5)
    im.filter(ImageFilter.GaussianBlur(2.5)).save(os.path.join(OUT, "painting.png"))


carpet(); termeh(); curtain(); wallpaper(); view(False); view(True); clockface(); hafez(); painting()
print("textures ->", OUT, sorted(os.listdir(OUT)))
