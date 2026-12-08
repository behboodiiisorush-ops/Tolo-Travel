"""Post for «فقط یک صدا»: fisheye + upscale to 1080x1920, then
the 4-s hook (the whimper -> «اونا شنیدنش!», story HOOK) with the film's name big on it (brand.prepend_hook)
+ «پارک — ساعت ۲۰:۱۳» + the whole story + the freeze on Lena with «آره / نه» buttons, «قسمت ۱» and the question.
Logo top-left, the name top-right on every frame (brand.overlay).  Captions on story and hook frames.

    out/onesound_silent.mp4   captions, no sound
    out/onesound_clean.mp4    no captions, no sound (for the user's own voices)
    out/onesound_sfx.mp4      captions + ElevenLabs effects   (out/onesound_sfx.wav from sound.py)
    out/onesound.mp4          captions + the user's voices + effects (out/onesound_voice.wav, when it exists)
"""
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, features

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from captions import LINES, END, TITLE, QUESTION  # noqa: E402
from brand import overlay, prepend_hook  # noqa: E402

FRAMES = os.path.join(HERE, "frames")
TMP, OUT = os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
from beats import T_WHIMPER  # noqa: E402
HOOK = (T_WHIMPER - 0.5, T_WHIMPER + 3.5)
HOOK_SUB = "اونا فقط با صدا شکار می‌کنن…"
CARD, BLACK = 5.0, 1.0
FLASH = "پارک — ساعت ۲۰:۱۳"
SPEAKERS = {"Me": ("آرین", (40, 120, 210)), "Lena": ("لنا", (190, 40, 80)), "Guard": ("نگهبان", (220, 120, 20))}


