"""«Dojo» — editorial motion-graphics edit of the user's karate + mountain footage.
Look: warm paper/orange editorial (serif type, video inside letters, paper collage, glass pill nav).
Footage: Real-ESRGAN x4 cache (upscale.py) -> crop/zoom -> warm grade.
Usage: python3 render.py [--still f1,f2,...] [--sheet]
"""
import sys, math, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from timeline import plan, SHOTS, STILLS, NAV, FPS, W, H

CREAM = np.array([223, 234, 242], np.float32)   # BGR of #F2EADF
INK = np.array([20, 23, 27], np.float32)
ORANGE = np.array([46, 87, 228], np.float32)
SAND = np.array([161, 201, 233], np.float32)
def rgb(c): return tuple(int(v) for v in c[::-1])

F = 'fonts/'
@functools.lru_cache(None)
def font(name, size): return ImageFont.truetype(F + name, size)
SERIF, SERIF_I = 'DMSerifDisplay-Regular.ttf', 'DMSerifDisplay-Italic.ttf'
FA, UI = 'Vazirmatn-FD-ExtraBold.ttf', 'Inter.ttf'

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eOut(u): u = clamp(u); return 1 - (1 - u) ** 3
def eIn(u): u = clamp(u); return u ** 3
def eIO(u): u = clamp(u); return 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2
def lerp(a, b, u): return a + (b - a) * u

# ---------- footage ----------
@functools.lru_cache(maxsize=64)
def up(clip, idx):
    return cv2.imread(f'cache/{clip}_{idx:04d}.jpg')

