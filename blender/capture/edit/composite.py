"""Put the person from each shot into a new city background.
- the original background's motion (hand-held camera, walking backwards) is tracked with optical flow on the
  pixels outside the person and applied to the new plate, so the city moves like the real place did;
- the matte is refined at full size (guided filter on the frame), light-wrapped and softened at the edge;
- full-body shots get a soft contact shadow under the shoes;
- the plate gets the phone's look: slight blur (portrait depth), matched exposure and colour, grain is added later.
-> comp/<shot>/f_XXXX.jpg"""
import os, sys, glob
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import SHOTS

W, H = 1080, 1920
PLATES = {   # file, horizontal centre of the 9:16 crop (0..1 of the image width), zoom, vertical anchor (0 top, 1 bottom)
    "street": ("bg_gen/zp1Li88tFgYnWsLgXgUU.png", 0.5, 1.15, 0.55),
    "facade": ("bg_gen/fcty5gAYeqUhhxCnAyFX.png", 0.42, 1.1, 0.6),
    "side": ("bg_gen/OAwLcBaKIt3gXbmEiTn8.png", 0.3, 1.12, 0.62),
    "river": ("bg_gen/1Z8U5f8MZdVgIwo4Lgn7.png", 0.5, 1.05, 1.0),
}
FULL_BODY = {"s1_tree", "s3_toward"}
DAMP = {"s4_close": 0.3}     # shots whose near background (trees, walls) has strong parallax: use less of the motion


def plate_canvas(kind):
    """The plate as a larger-than-frame canvas (margin for the tracked camera motion)."""
    path, cx, zoom, vy = PLATES[kind]
    img = cv2.imread(path)
    h, w = img.shape[:2]
    M = 1.7 if kind == "street" else 1.3       # canvas larger than the frame, so the camera can move/zoom inside it
    ch, cw = int(H * M), int(W * M)
    s = ch / h * zoom
    big = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_CUBIC)
    x0 = int(cx * big.shape[1] - cw / 2)
    x0 = max(0, min(big.shape[1] - cw, x0))
    y0 = int(vy * (big.shape[0] - ch))
    can = big[y0:y0 + ch, x0:x0 + cw]
    can = cv2.GaussianBlur(can, (0, 0), 1.6)   # phone portrait-depth softness
    return can


def guided(I, p, r=8, eps=1e-4):
    I = I.astype(np.float32) / 255
    p = p.astype(np.float32)
    mean = lambda x: cv2.boxFilter(x, -1, (r, r))
    gray = cv2.cvtColor(I, cv2.COLOR_BGR2GRAY)
    mI, mp = mean(gray), mean(p)
    a = (mean(gray * p) - mI * mp) / (mean(gray * gray) - mI * mI + eps)
    b = mp - a * mI
    return np.clip(mean(a) * gray + mean(b), 0, 1)


def track(frames, masks):
    """Cumulative 2x3 similarity transforms (frame i <- frame 0) of the background."""
    T = [np.eye(3)]
    prev = cv2.cvtColor(cv2.resize(frames[0], (540, 960)), cv2.COLOR_BGR2GRAY)
    for i in range(1, len(frames)):
        cur = cv2.cvtColor(cv2.resize(frames[i], (540, 960)), cv2.COLOR_BGR2GRAY)
        bgm = (cv2.dilate(masks[i - 1], np.ones((25, 25), np.uint8)) < 20).astype(np.uint8) * 255
        pts = cv2.goodFeaturesToTrack(prev, 400, 0.01, 8, mask=bgm)
        A = None
        if pts is not None and len(pts) > 12:
            nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, cur, pts, None)
            good = st.ravel() == 1
            if good.sum() > 10:
                A, _ = cv2.estimateAffinePartial2D(pts[good], nxt[good], method=cv2.RANSAC, ransacReprojThreshold=2.0)
        if A is None:
            A = np.array([[1, 0, 0], [0, 1, 0]], float)
        A = A.copy()
        A[:, 2] *= 2.0                           # 540 -> 1080 scale
        T.append(np.vstack([A, [0, 0, 1]]) @ T[-1])
        prev = cur
    # smooth a little (tracking jitter) — keep the real shake
    P = np.array([[t[0, 2], t[1, 2], np.hypot(t[0, 0], t[1, 0]), np.arctan2(t[1, 0], t[0, 0])] for t in T])
    k = np.array([1, 2, 3, 2, 1], float); k /= k.sum()
    Ps = np.stack([np.convolve(np.pad(P[:, j], 2, mode="edge"), k, "valid") for j in range(4)], 1)
    return Ps


