"""Post for «آخرین صندلی» (vertical 1080x1920 = the Short, plus a 16:9 copy): fisheye, night grade, the card
«۱۰ دقیقه قبل», Persian captions, Kian's note as a caption, a blink at the cut, black + the question card,
branding (moving logo) on every frame.
    python3 post_ls.py [--test 100,900]
    out/ls_final.mp4 (voices+fx, captions)  out/ls_clean.mp4 (no captions)  out/ls_captions.mp4 (silent)
    out/ls_sfx_captions.mp4 (effects only + captions)  out/ls_wide.mp4 (16:9, the vertical film on a blurred background)"""
import math, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from lines_ls import LINES, NAMES, END, FPS, QUESTION, NOTE_TEXT  # noqa: E402
import lines_ls as B  # noqa: E402
from brand import overlay  # noqa: E402
TITLE = "آخرین صندلی"
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
W, H = 1080, 1920
SRC, TMP, OUT = os.path.join(HERE, "frames"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COL = {"me": (150, 200, 255), "mom": (255, 170, 200), "kian": (255, 120, 110), "soldier": (170, 230, 170),
       "anchor": (255, 210, 90), "note": (255, 230, 120)}
_fc = {}


def font(s):
    if s not in _fc:
        _fc[s] = ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]


def fa(d, xy, text, f, fill, **kw):
    d.text(xy, text, font=f, fill=fill, direction="rtl", language="fa", **kw)


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
nx, ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (W / 2)
r2 = nx * nx + ny * ny
k = 1.0 / (1.0 + 0.10 * r2 + 0.015 * r2 * r2)
zoom = 0.94
MX = (nx * k * zoom * (W / 2) + W / 2).clip(0, W - 1)
MY = (ny * k * zoom * (W / 2) + H / 2).clip(0, H - 1)
VIG = (1.0 - 0.3 * np.clip(r2 / 1.9, 0, 1) ** 1.3)[..., None]


def fisheye(img):
    a = np.asarray(img, dtype=np.float32)
    x0, y0 = MX.astype(np.int32), MY.astype(np.int32)
    x1, y1 = np.minimum(x0 + 1, W - 1), np.minimum(y0 + 1, H - 1)
    fx, fy = (MX - x0)[..., None], (MY - y0)[..., None]
    o = (a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x1] * fx * (1 - fy) + a[y1, x0] * (1 - fx) * fy + a[y1, x1] * fx * fy)
    lum = o.mean(axis=2, keepdims=True) / 255                 # night grade: blue shadows, warm lights
    o = (o - 128) * 1.08 + 128 + (1 - lum) * np.array([-6, -2, 9]) + lum * np.array([7, 3, -5])
    return Image.fromarray(np.clip(o * VIG, 0, 255).astype(np.uint8))


def before_card(img, t):
    """«۱۰ دقیقه قبل» over the home, after the hook"""
    a, b = 0.25, 2.6
    if not (a <= t <= b):
        return
    al = min(1.0, (t - a) / 0.3, (b - t) / 0.4)
    c = int(255 * al)
    d = ImageDraw.Draw(img)
    fa(d, (W // 2, 330), "۱۰ دقیقه قبل...", font(96), (c, c, c), anchor="mm", stroke_width=int(9 * al), stroke_fill=(0, 0, 0))


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        tt = (cur + " " + w).strip()
        if d.textlength(tt, font=f, direction="rtl", language="fa") > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = tt
    lines.append(cur)
    return lines


NOTE_LINE = (B.T_NOTE - 0.2, B.T_NOTE_OFF - 0.2, "note", NOTE_TEXT, "")


def caption(img, t):
    d = ImageDraw.Draw(img)
    for a, b, who, text, fn in LINES + [NOTE_LINE]:
        if not (a <= t <= b + 0.2) or who == "alert":
            continue
        f, fs = font(72), font(42)
        lines = wrap(d, text, f, W - 160)
        y = 1440 - 46 * (len(lines) - 1)
        fa(d, (W // 2, y - 84), (NAMES.get(who) or "یادداشتِ کیان"), fs, COL[who], anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        for i, ln in enumerate(lines):
            fa(d, (W // 2, y + i * 92), ln, f, (255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))


def lids(img, t):
    lid = 0.0
    for t0, dur in ((B.CUT - 0.3, 0.6), (B.T_BLACK - 0.35, 0.35)):
        u = (t - t0) / dur
        if 0 <= u <= 1:
            lid = max(lid, 1 - abs(2 * u - 1) ** 1.5)
    if lid > 0:
        hh = int(lid * H / 2)
        d = ImageDraw.Draw(img)
        d.rectangle((0, 0, W, hh), fill=(0, 0, 0))
        d.rectangle((0, H - hh, W, H), fill=(0, 0, 0))


def question(img, t):
    q0, text = QUESTION
    if t < q0:
        return
    al = min(1.0, (t - q0) / 0.6)
    c = int(255 * al)
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(wrap(d, text, font(96), W - 140)):
        fa(d, (W // 2, H // 2 - 60 + i * 120), ln, font(96), (c, c, c), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))


def frame(i, t):
    if t >= B.T_BLACK:
        img = Image.new("RGB", (W, H))
    else:
        f = min(i + 1, len(os.listdir(SRC)))
        img = Image.open(os.path.join(SRC, f"f_{f:04d}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
        img = fisheye(img)
        if t < 0.5:
            img = Image.blend(Image.new("RGB", img.size), img, t / 0.5)
        lids(img, t)
    return img


def encode(pattern, out, audio=None):
    a = ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"] if audio else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern] + a + ["-c:v", "libx264",
                    "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    print(out, flush=True)


def main():
    test = [int(v) for v in sys.argv[sys.argv.index("--test") + 1].split(",")] if "--test" in sys.argv else None
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n = int(END * FPS)
    for i in (test or range(n)):
        t = i / FPS
        img = frame(i, t)
        before_card(img, t)
        question(img, t)
        overlay(img, TITLE, t)
        img.save(os.path.join(TMP, f"n_{i:05d}.jpg"), quality=92)
        caption(img, t)
        img.save(os.path.join(TMP, f"c_{i:05d}.jpg"), quality=92)
        if i % 240 == 0:
            print("post", i, "/", n, flush=True)
    if test:
        return
    c, nn = os.path.join(TMP, "c_%05d.jpg"), os.path.join(TMP, "n_%05d.jpg")
    mix, fxw = os.path.join(OUT, "ls_mix.wav"), os.path.join(OUT, "ls_fx.wav")
    encode(c, os.path.join(OUT, "ls_captions.mp4"))
    encode(c, os.path.join(OUT, "ls_sfx_captions.mp4"), fxw)
    encode(c, os.path.join(OUT, "ls_final.mp4"), mix)
    encode(nn, os.path.join(OUT, "ls_clean.mp4"), mix)
    # 16:9 for the long video: the vertical film centred on a blurred, darkened copy of itself
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(OUT, "ls_final.mp4"), "-filter_complex",
                    "[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=30:5,eq=brightness=-0.18[bg];"
                    "[0:v]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "copy", "-movflags", "+faststart", os.path.join(OUT, "ls_wide.mp4")], check=True)
    print(os.path.join(OUT, "ls_wide.mp4"))
    if "--keep" not in sys.argv:
        shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