def view(clip, idx, c, z, ez=1.0, dx=0, dy=0):
    im = up(clip, idx); h, w = im.shape[:2]; s = w / 360
    ww, hh = w / (z * ez), h / (z * ez)
    cx = clamp(c[0] * s + dx * ww / W, ww / 2, w - ww / 2)
    cy = clamp(c[1] * s + dy * hh / H, hh / 2, h - hh / 2)
    M = np.float32([[W / ww, 0, -(cx - ww / 2) * W / ww], [0, H / hh, -(cy - hh / 2) * H / hh]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.38 * (((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2)).clip(.55, 1)[..., None]
_x = np.arange(256) / 255.
LUT = np.clip(255 * (_x + 0.24 * (_x - .5) * (1 - abs(2 * _x - 1))), 0, 255).astype(np.uint8)  # gentle S-curve

def grade(img):
    """warm editorial grade on footage (BGR uint8 -> float32)"""
    img = cv2.LUT(img, LUT).astype(np.float32)
    g = img.mean(2, keepdims=True)
    img = g + (img - g) * 1.12                      # saturation
    img = img * np.array([0.93, 1.0, 1.06], np.float32) + np.array([0, 4, 10], np.float32)  # warm
    img = img * VIG
    return img

def duotone(img, amt):
    g = (img.mean(2, keepdims=True) / 255.).clip(0, 1)
    g = g ** 0.9
    d = INK + (ORANGE - INK) * np.clip(g * 1.6, 0, 1) + (CREAM - ORANGE) * np.clip(g * 1.6 - 1, 0, 1).clip(0, 1)
    return img * (1 - amt) + d * amt

rng = np.random.default_rng(7)
GRAIN = [rng.normal(0, 6, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]
def grain(img, f):
    g = cv2.resize(GRAIN[f % 6], (W, H))[..., None]
    return img + g

# ---------- text ----------
def tmask(text, fnt, anchor_xy, anchor='mm', fa=False, canvas=(W, H)):
    im = Image.new('L', canvas, 0); d = ImageDraw.Draw(im)
    kw = dict(direction='rtl', language='fa') if fa else {}
    d.text(anchor_xy, text, font=fnt, fill=255, anchor=anchor, **kw)
    return np.asarray(im, np.float32)[..., None] / 255.

@functools.lru_cache(maxsize=256)
def tm(text, fname, size, x, y, anchor='mm', fa=False):
    return tmask(text, font(fname, size), (x, y), anchor, fa)

def paint(img, m, col, a=1.0):
    if a <= 0: return img
    m = m * a
    return img * (1 - m) + np.asarray(col, np.float32) * m

def shift(m, dx=0, dy=0):
    if dx == 0 and dy == 0: return m
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(m, M, (W, H))[..., None]

def shadowed(img, m, col, a=1.0, sh=0.45):
    """text over footage: soft dark shadow then colour"""
    s = cv2.GaussianBlur(m[..., 0], (0, 0), 6)[..., None]
    img = paint(img, shift(s, 0, 4), INK, a * sh)
    return paint(img, m, col, a)

def reveal_mask(m, u, axis='x', x0=0, x1=W):
    """wipe a text mask on, left->right (u 0..1) between x0..x1"""
    if u >= 1: return m
    cut = int(lerp(x0, x1, eOut(u)))
    out = m.copy(); out[:, cut:] = 0
    return out

def rise_mask(m, u, y0, y1, dist=60):
    """text rising out of a slot (clip to y0..y1)"""
    if u >= 1: return m
    dy = (1 - eOut(u)) * dist
    out = shift(m, 0, dy); out[:y0] = 0; out[y1:] = 0
    return out

# ---------- glass pill nav ----------
NAVF = font(UI, 30)
NAV_W = [NAVF.getlength(n) for n in NAV]
PAD, GAP = 34, 10
NAV_TOTAL = sum(w + 2 * PAD for w in NAV_W) + GAP * (len(NAV) - 1) + 16
NAV_X0, NAV_Y, NAV_H = (W - NAV_TOTAL) / 2, 70, 76
NAV_POS = []
x = NAV_X0 + 8
for w in NAV_W:
    NAV_POS.append((x, x + w + 2 * PAD)); x += w + 2 * PAD + GAP

def rrect_mask(x0, y0, x1, y1, r):
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).rounded_rectangle([x0, y0, x1, y1], r, fill=255)
    return np.asarray(im, np.float32)[..., None] / 255.

PILL = rrect_mask(NAV_X0, NAV_Y, NAV_X0 + NAV_TOTAL, NAV_Y + NAV_H, NAV_H / 2)
PILL_EDGE = np.clip(PILL - cv2.erode(PILL, np.ones((5, 5)))[..., None], 0, 1)
NAV_TXT = [tm(n, UI, 30, int((a + b) / 2), int(NAV_Y + NAV_H / 2)) for n, (a, b) in zip(NAV, NAV_POS)]

def nav(img, pos, on_paper, alpha=1.0):
    """pos = float index of the highlighted item"""
    if alpha <= 0: return img
    y0, y1 = NAV_Y - 10, NAV_Y + NAV_H + 10
    band = img[y0:y1].copy()
    blur = cv2.GaussianBlur(band, (0, 0), 14)
    glass = img.copy(); glass[y0:y1] = blur * 0.55 + CREAM * 0.45 if not on_paper else blur * 0.2 + np.array([235, 243, 248], np.float32) * 0.8
    img = img * (1 - PILL * alpha) + glass * PILL * alpha
    img = paint(img, PILL_EDGE, (255, 255, 255), 0.55 * alpha)
    i0 = int(math.floor(pos)); u = pos - i0; i1 = min(i0 + 1, len(NAV) - 1)
    a = lerp(NAV_POS[i0][0], NAV_POS[i1][0], u); b = lerp(NAV_POS[i0][1], NAV_POS[i1][1], u)
    hl = rrect_mask(a, NAV_Y + 7, b, NAV_Y + NAV_H - 7, (NAV_H - 14) / 2)
    img = paint(img, hl, ORANGE, alpha)
    for k, m in enumerate(NAV_TXT):
        inside = 1 - min(1, abs(pos - k))
        col = INK * (1 - inside) + CREAM * inside
        img = paint(img, m, col, alpha)
    return img

# ---------- paper collage ----------
def card(clip, idx, w=360, h=520, z=1.35, c=None, rot=0, border=16):
    cc = c or {'kA': (200, 300), 'kB': (165, 300), 'kC': (150, 300), 'kD': (215, 300), 'm120': (180, 330)}[clip]
    im = view(clip, idx, cc, z if clip != 'm120' else 1.0)
    im = cv2.resize(grade(im).clip(0, 255).astype(np.uint8), (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    hh, ww = im.shape[:2]; ar = w / h
    cw = min(ww, int(hh * ar)); chh = int(cw / ar)
    im = im[(hh - chh) // 2:(hh - chh) // 2 + chh, (ww - cw) // 2:(ww - cw) // 2 + cw]
    im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
    pil = Image.new('RGBA', (w + 2 * border, h + 2 * border + 46), (250, 247, 241, 255))
    pil.paste(Image.fromarray(im[..., ::-1]), (border, border))
    return pil.rotate(rot, resample=Image.BICUBIC, expand=True)

def shadow_of(pil):
    a = pil.split()[3].filter(ImageFilter.GaussianBlur(18))
    return a

def place(img, pil, cx, cy, scale=1.0, alpha=1.0, shadow=True):
    if alpha <= 0 or scale <= 0.01: return img
    if scale != 1.0:
        pil = pil.resize((max(1, int(pil.width * scale)), max(1, int(pil.height * scale))), Image.BICUBIC)
    x0, y0 = int(cx - pil.width / 2), int(cy - pil.height / 2)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    layer.paste(pil, (x0, y0), pil)
    a = np.asarray(layer.split()[3], np.float32)[..., None] / 255. * alpha
    if shadow:
        sh = Image.new('L', (W, H), 0); sh.paste(shadow_of(pil), (x0 + 10, y0 + 22))
        s = np.asarray(sh, np.float32)[..., None] / 255.
        img = paint(img, s, (40, 30, 25), 0.28 * alpha)
    col = np.asarray(layer.convert('RGB'), np.float32)[..., ::-1]
    return img * (1 - a) + col * a

def paper(f):
    img = np.empty((H, W, 3), np.float32); img[:] = CREAM
    return img

# ---------- labels ----------
def footer(img, f, on_paper):
    col = INK if on_paper else CREAM
    a = 0.75
    img = paint(img, tm('DOJO — VOL. 01', UI, 24, 60, H - 70, 'ls'), col, a)
    s = f / FPS
    img = paint(img, tm(f'00:{int(s):02d}:{int((s % 1) * FPS):02d}', UI, 24, W - 60, H - 70, 'rs'), col, a)
    return img

def rings(img, cx, cy, u, col=CREAM, n=3, rmax=420):
    if u >= 1 or u < 0: return img
    m = np.zeros((H, W), np.float32)
    for k in range(n):
        uu = clamp(u * 1.3 - k * 0.15)
        if uu <= 0: continue
        r = int(lerp(30, rmax, eOut(uu)))
        cv2.circle(m, (int(cx), int(cy)), r, 1.0, max(1, int(lerp(10, 1, uu))), cv2.LINE_AA)
        m *= 1
    return paint(img, m[..., None], col, 1 - u)

# ---------- shots ----------
FR = plan()
NF = len(FR)
SHOT_NAV = []
for s in SHOTS:
    SHOT_NAV.append(s.get('nav', 3))

def nav_pos(f):
    e = FR[f]; si = e['si']; cur = SHOT_NAV[si]
    prev = SHOT_NAV[si - 1] if si > 0 else cur
    u = eIO(e['lf'] / 8)
    return lerp(prev, cur, u)

def freeze_info(f):
    """(frames since freeze start, freeze length) or None"""
    e = FR[f]
    if not e['freeze']: return None
    k = 0
    while f - k - 1 >= 0 and FR[f - k - 1]['freeze'] and FR[f - k - 1]['seg'] == e['seg'] and FR[f - k - 1]['si'] == e['si']:
        k += 1
    L = e['shot']['ramp'][e['seg']][2]
    return k, L

def footage_frame(f, extra=1.0):
    e = FR[f]; s = e['shot']; lf, n = e['lf'], e['n']
    ez = (1 + 0.05 * lf / n) * extra
    fi = freeze_info(f); dx = dy = 0
    if fi:
        k, L = fi
        ez *= 1 + 0.07 * eOut(k / L)
        if k < 4:
            r = np.random.default_rng(f)
            dx, dy = r.normal(0, 26 * (1 - k / 4), 2)
    # whip-in on the first frames of an action shot
    whip = 0
    if s['kind'] == 'action' and lf < 5:
        whip = (1 - eOut(lf / 5)) * W * 0.45
    img = view(e['clip'], e['idx'], s['c'], s['z'], ez, dx - whip, dy)
    if whip > 2:
        k = int(whip / 6) | 1
        img = cv2.blur(img, (k, 1))
    return grade(img)

def impact_fx(img, f, cx=W / 2, cy=H * 0.5):
    fi = freeze_info(f)
    if not fi: return img
    k, L = fi
    img = duotone(img, 0.85 * eOut(k / 3))
    if k < 3: img = img * (1 - 0.6 * (1 - k / 3)) + 255 * 0.6 * (1 - k / 3)
    img = rings(img, cx, cy, k / (L * 0.9), CREAM)
    return img

def shot_intro(f, e):
    lf, n = e['lf'], e['n']
    img = paper(f)
    pos = [(280, 420, -7), (800, 390, 6), (180, 1480, 5), (560, 1560, -4), (900, 1450, 8), (540, 300, 2)]
    order = [5, 0, 1, 2, 4, 3]
    for j, k in enumerate(order):
        clip, idx = STILLS[k]; x, y, r = pos[k]
        u = eOut((lf - j * 3) / 18)
        drift = (lf / n) * 30 * (1 if k % 2 else -1)
        out = eIn((lf - (n - 12)) / 12)
        yy_ = lerp(y + 900 * (1 if y > 900 else -1) * .6, y, u) + drift + out * (500 if y > 900 else -500)
        img = place(img, CARDS[k], x, yy_, 0.62, clamp(u * 1.5) * (1 - out))
    # headline
    u1 = (lf - 14) / 16; u2 = (lf - 22) / 16; o = 1 - eIn((lf - (n - 10)) / 10)
    img = paint(img, rise_mask(tm('Built from', SERIF, 128, W // 2, 880), u1, 790, 950, 90), INK, clamp(u1 * 3) * o)
    img = paint(img, rise_mask(tm('discipline.', SERIF_I, 168, W // 2, 1060), u2, 950, 1160, 110), ORANGE, clamp(u2 * 3) * o)
    img = paint(img, tm('ساخته‌شده از انضباط', FA, 40, W // 2, 1185, 'mm', True), INK, clamp((lf - 34) / 10) * o * 0.8)
    return img, True

def shot_letters(f, e):
    lf, n = e['lf'], e['n']; s = e['shot']
    vid = grade(view('kC', e['idx'], (150, 300), 1.25, 1 + 0.06 * lf / n))
    img = paper(f)
    base = tm(s['word'], SERIF, 470, W // 2, 900)
    u = eOut(lf / 12)
    m = shift(base, 0, (1 - u) * 120) * clamp(lf / 6)
    zs = eIn((lf - 38) / (n - 38))
    if zs > 0:
        # zoom into the last letter until the footage fills the frame
        cols = np.where(base[..., 0].max(0) > .5)[0]
        px = cols[-1] - 40; py = 900
        sc = math.exp(math.log(40) * zs)
        M = np.float32([[sc, 0, px - sc * px], [0, sc, py - sc * py]])
        m = cv2.warpAffine(base, M, (W, H))[..., None]
        if lf >= n - 2: m = np.ones_like(m)
    img = img * (1 - m) + vid * m
    o = clamp(lf / 10 - .6) * (1 - clamp(zs * 4))
    img = paint(img, tm('the shout before the strike.', SERIF_I, 62, W // 2, 1250), INK, o)
    img = paint(img, tm('فریادِ پیش از ضربه', FA, 40, W // 2, 1335, 'mm', True), ORANGE, o)
    return img, zs < 0.5

def shot_action(f, e):
    s = e['shot']; lf, n = e['lf'], e['n']
    img = footage_frame(f)
    img = impact_fx(img, f)
    fast = s.get('fast')
    o = 1 - eIn((lf - (n - 4)) / 4)
    # numeral + name
    big = 260 if not fast else 190
    u = eOut((lf - 2) / 10)
    xnum = int(lerp(-220, 70, u))
    img = shadowed(img, tm(s['num'], SERIF, big, xnum, 470 if not fast else 400, 'ls'), CREAM, o * clamp(u * 2), 0.35)
    u2 = (lf - 6) / 12
    nm = tm(s['en'], SERIF_I, 112 if not fast else 92, 74, 610 if not fast else 510, 'ls')
    img = shadowed(img, reveal_mask(nm, u2, x0=60, x1=900), CREAM, o, 0.4)
    img = shadowed(img, tm(s['fa'], FA, 50, 76, 690 if not fast else 580, 'ls', True), ORANGE, o * clamp(u2 * 2 - .6), 0.8)
    fi = freeze_info(f)
    if fi:
        k, L = fi
        # editorial underline + "impact" tag during the freeze
        w_ = int(lerp(0, 420, eOut(k / 8)))
        bar = np.zeros((H, W, 1), np.float32); bar[(720 if not fast else 610):(726 if not fast else 616), 74:74 + w_] = 1
        img = paint(img, bar, CREAM, 0.9)
        img = paint(img, tm('IMPACT · frame %03d' % e['idx'], UI, 26, 74, 770 if not fast else 660, 'ls'), CREAM, clamp(k / 4) * 0.9)
    return img, False

def shot_mountain(f, e):
    s = e['shot']; lf, n = e['lf'], e['n']
    img = footage_frame(f)
    fi = freeze_info(f)
    ez = 1 + 0.05 * lf / n
    if fi: ez *= 1 + 0.07 * eOut(fi[0] / fi[1])
    def to_disp(p):
        return (W / 2 + (p[0] - 180) * 3 * ez, H / 2 + (p[1] - 320) * 3 * ez)
    hit = None
    if fi:
        hit = s['hits'].get(e['idx'])
        px, py = to_disp(hit[0]); img = impact_fx(img, f, px, py)
    # paper panel lifting off at the start (ink text on paper, cream text on footage)
    pu = eIO((lf - 6) / 16)
    py_ = int(H * (1 - pu)) if lf < 30 else 0
    P = np.zeros((H, W, 1), np.float32); P[:py_] = 1
    img = img * (1 - P) + CREAM * P
    word, fa = ('Patience.', 'صبر') if lf < 75 else ('Power.', 'قدرت')
    wl = lf if lf < 75 else lf - 75
    m = rise_mask(tm(word, SERIF_I, 190, W // 2, 420), wl / 14, 280, 480, 120)
    mf = tm(fa, FA, 52, W // 2, 520, 'mm', True) * clamp(wl / 12 - .3)
    if lf < 75 and lf > 62: m = m * (1 - (lf - 62) / 13); mf = mf * (1 - (lf - 62) / 13)
    img = paint(img, m, INK); img = paint(img, mf, ORANGE)
    # callout of the latest hit
    last = None
    for g in range(f, s['start'] - 1, -1):
        fj = freeze_info(g)
        if fj and fj[0] == 0:
            last = (g, FR[g]['idx']); break
    if last:
        g0, idx = last; age = f - g0
        (p, kind, newton, kg) = s['hits'][idx]
        a = 1 - clamp((age - 26) / 8)
        if a > 0:
            px, py = to_disp(p) if fi else to_disp(p)
            lx, ly = 70, 1500
            u = eOut(age / 8)
            line = np.zeros((H, W), np.float32)
            ex, ey = lerp(px, lx + 300, u), lerp(py, ly - 150, u)
            cv2.line(line, (int(px), int(py)), (int(ex), int(ey)), 1.0, 3, cv2.LINE_AA)
            cv2.circle(line, (int(px), int(py)), 10, 1.0, -1, cv2.LINE_AA)
            img = shadowed(img, line[..., None], ORANGE, a, 0.3)
            tag = rrect_mask(lx - 24, ly - 135, lx + 600, ly + 185, 26) * clamp(age / 3)
            img = paint(img, tag, (232, 240, 247), a * 0.93)
            num = int(newton.replace(',', '').split()[0]) * eOut(age / 10)
            img = shadowed(img, tm(kind, SERIF_I, 64, lx, ly - 60, 'ls'), ORANGE, a * clamp(age / 4), 0.0)
            img = shadowed(img, tm(f'{int(num):,} N', SERIF, 150, lx, ly + 90, 'ls'), INK, a * clamp(age / 3), 0.0)
            img = shadowed(img, tm(f'{kg}  ·  estimate', UI, 30, lx, ly + 150, 'ls'), INK, a * clamp(age / 5) * .8, 0.0)
    on_paper = lf < 14
    return img, on_paper

LAST_ACTION = None
def shot_outro(f, e):
    lf, n = e['lf'], e['n']
    img = paper(f)
    # last action frame shrinks into a card
    u = eIO(lf / 18)
    sc = lerp(1.0, 0.37, u); rot = lerp(0, -5, u)
    img = place(img, OUT_CARD.rotate(rot, resample=Image.BICUBIC, expand=True), lerp(W / 2, 540, u), lerp(H / 2, 540, u), sc, 1.0, shadow=u > .05)
    pos = [(200, 1690, 6), (880, 1680, -6), (170, 470, -9), (910, 500, 8), (540, 1730, 3)]
    for j, (x, y, r) in enumerate(pos):
        uu = eOut((lf - 12 - j * 3) / 14)
        if uu <= 0: continue
        k = [0, 1, 2, 3, 5][j]
        yy_ = lerp(y + (700 if y > 900 else -700), y, uu)
        img = place(img, CARDS2[j], x, yy_, 0.5, clamp(uu * 1.4))
    u1 = (lf - 26) / 14; u2 = (lf - 33) / 14
    img = paint(img, rise_mask(tm('Built from', SERIF, 124, W // 2, 1120), u1, 1030, 1180, 90), INK, clamp(u1 * 3))
    img = paint(img, rise_mask(tm('sweat.', SERIF_I, 190, W // 2, 1300), u2, 1180, 1370, 120), ORANGE, clamp(u2 * 3))
    o3 = clamp((lf - 46) / 10)
    img = paint(img, tm('ساخته‌شده از عرق', FA, 42, W // 2, 1410, 'mm', True), INK, o3 * .85)
    img = paint(img, tm('5 strikes  ·  2,027 N peak punch (est.)', UI, 28, W // 2, 1470), INK, o3 * .7)
    return img, True

def render(f):
    e = FR[f]; k = e['shot']['kind']
    img, on_paper = dict(intro=shot_intro, letters=shot_letters, action=shot_action,
                         mountain=shot_mountain, outro=shot_outro)[k](f, e)
    img = nav(img, nav_pos(f), on_paper, 1.0)
    img = footer(img, f, on_paper)
    img = grain(img, f)
    if k == 'outro' and e['lf'] > e['n'] - 8:
        img = img * (1 - (e['lf'] - (e['n'] - 8)) / 8 * 0.0)
    return np.clip(img, 0, 255).astype(np.uint8)

# precomputed cards
CARDS = [card(c, i, rot=r) for (c, i), r in zip(STILLS, [-7, 6, 5, -4, 8, 2])]
CARDS2 = [card(c, i, rot=r) for (c, i), r in zip([STILLS[0], STILLS[1], STILLS[2], STILLS[3], STILLS[5]], [6, -6, -9, 8, 3])]
_last = [i for i, e in enumerate(FR) if e['shot']['kind'] == 'action'][-1]
_im = np.clip(impact_fx(footage_frame(_last), _last), 0, 255).astype(np.uint8)
OUT_CARD = Image.new('RGBA', (W + 60, H + 140), (250, 247, 241, 255))
OUT_CARD.paste(Image.fromarray(_im[..., ::-1]), (30, 30))
ImageDraw.Draw(OUT_CARD).text((40, H + 100), '05 — Front kick', font=font(SERIF_I, 64), fill=rgb(INK), anchor='ls')

if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == '--still':
        for s in args[1].split(','):
            cv2.imwrite(f'out/still_{int(s):04d}.jpg', render(int(s)), [cv2.IMWRITE_JPEG_QUALITY, 90])
        sys.exit()
    lo, hi = 0, NF
    if args and args[0] == '--range':
        lo, hi = map(int, args[1].split(':'))
    out = args[-1] if args and args[-1].endswith('.mp4') else 'out/video.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(lo, hi):
        p.stdin.write(render(f).tobytes())
        if f % 30 == 0: print(f, flush=True)
    p.stdin.close(); p.wait()
