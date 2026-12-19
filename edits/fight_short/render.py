# Vertical fight Short: upscaled sparring in the middle, live strike-power HUD, replays, end card.
# usage: python3 render.py START END  -> writes raw frames to stdout (1080x1920 bgr24)
import sys, math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from timeline import TL, NF, HITS, EST, BEST, STRIKES_SRC, NAME, SLOW_HITS, FPS

W, H = 1080, 1920
PY = 285                     # top of the video panel
PW, PH = 1080, 1350
ORANGE = (255, 122, 26)      # rgb
F_ANTON = 'fonts/Anton-Regular.ttf'
F_FA = 'fonts/Vazirmatn-FD-ExtraBold.ttf'
F_INTER = 'fonts/Inter.ttf'
FA_DIG = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')


def fa(n):
    return f'{n:,}'.replace(',', '٬').translate(FA_DIG)


@functools.lru_cache(None)
def font(path, size):
    return ImageFont.truetype(path, size)


@functools.lru_cache(4096)
def text_img(txt, path, size, color=(255, 255, 255), stroke=0, scolor=(0, 0, 0)):
    """RGBA numpy image of a text line (cached)."""
    f = font(path, size)
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    b = d.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    im = Image.new('RGBA', (b[2] - b[0] + 8, b[3] - b[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - b[0], 4 - b[1]), txt, font=f, fill=color + (255,),
                            stroke_width=stroke, stroke_fill=scolor + (255,))
    return np.array(im)


def paste(canvas, rgba, cx, cy, scale=1.0, alpha=1.0, anchor='c'):
    """alpha-blend rgba (RGB order) onto bgr canvas; cx,cy = centre (or left/right edge by anchor)."""
    if alpha <= 0.01 or scale <= 0.02:
        return
    im = rgba
    if abs(scale - 1) > 0.01:
        im = cv2.resize(im, (max(1, int(im.shape[1] * scale)), max(1, int(im.shape[0] * scale))),
                        interpolation=cv2.INTER_LINEAR)
    h, w = im.shape[:2]
    x0 = int(cx - w / 2) if anchor == 'c' else (int(cx) if anchor == 'l' else int(cx - w))
    y0 = int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(canvas.shape[1], x0 + w), min(canvas.shape[0], y0 + h)
    if xa >= xb or ya >= yb:
        return
    sub = im[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32)
    a = sub[..., 3:4] / 255 * alpha
    rgb = sub[..., 2::-1]
    canvas[ya:yb, xa:xb] = (canvas[ya:yb, xa:xb] * (1 - a) + rgb * a).astype(np.uint8)


def rect(canvas, x0, y0, x1, y1, color_bgr, alpha=1.0):
    x0, y0, x1, y1 = [int(v) for v in (x0, y0, x1, y1)]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(canvas.shape[1], x1), min(canvas.shape[0], y1)
    if x1 <= x0 or y1 <= y0:
        return
    s = canvas[y0:y1, x0:x1]
    s[:] = (s * (1 - alpha) + np.array(color_bgr, np.float32) * alpha).astype(np.uint8)


def pill(txt, size=50, fg=(255, 255, 255), bg=ORANGE, padx=34, pady=10, path=F_FA):
    t = text_img(txt, path, size, fg)
    h, w = t.shape[0] + 2 * pady, t.shape[1] + 2 * padx
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=bg + (255,))
    a = np.array(im)
    ti = t.astype(np.float32); al = ti[..., 3:4] / 255
    reg = a[pady:pady + t.shape[0], padx:padx + t.shape[1]].astype(np.float32)
    reg[..., :3] = reg[..., :3] * (1 - al) + ti[..., :3] * al
    a[pady:pady + t.shape[0], padx:padx + t.shape[1]] = reg.astype(np.uint8)
    return a


pill = functools.lru_cache(256)(pill)


# ---- source frames -------------------------------------------------------------------
import json, os
CX = {int(k): v for k, v in json.load(open('cache/cx.json')).items()}
TRK = {int(k): v for k, v in json.load(open('cache/track.json')).items()}


