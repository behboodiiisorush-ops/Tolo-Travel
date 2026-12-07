"""Vertical Short (1080x1920) of scene 1 (70 s POV, the user's voices): the graded POV frame of post1c, cropped to
the middle (1200x1080 -> 1080x972) in the centre of the screen, the same frame blurred and darkened behind it,
the series title above, Persian captions below the picture, the question card, branding (moving logo) on every frame.
    python3 post_short.py [--test 100,900]  -> out/s1c70_short.mp4 (voices + captions), out/s1c70_short_clean.mp4
"""
import os, shutil, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import post1c  # noqa: E402
from post1c import LINES, END, FPS, QUESTION, TITLE, font, encode, fisheye, frame, TMP, OUT  # noqa: E402
import post1  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
from brand import overlay  # noqa: E402
VW, VH = 1080, 1920
CW = 1200                                   # crop width from the 1920x1080 frame
PW, PH = VW, int(1080 * VW / CW)            # picture size on the short: 1080 x 972
PY = (VH - PH) // 2 - 40                    # picture top


def vertical(img, t):
    x0 = (img.width - CW) // 2
    pic = img.crop((x0, 0, x0 + CW, 1080)).resize((PW, PH), Image.LANCZOS)
    bg = img.resize((int(img.width * VH / img.height), VH), Image.BILINEAR)
    bx = (bg.width - VW) // 2
    bg = bg.crop((bx, 0, bx + VW, VH)).filter(ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    bg.paste(pic, (0, PY))
    d = ImageDraw.Draw(bg)
    d.rectangle((0, PY - 3, VW, PY), fill=(0, 0, 0))
    d.rectangle((0, PY + PH, VW, PY + PH + 3), fill=(0, 0, 0))
    return bg


def heading(img, t):
    d = ImageDraw.Draw(img)
    if t < QUESTION[0]:
        d.text((VW // 2, PY - 90), "قسمت ۱ — از نگاه آرین", font=font(58), fill=(255, 205, 205), anchor="mm",
               direction="rtl", language="fa", stroke_width=5, stroke_fill=(0, 0, 0))
    if 0.2 <= t < 2.9:
        al = min(1.0, (t - 0.2) / 0.3, (2.9 - t) / 0.2)
        c = int(255 * al)
        d.text((VW - 40, PY + 50), "۹:۴۱ صبح", font=font(50), fill=(c, c, c), anchor="rm", direction="rtl",
               language="fa", stroke_width=int(5 * al), stroke_fill=(0, 0, 0))


def caption(img, who, text):
    d = ImageDraw.Draw(img)
    y = PY + PH + 90
    d.text((VW // 2, y), post1.NAMES[who], font=font(44), fill=post1.COL[who], anchor="mm", direction="rtl",
           language="fa", stroke_width=5, stroke_fill=(0, 0, 0))
    words, lines, cur = text.split(), [], ""
    for w in words:                                   # wrap to the short's width
        s = (cur + " " + w).strip()
        if d.textlength(s, font=font(62), direction="rtl", language="fa") > VW - 120 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = s
    lines.append(cur)
    for k, ln in enumerate(lines):
        d.text((VW // 2, y + 85 + 82 * k), ln, font=font(62), fill=(255, 255, 255), anchor="mm", direction="rtl",
               language="fa", stroke_width=7, stroke_fill=(0, 0, 0))


def main():
    test = [int(v) for v in sys.argv[sys.argv.index("--test") + 1].split(",")] if "--test" in sys.argv else None
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    n = int(END * FPS)
    fisheye([v + 1 for v in test] if test else None)
    for i in (test or range(n)):
        t = i / FPS
        img = frame(i, t)
        post1c.question(img, t)
        v = vertical(img, t)
        heading(v, t)
        overlay(v, TITLE, t)
        v.save(os.path.join(TMP, f"n_{i:04d}.jpg"), quality=93)
        for a, b, who, text, _ in LINES:
            if a <= t <= b and t < QUESTION[0]:
                caption(v, who, text)
        v.save(os.path.join(TMP, f"c_{i:04d}.jpg"), quality=93)
        if i % 200 == 0:
            print("short", i, "/", n, flush=True)
    if test:
        return
    mix = os.path.join(OUT, "s1c_mix.wav")
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "s1c70_short.mp4"), mix)
    encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(OUT, "s1c70_short_clean.mp4"), mix)
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
