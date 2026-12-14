"""Post for «کی گردنبند رو برداشت؟» (captions.py): grade, Persian captions, brand on every frame, the end card (the four
suspects frozen in a 2x2 grid + the question, the answer never given); then the 4 s hook.
    ../cast/... frames in frames/f_0001.png ...      python3 post.py [--still t1,t2]   (stills -> test/p_<t>.jpg)
    out/necklace_silent.mp4 / out/necklace_final.mp4 (sound.py first for the final)
"""
import json, math, os, random, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import captions as C  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
import brand  # noqa: E402
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
SRC, TMP, OUT = os.path.join(HERE, "frames"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COL = {"me": (150, 200, 255), "mahsa": (255, 150, 200), "kian": (255, 120, 110), "mom": (255, 205, 120),
       "arin": (255, 225, 100), "kazemi": (215, 175, 130)}
GOLD = (236, 196, 110)
RED = (215, 30, 40)
_fc = {}


def font(s):
    if s not in _fc:
        _fc[s] = ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]


def fa(d, xy, text, f, fill, **kw):
    d.text(xy, text, font=f, fill=fill, direction="rtl", language="fa", **kw)


def fdig(s):
    return "".join("۰۱۲۳۴۵۶۷۸۹"[int(c)] if c.isdigit() else c for c in str(s))


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def spring(u):
    """0..1 -> overshooting ease (banner slide-in)"""
    u = max(0.0, min(1.0, u))
    return 1 - math.exp(-6 * u) * math.cos(9 * u)


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f, direction="rtl", language="fa") > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


def typed(text, u):
    n = int(len(text) * max(0.0, min(1.0, u)))
    return text[:n]


# ------------------------------------------------------------------ grade + vignette (no fisheye: a normal camera)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r2 = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (W / 2)) ** 2
VIG = (1.0 - 0.3 * np.clip(r2 / 1.9, 0, 1) ** 1.4)[..., None]


def grade(img, t):
    a = np.asarray(img, dtype=np.float32)
    lum = a.mean(axis=2, keepdims=True) / 255
    a = a * (0.94 + 0.06 * lum) + (1 - lum) * np.array([3, 3, 9])
    return Image.fromarray(np.clip(a * VIG, 0, 255).astype(np.uint8))


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def comp(img, ov):
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def src_frame(f):
    k = f
    while k > 1 and not os.path.exists(os.path.join(SRC, f"f_{k:04d}.png")):
        k -= 1
    return Image.open(os.path.join(SRC, f"f_{k:04d}.png")).convert("RGB")


