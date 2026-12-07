"""Post for «قانون‌ها — اتوبوس شب ۲» (captions_full.py): fisheye, call screens, the rule-13 notification, the photo on
Kian's phone, Persian captions, brand (logo + title) on every frame, fade, question card; then the 4 s hook in front.
    out/night_bus2_silent.mp4 / out/night_bus2_final.mp4   (sound.py first for the final)
"""
import math, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import captions_full as C  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
import brand  # noqa: E402
LINES = [(a, b, w, t) for a, b, w, t, _ in C.LINES]
NAMES, END, PHONE = C.NAMES, C.FILM_END, C.PHONE
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
SRC, TMP, OUT = os.path.join(HERE, "frames"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COL = {"me": (150, 200, 255), "arian": (255, 210, 90), "cop": (255, 120, 100), "rule": (255, 255, 255),
       "mahsa": (255, 150, 200), "driver": (170, 230, 170), "officer": (255, 120, 100), "kian": (255, 110, 110),
       "kian_phone": (255, 110, 110), "kian_rec": (255, 110, 110), "police": (120, 180, 255)}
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
    """Banner at the top like a phone notification: grey 'unknown' line, red bold rule, slides in."""
    for a, b, head, text in PHONE:
        if not (a <= t <= b):
            continue
        u = min(1.0, (t - a) / 0.25, (b - t) / 0.25)
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        x0, x1, h = 40, W - 40, 230
        y0 = int(-h + (h + 250) * u)
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, y0 + 10, x1 + 6, y0 + h + 10), 36, fill=(0, 0, 0, 120))
        ov = Image.alpha_composite(ov, sh.filter(ImageFilter.GaussianBlur(12)))
        d = ImageDraw.Draw(ov)
        d.rounded_rectangle((x0, y0, x1, y0 + h), 36, fill=(246, 244, 240, 245))
        d.ellipse((x1 - 92, y0 + 26, x1 - 44, y0 + 74), fill=(120, 120, 128, 255))
        fa(d, (x1 - 110, y0 + 50), head, font(38), (90, 90, 96, 255), anchor="rm")
        fa(d, (x0 + 40, y0 + 50), "الان", font(32), (130, 130, 136, 255), anchor="lm")
        rule, _, body = text.partition(" — ")
        fa(d, (x1 - 44, y0 + 118), rule, font(64), (205, 20, 30, 255), anchor="rm")
        fa(d, (x1 - 44, y0 + 186), body, font(44), (25, 25, 28, 255), anchor="rm")
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    return img


