"""Post for «پناهگاه ۸ — خراش»: frames were rendered on twos (odd frames); fisheye + upscale to 1080x1920,
the 4-s hook (every switch -> the headlights -> the scream) with the name big on it (brand.prepend_hook),
«جاده‌ی جنگلی — نیمه‌شب» + the whole story + the freeze on Lena with only the question, then black.
Logo top-left, the name top-right on every frame (brand.overlay).  Captions in Persian (Vazirmatn).

    out/s8_silent.mp4   captions, no sound          out/s8_clean.mp4   no captions, no sound
    out/s8_sfx.mp4      captions + effects          out/s8.mp4         captions + the user's voices + effects
"""
import json
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, features

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from captions import CAPTIONS, LINES, END, TITLE, QUESTION  # noqa: E402
from brand import overlay, prepend_hook  # noqa: E402

FRAMES = os.path.join(HERE, "frames")
TMP, OUT = os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
EV = json.load(open(os.path.join(HERE, "events.json")))
HOOK = (EV["light"] - 1.6, EV["light"] + 2.4)
HOOK_SUB = "«اگه چیزی دیدید... فقط چراغ‌ها رو روشن کنید.»"
CARD, BLACK = 5.0, 1.0
FLASH = "جاده‌ی جنگلی — نیمه‌شب"
SPEAKERS = {"Me": ("من", (40, 120, 210)), "Lena": ("لنا", (190, 40, 80)), "Rescuer": ("نجات‌دهنده", (220, 120, 20))}
_pl = os.path.join(HERE, "voice", "placed.json")
if os.path.exists(_pl):                                   # the user's recording: real line times
    _p = json.load(open(_pl))
    CAPTIONS = [(_p[k][0], _p[k][1] + 0.3, who, text) for k, who, text in LINES if k in _p]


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
    for a, b, who, text in CAPTIONS:
        if a <= st <= b:
            k = min(1.0, (st - a) / 0.15)
            y = int(H * 0.72)
            name, col = SPEAKERS[who]
            rows = text.split("\n")
            fz = font(int(60 * (0.85 + 0.15 * k)))
            pill(d, W // 2, y - 105 - 48 * (len(rows) - 1), name, col)
            d.multiline_text((W // 2, y), "\n".join(rows), font=fz, fill=(255, 255, 255), anchor="mm", align="center",
                             direction="rtl", language="fa", stroke_width=9, stroke_fill=(15, 15, 15))


def flash(img, t):
    a = max(0.0, min(1.0, t / 0.25, (2.4 - t) / 0.4))
    if a > 0:
        c = int(255 * a)
        ImageDraw.Draw(img).text((W // 2, 330), FLASH, font=font(78), fill=(c, c, c), anchor="mm",
                                 direction="rtl", language="fa", stroke_width=8, stroke_fill=(0, 0, 0))


def card(last, t):
    a = min(1.0, t / 0.6)
    img = Image.blend(last, Image.new("RGB", last.size, (0, 0, 0)), 0.45 * a)
    d = ImageDraw.Draw(img)
    c = int(255 * a)
    d.multiline_text((W // 2, 1180), QUESTION, font=font(int(62 * (0.85 + 0.15 * a))), fill=(c, c, c), anchor="mm",
                     align="center", direction="rtl", language="fa", stroke_width=8, stroke_fill=(0, 0, 0))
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
    os.makedirs(os.path.join(TMP, "odd"))
    os.makedirs(OUT, exist_ok=True)
    n_story = int(round(END * FPS))
    # the odd frames, fisheyed and upscaled once (JPG, to save disk)
    odd = [f for f in range(1, n_story + 1, 2)]
    for k, f in enumerate(odd):
        os.symlink(os.path.join(FRAMES, f"f_{f:04d}.png"), os.path.join(TMP, "odd", f"o_{k:05d}.png"))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(TMP, "odd", "o_%05d.png"),
                    "-vf", f"lenscorrection=k1=0.22:k2=0.05:i=bilinear,scale={int(W * 1.2)}:{int(H * 1.2)}:"
                           f"flags=lanczos,crop={W}:{H}", "-q:v", "2", os.path.join(TMP, "d_%05d.jpg")], check=True)

    def frame(n):                     # story frame n (1-based) -> the odd frame at or before it
        return Image.open(os.path.join(TMP, f"d_{(n - 1) // 2 + 1:05d}.jpg")).convert("RGB")

    seq = [(n, (n - 1) / FPS) for n in range(1, n_story + 1)]
    last = frame(n_story)
    i = 0
    for n, t in seq:
        img = frame(n)
        overlay(img, TITLE)
        flash(img, t)
        img.save(os.path.join(TMP, f"n_{i:05d}.jpg"), quality=93)
        caption(img, t)
        img.save(os.path.join(TMP, f"c_{i:05d}.jpg"), quality=93)
        i += 1
    for k in range(int((CARD + BLACK) * FPS)):
        img = card(last, k / FPS)
        img.save(os.path.join(TMP, f"n_{i:05d}.jpg"), quality=93)
        img.save(os.path.join(TMP, f"c_{i:05d}.jpg"), quality=93)
        i += 1
    shutil.rmtree(os.path.join(TMP, "odd"))
    for f in os.listdir(TMP):
        if f.startswith("d_"):
            os.remove(os.path.join(TMP, f))
    body = [(encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(TMP, "b_silent.mp4")), "s8_silent.mp4"),
            (encode(os.path.join(TMP, "n_%05d.jpg"), os.path.join(TMP, "b_clean.mp4")), "s8_clean.mp4")]
    for wav, mp4 in (("s8_story_sfx.wav", "s8_sfx.mp4"), ("s8_story_voice.wav", "s8.mp4")):
        if os.path.exists(os.path.join(OUT, wav)):
            body.append((encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(TMP, "b_" + mp4),
                                os.path.join(OUT, wav)), mp4))
    for b, mp4 in body:
        prepend_hook(b, HOOK[0], os.path.join(OUT, mp4), TITLE, HOOK_SUB, secs=HOOK[1] - HOOK[0])
        print(os.path.join(OUT, mp4))
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
