"""«DOJO» — 30 s over-the-top launch-film edit of the user's karate + mountain footage (TikTok 9:16).
120 BPM, 30 fps -> one beat = 15 frames. Black, bold white type, orange accent, heavy shake/juice.
Footage: Real-ESRGAN x4 caches (../dojo_edit/cache + cache/K_*.jpg).
Usage: python3 render.py [--still f,f,..] | [--range a:b out.mp4]
"""
import sys, math, subprocess, functools, glob, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, NF = 1080, 1920, 30, 1020
B = 15                                   # frames per beat
WHITE = np.array([255, 255, 255], np.float32)
BLACK = np.array([8, 8, 10], np.float32)
ORANGE = np.array([30, 90, 255], np.float32)   # BGR, hot orange
CYAN = np.array([255, 235, 170], np.float32)
FONT = 'fonts/'
ANTON, SERIF_I, UI = 'Anton-Regular.ttf', 'DMSerifDisplay-Italic.ttf', 'Inter.ttf'

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eOut(u): u = clamp(u); return 1 - (1 - u) ** 3
def eIn(u): u = clamp(u); return u ** 3
def eIO(u): u = clamp(u); return 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2
def lerp(a, b, u): return a + (b - a) * u
def spring(u, k=7, w=16):
    return 1 - math.exp(-k * u) * math.cos(w * u) if u > 0 else 0.

# ------------------------------------------------------------------ footage
DIRS = {'K': 'cache'}
AVAIL = {}
for p in glob.glob('../dojo_edit/cache/*.jpg') + glob.glob('cache/K_*.jpg'):
    c, i = os.path.basename(p)[:-4].rsplit('_', 1)
    AVAIL.setdefault(c, []).append(int(i))
for c in AVAIL: AVAIL[c].sort()
def path(c, i): return (f'cache/K_{i:04d}.jpg' if c == 'K' else f'../dojo_edit/cache/{c}_{i:04d}.jpg')
def nearest(c, i):
    L = AVAIL[c]; j = int(np.searchsorted(L, i))
    cands = [L[k] for k in (j - 1, j) if 0 <= k < len(L)]
    return min(cands, key=lambda v: abs(v - i))

@functools.lru_cache(maxsize=48)
def up(c, i): return cv2.imread(path(c, nearest(c, i)))

@functools.lru_cache(maxsize=4)
def up_raw(frame):
    cap = cv2.VideoCapture('../punch_power/src/karate.mov'); cap.set(cv2.CAP_PROP_POS_FRAMES, frame)
    ok, f = cap.read()
    return cv2.resize(f, (1440, 2560), interpolation=cv2.INTER_CUBIC)

CENTER = {'kA': (200, 300), 'kB': (165, 300), 'kC': (150, 300), 'kD': (215, 300), 'm120': (180, 320)}
def center(c, i):
    if c == 'K': return (220, 310) if i < 1000 else (250, 300)
    if c == 'kA' and i > 170: return (190, 300)
    return CENTER[c]
def zdef(c): return 1.0 if c == 'm120' else 1.5

def view_img(im, c, z, ez=1.0, dx=0, dy=0, rot=0, size=(W, H)):
    h, w = im.shape[:2]; s = w / 360; ow, oh = size
    ww, hh = w / (z * ez), w / (z * ez) * oh / ow
    cx = clamp(c[0] * s + dx, ww / 2, w - ww / 2); cy = clamp(c[1] * s + dy, hh / 2, h - hh / 2)
    M = cv2.getRotationMatrix2D((cx, cy), rot, ow / ww)
    M[0, 2] += ow / 2 - cx; M[1, 2] += oh / 2 - cy
    return cv2.warpAffine(im, M, (ow, oh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def foot(c, i, ez=1.0, z=None, cc=None, dx=0, dy=0, rot=0, size=(W, H)):
    return grade(view_img(up(c, int(round(i))), cc or center(c, i), z or zdef(c), ez, dx, dy, rot, size))

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.5 * (((xx - W / 2) / (W * .8)) ** 2 + ((yy - H / 2) / (H * .72)) ** 2)).clip(.45, 1)[..., None]
_x = np.arange(256) / 255.
LUT = np.clip(255 * (_x + 0.34 * (_x - .5) * (1 - abs(2 * _x - 1))), 0, 255).astype(np.uint8)
def grade(img):
    img = cv2.LUT(img, LUT).astype(np.float32)
    g = img.mean(2, keepdims=True)
    img = g + (img - g) * 1.18
    img = img * np.array([1.0, 0.99, 1.04], np.float32)
    if img.shape[:2] == (H, W): img = img * VIG
    return img

# ------------------------------------------------------------------ text masks
@functools.lru_cache(None)
def font(name, size): return ImageFont.truetype(FONT + name, int(size))
def fit(text, width, name=ANTON):
    b = font(name, 600).getbbox(text, anchor='mm'); return 600 * width / (b[2] - b[0])

@functools.lru_cache(maxsize=256)
def tm(text, name, size, x, y, anchor='mm', spacing=0):
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); f = font(name, size)
    if spacing:
        tot = sum(f.getlength(ch) for ch in text) + spacing * (len(text) - 1); cx = x - tot / 2
        for ch in text:
            d.text((cx, y), ch, font=f, fill=255, anchor='lm'); cx += f.getlength(ch) + spacing
    else:
        d.text((x, y), text, font=f, fill=255, anchor=anchor)
    return np.asarray(im, np.float32)[..., None] / 255.

def xf(m, sc=1., rot=0., dx=0., dy=0., cx=W / 2, cy=H / 2):
    if sc == 1 and rot == 0 and dx == 0 and dy == 0: return m
    M = cv2.getRotationMatrix2D((cx, cy), rot, sc); M[0, 2] += dx; M[1, 2] += dy
    out = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR)
    return out[..., None] if out.ndim == 2 else out

def paint(img, m, col, a=1.0):
    if a <= 0: return img
    return img * (1 - m * a) + np.asarray(col, np.float32) * (m * a)

def glow(img, m, col, r=18, a=1.0):
    g = cv2.GaussianBlur(m[..., 0] if m.ndim == 3 else m, (0, 0), r)[..., None]
    return img + g * np.asarray(col, np.float32) * a

