"""The user's six trophies as spinnable 2.5D objects (photo -> Real-ESRGAN -> rembg cutout).
mode 'lathe': round cups — body is a surface of revolution (photo wrapped around it), thin parts
              outside the body (handles, ribbons, medals) rotate as a plate through the axis.
mode 'box'  : pillar trophies — a square prism per row with the photo on every face.
Cup(n).render(theta, height_px, cx, cy, roll, blur_thetas) -> (premultiplied bgr, alpha) on 1080x1920.
"""
import math, functools
import numpy as np, cv2

W, H = 1080, 1920
CFG = {  # n: (file, crop rows or None, axis or None, mode)
    1: ('src/cup_cut.png', (215, 1388), 770.0, 'lathe'),   # pedestal with the emblem left out
    2: ('src/cup2_cut.png', None, None, 'lathe'),
    3: ('src/cup3_cut.png', None, None, 'lathe'),
    4: ('src/cup4_cut.png', None, None, 'lathe'),
    5: ('src/cup5_cut.png', None, None, 'box'),
    6: ('src/cup6_cut.png', None, None, 'box'),
}


def _runs(row, a):
    l = a
    while l > 0 and row[l - 1]: l -= 1
    r = a
    while r < len(row) - 1 and row[r + 1]: r += 1
    return l, r


