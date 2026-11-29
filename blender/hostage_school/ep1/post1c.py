"""Post for scene 1 v3 (POV through Arian, fisheye like «دیوار»), otherwise as v2 (post1b): upscale 1280x720 -> 1920x1080, the colour grade of post1, shot F
(the leader) in black-and-white with only red, a white flash on the blast, «۹:۴۱ صبح» at the start, the series title
over the yard after the blast, Persian captions, branding on every frame.
    out/s1c_final.mp4  captions + sound   out/s1c_captions.mp4  captions, no sound   out/s1c_clean.mp4  no captions
"""
import os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines1c import LINES, NAMES, END, FPS, BOOM, BW_SHOTS, shot_at, QUESTION  # noqa: E402
import post1  # noqa: E402
from post1 import W, H, TITLE, font, grade, encode  # noqa: E402
from post_hook import noir  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
from brand import overlay  # noqa: E402
SRC, TMP, OUT = os.path.join(HERE, "framesc"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
post1.NAMES.update(NAMES)
post1.COL.update(a1=(255, 120, 110), a2=(255, 160, 120))
TITLE_AT = (6.4, 10.6)


def titles(img, t):
    d = ImageDraw.Draw(img)
    if 0.2 <= t < 2.9:
        al = min(1.0, (t - 0.2) / 0.3, (2.9 - t) / 0.2)
        c = int(255 * al)
        d.text((W - 60, 175), "۹:۴۱ صبح", font=font(58), fill=(c, c, c), anchor="rm", direction="rtl",
               language="fa", stroke_width=int(6 * al), stroke_fill=(0, 0, 0))
    a, b = TITLE_AT
    if a <= t < b:
        al = min(1.0, (t - a) / 0.5, (b - t) / 0.5)
        c = int(255 * al)
        d.text((W // 2, H - 250), TITLE, font=font(96), fill=(c, c, c), anchor="mm", direction="rtl", language="fa",
               stroke_width=int(8 * al), stroke_fill=(0, 0, 0))
        d.text((W // 2, H - 150), "قسمت ۱ — گروگان‌گیری", font=font(48), fill=(c, int(c * 0.85), int(c * 0.85)),
               anchor="mm", direction="rtl", language="fa", stroke_width=int(6 * al), stroke_fill=(0, 0, 0))


def fisheye(frames=None):
    """1280x720 -> 1920x1080 with the POV fisheye (my eyes), into post_tmp/u_XXXX.png."""
    vf = f"scale=2286:1286:flags=lanczos,lenscorrection=k1=0.15:k2=0.03:i=bilinear,crop={W}:{H}"
    if frames is None:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(SRC, "f_%04d.png"), "-vf", vf,
                        os.path.join(TMP, "u_%04d.png")], check=True)
    else:
        for f in frames:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(SRC, f"f_{f:04d}.png"), "-vf", vf,
                            os.path.join(TMP, f"u_{f:04d}.png")], check=True)


def frame(i, t, path=None):
    img = Image.open(path or os.path.join(TMP, f"u_{i + 1:04d}.png")).convert("RGB")
    img = noir(img, i) if shot_at(t) in BW_SHOTS else grade(img)
    u = t - BOOM
    if 0 <= u < 0.5:                                                    # the blast: white-hot flash
        img = Image.blend(img, Image.new("RGB", img.size, (255, 236, 210)), 0.85 * (1 - u / 0.5) ** 2)
    q0 = QUESTION[0]
    if t > q0 - 0.6:                                                   # fade to black for the question card
        img = Image.blend(Image.new("RGB", img.size), img, max(0.0, min(1.0, (q0 - t) / 0.6)))
    return img


def question(img, t):
    q0, text = QUESTION
    if t < q0:
        return
    al = min(1.0, (t - q0) / 0.5)
    c = int(255 * al)
    d = ImageDraw.Draw(img)
    d.text((W // 2, H // 2), text, font=font(110), fill=(c, int(c * 0.2), int(c * 0.2)), anchor="mm", direction="rtl",
           language="fa", stroke_width=int(8 * al), stroke_fill=(0, 0, 0))


def main():
    test = [int(v) for v in sys.argv[sys.argv.index("--test") + 1].split(",")] if "--test" in sys.argv else None
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n = int(END * FPS)
    fisheye([v + 1 for v in test] if test else None)
    for i in (test or range(n)):
        t = i / FPS
        img = frame(i, t)
        titles(img, t)
        question(img, t)
        overlay(img, TITLE, t)
        img.save(os.path.join(TMP, f"n_{i:04d}.jpg"), quality=93)
        for a, b, who, text, _ in LINES:
            if a <= t <= b and t < QUESTION[0]:
                post1.caption(img, who, text)
        img.save(os.path.join(TMP, f"c_{i:04d}.jpg"), quality=93)
        if i % 200 == 0:
            print("post", i, "/", n, flush=True)
    if test:
        return
    fx = os.path.join(OUT, "s1c_fx.wav")
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "s1c70_captions.mp4"))           # silent + captions
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "s1c70_sfx_captions.mp4"), fx)   # effects + captions
    encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(OUT, "s1c70_sfx_clean.mp4"), fx)      # effects, no captions
    if "--voices" in sys.argv:                                                                   # once the user's voices are in
        mix = os.path.join(OUT, "s1c_mix.wav")
        encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "s1c70_final.mp4"), mix)
        encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(OUT, "s1c70_clean.mp4"), mix)
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
