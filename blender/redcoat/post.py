"""Post for «مرد کاپشن قرمز» (as hostage_school/flight2/post_f2.py): frames on twos -> 24 fps, POV fisheye at 1920x1080, a light
grade, blinks at the fall, black at the hit, the question card, Persian captions with the speaker's name, the channel
branding on every frame; a vertical Short (1080x1920, centred crop over a blurred copy); then the 4-second hook
(the shadows at the wall, one grabs her foot) in front of every version.
    python3 post.py [--test 100,500]
    out/redcoat_voice.mp4  out/redcoat_sfx.mp4  out/redcoat_captions.mp4  out/redcoat_clean.mp4   (16:9)
    out/redcoat_short.mp4  out/redcoat_short_clean.mp4                                             (9:16)
"""
import os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from lines import LINES, NAMES, END, FPS, TITLE, QUESTION, OPTIONS, HOOK_T0, T_PHONE, T_HALL  # noqa: E402
from brand import overlay, prepend_hook  # noqa: E402
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
W, H = 1920, 1080
VW, VH = 1080, 1920
CARD = 5.0
BLACK = END + 99.0         # no black: the last picture freezes under the question
SRC, TMP, OUT = os.path.join(HERE, "frames"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COL = {"me": (255, 200, 120)}
HOOK_SUB = "توی شیشه دیدمش... پشت سرم"
YY, XX = np.mgrid[0:H, 0:W]
VIGN = np.clip(1.12 - 0.42 * (((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2), 0.5, 1.0)[..., None]


def font(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def grade(img):
    a = np.asarray(img).astype(np.float32) / 255.0
    a = np.clip((a - 0.5) * 1.1 + 0.5, 0, 1)
    L = a.mean(-1, keepdims=True)
    warm, cool = np.array([1.05, 1.0, 0.92]), np.array([0.9, 0.98, 1.1])
    a = a * (cool + (warm - cool) * L) * VIGN
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def fisheye(frames):
    vf = f"scale=2286:1286:flags=lanczos,lenscorrection=k1=0.15:k2=0.03:i=bilinear,crop={W}:{H}"
    for i in frames:
        f = i + 1 - (1 - (i + 1) % 2)                     # on twos: even frames repeat the odd one before
        src = os.path.join(SRC, f"f_{f:04d}.png")
        dst = os.path.join(TMP, f"u_{f:04d}.png")
        if not os.path.exists(dst):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", vf, dst], check=True)


PHOTO = os.path.join(OUT, "photo.png")
_BG = {}


def phone_screen(t):
    """my phone, full frame: the notification, then the photo — me, from behind, in the corridor, now"""
    if "bg" not in _BG:
        f = int(T_PHONE * FPS) - 1
        f = f - (1 - f % 2)
        bg = grade(Image.open(os.path.join(TMP, f"u_{f:04d}.png")).convert("RGB")).filter(ImageFilter.GaussianBlur(18))
        _BG["bg"] = ImageEnhance.Brightness(bg).enhance(0.35)
        _BG["photo"] = Image.open(PHOTO).convert("RGB") if os.path.exists(PHOTO) else Image.new("RGB", (720, 960), (40, 40, 40))
    img = _BG["bg"].copy()
    d = ImageDraw.Draw(img)
    pw, ph = 520, 1000
    px, py = (W - pw) // 2, (H - ph) // 2 + 20
    d.rounded_rectangle((px - 14, py - 14, px + pw + 14, py + ph + 14), radius=70, fill=(8, 8, 10))
    u = t - T_PHONE
    if u < 2.6:                                                     # lock screen + the notification
        d.rounded_rectangle((px, py, px + pw, py + ph), radius=58, fill=(28, 36, 64))
        d.text((W // 2, py + 170), "۲۱:۴۷", font=font(120), fill=(255, 255, 255), anchor="mm")
        if u > 0.3:
            k = min(1.0, (u - 0.3) / 0.35)
            y = py + 300 - int(60 * (1 - k))
            d.rounded_rectangle((px + 24, y, px + pw - 24, y + 130), radius=28, fill=(235, 235, 240))
            d.text((px + pw - 50, y + 42), "گالری", font=font(30), fill=(90, 90, 100), anchor="rm", direction="rtl", language="fa")
            d.text((px + pw - 50, y + 88), "عکس جدیدی به گالریت اضافه شد", font=font(32), fill=(20, 20, 24), anchor="rm",
                   direction="rtl", language="fa")
    else:                                                           # the photo, zooming in slowly
        d.rounded_rectangle((px, py, px + pw, py + ph), radius=58, fill=(0, 0, 0))
        d.text((px + pw - 40, py + 60), "همین الان", font=font(32), fill=(255, 255, 255), anchor="rm", direction="rtl", language="fa")
        ph_img = _BG["photo"]
        z = 1.0 + 0.12 * min(1.0, (u - 2.6) / 5.0)
        tw = int(pw * z)
        th = int(tw * ph_img.height / ph_img.width)
        pic = ph_img.resize((tw, th), Image.LANCZOS)
        cx0 = (tw - pw) // 2
        pic = pic.crop((cx0, 0, cx0 + pw, min(th, ph - 140)))
        img.paste(pic, (px, py + 110))
    return img


def frame(i, t):
    if t >= BLACK:
        return Image.new("RGB", (W, H))
    if T_PHONE <= t < T_HALL:
        return phone_screen(t)
    f = i + 1 - (1 - (i + 1) % 2)
    img = grade(Image.open(os.path.join(TMP, f"u_{f:04d}.png")).convert("RGB"))
    if t < 0.8:
        img = Image.blend(Image.new("RGB", img.size), img, seg(t, 0.0, 0.8))
    lid = 0.0
    for t0, dur in ():
        u = (t - t0) / dur
        if 0 <= u <= 1:
            lid = max(lid, 1 - abs(2 * u - 1) ** 1.5)
    if lid > 0:
        h = int(lid * H / 2)
        d = ImageDraw.Draw(img)
        d.rectangle((0, 0, W, h), fill=(0, 0, 0))
        d.rectangle((0, H - h, W, H), fill=(0, 0, 0))
    return img


def caption(img, who, text, y, size=60, maxw=None):
    d = ImageDraw.Draw(img)
    cx = img.width // 2
    d.text((cx, y - 68), NAMES[who], font=font(int(size * 0.68)), fill=COL[who], anchor="mm", direction="rtl",
           language="fa", stroke_width=5, stroke_fill=(0, 0, 0))
    lines = wrap(d, text, size, maxw or img.width - 140)
    for k, ln in enumerate(lines):
        d.text((cx, y + k * int(size * 1.3)), ln, font=font(size), fill=(255, 255, 255), anchor="mm", direction="rtl",
               language="fa", stroke_width=7, stroke_fill=(0, 0, 0))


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


def card(img, k, size=78, top=None):
    """the question to the viewer, two answers"""
    img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.7 * k)
    if k < 0.05:
        return img
    d = ImageDraw.Draw(img)
    Wd, Hd = img.size
    top = top or int(Hd * 0.3)
    ls = wrap(d, QUESTION, size, Wd - 160)
    for j, ln in enumerate(ls):
        d.text((Wd // 2, top + j * int(size * 1.35)), ln, font=font(size), fill=(255, 255, 255), anchor="mm",
               direction="rtl", language="fa", stroke_width=9, stroke_fill=(0, 0, 0))
    y = top + len(ls) * int(size * 1.35) + int(size * 1.2)
    cols = ((60, 130, 210), (200, 150, 40), (200, 50, 50))
    bw = min(560, Wd - 200)
    for i, label in enumerate(OPTIONS):
        cy = y + i * 150
        d.rounded_rectangle((Wd // 2 - bw // 2, cy - 60, Wd // 2 + bw // 2, cy + 60), radius=50, fill=cols[i],
                            outline=(255, 255, 255), width=6)
        d.text((Wd // 2, cy), label, font=font(52), fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa")
    y += 2 * 150
    d.text((Wd // 2, y + 190), "جوابت رو کامنت کن", font=font(56), fill=(255, 230, 120), anchor="mm", direction="rtl",
           language="fa", stroke_width=7, stroke_fill=(0, 0, 0))
    return img


CW = 1260
PW, PH = VW, int(H * VW / CW)
PY = (VH - PH) // 2 - 60


def vertical(img):
    x0 = (img.width - CW) // 2
    pic = img.crop((x0, 0, x0 + CW, H)).resize((PW, PH), Image.LANCZOS)
    bg = img.resize((int(img.width * VH / img.height), VH), Image.BILINEAR)
    bx = (bg.width - VW) // 2
    bg = bg.crop((bx, 0, bx + VW, VH)).filter(ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    bg.paste(pic, (0, PY))
    return bg


def encode(pattern, out, audio=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(out, flush=True)


def main():
    test = [int(v) for v in sys.argv[sys.argv.index("--test") + 1].split(",")] if "--test" in sys.argv else None
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n = int(END * FPS)
    total = n + int(CARD * FPS)
    idx = test or list(range(total))
    fisheye(sorted(set([i for i in idx if i < n and not (T_PHONE <= i / FPS < T_HALL)] + [int(T_PHONE * FPS) - 1])))
    for i in idx:
        t = i / FPS
        img = frame(min(i, n - 1), t)
        if t >= END:
            img = card(img, min(1.0, (t - END) / 0.6))
        vimg = vertical(img) if t < END else card(Image.new("RGB", (VW, VH)), min(1.0, (t - END) / 0.6), 80, int(VH * 0.32))
        cur = [ln for ln in LINES if ln[0] <= t <= ln[1] + 0.4 and t < BLACK]
        for im, tag in ((img, "w"), (vimg, "v")):
            clean = im.copy()
            overlay(clean, TITLE)
            clean.save(os.path.join(TMP, f"{tag}n_{i:04d}.jpg"), quality=93)
            for a, b, who, text, _ in cur[-1:]:
                if tag == "w":
                    caption(im, who, text, H - 110)
                else:
                    caption(im, who, text, PY + PH + 150, 64, VW - 120)
            overlay(im, TITLE)
            im.save(os.path.join(TMP, f"{tag}c_{i:04d}.jpg"), quality=93)
        if i % 240 == 0:
            print("post", i, "/", total, flush=True)
    if test:
        for i in test:
            shutil.copy(os.path.join(TMP, f"wc_{i:04d}.jpg"), os.path.join(OUT, f"test_w_{i:04d}.jpg"))
            shutil.copy(os.path.join(TMP, f"vc_{i:04d}.jpg"), os.path.join(OUT, f"test_v_{i:04d}.jpg"))
        return
    voice, sfx = os.path.join(OUT, "voice.wav"), os.path.join(OUT, "sfx.wav")
    raw = {}
    for name, pat, audio in (("redcoat_voice", "wc", voice), ("redcoat_sfx", "wc", sfx), ("redcoat_captions", "wc", None),
                             ("redcoat_clean", "wn", None), ("redcoat_short", "vc", voice), ("redcoat_short_clean", "vn", None)):
        raw[name] = os.path.join(TMP, name + "_raw.mp4")
        encode(os.path.join(TMP, f"{pat}_%04d.jpg"), raw[name], audio)
    for name, p in raw.items():                       # the 4-second hook first (the user's rule, 7 Dec)
        prepend_hook(p, HOOK_T0, os.path.join(OUT, name + ".mp4"), TITLE, HOOK_SUB, secs=4.0)
        print(os.path.join(OUT, name + ".mp4"), flush=True)
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
