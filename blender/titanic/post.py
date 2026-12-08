"""Post for «تایتانیک»: fisheye like a head camera, Persian captions (speaker name in their colour, white text
with a thick black outline), fade in, cut to black after "دو...", then the question card.
Frames are rendered every second frame (12 fps); each one is held for two output frames.
    out/titanic_silent.mp4   captions, no sound
    out/titanic_final.mp4    captions + voices + sound (sound.py first)
"""
import os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import captions as C  # noqa: E402
LINES = [(a, b, w, t) for a, b, w, t, _ in C.LINES]
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
SRC, TMP, OUT = os.path.join(HERE, "frames"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COL = {"arian": (255, 210, 90), "lena": (255, 150, 200), "officer": (150, 200, 255), "crew": (170, 210, 120),
       "man": (200, 200, 210), "pa": (230, 230, 230)}
TITLE = "تایتانیک"
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
import brand  # noqa: E402
BRAND = brand.overlay(Image.new("RGBA", (W, H), (0, 0, 0, 0)), TITLE)
_fc = {}


def font(s):
    if s not in _fc:
        _fc[s] = ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]


def fa(d, xy, text, f, fill, **kw):
    d.text(xy, text, font=f, fill=fill, direction="rtl", language="fa", **kw)


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
nx, ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (W / 2)
r2 = nx * nx + ny * ny
k = 1.0 / (1.0 + 0.12 * r2 + 0.02 * r2 * r2)
zoom = 0.93
MX = (nx * k * zoom * (W / 2) + W / 2).clip(0, W - 1)
MY = (ny * k * zoom * (W / 2) + H / 2).clip(0, H - 1)
VIG = (1.0 - 0.38 * np.clip(r2 / 1.9, 0, 1) ** 1.3)[..., None]


def fisheye(img):
    a = np.asarray(img, dtype=np.float32)
    x0, y0 = MX.astype(np.int32), MY.astype(np.int32)
    x1, y1 = np.minimum(x0 + 1, W - 1), np.minimum(y0 + 1, H - 1)
    fx, fy = (MX - x0)[..., None], (MY - y0)[..., None]
    o = (a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x1] * fx * (1 - fy) + a[y1, x0] * (1 - fx) * fy + a[y1, x1] * fx * fy)
    lum = o.mean(axis=2, keepdims=True) / 255
    o = o * (0.92 + 0.1 * lum) + (1 - lum) * np.array([1, 3, 8])          # cold night shadows
    return Image.fromarray(np.clip(o * VIG, 0, 255).astype(np.uint8))


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f, direction="rtl", language="fa") > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


def caption(img, t):
    d = ImageDraw.Draw(img)
    for a, b, who, text in LINES:
        if not (a <= t <= b):
            continue
        f, fs = font(74), font(42)
        lines = wrap(d, text, f, W - 160)
        y = 1340 - 46 * (len(lines) - 1)
        fa(d, (W // 2, y - 84), C.NAMES[who], fs, COL[who], anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        for i, ln in enumerate(lines):
            fa(d, (W // 2, y + i * 92), ln, f, (255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))


def title(img, t):
    if t > 3.2:
        return
    u = min(1.0, t / 0.5, (3.2 - t) / 0.6)
    d = ImageDraw.Draw(img)
    c = int(255 * u)
    fa(d, (W // 2, 330), TITLE, font(96), (c, c, c), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))


def question_card(t):
    img = Image.new("RGB", (W, H), (6, 6, 8))
    d = ImageDraw.Draw(img)
    u = max(0.0, min(1.0, t / 0.8))
    c = int(255 * u)
    lines = [x.strip() for x in C.QUESTION.replace(". ", ".\n").split("\n")]
    for i, ln in enumerate(lines):                       # one sentence per line, so it fits the frame
        y = H // 2 - 40 + (i - (len(lines) - 1) / 2) * 120
        fa(d, (W // 2, int(y)), ln, font(80), (c, c, c), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    fa(d, (W // 2, H // 2 + 80 + 90 * (len(lines) - 1)), TITLE, font(48), (int(235 * u), int(235 * u), int(225 * u)), anchor="mm")
    return img


def encode(pattern, out, audio=None):
    a = ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"] if audio else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern] + a + ["-c:v", "libx264",
                    "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    print(out)


def main():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n_all = int(C.END * FPS)
    last = None
    for i in range(n_all):
        t = i / FPS
        if t < C.BLACK:
            src = os.path.join(SRC, f"f_{i + 1:04d}.png")
            if os.path.exists(src):
                last = src
            if last is None:
                continue
            img = fisheye(Image.open(last).convert("RGB").resize((W, H), Image.LANCZOS))
            fade = min(1.0, t / 0.4, 1.0 if abs(t - C.real(C.CUT)) > 0.35 else abs(t - C.real(C.CUT)) / 0.35)
            if fade < 1:
                img = Image.blend(Image.new("RGB", img.size), img, max(0.0, fade))
            title(img, t)
            caption(img, t)
            img.paste(BRAND, (0, 0), BRAND)
        elif t < C.BLACK + 0.9:
            img = Image.new("RGB", (W, H), (0, 0, 0))
        else:
            img = question_card(t - C.BLACK - 0.9)
        img.save(os.path.join(TMP, f"c_{i:05d}.jpg"), quality=92)
    encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(OUT, "titanic_silent.mp4"))
    mix = os.path.join(OUT, "titanic_mix.wav")
    if os.path.exists(mix):
        encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(OUT, "titanic_final.mp4"), mix)
    shutil.rmtree(TMP, ignore_errors=True)
    # the user's rule: the film's most exciting 4 s first (the officer stops me at the boat), then the whole film
    for v in ("silent", "final"):
        src = os.path.join(OUT, f"titanic_{v}.mp4")
        if os.path.exists(src):
            tmp = src.replace(".mp4", "_nohook.mp4")
            os.replace(src, tmp)
            brand.prepend_hook(tmp, HOOK_T0, src, TITLE, "یه قایق... یه جای خالی", secs=4.0)
            os.remove(tmp)


HOOK_T0 = 114.0

if __name__ == "__main__":
    main()
