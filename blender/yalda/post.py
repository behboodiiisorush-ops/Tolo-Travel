"""Post for «شبی که صبح نشد» (captions.py): night grade, the phone UI drawn on the phone in my hand (screen_corners.json
from film.py), motion graphics (title, rule notifications from «ناشناس», clock, clock running back, call card, Hafez verse
word by word, white flash, morning card), Persian captions, brand on every frame, question card; then the 4 s hook.
    ../cast/... frames in frames/f_0001.png ...      python3 post.py [--still t1,t2]   (stills -> test/p_<t>.jpg)
    out/yalda_silent.mp4 / out/yalda_final.mp4 (sound.py first for the final)
"""
import json, math, os, random, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import captions as C  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
import brand  # noqa: E402
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
SRC, TMP, OUT = os.path.join(HERE, "frames"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
SENDER = "ناشناس"
COL = {"me": (150, 200, 255), "mahsa": (255, 150, 200), "kian": (255, 120, 110), "mom": (255, 205, 120),
       "arin": (255, 225, 100), "kazemi_door": (200, 200, 210), "kazemi_phone": (170, 220, 170)}
GOLD = (236, 196, 110)
RED = (215, 30, 40)
_fc = {}


def font(s):
    if s not in _fc:
        _fc[s] = ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]


def fa(d, xy, text, f, fill, **kw):
    d.text(xy, text, font=f, fill=fill, direction="rtl", language="fa", **kw)


def fdig(s):
    return "".join("۰۱۲۳۴۵۶۷۸۹"[int(c)] if c.isdigit() else c for c in str(s))


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def spring(u):
    """0..1 -> overshooting ease (banner slide-in)"""
    u = max(0.0, min(1.0, u))
    return 1 - math.exp(-6 * u) * math.cos(9 * u)


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f, direction="rtl", language="fa") > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


def clock_min(t):
    m = 23 * 60 + 58 + seg(t, 0.0, 4.4)
    m -= 19 * seg(t, *C.CLOCK_BACK)
    if t >= C.MORNING:
        m = 7 * 60 + 10 + (t - C.MORNING) / 60
    return m


def hhmm(m):
    m = int(m) % (24 * 60)
    return fdig(f"{m // 60:02d}:{m % 60:02d}")


def typed(text, u):
    n = int(len(text) * max(0.0, min(1.0, u)))
    return text[:n]


# ------------------------------------------------------------------ grade + vignette (no fisheye: a normal camera)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r2 = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (W / 2)) ** 2
VIG = (1.0 - 0.3 * np.clip(r2 / 1.9, 0, 1) ** 1.4)[..., None]


def grade(img, t):
    a = np.asarray(img, dtype=np.float32)
    lum = a.mean(axis=2, keepdims=True) / 255
    if t < C.MORNING:            # night: cool shadows, warm candle highlights kept
        a = a * (0.93 + 0.07 * lum) + (1 - lum) * np.array([4, 3, 12])
    else:                        # morning: pale, cold, slightly washed
        a = a * 0.92 + np.array([14, 16, 20])
    return Image.fromarray(np.clip(a * VIG, 0, 255).astype(np.uint8))


# ------------------------------------------------------------------ the phone UI (drawn flat, then warped onto the phone)
SW, SH = 540, 1130


def msg_state(t):
    """(index of the newest visible rule, its typing progress) or None"""
    cur = None
    for i, (a, b, n, text) in enumerate(C.MSGS):
        if t >= a - 0.7:
            cur = (i, seg(t, a, a + 1.6))
    return cur


def avatar(d, cx, cy, r):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(38, 38, 44))
    d.ellipse((cx - r * 0.38, cy - r * 0.55, cx + r * 0.38, cy + r * 0.2), fill=(70, 70, 78))
    d.pieslice((cx - r * 0.75, cy + r * 0.15, cx + r * 0.75, cy + r * 1.3), 180, 360, fill=(70, 70, 78))
    fa(d, (cx, cy - r * 0.15), "؟", font(int(r * 0.9)), (210, 30, 40), anchor="mm")


