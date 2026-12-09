"""Image textures for the migration channel sets (run with the system python3: Pillow + raqm).
    python3 textures.py   -> textures/*.png"""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "textures")
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
os.makedirs(OUT, exist_ok=True)


def font(size):
    return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)


def rtl(d, xy, text, size, fill, anchor="ra"):
    d.text(xy, text, font=font(size), fill=fill, anchor=anchor, direction="rtl", language="fa")


def city_night(w=2048, h=1024, seed=3):
    """A big city at night seen from a flat window: mountains on the horizon, towers with lit windows."""
    r = random.Random(seed)
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):                      # sky: deep blue to a dirty orange glow at the horizon
        u = y / h
        c = (int(8 + 60 * u ** 3), int(12 + 30 * u ** 3), int(30 + 25 * u))
        d.line([(0, y), (w, y)], fill=c)
    # mountains on the horizon, a little lighter than the sky, snow caps faint
    pts = [(0, int(h * 0.5))]
    x = 0
    while x < w:
        x += r.randint(40, 120)
        pts.append((x, int(h * (0.33 + 0.12 * r.random()))))
    pts += [(w, h), (0, h)]
    d.polygon(pts, fill=(22, 24, 40))
    for (x0, y0), (x1, y1) in zip(pts[:-3], pts[1:-2]):
        if min(y0, y1) < h * 0.38:
            d.line([(x0, y0 + 2), (x1, y1 + 2)], fill=(70, 75, 95), width=3)
    # three rows of towers: far (small, bluish) to near (big, dark)
    for row, (base, hmin, hmax, wmin, wmax, col, lit) in enumerate([
            (0.62, 0.06, 0.16, 30, 70, (18, 20, 32), 0.35),
            (0.75, 0.1, 0.3, 50, 120, (12, 13, 20), 0.45),
            (0.92, 0.2, 0.5, 90, 200, (7, 7, 11), 0.5)]):
        x = -r.randint(0, 60)
        while x < w:
            bw = r.randint(wmin, wmax)
            bh = int(h * r.uniform(hmin, hmax))
            top = int(h * base) - bh
            d.rectangle([x, top, x + bw, h], fill=col)
            ws = 6 + row * 4
            for wy in range(top + ws, h, ws * 2):
                for wx in range(x + ws // 2, x + bw - ws, int(ws * 1.6)):
                    if r.random() < lit:
                        warm = r.random() < 0.75
                        c = (255, r.randint(170, 215), r.randint(90, 140)) if warm else (190, 215, 255)
                        k = r.uniform(0.45, 1.0)
                        d.rectangle([wx, wy, wx + ws - 2, wy + ws - 2], fill=tuple(int(v * k) for v in c))
            x += bw + r.randint(2, 20)
    # street glow at the bottom
    glow = Image.new("RGB", (w, h), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for i in range(400):
        x, y = r.randint(0, w), r.randint(int(h * 0.8), h)
        gd.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 190, 110))
    glow = glow.filter(ImageFilter.GaussianBlur(4))
    im = Image.blend(im, Image.eval(Image.composite(glow, im, glow.convert("L")), lambda v: v), 0.5)
    im.save(os.path.join(OUT, "city_night.png"))


def laptop_screen(w=1280, h=800):
    """A plain government-style web page (no emblem, no logo): the exit-permit request is refused."""
    im = Image.new("RGB", (w, h), (236, 238, 242))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 90], fill=(48, 62, 88))
    rtl(d, (w - 40, 22), "سامانه‌ی درخواست گذرنامه", 40, (240, 242, 248))
    d.rounded_rectangle([140, 160, w - 140, h - 120], 18, fill=(255, 255, 255), outline=(205, 208, 215), width=2)
    rtl(d, (w - 190, 200), "وضعیت درخواست:", 44, (60, 64, 72))
    d.rounded_rectangle([190, 196, 520, 262], 12, fill=(200, 40, 45))
    rtl(d, (470, 200), "رد شد", 44, (255, 255, 255))
    rtl(d, (w - 190, 320), "علت: مشمول خدمت وظیفه", 40, (60, 64, 72))
    rtl(d, (w - 190, 400), "خروج از کشور مجاز نیست.", 40, (160, 30, 35))
    for i, y in enumerate((500, 545, 590)):
        d.rounded_rectangle([190, y, w - 190 - i * 140, y + 18], 9, fill=(225, 228, 234))
    d.rounded_rectangle([w - 420, h - 230, w - 190, h - 165], 12, fill=(48, 62, 88))
    rtl(d, (w - 230, h - 225), "بازگشت", 36, (255, 255, 255))
    im.save(os.path.join(OUT, "laptop.png"))


if __name__ == "__main__":
    city_night()
    laptop_screen()
    print("ok", os.listdir(OUT))
