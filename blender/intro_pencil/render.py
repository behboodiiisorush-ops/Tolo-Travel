# «اینتروی مداد» — one continuous shot: a pencil sketches the Agetobudi logo on paper,
# colour bleeds out of the lines, the paper falls into darkness, the red ring ignites.
# usage: python3 render.py 1920 1080 out_dir     (or 1080 1920 for the vertical Short)
import sys, os, json, math
import numpy as np, cv2

W, H = int(sys.argv[1]), int(sys.argv[2])
OUT = sys.argv[3]
os.makedirs(OUT, exist_ok=True)
FPS, DUR = 30, 12.0
N = int(FPS * DUR)
S = 2.0                      # world px per logo px (sketch drawn at 2x for crisp zoom)
PAD = 900                    # paper margin around the logo (world px)
LOGO = 1254
WW = int(LOGO * S + 2 * PAD) # world size
rng = np.random.default_rng(7)
ONLY = set(int(x) for x in os.environ.get('ONLY','').split(',') if x)

def ease(x):  return x * x * (3 - 2 * x)
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a))

# ---------- strokes ----------
raw = json.load(open('strokes.json'))
strokes = []
for p in raw:
    p = np.array(p, np.float32)
    L = np.sum(np.linalg.norm(np.diff(p, axis=0), axis=1)) if len(p) > 1 else 0
    m = p.mean(0)
    # drop the noisy forest specks around the head (top band, short)
    if m[1] < 240 and L < 160 and not (500 < m[0] < 760 and m[1] > 90): continue
    if L < 30: continue
    strokes.append(p * S + PAD)
pts, seglen, owner = [], [], []
for i, p in enumerate(strokes):
    for a, b in zip(p[:-1], p[1:]):
        pts.append((a, b)); seglen.append(float(np.linalg.norm(b - a))); owner.append(i)
seglen = np.array(seglen); cum = np.concatenate([[0], np.cumsum(seglen)]); TOT = cum[-1]
print('strokes', len(strokes), 'segments', len(pts), 'length', int(TOT))

T_DRAW0, T_DRAW1 = 0.55, 6.4      # pencil drawing window
def drawn_len(t):
    u = seg(t, T_DRAW0, T_DRAW1)
    return TOT * (0.55 * u ** 2.2 + 0.45 * u) if u < 1 else TOT   # slow start (ring), then rushes

def tip_at(L):
    i = int(np.searchsorted(cum, L, side='right') - 1)
    i = min(max(i, 0), len(pts) - 1)
    a, b = pts[i]; f = 0 if seglen[i] == 0 else (L - cum[i]) / seglen[i]
    return a + (b - a) * clamp(f), i

