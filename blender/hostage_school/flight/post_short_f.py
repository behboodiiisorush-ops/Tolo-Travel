"""Vertical Short (1080x1920) of «پرواز بی‌بازگشت» (as ep3/post_short3.py): centred POV crop, blurred background,
to 2 min): the graded POV frame of post3 cropped to the middle (1200x1080 -> 1080x972) in the centre, the same frame
blurred and darkened behind it, the series heading above, Persian captions below, the call box, the question card,
branding (moving logo) on every frame.
    python3 post_short2.py [--test 100,900]  -> out/f_short.mp4 (voices + captions), out/f_short_clean.mp4"""
import os, shutil, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import post_f as post3  # noqa: E402
from post_f import LINES, END, FPS, QUESTION, TITLE, font, encode, fisheye, frame, titles, TMP, OUT  # noqa: E402
import post1  # noqa: E402
from brand import overlay  # noqa: E402
VW, VH = 1080, 1920
CW = 1200
PW, PH = VW, int(1080 * VW / CW)
PY = (VH - PH) // 2 - 40


def vertical(img):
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


def wrap(d, text, size, width):
    lines, cur = [], ""
    for w in text.split():
        s = (cur + " " + w).strip()
        if d.textlength(s, font=font(size), direction="rtl", language="fa") > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = s
    return lines + [cur]


def heading(img, t):
    if t < QUESTION[0]:
        ImageDraw.Draw(img).text((VW // 2, PY - 90), "مدرسه‌ی گروگان‌ها — ویژه", font=font(58), fill=(255, 205, 205),
                                 anchor="mm", direction="rtl", language="fa", stroke_width=5, stroke_fill=(0, 0, 0))


def question(img, t):
    q0, text = QUESTION
    if t < q0:
        return
    al = min(1.0, (t - q0) / 0.5)
    c = int(255 * al)
    d = ImageDraw.Draw(img)
    ls = wrap(d, text, 92, VW - 140)
    for k, ln in enumerate(ls):
        d.text((VW // 2, VH // 2 + (k - (len(ls) - 1) / 2) * 120), ln, font=font(92), fill=(c, int(c * 0.2), int(c * 0.2)),
               anchor="mm", direction="rtl", language="fa", stroke_width=int(7 * al), stroke_fill=(0, 0, 0))


def caption(img, who, text):
    d = ImageDraw.Draw(img)
    y = PY + PH + 90
    d.text((VW // 2, y), post1.NAMES[who], font=font(44), fill=post1.COL[who], anchor="mm", direction="rtl",
           language="fa", stroke_width=5, stroke_fill=(0, 0, 0))
    for k, ln in enumerate(wrap(d, text, 62, VW - 120)):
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
        titles(img, t)
        v = vertical(img)
        heading(v, t)
        question(v, t)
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
    mix = os.path.join(OUT, "f_mix.wav")
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "f_short.mp4"), mix)
    encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(OUT, "f_short_clean.mp4"), mix)
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
