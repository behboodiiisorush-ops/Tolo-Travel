"""The TV picture of «به ماه نگاه نکن», one image per rendered frame (odd frames, 24 fps on twos):
textures/tv/tv_NNNN.jpg  — read by scene.py as an image sequence on the TV screen.

cartoon   a cheerful cartoon: drifting clouds, a spinning sun, a pink round character bouncing on the hills
static    analog snow with torn bands and a flash of colour bars
alertN    an analog emergency broadcast: black bars, a blinking «زنده» dot and a running time code, a pulsing
          pictogram (moon / lamp / door / eye), the message, a yellow news ticker running across the bottom,
          scan lines, VHS jitter and grain.  No channel logo, no flag, no emblem.
alert4    the same, but sick: heavier glitches, the pictogram is an open red eye that looks around, and the ticker
          now only says «نگاه کن».
off       black

    python3 make_tv.py            (system python, Pillow with raqm)
"""
import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from beats import END, T_ALERT1, T_ALERT2, T_ALERT3, T_GLITCH, T_TV_ON, tv_state  # noqa: E402

FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
OUT = os.path.join(HERE, "textures", "tv")
FPS = 24
W, H = 800, 450
N = int(END * FPS)
_fonts = {}


def f(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    return _fonts[size]


def rtl(d, xy, text, size, fill, anchor="mm", stroke=0, sf=(0, 0, 0)):
    d.text(xy, text, font=f(size), fill=fill, anchor=anchor, direction="rtl", language="fa",
           stroke_width=stroke, stroke_fill=sf)


FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
MESSAGES = {"alert1": ("امشب به هیچ عنوان", "به ماه نگاه نکنید"),
            "alert2": ("پرده‌ها را بکشید", "چراغ‌ها را خاموش کنید"),
            "alert3": ("اگر کسی در زد و گفت مأمور است", "او مأمور نیست"),
            "alert4": ("اگر به ماه نگاه کردید", "دیگر دیر شده است")}
STARTS = {"alert1": T_ALERT1, "alert2": T_ALERT2, "alert3": T_ALERT3, "alert4": T_TV_ON + 0.6}
TICK_A = "  —  به ماه نگاه نکنید  —  پرده‌ها را بکشید  —  چراغ‌ها را خاموش کنید  —  در را برای هیچ‌کس باز نکنید  —  منتظر پیام بعدی بمانید"
TICK_B = "  —  نگاه کن  —  نگاه کن  —  نگاه کن  —  نگاه کن  —  نگاه کن  —  نگاه کن  —  نگاه کن"


def ticker_strip(text, colour):
    size = 30
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w = int(tmp.textlength(text, font=f(size), direction="rtl", language="fa")) + 20
    im = Image.new("RGB", (w, 46), colour)
    rtl(ImageDraw.Draw(im), (w // 2, 23), text, size, (15, 10, 10))
    return im


STRIP_A = ticker_strip(TICK_A, (250, 205, 40))
STRIP_B = ticker_strip(TICK_B, (200, 30, 25))


# ---------------------------------------------------------------- pictograms (drawn at centre c, size s)
def moon_icon(d, c, s, col):
    x, y = c
    d.ellipse((x - s, y - s, x + s, y + s), outline=col, width=10)
    for a, r in ((0.6, 0.22), (2.3, 0.15), (4.0, 0.18)):
        cx, cy = x + 0.45 * s * math.cos(a), y + 0.45 * s * math.sin(a)
        d.ellipse((cx - r * s, cy - r * s, cx + r * s, cy + r * s), outline=col, width=5)
    k = s * 1.25 / math.sqrt(2)
    d.line((x - k, y - k, x + k, y + k), fill=(235, 30, 25), width=16)


def lamp_icon(d, c, s, col):
    x, y = c
    d.ellipse((x - 0.6 * s, y - s, x + 0.6 * s, y + 0.25 * s), outline=col, width=10)
    d.rectangle((x - 0.3 * s, y + 0.3 * s, x + 0.3 * s, y + 0.65 * s), outline=col, width=8)
    k = s * 1.2 / math.sqrt(2)
    d.line((x - k, y - k, x + k, y + k), fill=(235, 30, 25), width=16)


def door_icon(d, c, s, col):
    x, y = c
    d.rectangle((x - 0.55 * s, y - s, x + 0.55 * s, y + s), outline=col, width=10)
    d.ellipse((x + 0.25 * s, y - 0.05 * s, x + 0.4 * s, y + 0.1 * s), fill=col)
    rtl(d, (x, y - 0.1 * s), "!", int(1.1 * s), (235, 30, 25))


def eye_icon(d, c, s, col, t):
    x, y = c
    d.ellipse((x - 1.2 * s, y - 0.6 * s, x + 1.2 * s, y + 0.6 * s), fill=(240, 230, 210), outline=col, width=8)
    lx = x + 0.45 * s * math.sin(t * 1.7) * math.cos(t * 0.6)
    ly = y + 0.12 * s * math.sin(t * 2.3)
    d.ellipse((lx - 0.5 * s, ly - 0.5 * s, lx + 0.5 * s, ly + 0.5 * s), fill=(190, 15, 15))
    d.ellipse((lx - 0.12 * s, ly - 0.45 * s, lx + 0.12 * s, ly + 0.45 * s), fill=(5, 0, 0))


# ---------------------------------------------------------------- pictures
def cartoon(t):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):                                   # sky gradient
        u = y / H
        d.line((0, y, W, y), fill=(int(90 + 60 * u), int(170 + 50 * u), 245))
    for k, (cx, cy) in enumerate(((150, 90), (420, 60), (680, 110))):
        cx = (cx + 40 * t * (1 + 0.3 * k)) % (W + 200) - 100
        for dx, r in ((-38, 30), (0, 44), (38, 30)):
            d.ellipse((cx + dx - r, cy - r, cx + dx + r, cy + r), fill=(255, 255, 255))
    sx, sy = 650, 90                                     # spinning sun with a face
    for k in range(10):
        a = t * 2.0 + k * math.pi / 5
        d.line((sx + 55 * math.cos(a), sy + 55 * math.sin(a), sx + 80 * math.cos(a), sy + 80 * math.sin(a)),
               fill=(255, 200, 40), width=8)
    d.ellipse((sx - 48, sy - 48, sx + 48, sy + 48), fill=(255, 215, 60))
    d.ellipse((sx - 20, sy - 15, sx - 8, sy + 2), fill=(70, 40, 20))
    d.ellipse((sx + 8, sy - 15, sx + 20, sy + 2), fill=(70, 40, 20))
    d.arc((sx - 22, sy - 5, sx + 22, sy + 28), 15, 165, fill=(70, 40, 20), width=5)
    d.ellipse((-150, 280, 480, 650), fill=(110, 200, 90))
    d.ellipse((330, 300, 1000, 720), fill=(85, 180, 72))
    for k in range(7):                                   # flowers
        fx, fy = 60 + 110 * k, 360 + 25 * math.sin(k)
        d.ellipse((fx - 9, fy - 9, fx + 9, fy + 9), fill=[(250, 90, 120), (255, 230, 80), (255, 255, 255)][k % 3])
    by = 300 - abs(math.sin(t * 6.0)) * 110              # the bouncing pink character
    sq = 1 + 0.15 * max(0.0, 1 - abs(math.sin(t * 6.0)) * 6)
    cx = 380
    rw, rh = 62 * sq, 62 / sq
    d.ellipse((cx - rw, by - rh, cx + rw, by + rh), fill=(250, 140, 175), outline=(170, 60, 90), width=4)
    for ex in (-22, 22):
        d.ellipse((cx + ex - 12, by - 25, cx + ex + 12, by + 2), fill=(255, 255, 255))
        d.ellipse((cx + ex - 6, by - 17, cx + ex + 6, by - 3), fill=(20, 20, 20))
    d.arc((cx - 25, by - 5, cx + 25, by + 30), 15, 165, fill=(130, 30, 60), width=5)
    return im


def static(t, rnd, bars=False):
    noise = Image.effect_noise((W // 2, H // 2), 90).resize((W, H), Image.NEAREST).convert("RGB")
    im = ImageChops.add(noise, Image.new("RGB", (W, H), (30, 30, 35)))
    d = ImageDraw.Draw(im)
    if bars:
        cols = [(200, 200, 200), (200, 200, 0), (0, 200, 200), (0, 200, 0), (200, 0, 200), (200, 0, 0), (0, 0, 200)]
        for k, c in enumerate(cols):
            d.rectangle((k * W // 7, 0, (k + 1) * W // 7, int(H * 0.62)), fill=c)
    for _ in range(6):
        y = rnd.randint(0, H - 20)
        d.rectangle((0, y, W, y + rnd.randint(3, 18)), fill=(rnd.randint(150, 255),) * 3)
    return im


def alert(state, t, rnd):
    u = t - STARTS[state]
    sick = state == "alert4"
    im = Image.new("RGB", (W, H), (25, 0, 0))
    d = ImageDraw.Draw(im)
    pulse = 0.5 + 0.5 * math.sin(2 * math.pi * 1.1 * t)
    for r in range(8, 0, -1):                            # red glow from the centre, pulsing
        k = r / 8
        c = int((120 + 70 * pulse) * (1 - k) + 25)
        d.ellipse((W / 2 - W * 0.7 * k, H / 2 - H * 0.9 * k, W / 2 + W * 0.7 * k, H / 2 + H * 0.9 * k),
                  fill=(c, 0, int(c * 0.05)))
    d.rectangle((0, 0, W, 64), fill=(8, 8, 8))
    d.rectangle((0, 64, W, 70), fill=(220, 25, 20))
    flash = (int(t * 2.2) % 2 == 0) or sick
    rtl(d, (W - 24, 33), "هشدار اضطراری", 38, (255, 255, 255) if flash else (255, 90, 80), anchor="rm")
    if int(t * 1.6) % 2 == 0:
        d.ellipse((22, 24, 40, 42), fill=(240, 20, 20))
    rtl(d, (52, 33), "زنده", 26, (230, 230, 230), anchor="lm")
    tc = f"{int(t // 60):02d}:{int(t % 60):02d}:{int((t * 24) % 24):02d}".translate(FA)
    d.text((W // 2 - 60, 33), tc, font=f(24), fill=(200, 200, 200), anchor="mm")
    # pictogram (pulses) and the message
    s = 70 * (1 + 0.06 * pulse)
    c = (150, 215)
    col = (250, 245, 235)
    if state == "alert1":
        moon_icon(d, c, s, col)
    elif state == "alert2":
        lamp_icon(d, c, s, col)
    elif state == "alert3":
        door_icon(d, c, s, col)
    else:
        eye_icon(d, c, s, (20, 0, 0), t)
    l1, l2 = MESSAGES[state]
    appear = min(1.0, max(0.0, (u - 0.1) / 0.25))         # the message types in quickly
    if appear > 0:
        rtl(d, (520, 175), l1, 40, (255, 255, 255), stroke=3, sf=(70, 0, 0))
    if appear >= 1:
        rtl(d, (520, 245), l2, 50, (255, 235, 90) if not sick else (255, 255, 255), stroke=3, sf=(70, 0, 0))
    # the ticker (RTL text, it runs to the right)
    strip = STRIP_B if sick and u > 1.2 else STRIP_A
    y0 = H - 82
    d.rectangle((0, y0 - 4, W, y0 + 50), fill=(8, 8, 8))
    off = int((u * 90) % strip.width)
    for k in range(-1, 3):
        im.paste(strip, (off - k * strip.width - strip.width + W, y0))
    d.rectangle((0, y0 - 4, 110, y0 + 50), fill=(200, 20, 20))
    rtl(d, (55, y0 + 22), "فوری", 28, (255, 255, 255))
    # analog damage: scan lines, jitter, grain, (sick: torn bands + colour split)
    sl = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(sl)
    for y in range(0, H, 3):
        sd.line((0, y, W, y), fill=70)
    im = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), im, sl)
    n_tears = (10 if sick else 2) + (6 if u < 0.25 else 0)
    for _ in range(n_tears):
        y = rnd.randint(0, H - 12)
        h = rnd.randint(2, 10 if sick else 5)
        band = im.crop((0, y, W, y + h))
        im.paste(band, (rnd.randint(-30 if sick else -8, 30 if sick else 8), y))
    if sick:
        r, g, b = im.split()
        r = ImageChops.offset(r, 4 + int(3 * math.sin(t * 9)), 0)
        im = Image.merge("RGB", (r, g, b))
        if rnd.random() < 0.08:
            im = ImageChops.invert(im)
    grain = Image.effect_noise((W // 2, H // 2), 40).resize((W, H)).convert("RGB")
    im = Image.blend(im, grain, 0.08)
    return im.filter(ImageFilter.GaussianBlur(0.5))


def picture(t):
    rnd = random.Random(int(t * 1000))
    st = tv_state(t)
    if st == "cartoon":
        return cartoon(t)
    if st == "static":
        return static(t, rnd, bars=abs(t - T_GLITCH) < 0.08)
    if st == "off":
        return Image.new("RGB", (W, H), (0, 0, 0))
    return alert(st, t, rnd)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = [int(a) for a in sys.argv[1:]]
    frames = only or range(1, N + 1, 2)
    for fr in frames:
        picture((fr - 1) / FPS).save(os.path.join(OUT, f"tv_{fr:04d}.jpg"), quality=82)
    print(len(list(frames)), "pictures")
