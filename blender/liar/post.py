"""Post for «یکی دروغ می‌گه» — one vertical Short (1080x1920) from 540x960 renders on twos.
Motion graphics = the detective's mind: location card, suspect cards, suspicion meter, notebook calculations,
circles on the clues, the «قاتل کیه؟ ۳ ۲ ۱» freeze, the rewind flashback to the green railing, «پرونده بسته شد».
    out/liar_voice.mp4     graphics + captions + voices + effects (mix.wav)   [--voice]
    out/liar_sfx.mp4       graphics + captions + effects (fx.wav)
    out/liar_captions.mp4  graphics + captions, no sound
usage: python3 post.py [--voice] [--still t1,t2,...]   (--still writes test/p_<t>.jpg, no video)"""
import math, os, random, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
import caps as C  # noqa: E402
from brand import overlay, prepend_hook  # noqa: E402

FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FONT_R = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-Medium.ttf")
FPS, W, H = 24, 1080, 1920
CARD = 4.0
FREEZE_SRC = 74.6                     # the held frame: I stepped back, all three in view
HOOK_T = 69.2                         # the freeze «قاتل کیه؟» over the three suspects
SRC = os.path.join(HERE, "frames")
TMP, OUT = os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COL = {"me": (255, 214, 90), "partner": (150, 200, 255), "mahsa": (255, 160, 200), "rezaei": (170, 230, 160),
       "arian": (255, 150, 110)}
YEL, RED, GRN, WHT = (255, 214, 60), (235, 50, 55), (80, 220, 120), (255, 255, 255)
# where the clues are in the 1080x1920 picture (set from the test stills)
FACES = {"mahsa": (22.0, (480, 940), 260), "rezaei": (40.0, (540, 960), 260), "arian": (58.0, (546, 1020), 260)}
SHOE_XY, SHOE_R = (540, 1030), 160
PALM_XY, PALM_R = (540, 1300), 160
POCKET_XY = (430, 1100)
_fc = {}


def font(s, reg=False):
    k = (s, reg)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FONT_R if reg and os.path.exists(FONT_R) else FONT, s,
                                    layout_engine=ImageFont.Layout.RAQM)
    return _fc[k]


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def back(u):                      # overshoot ease for pop-ins
    u = max(0.0, min(1.0, u))
    c = 1.70158
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


def win(t, a, b, fi=0.25, fo=0.25):
    """0..1 visibility inside [a, b] with fades"""
    if t < a or t > b:
        return 0.0
    return min(1.0, (t - a) / fi if fi else 1.0, (b - t) / fo if fo else 1.0)


def rtl(d, xy, text, f, fill, stroke=6, anchor="mm", sfill=(0, 0, 0)):
    d.text(xy, text, font=f, fill=fill, anchor=anchor, direction="rtl", language="fa",
           stroke_width=stroke, stroke_fill=sfill)


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def put(img, lay, a=1.0):
    if a <= 0:
        return img
    if a < 1:
        al = lay.getchannel("A").point(lambda v: int(v * a))
        lay.putalpha(al)
    return Image.alpha_composite(img, lay)


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f, direction="rtl", language="fa") > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = test
    lines.append(cur)
    return lines


# ------------------------------------------------------------------ pieces of the detective's mind
def rain(img, t):
    """2D rain streaks over the roof shots (on top of the 3D rain), seeded per frame"""
    a = win(t, C.ROOF[0], C.ROOF[1], 0.01, 0.4)
    if a <= 0:
        return img
    r = random.Random(int(t * FPS))
    lay = layer()
    d = ImageDraw.Draw(lay)
    for _ in range(170):
        x, y = r.uniform(-100, W), r.uniform(-200, H)
        ln = r.uniform(40, 110)
        d.line((x, y, x + ln * 0.18, y + ln), fill=(200, 215, 235, r.randint(40, 110)), width=r.choice((1, 2, 2, 3)))
    return put(img, lay, a)


