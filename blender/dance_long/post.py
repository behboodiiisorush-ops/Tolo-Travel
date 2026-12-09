"""Post for «تب رقص».
LONG (16:9, 1920x1080): a strong cold open (the gap: «فاصله خیلی زیاده… فقط یکی رو می‌تونی بکشی» with the title big),
a flashback card «یک ساعت قبل...», then the whole film with Persian captions, branding on every frame and the
question card (Mom / Lena) at the end.
SHORT (9:16, 1080x1920) = the trailer: the most exciting pieces, the 4-second hook in front, cut right on
«فقط یکی رو می‌تونی بکشی» and ended with cliffhanger_end (the arrow to the related-video link = the long video).
    python3 post.py [--test 100,500]
"""
import os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from captions import CAPTIONS, T, E, END, CARD_SECONDS, QUESTION, OPTIONS, TITLE  # noqa: E402
from script import NAMES  # noqa: E402
from brand import overlay, prepend_hook, cliffhanger_end  # noqa: E402
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS = 24
W, H = 1920, 1080
VW, VH = 1080, 1920
SR = 48000
SRC, TMP, OUT = os.path.join(HERE, "frames"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
PERSON2KEY = {"Me": "arian", "Lena": "lena", "Mom": "mom", "Conductor": "conductor", "Green": "green",
              "Dancer": "dancer", "Young": "young", "Seller": "seller", "PA": "pa"}
COL = {"arian": (140, 230, 140), "lena": (150, 200, 255), "mom": (255, 190, 150), "conductor": (255, 220, 110),
       "green": (130, 230, 170), "dancer": (255, 120, 120), "young": (255, 170, 90), "seller": (220, 180, 255),
       "pa": (255, 160, 60)}
CLUNK = E["a11"] + 0.25
OPEN = CLUNK + 2.2
COLD = (T["g06"] - 0.6, E["k06"] + 0.5)          # the cold open of the long video
FLASH = 2.6                                       # «یک ساعت قبل...»
# three Shorts (the user's trial rule, 9 Dec): day 1 mystery (start), day 2 scary (middle), day 3 emotional (the climax,
# without the ending). Each: segments of the film, the hook = (segment index, seconds into it), hook sub-line.
SHORTS = {
    "day1_mystery": dict(segs=[(T["a03"] - 3.5, E["a03"] + 0.3), (T["d01"] - 0.5, E["d01"] + 0.3),
                               (T["d02"] - 1.5, E["d02"] + 1.0), (T["l03"] - 0.2, E["l03"] + 0.2)],
                         hook=(2, 1.2), sub="چرا داره می‌رقصه؟… دستاش خونیه!"),
    "day2_scary": dict(segs=[(T["y01"] - 0.3, E["y01"]), (T["g02"] - 1.5, E["y02"] + 0.6),
                             (T["p01"] - 2.2, E["p01"] + 0.2), (T["m06"] - 0.1, E["l04"] + 0.3),
                             (T["y03"] - 0.1, E["y04"] + 1.2)],
                       hook=(1, 0.4), sub="گازش گرفت… و این تازه اولشه"),
    "day3_emotional": dict(segs=[(T["k02"] - 0.6, E["m11"] + 0.3), (T["l07"] - 0.2, E["m13"] + 0.2),
                                 (T["k05"] - 0.2, CLUNK + 1.5), (OPEN - 0.5, E["k06"] + 0.1),
                                 (T["m16"] - 0.1, E["l08"] + 0.1)],
                           hook=(4, 0.0), sub="فقط یکی رو می‌تونی نجات بدی…"),
}
YY, XX = np.mgrid[0:H, 0:W]
VIGN = np.clip(1.12 - 0.4 * (((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2), 0.55, 1.0)[..., None]


def font(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


_cache = {}


def frame_at(t):
    """graded 1920x1080 picture of the film at time t (frames on twos)."""
    i = min(int(round(t * FPS)), int(END * FPS) - 1)
    f = i + 1 - (1 - (i + 1) % 2)
    if f in _cache:
        return _cache[f].copy()
    p = os.path.join(SRC, f"f_{f:04d}.png")
    img = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
    a = np.asarray(img).astype(np.float32) / 255.0
    a = np.clip((a - 0.5) * 1.06 + 0.5, 0, 1) * VIGN
    img = Image.fromarray((a * 255).astype(np.uint8))
    _cache.clear()
    _cache[f] = img
    return img.copy()


def wrap(d, text, size, width):
    lines, cur = [], ""
    for w_ in text.split():
        s = (cur + " " + w_).strip()
        if d.textlength(s, font=font(size), direction="rtl", language="fa") > width and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = s
    return lines + [cur]


def caption(img, t, y, size, maxw):
    cur = [c for c in CAPTIONS if c[0] <= t <= c[1] + 0.3]
    if not cur:
        return
    a, b, who, text = cur[-1]
    key = PERSON2KEY[who]
    d = ImageDraw.Draw(img)
    cx = img.width // 2
    ls = wrap(d, text, size, maxw)
    y0 = y - (len(ls) - 1) * int(size * 1.3)
    d.text((cx, y0 - int(size * 1.1)), NAMES[key], font=font(int(size * 0.68)), fill=COL[key], anchor="mm",
           direction="rtl", language="fa", stroke_width=5, stroke_fill=(0, 0, 0))
    for k, ln in enumerate(ls):
        d.text((cx, y0 + k * int(size * 1.3)), ln, font=font(size), fill=(255, 255, 255), anchor="mm", direction="rtl",
               language="fa", stroke_width=7, stroke_fill=(0, 0, 0))


def card(img, k):
    img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.72 * k)
    if k < 0.05:
        return img
    d = ImageDraw.Draw(img)
    Wd, Hd = img.size
    size = int(86 * min(Wd, Hd) / 1080)
    top = int(Hd * 0.32)
    d.text((Wd // 2, top), QUESTION, font=font(size), fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa",
           stroke_width=9, stroke_fill=(0, 0, 0))
    y, bw = top + int(size * 2.2), int(400 * min(Wd, Hd) / 1080)
    for i, (label, col) in enumerate(((OPTIONS[0], (60, 150, 90)), (OPTIONS[1], (200, 50, 50)))):
        cx = Wd // 2 + (bw // 2 + 30) * (1 if i == 0 else -1)
        d.rounded_rectangle((cx - bw // 2, y - 75, cx + bw // 2, y + 75), radius=60, fill=col, outline=(255, 255, 255),
                            width=7)
        d.text((cx, y), label, font=font(70), fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa")
    d.text((Wd // 2, y + 200), "جوابت رو کامنت کن", font=font(58), fill=(255, 230, 120), anchor="mm", direction="rtl",
           language="fa", stroke_width=7, stroke_fill=(0, 0, 0))
    return img


def big_title(img, k, sub=None):
    """the film's name big over the cold open"""
    if k <= 0:
        return img
    d = ImageDraw.Draw(img, "RGBA")
    Wd, Hd = img.size
    s = int(150 * min(Wd, Hd) / 1080)
    a = int(255 * k)
    d.text((Wd // 2, int(Hd * 0.18)), TITLE, font=font(s), fill=(255, 225, 40, a), anchor="mm", direction="rtl",
           language="fa", stroke_width=12, stroke_fill=(0, 0, 0, a))
    if sub:
        d.text((Wd // 2, int(Hd * 0.18) + int(s * 0.85)), sub, font=font(int(s * 0.38)), fill=(255, 255, 255, a),
               anchor="mm", direction="rtl", language="fa", stroke_width=6, stroke_fill=(0, 0, 0, a))
    return img


def flash_card(k, size=(W, H)):
    img = Image.new("RGB", size, (0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    a = int(255 * k)
    s = int(120 * min(size) / 1080)
    d.text((size[0] // 2, size[1] // 2), "یک ساعت قبل...", font=font(s), fill=(255, 255, 255, a), anchor="mm",
           direction="rtl", language="fa")
    return img


CW = 1260
PW, PH = VW, int(H * VW / CW)
PY = (VH - PH) // 2 - 80


def vertical(img):
    x0 = (img.width - CW) // 2
    pic = img.crop((x0, 0, x0 + CW, H)).resize((PW, PH), Image.LANCZOS)
    bg = img.resize((int(img.width * VH / img.height), VH), Image.BILINEAR)
    bx = (bg.width - VW) // 2
    bg = bg.crop((bx, 0, bx + VW, VH)).filter(ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    bg.paste(pic, (0, PY))
    return bg


def audio(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def cut(x, a, b):
    s = x[int(a * SR):int(b * SR)].copy()
    n = min(len(s) // 4, int(0.06 * SR))
    if n:
        s[:n] *= np.linspace(0, 1, n)[:, None]
        s[-n:] *= np.linspace(1, 0, n)[:, None]
    return s


def write_wav(path, x):
    x = np.clip(x, -1, 1).astype(np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", path],
                   input=x.tobytes(), check=True)


def encode(pattern, out, aud=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern]
    if aud:
        cmd += ["-i", aud, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-b:v", "10M", "-maxrate", "12M", "-bufsize", "20M", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(out, flush=True)


def build_long(test=None):
    """frame list: (kind, t) ; kind = cold | flash | film | card"""
    seq = []
    for i in range(int((COLD[1] - COLD[0]) * FPS)):
        seq.append(("cold", COLD[0] + i / FPS))
    for i in range(int(FLASH * FPS)):
        seq.append(("flash", i / FPS))
    for i in range(int(END * FPS)):
        seq.append(("film", i / FPS))
    for i in range(int(CARD_SECONDS * FPS)):
        seq.append(("card", END + i / FPS))
    idx = test or range(len(seq))
    for n in idx:
        kind, t = seq[n]
        if kind == "flash":
            k = min(1.0, t / 0.5, (FLASH - t) / 0.5)
            img = flash_card(max(0.0, k))
        else:
            img = frame_at(min(t, END - 0.01))
            if kind == "cold":
                img = big_title(img, min(1.0, (t - COLD[0]) / 0.4), "فقط یکی رو می‌تونی بکشی…")
            if kind == "card":
                img = card(img, min(1.0, (t - END) / 0.6))
        clean = img.copy()
        overlay(clean, TITLE)
        clean.save(os.path.join(TMP, f"ln_{n:05d}.jpg"), quality=92)
        if kind in ("cold", "film"):
            caption(img, t, H - 95, 58, W - 260)
        overlay(img, TITLE)
        img.save(os.path.join(TMP, f"lc_{n:05d}.jpg"), quality=92)
        if n % 480 == 0:
            print("long", n, "/", len(seq), flush=True)
    return seq


def build_short(name, test=None):
    seq = [t for a, b in SHORTS[name]["segs"] for t in np.arange(a, b, 1 / FPS)]
    for n in (test or range(len(seq))):
        t = seq[n]
        v = vertical(frame_at(t))
        caption(v, t, PY + PH + 170, 62, VW - 110)
        overlay(v, TITLE)
        v.save(os.path.join(TMP, f"{name}_{n:05d}.jpg"), quality=92)
    return seq


def main():
    test = [int(v) for v in sys.argv[sys.argv.index("--test") + 1].split(",")] if "--test" in sys.argv else None
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    seq = build_long(test)
    for name in SHORTS:
        build_short(name, [i for i in test if i < 600] if test else None)
    if test:
        for i in test:
            for p in [f"lc_{i:05d}.jpg"] + [f"{nm}_{i:05d}.jpg" for nm in SHORTS]:
                if os.path.exists(os.path.join(TMP, p)):
                    shutil.copy(os.path.join(TMP, p), os.path.join(OUT, "test_" + p))
        return
    voice = audio(os.path.join(OUT, "voice.wav"))
    fl = audio(os.path.join(HERE, "fx", "flashback.mp3"))[:int(FLASH * SR)] * 0.8
    pad = np.zeros((int(FLASH * SR), 2), np.float32)
    pad[:len(fl)] += fl
    long_a = np.concatenate([cut(voice, *COLD), pad, voice[:int((END + CARD_SECONDS) * SR)]])
    write_wav(os.path.join(TMP, "long.wav"), long_a)
    encode(os.path.join(TMP, "lc_%05d.jpg"), os.path.join(OUT, "tab_raghs_long.mp4"), os.path.join(TMP, "long.wav"))
    encode(os.path.join(TMP, "ln_%05d.jpg"), os.path.join(OUT, "tab_raghs_long_nocaptions.mp4"),
           os.path.join(TMP, "long.wav"))
    for name, sh in SHORTS.items():
        segs = sh["segs"]
        write_wav(os.path.join(TMP, name + ".wav"), np.concatenate([cut(voice, a, b) for a, b in segs]))
        raw = os.path.join(TMP, name + "_raw.mp4")
        encode(os.path.join(TMP, name + "_%05d.jpg"), raw, os.path.join(TMP, name + ".wav"))
        k, off = sh["hook"]
        t0 = sum(b - a for a, b in segs[:k]) + off
        hooked = os.path.join(TMP, name + "_hook.mp4")
        prepend_hook(raw, t0, hooked, TITLE, sh["sub"], secs=4.0)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    hooked], capture_output=True, text=True).stdout)
        out = os.path.join(OUT, f"tab_raghs_short_{name}.mp4")
        cliffhanger_end(hooked, dur - 0.1, out, sub="ویدیوی کاملش لینکِ پایینِ صفحه‌ست")
        print(out, flush=True)
    # YouTube wants a higher bitrate (the user, 10 Dec): re-encode every delivered file at ~10 Mbit/s
    for fn in os.listdir(OUT):
        if fn.startswith("tab_raghs_") and fn.endswith(".mp4"):
            p, tmp = os.path.join(OUT, fn), os.path.join(TMP, "hq_" + fn)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-c:v", "libx264", "-b:v", "10M", "-minrate", "8M",
                            "-maxrate", "12M", "-bufsize", "20M", "-preset", "medium", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", tmp], check=True)
            shutil.move(tmp, p)
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
