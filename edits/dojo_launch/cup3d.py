"""2.5D trophy: the user's cup photo (Real-ESRGAN + rembg cutout) turned into a spinnable 3D object.
Body = surface of revolution (radius per row from the silhouette, photo wrapped around it),
handles / ribbons / medal outside the body = a thin plate through the axis (rotates like a card).
render(theta, scale, cx, cy, roll) -> (bgr float32 HxW, alpha HxW) on the 1080x1920 canvas.
The white pedestal with its emblem is left out (no emblems rule): the cut ends under the black base.
"""
import math, functools
import numpy as np, cv2

W, H = 1080, 1920
_a = cv2.imread('src/cup_cut.png', cv2.IMREAD_UNCHANGED)
Y0, Y1 = 215, 1388                      # crop rows: finial .. bottom of the black base
TEX = _a[Y0:Y1, :, :3].astype(np.float32)
ALPHA = _a[Y0:Y1, :, 3].astype(np.float32) / 255.
TH, TW = ALPHA.shape
AX = 770.0                              # rotation axis (texture x)

# body radius per row: thin parts (handles, ribbons) removed by an opening, then the run around the
# axis; min(left, right) keeps one-sided things (the medal) out of the body
_body = cv2.morphologyEx((ALPHA > .5).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45)))
RB = np.zeros(TH, np.float32)
for y in range(TH):
    row = _body[y] > 0; a = int(AX)
    if not row[a]:
        continue
    l = a
    while l > 0 and row[l - 1]: l -= 1
    r = a
    while r < TW - 1 and row[r + 1]: r += 1
    RB[y] = min(a - l, r - a) + 3
for y in range(TH):           # thin finial rows the opening removed
    if RB[y] == 0:
        row = ALPHA[y] > .5; a = int(AX)
        if row[a]:
            l = a
            while l > 0 and row[l - 1]: l -= 1
            r = a
            while r < TW - 1 and row[r + 1]: r += 1
            RB[y] = min(a - l, r - a) + 2
RB = np.maximum(np.convolve(RB, np.ones(5) / 5, 'same'), 2)
XMAX = max(AX - 0, TW - AX)

GOLD = ((TEX[..., 2] > TEX[..., 0] * 1.25) & (TEX[..., 1] > 60)).astype(np.float32)
GOLD = cv2.GaussianBlur(GOLD, (0, 0), 2)


def _render_tex(theta, s):
    """render in texture-scaled space: returns rgb, alpha of size (TH*s, 2*XMAX*s)"""
    oh, ow = int(TH * s), int(2 * XMAX * s)
    v = np.arange(oh, dtype=np.float32) / s
    u = (np.arange(ow, dtype=np.float32) - ow / 2) / s
    V, U = np.meshgrid(v, u, indexing='ij')
    R = np.interp(V, np.arange(TH), RB).astype(np.float32)
    inside = np.abs(U) < R
    al = np.arcsin(np.clip(U / R, -1, 1))
    ph = al - theta
    tx_b = AX + R * np.sin(ph)
    # plate layer: x_tex = AX + U / cos(theta)
    c = math.cos(theta)
    cc = c if abs(c) > 0.04 else math.copysign(0.04, c if c != 0 else 1)
    tx_p = (AX + U / cc).astype(np.float32)
    mapy = V.astype(np.float32)
    rb_b = cv2.remap(TEX, tx_b.astype(np.float32), mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    ab_b = cv2.remap(ALPHA, tx_b.astype(np.float32), mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * inside
    gb = cv2.remap(GOLD, tx_b.astype(np.float32), mapy, cv2.INTER_LINEAR)
    rb_p = cv2.remap(TEX, tx_p, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    ab_p = cv2.remap(ALPHA, tx_p, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    Rp = np.interp(V, np.arange(TH), RB)
    ab_p = ab_p * (np.abs(tx_p - AX) > Rp + 1)          # only what lies outside the body
    # shading
    lam = (0.62 + 0.38 * np.cos(al))[..., None]
    spec = (np.exp(-((al - 0.45) / 0.16) ** 2) * 0.9 + np.exp(-((al + 0.9) / 0.1) ** 2) * 0.35)
    body = rb_b * lam + (spec * gb)[..., None] * np.array([150, 230, 255], np.float32)
    plate = rb_p * (0.55 + 0.45 * abs(c)) * (1.0 if c > 0 else 0.8)
    # depth order of plate vs body: z = U * tan(theta)
    front = (U * math.tan(theta) * (1 if c > 0 else -1)) > 0 if abs(c) > 1e-3 else np.ones_like(U, bool)
    front = front | (~inside)
    ab_b = ab_b[..., None]; ab_p = ab_p[..., None]; fr = front[..., None].astype(np.float32)
    # composite (premultiplied): back plate, body, front plate
    col = plate * ab_p * (1 - fr)
    a = ab_p * (1 - fr)
    col = col * (1 - ab_b) + body * ab_b; a = a * (1 - ab_b) + ab_b
    col = col * (1 - ab_p * fr) + plate * ab_p * fr; a = a * (1 - ab_p * fr) + ab_p * fr
    return col, a


def render(theta, scale=1.0, cx=W / 2, cy=H / 2, roll=0.0, blur_thetas=None, reflect=True):
    """scale: screen px per texture px. (cx,cy): screen position of the cup's centre."""
    thetas = blur_thetas or [theta]
    s = min(scale, 1.0)                     # never render above texture resolution
    acc = None
    for th in thetas:
        col, a = _render_tex(th, s)
        acc = (col, a) if acc is None else (acc[0] + col, acc[1] + a)
    col, a = acc[0] / len(thetas), acc[1] / len(thetas)
    hh, ww = a.shape[:2]
    if reflect:   # mirrored floor reflection under the base
        rh = int(hh * .35)
        rc = col[::-1][:rh] * np.linspace(.35, 0, rh)[:, None, None]
        ra = a[::-1][:rh] * np.linspace(.35, 0, rh)[:, None, None]
        col = np.concatenate([col, rc]); a = np.concatenate([a, ra])
    k = scale / s
    M = cv2.getRotationMatrix2D((ww / 2, hh / 2), roll, k)
    M[0, 2] += cx - ww / 2; M[1, 2] += cy - hh / 2
    out_c = cv2.warpAffine(col, M, (W, H), flags=cv2.INTER_LINEAR)
    out_a = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR)
    return out_c, out_a[..., None] if out_a.ndim == 2 else out_a


if __name__ == '__main__':
    tiles = []
    for d in (0, 30, 60, 90, 120, 180, 240, 300):
        c, a = render(math.radians(d), 0.8)
        img = c + (1 - a) * np.array([20, 20, 20], np.float32)
        tiles.append(cv2.resize(img, (270, 480)))
    cv2.imwrite('/tmp/claude-0/-home-user-Tolo-Travel/ea4adb9f-4749-5562-99bd-ef71969f8cac/scratchpad/cup_spin.jpg',
                np.clip(np.hstack(tiles), 0, 255).astype(np.uint8))
