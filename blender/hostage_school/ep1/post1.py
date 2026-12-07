"""Post for ep1 scene 1: upscale 1280x720 -> 1920x1080, a light cinematic colour grade (warm highlights, cool
shadows, contrast, vignette), the opening titles, Persian captions, the channel branding on every frame.
    out/s1_final.mp4      captions + sound
    out/s1_captions.mp4   captions, no sound
    out/s1_clean.mp4      no captions, sound
"""
import os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines1 import LINES, NAMES, END, FPS  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
from brand import overlay  # noqa: E402
TITLE = "مدرسه‌ی گروگان‌ها"
FONT = os.path.join(HERE, "..", "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
W, H = 1920, 1080
SRC, TMP, OUT = os.path.join(HERE, "frames"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COL = {"arian": (140, 230, 140), "daniel": (255, 215, 90), "sara": (110, 225, 225), "teacher": (235, 235, 235)}
YY, XX = np.mgrid[0:H, 0:W]
VIGN = np.clip(1.12 - 0.42 * (((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2), 0.55, 1.0)[..., None]


def font(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


def grade(img):
    a = np.asarray(img).astype(np.float32) / 255.0
    a = np.clip((a - 0.5) * 1.08 + 0.5, 0, 1)
    L = a.mean(-1, keepdims=True)
    warm, cool = np.array([1.04, 1.0, 0.94]), np.array([0.94, 1.0, 1.06])
    a = a * (cool + (warm - cool) * L)
    a = a * VIGN
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def titles(img, t):
    d = ImageDraw.Draw(img)
    if 1.0 <= t < 7.5:
        al = min(1.0, (t - 1.0) / 0.6, (7.5 - t) / 0.6)
        c = int(255 * al)
        d.text((W // 2, H - 250), TITLE, font=font(96), fill=(c, c, c), anchor="mm", direction="rtl", language="fa",
               stroke_width=int(8 * al), stroke_fill=(0, 0, 0))
        d.text((W // 2, H - 150), "قسمت ۱ — گروگان‌گیری", font=font(48), fill=(c, int(c * 0.85), int(c * 0.85)),
               anchor="mm", direction="rtl", language="fa", stroke_width=int(6 * al), stroke_fill=(0, 0, 0))
    if 15.2 <= t < 19.5:
        al = min(1.0, (t - 15.2) / 0.4, (19.5 - t) / 0.5)
        c = int(255 * al)
        d.text((W - 90, H - 110), "۹:۴۱ صبح", font=font(64), fill=(c, c, c), anchor="rm", direction="rtl", language="fa",
               stroke_width=int(6 * al), stroke_fill=(0, 0, 0))


def caption(img, who, text):
    d = ImageDraw.Draw(img)
    d.text((W // 2, H - 175), NAMES[who], font=font(40), fill=COL[who], anchor="mm", direction="rtl", language="fa",
           stroke_width=5, stroke_fill=(0, 0, 0))
    d.text((W // 2, H - 110), text, font=font(60), fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa",
           stroke_width=7, stroke_fill=(0, 0, 0))


def encode(pattern, out, audio=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-crf", "20", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(out)


def main():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n = int(END * FPS)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(SRC, "f_%04d.png"),
                    "-frames:v", str(n), "-vf", f"scale={W}:{H}:flags=lanczos", "-q:v", "2",
                    os.path.join(TMP, "u_%04d.jpg")], check=True)
    for i in range(n):
        t = i / FPS
        src = os.path.join(TMP, f"u_{i + 1:04d}.jpg")
        img = grade(Image.open(src).convert("RGB"))
        os.remove(src)
        fade = min(1.0, (t + 0.04) / 0.6, max(0.0, (END - t) / 0.5))
        if fade < 1:
            img = Image.blend(Image.new("RGB", img.size), img, fade)
        titles(img, t)
        overlay(img, TITLE)
        img.save(os.path.join(TMP, f"n_{i:04d}.jpg"), quality=93)
        for a, b, who, text, _ in LINES:
            if a <= t <= b:
                caption(img, who, text)
        img.save(os.path.join(TMP, f"c_{i:04d}.jpg"), quality=93)
    mix = os.path.join(OUT, "s1_mix.wav")
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "s1_final.mp4"), mix)
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "s1_captions.mp4"))
    encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(OUT, "s1_clean.mp4"), mix)
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
