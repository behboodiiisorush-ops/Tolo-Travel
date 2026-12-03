"""Skyscraper version: every shot in front of a skyline, and the camera seems to circle around the person.
Orbit parallax on the plate (one wide photo per shot, horizon across its middle): the far skyline slides one way,
the floor at the person's feet stays put, the floor nearer the camera slides the other way. Plus a slow roll,
a little of the real hand-held shake, contact shadow under the shoes. -> orbit/<shot>/f_XXXX.jpg"""
import os, sys, glob
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import SHOTS
from composite import guided, track, damped, shadow, W, H

SKY = sorted(glob.glob("bg_sky/*.png"))
# shot -> (plate index, orbit direction, horizon height in the frame (0 top .. 1 bottom), feet row or None)
CFG = {
    "s1_tree": (0, +1, 0.40, 0.93),
    "s2_glasses": (1, -1, 0.46, None),
    "s3_toward": (2, +1, 0.40, 0.92),
    "s4_close": (3, -1, 0.44, None),
    "s5_back": (0, -1, 0.45, None),
    "s6_look": (1, +1, 0.47, None),
    "s7_phone": (2, -1, 0.50, None),
    "s8_call": (3, +1, 0.52, None),
}
SPEED = 420.0       # px/s of the far skyline at 1080 wide


def plate(i, hor):
    img = cv2.imread(SKY[i % len(SKY)])
    h, w = img.shape[:2]
    s = 2 * max(hor, 1 - hor) * 1.12 * H / h       # tall enough that the horizon can sit at `hor` with no edge showing
    big = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(big, (0, 0), 1.4)


def run(name):
    idx, d, hor, feet = CFG[name]
    fs = sorted(glob.glob(f"src/{name}/f_*.jpg"))
    frames = [cv2.imread(f) for f in fs]
    masks = [cv2.imread(f"mask/{name}/" + os.path.basename(f).replace(".jpg", ".png"), 0) for f in fs]
    T = damped(track(frames, masks), 0.35)
    pl = plate(idx, hor)
    ph, pw = pl.shape[:2]
    n = len(frames)
    dur = n / 30
    yh = hor * H                                 # horizon row in the frame
    yf = (feet if feet else 1.25) * H            # row of the floor under the person (below the frame for close shots)
    ys = np.arange(H, dtype=np.float32)
    f = np.ones(H, np.float32)
    below = ys > yh
    f[below] = (yf - ys[below]) / (yf - yh)      # 1 at the horizon, 0 at the feet, negative nearer the camera
    f = np.clip(f, -0.4, 1.0)
    travel = SPEED * dur
    x_mid = pw / 2 - W / 2
    y0 = ph * 0.52 - yh                             # plate row = frame row + y0 (plate horizon in its middle)
    os.makedirs(f"orbit/{name}", exist_ok=True)
    gain = None
    for i, (fr, mk) in enumerate(zip(frames, masks)):
        t = i / 30
        u = t / dur
        e = u * u * (3 - 2 * u)                  # ease in/out
        shift = d * travel * (e - 0.5)
        X, Y = np.meshgrid(np.arange(W, dtype=np.float32), ys)
        mx = X + x_mid + shift * f[:, None]
        my = Y + y0
        # slow roll around the frame centre + the damped real shake
        roll = np.deg2rad(2.2 * d * (e - 0.5))
        A = T[i]
        cx, cy = W / 2, H / 2
        Xr = (X - cx) * np.cos(roll) - (Y - cy) * np.sin(roll) + cx - A[0, 2] * 0.5
        Yr = (X - cx) * np.sin(roll) + (Y - cy) * np.cos(roll) + cy - A[1, 2] * 0.5
        mx = Xr + x_mid + shift * f[np.clip(Yr.astype(int), 0, H - 1)]
        my = Yr + y0
        bg = cv2.remap(pl, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR,
                       borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        m = guided(fr, cv2.resize(mk, (W, H)).astype(np.float32) / 255)
        m = np.clip((m - 0.08) / 0.84, 0, 1)
        if gain is None:
            obg = fr[m < 0.1].reshape(-1, 3).astype(np.float32)
            gain = (0.55 * obg.mean(0) + 0.45 * bg.reshape(-1, 3).mean(0) + 1) / (bg.reshape(-1, 3).mean(0) + 1)
        bg = np.clip(bg * gain, 0, 255)
        if feet:
            bg *= (1 - shadow(m))[..., None]
        edge = m * (1 - cv2.GaussianBlur(m, (0, 0), 5))
        wrap = cv2.GaussianBlur(bg, (0, 0), 10)
        person = fr.astype(np.float32) * (1 - 0.6 * edge[..., None]) + wrap * 0.6 * edge[..., None]
        out = person * m[..., None] + bg * (1 - m[..., None])
        cv2.imwrite(f"orbit/{name}/f_{i + 1:04d}.jpg", np.clip(out, 0, 255).astype(np.uint8),
                    [cv2.IMWRITE_JPEG_QUALITY, 94])
    print(name, n, "frames", flush=True)


if __name__ == "__main__":
    only = sys.argv[1:]
    for name, *_ in SHOTS:
        if not only or name in only:
            run(name)