def damped(Ps, d):
    out = []
    for tx, ty, s, a in Ps:
        tx, ty, s, a = tx * d, ty * d, 1 + (s - 1) * d, a * d
        out.append(np.array([[s * np.cos(a), -s * np.sin(a), tx], [s * np.sin(a), s * np.cos(a), ty], [0, 0, 1]]))
    return out


def shadow(m):
    """Soft contact shadow under the lowest part of a full-body matte."""
    ys, xs = np.where(m > 0.5)
    if len(ys) == 0:
        return np.zeros_like(m)
    yb = ys.max()
    feet = xs[ys > yb - 60]
    cx, w = feet.mean(), max(60, (feet.max() - feet.min()) * 0.8)
    sh = np.zeros_like(m)
    cv2.ellipse(sh, (int(cx), int(yb - 6)), (int(w), 16), 0, 0, 360, 1.0, -1)
    return cv2.GaussianBlur(sh, (0, 0), 14) * 0.55


def match_colour(plate, frame, m):
    """Move the plate's mean/contrast towards the original background's (same light on both)."""
    bg = frame[m < 0.1]
    if len(bg) < 1000:
        return plate
    out = plate.astype(np.float32)
    pm, ps = out.reshape(-1, 3).mean(0), out.reshape(-1, 3).std(0) + 1e-3
    fm, fs = bg.reshape(-1, 3).mean(0), bg.reshape(-1, 3).std(0) + 1e-3
    out = (out - pm) / ps * (0.5 * ps + 0.5 * fs) + (0.6 * pm + 0.4 * fm)
    return np.clip(out, 0, 255)


def run(name, kind):
    fs = sorted(glob.glob(f"src/{name}/f_*.jpg"))
    frames = [cv2.imread(f) for f in fs]
    masks = [cv2.imread(f"mask/{name}/" + os.path.basename(f).replace(".jpg", ".png"), 0) for f in fs]
    T = damped(track(frames, masks), DAMP.get(name, 1.0))
    can = plate_canvas(kind)
    chh, cww = can.shape[:2]
    # frame 0 shows the canvas centre; T moves the plate like the original background moved
    C = np.array([[1, 0, -(cww - W) / 2], [0, 1, -(chh - H) / 2], [0, 0, 1]], float)
    os.makedirs(f"comp/{name}", exist_ok=True)
    cm = None
    for i, (fr, mk) in enumerate(zip(frames, masks)):
        m = guided(fr, cv2.resize(mk, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255)
        m = np.clip((m - 0.08) / 0.84, 0, 1)
        A = (T[i] @ C)[:2]
        pl = cv2.warpAffine(can, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if cm is None:
            cm = match_colour(pl, fr.astype(np.float32), m)
            gain = (cm.reshape(-1, 3).mean(0) + 1) / (pl.reshape(-1, 3).mean(0) + 1)
        pl = np.clip(pl.astype(np.float32) * gain, 0, 255)
        if name in FULL_BODY:
            pl *= (1 - shadow(m))[..., None]
        # light wrap: a bit of the blurred plate spills over the person's edge
        edge = np.clip(cv2.GaussianBlur(m, (0, 0), 6) - m, 0, 1) * 0 + (m * (1 - cv2.GaussianBlur(m, (0, 0), 5)))
        wrap = cv2.GaussianBlur(pl, (0, 0), 10)
        person = fr.astype(np.float32) * (1 - 0.6 * edge[..., None]) + wrap * 0.6 * edge[..., None]
        out = person * m[..., None] + pl * (1 - m[..., None])
        cv2.imwrite(f"comp/{name}/f_{i + 1:04d}.jpg", np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
    print(name, len(fs), "frames", flush=True)


if __name__ == "__main__":
    only = sys.argv[1:]
    for name, a, b, kind in SHOTS:
        if not only or name in only:
            run(name, kind)
