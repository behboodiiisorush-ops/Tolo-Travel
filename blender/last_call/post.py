"""
Post for «آخرین تماس» (16:9, 1280x720): frames on twos -> 24 fps, light grain + vignette, Persian captions with
speaker pills, «۰۲:۱۳» on black after the last shot, the question card, branding on every frame.

    python3 post.py   ->  out/last_call_{captions,clean,sfx,voiced}.mp4   (wavs from el_mix.py)
"""
import os
import random
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "frames")
TMP = os.path.join(HERE, "post_tmp")
OUT = os.path.join(HERE, "out")
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS = 24
W, H = 1280, 720
sys.path.insert(0, HERE)
from captions import CARD_SECONDS, QUESTION, TITLE  # noqa: E402
from times import CAPTIONS, END, SHOT  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from brand import overlay as brand_overlay  # noqa: E402

LAST = int(END * FPS) + 1
MASK_T = float(os.environ.get("MASK_T", "0"))      # after this the masked man is called the double
SPEAKERS = {"Me": ("من", (60, 150, 80)), "Masked": ("مرد نقاب‌دار", (120, 30, 35)),
            "Double": ("همزاد", (120, 30, 35)), "Phone": ("تلفن — شماره‌ی خودم", (70, 70, 90)),
            "Officer1": ("مأمور", (30, 60, 120)), "Officer2": ("مأمور دوم", (40, 80, 140)),
            "Speaker": ("بلندگوی سکو", (90, 90, 90))}


def font(size):
    return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)


def draw_text(d, xy, text, size, fill=(255, 255, 255), stroke=5, max_w=W - 120):
    while size > 20:
        l, t, r, b = d.multiline_textbbox(xy, text, font=font(size), anchor="mm", align="center", direction="rtl",
                                          language="fa", stroke_width=stroke, spacing=10)
        if r - l <= max_w:
            break
        size -= 2
    d.multiline_text(xy, text, font=font(size), fill=fill, anchor="mm", align="center", direction="rtl",
                     language="fa", stroke_width=stroke, stroke_fill=(10, 10, 10), spacing=10)


def pill(d, cx, cy, text, color, size=24):
    f = font(size)
    l, t, r, b = d.textbbox((cx, cy), text, font=f, anchor="mm", direction="rtl", language="fa")
    d.rounded_rectangle((l - 16, t - 8, r + 16, b + 8), radius=(b - t) // 2 + 8, fill=color, outline=(10, 10, 10),
                        width=3)
    d.text((cx, cy), text, font=f, fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa")


VIG = None


def look(img, i):
    """Film look: a soft vignette and fine grain."""
    global VIG
    if VIG is None:
        m = Image.new("L", (W, H), 0)
        dm = ImageDraw.Draw(m)
        dm.ellipse((-W * 0.15, -H * 0.25, W * 1.15, H * 1.25), fill=255)
        VIG = m.filter(ImageFilter.GaussianBlur(120))
    img = Image.composite(img, Image.new("RGB", (W, H), (0, 0, 0)), VIG.point(lambda v: 90 + v * 165 // 255))
    r = random.Random(i)
    noise = Image.effect_noise((W // 2, H // 2), 22).resize((W, H)).convert("RGB")
    return Image.blend(img, noise, 0.035 + 0.01 * r.random())


def captions(img, t):
    d = ImageDraw.Draw(img)
    cur = [c for c in CAPTIONS if c[0] <= t <= c[1] + 0.25]
    for a, b, who, text in cur[-1:]:
        k = min(1.0, (t - a) / 0.15)
        if who == "Masked" and MASK_T and a >= MASK_T:
            who = "Double"
        name, col = SPEAKERS[who]
        y = H - 90
        pill(d, W // 2, y - 42 - 20 * text.count("\n"), name, col)
        draw_text(d, (W // 2, y), text, int(36 * (0.9 + 0.1 * k)))
    return img


def black_end(img, t):
    if t < SHOT:
        return img
    img = Image.new("RGB", (W, H), (0, 0, 0))
    if t > SHOT + 1.6:
        k = min(1.0, (t - SHOT - 1.6) / 0.8)
        d = ImageDraw.Draw(img)
        draw_text(d, (W // 2, H // 2), "۰۲:۱۳", 64, fill=tuple(int(235 * k) for _ in range(3)), stroke=0)
    return img


def final_card(k):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    draw_text(d, (W // 2, 190), QUESTION, int(46 * (0.85 + 0.15 * k)), stroke=6)
    for i, (label, col) in enumerate((("جواب می‌دادم", (150, 30, 40)), ("هیچ‌وقت جواب نمی‌دادم", (50, 50, 60)))):
        y = 360 + i * 120
        d.rounded_rectangle((300, y - 44, W - 300, y + 44), radius=40, fill=col, outline=(255, 255, 255), width=4)
        d.text((W // 2 + 20, y), label, font=font(32), fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa")
        d.ellipse((318, y - 26, 370, y + 26), fill=(255, 255, 255))
        d.text((344, y), "AB"[i], font=font(30), fill=col, anchor="mm")
    draw_text(d, (W // 2, 620), "جوابت رو کامنت کن", 36, fill=(255, 225, 120), stroke=5)
    return img


def main():
    assert features.check("raqm"), "Pillow needs raqm for Persian text"
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    i = 0
    for f in range(1, LAST + 1):
        t = (f - 1) / FPS
        src = os.path.join(FRAMES, f"f_{f - (1 - f % 2):04d}.png")
        base = look(Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS), f)
        base = black_end(base, t)
        brand_overlay(captions(base.copy(), t), TITLE).save(os.path.join(TMP, f"c_{i:05d}.jpg"), quality=93)
        brand_overlay(base, TITLE).save(os.path.join(TMP, f"n_{i:05d}.jpg"), quality=93)
        i += 1
    for j in range(CARD_SECONDS * FPS):
        card = brand_overlay(final_card(min(1.0, j / 12)), TITLE)
        card.save(os.path.join(TMP, f"c_{i:05d}.jpg"), quality=93)
        card.save(os.path.join(TMP, f"n_{i:05d}.jpg"), quality=93)
        i += 1

    def encode(prefix, out, wav=None):
        cmd = ["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(TMP, prefix + "_%05d.jpg")]
        if wav:
            cmd += ["-i", wav, "-map", "0:v", "-map", "1:a", "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-shortest"]
        cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-movflags", "+faststart", out]
        subprocess.run(cmd, check=True)
        print(out)

    encode("c", os.path.join(OUT, "last_call_captions.mp4"))
    encode("n", os.path.join(OUT, "last_call_clean.mp4"))
    for wav, name in (("sfx.wav", "last_call_sfx.mp4"), ("voiced.wav", "last_call_voiced.mp4")):
        p = os.path.join(OUT, wav)
        if os.path.exists(p):
            encode("c", os.path.join(OUT, name), p)
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
