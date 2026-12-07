"""Post for «بدون چتر»: fisheye + upscale to 1080x1920, then
the 4-s hook (the push, story HOOK) with the film's name big on it (brand.prepend_hook, the user's rule of 7 Dec)
+ «چند دقیقه قبل…» + the whole story + question card that fades to black.
Logo top-left, the name top-right on every frame (brand.overlay).  Captions on story and hook frames.

    out/nochute_silent.mp4   captions, no sound
    out/nochute_clean.mp4    no captions, no sound (for the user's own voices)
    out/nochute_sfx.mp4      captions + ElevenLabs effects   (out/nochute_sfx.wav from sound.py)
    out/nochute.mp4          captions + the user's voices + effects (out/nochute_voice.wav, when it exists)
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
HOOK = (28.2, 32.2)
HOOK_SUB = "پسرعموش… بدون چتر هلش داد"
CARD, BLACK = 4.0, 1.2
FLASH = "چند دقیقه قبل…"
SPEAKERS = {"Me": ("آرین", (40, 120, 210)), "Kian": ("کیان", (200, 140, 20)), "Guard": ("بادیگارد", (60, 60, 70)),
            "Pilot": ("خلبان", (30, 130, 110))}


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


def card(last, t):
    """question over the darkened last frame, then everything fades to black."""
    a = min(1.0, t / 0.6)
    img = Image.blend(last, Image.new("RGB", last.size, (0, 0, 0)), 0.6 * a)
    d = ImageDraw.Draw(img)
    c = int(255 * a)
    d.text((W // 2, 760), "؟", font=font(170), fill=(int(225 * a), int(40 * a), int(40 * a)), anchor="mm")
    d.text((W // 2, 960), QUESTION, font=font(int(100 * (0.85 + 0.15 * a))), fill=(c, c, c), anchor="mm",
           direction="rtl", language="fa", stroke_width=8, stroke_fill=(0, 0, 0))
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
    body.append((encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(TMP, "b_silent.mp4")), "nochute_silent.mp4"))
    body.append((encode(os.path.join(TMP, "n_%05d.jpg"), os.path.join(TMP, "b_clean.mp4")), "nochute_clean.mp4"))
    for wav, mp4 in (("nochute_story_sfx.wav", "nochute_sfx.mp4"), ("nochute_story_voice.wav", "nochute.mp4")):
        if os.path.exists(os.path.join(OUT, wav)):
            body.append((encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(TMP, "b_" + mp4),
                                os.path.join(OUT, wav)), mp4))
    for b, mp4 in body:                     # the push first (4 s, its own sound), then the whole film
        prepend_hook(b, HOOK[0], os.path.join(OUT, mp4), TITLE, HOOK_SUB, secs=HOOK[1] - HOOK[0])
        print(os.path.join(OUT, mp4))
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