def screen_ui(t):
    img = Image.new("RGB", (SW, SH), (12, 13, 18))
    d = ImageDraw.Draw(img)
    st = msg_state(t)
    in_msg = any(a - 0.7 <= t <= b + 0.7 for a, b, _, _ in C.MSGS)
    if C.CALL[0] - 0.8 <= t <= C.CALL[1] + 0.5:                       # calling Mr Kazemi
        img.paste((22, 26, 30), (0, 0, SW, SH))
        fa(d, (SW // 2, 300), "آقای کاظمی", font(62), (255, 255, 255), anchor="mm")
        con = t >= 48.6
        sub = ("در حال اتصال" + "." * (1 + int(t * 2) % 3)) if not con else fdig(f"۰۰:{int(t - 48.6):02d}")
        fa(d, (SW // 2, 380), sub, font(36), (190, 200, 190), anchor="mm")
        d.ellipse((SW // 2 - 80, 120 + 440, SW // 2 + 80, 120 + 600), fill=(60, 64, 70))
        fa(d, (SW // 2, 640), "ک", font(90), (230, 230, 230), anchor="mm")
        d.ellipse((SW // 2 - 60, 900, SW // 2 + 60, 1020), fill=(220, 40, 50))
        return img
    if in_msg and st:                                                   # the chat with «ناشناس»
        d.rectangle((0, 0, SW, 150), fill=(26, 28, 36))
        avatar(d, SW - 80, 82, 46)
        fa(d, (SW - 146, 62), SENDER, font(40), (240, 240, 245), anchor="rm")
        fa(d, (SW - 146, 112), "آنلاین", font(26), (90, 200, 120), anchor="rm")
        fa(d, (40, 82), "›", font(56), (200, 200, 210), anchor="lm")
        i_new, u = st
        y = SH - 40
        for i in range(i_new, -1, -1):                                  # newest at the bottom, older above
            a, b, n, text = C.MSGS[i]
            body = text if i < i_new else typed(text, u)
            head = "قانون " + fdig(n)
            f = font(34)
            lines = wrap(d, body, f, SW - 150) if body else [""]
            bh = 70 + 44 * len(lines) + 40
            y0 = y - bh
            glow = i == i_new and t < b
            d.rounded_rectangle((30, y0, SW - 60, y), 26, fill=(44, 18, 22) if glow else (34, 34, 42))
            fa(d, (SW - 86, y0 + 38), head, font(36), (235, 45, 55), anchor="rm")
            for k, ln in enumerate(lines):
                fa(d, (SW - 86, y0 + 92 + 44 * k), ln, f, (240, 240, 244), anchor="rm")
            fa(d, (54, y - 26), hhmm(clock_min(a)), font(22), (150, 150, 160), anchor="lm")
            y = y0 - 26
            if y < 200:
                break
        if u < 1 and t < C.MSGS[i_new][1]:                              # «typing…» dots under the header
            dots = "." * (1 + int(t * 4) % 3)
            fa(d, (SW - 146, 112), "در حال نوشتن" + dots, font(26), (90, 200, 120), anchor="rm",)
        return img
    # lock screen: big time, the date of the longest night
    m = clock_min(t)
    fa(d, (SW // 2, 230), hhmm(m), font(130), (235, 238, 245), anchor="mm")
    fa(d, (SW // 2, 340), "شب یلدا" if t < C.MORNING else "صبح", font(36), (190, 195, 205), anchor="mm")
    if t >= C.MSGS[0][0]:
        y0 = 450
        d.rounded_rectangle((34, y0, SW - 34, y0 + 120), 28, fill=(36, 38, 46))
        avatar(d, SW - 88, y0 + 60, 34)
        fa(d, (SW - 140, y0 + 40), SENDER, font(30), (230, 230, 236), anchor="rm")
        last = max(n for a, b, n, _ in C.MSGS if t >= a)
        fa(d, (SW - 140, y0 + 84), "قانون " + fdig(last), font(28), (230, 60, 70), anchor="rm")
    return img


def persp_coeffs(src, dst):
    """coeffs for Image.transform(PERSPECTIVE): maps output (dst) points to input (src) points"""
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


CORNERS = {}
if os.path.exists(os.path.join(HERE, "screen_corners.json")):
    CORNERS = {int(k): v for k, v in json.load(open(os.path.join(HERE, "screen_corners.json"))).items()}


def phone_screen(img, f, t):
    c = CORNERS.get(f)
    if not c:
        return img
    dst = [(x * W, y * H) for x, y in c]
    ui = screen_ui(t)
    co = persp_coeffs([(0, 0), (SW, 0), (SW, SH), (0, SH)], dst)
    warped = ui.transform((W, H), Image.PERSPECTIVE, co, Image.BICUBIC)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(dst, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.2))
    bright = 0.55 + 0.45 * max(seg(t, a - 0.7, a - 0.2) * (1 - seg(t, b + 0.2, b + 0.7)) for a, b, _, _ in C.MSGS)
    if C.CALL[0] - 0.8 <= t <= C.CALL[1] + 0.5:
        bright = 0.9
    warped = Image.eval(warped, lambda v: int(v * bright))
    img.paste(warped, (0, 0), mask)
    return img


# ------------------------------------------------------------------ motion graphics on top
def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def comp(img, ov):
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


SEEDS = [(random.Random(k).uniform(80, W - 80), random.Random(k + 99).uniform(-400, 0),
          random.Random(k + 7).uniform(260, 520), random.Random(k + 3).uniform(9, 17)) for k in range(46)]


def mg_title(img, t):
    if t > 3.4:
        return img
    ov = layer()
    d = ImageDraw.Draw(ov)
    a = min(1.0, t / 0.5, (3.4 - t) / 0.5)
    for x, y0, v, r in SEEDS:                                           # pomegranate seeds falling through the title
        y = y0 + v * t + 300
        d.ellipse((x - r, y - r * 1.3, x + r, y + r * 1.3), fill=(200, 20, 40, int(220 * a)))
        d.ellipse((x - r * 0.4, y - r * 0.8, x, y - r * 0.2), fill=(255, 160, 170, int(160 * a)))
    s = 1.0 + 0.04 * t
    f = font(int(118 * s))
    glow = layer()
    gd = ImageDraw.Draw(glow)
    fa(gd, (W // 2, 760), C.TITLE, f, (220, 40, 50, int(255 * a)), anchor="mm")
    ov = Image.alpha_composite(ov, glow.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(ov)
    fa(d, (W // 2, 760), C.TITLE, f, (255, 240, 225, int(255 * a)), anchor="mm", stroke_width=5,
       stroke_fill=(60, 0, 8, int(255 * a)))
    wl = int(420 * seg(t, 0.4, 1.4))
    d.rectangle((W // 2 - wl, 862, W // 2 + wl, 868), fill=GOLD + (int(230 * a),))
    fa(d, (W // 2, 930), "بلندترین شبِ سال", font(48), GOLD + (int(255 * seg(t, 0.8, 1.6) * a),), anchor="mm")
    return comp(img, ov)


def notification(img, t):
    for a, b, n, text in C.MSGS:
        if not (a <= t <= b):
            continue
        u_in = spring((t - a) / 0.6)
        u_out = seg(t, b - 0.35, b)
        ov = layer()
        x0, x1, h = 44, W - 44, 260
        y0 = int(-h - 40 + (h + 340) * u_in - (h + 390) * u_out)
        sx = int(7 * math.sin(t * 55) * (1 - seg(t, a + 0.3, a + 0.9)))        # a short shake as it lands
        pulse = 0.5 + 0.5 * math.sin((t - a) * 6)
        g = layer()
        ImageDraw.Draw(g).rounded_rectangle((x0 + sx - 8, y0 - 8, x1 + sx + 8, y0 + h + 8), 46,
                                            fill=(220, 20, 30, int(90 + 90 * pulse)))
        ov = Image.alpha_composite(ov, g.filter(ImageFilter.GaussianBlur(18)))
        d = ImageDraw.Draw(ov)
        d.rounded_rectangle((x0 + sx, y0, x1 + sx, y0 + h), 40, fill=(18, 18, 24, 240))
        avatar(d, x1 + sx - 74, y0 + 66, 40)
        fa(d, (x1 + sx - 134, y0 + 50), SENDER, font(40), (240, 240, 245, 255), anchor="rm")
        fa(d, (x1 + sx - 134, y0 + 92), "پیام جدید", font(28), (150, 150, 160, 255), anchor="rm")
        fa(d, (x0 + sx + 40, y0 + 52), hhmm(clock_min(a)), font(30), (150, 150, 160, 255), anchor="lm")
        fa(d, (x1 + sx - 44, y0 + 150), "قانون " + fdig(n), font(54), (240, 45, 55, 255), anchor="rm")
        body = typed(text, seg(t, a + 0.3, a + 1.8))
        lines = wrap(d, text, font(42), x1 - x0 - 90)
        shown, left = [], len(body)
        for ln in lines:
            shown.append(ln[:max(0, left)])
            left -= len(ln) + 1
        for k, ln in enumerate(shown):
            fa(d, (x1 + sx - 44, y0 + 212 + 50 * k), ln, font(42), (245, 245, 248, 255), anchor="rm")
        img = comp(img, ov)
    return img


def mg_clock(img, t):
    for item in C.MG:
        a, b, kind = item[0], item[1], item[2]
        if kind not in ("clock", "clock_back") or not (a <= t <= b + 0.4):
            continue
        u = min(1.0, (t - a) / 0.3, (b + 0.4 - t) / 0.4)
        ov = layer()
        d = ImageDraw.Draw(ov)
        cx, cy, R = W // 2, 470, 150
        back = kind == "clock_back"
        g = layer()
        ImageDraw.Draw(g).ellipse((cx - R - 20, cy - R - 20, cx + R + 20, cy + R + 20),
                                  fill=((220, 20, 30) if back else (240, 200, 120)) + (int(120 * u),))
        ov = Image.alpha_composite(ov, g.filter(ImageFilter.GaussianBlur(24)))
        d = ImageDraw.Draw(ov)
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(14, 14, 18, int(225 * u)), outline=GOLD + (int(255 * u),),
                  width=6)
        m = clock_min(t)
        for k in range(12):
            an = k / 12 * 2 * math.pi
            d.line((cx + (R - 22) * math.sin(an), cy - (R - 22) * math.cos(an), cx + (R - 8) * math.sin(an),
                    cy - (R - 8) * math.cos(an)), fill=GOLD + (int(255 * u),), width=4)
        for frac, L, wd in (((m % 60) / 60, R - 30, 6), (((m / 60) % 12) / 12, R - 62, 9)):
            an = frac * 2 * math.pi
            d.line((cx, cy, cx + L * math.sin(an), cy - L * math.cos(an)), fill=(245, 240, 230, int(255 * u)), width=wd)
        if back:                                                         # rewinding arrows round the clock
            for k in range(3):
                an0 = -t * 7 + k * 2.09
                pts = [(cx + (R + 40) * math.sin(an0 + j * 0.06), cy - (R + 40) * math.cos(an0 + j * 0.06)) for j in range(10)]
                d.line(pts, fill=(235, 40, 50, int(230 * u)), width=8)
            jit = int(6 * math.sin(t * 40))
            fa(d, (cx + jit, cy + R + 90), hhmm(m), font(92), (240, 50, 60, int(255 * u)), anchor="mm",
               stroke_width=4, stroke_fill=(0, 0, 0, int(255 * u)))
            fa(d, (cx, cy + R + 170), "زمان داره برمی‌گرده!", font(46), (255, 255, 255, int(255 * u)), anchor="mm",
               stroke_width=4, stroke_fill=(0, 0, 0, int(255 * u)))
        else:
            fa(d, (cx, cy + R + 90), hhmm(m), font(92), (250, 240, 225, int(255 * u)), anchor="mm",
               stroke_width=4, stroke_fill=(0, 0, 0, int(255 * u)))
        img = comp(img, ov)
    return img


def mg_call(img, t):
    a, b = C.CALL
    if not (a <= t <= b + 0.4):
        return img
    u_in = spring((t - a) / 0.6)
    u_out = seg(t, b, b + 0.4)
    ov = layer()
    d = ImageDraw.Draw(ov)
    x0, x1, h = 44, W - 44, 230
    y0 = int(-h + (h + 250) * u_in - (h + 300) * u_out)
    d.rounded_rectangle((x0, y0, x1, y0 + h), 44, fill=(22, 28, 26, 240))
    d.ellipse((x1 - 150, y0 + 45, x1 - 40, y0 + 155), fill=(60, 70, 66, 255))
    fa(d, (x1 - 95, y0 + 98), "ک", font(64), (235, 235, 235, 255), anchor="mm")
    fa(d, (x1 - 175, y0 + 70), "آقای کاظمی", font(54), (255, 255, 255, 255), anchor="rm")
    con = t >= 48.6
    sub = ("در حال تماس" + "." * (1 + int(t * 2) % 3)) if not con else "وصل شد · " + fdig(f"۰۰:{int(t - 48.6):02d}")
    fa(d, (x1 - 175, y0 + 140), sub, font(36), (160, 220, 170, 255), anchor="rm")
    if con:                                                             # his voice: level bars
        for k in range(14):
            v = abs(math.sin(t * 9 + k * 1.3)) * (0.4 + 0.6 * abs(math.sin(t * 3.1 + k)))
            hh = int(10 + 60 * v)
            x = x0 + 50 + k * 22
            d.rounded_rectangle((x, y0 + 115 - hh // 2, x + 12, y0 + 115 + hh // 2), 6, fill=(120, 220, 140, 255))
    d.ellipse((x0 + 360, y0 + 70, x0 + 450, y0 + 160), fill=(220, 40, 50, 255))
    if t >= 49.0:                                                        # the twist, spelled out
        u2 = seg(t, 49.0, 49.6)
        fa(d, (W // 2, y0 + h + 90), "اون الان مشهده...", font(58), (255, 230, 120, int(255 * u2)), anchor="mm",
           stroke_width=5, stroke_fill=(0, 0, 0, int(255 * u2)))
        fa(d, (W // 2, y0 + h + 170), "پس کی پشتِ دره؟", font(64), (240, 50, 60, int(255 * seg(t, 51.5, 52.1))),
           anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0, int(255 * seg(t, 51.5, 52.1))))
    return comp(img, ov)


VERSE = [C.LINES[9][3].split("...")[0].strip(), C.LINES[9][3].split("...")[1].strip()]


def mg_verse(img, t):
    a, b = 66.0, 73.4
    if not (a <= t <= b):
        return img
    out = seg(t, b - 0.5, b)
    ov = layer()
    d = ImageDraw.Draw(ov)
    d.rectangle((0, 1180, W, 1560), fill=(0, 0, 0, int(120 * (1 - out) * seg(t, a, a + 0.4))))
    words = VERSE[0].split() + ["|"] + VERSE[1].split()
    n = len(words) - 1
    for row, text in enumerate(VERSE):
        ws = text.split()
        f = font(60)
        k0 = 0 if row == 0 else len(VERSE[0].split())
        shown = []
        for j, w in enumerate(ws):
            k = k0 + j
            tw = a + 0.3 + (b - a - 1.4) * k / n
            al = seg(t, tw, tw + 0.5) * (1 - out)
            shown.append((w, al))
        full = " ".join(w for w, _ in shown)
        y = 1290 + row * 130
        g = layer()
        gd = ImageDraw.Draw(g)
        x_right = W // 2 + d.textlength(full, font=f, direction="rtl", language="fa") / 2
        x = x_right
        for w, al in shown:                                              # right to left, word by word, gold with a glow
            ww = d.textlength(w, font=f, direction="rtl", language="fa")
            dy = int(18 * (1 - al))
            fa(gd, (x, y + dy), w, f, (255, 170, 60, int(200 * al)), anchor="rm")
            fa(d, (x, y + dy), w, f, GOLD + (int(255 * al),), anchor="rm", stroke_width=3,
               stroke_fill=(40, 20, 0, int(255 * al)))
            x -= ww + d.textlength(" ", font=f)
        ov = Image.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)), ov)
        d = ImageDraw.Draw(ov)
    fa(d, (W // 2, 1210), "— فالِ حافظ —", font(36), (220, 200, 160, int(220 * seg(t, a, a + 0.6) * (1 - out))),
       anchor="mm")
    return comp(img, ov)


def mg_white(img, t):
    a, b = C.WHITE
    if not (a - 0.3 <= t <= b + 1.2):
        return img
    if t <= b - 0.3:
        u = seg(t, a - 0.3, a + 1.0)
    else:
        u = 1 - seg(t, b - 0.3, b + 1.2)
    if u <= 0:
        return img
    wh = Image.new("RGB", (W, H), (255, 252, 246))
    return Image.blend(img, wh, min(1.0, u))


def mg_time(img, t):
    a, b = 90.6, 94.0
    if not (a <= t <= b):
        return img
    u = seg(t, a, a + 0.6) * (1 - seg(t, b - 0.5, b))
    ov = layer()
    d = ImageDraw.Draw(ov)
    wl = int(260 * u)
    d.rectangle((W // 2 - wl, 470, W // 2 + wl, 474), fill=(255, 255, 255, int(220 * u)))
    fa(d, (W // 2 + int(40 * (1 - u)), 400), "صبح · " + fdig("۷:۱۰"), font(84), (255, 255, 255, int(255 * u)),
       anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0, int(160 * u)))
    fa(d, (W // 2, 540), "شب تموم شد... ولی نه برای همه", font(40), (235, 235, 240, int(230 * seg(t, a + 0.6, a + 1.3) * u)),
       anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0, int(160 * u)))
    return comp(img, ov)


def caption(img, t):
    d = ImageDraw.Draw(img)
    for i, (a, b, who, text) in enumerate(C.LINES):
        if i == 9 or not (a <= t <= b):                                 # the verse is the gold motion graphic
            continue
        f, fs = font(66), font(40)
        lines = wrap(d, text, f, W - 170)
        y = 1560 - 42 * (len(lines) - 1)
        fa(d, (W // 2, y - 80), C.NAMES[who], fs, COL[who], anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        for k, ln in enumerate(lines):
            fa(d, (W // 2, y + k * 84), ln, f, (255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))


def question_card(t):
    img = Image.new("RGB", (W, H), (6, 6, 10))
    ov = layer()
    d = ImageDraw.Draw(ov)
    for x, y0, v, r in SEEDS[:24]:
        y = (y0 + v * 0.5 * t + 200) % H
        d.ellipse((x - r * 0.6, y - r * 0.8, x + r * 0.6, y + r * 0.8), fill=(170, 15, 30, 150))
    u = seg(t, 0, 0.9)
    fa(d, (W // 2, H // 2 - 60), "اونی که صبح برگشت...", font(80), (255, 255, 255, int(255 * u)), anchor="mm")
    fa(d, (W // 2, H // 2 + 60), "واقعاً مامان بود؟", font(96), (230, 40, 50, int(255 * seg(t, 0.7, 1.5))), anchor="mm")
    fa(d, (W // 2, H // 2 + 200), C.TITLE, font(42), GOLD + (int(220 * seg(t, 1.2, 2.0)),), anchor="mm")
    return comp(img, ov)


def frame_img(i):
    t = i / FPS
    n_film = int(round(C.FILM_END * FPS)) + 1
    if i < n_film:
        f = i + 1
        k = f
        while k > 1 and not os.path.exists(os.path.join(SRC, f"f_{k:04d}.png")):
            k -= 1
        img = Image.open(os.path.join(SRC, f"f_{k:04d}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
        img = grade(img, t)
        img = phone_screen(img, f, t)
        fade = min(1.0, t / 0.4, (C.FILM_END - t) / 0.6)
        if fade < 1:
            img = Image.blend(Image.new("RGB", img.size), img, max(0.0, fade))
        img = mg_white(img, t)
        img = mg_title(img, t)
        img = mg_clock(img, t)
        img = notification(img, t)
        img = mg_call(img, t)
        img = mg_verse(img, t)
        img = mg_time(img, t)
        caption(img, t)
    else:
        img = question_card(t - C.FILM_END - 0.2)
    return brand.overlay(img, C.TITLE, t)


def frame(i):
    out = os.path.join(TMP, f"c_{i:05d}.jpg")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return
    img = frame_img(i)
    img.save(out + ".tmp.jpg", quality=92)
    os.replace(out + ".tmp.jpg", out)


def encode(pattern, out, audio=None):
    a = ["-i", audio, "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-shortest"] if audio else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern] + a + ["-c:v", "libx264",
                    "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    print(out)
    return out


def main():
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    from multiprocessing import Pool
    with Pool(os.cpu_count()) as pool:
        pool.map(frame, range(int(C.END * FPS)), chunksize=8)
    body = {"silent": encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(OUT, "body_silent.mp4"))}
    mix = os.path.join(OUT, "yalda_mix.wav")
    if os.path.exists(mix):
        body["final"] = encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(OUT, "body_final.mp4"), mix)
    for k, v in body.items():
        brand.prepend_hook(v, C.HOOK, os.path.join(OUT, f"yalda_{k}.mp4"), C.TITLE, "باز کن مادر... سرده")


if __name__ == "__main__":
    if "--still" in sys.argv:
        os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
        for tt in [float(v) for v in sys.argv[sys.argv.index("--still") + 1].split(",")]:
            frame_img(int(round(tt * FPS))).save(os.path.join(HERE, "test", f"p_{tt:06.2f}.jpg"), quality=88)
    else:
        main()
