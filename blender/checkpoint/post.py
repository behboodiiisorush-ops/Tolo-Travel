"""Post for «ایست بازرسی» (captions_cp.py): GoPro-like fisheye, night grade, Persian captions, the phone's
"no signal" banner, branding (logo + name) on every frame, question card.
    out/cp_voice.mp4 (voices+fx) · out/cp_sfx.mp4 (fx only) · out/cp_captions.mp4 (silent, captions) · out/cp_clean.mp4
"""
import math, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import captions_cp as C  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', 'brand'))
from brand import overlay  # noqa: E402
LINES = [(a, b, w, t) for a, b, w, t, _ in C.LINES]
NAMES, END, PHONE = C.NAMES, C.FILM_END, C.PHONE
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
SRC, TMP, OUT = os.path.join(HERE, "frames"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COL = {"me": (150, 200, 255), "arian": (255, 210, 90), "pax": (200, 180, 255), "driver": (170, 230, 170),
       "officer": (255, 120, 100), "kian": (255, 110, 110)}
_fc = {}


def font(s):
    if s not in _fc:
        _fc[s] = ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]


def fa(d, xy, text, f, fill, **kw):
    d.text(xy, text, font=f, fill=fill, direction="rtl", language="fa", **kw)


# fisheye: barrel distortion map (computed once)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
nx, ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (W / 2)
r2 = nx * nx + ny * ny
k = 1.0 / (1.0 + 0.12 * r2 + 0.02 * r2 * r2)            # inverse barrel: sample further out at the edges
zoom = 0.93
MX = (nx * k * zoom * (W / 2) + W / 2).clip(0, W - 1)
MY = (ny * k * zoom * (W / 2) + H / 2).clip(0, H - 1)
VIG = (1.0 - 0.35 * np.clip(r2 / 1.9, 0, 1) ** 1.3)[..., None]


def fisheye(img):
    a = np.asarray(img, dtype=np.float32)
    x0, y0 = MX.astype(np.int32), MY.astype(np.int32)
    x1, y1 = np.minimum(x0 + 1, W - 1), np.minimum(y0 + 1, H - 1)
    fx, fy = (MX - x0)[..., None], (MY - y0)[..., None]
    o = (a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x1] * fx * (1 - fy) + a[y1, x0] * (1 - fx) * fy + a[y1, x1] * fx * fy)
    # night grade: cool shadows, a touch of purple, keep the warm highlights
    lum = o.mean(axis=2, keepdims=True) / 255
    o = o * (0.92 + 0.08 * lum) + (1 - lum) * np.array([6, 2, 14])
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
        if who == "rule" or not (a <= t <= b):
            continue
        f, fs = font(74), font(42)
        lines = wrap(d, text, f, W - 160)
        y = 1340 - 46 * (len(lines) - 1)
        fa(d, (W // 2, y - 84), NAMES[who], fs, COL[who], anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        for i, ln in enumerate(lines):
            fa(d, (W // 2, y + i * 92), ln, f, (255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))


def notification(img, t):
    """phone status banner: no signal"""
    for a, b, head, _ in PHONE:
        if not (a <= t <= b):
            continue
        u = min(1.0, (t - a) / 0.25, (b - t) / 0.25)
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        x0, x1, h = 160, W - 160, 120
        y0 = int(-h + (h + 250) * u)
        d.rounded_rectangle((x0, y0, x1, y0 + h), 60, fill=(20, 20, 24, 235))
        for k_ in range(4):                       # empty signal bars with a red cross
            bx = x0 + 70 + k_ * 26
            d.rectangle((bx, y0 + 80 - k_ * 14, bx + 16, y0 + 90), outline=(150, 150, 155, 255), width=3)
        d.line((x0 + 60, y0 + 30, x0 + 180, y0 + 96), fill=(230, 40, 50, 255), width=8)
        fa(d, (x1 - 60, y0 + h // 2), head, font(54), (255, 255, 255, 255), anchor="rm")
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    return img


def question_card(t):
    img = Image.new("RGB", (W, H), (6, 6, 10))
    d = ImageDraw.Draw(img)
    u = min(1.0, max(0.0, t) / 0.8)
    c = int(255 * u)
    for i, ln in enumerate(C.QUESTION.split("\n")):
        fa(d, (W // 2, H // 2 - 60 + i * 120), ln, font(84), (c, c, c), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    fa(d, (W // 2, H // 2 + 250), C.FILM, font(46), (int(205 * u), int(20 * u), int(30 * u)), anchor="mm")
    return img


def encode(pattern, out, audio=None):
    a = ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"] if audio else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern] + a + ["-c:v", "libx264",
                    "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    print(out)


def main():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(os.path.join(TMP, "cap"))
    os.makedirs(os.path.join(TMP, "clean"))
    os.makedirs(OUT, exist_ok=True)
    n_film = int(round(C.FILM_END * FPS)) + 1
    n_all = int(C.END * FPS)
    last = None
    for i in range(n_all):
        t = i / FPS
        if i < n_film:
            src = os.path.join(SRC, f"f_{i + 1:04d}.png")
            if os.path.exists(src):
                last = src
            img = Image.open(last).convert("RGB").resize((W, H), Image.LANCZOS)
            img = fisheye(img)
            fade = min(1.0, t / 0.4, (C.FILM_END - t) / 0.6)
            if fade < 1:
                img = Image.blend(Image.new("RGB", img.size), img, max(0.0, fade))
            img = notification(img, t)
            clean = overlay(img.copy(), C.FILM)
            caption(img, t)
            img = overlay(img, C.FILM)
        else:
            img = overlay(question_card(t - C.FILM_END - 0.2), C.FILM)
            clean = img
        img.save(os.path.join(TMP, "cap", f"c_{i:05d}.jpg"), quality=92)
        clean.save(os.path.join(TMP, "clean", f"c_{i:05d}.jpg"), quality=92)
    cap, cln = os.path.join(TMP, "cap", "c_%05d.jpg"), os.path.join(TMP, "clean", "c_%05d.jpg")
    encode(cap, os.path.join(OUT, "cp_captions.mp4"))
    encode(cln, os.path.join(OUT, "cp_clean.mp4"))
    encode(cap, os.path.join(OUT, "cp_voice.mp4"), os.path.join(OUT, "cp_mix.wav"))
    encode(cln, os.path.join(OUT, "cp_sfx.mp4"), os.path.join(OUT, "cp_sfx.wav"))
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