def location_card(img, t):
    a = win(t, 0.3, 3.4, 0.3, 0.4)
    if a <= 0:
        return img
    lay = layer()
    d = ImageDraw.Draw(lay)
    u = ease((t - 0.3) / 0.5)
    x1 = W - 60
    x0 = x1 - int(620 * u)
    d.rectangle((x0, 300, x1, 446), fill=(0, 0, 0, 170))
    d.rectangle((x1 - 10, 300, x1, 446), fill=YEL + (255,))
    txt = "۰۲:۱۰ — شب جمعه"
    n = int(len(txt) * ease((t - 0.6) / 0.8))
    rtl(d, (x1 - 36, 340), txt[:n], font(48), YEL, 3, anchor="rm")
    if t > 1.2:
        rtl(d, (x1 - 36, 408), "پشت‌بامِ خوابگاه", font(44), WHT, 3, anchor="rm")
    return put(img, lay, a)


SUSPECTS = [("mahsa", "مهسا", "دانشجو — اتاق ۲۱۴"), ("rezaei", "آقای رضایی", "نگهبان شب"),
            ("arian", "آرین", "هم‌اتاقیِ کیان")]


def suspect_cards(img, t):
    a = win(t, 15.2, 19.6, 0.1, 0.5)
    if a <= 0:
        return img
    lay = layer()
    d = ImageDraw.Draw(lay)
    for k, (who, name, role) in enumerate(SUSPECTS):
        u = back((t - 15.3 - 0.35 * k) / 0.45)
        if t < 15.3 + 0.35 * k:
            continue
        y = 330 + k * 150
        x1 = W - 50
        x0 = int(W + 20 - (W + 20 - (x1 - 560)) * u)
        d.rounded_rectangle((x0, y, x0 + 560, y + 128), 22, fill=(10, 12, 18, 200), outline=COL[who] + (255,), width=4)
        d.ellipse((x0 + 470, y + 22, x0 + 554, y + 106), fill=COL[who] + (255,))
        d.text((x0 + 512, y + 64), "؟", font=font(58), fill=(20, 20, 20), anchor="mm")
        rtl(d, (x0 + 448, y + 44), name, font(46), COL[who], 3, anchor="rm")
        rtl(d, (x0 + 448, y + 96), role, font(32, True), (220, 220, 220), 2, anchor="rm")
    if t > 16.6:
        rtl(d, (W // 2, 820), "۱ نفر دروغ می‌گه", font(62), RED, 7)
    return put(img, lay, a)


# suspicion meter: (time, mahsa, rezaei, arian) — values between keys are eased
METER = [(18.4, 33, 33, 33), (27.0, 33, 33, 33), (28.4, 82, 33, 33), (48.6, 82, 33, 33), (49.8, 82, 8, 33),
         (60.4, 82, 8, 33), (61.6, 82, 8, 55), (80.4, 82, 8, 55), (81.6, 15, 8, 70), (93.4, 15, 8, 70),
         (94.4, 5, 3, 100)]
METER_ON = (18.4, 104.6)


def meter_vals(t):
    for (t0, *v0), (t1, *v1) in zip(METER, METER[1:]):
        if t0 <= t <= t1:
            u = ease((t - t0) / (t1 - t0))
            return [a + (b - a) * u for a, b in zip(v0, v1)]
    return METER[-1][1:] if t > METER[-1][0] else METER[0][1:]


def meter(img, t):
    if C.FREEZE[0] <= t <= C.FREEZE[1] or 95.0 <= t <= 99.0:
        return img
    a = win(t, METER_ON[0], METER_ON[1], 0.5, 0.5)
    if a <= 0:
        return img
    lay = layer()
    d = ImageDraw.Draw(lay)
    x1, y0 = W - 40, 200
    d.rounded_rectangle((x1 - 420, y0, x1, y0 + 236), 20, fill=(0, 0, 0, 150))
    rtl(d, (x1 - 24, y0 + 32), "احتمال دروغ", font(34), YEL, 2, anchor="rm")
    vals = meter_vals(t)
    for k, ((who, name, _), v) in enumerate(zip(SUSPECTS, vals)):
        y = y0 + 84 + k * 54
        rtl(d, (x1 - 24, y), name, font(30, True), COL[who], 2, anchor="rm")
        bx1, bx0 = x1 - 170, x1 - 396
        d.rounded_rectangle((bx0, y - 12, bx1, y + 12), 10, fill=(60, 60, 60, 220))
        w = int((bx1 - bx0) * v / 100)
        c = RED if v > 66 else (YEL if v > 30 else GRN)
        if w > 4:                                      # fills from the right (RTL)
            d.rounded_rectangle((bx1 - w, y - 12, bx1, y + 12), 10, fill=c + (255,))
        d.text((bx0 - 8, y), f"{int(round(v))}٪", font=font(26), fill=WHT, anchor="rm",
               stroke_width=2, stroke_fill=(0, 0, 0))
    return put(img, lay, a)


def notebook(img, t, t0, t1, lines, title=None, y0=560):
    """handwritten-style mind notes: each line types in at its own time. lines = [(time, text, colour)]"""
    a = win(t, t0, t1, 0.3, 0.4)
    if a <= 0:
        return img
    lay = layer()
    d = ImageDraw.Draw(lay)
    shown = [ln for ln in lines if t >= ln[0]]
    if not shown and not title:
        return img
    h = 90 + 82 * len(shown)
    x0, x1 = 70, W - 70
    d.rounded_rectangle((x0, y0, x1, y0 + h), 26, fill=(8, 14, 26, 205), outline=(255, 214, 60, 200), width=3)
    d.text((x0 + 40, y0 + 44), "🧠" if False else "", font=font(30))
    rtl(d, (x1 - 36, y0 + 46), title or "توی ذهنم:", font(40), YEL, 3, anchor="rm")
    for k, (tt, text, col) in enumerate(shown):
        n = max(1, int(len(text) * ease((t - tt) / 0.7)))
        rtl(d, (x1 - 50, y0 + 114 + k * 82), "• " + text[:n], font(46, True), col, 3, anchor="rm")
    return put(img, lay, a)


def circle(img, t, t0, t1, xy, r, label, col=RED, ly=None):
    a = win(t, t0, t1, 0.05, 0.3)
    if a <= 0:
        return img
    lay = layer()
    d = ImageDraw.Draw(lay)
    u = ease((t - t0) / 0.5)
    cx, cy = xy
    # hand-drawn ring: a slightly wobbly arc that draws itself
    pts = []
    for i in range(int(72 * u) + 1):
        ang = -math.pi / 2 + i / 72 * 2.15 * math.pi
        rr = r * (1 + 0.04 * math.sin(2 * ang + 0.7))
        pts.append((cx + rr * math.cos(ang) * 1.12, cy + rr * math.sin(ang) * 0.86))
    if len(pts) > 1:
        d.line(pts, fill=col + (255,), width=10, joint="curve")
    pulse = 1 + 0.06 * math.sin((t - t0) * 9)
    if t > t0 + 0.45:
        ly = ly if ly is not None else cy - r - 70
        rtl(d, (cx, ly), label, font(int(60 * pulse)), col, 8)
    return put(img, lay, a)


def freeze_fx(img, t, picture=None):
    """«قاتل کیه؟ ۳ ۲ ۱» over the held frame of the three suspects"""
    a0, a1 = C.FREEZE
    if not (a0 <= t <= a1):
        return img
    u = ease((t - a0) / 0.4)
    img = Image.blend(img, ImageEnhance.Color(img).enhance(0.15).filter(ImageFilter.GaussianBlur(3 * u)), u * 0.85)
    dark = Image.new("RGBA", (W, H), (0, 0, 0, int(120 * u)))
    img = Image.alpha_composite(img, dark)
    lay = layer()
    d = ImageDraw.Draw(lay)
    s = back((t - a0 - 0.1) / 0.5)
    if t > a0 + 0.1:
        rtl(d, (W // 2, 520), "قاتل کیه؟", font(max(10, int(150 * s))), WHT, 10)
    for k, (who, name, _) in enumerate(SUSPECTS):
        tk = a0 + 0.6 + 0.25 * k
        if t < tk:
            continue
        v = back((t - tk) / 0.45)
        cx = [W - 220, W // 2, 220][k]
        cy = 820
        rr = max(4, int(130 * v))
        ft, fxy, fr_ = FACES[who]
        face = picture(ft).crop((fxy[0] - fr_, fxy[1] - fr_, fxy[0] + fr_, fxy[1] + fr_)).resize((2 * rr, 2 * rr))
        mk = Image.new("L", (2 * rr, 2 * rr), 0)
        ImageDraw.Draw(mk).ellipse((0, 0, 2 * rr - 1, 2 * rr - 1), fill=255)
        lay.paste(face, (cx - rr, cy - rr), mk)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=COL[who] + (255,), width=9)
        d.ellipse((cx + rr - 70, cy - rr - 10, cx + rr, cy - rr + 60), fill=COL[who] + (255,))
        d.text((cx + rr - 35, cy - rr + 25), str(k + 1).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")),
               font=font(48), fill=(20, 20, 20), anchor="mm")
        rtl(d, (cx, cy + 180), name, font(52), COL[who], 5)
    # clue recap
    clues = [(a0 + 1.4, "کفش‌های مهسا: خشک"), (a0 + 1.9, "رضایی: فوتبال رو درست گفت"),
             (a0 + 2.4, "دستِ آرین: توی جیب")]
    for k, (tc, txt) in enumerate(clues):
        if t >= tc:
            rtl(d, (W // 2, 1050 + k * 72), txt, font(48, True), (235, 235, 235), 5)
    # countdown 3 2 1 on the last 4 seconds
    c0 = a0 + 3.0
    if t >= c0:
        k = min(2, int((t - c0) / 1.3))
        n = "۳۲۱"[k]
        ph = (t - c0 - 1.3 * k) / 1.3
        sz = int(320 * (1.25 - 0.35 * ease(ph * 2)))
        al = int(255 * min(1.0, (1 - ph) * 3))
        d.ellipse((W // 2 - 190, 1440 - 190, W // 2 + 190, 1440 + 190), outline=(255, 214, 60, al), width=10)
        # sweeping arc of the countdown
        d.arc((W // 2 - 190, 1440 - 190, W // 2 + 190, 1440 + 190), -90, -90 + 360 * ph, fill=(235, 50, 55, 255), width=16)
        d.text((W // 2, 1430), n, font=font(sz), fill=(255, 214, 60, al), anchor="mm", stroke_width=10,
               stroke_fill=(0, 0, 0))
        rtl(d, (W // 2, 1700), "قبل از جواب، خودت حدس بزن!", font(50), WHT, 6)
    return put(img, lay, 1.0)


def stamp(img, t, t0, t1, text, col=RED, y=880, angle=-8, size=118):
    a = win(t, t0, t1, 0.01, 0.3)
    if a <= 0:
        return img
    s = 1.0 + 1.4 * (1 - ease((t - t0) / 0.22))
    tw = int(1000)
    st = Image.new("RGBA", (tw, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(st)
    d.rounded_rectangle((20, 20, tw - 20, 240), 26, outline=col + (255,), width=12)
    d.text((tw // 2, 128), text, font=font(size), fill=col + (255,), anchor="mm", direction="rtl", language="fa")
    st = st.rotate(angle, expand=True, resample=Image.BICUBIC)
    st = st.resize((int(st.width * s), int(st.height * s)), Image.BICUBIC)
    lay = layer()
    lay.paste(st, (W // 2 - st.width // 2, y - st.height // 2), st)
    return put(img, lay, a)


def rewind_glitch(img, t, a, b):
    """VHS-style tearing + scan lines during the jump into the flashback"""
    if not (a <= t <= b):
        return img
    r = random.Random(int(t * 1000))
    rgb = img.convert("RGB")
    out = rgb.copy()
    for _ in range(14):
        y = r.randint(0, H - 60)
        h = r.randint(8, 60)
        dx = r.randint(-90, 90)
        band = rgb.crop((0, y, W, y + h))
        out.paste(band, (dx, y))
    rr, gg, bb = out.split()
    out = Image.merge("RGB", (ImageOps.offset(rr, 8, 0) if hasattr(ImageOps, "offset") else rr, gg, bb))
    lay = layer()
    d = ImageDraw.Draw(lay)
    for y in range(0, H, 6):
        d.line((0, y, W, y), fill=(0, 0, 0, 70))
    return Image.alpha_composite(out.convert("RGBA"), lay)


def flashback(img_at, t):
    """95-99: back on the roof — the fresh-paint sign and the green railing, linked to Arian's palm"""
    a0, a1 = 95.0, 99.0
    u = (t - a0) / (a1 - a0)
    src_t = C.SIGN[0] + (C.SIGN[1] - C.SIGN[0]) * u
    base = img_at(src_t)
    g = ImageEnhance.Color(base).enhance(0.35)
    g = ImageEnhance.Contrast(g).enhance(1.15)
    tint = Image.new("RGB", (W, H), (40, 70, 110))
    g = Image.blend(g, tint, 0.18).convert("RGBA")
    lay = layer()
    d = ImageDraw.Draw(lay)
    d.rectangle((0, 0, W, H), outline=(255, 255, 255, 120), width=14)
    rtl(d, (W - 70, 330), "۴۰ دقیقه پیش — پشت‌بام", font(44), WHT, 5, anchor="rm")
    if t > a0 + 0.6:
        rtl(d, (W // 2, 1460), "«رنگ تازه — دست نزنید!»", font(64), YEL, 8)
    if t > a0 + 1.6:
        rtl(d, (W // 2, 1560), "نرده‌ی پشت‌بام = امروز سبز شد", font(54), GRN, 7)
    if t > a0 + 2.6:
        rtl(d, (W // 2, 1660), "پس آرین روی پشت‌بام بوده!", font(62), RED, 8)
    # the palm, small, in a polaroid linked by a red thread
    if t > a0 + 1.0:
        pal = img_at(94.0).crop((PALM_XY[0] - 260, PALM_XY[1] - 260, PALM_XY[0] + 260, PALM_XY[1] + 260))
        pal = pal.resize((300, 300), Image.LANCZOS)
        pol = Image.new("RGBA", (330, 380), (245, 245, 240, 255))
        pol.paste(pal, (15, 15))
        ImageDraw.Draw(pol).text((165, 352), "دستِ آرین", font=font(30), fill=(30, 30, 30), anchor="mm",
                                 direction="rtl", language="fa")
        pol = pol.rotate(6, expand=True, resample=Image.BICUBIC)
        v = back((t - a0 - 1.0) / 0.4)
        px, py = 70, int(520 - 60 * (1 - v))
        lay.paste(pol, (px, py), pol)
        k = ease((t - a0 - 1.4) / 0.6)
        x0, y0, x1, y1 = px + 180, py + 380, W // 2 + 180, 1420
        if k > 0:
            d.line((x0, y0, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k), fill=RED + (255,), width=7)
    return put(g, lay, 1.0)


def caption(img, t):
    if C.FREEZE[0] <= t <= C.FREEZE[1]:
        return img
    lay = layer()
    d = ImageDraw.Draw(lay)
    for a, b, who, text in C.LINES:
        if a <= t <= b:
            f = font(64)
            lines = wrap(d, text, f, W - 140)
            base = 1600 - 42 * (len(lines) - 1)
            rtl(d, (W // 2, base - 88), C.NAMES[who], font(42), COL[who], 6)
            for k, ln in enumerate(lines):
                rtl(d, (W // 2, base + k * 84), ln, f, WHT, 9)
    return put(img, lay, 1.0)


def end_card(t):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    a = min(1.0, t / 0.8)
    f = font(80)
    lines = C.QUESTION.split("\n")
    y0 = H // 2 - 60 * (len(lines) - 1)
    c = int(255 * a)
    for k, ln in enumerate(lines):
        d.text((W // 2, y0 + k * 120), ln, font=f, fill=(c, c, c), anchor="mm", direction="rtl", language="fa")
    d.text((W // 2, y0 - 190), "؟", font=font(140), fill=(int(255 * a), int(214 * a), int(60 * a)), anchor="mm")
    return img


# ------------------------------------------------------------------ the timeline of graphics
MAHSA_NOTES = [(23.0, "کتابخونه تا خوابگاه: ۴۰۰ متر", WHT), (23.9, "بارون از ساعت ۲۳:۵۵ شروع شد", WHT),
               (24.8, "دویدن زیر بارون = خیسِ خیس", YEL)]
RE_NOTES = [(48.4, "بازیِ امشب: ۲۳:۰۰ تا ۰۰:۵۰", WHT), (48.9, "نتیجه: ۲-۱", GRN), (49.4, "گل در دقیقه‌ی ۹۰", GRN)]
AR_NOTES = [(61.0, "هدفون؟ نه رو سرش، نه دور گردنش", WHT), (61.9, "چرا دست راستش رو قایم کرد؟", YEL)]
MA2_NOTES = [(77.0, "کفشِ خشک = بعد از بارون اومده", WHT), (78.0, "دروغش برای ساعت ورود بود", YEL),
             (79.2, "نه برای پشت‌بام", GRN)]


def graphics(img, t, img_at):
    img = img.convert("RGBA")
    img = rain(img, t)
    img = location_card(img, t)
    img = suspect_cards(img, t)
    img = notebook(img, t, 22.8, 29.2, MAHSA_NOTES, "حساب کتاب:", y0=520)
    img = circle(img, t, 26.0, 29.2, SHOE_XY, SHOE_R, "کفش‌هاش خشکه!", ly=SHOE_XY[1] + SHOE_R + 70)
    img = notebook(img, t, 48.2, 51.6, RE_NOTES, "چک کردم:", y0=1230)   # below his face, after his line
    img = stamp(img, t, 50.0, 51.6, "راست می‌گه", GRN, y=1420, angle=6, size=100)
    img = circle(img, t, 59.8, 62.4, POCKET_XY, 150, "جیب؟", YEL)
    img = notebook(img, t, 60.8, 63.2, AR_NOTES, "یه چیزی درست نیست:", y0=520)
    img = notebook(img, t, 76.8, 80.9, MA2_NOTES, "مهسا:", y0=520)
    img = circle(img, t, 92.7, 95.0, PALM_XY, PALM_R, "رنگ سبز!", RED)
    img = meter(img, t)
    img = stamp(img, t, 107.6, C.END, "پرونده بسته شد", RED, y=900, angle=-7)
    return img


# ------------------------------------------------------------------ frames
_cache = {}


def src_path(f):
    for g in (f, f - 1, f - 2, f - 3):
        p = os.path.join(SRC, f"f_{g:04d}.jpg")
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f)


def picture(t):
    """the rendered picture at film time t, upscaled (the freeze holds one frame)"""
    if C.FREEZE[0] <= t <= C.FREEZE[1]:
        t = FREEZE_SRC
    p = src_path(int(round(t * FPS)) + 1)
    if p not in _cache:
        if len(_cache) > 40:
            _cache.clear()
        _cache[p] = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
    return _cache[p]


def frame(t):
    if 95.0 <= t <= 99.0:
        img = flashback(picture, t)
    else:
        img = picture(t).convert("RGBA")
    if 94.75 <= t <= 95.2 or 98.85 <= t <= 99.15:
        img = rewind_glitch(img, t, 94.0, 100.0)
    img = graphics(img, t, picture)
    img = freeze_fx(img, t, picture)
    fade = min(1.0, max(0.0, (C.END - t) / 0.6))
    out = img.convert("RGB")
    if fade < 1:
        out = Image.blend(Image.new("RGB", out.size), out, fade)
    return out


def encode(pattern, out, audio=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    return out


def main():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n_pic = int(C.END * FPS)
    total = n_pic + int(CARD * FPS)
    for i in range(total):
        t = i / FPS
        if i < n_pic:
            img = frame(t)
            g = img.copy()
            overlay(g, C.TITLE, t).save(os.path.join(TMP, f"n_{i:04d}.jpg"), quality=90)
            img = caption(img.convert("RGBA"), t).convert("RGB")
        else:
            img = end_card(t - C.END)
            overlay(img.copy(), C.TITLE, t).save(os.path.join(TMP, f"n_{i:04d}.jpg"), quality=90)
        overlay(img, C.TITLE, t).save(os.path.join(TMP, f"c_{i:04d}.jpg"), quality=90)
        if i % 240 == 0:
            print("post", i, "/", total, flush=True)
    c = encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(TMP, "c.mp4"))
    jobs = [("captions", c, None)]
    for name, wav in (("sfx", "fx.wav"), ("voice", "mix.wav")):
        if os.path.exists(os.path.join(HERE, wav)) and (name != "voice" or VOICE):
            v = encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(TMP, f"{name}.mp4"), os.path.join(HERE, wav))
            hs = encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(TMP, f"n_{name}.mp4"), os.path.join(HERE, wav))
            jobs.append((name, v, hs))
    nc = encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(TMP, "n.mp4"))
    for name, v, hs in jobs:
        prepend_hook(v, HOOK_T, os.path.join(OUT, f"liar_{name}.mp4"), C.TITLE, C.HOOK_SUB, hook_src=hs or nc)
    shutil.rmtree(TMP, ignore_errors=True)
    print("done")


VOICE = "--voice" in sys.argv
if __name__ == "__main__":
    if "--still" in sys.argv:
        os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
        for tt in [float(v) for v in sys.argv[sys.argv.index("--still") + 1].split(",")]:
            img = caption(frame(tt).convert("RGBA"), tt).convert("RGB")
            overlay(img, C.TITLE, tt).save(os.path.join(HERE, "test", f"p_{tt:06.2f}.jpg"), quality=88)
    else:
        main()
