"""Post for «پرواز بی‌بازگشت ۲ — جزیره» (as ../flight/post_f.py): POV fisheye, grade, the film title over the climb, a white flash and
black at the impact, Persian captions, the question card, branding (moving logo) on every frame.
    python3 post_f.py [--test 100,900]
    out/f_final.mp4 (voices+effects, captions)  out/f_clean.mp4 (no captions)  out/f_captions.mp4 (silent)
    out/f_sfx_captions.mp4 (effects only + captions)"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(ROOT, "ep1"))
sys.path.insert(2, os.path.join(ROOT, "flight"))
from lines_f2 import LINES, NAMES, END, FPS, QUESTION  # noqa: E402
import beats2 as B  # noqa: E402
import post1  # noqa: E402
from post1 import W, H, font, grade, encode  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "..", "brand"))
from brand import overlay  # noqa: E402
TITLE = "پرواز بی‌بازگشت"
SRC, TMP, OUT = os.path.join(HERE, "frames"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
post1.NAMES.update(NAMES)
post1.COL.update(captain=(170, 210, 255), attendant=(255, 190, 220), kaveh=(255, 200, 120), bardia=(255, 110, 100),
                 s4=(170, 255, 170), radio=(255, 120, 120))
TITLE_AT = (B.CUT1 + 0.8, B.CUT1 + 5.0)


def titles(img, t):
    a, b = TITLE_AT
    if a <= t < b:
        al = min(1.0, (t - a) / 0.5, (b - t) / 0.5)
        c = int(255 * al)
        d = ImageDraw.Draw(img)
        d.text((W // 2, H - 380), TITLE, font=font(104), fill=(c, c, c), anchor="mm", direction="rtl", language="fa",
               stroke_width=int(8 * al), stroke_fill=(0, 0, 0))
        d.text((W // 2, H - 280), "قسمت ۲ — جزیره", font=font(54), fill=(c, int(c * 0.9), int(c * 0.6)), anchor="mm",
               direction="rtl", language="fa", stroke_width=int(6 * al), stroke_fill=(0, 0, 0))


MAXW = W - 140


def chunks(text):
    """Split a long line into pieces that fit one caption row (at sentence breaks, else at words)."""
    f = font(60)
    fits = lambda s: ImageDraw.Draw(Image.new("RGB", (8, 8))).textlength(s, font=f, direction="rtl", language="fa") <= MAXW
    out = []
    for part in [p.strip() for p in text.replace("... ", "...|").replace(". ", ".|").replace("! ", "!|").replace("؟ ", "؟|").split("|")]:
        if not part:
            continue
        if out and fits(out[-1] + " " + part) and len(out[-1]) < 30:
            out[-1] += " " + part
            continue
        cur = ""
        for w in part.split():
            if cur and not fits(cur + " " + w):
                out.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        out.append(cur)
    return out


def caption(img, who, text, a, b, t):
    """Show the piece of a long line that is being spoken now (time shared by character count)."""
    cs = chunks(text)
    tot = sum(len(c) for c in cs)
    x, k = (t - a) / max(0.01, b - a) * tot, 0
    for k, c in enumerate(cs):
        x -= len(c)
        if x < 0:
            break
    post1.caption(img, who, cs[k])


def fisheye(frames=None):
    vf = f"scale=2286:1286:flags=lanczos,lenscorrection=k1=0.15:k2=0.03:i=bilinear,crop={W}:{H}"
    if frames is None:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(SRC, "f_%04d.png"), "-vf", vf,
                        os.path.join(TMP, "u_%04d.png")], check=True)
    else:
        for f in frames:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(SRC, f"f_{f:04d}.png"), "-vf", vf,
                            os.path.join(TMP, f"u_{f:04d}.png")], check=True)


def frame(i, t, path=None):
    """grade; the dazed opening (black, then a blurred picture that clears, two slow blinks); a blink at every cut;
    black from T_BLACK (the question card comes after)."""
    if t >= B.T_BLACK or t < 1.2:
        return Image.new("RGB", (W, H))
    img = grade(Image.open(path or os.path.join(TMP, f"u_{i + 1:04d}.png")).convert("RGB"))
    if t < 7.0:                                                        # the eyes open after the crash
        r = 14.0 * (1 - seg(t, 1.2, 7.0)) ** 1.5
        if r > 0.3:
            img = img.filter(ImageFilter.GaussianBlur(r))
        img = Image.blend(Image.new("RGB", img.size), img, seg(t, 1.2, 2.6))
    lid = 0.0
    for t0, dur in ((3.4, 0.5), (5.6, 0.4)) + tuple((c - 0.25, 0.6) for c in B.CUTS) + ((B.T_BLACK - 0.3, 0.3),):
        u = (t - t0) / dur
        if 0 <= u <= 1:
            lid = max(lid, 1 - abs(2 * u - 1) ** 1.5)
    if lid > 0:
        h = int(lid * H / 2)
        d = ImageDraw.Draw(img)
        d.rectangle((0, 0, W, h), fill=(0, 0, 0))
        d.rectangle((0, H - h, W, H), fill=(0, 0, 0))
    return img


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def question(img, t):
    q0, text = QUESTION
    if t < q0:
        return
    al = min(1.0, (t - q0) / 0.5)
    c = int(255 * al)
    ImageDraw.Draw(img).text((W // 2, H // 2), text, font=font(110), fill=(c, int(c * 0.2), int(c * 0.2)), anchor="mm",
                             direction="rtl", language="fa", stroke_width=int(8 * al), stroke_fill=(0, 0, 0))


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
                caption(img, who, text, a, b, t)
        img.save(os.path.join(TMP, f"c_{i:04d}.jpg"), quality=93)
        if i % 300 == 0:
            print("post", i, "/", n, flush=True)
    if test:
        return
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "f2_captions.mp4"))
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "f2_sfx_captions.mp4"), os.path.join(OUT, "f2_fx.wav"))
    mix = os.path.join(OUT, "f2_mix.wav")
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "f2_final.mp4"), mix)
    encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(OUT, "f2_clean.mp4"), mix)
    if "--keep" not in sys.argv:
        shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
