"""Post for «پرواز بی‌بازگشت» (as ep3/post3.py): POV fisheye, grade, the film title over the climb, a white flash and
black at the impact, Persian captions, the question card, branding (moving logo) on every frame.
    python3 post_f.py [--test 100,900]
    out/f_final.mp4 (voices+effects, captions)  out/f_clean.mp4 (no captions)  out/f_captions.mp4 (silent)
    out/f_sfx_captions.mp4 (effects only + captions)"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(ROOT, "ep1"))
from lines_f import LINES, NAMES, END, FPS, QUESTION  # noqa: E402
import beats as B  # noqa: E402
import post1  # noqa: E402
from post1 import W, H, font, grade, encode  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "..", "brand"))
from brand import overlay  # noqa: E402
TITLE = "پرواز بی‌بازگشت"
SRC, TMP, OUT = os.path.join(HERE, "frames"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
post1.NAMES.update(NAMES)
post1.COL.update(captain=(170, 210, 255), attendant=(255, 190, 220), kaveh=(255, 200, 120), bardia=(255, 110, 100),
                 s4=(170, 255, 170))
TITLE_AT = (10.2, 14.6)


def titles(img, t):
    a, b = TITLE_AT
    if a <= t < b:
        al = min(1.0, (t - a) / 0.5, (b - t) / 0.5)
        c = int(255 * al)
        d = ImageDraw.Draw(img)
        d.text((W // 2, H - 330), TITLE, font=font(104), fill=(c, c, c), anchor="mm", direction="rtl", language="fa",
               stroke_width=int(8 * al), stroke_fill=(0, 0, 0))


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
    if t >= B.T_IMPACT:
        img = Image.new("RGB", (W, H))
    else:
        img = grade(Image.open(path or os.path.join(TMP, f"u_{i + 1:04d}.png")).convert("RGB"))
    u = t - B.T_IMPACT
    if -0.35 <= u < 0.0:                                                 # the impact: a white flash, then black
        img = Image.blend(img, Image.new("RGB", img.size, (255, 255, 255)), (u + 0.35) / 0.35)
    for t0 in (B.T_PUNCH, B.T_TACKLE):                                   # hits: a short red pulse
        v = t - t0
        if 0 <= v < 0.3:
            img = Image.blend(img, Image.new("RGB", img.size, (160, 0, 0)), 0.22 * (1 - v / 0.3))
    return img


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
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "f_captions.mp4"))
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "f_sfx_captions.mp4"), os.path.join(OUT, "f_fx.wav"))
    mix = os.path.join(OUT, "f_mix.wav")
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "f_final.mp4"), mix)
    encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(OUT, "f_clean.mp4"), mix)
    if "--keep" not in sys.argv:
        shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
