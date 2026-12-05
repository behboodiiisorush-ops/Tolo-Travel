"""Post for «پیامِ کیان»: vertical 1080x1920 — blurred background, the 16:9 POV picture in the middle,
title on top, Persian captions under the picture (speaker names coloured), phone messages as a chat bubble,
question card at the end, branding on every frame, hook cover in front of every version.
    out/kian_msg_voice.mp4      captions + ElevenLabs voices + effects (mix.wav)
    out/kian_msg_captions.mp4   captions, no sound
    out/kian_msg_clean.mp4      no captions, no sound
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from kcap import LINES, NAMES, END, QUESTION, TITLE, SUB  # noqa: E402
from brand import overlay, hook_cover, prepend_cover  # noqa: E402
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
CARD = 4.0
PW, PH = 1080, 608
PY = 590                                      # top of the picture
SRC = os.path.join(HERE, "frames")
TMP, OUT = os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COL = {"me": (255, 220, 90), "think": (255, 220, 90), "sara": (255, 170, 210), "danial": (255, 130, 110),
       "kazemi": (150, 200, 255), "kian": (140, 230, 140), "pa": (255, 190, 80), "police": (120, 170, 255),
       "msg": (120, 220, 255)}
_fc = {}


def font(s):
    if s not in _fc:
        _fc[s] = ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f, direction="rtl", language="fa") > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = test
    lines.append(cur)
    return lines


def rtl(d, xy, text, f, fill, stroke=8, anchor="mm"):
    d.text(xy, text, font=f, fill=fill, anchor=anchor, direction="rtl", language="fa",
           stroke_width=stroke, stroke_fill=(0, 0, 0))


def header(img):
    d = ImageDraw.Draw(img)
    rtl(d, (W // 2, 360), TITLE, font(118), (255, 255, 255), 10)
    tw = d.textlength(TITLE, font=font(118), direction="rtl", language="fa")
    d.rectangle([W // 2 - tw * 0.38, 432, W // 2 + tw * 0.38, 442], fill=(205, 25, 30))
    rtl(d, (W // 2, 498), SUB, font(52), (235, 235, 235), 6)


def caption(img, who, text):
    d = ImageDraw.Draw(img)
    top = PY + PH + 70
    if who == "msg":                         # phone message bubble
        f = font(60)
        lines = wrap(d, text.replace(" / ", " — "), f, W - 220)
        h = 80 * len(lines) + 90
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((80, top, W - 80, top + h), 36, fill=(20, 40, 60, 215),
                                             outline=(120, 220, 255, 255), width=4)
        img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"))
        d = ImageDraw.Draw(img)
        rtl(d, (W - 120, top + 40), NAMES["msg"], font(38), COL["msg"], 4, anchor="rm")
        for k, ln in enumerate(lines):
            rtl(d, (W // 2, top + 105 + k * 80), ln, f, (255, 255, 255), 5)
        return
    f = font(72)
    lines = wrap(d, text, f, W - 120)
    rtl(d, (W // 2, top + 20), NAMES[who], font(46), COL[who], 6)
    for k, ln in enumerate(lines):
        rtl(d, (W // 2, top + 110 + k * 92), ln, f, (255, 255, 255), 9)


def compose(src):
    """vertical frame from one 16:9 render"""
    bg = src.resize((int(H * 16 / 9), H), Image.BILINEAR)
    x0 = (bg.width - W) // 2
    bg = bg.crop((x0, 0, x0 + W, H)).filter(ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(0.35)
    pic = src.resize((PW, PH), Image.LANCZOS)
    bg.paste(pic, (0, PY))
    d = ImageDraw.Draw(bg)
    d.rectangle([0, PY - 4, W, PY - 1], fill=(205, 25, 30))
    d.rectangle([0, PY + PH, W, PY + PH + 3], fill=(205, 25, 30))
    return bg


def card(t):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    a = min(1.0, t / 0.8)
    f = font(84)
    lines = wrap(d, QUESTION, f, W - 160)
    y0 = H // 2 - 60 * (len(lines) - 1)
    c = int(255 * a)
    for k, ln in enumerate(lines):
        d.text((W // 2, y0 + k * 120), ln, font=f, fill=(c, c, c), anchor="mm", direction="rtl", language="fa")
    d.text((W // 2, y0 - 190), "؟", font=font(140), fill=(int(230 * a), int(40 * a), int(50 * a)), anchor="mm")
    return img


def encode(pattern, out, audio=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    return out


def src_frame(f):
    """renders are on twos (odd frame numbers); use the newest one at or before f"""
    for g in (f, f - 1, f - 2, f - 3):
        p = os.path.join(SRC, f"f_{g:04d}.jpg")
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f)


def main(hook_t=None):
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n_pic = int(END * FPS)
    total = n_pic + int(CARD * FPS)
    last, base = None, None
    for i in range(total):
        t = i / FPS
        if i < n_pic:
            p = src_frame(i + 1)
            if p != last:
                base, last = compose(Image.open(p).convert("RGB")), p
            img = base.copy()
            fade = min(1.0, max(0.0, (END - t) / 0.6))
            if fade < 1:
                img = Image.blend(Image.new("RGB", img.size), img, fade)
            header(img)
        else:
            img = card(t - END)
        clean = overlay(img.copy(), TITLE)
        clean.save(os.path.join(TMP, f"n_{i:04d}.jpg"), quality=92)
        if i < n_pic:
            for a, b, who, text in LINES:
                if a <= t <= b:
                    caption(img, who, text)
        overlay(img, TITLE).save(os.path.join(TMP, f"c_{i:04d}.jpg"), quality=92)
    tmpv = {}
    tmpv["c"] = encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(TMP, "c.mp4"))
    tmpv["n"] = encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(TMP, "n.mp4"))
    tmpv["v"] = encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(TMP, "v.mp4"), os.path.join(HERE, "mix.wav"))
    # hook cover: the moment Kian's message «باز نکن» lands, Kian banging on the door behind it
    if hook_t is None:
        hook_t = [a for a, b, w, x in LINES if w == "msg"][-1] + 0.6
    cov = compose(Image.open(src_frame(int(hook_t * FPS) + 1)).convert("RGB"))
    cov = hook_cover(cov, TITLE, "پشت در داد می‌زنه «باز کن»... ولی پیامش می‌گه «باز نکن»")
    cp = os.path.join(TMP, "cover.png")
    cov.save(cp)
    cov.save(os.path.join(OUT, "kian_msg_cover.png"))
    hit = os.path.join(HERE, "el", "hit.mp3")
    prepend_cover(tmpv["v"], cp, os.path.join(OUT, "kian_msg_voice.mp4"), 1.0, sfx=hit)
    prepend_cover(tmpv["c"], cp, os.path.join(OUT, "kian_msg_captions.mp4"), 1.0)
    prepend_cover(tmpv["n"], cp, os.path.join(OUT, "kian_msg_clean.mp4"), 1.0)
    shutil.rmtree(TMP, ignore_errors=True)
    print("done")


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else None)
