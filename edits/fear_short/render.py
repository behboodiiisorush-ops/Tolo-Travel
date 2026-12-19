# «ترس برادر مرگ است» — cinematic vertical edit: graded, upscaled footage, speed ramps,
# light leaks and word-by-word kinetic Persian title (no dark masks around the fighters).
import sys, math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from timeline import TL, NF, HITS, SLOW, WORD_AT, END0

W, H = 1080, 1920
RED = (235, 35, 35)
FA = 'fonts/Vazirmatn-FD-ExtraBold.ttf'
AN = 'fonts/Anton-Regular.ttf'
IN = 'fonts/Inter.ttf'


@functools.lru_cache(None)
def font(p, s):
    return ImageFont.truetype(p, s)


@functools.lru_cache(512)
def text_img(t, p, s, col=(255, 255, 255), stroke=0, scol=(0, 0, 0), spacing=0):
    f = font(p, s)
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    if spacing:
        t = (' ' * 0).join(t)
    b = d.textbbox((0, 0), t, font=f, stroke_width=stroke)
    im = Image.new('RGBA', (b[2] - b[0] + 16, b[3] - b[1] + 16), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((8 - b[0], 8 - b[1]), t, font=f, fill=col + (255,), stroke_width=stroke,
                            stroke_fill=scol + (255,))
    return np.array(im)


def paste(c, rgba, cx, cy, scale=1.0, alpha=1.0, blur=0):
    if alpha <= .01 or scale <= .02:
        return
    im = rgba
    if abs(scale - 1) > .01:
        im = cv2.resize(im, (max(1, int(im.shape[1] * scale)), max(1, int(im.shape[0] * scale))))
    if blur > .5:
        im = cv2.GaussianBlur(im, (0, 0), blur)
    h, w = im.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb:
        return
    s = im[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32)
    a = s[..., 3:4] / 255 * alpha
    c[ya:yb, xa:xb] = (c[ya:yb, xa:xb] * (1 - a) + s[..., 2::-1] * a).astype(np.uint8)


# ---- footage + grade ----------------------------------------------------------------
@functools.lru_cache(6)
def src_frame(n):
    im = cv2.imread(f'cache/up/{n:04d}.jpg')
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
    return grade(im)


def grade(im):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)
    blue = np.exp(-((hsv[..., 0] - 108) / 14) ** 2)          # the very blue mats
    hsv[..., 1] *= (1 - .55 * blue) * .85
    hsv[..., 2] *= 1 - .18 * blue
    f = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32) / 255
    f = np.clip(f, 0, 1)
    f = f * f * (3 - 2 * f) * .35 + f * .65                   # S-curve contrast
    lum = f.mean(2, keepdims=True)
    f += (1 - lum) * np.array([.045, .03, -.01]) + lum * np.array([-.03, .0, .045])   # teal shadows, warm highs
    return np.clip(f * 255, 0, 255)


def footage(src):
    a = int(math.floor(src)); t = src - a
    if t < .02:
        return src_frame(a).copy()
    return src_frame(a) * (1 - t) + src_frame(a + 1) * t


def energy(f):
    e = 0
    for of, _ in HITS:
        d = f - of
        if 0 <= d < 16:
            e = max(e, (1.25 if of in SLOW else 1) * math.exp(-d / (6 if of in SLOW else 3.2)))
    for of, _ in WORD_AT:
        d = f - of
        if 0 <= d < 12:
            e = max(e, .8 * math.exp(-d / 3))
    return e


rng = np.random.default_rng(3)
SH = rng.normal(size=(NF + 5, 2))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def leak(f):
    """warm light leak sweeping in from a corner after each hit (additive, never dark)."""
    out = 0
    for i, (of, _) in enumerate(HITS + [(w, None) for w, _ in WORD_AT]):
        d = f - of
        if 0 <= d < 22:
            k = math.exp(-d / 7) * (1 - math.exp(-(d + 1) / 1.5))
            cx = [0, W, 0, W][i % 4] + (d * 18 if i % 2 == 0 else -d * 18)
            cy = [H * .2, H * .35, H * .8, H * .65][i % 4]
            g = np.exp(-(((xx - cx) / 520) ** 2 + ((yy - cy) / 700) ** 2))
            out = out + g * k
    if isinstance(out, int):
        return None
    return np.clip(out, 0, 1.4)[..., None] * np.array([40, 120, 255], np.float32)   # bgr orange


def ease(x):
    x = min(1, max(0, x)); return 1 - (1 - x) ** 3


# word layout: one RTL line at the top, words land one by one
WS = [w for _, w in WORD_AT]
WIMG = [text_img(w, FA, 190, RED if w == 'مرگ' else (255, 255, 255), 8, (10, 10, 10)) for w in WS]
GAP = 34
TOT = sum(i.shape[1] for i in WIMG) + GAP * (len(WIMG) - 1)
SC = min(1, 1010 / TOT)
XS = []
xr = W / 2 + TOT * SC / 2
for im in WIMG:
    w = im.shape[1] * SC
    XS.append(xr - w / 2); xr -= w + GAP * SC