def hmask(n):
    # union of the human-only mask and the general mask: never darken a fighter
    out = None
    for d_ in ('hmask', 'mask'):
        p = f'cache/{d_}/{n:04d}.png'
        if os.path.exists(p):
            m = cv2.imread(p, 0).astype(np.float32) / 255
            out = m if out is None else np.maximum(out, m)
    return out


@functools.lru_cache(8)
def up_frame(n):
    """upscaled crop with the wall behind the fighters darkened and blurred (hides the gym banner)."""
    im = cv2.resize(cv2.imread(f'cache/up/{n:04d}.jpg'), (PW, PH), interpolation=cv2.INTER_AREA).astype(np.float32)
    x0 = int(round(CX[n] - 144))
    mm = hmask(n)
    for dn in (-2, -1, 1, 2):
        q = hmask(n + dn)
        if q is not None:
            mm = np.maximum(mm, q)
    pm = (mm[:, x0:x0 + 288] > 0.3).astype(np.uint8)
    pm = cv2.dilate(pm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    pm = cv2.GaussianBlur(pm.astype(np.float32), (0, 0), 4)
    ft = TRK[n][2]
    wall = np.zeros((360, 288), np.float32); wall[:ft + 6] = 1
    wall = cv2.GaussianBlur(wall, (0, 0), 4)
    k = np.clip(wall * (1 - pm), 0, 1)
    k = cv2.resize(k, (PW, PH), interpolation=cv2.INTER_LINEAR)[..., None]
    lo = cv2.resize(im, (288, 360), interpolation=cv2.INTER_AREA)
    bl = cv2.GaussianBlur(lo, (0, 0), 11)
    g = bl.mean(2, keepdims=True)
    bl = cv2.resize((bl * .3 + g * .7) * .26, (PW, PH), interpolation=cv2.INTER_LINEAR)
    return im * (1 - k) + bl * k


def panel_img(src):
    a = int(math.floor(src)); t = src - a
    if t < 0.02:
        return up_frame(a)
    return up_frame(a) * (1 - t) + up_frame(a + 1) * t


# ---- energy from hits ---------------------------------------------------------------
HIT_AT = {of: k for of, k in HITS}


def energy(f):
    e = 0.0
    for of, k in HITS:
        d = f - of
        if 0 <= d < 14:
            strong = EST[k]['F'] / 5500
            e = max(e, strong * math.exp(-d / 3.2))
    for of, k, part in SLOW_HITS:
        d = f - of
        if 0 <= d < 30 and part != 'hook':
            e = max(e, 1.1 * math.exp(-d / 7))
        if 0 <= d < 20 and part == 'hook':
            e = max(e, .8 * math.exp(-d / 6))
    return e


def last_hit(f):
    """index in HITS of the latest hit at or before f (normal speed parts)."""
    r = -1
    for i, (of, k) in enumerate(HITS):
        if of <= f:
            r = i
    return r


def ease_out(x):
    x = min(1, max(0, x)); return 1 - (1 - x) ** 3


def back_out(x):
    x = min(1, max(0, x)); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


rng = np.random.default_rng(7)
SHAKE = rng.normal(size=(NF + 10, 2))


# ---- HUD pieces ---------------------------------------------------------------------
def top_band(c, f, part):
    paste(c, text_img('KYOKUSHIN', F_ANTON, 92, (255, 255, 255)), W / 2 - 112, 92)
    paste(c, text_img('KARATE', F_ANTON, 92, ORANGE), W / 2 + 228, 92)
    sub = {'hook': 'قدرت این ضربه چقدره؟', 'replay1': 'اسلوموشن · قوی‌ترین ضربه',
           'replay2': 'اسلوموشن · دوباره ببین', 'end': 'جمع‌بندی مبارزه'}.get(part, 'اسپارینگ · قدرت هر ضربه (تخمینی)')
    paste(c, text_img(sub, F_FA, 46, (235, 235, 235)), W / 2, 205)


def bottom_band(c, f, part):
    i = last_hit(f)
    count = i + 1
    best_f = max([EST[HITS[j][1]]['F'] for j in range(count)], default=0)
    y = PY + PH
    # count (right side, RTL label)
    paste(c, text_img('ضربه', F_FA, 40, (200, 200, 200)), W - 70, y + 62, anchor='r')
    pop = 0
    if i >= 0 and part == 'seg':
        d = f - HITS[i][0]
        pop = max(0, 1 - d / 8)
    paste(c, text_img(f'/{len(HITS)}', F_ANTON, 56, (150, 150, 150)), W - 70, y + 182, anchor='r')
    cimg = text_img(f'{count:02d}', F_ANTON, 130, (255, 255, 255))
    paste(c, cimg, W - 70 - 95 - cimg.shape[1] / 2, y + 160, scale=1 + .25 * pop)
    # strongest so far (left side)
    paste(c, text_img('قوی‌ترین تا الان', F_FA, 40, (200, 200, 200)), 70, y + 62, anchor='l')
    paste(c, text_img(f'{best_f:,} N' if best_f else '— N', F_ANTON, 96, ORANGE), 70, y + 162, anchor='l')
    # power meter
    lvl = 0
    if i >= 0:
        d = f - HITS[i][0]
        lvl = EST[HITS[i][1]]['F'] / 6000 * (0.55 + 0.45 * math.exp(-max(0, d) / 18))
    x0, x1, yy = 70, W - 70, H - 58
    rect(c, x0, yy, x1, yy + 16, (60, 60, 60), 1)
    xm = x0 + (x1 - x0) * min(1, lvl)
    rect(c, x0, yy, xm, yy + 16, ORANGE[::-1], 1)
    for k in range(1, 6):
        xx = x0 + (x1 - x0) * k / 6
        rect(c, xx - 1, yy, xx + 1, yy + 16, (20, 20, 20), 1)


def strike_chip(c, f):
    i = last_hit(f)
    if i < 0:
        return
    of, k = HITS[i]
    d = f - of
    nxt = HITS[i + 1][0] if i + 1 < len(HITS) else 10 ** 9
    life = min(34, nxt - of)
    if d >= life:
        return
    e = EST[k]
    s = back_out(d / 7)
    fade = 1 if d < life - 5 else (life - d) / 5
    cy = PY + 1020
    paste(c, pill(NAME[STRIKES_SRC[k][1]], 48), W / 2, cy, scale=s, alpha=fade)
    val = int(e['F'] * ease_out(d / 7))
    paste(c, text_img(f'{val:,} N', F_ANTON, 150, (255, 255, 255), 6), W / 2, cy + 135, scale=s, alpha=fade)
    paste(c, text_img(f'حدود {fa(e["kgf"])} کیلوگرم‌نیرو  ·  {fa(e["kmh"])} کیلومتر بر ساعت', F_FA, 36,
                      (255, 255, 255), 3), W / 2, cy + 245, scale=s, alpha=fade)
    # combo
    n = 1; j = i
    while j > 0 and HITS[j][0] - HITS[j - 1][0] <= 36:
        n += 1; j -= 1
    if n >= 2:
        paste(c, text_img(f'COMBO ×{n}', F_ANTON, 84, ORANGE, 5), W - 220, PY + 130,
              scale=back_out(d / 6), alpha=fade)


def speed_lines(c, amt, seed):
    if amt < 0.05:
        return
    r = np.random.default_rng(seed)
    ov = np.zeros_like(c)
    cx, cy = W / 2, PY + PH * 0.5
    for _ in range(46):
        a = r.uniform(0, 2 * math.pi)
        r0 = r.uniform(420, 620); r1 = r0 + r.uniform(260, 600)
        p0 = (int(cx + math.cos(a) * r0), int(cy + math.sin(a) * r0 * 1.3))
        p1 = (int(cx + math.cos(a) * r1), int(cy + math.sin(a) * r1 * 1.3))
        cv2.line(ov, p0, p1, (255, 255, 255), int(r.integers(2, 6)), cv2.LINE_AA)
    c[:] = np.clip(c.astype(np.int16) + (ov * amt).astype(np.int16), 0, 255).astype(np.uint8)


def vignette():
    y, x = np.mgrid[0:PH, 0:PW]
    d = np.sqrt(((x - PW / 2) / (PW * .62)) ** 2 + ((y - PH / 2) / (PH * .62)) ** 2)
    return np.clip(1.15 - d * .55, 0.35, 1)[..., None].astype(np.float32)


VIG = vignette()
_g = np.ones((PH, 1, 1), np.float32)
_g[PH - 480:, 0, 0] = 1 - .55 * np.linspace(0, 1, 480) ** 1.5
VIG = VIG * _g


# ---- frame --------------------------------------------------------------------------
def frame(f):
    d = TL[f]
    part = d['part']
    e = energy(f)
    img = panel_img(min(d['src'], 1906))
    if part == 'end':
        j = d['j']
        k = min(1, j / 20)
        sm = cv2.GaussianBlur(img, (0, 0), 1 + 14 * k)
        img = sm * (1 - .55 * k)
    if part in ('hook', 'replay1', 'replay2'):
        g = img.mean(2, keepdims=True)
        img = img * .7 + g * .3
        img = img * np.array([1.0, 1.0, 1.08], np.float32)   # cool tint for slow-mo
    img = img * VIG
    # zoom punch + shake on the panel
    z = 1 + .085 * e + (0.04 if part in ('replay1', 'replay2') else 0)
    sh = SHAKE[f] * 26 * e
    M = np.float32([[z, 0, (1 - z) * PW / 2 + sh[0]], [0, z, (1 - z) * PH / 2 + sh[1]]])
    img = cv2.warpAffine(np.clip(img, 0, 255).astype(np.uint8), M, (PW, PH), borderMode=cv2.BORDER_REFLECT)
    # rgb split
    sp = int(10 * e)
    if sp > 0:
        img[..., 2] = np.roll(img[..., 2], sp, 1)
        img[..., 0] = np.roll(img[..., 0], -sp, 1)
    # canvas background: blurred, darkened panel
    small = cv2.resize(img, (54, 96), interpolation=cv2.INTER_AREA)
    bg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3), (W, H), interpolation=cv2.INTER_LINEAR)
    c = (bg.astype(np.float32) * .22).astype(np.uint8)
    c[PY:PY + PH] = img
    rect(c, 0, PY - 6, W, PY, ORANGE[::-1], 1)
    rect(c, 0, PY + PH, W, PY + PH + 6, ORANGE[::-1], 1)
    # flash on hits
    if f in HIT_AT:
        c[PY:PY + PH] = (c[PY:PY + PH] * .45 + 255 * .55).astype(np.uint8)
    elif f - 1 in HIT_AT:
        c[PY:PY + PH] = (c[PY:PY + PH] * .8 + 255 * .2).astype(np.uint8)
    if part == 'seg' or part == 'end':
        speed_lines(c, max(0, e - .7) * 1.4, f)
    else:
        speed_lines(c, e * .6, f)

    top_band(c, f, part)
    if part != 'end':
        bottom_band(c, f, part)

    if part == 'seg':
        strike_chip(c, f)
        # little "LIVE" tag
        if (f // 15) % 2 == 0:
            cv2.circle(c, (60, PY + 48), 11, (40, 40, 255), -1, cv2.LINE_AA)
        paste(c, text_img('LIVE', F_ANTON, 40), 80, PY + 48, anchor='l')
    elif part == 'hook':
        j = f
        q = ''.join('0123456789'[(f * 7 + i * 3) % 10] for i in range(4))
        paste(c, text_img(f'{q[0]},{q[1:]} N ?', F_ANTON, 150, (255, 255, 255), 6), W / 2, PY + 1060,
              scale=back_out(j / 8))
        paste(c, pill('تا آخر ببین', 46), W / 2, PY + 1230, scale=back_out((j - 10) / 8))
    elif part in ('replay1', 'replay2'):
        r0 = next(i for i, x in enumerate(TL) if x['part'] == part)
        j = f - r0
        if (f // 10) % 2 == 0:
            cv2.circle(c, (60, PY + 48), 11, (40, 40, 255), -1, cv2.LINE_AA)
        paste(c, text_img('REPLAY  ×1/3', F_ANTON, 44), 80, PY + 48, anchor='l')
        for of, k, p in SLOW_HITS:
            if p == part and of <= f:
                dd = f - of
                e2 = EST[k]
                best = (k == BEST)
                paste(c, pill('قوی‌ترین ضربه' if best else NAME[STRIKES_SRC[k][1]], 50,
                              bg=(230, 40, 40) if best else ORANGE), W / 2, PY + 960, scale=back_out(dd / 8))
                paste(c, text_img(f'{e2["F"]:,} N', F_ANTON, 190, (255, 255, 255), 7), W / 2, PY + 1110,
                      scale=back_out(dd / 8))
                paste(c, text_img(f'حدود {fa(e2["kgf"])} کیلوگرم‌نیرو  ·  {fa(e2["kmh"])} کیلومتر بر ساعت', F_FA, 38,
                                  (255, 255, 255), 3), W / 2, PY + 1245, scale=back_out((dd - 3) / 8))
    elif part == 'end':
        j = d['j']
        ys = PY + 170
        Fs = [EST[k]['F'] for _, k in HITS]
        kicks = [EST[k]['F'] for _, k in HITS if STRIKES_SRC[k][1] in ('LK', 'MK', 'KN')]
        punches = [EST[k]['F'] for _, k in HITS if STRIKES_SRC[k][1] in ('P', 'BP')]
        rows = [
            (f'{fa(len(HITS))} ضربه', 'در کمتر از ۴۰ ثانیه'),
            (f'{max(Fs):,} N', 'قوی‌ترین: ' + NAME[STRIKES_SRC[BEST][1]]),
            (f'{int(round(np.mean(kicks), -1)):,} N', 'میانگین لگدها'),
            (f'{int(round(np.mean(punches), -1)):,} N', 'میانگین مشت‌ها'),
        ]
        for i, (big, small) in enumerate(rows):
            t = (j - 6 - i * 9) / 9
            if t <= 0:
                continue
            al = min(1, t)
            dx = (1 - ease_out(t)) * 300
            paste(c, text_img(big, F_ANTON if 'N' in big else F_FA, 96, ORANGE if i == 1 else (255, 255, 255)),
                  W / 2 + dx, ys + i * 190, alpha=al)
            paste(c, text_img(small, F_FA, 42, (210, 210, 210)), W / 2 + dx, ys + i * 190 + 85, alpha=al)
        t = (j - 60) / 10
        if t > 0:
            paste(c, text_img('به نظرت مشت قوی‌تره یا لگد؟', F_FA, 60, (255, 255, 255), 4), W / 2, PY + PH - 170,
                  scale=back_out(t))
        paste(c, text_img('اعداد تخمینی‌اند: جرم مؤثر × سرعت ÷ زمان برخورد (۱۰ میلی‌ثانیه)', F_FA, 30,
                          (170, 170, 170)), W / 2, H - 150, alpha=min(1, max(0, (j - 20) / 15)))
        paste(c, text_img('SENSEI FARAMARZ BEHBOODI', F_ANTON, 58, (255, 255, 255)), W / 2, H - 80,
              alpha=min(1, max(0, (j - 30) / 15)))
    # film grain
    gr = rng.integers(-7, 8, size=(H // 2, W // 2, 1), dtype=np.int16)
    gr = cv2.resize(gr.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
    c = np.clip(c.astype(np.float32) + gr, 0, 255).astype(np.uint8)
    return c


if __name__ == '__main__':
    a, b = int(sys.argv[1]), int(sys.argv[2])
    if len(sys.argv) > 3:          # stills
        for f in range(a, b):
            pass
        for f in [int(x) for x in sys.argv[3].split(',')]:
            cv2.imwrite(f'out/still_{f:04d}.jpg', frame(f), [cv2.IMWRITE_JPEG_QUALITY, 85])
        sys.exit()
    out = sys.stdout.buffer
    for f in range(a, min(b, NF)):
        out.write(frame(f).tobytes())
