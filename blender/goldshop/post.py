"""Post for «کی انگشتر رو برداشت؟» (captions.py).
Timeline of the delivered video: 4 s hook | intro card (answer of «سکه‌های عروس»: viewers' comments «آرین!» + a red
«درسته!» stamp) | the film (free 3D camera, Persian captions) | end card (six suspects, the answer is never given).
Brand (logo + title) and the AGETOBUDI STUDIO signature on every frame.
    frames/main/f_XXXX.png   (render_range.py)
    python3 post.py [--still t1,t2]     (t = time in the intro+body timeline; stills -> test/p_<t>.jpg)
    -> out/gold_final.mp4 (the user's voices), out/gold_sfx.mp4 (effects only), out/gold_silent.mp4
"""
import math, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import captions as C  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
import brand  # noqa: E402
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
SRC, TMP, OUT = os.environ.get("POST_SRC", os.path.join(HERE, "frames")), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COL = {"rezaei": (210, 215, 225), "mom": (255, 140, 130), "mahsa": (255, 160, 205), "arin": (255, 225, 100),
       "kazemi": (230, 175, 120), "courier": (255, 165, 70), "lady": (140, 225, 170)}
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


def fr(t):
    return int(round(t * FPS)) + 1


# ------------------------------------------------------------------ grade + vignette (a normal camera, no fisheye)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r2 = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (W / 2)) ** 2
VIG = (1.0 - 0.28 * np.clip(r2 / 1.9, 0, 1) ** 1.4)[..., None]


def grade(img):
    """jewellery-shop grade: crisp white light, gold highlights a touch warmer, shadows slightly teal"""
    a = np.asarray(img, dtype=np.float32)
    lum = a.mean(axis=2, keepdims=True) / 255
    a = a * (0.96 + 0.08 * lum) + lum * np.array([5, 2, -5]) + (1 - lum) * np.array([-1, 3, 5])
    return Image.fromarray(np.clip(a * VIG, 0, 255).astype(np.uint8))


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def comp(img, ov):
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def src_frame(cam, f):
    d = os.path.join(SRC, cam)
    k = f
    while k > 1 and not os.path.exists(os.path.join(d, f"f_{k:04d}.png")):
        k -= 1
    if not os.path.exists(os.path.join(d, f"f_{k:04d}.png")):        # (still tests before all frames exist)
        k = f
        while not os.path.exists(os.path.join(d, f"f_{k:04d}.png")):
            k += 1
    return Image.open(os.path.join(d, f"f_{k:04d}.png")).convert("RGB")


def film_pic(t):
    return grade(src_frame("main", fr(t)).resize((W, H), Image.LANCZOS))


