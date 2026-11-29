"""Post for scene 1 v2 «حمله» (event at second 3): upscale 1280x720 -> 1920x1080, the colour grade of post1, shot F
(the leader) in black-and-white with only red, a white flash on the blast, «۹:۴۱ صبح» at the start, the series title
over the yard after the blast, Persian captions, branding on every frame.
    out/s1b_final.mp4  captions + sound   out/s1b_captions.mp4  captions, no sound   out/s1b_clean.mp4  no captions
"""
import os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines1b import LINES, NAMES, END, FPS, BOOM, BW_SHOTS, shot_at  # noqa: E402
import post1  # noqa: E402
from post1 import W, H, TITLE, font, grade, encode  # noqa: E402
from post_hook import noir  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
from brand import overlay  # noqa: E402
SRC, TMP, OUT = os.path.join(HERE, "framesb"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
post1.NAMES.update(NAMES)
TITLE_AT = (6.4, 10.6)


def titles(img, t):
    d = ImageDraw.Draw(img)
    if 0.2 <= t < 2.9:
        al = min(1.0, (t - 0.2) / 0.3, (2.9 - t) / 0.2)
        c = int(255 * al)
        d.text((W - 90, H - 110), "۹:۴۱ صبح", font=font(64), fill=(c, c, c), anchor="rm", direction="rtl",
               language="fa", stroke_width=int(6 * al), stroke_fill=(0, 0, 0))
    a, b = TITLE_AT
    if a <= t < b:
        al = min(1.0, (t - a) / 0.5, (b - t) / 0.5)
        c = int(255 * al)
        d.text((W // 2, H - 250), TITLE, font=font(96), fill=(c, c, c), anchor="mm", direction="rtl", language="fa",
               stroke_width=int(8 * al), stroke_fill=(0, 0, 0))
        d.text((W // 2, H - 150), "قسمت ۱ — گروگان‌گیری", font=font(48), fill=(c, int(c * 0.85), int(c * 0.85)),
               anchor="mm", direction="rtl", language="fa", stroke_width=int(6 * al), stroke_fill=(0, 0, 0))


def frame(i, t, path=None):
    img = Image.open(path or os.path.join(SRC, f"f_{i + 1:04d}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
    img = noir(img, i) if shot_at(t) in BW_SHOTS else grade(img)
    u = t - BOOM
    if 0 <= u < 0.5:                                                    # the blast: white-hot flash
        img = Image.blend(img, Image.new("RGB", img.size, (255, 236, 210)), 0.85 * (1 - u / 0.5) ** 2)
    if t > END - 0.5:
        img = Image.blend(Image.new("RGB", img.size), img, max(0.0, (END - t) / 0.5))
    return img


def main():
    test = [int(v) for v in sys.argv[sys.argv.index("--test") + 1].split(",")] if "--test" in sys.argv else None
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n = int(END * FPS)
    for i in (test or range(n)):
        t = i / FPS
        img = frame(i, t)
        titles(img, t)
        overlay(img, TITLE, t)
        img.save(os.path.join(TMP, f"n_{i:04d}.jpg"), quality=93)
        for a, b, who, text, _ in LINES:
            if a <= t <= b:
                post1.caption(img, who, text)
        img.save(os.path.join(TMP, f"c_{i:04d}.jpg"), quality=93)
        if i % 200 == 0:
            print("post", i, "/", n, flush=True)
    if test:
        return
    mix = os.path.join(OUT, "s1b_mix.wav")
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "s1b_final.mp4"), mix)
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "s1b_captions.mp4"))
    encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(OUT, "s1b_clean.mp4"), mix)
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
