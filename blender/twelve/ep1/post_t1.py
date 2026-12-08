"""Post for «۱۲ دقیقه» ep1 «آژیر» (vertical 1080x1920, after night_bus/post_full.py): fisheye, day grade, the emergency
alert on my phone, the countdown clock (12:00 from T_CLOCK, never stops), the hook title «سد شکست...», Kian's call,
Persian captions, a blink at the cut, black + the question card, branding (moving logo) on every frame.
    python3 post_t1.py [--test 100,900]
    out/t1_final.mp4 (voices+fx, captions)  out/t1_clean.mp4 (no captions)  out/t1_captions.mp4 (silent)
    out/t1_sfx_captions.mp4 (effects only + captions)  out/t1_wide.mp4 (16:9, the vertical film on a blurred background)"""
import math, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
from lines_t1 import LINES, NAMES, END, FPS, QUESTION  # noqa: E402
import beats_t1 as B  # noqa: E402
from brand import overlay  # noqa: E402
TITLE = "۱۲ دقیقه"
FONT = os.path.join(HERE, "..", "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
W, H = 1080, 1920
SRC, TMP, OUT = os.path.join(HERE, "frames"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COL = {"me": (150, 200, 255), "arian": (255, 210, 90), "mahsa": (255, 150, 200), "kian": (255, 120, 110),
       "kazemi": (170, 230, 170), "alert": (255, 90, 80)}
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
    lum = o.mean(axis=2, keepdims=True) / 255                 # a warm, contrasty day grade
    o = (o - 128) * 1.08 + 128 + (1 - lum) * np.array([-4, -2, 6]) + lum * np.array([6, 3, -4])
    return Image.fromarray(np.clip(o * VIG, 0, 255).astype(np.uint8))


FA_DIG = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def clock(img, t):
    """the countdown: 12:00 at T_CLOCK, red, top centre; pulses on every second"""
    if t < B.T_CLOCK or t >= B.T_BLACK + 0.2:
        return
    left = max(0.0, 720.0 - (t - B.T_CLOCK))
    m, s = int(left // 60), int(left % 60)
    txt = f"{m:02d}:{s:02d}".translate(FA_DIG)
    u = min(1.0, (t - B.T_CLOCK) / 0.3)
    big = 1.0 + 0.6 * (1 - seg(t, B.T_CLOCK + 2.6, B.T_CLOCK + 3.4))   # big at first, then settles at the top
    frac = (t - B.T_CLOCK) % 1.0
    pulse = 1.0 + 0.06 * max(0.0, 1 - frac / 0.18)
    sz = int(96 * big * pulse)
    y = int(230 + 520 * (1 - seg(t, B.T_CLOCK + 2.6, B.T_CLOCK + 3.4)))
    d = ImageDraw.Draw(img)
    w = d.textlength(txt, font=font(sz))
    d.rounded_rectangle((W // 2 - w / 2 - 34, y - sz * 0.62, W // 2 + w / 2 + 34, y + sz * 0.62), 26,
                        fill=(0, 0, 0), outline=(230, 30, 35), width=5)
    c = (int(255 * u), int(60 * u), int(55 * u))
    d.text((W // 2, y), txt, font=font(sz), fill=c, anchor="mm")


def hook_title(img, t):
    a, b = B.T_CLOCK, B.T_CLOCK + 3.2
    if not (a <= t <= b):
        return
    al = min(1.0, (t - a) / 0.25, (b - t) / 0.35)
    c = int(255 * al)
    d = ImageDraw.Draw(img)
    fa(d, (W // 2, 1020), "سد شکست.", font(118), (c, c, c), anchor="mm", stroke_width=int(10 * al), stroke_fill=(0, 0, 0))
    fa(d, (W // 2, 1160), "۱۲ دقیقه وقت داریم.", font(92), (c, int(c * 0.25), int(c * 0.22)), anchor="mm",
       stroke_width=int(9 * al), stroke_fill=(0, 0, 0))


def card(img, t, a, b, draw_fn):
    if not (a <= t <= b):
        return img
    u = min(1.0, (t - a) / 0.25, (b - t) / 0.25)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    x0, x1, h = 40, W - 40, 250
    y0 = int(-h + (h + 330) * u)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, y0 + 10, x1 + 6, y0 + h + 10), 36, fill=(0, 0, 0, 120))
    ov = Image.alpha_composite(ov, sh.filter(ImageFilter.GaussianBlur(12)))
    draw_fn(ImageDraw.Draw(ov), x0, x1, y0, h, t)
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def alert_card(d, x0, x1, y0, h, t):
    d.rounded_rectangle((x0, y0, x1, y0 + h), 36, fill=(250, 244, 240, 248))
    d.rounded_rectangle((x0, y0, x1, y0 + 70), 36, fill=(205, 25, 30, 255))
    d.rectangle((x0, y0 + 40, x1, y0 + 70), fill=(205, 25, 30, 255))
    fa(d, (x1 - 40, y0 + 36), "⚠ هشدار اضطراری", font(40), (255, 255, 255, 255), anchor="rm")
    fa(d, (x0 + 40, y0 + 36), "الان", font(30), (255, 230, 230, 255), anchor="lm")
    fa(d, (x1 - 44, y0 + 125), "سد بالادست شکسته است.", font(54), (25, 25, 28, 255), anchor="rm")
    fa(d, (x1 - 44, y0 + 195), "فوراً به بلندترین نقطه بروید.", font(46), (60, 60, 66, 255), anchor="rm")


def call_card(d, x0, x1, y0, h, t):
    d.rounded_rectangle((x0, y0, x1, y0 + h), 40, fill=(28, 28, 32, 242))
    fa(d, (x1 - 50, y0 + 80), "کیان", font(64), (255, 255, 255, 255), anchor="rm")
    fa(d, (x1 - 50, y0 + 165), "تماس ورودی…", font(40), (190, 190, 196, 255), anchor="rm")
    for cx, col in ((x0 + 90, (220, 40, 50, 255)), (x0 + 230, (40, 190, 80, 255))):
        r = int(50 * (1.0 + 0.08 * math.sin(t * 9)))
        d.ellipse((cx - r, y0 + h // 2 - r, cx + r, y0 + h // 2 + r), fill=col)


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


def caption(img, t):
    d = ImageDraw.Draw(img)
    for a, b, who, text, fn in LINES:
        if not (a <= t <= b + 0.2) or who == "alert":
            continue
        f, fs = font(72), font(42)
        lines = wrap(d, text, f, W - 160)
        y = 1440 - 46 * (len(lines) - 1)
        fa(d, (W // 2, y - 84), NAMES[who], fs, COL[who], anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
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
    fa(d, (W // 2, H // 2 + 220), "قسمت بعد: زیرزمین", font(50), (int(230 * al), int(40 * al), int(40 * al)), anchor="mm")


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
        img = card(img, t, B.T_ALARM + 0.15, B.T_CRACK - 0.6, alert_card)
        img = card(img, t, B.T_RING, B.T_EAR - 0.1, call_card)
        clock(img, t)
        hook_title(img, t)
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
    mix, fxw = os.path.join(OUT, "t1_mix.wav"), os.path.join(OUT, "t1_fx.wav")
    encode(c, os.path.join(OUT, "t1_captions.mp4"))
    encode(c, os.path.join(OUT, "t1_sfx_captions.mp4"), fxw)
    encode(c, os.path.join(OUT, "t1_final.mp4"), mix)
    encode(nn, os.path.join(OUT, "t1_clean.mp4"), mix)
    # 16:9 for the long video: the vertical film centred on a blurred, darkened copy of itself
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(OUT, "t1_final.mp4"), "-filter_complex",
                    "[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=30:5,eq=brightness=-0.18[bg];"
                    "[0:v]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "copy", "-movflags", "+faststart", os.path.join(OUT, "t1_wide.mp4")], check=True)
    print(os.path.join(OUT, "t1_wide.mp4"))
    if "--keep" not in sys.argv:
        shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