def caption(img, t):
    d = ImageDraw.Draw(img)
    for a, b, who, text in C.LINES:
        if not (a <= t <= b):
            continue
        f, fs = font(64), font(40)
        lines = wrap(d, text, f, W - 170)
        y = 1540 - 42 * (len(lines) - 1)
        fa(d, (W // 2, y - 80), C.NAMES[who], fs, COL[who], anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        for k, ln in enumerate(lines):
            fa(d, (W // 2, y + k * 82), ln, f, (255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))


_bg = {}


# ------------------------------------------------------------------ the intro card: the viewers were right (Arin)
def comment_box(name, text, w):
    h = 128
    bx = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(bx)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=(32, 32, 36, 235), outline=(70, 70, 78, 255), width=2)
    hue = (sum(map(ord, name)) * 47) % 360
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(hue / 360, 0.55, 0.85)
    d.ellipse((w - 108, 24, w - 28, 104), fill=(int(r * 255), int(g * 255), int(b * 255), 255))
    fa(d, (w - 68, 64), name[0], font(44), (255, 255, 255), anchor="mm")
    fa(d, (w - 130, 40), name, font(30), (170, 170, 180), anchor="rm")
    fa(d, (w - 130, 86), text, font(46), (255, 255, 255), anchor="rm")
    return bx


def arin_pic():
    if "arin" not in _bg:
        im = film_pic(63.0)                                   # Arin's face in this film (the «من نبودم» close shot)
        s = 620
        _bg["arin"] = im.crop((320, 590, 840, 1110)).resize((s, s), Image.LANCZOS)
    return _bg["arin"]


def intro_frame(t):
    img = Image.new("RGB", (W, H), (14, 13, 18))
    ov = layer()
    d = ImageDraw.Draw(ov)
    u1 = seg(t, 0.1, 0.5)
    fa(d, (W // 2, 270), C.INTRO1, font(72), GOLD + (int(255 * u1),), anchor="mm", stroke_width=8,
       stroke_fill=(0, 0, 0, int(255 * u1)))
    img = comp(img, ov)
    # the comments pop in one after another (they fade back when Arin's photo comes)
    fade = 1 - 0.65 * seg(t, 3.2, 3.6)
    for k, (name, text) in enumerate(C.COMMENTS):
        tk = 0.55 + 0.42 * k
        if t < tk:
            continue
        s = seg(t, tk, tk + 0.18)
        bx = comment_box(name, text, 860)
        sc_ = 0.85 + 0.15 * s
        bx = bx.resize((int(bx.width * sc_), int(bx.height * sc_)), Image.LANCZOS)
        a = bx.getchannel("A").point(lambda v: int(v * s * fade))
        bx.putalpha(a)
        x = (W - bx.width) // 2 + (36 if k % 2 else -36)
        img.paste(bx, (x, 400 + k * 150), bx)
    if t >= 3.2:                                              # Arin's photo, then the red stamp «درسته!»
        s = seg(t, 3.2, 3.55)
        pic = arin_pic()
        m = Image.new("L", pic.size, 0)
        ImageDraw.Draw(m).ellipse((0, 0, pic.width - 1, pic.height - 1), fill=int(255 * s))
        z = 0.8 + 0.2 * s
        p2 = pic.resize((int(pic.width * z), int(pic.height * z)), Image.LANCZOS)
        m2 = m.resize(p2.size)
        cx, cy = W // 2, 930
        img.paste(p2, (cx - p2.width // 2, cy - p2.height // 2), m2)
        d = ImageDraw.Draw(img)
        if s >= 1:
            d.ellipse((cx - p2.width // 2, cy - p2.height // 2, cx + p2.width // 2, cy + p2.height // 2),
                      outline=GOLD, width=10)
    if t >= 3.55:
        s = seg(t, 3.55, 3.75)
        st = Image.new("RGBA", (820, 240), (0, 0, 0, 0))
        sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((10, 10, 810, 230), 30, outline=RED + (255,), width=16)
        fa(sd, (370, 122), C.INTRO2, font(92), RED + (255,), anchor="mm")
        sd.line([(706, 122), (734, 154), (778, 82)], fill=RED + (255,), width=16)       # a drawn check mark
        scl = 1.8 - 0.8 * s
        st = st.resize((int(820 * scl), int(240 * scl)), Image.LANCZOS).rotate(-9, resample=Image.BICUBIC, expand=True)
        st.putalpha(st.getchannel("A").point(lambda v: int(v * min(1.0, s * 1.5))))
        img.paste(st, (W // 2 - st.width // 2, 1345 - st.height // 2), st)
        if 3.75 <= t < 3.9:
            img = img.transform(img.size, Image.AFFINE, (1, 0, 6 * math.sin(t * 90), 0, 1, 0))
    ov = layer()
    d = ImageDraw.Draw(ov)
    u3 = seg(t, 4.9, 5.3)
    fa(d, (W // 2, 1600), C.INTRO3, font(70), (255, 255, 255, int(255 * u3)), anchor="mm", stroke_width=8,
       stroke_fill=(0, 0, 0, int(255 * u3)))
    return comp(img, ov)


# ------------------------------------------------------------------ the end card: six suspects, no answer
SUSPECTS = [("arin", 63.0), ("kazemi", 66.0), ("mom", 7.5), ("mahsa", 70.0), ("lady", 35.5), ("courier", 51.5)]
_tiles = {}


def tile(who, t, tw, th):
    if who not in _tiles:
        im = film_pic(t)
        if who == "arin":                                     # his close shot is wider: zoom onto the face
            im = im.crop((200, 300, 960, 1652)).resize((W, H), Image.LANCZOS)
        s = max(tw / W, th / (H * 0.42))
        im = im.resize((int(W * s), int(H * s)), Image.LANCZOS)
        x0 = (im.width - tw) // 2
        y0 = max(0, min(im.height - th, int(im.height * 0.2)))
        _tiles[who] = im.crop((x0, y0, x0 + tw, y0 + th))
    return _tiles[who]


def question_card(t):
    img = Image.new("RGB", (W, H), (14, 8, 10))
    g, top, tw, th = 14, 330, (W - 3 * 14) // 2, 400
    for k, (who, ft) in enumerate(SUSPECTS):
        u = seg(t, 0.12 * k, 0.12 * k + 0.4)
        if u <= 0:
            continue
        x, y = g + (k % 2) * (tw + g), top + (k // 2) * (th + g)
        tl = tile(who, ft, tw, th)
        if u < 1:
            tl = Image.blend(Image.new("RGB", tl.size), tl, u)
        img.paste(tl, (x, y))
        d = ImageDraw.Draw(img)
        d.rectangle((x, y, x + tw - 1, y + th - 1), outline=GOLD, width=4)
        fa(d, (x + tw // 2, y + th - 50), C.NAMES[who], font(52), COL[who], anchor="mm", stroke_width=7,
           stroke_fill=(0, 0, 0))
        fa(d, (x + 46, y + 44), "؟", font(64), (230, 40, 50), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    ov = layer()
    d = ImageDraw.Draw(ov)
    u1, u2, u3 = seg(t, 0.7, 1.3), seg(t, 1.3, 1.9), seg(t, 2.2, 2.8)
    fa(d, (W // 2, 250), C.QUESTION, font(84), (255, 255, 255, int(255 * u1)), anchor="mm", stroke_width=8,
       stroke_fill=(0, 0, 0, int(255 * u1)))
    fa(d, (W // 2, top + 3 * th + 2 * g + 95), "جوابت رو کامنت کن", font(70), (230, 40, 50, int(255 * u2)),
       anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0, int(255 * u2)))
    fa(d, (W // 2, top + 3 * th + 2 * g + 190), C.QUESTION2, font(58), GOLD + (int(255 * u3),), anchor="mm",
       stroke_width=5, stroke_fill=(0, 0, 0, int(255 * u3)))
    img = comp(img, ov)
    if t < 0.35:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 1 - t / 0.35)
    return img


# ------------------------------------------------------------------ one frame of the intro+body timeline
NO_CAPTIONS = False


def frame_img(i):
    T = i / FPS
    if T < C.INTRO:
        img = intro_frame(T)
    else:
        t = T - C.INTRO
        if t >= C.FILM_END:
            img = question_card(t - C.FILM_END)
        else:
            img = film_pic(t)
            if t < 0.3:                                   # from the intro card into the hall
                img = Image.blend(Image.new("RGB", img.size), img, t / 0.3)
            fade = min(1.0, (C.FILM_END - t) / 0.3)
            if fade < 1:
                img = Image.blend(Image.new("RGB", img.size, (255, 255, 255)), img, max(0.0, fade))
            if not NO_CAPTIONS:
                caption(img, t)
    brand.overlay(img, C.TITLE, T)
    brand.signature(img)
    return img


N_ALL = int(round((C.INTRO + C.END) * FPS))


def frame(i):
    out = os.path.join(TMP, f"c_{i:05d}.jpg")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return
    img = frame_img(i)
    img.save(out + ".tmp.jpg", quality=92)
    os.replace(out + ".tmp.jpg", out)


I_HOOK = int(round((C.INTRO + C.HOOK) * FPS))


def hook_frame(k):
    global NO_CAPTIONS
    NO_CAPTIONS = True
    out = os.path.join(TMP, "hook", f"h_{k:04d}.jpg")
    if not os.path.exists(out):
        frame_img(I_HOOK + k).save(out, quality=92)


def encode(pattern, out, audio=None, start=None):
    a = ["-i", audio, "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-shortest"] if audio else []
    s = ["-start_number", str(start)] if start is not None else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS)] + s + ["-i", pattern] + a +
                   ["-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    print(out)
    return out


def main():
    os.makedirs(os.path.join(TMP, "hook"), exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    from multiprocessing import Pool
    with Pool(os.cpu_count()) as pool:
        pool.map(frame, range(N_ALL), chunksize=8)
        pool.map(hook_frame, range(int(4 * FPS) + 2), chunksize=4)
    for k, intro, body in (("final", "gold_intro_mix.wav", "gold_mix.wav"),
                           ("sfx", "gold_intro_sfx.wav", "gold_sfx.wav")):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(OUT, intro), "-i", os.path.join(OUT, body),
                        "-filter_complex", "[0:a][1:a]concat=n=2:v=0:a=1[a]", "-map", "[a]",
                        os.path.join(TMP, f"all_{k}.wav")], check=True)
    vids = {"silent": encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(TMP, "body_silent.mp4"))}
    for k in ("final", "sfx"):
        vids[k] = encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(TMP, f"body_{k}.mp4"),
                         os.path.join(TMP, f"all_{k}.wav"))
    t0 = I_HOOK / FPS
    for k, v in vids.items():
        src = os.path.join(TMP, f"hooksrc_{k}.mp4")
        a = ["-ss", str(t0), "-i", v, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-shortest"] if k != "silent" else []
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i",
                        os.path.join(TMP, "hook", "h_%04d.jpg")] + a +
                       ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", src], check=True)
        brand.prepend_hook(v, 0.0, os.path.join(OUT, f"gold_{k}.mp4"), C.TITLE, "یکیش نیست!",
                           hook_src=src)
        print("done", k)


if __name__ == "__main__":
    if "--still" in sys.argv:
        os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
        for tt in [float(v) for v in sys.argv[sys.argv.index("--still") + 1].split(",")]:
            frame_img(int(round(tt * FPS))).save(os.path.join(HERE, "test", f"p_{tt:06.2f}.jpg"), quality=88)
    else:
        main()