WY = 330
TITLE_OFF = HITS[5][0] + 8          # title leaves after the run of kicks


def frame(f):
    d = TL[f]
    e = energy(f)
    img = footage(min(d['src'], 462))
    if d['part'] == 'end':
        j = d['j']; k = ease(j / 25)
        img = cv2.GaussianBlur(img, (0, 0), .1 + 10 * k)
        img = img * (1 - .25 * k) + 255 * .04 * k
    if d['part'] == 'slow':
        g = img.mean(2, keepdims=True); img = img * .6 + g * .4
    lk = leak(f)
    if lk is not None:
        img = img + lk
    img = np.clip(img, 0, 255).astype(np.uint8)
    # zoom punch + shake (+ slow push in the end card)
    z = 1 + .07 * e + (.05 if d['part'] == 'slow' else 0)
    if d['part'] == 'end':
        z += .06 * d['j'] / 80
    sh = SH[f] * 20 * e
    M = np.float32([[z, 0, (1 - z) * W / 2 + sh[0]], [0, z, (1 - z) * H / 2 + sh[1]]])
    c = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    sp = int(9 * e)
    if sp:
        c[..., 2] = np.roll(c[..., 2], sp, 1); c[..., 0] = np.roll(c[..., 0], -sp, 1)
    hit_now = [of for of, _ in HITS if of == f] + [w for w, _ in WORD_AT if w == f]
    if hit_now:
        c = (c * .5 + 255 * .5).astype(np.uint8)
    elif any(of == f - 1 for of, _ in HITS):
        c = (c * .82 + 255 * .18).astype(np.uint8)

    # kinetic title, word by word
    if d['part'] != 'end' and f < TITLE_OFF + 12:
        out_a = 1 if f < TITLE_OFF else max(0, 1 - (f - TITLE_OFF) / 12)
        for (wf, w), im, x in zip(WORD_AT, WIMG, XS):
            if f < wf - 3:
                continue
            t = (f - wf + 3) / 6
            s = SC * (2.1 - 1.1 * ease(t))
            paste(c, im, x, WY, scale=s, alpha=min(1, t * 1.6) * out_a, blur=max(0, (1 - t) * 6))
        if f >= WORD_AT[-1][0] + 4:
            t = (f - WORD_AT[-1][0] - 4) / 10
            paste(c, text_img('FEAR IS THE BROTHER OF DEATH', IN, 34, (235, 235, 235), 2), W / 2, WY + 120,
                  alpha=min(1, t) * out_a)
    if d['part'] == 'slow':
        paste(c, text_img('SLOW MOTION', AN, 40, (255, 255, 255), 2), W / 2, 190, alpha=.85)
    if d['part'] == 'end':
        j = d['j']
        t1 = (j - 6) / 8
        if t1 > 0:
            paste(c, text_img('ترس', FA, 300, (255, 255, 255), 10, (10, 10, 10)), W / 2, 700,
                  scale=2 - ease(t1), alpha=min(1, t1 * 1.5), blur=max(0, (1 - t1) * 8))
        t2 = (j - 16) / 8
        if t2 > 0:
            line = text_img('برادرِ', FA, 170, (255, 255, 255), 8, (10, 10, 10))
            dead = text_img('مرگ است', FA, 170, RED, 8, (10, 10, 10))
            tw = line.shape[1] + dead.shape[1] + 30
            xr = W / 2 + tw / 2
            paste(c, line, xr - line.shape[1] / 2, 960, scale=1.5 - .5 * ease(t2), alpha=min(1, t2 * 1.5))
            t3 = (j - 24) / 8
            if t3 > 0:
                paste(c, dead, xr - line.shape[1] - 30 - dead.shape[1] / 2, 960, scale=1.6 - .6 * ease(t3),
                      alpha=min(1, t3 * 1.5), blur=max(0, (1 - t3) * 6))
        t4 = (j - 34) / 10
        if t4 > 0:
            paste(c, text_img('FEAR IS THE BROTHER OF DEATH', IN, 44, (240, 240, 240), 3), W / 2, 1110, alpha=min(1, t4))
            paste(c, text_img('KYOKUSHIN KARATE', AN, 64, RED, 3), W / 2, 1560, alpha=min(1, (j - 44) / 10))
            paste(c, text_img('SENSEI FARAMARZ BEHBOODI', AN, 56, (255, 255, 255), 3), W / 2, 1650,
                  alpha=min(1, max(0, (j - 50) / 10)))
    # grain
    g = rng.integers(-8, 9, size=(H // 2, W // 2), dtype=np.int16)
    g = cv2.resize(g.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
    return np.clip(c.astype(np.float32) + g, 0, 255).astype(np.uint8)


if __name__ == '__main__':
    a, b = int(sys.argv[1]), int(sys.argv[2])
    if len(sys.argv) > 3:
        for f in map(int, sys.argv[3].split(',')):
            cv2.imwrite(f'out/still_{f:04d}.jpg', frame(f), [cv2.IMWRITE_JPEG_QUALITY, 85])
        sys.exit()
    o = sys.stdout.buffer
    for f in range(a, min(b, NF)):
        o.write(frame(f).tobytes())
