"""Post for «آخرین تله‌کابین» (captions.py).
Timeline of the delivered video: 4 s hook (v2: the hands slip, Arin and Kian fall) | the film (POV, Persian captions) |
end card (the dark cabin, the question). Brand (logo + title) and the AGETOBUDI STUDIO signature on every frame.
    frames/main/f_XXXX.png   (render_range.py)
    python3 post.py [--still t1,t2]     (film seconds; stills -> test/p_<t>.jpg)
    -> out/cable_final.mp4 (generated voices + effects), out/cable_sfx.mp4 (effects only), out/cable_silent.mp4
"""
import os, subprocess, sys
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
COL = {"me": (150, 215, 255), "mahsa": (255, 160, 205), "arin": (255, 225, 100), "kian": (140, 230, 160)}
ICE = (190, 225, 255)
RED = (225, 35, 45)
CARD = 4.5                     # seconds of the end card
HOOK_T0 = 60.2                 # v2 hook: «ولش نکن!» -> the hands slip -> they fall into the dark
HOOK_SUB = "دستش داره ول میشه!"
_fc = {}


def font(s):
    if s not in _fc:
        _fc[s] = ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]


def fa(d, xy, text, f, fill, **kw):
    d.text(xy, text, font=f, fill=fill, direction="rtl", language="fa", **kw)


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
VIG = (1.0 - 0.3 * np.clip(r2 / 1.9, 0, 1) ** 1.4)[..., None]


def grade(img):
    """winter dusk: shadows lifted a little and pushed to cold blue, highlights neutral, reds kept"""
    a = np.asarray(img, dtype=np.float32) / 255
    a = a ** 0.88                                             # lift the dark red-light scenes a touch
    lum = a.mean(axis=2, keepdims=True)
    a = a + (1 - lum) * np.array([-0.012, 0.0, 0.03]) * (1 - lum)
    return Image.fromarray(np.clip(a * 255 * VIG, 0, 255).astype(np.uint8))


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
    img = grade(src_frame("main", fr(t)).resize((W, H), Image.LANCZOS))
    daze = seg(t, 46.85, 47.05) * (1 - seg(t, 47.4, 50.2))           # v2: I hit my head in the lurch
    if daze > 0.01:
        img = img.filter(ImageFilter.GaussianBlur(9 * daze))
        img = Image.blend(img, Image.new("RGB", img.size), 0.35 * daze)
    return img


def caption(img, t):
    d = ImageDraw.Draw(img)
    cur = [ln for ln in C.LINES if ln[0] <= t <= ln[1]]
    for a, b, who, text in cur[-1:]:                                    # overlapping lines: the newest one
        f, fs = font(64), font(40)
        lines = wrap(d, text, f, W - 170)
        y = 1520 - 42 * (len(lines) - 1)
        fa(d, (W // 2, y - 80), C.NAMES[who], fs, COL[who], anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        for k, ln in enumerate(lines):
            fa(d, (W // 2, y + k * 82), ln, f, (255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))


# ------------------------------------------------------------------ the end card: the empty booth + the question
_last = {}


def question_card(t):
    if "bg" not in _last:
        im = film_pic(C.FILM_END - 0.05)
        _last["bg"] = im.filter(ImageFilter.GaussianBlur(10))
        _last["sharp"] = im
    u0 = seg(t, 0.0, 0.8)
    img = Image.blend(_last["sharp"], _last["bg"], u0)
    img = Image.blend(img, Image.new("RGB", (W, H), (6, 8, 14)), 0.55 * u0)
    ov = layer()
    d = ImageDraw.Draw(ov)
    u1, u2, u3 = seg(t, 0.5, 1.1), seg(t, 1.4, 2.0), seg(t, 2.2, 2.8)
    f = font(76)
    lines = wrap(d, C.END_Q, f, W - 100)
    for k, ln in enumerate(lines):
        fa(d, (W // 2, 760 + k * 120), ln, f, (255, 255, 255, int(255 * u1)), anchor="mm", stroke_width=9,
           stroke_fill=(0, 0, 0, int(255 * u1)))
    fa(d, (W // 2, 760 + len(lines) * 120 + 90), "برق نیست... در بازه... زیر پامون دره‌ست", font(56),
       ICE + (int(255 * u2),), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, int(255 * u2)))
    fa(d, (W // 2, 1330), "جوابت رو کامنت کن", font(74), RED + (int(255 * u3),), anchor="mm",
       stroke_width=7, stroke_fill=(0, 0, 0, int(255 * u3)))
    return comp(img, ov)


# ------------------------------------------------------------------ one frame of the timeline
NO_CAPTIONS = False


def frame_img(i):
    t = i / FPS
    if t >= C.FILM_END:
        img = question_card(t - C.FILM_END)
    else:
        img = film_pic(t)
        if t < 0.4:
            img = Image.blend(Image.new("RGB", img.size), img, t / 0.4)
        if not NO_CAPTIONS:
            caption(img, t)
    brand.overlay(img, C.TITLE, t)
    brand.signature(img)
    return img


N_ALL = int(round((C.FILM_END + CARD) * FPS))
I_HOOK = int(round(HOOK_T0 * FPS))


def frame(i):
    out = os.path.join(TMP, f"c_{i:05d}.jpg")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return
    img = frame_img(i)
    img.save(out + ".tmp.jpg", quality=92)
    os.replace(out + ".tmp.jpg", out)


def hook_frame(k):
    global NO_CAPTIONS
    NO_CAPTIONS = True
    out = os.path.join(TMP, "hook", f"h_{k:04d}.jpg")
    if not os.path.exists(out):
        frame_img(I_HOOK + k).save(out, quality=92)


def encode(pattern, out, audio=None):
    a = ["-i", audio, "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-shortest"] if audio else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern] + a +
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
    vids = {"silent": encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(TMP, "body_silent.mp4"))}
    for k, wav in (("final", "cable_mix.wav"), ("sfx", "cable_sfx.wav")):
        vids[k] = encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(TMP, f"body_{k}.mp4"), os.path.join(OUT, wav))
    t0 = I_HOOK / FPS
    for k, v in vids.items():
        src = os.path.join(TMP, f"hooksrc_{k}.mp4")
        a = ["-ss", str(t0), "-i", v, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-shortest"] if k != "silent" else []
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i",
                        os.path.join(TMP, "hook", "h_%04d.jpg")] + a +
                       ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", src], check=True)
        brand.prepend_hook(v, 0.0, os.path.join(OUT, f"cable_{k}.mp4"), C.TITLE, HOOK_SUB, hook_src=src)
        print("done", k)


if __name__ == "__main__":
    if "--still" in sys.argv:
        os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
        for tt in [float(v) for v in sys.argv[sys.argv.index("--still") + 1].split(",")]:
            frame_img(int(round(tt * FPS))).save(os.path.join(HERE, "test", f"p_{tt:06.2f}.jpg"), quality=88)
    else:
        main()