# ---------- static layers (world) ----------
paper = np.full((WW, WW, 3), (221, 229, 236), np.float32)          # BGR warm off-white
n = rng.normal(0, 1, (WW // 4, WW // 4)).astype(np.float32)
n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 2), (WW, WW))
fib = cv2.resize(rng.normal(0, 1, (WW // 2, WW // 2)).astype(np.float32), (WW, WW))
paper += (n * 5 + fib * 3)[..., None]
yy, xx = np.mgrid[0:WW, 0:WW].astype(np.float32); c0 = WW / 2
r = np.sqrt((xx - c0) ** 2 + (yy - c0) ** 2) / (WW / 2)
paper *= (1 - 0.18 * r ** 2)[..., None]                              # lamp falloff
paper = np.clip(paper, 0, 255)

logo = cv2.imread('../brand/agetobudi_logo.png', cv2.IMREAD_UNCHANGED).astype(np.float32)
lw = int(LOGO * S)
logo = cv2.resize(logo, (lw, lw), interpolation=cv2.INTER_CUBIC)
col = np.zeros((WW, WW, 3), np.float32); la = np.zeros((WW, WW), np.float32)
col[PAD:PAD + lw, PAD:PAD + lw] = logo[..., :3]; la[PAD:PAD + lw, PAD:PAD + lw] = logo[..., 3] / 255
# red glow halo around the ring
ring = np.zeros((WW, WW), np.float32)
cv2.circle(ring, (int(c0), int(c0)), int(600 * S), 1.0, int(14 * S), cv2.LINE_AA)
glow = cv2.GaussianBlur(ring, (0, 0), 60) * 2.2 + cv2.GaussianBlur(ring, (0, 0), 18) * 1.2
dist = np.sqrt((xx - c0) ** 2 + (yy - c0) ** 2)
la *= np.clip((628 * S - dist) / (6 * S), 0, 1)   # keep only the round badge
del xx, yy, n, fib

sketch = np.zeros((WW, WW), np.float32)   # graphite alpha, grows each frame

# ---------- pencil sprite (screen space, drawn once) ----------
def make_pencil(Lp=620, Wp=46):
    img = np.zeros((Wp * 3, Lp + 40, 4), np.float32)
    cy = img.shape[0] // 2
    tipL, woodL = 26, 96
    # body (black lacquer, hex shading) from x=woodL..Lp-70
    for k, (shade, off) in enumerate([(38, -Wp // 3), (62, 0), (28, Wp // 3)]):
        cv2.rectangle(img, (woodL, cy + off - Wp // 6), (Lp - 70, cy + off + Wp // 6), (shade, shade, shade + 4, 255), -1)
    cv2.line(img, (woodL, cy - 4), (Lp - 70, cy - 4), (120, 120, 128, 255), 2, cv2.LINE_AA)   # highlight
    # red ferrule + eraser
    cv2.rectangle(img, (Lp - 70, cy - Wp // 2), (Lp - 30, cy + Wp // 2), (40, 40, 200, 255), -1)
    for x in range(Lp - 66, Lp - 30, 8): cv2.line(img, (x, cy - Wp // 2), (x, cy + Wp // 2), (30, 30, 150, 255), 2)
    cv2.rectangle(img, (Lp - 30, cy - Wp // 2 + 3), (Lp + 6, cy + Wp // 2 - 3), (120, 110, 190, 255), -1)
    # wood cone and graphite tip
    cone = np.array([[tipL, cy - 6], [woodL, cy - Wp // 2], [woodL, cy + Wp // 2], [tipL, cy + 6]], np.int32)
    cv2.fillPoly(img, [cone], (150, 190, 222, 255), cv2.LINE_AA)
    cv2.polylines(img, [cone], False, (90, 130, 170, 255), 2, cv2.LINE_AA)
    tip = np.array([[2, cy], [tipL, cy - 7], [tipL, cy + 7]], np.int32)
    cv2.fillPoly(img, [tip], (45, 45, 48, 255), cv2.LINE_AA)
    return img, (2, cy)
PEN, PEN_TIP = make_pencil()

def paste(dst, src, x, y, alpha_mul=1.0):
    h, w = src.shape[:2]; x0, y0 = int(round(x)), int(round(y))
    X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + w, dst.shape[1]), min(y0 + h, dst.shape[0])
    if X1 <= X0 or Y1 <= Y0: return
    s = src[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; a = s[..., 3:4] / 255 * alpha_mul
    dst[Y0:Y1, X0:X1] = dst[Y0:Y1, X0:X1] * (1 - a) + s[..., :3] * a

def rot_sprite(img, ang, scale):
    h, w = img.shape[:2]; tx, ty = PEN_TIP
    M = cv2.getRotationMatrix2D((tx, ty), ang, scale)
    cs = abs(M[0, 0]); sn = abs(M[0, 1]); nw = int(w * cs + h * sn) * 2 + 10; nh = nw
    M[0, 2] += nw / 2 - tx; M[1, 2] += nh / 2 - ty
    return cv2.warpAffine(img, M, (nw, nh), flags=cv2.INTER_LINEAR), (nw / 2, nh / 2)

# ---------- camera ----------
full_zoom = min(W, H) / (LOGO * S) * 0.9          # whole logo on screen
start = tip_at(0)[0]
tips = []                                         # smoothed tip path for the camera
sm = start.copy()
for f in range(N):
    t = f / FPS; p = tip_at(drawn_len(t))[0]
    sm = sm + (p - sm) * 0.12; tips.append(sm.copy())

def camera(t, f):
    c = np.array([c0, c0], np.float32)
    pull = ease(seg(t, 0.3, 5.4))
    z = full_zoom * (3.4 * (1 - pull) + 1.0 * pull)
    ctr = tips[f] * (1 - pull) + c * pull
    # slow drift while held, then a final push-in toward the figure / title
    z *= 1 + 0.05 * ease(seg(t, 5.4, 8.6)) + 0.06 * ease(seg(t, 8.8, 9.6))
    # then ease back and lift the badge so the signature line fits below it
    back = ease(seg(t, 9.5, 11.4))
    z *= 1 - 0.17 * back
    ctr = ctr + np.array([0, 140 * S * back], np.float32)
    return z, ctr

# ---------- signature line ----------
from PIL import Image, ImageDraw, ImageFont
SIG = "AN ORIGINAL BY AGETOBUDI"
fs = int(min(W, H) * 0.042)
font = ImageFont.truetype('../fonts/Vazirmatn-FD-ExtraBold.ttf', fs)
sp = int(fs * 0.32)
wid = sum(font.getbbox(ch)[2] - font.getbbox(ch)[0] if ch != ' ' else fs // 3 for ch in SIG) + sp * (len(SIG) - 1)
timg = Image.new('L', (wid + 40, fs * 2), 0); d = ImageDraw.Draw(timg); x = 20
for ch in SIG:
    if ch == ' ': x += fs // 3 + sp; continue
    bb = font.getbbox(ch); d.text((x - bb[0], fs // 3), ch, font=font, fill=255); x += bb[2] - bb[0] + sp
TXT = np.array(timg, np.float32) / 255
TXT_GLOW = cv2.GaussianBlur(TXT, (0, 0), fs * 0.25)
TY = int(H * (0.885 if W > H else 0.70))

# ---------- embers ----------
E = 160
emb = dict(x=rng.uniform(-1, 1, E), y=rng.uniform(-1, 1, E), v=rng.uniform(0.4, 1.2, E),
           s=rng.uniform(1.2, 3.5, E), ph=rng.uniform(0, 6.28, E))

prev_L = 0.0
for f in range(N):
    t = f / FPS
    L = drawn_len(t)
    # --- graphite: draw newly covered segments
    i0 = int(np.searchsorted(cum, prev_L, side='right') - 1); i1 = int(np.searchsorted(cum, L, side='right') - 1)
    for i in range(max(i0, 0), min(i1 + 1, len(pts))):
        a, b = pts[i]
        if cum[i + 1] > L:   # partial last segment
            fr = (L - cum[i]) / max(seglen[i], 1e-6); b = a + (b - a) * clamp(fr)
        th = 3 if rng.random() < 0.8 else 2
        cv2.line(sketch, tuple(np.int32(a * 4)), tuple(np.int32(b * 4)), 0.82, th, cv2.LINE_AA, 2)
        if rng.random() < 0.35:   # sketchy second pass, slightly offset
            o = rng.normal(0, 1.4, 2)
            cv2.line(sketch, tuple(np.int32((a + o) * 4)), tuple(np.int32((b + o) * 4)), 0.35, 2, cv2.LINE_AA, 2)
    prev_L = L

    z, ctr = camera(t, f)
    M = np.float32([[z, 0, W / 2 - ctr[0] * z], [0, z, H / 2 - ctr[1] * z]])
    warp = lambda img, interp=cv2.INTER_LINEAR: cv2.warpAffine(img, M, (W, H), flags=interp, borderMode=cv2.BORDER_REPLICATE)

    pap = warp(paper)
    sk = warp(sketch)
    # --- darkness falls: paper -> black, outward from the logo centre
    dark = ease(seg(t, 6.6, 8.8))
    reveal = ease(seg(t, 6.4, 9.0))
    # colour bleeds out of the graphite lines: dilated line mask + radial front
    grow = int(2 + 60 * reveal)
    lines = cv2.dilate(sk, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (grow * 2 + 1, grow * 2 + 1))) if reveal > 0 else sk * 0
    front = np.clip((reveal * 1.25 * 700 * S - warp(dist)) / (90 * S) , 0, 1)
    cm = np.clip(np.maximum(lines * 1.2 * reveal ** 0.5, front), 0, 1) * warp(la)
    cm = cv2.GaussianBlur(cm, (0, 0), 1.2)
    bg = pap * (1 - dark) + np.array([8, 6, 10], np.float32) * dark
    img = bg * (1 - sk[..., None] * (1 - 0.7 * reveal)) + np.array([48, 46, 46], np.float32) * sk[..., None] * (1 - 0.7 * reveal)
    img = img * (1 - cm[..., None]) + warp(col) * cm[..., None]
    # graphite lines glow faintly red as they burn into colour
    burn = math.sin(math.pi * seg(t, 6.4, 8.6)) * 0.7
    img += (sk * burn)[..., None] * np.array([20, 40, 255], np.float32) * 0.6
    # --- ring ignition at 9.0 s
    ign = seg(t, 8.95, 9.35); pulse = 0.0
    if t >= 8.95:
        pulse = (1.6 * math.exp(-(t - 9.0) * 3.2) if t > 9.0 else ign * 1.6) + 0.55 + 0.08 * math.sin(t * 5)
        img += (warp(glow) * pulse)[..., None] * np.array([30, 40, 255], np.float32) * 0.55
        flash = max(0.0, 0.5 * math.exp(-(t - 9.0) * 9)) if t > 9.0 else 0
        img = img + flash * 255
    # --- embers rising after the ignition
    if t > 9.0:
        k = (t - 9.0)
        for j in range(E):
            ex = W / 2 + emb['x'][j] * W * 0.5 + 18 * math.sin(k * 1.7 + emb['ph'][j])
            ey = H * (1.05 - ((emb['y'][j] + 1) / 2 * 0.3 + k * 0.12 * emb['v'][j]) % 1.1)
            a = max(0.0, min(1, k * 2) * (0.5 + 0.5 * math.sin(k * 6 + emb['ph'][j])))
            cv2.circle(img, (int(ex), int(ey)), int(emb['s'][j]), (60 * a, 110 * a, 255 * a), -1, cv2.LINE_AA)
    # --- signature fades in, letters settle from a soft blur
    sa = ease(seg(t, 10.0, 11.0))
    if sa > 0:
        th, tw = TXT.shape; x0 = (W - tw) // 2; y0 = TY - th // 2
        blur = (1 - sa) * 6
        tx = cv2.GaussianBlur(TXT, (0, 0), blur) if blur > 0.3 else TXT
        reg = img[y0:y0 + th, x0:x0 + tw]
        reg += (TXT_GLOW * sa * 0.8)[..., None] * np.array([20, 30, 230], np.float32)
        reg[:] = reg * (1 - (tx * sa)[..., None]) + (tx * sa)[..., None] * np.array([235, 235, 240], np.float32)
    # --- pencil (+ soft shadow); flies off up-right after the last stroke
    if t < 7.4:
        tp, si = tip_at(L)
        sx, sy = (tp[0] * z + M[0, 2]), (tp[1] * z + M[1, 2])
        out = ease(seg(t, T_DRAW1, 7.3))
        wob = 4 * math.sin(t * 23) + 2 * math.sin(t * 41)
        ang = -32 + wob * 0.4 - 25 * out
        sc = (0.62 + 0.25 * (1 - ease(seg(t, 0.3, 5.4)))) * (min(W, H) / 1080)
        spr, (ox, oy) = rot_sprite(PEN, ang, sc)
        sx += out * W * 0.9; sy -= out * H * 0.9
        sh = spr.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 9) * 0.35 * (1 - dark)
        paste(img, sh, sx - ox + 14 * sc, sy - oy + 22 * sc)
        paste(img, spr, sx - ox, sy - oy)
    # --- lens: vignette + grain
    if f == 0:
        vy, vx = np.mgrid[0:H, 0:W].astype(np.float32)
        VIG = (1 - 0.45 * (((vx - W / 2) / (W / 2)) ** 2 + ((vy - H / 2) / (H / 2)) ** 2) / 2)[..., None]
    img = img * VIG + rng.normal(0, 2.2, (H, W, 1)).astype(np.float32)
    if ONLY and f not in ONLY: continue
    cv2.imwrite(f'{OUT}/f_{f:04d}.png', np.clip(img, 0, 255).astype(np.uint8))
    if f % 30 == 0: print('frame', f, flush=True)
print('done')