def font(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


def pill(d, cx, cy, text, color, size=44):
    f = font(size)
    l, t, r, b = d.textbbox((cx, cy), text, font=f, anchor="mm", direction="rtl", language="fa")
    d.rounded_rectangle((l - 30, t - 14, r + 30, b + 14), radius=(b - t) // 2 + 14, fill=color,
                        outline=(15, 15, 15), width=5)
    d.text((cx, cy), text, font=f, fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa")


def caption(img, st):
    d = ImageDraw.Draw(img)
    for a, b, who, text, _ in LINES:
        if a <= st <= b:
            k = min(1.0, (st - a) / 0.15)
            y = int(H * 0.72)
            name, col = SPEAKERS[who]
            words, rows, cur = text.split(), [], ""
            fz = font(int(80 * (0.85 + 0.15 * k)))
            for w_ in words:
                tst = (cur + " " + w_).strip()
                if d.textlength(tst, font=fz, direction="rtl", language="fa") > W - 140 and cur:
                    rows.append(cur); cur = w_
                else:
                    cur = tst
            rows.append(cur)
            text = "\n".join(rows)
            pill(d, W // 2, y - 105 - 50 * (len(rows) - 1), name, col)
            d.multiline_text((W // 2, y), text, font=font(int(80 * (0.85 + 0.15 * k))), fill=(255, 255, 255),
                             anchor="mm", align="center", direction="rtl", language="fa", stroke_width=9,
                             stroke_fill=(15, 15, 15))


def flash(img, t):
    a = max(0.0, min(1.0, t / 0.25, (2.0 - t) / 0.4))
    if a > 0:
        c = int(255 * a)
        ImageDraw.Draw(img).text((W // 2, 330), FLASH, font=font(80), fill=(c, c, c), anchor="mm",
                                 direction="rtl", language="fa", stroke_width=8, stroke_fill=(0, 0, 0))


def button(d, cx, cy, text, col, a, pressed=0.0):
    f = font(int(96 * (0.9 + 0.1 * a)))
    l, tp, r, bt = d.textbbox((cx, cy), text, font=f, anchor="mm", direction="rtl", language="fa")
    pad = 70
    c = tuple(int(v * a) for v in col)
    d.rounded_rectangle((l - pad, tp - 40, r + pad, bt + 40), radius=60, fill=c, outline=(255, 255, 255), width=8)
    d.text((cx, cy), text, font=f, fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa",
           stroke_width=4, stroke_fill=(20, 20, 20))


def card(last, t):
    """the freeze on Lena: «قسمت ۱», the question, and two buttons «آره» / «نه»; then black."""
    a = min(1.0, t / 0.6)
    img = Image.blend(last, Image.new("RGB", last.size, (0, 0, 0)), 0.45 * a)
    d = ImageDraw.Draw(img)
    c = int(255 * a)
    d.text((W // 2, 300), "قسمت ۱", font=font(70), fill=(int(230 * a), int(60 * a), int(60 * a)), anchor="mm",
           direction="rtl", language="fa", stroke_width=6, stroke_fill=(0, 0, 0))
    d.text((W // 2, 1180), QUESTION, font=font(int(86 * (0.85 + 0.15 * a))), fill=(c, c, c), anchor="mm",
           direction="rtl", language="fa", stroke_width=8, stroke_fill=(0, 0, 0))
    b = min(1.0, max(0.0, (t - 0.5) / 0.4))
    if b > 0:
        button(d, W // 2 + 230, 1420, "آره", (40, 170, 80), b)
        button(d, W // 2 - 230, 1420, "نه", (200, 40, 50), b)
    overlay(img, TITLE)
    if t > CARD:
        img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), min(1.0, (t - CARD) / 0.5))
    return img


def encode(pattern, out, audio=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-shortest"]
    cmd += ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    return out


def main():
    assert features.check("raqm")
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n_story = int(round(END * FPS))
    # fisheye-style barrel distortion, then zoom in to hide the bent borders (as in «واگن آخر»)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-start_number", "1",
                    "-i", os.path.join(FRAMES, "f_%04d.png"), "-frames:v", str(n_story),
                    "-vf", f"lenscorrection=k1=0.22:k2=0.05:i=bilinear,scale={int(W * 1.2)}:{int(H * 1.2)}:"
                           f"flags=lanczos,crop={W}:{H}", os.path.join(TMP, "d_%04d.png")], check=True)

    def frame(n):
        return Image.open(os.path.join(TMP, f"d_{n:04d}.png")).convert("RGB")

    seq = [(n, "story", (n - 1) / FPS) for n in range(1, n_story + 1)]
    seq += [(None, "card", i / FPS) for i in range(int((CARD + BLACK) * FPS))]
    last = frame(n_story)
    for i, (n, kind, t) in enumerate(seq):
        if kind == "card":
            img = card(last, t)
        else:
            img = frame(n)
            overlay(img, TITLE)
            if kind == "story":
                flash(img, t)
        img.save(os.path.join(TMP, f"n_{i:05d}.jpg"), quality=95)
        if kind in ("story", "hook"):
            caption(img, (n - 1) / FPS)
        img.save(os.path.join(TMP, f"c_{i:05d}.jpg"), quality=95)
    body = []
    body.append((encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(TMP, "b_silent.mp4")), "onesound_silent.mp4"))
    body.append((encode(os.path.join(TMP, "n_%05d.jpg"), os.path.join(TMP, "b_clean.mp4")), "onesound_clean.mp4"))
    for wav, mp4 in (("onesound_story_sfx.wav", "onesound_sfx.mp4"), ("onesound_story_voice.wav", "onesound.mp4")):
        if os.path.exists(os.path.join(OUT, wav)):
            body.append((encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(TMP, "b_" + mp4),
                                os.path.join(OUT, wav)), mp4))
    for b, mp4 in body:                     # the push first (4 s, its own sound), then the whole film
        prepend_hook(b, HOOK[0], os.path.join(OUT, mp4), TITLE, HOOK_SUB, secs=HOOK[1] - HOOK[0])
        print(os.path.join(OUT, mp4))
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