def caption(img, t):
    d = ImageDraw.Draw(img)
    for a, b, who, text in C.LINES:
        if not (a <= t <= b):
            continue
        f, fs = font(66), font(40)
        lines = wrap(d, text, f, W - 170)
        y = 1560 - 42 * (len(lines) - 1)
        fa(d, (W // 2, y - 80), C.NAMES[who], fs, COL[who], anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        for k, ln in enumerate(lines):
            fa(d, (W // 2, y + k * 84), ln, f, (255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))


# the end card: the four suspects, each frozen on their own line (film times), 2x2
SUSPECTS = [("arin", 16.2), ("mahsa", 19.0), ("kian", 22.6), ("kazemi", 25.8)]
_tiles = {}


def tile(who, t, tw, th):
    if who not in _tiles:
        im = grade(src_frame(int(round(t * FPS)) + 1).resize((W, H), Image.LANCZOS), t)
        s = max(tw / W, th / (H * 0.62))                 # crop the upper part (faces), fill the tile
        im = im.resize((int(W * s), int(H * s)), Image.LANCZOS)
        x0 = (im.width - tw) // 2
        y0 = int(im.height * 0.2)
        y0 = max(0, min(im.height - th, y0))
        _tiles[who] = im.crop((x0, y0, x0 + tw, y0 + th))
    return _tiles[who]


def question_card(t, last):
    """t: seconds since the card began. last: the last film picture (the card grows out of it)"""
    img = Image.new("RGB", (W, H), (8, 6, 8))
    g, top, tw, th = 14, 330, (W - 3 * 14) // 2, 560
    for k, (who, ft) in enumerate(SUSPECTS):
        u = seg(t, 0.15 * k, 0.15 * k + 0.45)
        if u <= 0:
            continue
        x, y = g + (k % 2) * (tw + g), top + (k // 2) * (th + g)
        tl = tile(who, ft, tw, th)
        if u < 1:
            tl = Image.blend(Image.new("RGB", tl.size), tl, u)
        img.paste(tl, (x, y))
        d = ImageDraw.Draw(img)
        d.rectangle((x, y, x + tw - 1, y + th - 1), outline=(230, 190, 90), width=4)
        fa(d, (x + tw // 2, y + th - 50), C.NAMES[who], font(52), COL[who], anchor="mm", stroke_width=7,
           stroke_fill=(0, 0, 0))
        fa(d, (x + 46, y + 44), "?", font(60), (230, 40, 50), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    ov = layer()
    d = ImageDraw.Draw(ov)
    u1, u2, u3 = seg(t, 0.7, 1.3), seg(t, 1.3, 1.9), seg(t, 2.2, 2.8)
    fa(d, (W // 2, 250), C.QUESTION, font(84), (255, 255, 255, int(255 * u1)), anchor="mm", stroke_width=8,
       stroke_fill=(0, 0, 0, int(255 * u1)))
    fa(d, (W // 2, top + 2 * th + g + 110), "جوابت رو کامنت کن", font(70), (230, 40, 50, int(255 * u2)), anchor="mm",
       stroke_width=7, stroke_fill=(0, 0, 0, int(255 * u2)))
    fa(d, (W // 2, top + 2 * th + g + 210), "جواب تو تاریکیه... دوباره ببین", font(48), GOLD + (int(255 * u3),),
       anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0, int(255 * u3)))
    img = comp(img, ov)
    if t < 0.35 and last is not None:                         # a hard white flash from the last picture into the card
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 1 - t / 0.35)
    return img


def frame_img(i):
    t = i / FPS
    n_film = int(round(C.FILM_END * FPS)) + 1
    if i < n_film:
        img = grade(src_frame(i + 1).resize((W, H), Image.LANCZOS), t)
        fade = min(1.0, (C.FILM_END - t) / 0.3)
        if fade < 1:
            img = Image.blend(Image.new("RGB", img.size, (255, 255, 255)), img, max(0.0, fade))
        caption(img, t)
    else:
        img = question_card(t - C.FILM_END, True)
    return brand.overlay(img, C.TITLE, t)


def frame(i):
    out = os.path.join(TMP, f"c_{i:05d}.jpg")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return
    img = frame_img(i)
    img.save(out + ".tmp.jpg", quality=92)
    os.replace(out + ".tmp.jpg", out)


def encode(pattern, out, audio=None):
    a = ["-i", audio, "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-shortest"] if audio else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern] + a + ["-c:v", "libx264",
                    "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    print(out)
    return out


def main():
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    from multiprocessing import Pool
    with Pool(os.cpu_count()) as pool:
        pool.map(frame, range(int(C.END * FPS)), chunksize=8)
    body = {"silent": encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(OUT, "body_silent.mp4"))}
    for k, mix in (("final", "necklace_mix.wav"), ("sfx", "necklace_sfx.wav")):
        if os.path.exists(os.path.join(OUT, mix)):
            body[k] = encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(OUT, f"body_{k}.mp4"), os.path.join(OUT, mix))
    for k, v in body.items():
        brand.prepend_hook(v, C.HOOK, os.path.join(OUT, f"necklace_{k}.mp4"), C.TITLE, "گردنبندم کو؟!")


if __name__ == "__main__":
    if "--still" in sys.argv:
        os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
        for tt in [float(v) for v in sys.argv[sys.argv.index("--still") + 1].split(",")]:
            frame_img(int(round(tt * FPS))).save(os.path.join(HERE, "test", f"p_{tt:06.2f}.jpg"), quality=88)
    else:
        main()