def call_screen(img, t):
    for (a, b), head, sub, incoming in ((C.CALL, "پلیس", "در حال تماس…", False),
                                       (C.CALL_BACK, "پلیس", "تماس ورودی…", True)):
        if not (a <= t <= b + 0.3):
            continue
        u = min(1.0, (t - a) / 0.25, (b + 0.3 - t) / 0.25)
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        x0, x1, h = 40, W - 40, 210
        y0 = int(-h + (h + 250) * u)
        d.rounded_rectangle((x0, y0, x1, y0 + h), 40, fill=(28, 28, 32, 240))
        fa(d, (x1 - 50, y0 + 60), head, font(56), (255, 255, 255, 255), anchor="rm")
        dots = "." * (1 + int(t * 2) % 3)
        fa(d, (x1 - 50, y0 + 135), sub, font(40), (190, 190, 196, 255), anchor="rm")
        btn = ((x0 + 90, (220, 40, 50, 255)), (x0 + 230, (40, 190, 80, 255))) if incoming else ((x0 + 110, (220, 40, 50, 255)),)
        for cx, col in btn:
            pulse = 1.0 + 0.08 * math.sin(t * 9) * incoming
            r = int(48 * pulse)
            d.ellipse((cx - r, y0 + h // 2 - r, cx + r, y0 + h // 2 + r), fill=col)
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    return img


PHOTO_IMG = Image.open(os.path.join(HERE, "photo.png")).convert("RGB")


def photo(img, t):
    """Kian's phone, full screen: the photo of the two of us from behind, taken tonight, with its caption."""
    a, b, text = C.PHOTO
    if not (a <= t <= b):
        return img
    u = min(1.0, (t - a) / 0.3, (b - t) / 0.3)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pw, ph = 840, 1120
    x0, y0 = (W - pw) // 2, 300 + int(80 * (1 - u))
    d.rounded_rectangle((x0 - 30, y0 - 120, x0 + pw + 30, y0 + ph + 200), 50, fill=(14, 14, 18, int(245 * u)))
    fa(d, (x0 + pw, y0 - 60), "کیان", font(44), (200, 200, 206, int(255 * u)), anchor="rm")
    fa(d, (x0, y0 - 60), "۲۳:۴۱", font(36), (150, 150, 156, int(255 * u)), anchor="lm")
    ph_img = PHOTO_IMG.resize((pw, ph), Image.LANCZOS)
    a_ = Image.new("L", (pw, ph), int(255 * u))
    ov.paste(ph_img, (x0, y0), a_)
    fa(d, (x0 + pw, y0 + ph + 90), text, font(52), (255, 255, 255, int(255 * u)), anchor="rm")
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def question_card(t):
    img = Image.new("RGB", (W, H), (6, 6, 10))
    d = ImageDraw.Draw(img)
    u = min(1.0, t / 0.8)
    c = int(255 * u)
    fa(d, (W // 2, H // 2 - 40), C.QUESTION, font(86), (c, c, c), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    fa(d, (W // 2, H // 2 + 90), C.TITLE, font(44), (int(205 * u), int(20 * u), int(30 * u)), anchor="mm")
    return img


def encode(pattern, out, audio=None):
    a = ["-i", audio, "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-shortest"] if audio else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern] + a + ["-c:v", "libx264",
                    "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    print(out)
    return out


HOLD_F = int(C.HOLD * FPS)


def frame(i):
    out = os.path.join(TMP, f"c_{i:05d}.jpg")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return
    t = i / FPS
    n_film = int(round(C.FILM_END * FPS)) + 1
    if i < n_film:
        hold = i >= HOLD_F                  # the last shot: Mahsa stepping into the dark, held with a slow push-in
        k = min(i, HOLD_F) + 1
        while k > 1 and not os.path.exists(os.path.join(SRC, f"f_{k:04d}.png")):
            k -= 1
        img = Image.open(os.path.join(SRC, f"f_{k:04d}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
        if hold:
            z = 1.0 + 0.04 * (i - HOLD_F) / FPS
            cw, ch_ = int(W / z), int(H / z)
            img = img.crop(((W - cw) // 2, (H - ch_) // 2, (W + cw) // 2, (H + ch_) // 2)).resize((W, H), Image.LANCZOS)
        img = fisheye(img)
        fade = min(1.0, t / 0.4, (C.FILM_END - t) / 0.6)
        if fade < 1:
            img = Image.blend(Image.new("RGB", img.size), img, max(0.0, fade))
        img = notification(img, t)
        img = call_screen(img, t)
        img = photo(img, t)
        caption(img, t)
    else:
        img = question_card(t - C.FILM_END - 0.2)
    img = brand.overlay(img, C.TITLE)
    img.save(out + ".tmp.jpg", quality=92)
    os.replace(out + ".tmp.jpg", out)


def main():
    os.makedirs(TMP, exist_ok=True)         # resumable: frames already in post_tmp are kept
    os.makedirs(OUT, exist_ok=True)
    from multiprocessing import Pool
    with Pool(os.cpu_count()) as pool:
        pool.map(frame, range(int(C.END * FPS)), chunksize=8)
    body = {}
    body["silent"] = encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(OUT, "body_silent.mp4"))
    mix = os.path.join(OUT, "night_bus2_mix.wav")
    if os.path.exists(mix):
        body["final"] = encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(OUT, "body_final.mp4"), mix)
    for k, v in body.items():         # the 4 s hook (taped phone) in front of the whole film
        brand.prepend_hook(v, C.HOOK, os.path.join(OUT, f"night_bus2_{k}.mp4"), "اتوبوس شب ۲", "قانون‌ها")
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