def slam_text(img, f, f0, text, y=960, width=960, col=WHITE, life=12, name=ANTON, glowcol=None):
    """big word that slams in (scale 1.5 -> 1, rgb split) and lives `life` frames"""
    k = f - f0
    if k < 0 or k >= life: return img
    m = tm(text, name, fit(text, width, name), W // 2, y)
    sc = 1 + 0.5 * math.exp(-k / 1.6)
    a = 1 - clamp((k - (life - 3)) / 3)
    mm = xf(m, sc, cy=y)
    if glowcol is not None: img = glow(img, mm, glowcol, 30, 0.8 * a)
    sp = int(18 * math.exp(-k / 2))
    if sp > 1:
        img = paint(img, xf(mm, dx=-sp), (255, 60, 40), a * .8)
        img = paint(img, xf(mm, dx=sp), (40, 60, 255), a * .8)
    return paint(img, mm, col, a)

def bg(f):
    img = np.empty((H, W, 3), np.float32); img[:] = BLACK
    return img

# ------------------------------------------------------------------ textures
rng0 = np.random.default_rng(11)
def fbm(h, w, oct=5, seed=0):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1
    for o in range(oct):
        s = 2 ** (o + 2)
        n = r.random((s * h // w + 2, s + 2)).astype(np.float32)
        out += a * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC); a *= .5
    out -= out.min(); return out / out.max()
FIRE = fbm(1920, 540, 6, 3)
STONE = fbm(960, 540, 7, 5)
STONE = cv2.resize(STONE, (W, H))
SPECK = (rng0.random((H, W)) > 0.985).astype(np.float32)

def fire_tex(f):
    n = np.roll(FIRE, -f * 28, axis=0)[:H]
    n = cv2.resize(n, (W, H))
    v = (n * 1.2 - 0.1).clip(0, 1)[..., None]
    return (ORANGE * 0.4 + np.array([0, 40, 120], np.float32)) * (1 - v) + np.array([120, 230, 255], np.float32) * v

def chrome_tex(f, y0, y1):
    rel = ((yy - y0) / max(1, (y1 - y0)) * 2 - 1)
    ks = np.array([-1, -.15, 0, .06, 1]); vs = np.array([1.0, .5, .08, .9, .35])
    v = np.interp(rel, ks, vs)
    band = np.exp(-((xx + yy * .6 - (f * 60 % 3000) + 600) / 90) ** 2)
    v = (v + band * .8).clip(0, 1)[..., None]
    return v * np.array([255, 248, 240], np.float32)

def water_tex(f):
    t = f / FPS
    sx, sy = xx[::4, ::4], yy[::4, ::4]
    c = np.zeros_like(sx)
    for a, b, s in [(.021, .013, 1.3), (-.017, .019, 1.7), (.011, -.023, 2.1), (.027, .007, 2.6)]:
        c += np.sin(sx * a + sy * b + t * s * 3)
    c = (1 - np.abs(c) / 2.2).clip(0, 1) ** 6
    c = cv2.resize(c, (W, H))[..., None]
    base = np.array([120, 50, 10], np.float32) + (yy[..., None] / H) * np.array([80, 60, 0], np.float32)
    return base + c * np.array([255, 245, 200], np.float32)

def stone_tex():
    v = (STONE * .7 + .15)[..., None]
    return v * np.array([175, 180, 185], np.float32) + SPECK[..., None] * 60

# ------------------------------------------------------------------ fx helpers
def zoom_blur(img, amt, cx=W / 2, cy=H / 2, n=6):
    if amt < 0.01: return img
    acc = img.copy()
    for k in range(1, n):
        acc += xf(img, 1 + amt * k / n, cx=cx, cy=cy)
    return acc / n

def whip(img, amt):
    if abs(amt) < 4: return img
    k = int(abs(amt)) | 1
    return cv2.blur(xf(img, dx=amt), (k, 1))

def glitch(img, f, amt):
    if amt <= 0: return img
    r = np.random.default_rng(f); out = img.copy()
    for _ in range(int(8 * amt)):
        y = r.integers(0, H - 60); h = r.integers(10, 120)
        out[y:y + h] = np.roll(out[y:y + h], int(r.normal(0, 120 * amt)), axis=1)
    out[..., 2] = np.roll(out[..., 2], int(12 * amt), axis=1)
    return out

def rings(img, f, f0, x, y, col=WHITE, n=3, rmax=700, life=14):
    k = f - f0
    if k < 0 or k > life: return img
    m = np.zeros((H, W), np.float32)
    for j in range(n):
        u = clamp((k - j * 2) / life)
        if u <= 0: continue
        cv2.circle(m, (int(x), int(y)), int(lerp(40, rmax, eOut(u))), 1., max(2, int(lerp(16, 2, u))), cv2.LINE_AA)
    m = m[..., None]
    img = glow(img, m, col, 10, .6 * (1 - k / life))
    return paint(img, m, col, 1 - k / life)

def sparks(img, f, f0, x, y, seed, n=26, col=WHITE, life=10, spd=90):
    k = f - f0
    if k < 0 or k > life: return img
    r = np.random.default_rng(seed); m = np.zeros((H, W), np.float32)
    for _ in range(n):
        a = r.uniform(0, 2 * np.pi); v = r.uniform(.5, 1.2) * spd
        d0 = v * k * 0.8; d1 = d0 + v * 0.9 * (1 - k / life)
        cv2.line(m, (int(x + math.cos(a) * d0), int(y + math.sin(a) * d0)),
                 (int(x + math.cos(a) * d1), int(y + math.sin(a) * d1)), 1., 4, cv2.LINE_AA)
    m = m[..., None]
    img = glow(img, m, col, 8, .7)
    return paint(img, m, col, 1 - k / life * .6)

def circle_mask(x, y, r, feather=2):
    m = np.zeros((H, W), np.float32)
    if r > 0: cv2.circle(m, (int(x), int(y)), int(r), 1., -1, cv2.LINE_AA)
    return m[..., None]

def ring_mask(x, y, r, t, a0=0, a1=360):
    m = np.zeros((H, W), np.float32)
    if r > 0: cv2.ellipse(m, (int(x), int(y)), (int(r), int(r)), -90, a0, a1, 1., int(t), cv2.LINE_AA)
    return m[..., None]

# ------------------------------------------------------------------ events (also used by audio.py)
EV = []          # (frame, kind)
def ev(f, k): EV.append((f, k))

# ================================================================== SECTION A  0-90: wordmark
LET = 'DOJO'
SZ_A = fit(LET, 820)
FA_ = font(ANTON, SZ_A)
_tot = sum(FA_.getlength(c) for c in LET) + 14 * 3
LX = []; _x0 = W / 2 - _tot / 2
for c in LET: LX.append(_x0); _x0 += FA_.getlength(c) + 14
LMASK = [tm(c, ANTON, SZ_A, int(LX[i]), 960, 'lm') for i, c in enumerate(LET)]
LBOX = []
for m in LMASK:
    ys, xs = np.where(m[..., 0] > .5); LBOX.append((xs.min(), ys.min(), xs.max(), ys.max()))
LAND = [6, 21, 36, 51]
LDIR = [(-1, 0), (0, -1), (0, 1), (1, 0)]
for L in LAND: ev(L, 'slam')
ev(72, 'boom')

def letter_fill(i, f):
    x0, y0, x1, y1 = LBOX[i]
    if i == 0: return chrome_tex(f, y0, y1)
    if i == 1: return fire_tex(f)
    if i == 2: return foot('kB', (f * 3) % 135, z=1.1)
    return None

def wall(f, zoom=1.0, cx=W / 2, cy=H / 2):
    """3 columns of footage tiles, outer columns scrolling"""
    img = bg(f); tw, th = W // 3, H // 3
    seqs = [('kB', 0, 3), ('m120', 100, 4), ('kC', 0, 2), ('K', 850, .5), ('kD', 40, 1.5), ('kA', 40, 3),
            ('K', 1306, .5), ('m120', 380, 3), ('kB', 60, 2), ('kA', 200, 2.5), ('kC', 30, 2), ('m120', 200, 3)]
    for col in range(3):
        off = 0 if col == 1 else ((f * 22) % th) * (1 if col == 0 else -1)
        for row in range(-1, 4):
            y = row * th + off
            if y >= H or y + th <= 0: continue
            if col == 1 and row == 1: c, i0, sp = 'kA', 180, 3.5
            else: c, i0, sp = seqs[(col * 5 + row + 1) % len(seqs)]
            if c == 'K': i = i0 + int(f * sp) % 30
            else: i = i0 + (f * sp) % 40
            tile = small(c, int(i))
            ya, yb = max(0, y), min(H, y + th)
            img[ya:yb, col * tw:(col + 1) * tw] = tile[ya - y:yb - y]
    # thin black gutters
    img[:, tw - 3:tw + 3] = BLACK; img[:, 2 * tw - 3:2 * tw + 3] = BLACK
    return xf(img, zoom, cx=cx, cy=cy) if zoom != 1 else img

@functools.lru_cache(maxsize=600)
def small(c, i):
    return foot(c, i, size=(W // 3, H // 3))

def sec_A(f):
    img = bg(f)
    t_ex = 72
    if f >= t_ex:
        u = (f - t_ex) / 18
        img = wall(f, lerp(1.5, 1.0, eOut(u)))
        if f < t_ex + 3: img = img * .3 + 255 * .7
    # sub glow behind the word
    for i in range(4):
        L = LAND[i]; k = f - (L - 7)
        if k < 0: continue
        if f < L:
            u = eIn(k / 7); d = (1 - u) * 1500; sc = lerp(2.4, 1, u)
            dx, dy = LDIR[i][0] * d, LDIR[i][1] * d; rot = 0
        else:
            sc = 1 + 0.14 * math.exp(-(f - L) / 2.2) * math.cos((f - L) * 1.3)
            dx = dy = 0; rot = 0
            sc *= 1 + 0.06 * eIO((f - 51) / 21)
        a = 1.0
        if f >= t_ex:
            u = eIn((f - t_ex) / 14)
            x0, y0, x1, y1 = LBOX[i]; lx, ly = (x0 + x1) / 2 - W / 2, (y0 + y1) / 2 - H / 2
            ang = math.atan2(ly - 40 + (i - 1.5) * 60, lx + 1e-3)
            dx, dy = math.cos(ang) * 1800 * u, math.sin(ang) * 1800 * u - 300 * u
            sc = 1 + 3 * u; rot = (i - 1.5) * 50 * u; a = 1 - clamp(u * 1.4)
            if a <= 0: continue
        x0, y0, x1, y1 = LBOX[i]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        m = xf(LMASK[i], sc, rot, dx, dy, cx, cy)
        fill = letter_fill(i, f)
        if i == 3:
            edge = np.clip(LMASK[i] - cv2.erode(LMASK[i], np.ones((15, 15)))[..., None], 0, 1)
            em = xf(edge, sc, rot, dx, dy, cx, cy)
            img = glow(img, em, ORANGE, 22, a * 1.2)
            img = paint(img, m, (40, 30, 30), a * .7)
            img = paint(img, em, WHITE, a)
        else:
            fl = xf(fill, sc, rot, dx, dy, cx, cy)
            if i == 1: img = glow(img, m, ORANGE, 30, a * .9)
            img = img * (1 - m * a) + fl * m * a
        if f < L and k > 0:   # motion trail
            img = paint(img, xf(LMASK[i], sc * 1.04, rot, dx * 1.15, dy * 1.15, cx, cy), WHITE, .25 * a)
        img = sparks(img, f, L, cx, cy, i, 22, WHITE if i != 1 else ORANGE, 9, 120)
        img = rings(img, f, L, cx, cy, WHITE, 2, 520, 10)
    if f >= t_ex: img = zoom_blur(img, 0.35 * (1 - clamp((f - t_ex) / 10)))
    for i in range(4):
        if f < LAND[i] and f >= LAND[i] - 7:
            img = zoom_blur(img, .12)
    return img

# ================================================================== SECTION B  90-240
ICONS = [('kC', 0, 2.2, 'KNEE'), ('kD', 40, 1.6, 'KICK'), ('m120', 380, 3.0, 'PUNCH')]
ICY = [520, 960, 1400]; ICIN = [150, 157, 165]; ICR = 175
for t in (135,): ev(t, 'hit')
for t in ICIN: ev(t, 'pop')
ev(120, 'slam'); ev(105, 'riser_s'); ev(181, 'whoosh'); ev(225, 'hit')

def sec_B(f):
    if f < 120:
        u = eIn((f - 104) / 16)
        img = wall(f, lerp(1.0, 3.0, u), W / 2, H / 2)
        return zoom_blur(img, .25 * u)
    if f < 150:   # side kick, 1x -> impact at 135
        k = f - 120
        if k < 15: i = lerp(180, 232, k / 15); ez = 1 + 0.02 * k
        elif k < 21: i = 232; ez = 1.3 + 0.04 * (k - 15)
        else: i = lerp(232, 271, (k - 21) / 9); ez = 1.2
        img = foot('kA', i, ez)
        if 15 <= k < 21:
            g = img.mean(2, keepdims=True); img = g * .6 + img * .4
            img = rings(img, f, 135, W / 2, H * .5, WHITE, 3, 800, 12)
        img = slam_text(img, f, 120, 'FAST.', 520, 760, life=13)
        return img
    if f < 196:
        img = bg(f)
        dive = eIn((f - 181) / 15)
        for j, (c, i0, sp, lab) in enumerate(ICONS):
            u = (f - ICIN[j]) / 14
            if u <= 0: continue
            s = spring(u)
            y = ICY[j] + (1 - s) * 900 - abs(math.sin((f - 150) * math.pi / B)) * 26
            x = W / 2; r = ICR * (0.6 + 0.4 * s)
            if j == 2:
                x, y = lerp(x, W / 2, dive), lerp(y, H / 2, dive); r = lerp(r, 1250, dive)
            elif dive > 0:
                y += (-1 if j == 0 else 1) * dive * 1400 * (1 if j == 0 else 0) - dive * 1600 * (j == 1)
            vid = foot(c, i0 + (f * sp) % 40, z=1.0 if c == 'm120' else 1.7)
            m = circle_mask(x, y, r)
            img = img * (1 - m) + vid * m
            rm = ring_mask(x, y, r + 10, 10)
            img = glow(img, rm, ORANGE if j == 2 else WHITE, 14, .8)
            img = paint(img, rm, WHITE)
            if dive < .2:
                lm = tm(lab, ANTON, 64, W // 2 + 250, int(ICY[j]), 'lm', 0)
                lm = xf(lm, dy=y - ICY[j])
                img = paint(img, lm, WHITE, clamp(u * 2) * (1 - dive * 5))
        img = zoom_blur(img, .3 * dive, W / 2, H / 2)
        return img
    # mountain after the dive
    k = f - 196
    if k < 29: i = lerp(70, 168, k / 29)
    elif k < 35: i = 168
    else: i = lerp(168, 188, (k - 35) / 9)
    ez = 1.0 + (0.12 * eOut((k - 29) / 6) if 29 <= k < 35 else 0) + 0.01 * k / 4
    img = foot('m120', i, ez)
    if 29 <= k < 35:
        img = rings(img, f, 225, 300 * 3 - 180, 330 * 3 - 0, WHITE, 3, 600, 10)
        img = sparks(img, f, 225, 300 * 3 - 0, 330 * 3, 7, 30, ORANGE, 9, 140)
    return img

# ================================================================== SECTION C  240-330
ev(240, 'slam'); ev(255, 'split'); ev(300, 'hit')
def sec_C(f):
    if f < 270:
        k = f - 240
        under = foot('kB', 0 + max(0, f - 252) * 1.5)
        m = tm('POWER', ANTON, fit('POWER', 1000), W // 2, 960)
        sc = 1 + 0.4 * math.exp(-k / 2)
        m = xf(m, sc)
        u = eIO((f - 255) / 13)
        gap = u * 1000
        top = np.zeros((H, W, 1), np.float32); top[:960] = 1
        plate = bg(f); plate = paint(plate, m, WHITE)
        sp = int(16 * math.exp(-k / 2))
        if sp > 1:
            plate = paint(plate, xf(m, dx=-sp), (255, 60, 40), .7); plate = paint(plate, xf(m, dx=sp), (40, 60, 255), .7)
        pt = xf(plate * top, dy=-gap); pb = xf(plate * (1 - top), dy=gap)
        mt = xf(top, dy=-gap); mb = xf(1 - top, dy=gap)
        cover = np.clip(mt + mb, 0, 1)
        img = under * (1 - cover) + pt + pb
        if u > 0:
            line = np.zeros((H, W, 1), np.float32)
            y0, y1 = int(960 - gap), int(960 + gap)
            line[max(0, y0 - 3):max(0, y0 + 3)] = 1; line[min(H - 1, y1 - 3):min(H, y1 + 3)] = 1
            img = glow(img, line, ORANGE, 16, 1.2 * (1 - u * .5)); img = paint(img, line, WHITE, 1 - u * .5)
        return img
    k = f - 270
    if k < 15: i = lerp(0, 44, k / 15); ez = 1.0
    elif k < 30: i = lerp(44, 68, (k - 15) / 15); ez = 1 + .1 * (k - 15) / 15
    elif k < 39: i = 68; ez = 1.25 + .05 * (k - 30) / 9
    else: i = lerp(68, 135, (k - 39) / 21); ez = 1.15
    img = foot('kB', i, ez)
    if 30 <= k < 39:
        g = img.mean(2, keepdims=True); img = np.clip((g - 60) * 1.6, 0, 255) * np.ones(3)
        img = rings(img, f, 300, W / 2, H * .5, ORANGE, 3, 900, 12)
        img = sparks(img, f, 300, W / 2, H * .5, 9, 34, WHITE, 9, 160)
    return img

# ================================================================== SECTION D  330-480: before/after + spiral -> logo
CLICK = (560, 960)
ev(345, 'click'); ev(346, 'wave'); ev(375, 'whoosh'); ev(405, 'riser_s'); ev(450, 'boom')
def cursor(img, x, y, press):
    pts = np.array([[0, 0], [0, 78], [20, 60], [34, 92], [48, 86], [34, 55], [60, 55]], np.float32)
    pts = pts * (1 - 0.18 * press) + np.array([x, y])
    m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [pts.astype(np.int32)], 1., cv2.LINE_AA)
    o = np.zeros((H, W), np.float32); cv2.polylines(o, [pts.astype(np.int32)], True, 1., 5, cv2.LINE_AA)
    img = paint(img, xf(cv2.GaussianBlur(m, (0, 0), 8)[..., None], dx=6, dy=10), BLACK, .5)
    img = paint(img, o[..., None], BLACK); return paint(img, m[..., None], WHITE)

BA_C, BA_Z = (175, 300), 1.5
def before(ez=1.0, z=BA_Z):
    return grade(view_img(up_raw(655), BA_C, z, ez))
def after(ez=1.0, z=BA_Z):
    return grade(view_img(up('kB', 68), BA_C, z, ez))

LOGO_R = 300
def logo(img, f, f0, y=900, a=1.0, scale=1.0):
    k = f - f0
    if k < 0: return img
    u = eOut(k / 14)
    sc = scale * (1 + 0.25 * math.exp(-k / 2.5))
    r = LOGO_R * sc
    rm = ring_mask(W / 2, y, r, 16 * sc, 0, 360 * u)
    img = glow(img, rm, ORANGE, 20, a)
    img = paint(img, rm, WHITE, a)
    m = xf(tm('DOJO', ANTON, fit('DOJO', 380), W // 2, int(y)), sc, cy=y)
    img = paint(img, m, WHITE, a * clamp(k / 4))
    ang = (k * 9 - 90) * math.pi / 180
    img = glow(img, circle_mask(W / 2 + math.cos(ang) * r, y + math.sin(ang) * r, 18 * sc), ORANGE, 14, a)
    img = paint(img, circle_mask(W / 2 + math.cos(ang) * r, y + math.sin(ang) * r, 18 * sc), ORANGE, a)
    return img

SPI = [('kB', 68), ('kA', 104), ('m120', 437), ('kC', 56), ('kD', 76), ('kA', 232), ('m120', 168), ('K', 870), ('K', 1330), ('kB', 30)]
@functools.lru_cache(maxsize=16)
def spi_tile(j):
    c, i = SPI[j % len(SPI)]
    return foot(c, i, size=(240, 240), z=(1.0 if c == 'm120' else 1.4) * 1.0)

def sec_D(f):
    if f < 345:
        img = before(1 + .01 * (f - 330))
        u = eOut((f - 330) / 13)
        x, y = lerp(980, CLICK[0], u), lerp(1750, CLICK[1], u)
        img = paint(img, tm('360p', UI, 40, 60, 150, 'lm'), WHITE, .8)
        return cursor(img, x, y, clamp((f - 342) / 3))
    if f < 378:
        k = f - 345; ez = 1 + .01 * (f - 330)
        r = eOut(k / 30) * 2300
        m = cv2.GaussianBlur(circle_mask(*CLICK, r)[..., 0], (0, 0), 3)[..., None]
        img = before(ez) * (1 - m) + after(ez) * m
        rm = ring_mask(*CLICK, r, 22)
        img = glow(img, rm, CYAN, 40, 1.4); img = glow(img, rm, ORANGE, 12, .8); img = paint(img, rm, WHITE)
        img = rings(img, f, 345, *CLICK, WHITE, 2, 300, 10)
        if k < 6: img = cursor(img, CLICK[0], CLICK[1], 1 - k / 6)
        return img
    if f < 405:
        k = f - 378; z = lerp(2.4, 2.8, k / 27)
        dv = int(W / 2 + math.sin(k / 27 * math.pi * 2) * 120)
        L = before(1, z); R = after(1, z)
        img = L.copy(); img[:, dv:] = R[:, dv:]
        line = np.zeros((H, W, 1), np.float32); line[:, dv - 3:dv + 3] = 1
        img = glow(img, line, CYAN, 24, 1.3); img = paint(img, line, WHITE)
        img = paint(img, tm('BEFORE', ANTON, 70, 60, 1760, 'lm'), WHITE, .9)
        img = paint(img, tm('AFTER', ANTON, 70, W - 60, 1760, 'rm'), ORANGE, 1)
        if k < 4: img = img + (1 - k / 4) * 120
        return img
    # spiral of footage tiles collapsing into the logo
    img = bg(f)
    k = f - 405
    if k < 45:
        u = k / 45; rotg = (u ** 2) * 720
        for j in range(26):
            a = math.radians(j * 37 + rotg)
            r = (180 + j * 38) * (1 - eIn(u)) * 1.15
            x, y = W / 2 + math.cos(a) * r, 900 + math.sin(a) * r * 1.3
            s = (0.35 + 0.03 * j) * (1 - eIn(u) * .85)
            tile = spi_tile(j)
            ts = max(8, int(240 * s))
            t2 = cv2.resize(tile, (ts, ts))
            M = cv2.getRotationMatrix2D((ts / 2, ts / 2), -math.degrees(a), 1)
            x0, y0 = int(x - ts / 2), int(y - ts / 2)
            if x0 < 0 or y0 < 0 or x0 + ts > W or y0 + ts > H: continue
            msk = cv2.warpAffine(np.ones((ts, ts), np.float32), M, (ts, ts))[..., None]
            t2 = cv2.warpAffine(t2, M, (ts, ts))
            reg = img[y0:y0 + ts, x0:x0 + ts]
            img[y0:y0 + ts, x0:x0 + ts] = reg * (1 - msk) + t2 * msk
        img = zoom_blur(img, .15 + .3 * eIn(u), W / 2, 900)
        if k > 38: img = img + (k - 38) / 7 * 200
        return img
    img = logo(img, f, 450, 900)
    img = sparks(img, f, 450, W / 2, 900, 3, 40, ORANGE, 12, 160)
    img = rings(img, f, 450, W / 2, 900, WHITE, 3, 900, 14)
    if k < 48: img = img + (1 - (k - 45) / 3) * 180
    return img

# ================================================================== SECTION E  480-570: water / stone / bloom
ev(480, 'splash'); ev(510, 'crack'); ev(525, 'crack2'); ev(540, 'bloom')
CRACKS = []
_r = np.random.default_rng(4)
for _ in range(9):
    x, y = _r.uniform(150, 930), _r.uniform(760, 1160); pts = [(x, y)]
    for _ in range(7):
        x += _r.normal(0, 40); y += _r.normal(0, 40); pts.append((x, y))
    CRACKS.append(np.array(pts, np.int32))
PET = [( _r.uniform(150, 930), _r.uniform(780, 1140), _r.uniform(0, 2 * np.pi), _r.uniform(6, 22), _r.uniform(0, 180)) for _ in range(90)]

def word_mask(w): return tm(w, ANTON, fit(w, 960), W // 2, 960)

def sec_E(f):
    img = bg(f)
    if f < 510:
        k = f - 480; t = f / FPS
        m = word_mask('WATER')
        mx = (xx + np.sin(yy / 50 + t * 9) * 6 * (1 + k / 40)).astype(np.float32)
        my = (yy + np.sin(xx / 70 + t * 6) * 5 - np.clip(np.sin(xx / 23) * 1.2, 0, 1) * k * 2.5 * (yy > 1000)).astype(np.float32)
        mm = cv2.remap(m[..., 0], mx, my - 0, cv2.INTER_LINEAR)[..., None]
        mm = xf(mm, 1 + .35 * math.exp(-k / 2))
        tex = water_tex(f)
        img = glow(img, mm, np.array([255, 160, 40], np.float32), 30, .7)
        img = img * (1 - mm) + tex * mm
        return img
    if f < 540:
        k = f - 510
        m = word_mask('STONE')
        tex = stone_tex()
        drop = 0 if k < 22 else eIn((k - 22) / 8) * 300
        mm = xf(m, 1 + .3 * math.exp(-k / 2), dy=drop)
        img = img * (1 - mm) + xf(tex, dy=drop) * mm
        if k >= 15:
            cm = np.zeros((H, W), np.float32)
            for c in CRACKS[:int(clamp((k - 15) / 4) * len(CRACKS))]:
                cv2.polylines(cm, [c + np.array([0, int(drop)])], False, 1., 5, cv2.LINE_AA)
            img = paint(img, cm[..., None] * mm, BLACK, .9)
        if k >= 22:
            r = np.random.default_rng(k)
            for _ in range(18):
                x = r.uniform(120, 960); y = 1150 + drop * r.uniform(1, 2.5); s = int(r.uniform(6, 18))
                cv2.rectangle(img, (int(x), int(y)), (int(x + s), int(y + s)), (150, 150, 150), -1)
        return img
    k = f - 540
    m = word_mask('BLOOM'); mm = xf(m, 1 + .3 * math.exp(-k / 2))
    tex = np.empty((H, W, 3), np.float32)
    v = (yy / H)[..., None]; tex[:] = np.array([170, 110, 255], np.float32) * (1 - v) + ORANGE * v
    img = glow(img, mm, np.array([180, 120, 255], np.float32), 30, .7)
    img = img * (1 - mm) + tex * mm
    pm = np.zeros((H, W), np.float32); pw = np.zeros((H, W), np.float32)
    for j, (x, y, a, sp, rot) in enumerate(PET):
        d = sp * k * (1 + k / 20)
        px, py = x + math.cos(a) * d, y + math.sin(a) * d + k * k * .6
        tgt = pm if j % 3 else pw
        cv2.ellipse(tgt, (int(px), int(py)), (16, 7), rot + k * 12, 0, 360, 1., -1, cv2.LINE_AA)
    img = paint(img, pm[..., None], np.array([200, 150, 255], np.float32))
    img = paint(img, pw[..., None], WHITE)
    return img

# ================================================================== SECTION F  570-630: two fingers tap four tiles
TILES = [('kB', 20, 3, 'KICK'), ('kC', 20, 2, 'KNEE'), ('m120', 380, 3, 'PUNCH'), ('K', 1306, .7, 'FOCUS')]
TW_, TH_, G_ = 480, 820, 26
TXY = [(W / 2 - G_ / 2 - TW_ / 2, H / 2 - G_ / 2 - TH_ / 2), (W / 2 + G_ / 2 + TW_ / 2, H / 2 - G_ / 2 - TH_ / 2),
       (W / 2 - G_ / 2 - TW_ / 2, H / 2 + G_ / 2 + TH_ / 2), (W / 2 + G_ / 2 + TW_ / 2, H / 2 + G_ / 2 + TH_ / 2)]
TAP = [572, 587, 602, 617]
for t in TAP: ev(t, 'tap')

@functools.lru_cache(maxsize=4)
def tile_word(j):
    lab = TILES[j][3]; x, y = TXY[j]
    return tm(lab, ANTON, 96, int(x), int(y + TH_ / 2 - 80))

def sec_F(f):
    img = bg(f)
    for j, (c, i0, sp, lab) in enumerate(TILES):
        x, y = TXY[j]; t = TAP[j]; k = f - t
        flip = 1.0; shown = k >= 3
        if 0 <= k < 7: flip = abs(math.cos(k / 7 * math.pi))
        w = max(2, int(TW_ * flip))
        if shown:
            ii = i0 + (k * sp if c == 'K' else (k * sp) % 60)
            tile = foot(c, int(ii), size=(TW_, TH_), z=(1.0 if c == 'm120' else 1.6))
        else:
            tile = np.empty((TH_, TW_, 3), np.float32); tile[:] = (28, 26, 26)
        tile = cv2.resize(tile, (w, TH_))
        x0, y0 = int(x - w / 2), int(y - TH_ / 2)
        img[y0:y0 + TH_, x0:x0 + w] = tile
        if shown: img = paint(img, tile_word(j), WHITE, clamp((k - 3) / 2))
        # two fingertips
        kk = f - (t - 6)
        if 0 <= kk < 12:
            press = clamp(kk / 6); up_ = clamp((kk - 7) / 5)
            for s_ in (-1, 1):
                fx, fy = x + s_ * 52, y + 40 + s_ * -12
                r = 46 * (1.35 - .35 * press) * (1 + .3 * up_)
                a = (1 - up_) * .9
                img = paint(img, xf(cv2.GaussianBlur(circle_mask(fx, fy, r)[..., 0], (0, 0), 12)[..., None], dx=8, dy=18), BLACK, a * .5)
                img = paint(img, circle_mask(fx, fy, r), (235, 238, 245), a)
                img = paint(img, ring_mask(fx, fy, r, 3), (180, 180, 190), a)
        img = rings(img, f, t, x + 0, y + 40, WHITE, 2, 260, 9)
    return img

# ================================================================== SECTION G  630-810: rapid showcase
CUTS = [  # (start, len, clip, i0, i1, transition, word, freeze_at_lf)
    (630, 15, 'K', 852, 866, 'zoom', 'HIT.', None),
    (645, 15, 'kD', 40, 76, 'whip', None, 11),
    (660, 15, 'm120', 400, 445, 'glitch', None, 9),
    (675, 15, 'kC', 20, 60, 'flash', None, 10),
    (690, 15, 'K', 1310, 1325, 'zoom', 'AGAIN.', None),
    (705, 15, 'kA', 80, 112, 'whip', None, 10),
    (720, 7, 'kB', 50, 68, 'glitch', None, None),
    (727, 8, 'kA', 220, 236, 'flash', None, None),
    (735, 15, 'm120', 150, 192, 'zoom', None, 11),
    (750, 15, 'K', 864, 880, 'whip', 'HARDER.', None),
    (765, 15, 'kB', 40, 80, 'glitch', None, 11),
    (780, 8, 'kD', 50, 76, 'flash', None, None),
    (788, 7, 'kC', 40, 56, 'whip', None, None),
    (795, 15, 'K', 1326, 1341, 'zoom', None, None),
]
for c in CUTS:
    ev(c[0], 'whoosh' if c[5] in ('whip', 'zoom') else 'glitch')
    if c[7] is not None: ev(c[0] + c[7], 'hit')
    if c[6]: ev(c[0], 'slam')

def sec_G(f):
    for (s, n, c, i0, i1, tr, word, fz) in CUTS:
        if s <= f < s + n: break
    k = f - s
    if fz is not None and k >= fz:
        i = lerp(i0, i1, fz / n) if c != 'm120' else {660: 437, 735: 188}.get(s, lerp(i0, i1, fz / n))
        ez = 1.12 + .03 * (k - fz)
    else:
        i = lerp(i0, i1, k / n); ez = 1 + .02 * k
    img = foot(c, i, ez, dx=0)
    if fz is not None and k >= fz:
        kk = k - fz
        if kk < 2: img = img * .4 + 255 * .6
        img = rings(img, f, s + fz, W / 2, H * .5, ORANGE if s % 2 else WHITE, 3, 900, 8)
    a = 1 - clamp(k / 6)
    if tr == 'zoom': img = zoom_blur(img, .3 * a)
    elif tr == 'whip': img = whip(img, (1 if s % 2 else -1) * 260 * a ** 2)
    elif tr == 'glitch': img = glitch(img, f, a * 1.5)
    elif tr == 'flash' and k < 3: img = img * .3 + 255 * .7 * (1 - k / 3)
    if word: img = slam_text(img, f, s, word, 520, 820, life=12)
    return img

# ================================================================== SECTION H  810-900: slogan + logo + name
HO = 120   # the slogan section was moved back by the trophy section
ev(930, 'slam'); ev(937, 'slam'); ev(945, 'slam2'); ev(960, 'boom'); ev(978, 'type')
def sec_H(f):
    img = bg(f)
    k = f - 810
    if f < 846:
        out = eIn((f - 838) / 8)
        for j, (wd, t0, y, col) in enumerate([('BUILT', 810, 640, WHITE), ('FROM', 817, 950, WHITE), ('SWEAT.', 825, 1260, ORANGE)]):
            if f < t0: continue
            kk = f - t0
            m = tm(wd, ANTON, fit(wd, 860 if j != 1 else 520), W // 2, y)
            sc = (1 + .45 * math.exp(-kk / 1.8)) * (1 + out * 2)
            mm = xf(m, sc, cy=y)
            if j == 2: img = glow(img, mm, ORANGE, 30, .9 * (1 - out))
            img = paint(img, mm, col, 1 - out)
        return zoom_blur(img, .3 * out)
    img = logo(img, f, 840, 820)
    img = rings(img, f, 840, W / 2, 820, WHITE, 3, 900, 14)
    if f < 843: img = img + (1 - (f - 840) / 3) * 200
    name = 'FARAMARZ BEHBOODI'
    n = int(clamp((f - 858) / 14) * len(name) + .999)
    if n > 0:
        m = tm(name[:n] + ' ' * (len(name) - n), ANTON, 74, W // 2, 1290, 'mm', 10)
        img = glow(img, m, ORANGE, 16, .5)
        img = paint(img, m, WHITE)
        ul = np.zeros((H, W, 1), np.float32); wv = int(clamp((f - 868) / 10) * 300)
        ul[1350:1356, W // 2 - wv:W // 2 + wv] = 1
        img = paint(img, ul, ORANGE)
    if f >= 894: img = img * (1 - (f - 893) / 7)
    return img


# ================================================================== SECTION T  810-930: the user's trophy in 3D
import cup3d
TT0 = 810
ev(810, 'trophy_in'); ev(825, 'boom'); ev(839, 'spin'); ev(855, 'hit'); ev(869, 'spin'); ev(885, 'slam2')
ev(900, 'shine'); ev(914, 'riser_s'); ev(915, 'spin')
FOC_TOP = 330.0                       # texture row of the bowl (close-up target)

def cup_cam(k):
    """k = frames since 810 (float) -> theta, scale, focus row, roll"""
    th0 = 0.35
    if k < 15:
        u = eOut(k / 15); return -6 * math.pi * (1 - u), lerp(0.10, 0.95, u), cup3d.TH / 2, -25 * (1 - u)
    if k < 30:
        u = (k - 15) / 15; return th0 * eOut(u), lerp(.95, 1.0, u), cup3d.TH / 2, 0
    if k < 45:
        u = eIO((k - 30) / 15)
        return th0 + 4 * math.pi * u, lerp(1.0, 2.4, u), lerp(cup3d.TH / 2, FOC_TOP, u), 12 * math.sin(u * math.pi)
    if k < 60:
        u = (k - 45) / 15; return th0 + 4 * math.pi - 0.6 * u, lerp(2.4, 2.6, u), FOC_TOP, -3 * u
    if k < 75:
        u = eIO((k - 60) / 15)
        return th0 + 4 * math.pi - .6 + (2 * math.pi + .25) * u, lerp(2.6, 0.9, eOut((k - 60) / 15)), lerp(FOC_TOP, cup3d.TH / 2, u), lerp(-3, 0, u) - 10 * math.sin(u * math.pi)
    base = th0 + 6 * math.pi - .35
    if k < 105:
        u = (k - 75) / 30; return base + .7 * u, lerp(.9, 1.0, u), cup3d.TH / 2, 0
    u = eIn((k - 105) / 15)
    return base + .7 + 2 * math.pi * u, lerp(1.0, 4.5, u), lerp(cup3d.TH / 2, FOC_TOP + 120, u), 0

_r = np.random.default_rng(21)
ORB = [(_r.uniform(0, 2 * np.pi), _r.choice([330, 400, 470]), _r.uniform(-.35, .15), _r.uniform(2, 6)) for _ in range(70)]
ryy, rxx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)

def stage(f, cx, cy, sc, pulse):
    img = bg(f)
    d = np.sqrt(((xx - cx) / 1.0) ** 2 + ((yy - cy) / 1.3) ** 2)
    img += (np.exp(-d / (380 * max(sc, .5))) * (70 + 60 * pulse))[..., None] * np.array([0.35, 0.65, 1.0], np.float32)
    ang = np.arctan2(ryy * 4 - cy, rxx * 4 - cx)
    rays = ((np.sin(ang * 14 + f * .07) + 1) / 2) ** 10 * np.exp(-np.hypot(rxx * 4 - cx, ryy * 4 - cy) / 900)
    rays = cv2.resize(rays.astype(np.float32), (W, H))[..., None]
    img += rays * (90 + 120 * pulse) * np.array([0.4, 0.75, 1.0], np.float32)
    return img

def orbit_layer(img, f, k, cx, ycen, sc, theta, front):
    m = np.zeros((H, W), np.float32)
    for (a0, rr, hh, sz) in ORB:
        ps = a0 + theta * 1.0 + k * 0.05
        z = math.cos(ps)
        if (z > 0) != front: continue
        x = cx + rr * sc * math.sin(ps); y = ycen + hh * 400 * sc + rr * sc * .22 * z
        r = sz * sc * (1 + .5 * z)
        if -20 < x < W + 20 and -20 < y < H + 20:
            cv2.circle(m, (int(x), int(y)), max(1, int(r)), 1., -1, cv2.LINE_AA)
    m = m[..., None]
    img = glow(img, m, np.array([60, 190, 255], np.float32), 8, .9)
    return paint(img, m, np.array([170, 235, 255], np.float32), .95)

def floor_ring(img, cx, y, sc, a, extra=0):
    m = np.zeros((H, W), np.float32)
    cv2.ellipse(m, (int(cx), int(y)), (int(320 * sc + extra), int(70 * sc + extra * .22)), 0, 0, 360, 1., max(2, int(5 * sc)), cv2.LINE_AA)
    m = m[..., None]
    img = glow(img, m, ORANGE, 16, a); return paint(img, m, np.array([150, 210, 255], np.float32), a)

def sec_T(f):
    k = f - TT0
    th, sc, foc, roll = cup_cam(k)
    thp = cup_cam(k - .6)[0]
    dth = abs(th - thp)
    n = int(clamp(dth / .1, 1, 7))
    thetas = [lerp(thp, th, (j + 1) / n) for j in range(n)] if n > 1 else None
    cx = W / 2; cyc = 930 + (cup3d.TH / 2 - foc) * sc          # screen y of the cup's centre
    base_y = cyc + cup3d.TH / 2 * sc
    pulse = max([math.exp(-(f - t) / 3) for t in (825, 855, 885, 900) if f >= t] + [0])
    img = stage(f, cx, cyc - 120 * sc, sc, pulse)
    img = floor_ring(img, cx, base_y, sc, .8)
    for t in (825, 885):
        if 0 <= f - t < 16: img = floor_ring(img, cx, base_y, sc, 1 - (f - t) / 16, (f - t) * 60)
    img = orbit_layer(img, f, k, cx, cyc, sc, th, False)
    col, a = cup3d.render(th, sc, cx, cyc, roll, thetas)
    img = img * (1 - a) + col
    img = orbit_layer(img, f, k, cx, cyc, sc, th, True)
    if 0 <= f - 900 < 12:     # shine sweep across the cup
        u = (f - 900) / 12
        band = np.exp(-((xx - lerp(-300, W + 300, u) + (yy - cyc) * .5) / 60) ** 2)[..., None]
        img = img + band * a * 200
    img = sparks(img, f, 825, cx, base_y, 31, 40, np.array([80, 200, 255], np.float32), 12, 160)
    img = sparks(img, f, 885, cx, base_y, 32, 40, np.array([80, 200, 255], np.float32), 12, 160)
    img = rings(img, f, 855, cx, cyc, WHITE, 3, 900, 12)
    # zoom blur on the fast moves
    if k < 10: img = zoom_blur(img, .35 * (1 - k / 10), cx, cyc)
    if 60 <= k < 72: img = zoom_blur(img, .25 * math.sin((k - 60) / 12 * math.pi), cx, cyc)
    if k >= 105: img = zoom_blur(img, .4 * eIn((k - 105) / 15), cx, 930)
    if k < 2: img = img * .3 + 255 * .7
    if k >= 117: img = img + (k - 116) / 3 * 255
    return img

SECTIONS = [(0, 90, sec_A), (90, 240, sec_B), (240, 330, sec_C), (330, 480, sec_D), (480, 570, sec_E),
            (570, 630, sec_F), (630, 810, sec_G), (810, 930, sec_T), (930, 1020, lambda f: sec_H(f - HO))]

# ------------------------------------------------------------------ global juice
HARD = sorted(set(t for t, k in EV if k in ('hit', 'boom', 'slam', 'slam2', 'tap', 'click', 'split', 'crack', 'crack2', 'splash', 'bloom', 'pop')))
def energy(f):
    e = 0.0
    for t in HARD:
        if 0 <= f - t < 12: e = max(e, math.exp(-(f - t) / 2.6) * (1.0 if t in HIT_T else .6))
    b = (f % B); e = max(e, .28 * math.exp(-b / 2.2))
    return e
HIT_T = set(t for t, k in EV if k in ('hit', 'boom'))

rng = np.random.default_rng(7)
GRAIN = [rng.normal(0, 7, (H // 2, W // 2)).astype(np.float32) for _ in range(8)]

def post(img, f):
    e = energy(f)
    r = np.random.default_rng(f * 7 + 1)
    hand = 5.0
    dx, dy = r.normal(0, hand + 46 * e, 2)
    rot = r.normal(0, .25 + 1.6 * e)
    sc = 1 + 0.07 * e + 0.02
    img = xf(img, sc, rot, dx, dy)
    s = int(10 * e)
    if s >= 2:
        img[..., 2] = np.roll(img[..., 2], s, axis=1); img[..., 0] = np.roll(img[..., 0], -s, axis=1)
    g = cv2.resize(GRAIN[f % 8], (W, H))[..., None]
    img = img + g
    return np.clip(img, 0, 255).astype(np.uint8)

def render(f):
    for a, b, fn in SECTIONS:
        if a <= f < b: return post(fn(f), f)

if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == '--still':
        os.makedirs('out', exist_ok=True)
        for s in args[1].split(','):
            cv2.imwrite(f'out/still_{int(s):04d}.jpg', render(int(s)), [cv2.IMWRITE_JPEG_QUALITY, 88])
        sys.exit()
    if args and args[0] == '--events':
        print(sorted(EV)); sys.exit()
    lo, hi = 0, NF
    if args and args[0] == '--range': lo, hi = map(int, args[1].split(':'))
    out = args[-1] if args and args[-1].endswith('.mp4') else 'out/video.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(lo, hi):
        p.stdin.write(render(f).tobytes())
        if f % 30 == 0: print(f, flush=True)
    p.stdin.close(); p.wait()
