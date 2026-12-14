"""Post for «کی پول رو برداشت؟» (captions.py): grade, Persian captions, brand on every frame, the end card (the four
suspects frozen in a 2x2 grid + the question, the answer never given); the intro card in front (the answer of the
previous film: آقای کاظمی); then the 4 s hook (caption-free) in front of everything.
    ../cast/... frames in frames/f_0001.png ...      python3 post.py [--still t1,t2]   (stills -> test/p_<t>.jpg)
    out/money_silent.mp4 / money_sfx.mp4 / money_final.mp4 (sound.py first for the final)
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
SUSPECTS = C.SUSPECTS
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
    fa(d, (W // 2, top + 2 * th + g + 210), C.QUESTION2, font(58), GOLD + (int(255 * u3),),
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


# ------------------------------------------------------------------ the intro card: the answer of the previous film
KAZ = os.path.join(HERE, "..", "necklace", "out", "necklace_silent.mp4")   # «کی گردنبند رو برداشت؟» (4 s hook first)
_intro = {}


def intro_assets():
    if not _intro:
        p = os.path.join(TMP, "kazemi_prev.png")
        if not os.path.exists(p):                     # Mr Kazemi in the previous film (his alibi line), no caption
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "29.8", "-i", KAZ, "-frames:v", "1", p], check=True)
        im = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
        _intro["photo"] = im.crop((60, 330, 1020, 1390))                     # 960 x 1060: face + body, no caption/logo
        bg = im.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.LANCZOS)
        _intro["bg"] = Image.blend(Image.new("RGB", (W, H), (10, 6, 8)), bg, 0.45)
    return _intro


def intro_img(t):
    A = intro_assets()
    img = A["bg"].copy()
    # the photo pops in with a small zoom
    u = spring(seg(t, 0.05, 0.6))
    sc = 0.62 + 0.08 * u + 0.02 * seg(t, 0.6, C.INTRO)
    ph = A["photo"].resize((int(960 * sc), int(1060 * sc)), Image.LANCZOS)
    if u > 0.01:
        x, y = (W - ph.width) // 2, 710 + int(60 * (1 - u))
        d = ImageDraw.Draw(img)
        d.rectangle((x - 12, y - 12, x + ph.width + 11, y + ph.height + 11), fill=GOLD)
        img.paste(ph, (x, y))
    ov = layer()
    d = ImageDraw.Draw(ov)
    a1 = int(255 * seg(t, 0.15, 0.5))
    fa(d, (W // 2, 430), "جواب ویدیوی قبلی:", font(70), GOLD + (a1,), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0, a1))
    a2 = seg(t, 2.2, 2.5)                                      # with the voice: «... آقای کاظمی بود!»
    if a2 > 0:
        s2 = 1.0 + 0.25 * (1 - spring(seg(t, 2.2, 2.7)))
        f2 = font(int(96 * s2))
        fa(d, (W // 2, 575), "آقای کاظمی بود بچه‌ها!", f2, (255, 255, 255, int(255 * a2)), anchor="mm", stroke_width=9,
           stroke_fill=(0, 0, 0, int(255 * a2)))
    a3 = seg(t, 4.3, 4.6)                                      # «اگه ندیدی، برو ببین»
    if a3 > 0:
        yb = 1660 + int(6 * math.sin(t * 9))
        fa(d, (W // 2, yb), C.INTRO2, font(78), (255, 225, 90, int(255 * a3)), anchor="mm", stroke_width=8,
           stroke_fill=(0, 0, 0, int(255 * a3)))
        ya = 1765 + int(14 * abs(math.sin(t * 6)))
        d.polygon([(W // 2 - 46, ya), (W // 2 + 46, ya), (W // 2, ya + 56)], fill=(255, 225, 90, int(255 * a3)),
                  outline=(0, 0, 0, int(255 * a3)), width=4)
    img = comp(img, ov)
    st = seg(t, 2.5, 2.75)                                     # a red «دزد!» stamp slams onto the photo
    if st > 0:
        sl = Image.new("RGBA", (520, 230), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sl)
        sd.rounded_rectangle((8, 8, 512, 222), radius=26, outline=(225, 30, 40, 235), width=14)
        fa(sd, (260, 112), "دزد!", font(140), (225, 30, 40, 235), anchor="mm")
        k = 1.0 + 1.3 * (1 - st)
        sl = sl.resize((int(520 * k), int(230 * k)), Image.LANCZOS).rotate(14, expand=True, resample=Image.BICUBIC)
        a = sl.split()[3].point(lambda v: int(v * st))
        sl.putalpha(a)
        img = img.convert("RGBA")
        img.alpha_composite(sl, (W // 2 - sl.width // 2 + 120, 1340 - sl.height // 2))
        img = img.convert("RGB")
    if t < 0.25:
        img = Image.blend(Image.new("RGB", (W, H)), img, t / 0.25)
    if t > C.INTRO - 0.2:                                      # a white flash into the film
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), (t - (C.INTRO - 0.2)) / 0.2)
    return brand.overlay(img, C.TITLE, t)


def intro_frame(i):
    out = os.path.join(TMP, f"i_{i:05d}.jpg")
    if not (os.path.exists(out) and os.path.getsize(out) > 1000):
        intro_img(i / FPS).save(out, quality=92)


def hook_frame(k):
    out = os.path.join(TMP, f"h_{k:05d}.jpg")
    if not (os.path.exists(out) and os.path.getsize(out) > 1000):
        global caption
        keep, caption = caption, (lambda img, t: None)        # the hook has no captions (the big title sits there)
        try:
            frame_img(int(round(C.HOOK * FPS)) + k).save(out, quality=92)
        finally:
            caption = keep


def concat(parts, out, audio):
    ins = sum([["-i", p] for p in parts], [])
    n = len(parts)
    fc = "".join(f"[{i}:v]" + (f"[{i}:a]" if audio else "") for i in range(n)) + f"concat=n={n}:v=1:a={1 if audio else 0}"
    fc += "[v][a]" if audio else "[v]"
    maps = ["-map", "[v]"] + (["-map", "[a]", "-c:a", "aac", "-b:a", "192k"] if audio else [])
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", fc] + maps +
                   ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    return out


def main():
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    from multiprocessing import Pool
    with Pool(os.cpu_count()) as pool:
        pool.map(frame, range(int(C.END * FPS)), chunksize=8)
        pool.map(intro_frame, range(int(C.INTRO * FPS)), chunksize=8)
        pool.map(hook_frame, range(int(4 * FPS) + 2), chunksize=8)
    versions = {"silent": (None, None), "sfx": ("money_sfx.wav", "money_intro_sfx.wav"),
                "final": ("money_mix.wav", "money_intro_mix.wav")}
    for k, (mix, imix) in versions.items():
        if mix and not os.path.exists(os.path.join(OUT, mix)):
            continue
        au = (lambda f: os.path.join(OUT, f)) if mix else (lambda f: None)
        body = encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(OUT, f"body_{k}.mp4"), au(mix) if mix else None)
        intro = encode(os.path.join(TMP, "i_%05d.jpg"), os.path.join(OUT, f"body_intro_{k}.mp4"), au(imix) if mix else None)
        full = concat([intro, body], os.path.join(OUT, f"body_full_{k}.mp4"), bool(mix))
        hsrc = os.path.join(OUT, f"body_hook_{k}.mp4")      # caption-free hook picture + the film's sound there
        a = ["-ss", str(C.HOOK), "-i", body, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-shortest"] if mix else []
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(TMP, "h_%05d.jpg")] + a +
                       ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", hsrc], check=True)
        brand.prepend_hook(full, 0.0, os.path.join(OUT, f"money_{k}.mp4"), C.TITLE, "پولم زیر گلدون نیست!", hook_src=hsrc)
        print("done", k)


if __name__ == "__main__":
    if "--still" in sys.argv:
        os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
        for tt in [float(v) for v in sys.argv[sys.argv.index("--still") + 1].split(",")]:
            (intro_img(-tt) if tt < 0 else frame_img(int(round(tt * FPS)))).save(os.path.join(HERE, "test", f"p_{tt:06.2f}.jpg"), quality=88)
    else:
        main()