class Cup:
    def __init__(self, n):
        fn, crop, ax, self.mode = CFG[n]
        im = cv2.imread(fn, cv2.IMREAD_UNCHANGED)
        al = im[..., 3]
        ys, xs = np.where(al > 128)
        y0, y1 = crop if crop else (ys.min() - 4, ys.max() + 4)
        x0, x1 = xs.min() - 30, xs.max() + 30
        x0 = max(0, x0); x1 = min(im.shape[1], x1)
        self.TEX = im[y0:y1, x0:x1, :3].astype(np.float32)
        self.ALPHA = im[y0:y1, x0:x1, 3].astype(np.float32) / 255.
        self.TH, self.TW = self.ALPHA.shape
        m = (self.ALPHA > .5).astype(np.uint8)
        body = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
        if ax is None:
            cs = []
            for y in range(self.TH):
                xx = np.where(body[y])[0]
                if len(xx) > 6: cs.append((xx.min() + xx.max()) / 2)
            ax = float(np.median(cs))
        else:
            ax -= x0
        self.AX = ax
        a = int(round(ax))
        R = np.zeros(self.TH, np.float32)
        for y in range(self.TH):
            if self.mode == 'box':
                xx = np.where(m[y])[0]
                if len(xx): R[y] = max(ax - xx.min(), xx.max() - ax) + 2
                continue
            src = body[y] if body[y, a] else (m[y] if m[y, a] else None)
            if src is None: continue
            l, r = _runs(src, a)
            R[y] = min(a - l, r - a) + 3
        self.R = np.maximum(np.convolve(R, np.ones(5) / 5, 'same'), 2).astype(np.float32)
        self.XMAX = max(ax, self.TW - ax)
        T = self.TEX
        self.GOLD = cv2.GaussianBlur(((T[..., 2] > T[..., 0] * 1.15) | (T.mean(2) > 170)).astype(np.float32), (0, 0), 2)

    # ------------------------------------------------------------------
    def _lathe(self, theta, s):
        oh, ow = int(self.TH * s), int(2 * self.XMAX * s)
        V, U = np.meshgrid(np.arange(oh, dtype=np.float32) / s, (np.arange(ow, dtype=np.float32) - ow / 2) / s, indexing='ij')
        R = np.interp(V, np.arange(self.TH), self.R).astype(np.float32)
        inside = np.abs(U) < R
        al = np.arcsin(np.clip(U / R, -1, 1))
        tx_b = (self.AX + R * np.sin(al - theta)).astype(np.float32)
        c = math.cos(theta); cc = c if abs(c) > .04 else math.copysign(.04, c if c else 1)
        tx_p = (self.AX + U / cc).astype(np.float32)
        BC = cv2.BORDER_CONSTANT
        rb_b = cv2.remap(self.TEX, tx_b, V, cv2.INTER_LINEAR, borderMode=BC)
        ab_b = cv2.remap(self.ALPHA, tx_b, V, cv2.INTER_LINEAR, borderMode=BC) * inside
        gb = cv2.remap(self.GOLD, tx_b, V, cv2.INTER_LINEAR)
        rb_p = cv2.remap(self.TEX, tx_p, V, cv2.INTER_LINEAR, borderMode=BC)
        ab_p = cv2.remap(self.ALPHA, tx_p, V, cv2.INTER_LINEAR, borderMode=BC) * (np.abs(tx_p - self.AX) > R + 1)
        lam = (0.62 + 0.38 * np.cos(al))[..., None]
        spec = np.exp(-((al - .45) / .16) ** 2) * .9 + np.exp(-((al + .9) / .1) ** 2) * .35
        body = rb_b * lam + (spec * gb)[..., None] * np.array([150, 230, 255], np.float32)
        plate = rb_p * (.55 + .45 * abs(c)) * (1.0 if c > 0 else .8)
        front = ((U * math.tan(theta) * (1 if c > 0 else -1)) > 0) | (~inside)
        ab_b = ab_b[..., None]; ab_p = ab_p[..., None]; fr = front[..., None].astype(np.float32)
        col = plate * ab_p * (1 - fr); a = ab_p * (1 - fr)
        col = col * (1 - ab_b) + body * ab_b; a = a * (1 - ab_b) + ab_b
        col = col * (1 - ab_p * fr) + plate * ab_p * fr; a = a * (1 - ab_p * fr) + ab_p * fr
        return col, a

    def _box(self, theta, s):
        oh, ow = int(self.TH * s), int(2 * self.XMAX * 1.45 * s)
        V, U = np.meshgrid(np.arange(oh, dtype=np.float32) / s, (np.arange(ow, dtype=np.float32) - ow / 2) / s, indexing='ij')
        h = np.interp(V, np.arange(self.TH), self.R).astype(np.float32)
        col = np.zeros((oh, ow, 3), np.float32); a = np.zeros((oh, ow, 1), np.float32)
        for k in range(4):
            ang = theta + k * math.pi / 2
            ca, sa = math.cos(ang), math.sin(ang)
            if ca <= 0.02: continue
            t = (U - h * sa) / (h * ca)
            vis = (np.abs(t) <= 1)
            tx = (self.AX + h * t).astype(np.float32)
            c = cv2.remap(self.TEX, tx, V, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            al = (cv2.remap(self.ALPHA, tx, V, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * vis)[..., None]
            g = cv2.remap(self.GOLD, tx, V, cv2.INTER_LINEAR)
            shade = .45 + .55 * ca
            spec = math.exp(-((ang % (2 * math.pi) - .4) / .25) ** 2) if ang % (2 * math.pi) < math.pi else 0
            c = c * shade + (g * spec * .3)[..., None] * np.array([150, 230, 255], np.float32)
            col = col * (1 - al) + c * al; a = a * (1 - al) + al
        return col, a

    # ------------------------------------------------------------------
    def render(self, theta, height=900, cx=W / 2, cy=H / 2, roll=0.0, blur_thetas=None, reflect=True):
        scale = height / self.TH
        s = min(scale, 1.0)
        fn = self._lathe if self.mode == 'lathe' else self._box
        acc = None
        for th in (blur_thetas or [theta]):
            c, a = fn(th, s)
            acc = (c, a) if acc is None else (acc[0] + c, acc[1] + a)
        n = len(blur_thetas or [0])
        col, a = acc[0] / n, acc[1] / n
        hh, ww = a.shape[:2]
        if reflect:
            rh = int(hh * .3)
            fade = np.linspace(.32, 0, rh)[:, None, None]
            col = np.concatenate([col, col[::-1][:rh] * fade]); a = np.concatenate([a, a[::-1][:rh] * fade])
        M = cv2.getRotationMatrix2D((ww / 2, hh * 0.5 / (1.3 if reflect else 1)), roll, scale / s)
        M[0, 2] += cx - ww / 2; M[1, 2] += cy - hh * 0.5 / (1.3 if reflect else 1)
        oc = cv2.warpAffine(col, M, (W, H)); oa = cv2.warpAffine(a, M, (W, H))
        return oc, (oa[..., None] if oa.ndim == 2 else oa)


@functools.lru_cache(None)
def get(n): return Cup(n)


if __name__ == '__main__':
    rows = []
    for n in range(1, 7):
        c = get(n); tiles = []
        for d in (0, 35, 70, 110, 180, 250):
            col, a = c.render(math.radians(d), 900, reflect=False)
            img = col + (1 - a) * 25
            tiles.append(cv2.resize(img[360:1560, 140:940], (200, 300)))
        rows.append(np.hstack(tiles))
    cv2.imwrite('/tmp/claude-0/-home-user-Tolo-Travel/ea4adb9f-4749-5562-99bd-ef71969f8cac/scratchpad/cups_spin.jpg',
                np.clip(np.vstack(rows), 0, 255).astype(np.uint8))
