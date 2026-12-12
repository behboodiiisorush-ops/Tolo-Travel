"""«همزاد» look: dark, almost black-and-white (a little colour left), cool shadows, grain, vignette;
only strong red keeps its colour (the red milk). grade(img, seed) -> img"""
import numpy as np
from PIL import Image

KEEP = 0.14        # how much of the original colour stays


def grade(img, seed=0):
    a = np.asarray(img.convert("RGB")).astype(np.float32) / 255.0
    h, w = a.shape[:2]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    L = 0.3 * r + 0.59 * g + 0.11 * b
    L = np.clip((L - 0.06) * 1.25, 0, 1) ** 1.35                 # darker, more contrast
    L = L * L * (3 - 2 * L) * 0.6 + L * 0.4
    mx, mn = a.max(-1), a.min(-1)
    sat = (mx - mn) / (mx + 1e-4)
    hue = np.abs(g - b) / (mx - mn + 1e-4)
    red = (r >= np.maximum(g, b)) * np.clip((0.15 - hue) / 0.1, 0, 1) * np.clip((sat - 0.55) * 4, 0, 1)
    grey = np.stack([L * 0.96, L * 0.99, L * 1.06], -1)           # cold moonlit grey
    col = a * (L / (a.mean(-1) + 1e-4))[..., None]
    o = grey * (1 - KEEP) + col * KEEP
    redc = np.stack([np.clip(r * 1.2, 0, 1), g * 0.25, b * 0.25], -1)
    o = o * (1 - red[..., None]) + redc * red[..., None]
    yy, xx = np.mgrid[0:h, 0:w]
    v = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    o = o * np.clip(1.05 - 0.55 * v, 0.25, 1)[..., None]
    o = o + np.random.default_rng(seed).standard_normal((h // 2 + 1, w // 2 + 1)).repeat(2, 0).repeat(2, 1)[:h, :w, None] * 0.03
    return Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8))
