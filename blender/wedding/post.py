"""Post for «سکه‌های عروس» (captions.py).
Timeline of the delivered video: 4 s hook | intro card (answer of «گردنبند»: Mr Kazemi in prison stripes + «دزد!»)
| the film (POV, Persian captions; 42.8–54.8 = the three phone clips full screen) | end card (four suspects, the
answer is never given). Brand (logo + title) and the AGETOBUDI STUDIO signature on every frame.
    frames/main/f_XXXX.png, frames/{arin,mahsa,kian}/f_XXXX.png   (render_range.py)
    python3 post.py [--still t1,t2]     (t = time in the intro+body timeline; stills -> test/p_<t>.jpg)
    -> out/wedding_final.mp4 (the user's voices), out/wedding_sfx.mp4 (effects only), out/wedding_silent.mp4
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
COL = {"me": (150, 200, 255), "bride": (255, 240, 200), "rezaei": (200, 200, 210), "arin": (255, 225, 100),
       "mahsa": (255, 150, 200), "kian": (255, 120, 110)}
GOLD = (236, 196, 110)
RED = (215, 30, 40)
CLIP_SRC = {"arin": 19.0, "mahsa": 22.0, "kian": 25.0}      # film time where each phone clip starts (sound.py too)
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
    """warm wedding-hall night grade: golden highlights, slightly cool shadows"""
    a = np.asarray(img, dtype=np.float32)
    lum = a.mean(axis=2, keepdims=True) / 255
    a = a * (0.95 + 0.07 * lum) + lum * np.array([4, 1, -4]) + (1 - lum) * np.array([1, 2, 7])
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


# ------------------------------------------------------------------ the three phone clips (42.8–54.8), full screen
PW, PH = 900, 1640                      # the phone, filling the picture
PX, PY = (W - PW) // 2, (H - PH) // 2 + 30
SW, SH = PW - 40, PH - 40               # its screen
_bg = {}
_mask = {}


def phone_mask(w, h, r):
    if (w, h, r) not in _mask:
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
        _mask[(w, h, r)] = m
    return _mask[(w, h, r)]


def phone_bg():
    if "bg" not in _bg:            # my hands/the hall behind the phone, blurred: the last picture before the clips
        _bg["bg"] = film_pic(C.PHONES[0][0] + 0.55).filter(ImageFilter.GaussianBlur(26))
    return _bg["bg"]


def clip_screen(who, u):
    """what the phone shows: the clip `who` at u seconds in, with a simple player UI (no time of day!)"""
    pic = src_frame(who, fr(CLIP_SRC[who] + u)).resize((SW, int(SW * 960 / 540)), Image.LANCZOS)
    pic = grade(pic.resize((W, H))).resize(pic.size)
    scr = Image.new("RGB", (SW, SH), (0, 0, 0))
    scr.paste(pic, (0, (SH - pic.height) // 2))
    ov = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rectangle((0, 0, SW, 150), fill=(0, 0, 0, 120))
    name = {"arin": "فیلمِ گوشیِ آرین", "mahsa": "فیلمِ گوشیِ مهسا", "kian": "فیلمِ گوشیِ کیان"}[who]
    fa(d, (SW - 40, 82), name, font(50), COL[who] + (255,), anchor="rm", stroke_width=4, stroke_fill=(0, 0, 0))
    k = [p[2] for p in C.PHONES].index(who)
    fa(d, (40, 82), fdig(f"{k + 1}/3"), font(46), (255, 255, 255, 230), anchor="lm")
    by = SH - 120                                         # player bar
    d.rectangle((0, by - 50, SW, SH), fill=(0, 0, 0, 120))
    d.rounded_rectangle((150, by - 4, SW - 150, by + 4), 4, fill=(255, 255, 255, 90))
    p = 150 + (SW - 300) * min(1.0, u / 4.0)
    d.rounded_rectangle((150, by - 4, p, by + 4), 4, fill=(230, 40, 50, 255))
    d.ellipse((p - 14, by - 14, p + 14, by + 14), fill=(255, 255, 255, 255))
    d.polygon([(50, by - 22), (50, by + 22), (88, by)], fill=(255, 255, 255, 235))
    d.text((SW - 40, by), fdig(f"0:0{int(u)} / 0:04"), font=font(34), fill=(255, 255, 255, 230), anchor="rm",
           direction="ltr")
    return Image.alpha_composite(scr.convert("RGBA"), ov).convert("RGB")


def phone_frame(t):
    a0, a1 = C.PHONES[0][0], C.PHONES[-1][1]
    idx = min(2, int((t - a0) // 4.0))
    who = C.PHONES[idx][2]
    u = t - C.PHONES[idx][0]
    img = phone_bg().copy()
    ph = Image.new("RGB", (PW, PH), (12, 12, 14))
    scr = clip_screen(who, u)
    if idx > 0 and u < 0.3:                               # swipe from the previous clip to this one
        prev = clip_screen(C.PHONES[idx - 1][2], 4.0)
        s = seg(u, 0, 0.3)
        both = Image.new("RGB", (SW, SH))
        both.paste(prev, (int(-SW * s), 0))
        both.paste(scr, (int(SW * (1 - s)), 0))
        scr = both
    ph.paste(scr, (20, 20), phone_mask(SW, SH, 56))
    # phone in / out: it rises to fill the picture, then goes back down into my hands
    s = min(seg(t, a0, a0 + 0.45), 1 - seg(t, a1 - 0.45, a1))
    sc = 0.45 + 0.55 * s
    pw, phh = int(PW * sc), int(PH * sc)
    phs = ph.resize((pw, phh), Image.LANCZOS)
    x, y = (W - pw) // 2, int(PY + (1 - s) * 520)
    if s < 1:                                             # the hall picture under it, fading to the blurred one
        film = film_pic(min(max(t, a0), a0 + 0.55) if t < a0 + 1 else max(t, a1 - 0.55))
        img = Image.blend(film, img, s)
    img.paste(phs, (x, y), phone_mask(pw, phh, int(70 * sc)))
    return img


# ------------------------------------------------------------------ the intro card (answer of the last film)
def intro_frame(t):
    img = Image.new("RGB", (W, H), (16, 15, 18))
    if "jail" not in _bg:
        _bg["jail"] = Image.open(os.path.join(OUT, "kazemi_jail.png")).convert("RGB")
    z = 1.0 + 0.04 * t / C.INTRO                           # slow push-in
    pw = int(820 * z)
    pic = _bg["jail"].resize((pw, int(pw * 1350 / 1080)), Image.LANCZOS)
    cx, cy = W // 2, 880
    img.paste(pic, (cx - pic.width // 2, cy - pic.height // 2))
    d = ImageDraw.Draw(img)
    d.rectangle((cx - pic.width // 2, cy - pic.height // 2, cx + pic.width // 2, cy + pic.height // 2),
                outline=(235, 235, 235), width=10)
    ov = layer()
    d = ImageDraw.Draw(ov)
    u1 = seg(t, 0.2, 0.6)
    fa(d, (W // 2, 300), C.INTRO1, font(70), (255, 255, 255, int(255 * u1)), anchor="mm", stroke_width=8,
       stroke_fill=(0, 0, 0, int(255 * u1)))
    u2 = seg(t, 3.55, 3.75)
    fa(d, (W // 2, 1560), C.INTRO2, font(96), GOLD + (int(255 * u2),), anchor="mm", stroke_width=9,
       stroke_fill=(0, 0, 0, int(255 * u2)))
    u3 = seg(t, 4.4, 4.8)
    fa(d, (W // 2, 1690), C.INTRO3, font(62), (255, 255, 255, int(255 * u3)), anchor="mm", stroke_width=7,
       stroke_fill=(0, 0, 0, int(255 * u3)))
    img = comp(img, ov)
    if t >= 3.5:                                          # the red «دزد!» sticker slaps onto his chest
        s = seg(t, 3.5, 3.72)
        st = Image.new("RGBA", (520, 230), (0, 0, 0, 0))
        sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((8, 8, 512, 222), 34, fill=RED + (255,), outline=(255, 255, 255, 255), width=10)
        fa(sd, (260, 112), "دزد!", font(150), (255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(120, 0, 0))
        scl = 1.9 - 0.9 * s
        st = st.resize((int(520 * scl), int(230 * scl)), Image.LANCZOS).rotate(-11, resample=Image.BICUBIC,
                                                                                expand=True)
        a = st.getchannel("A").point(lambda v: int(v * min(1.0, s * 1.6)))
        st.putalpha(a)
        img.paste(st, (W // 2 - st.width // 2 + 110, 1090 - st.height // 2), st)
        if 3.72 <= t < 3.86:                               # tiny shake when it lands
            img = img.transform(img.size, Image.AFFINE, (1, 0, 6 * math.sin(t * 90), 0, 1, 0))
    if t >= 6.0:                                          # «همین‌جا» — the arrow to the previous film (related video)
        if "arrow" not in _bg:
            _bg["arrow"] = brand.cliffhanger_arrow(W, H)
        ar = _bg["arrow"]
        a = ar.getchannel("A").point(lambda v: int(v * seg(t, 6.0, 6.25)))
        ar = ar.copy()
        ar.putalpha(a)
        bob = int(26 * abs(math.sin((t - 6.0) * 2 * math.pi / 0.8)))
        img.paste(ar, (int(W * 0.30) - bob, int(H * 0.74) - ar.height + bob - 60), ar)
    return img


# ------------------------------------------------------------------ the end card: four suspects, no answer
SUSPECTS = [("arin", 56.6), ("mahsa", 60.0), ("kian", 63.6), ("rezaei", 71.5)]
_tiles = {}


def tile(who, t, tw, th):
    if who not in _tiles:
        im = film_pic(t)
        s = max(tw / W, th / (H * 0.62))
        im = im.resize((int(W * s), int(H * s)), Image.LANCZOS)
        x0 = (im.width - tw) // 2
        y0 = max(0, min(im.height - th, int(im.height * 0.16)))
        _tiles[who] = im.crop((x0, y0, x0 + tw, y0 + th))
    return _tiles[who]


def question_card(t):
    img = Image.new("RGB", (W, H), (14, 8, 10))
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
        d.rectangle((x, y, x + tw - 1, y + th - 1), outline=GOLD, width=4)
        fa(d, (x + tw // 2, y + th - 50), C.NAMES[who], font(52), COL[who], anchor="mm", stroke_width=7,
           stroke_fill=(0, 0, 0))
        fa(d, (x + 46, y + 44), "؟", font(64), (230, 40, 50), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    ov = layer()
    d = ImageDraw.Draw(ov)
    u1, u2, u3 = seg(t, 0.7, 1.3), seg(t, 1.3, 1.9), seg(t, 2.2, 2.8)
    fa(d, (W // 2, 250), C.QUESTION, font(84), (255, 255, 255, int(255 * u1)), anchor="mm", stroke_width=8,
       stroke_fill=(0, 0, 0, int(255 * u1)))
    fa(d, (W // 2, top + 2 * th + g + 110), "جوابت رو کامنت کن", font(70), (230, 40, 50, int(255 * u2)),
       anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0, int(255 * u2)))
    fa(d, (W // 2, top + 2 * th + g + 210), C.QUESTION2, font(58), GOLD + (int(255 * u3),), anchor="mm",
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
        a0, a1 = C.PHONES[0][0], C.PHONES[-1][1]
        if t >= C.FILM_END:
            img = question_card(t - C.FILM_END)
        elif a0 <= t < a1:
            img = phone_frame(t)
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
    for k, intro, body in (("final", "wedding_intro_mix.wav", "wedding_mix.wav"),
                           ("sfx", "wedding_intro_sfx.wav", "wedding_sfx.wav")):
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
        brand.prepend_hook(v, 0.0, os.path.join(OUT, f"wedding_{k}.mp4"), C.TITLE, "جعبه‌ی سکه‌ها خالیه!",
                           hook_src=src)
        print("done", k)


if __name__ == "__main__":
    if "--still" in sys.argv:
        os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
        for tt in [float(v) for v in sys.argv[sys.argv.index("--still") + 1].split(",")]:
            frame_img(int(round(tt * FPS))).save(os.path.join(HERE, "test", f"p_{tt:06.2f}.jpg"), quality=88)
    else:
        main()
