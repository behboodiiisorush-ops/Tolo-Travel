"""Post for «پیامِ کیان: عروسی» — one vertical Short (1080x1920), POV renders upscaled from 540x960 on twos.
Persian captions at the bottom (speaker name coloured), phone messages as a chat bubble, question card at the end,
branding on every frame (overlay), the 4-second hook first (prepend_hook).
    out/kian_wedding_voice.mp4     captions + the user's voices + effects (mix.wav)   [--voice]
    out/kian_wedding_sfx.mp4       captions + ElevenLabs effects and music (fx.wav)
    out/kian_wedding_captions.mp4  captions, no sound
    out/kian_wedding_clean.mp4     no captions, no sound
usage: python3 post.py [hook_t] [--voice]"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from caps import LINES, NAMES, END, QUESTION, TITLE  # noqa: E402
from brand import overlay, prepend_hook  # noqa: E402
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
CARD = 4.0
HOOK_T = 80.5                                  # the masked face over Kian in the dark alley
HOOK_SUB = "یه پیام ناشناس... و برقِ عروسی رفت"
SRC = os.path.join(HERE, "frames")
TMP, OUT = os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COL = {"kian": (140, 230, 140), "arash": (150, 200, 255), "negar": (255, 170, 210), "man": (205, 205, 205),
       "guest": (255, 210, 120), "msg": (120, 220, 255)}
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


def caption(img, who, text):
    d = ImageDraw.Draw(img)
    if who == "msg":                         # phone message bubble, high up (the phone itself is low in the frame)
        text = text.replace("ناشناس: ", "")
        f = font(58)
        lines = wrap(d, text, f, W - 240)
        top = 300
        h = 78 * len(lines) + 92
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((90, top, W - 90, top + h), 36, fill=(20, 40, 60, 215),
                                             outline=(120, 220, 255, 255), width=4)
        img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"))
        d = ImageDraw.Draw(img)
        rtl(d, (W - 130, top + 40), "پیام از «ناشناس»", font(38), COL["msg"], 4, anchor="rm")
        for k, ln in enumerate(lines):
            rtl(d, (W // 2, top + 105 + k * 78), ln, f, (255, 255, 255), 5)
        return
    f = font(68)
    lines = wrap(d, text, f, W - 140)
    base = 1560 - 44 * (len(lines) - 1)
    rtl(d, (W // 2, base - 92), NAMES[who], font(44), COL[who], 6)
    for k, ln in enumerate(lines):
        rtl(d, (W // 2, base + k * 88), ln, f, (255, 255, 255), 9)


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


def main(hook_t):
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
                base, last = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS), p
            img = base.copy()
            fade = min(1.0, max(0.0, (END - t) / 0.6))
            if fade < 1:
                img = Image.blend(Image.new("RGB", img.size), img, fade)
        else:
            img = card(t - END)
        overlay(img.copy(), TITLE, t).save(os.path.join(TMP, f"n_{i:04d}.jpg"), quality=90)
        if i < n_pic:
            for a, b, who, text in LINES:
                if a <= t <= b:
                    caption(img, who, text)
        overlay(img, TITLE, t).save(os.path.join(TMP, f"c_{i:04d}.jpg"), quality=90)
    tmpv = {"c": encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(TMP, "c.mp4")),
            "n": encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(TMP, "n.mp4")),
            "s": encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(TMP, "s.mp4"), os.path.join(HERE, "fx.wav"))}
    if VOICE:
        tmpv["v"] = encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(TMP, "v.mp4"), os.path.join(HERE, "mix.wav"))
    # the hook is cut from the version without captions (they clash with the big title), with the sound of its version
    ns = encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(TMP, "ns.mp4"), os.path.join(HERE, "fx.wav"))
    nv = encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(TMP, "nv.mp4"), os.path.join(HERE, "mix.wav")) if VOICE else None
    for k, name in (("v", "voice"), ("s", "sfx"), ("c", "captions"), ("n", "clean")):
        if k in tmpv:
            src = {"n": tmpv["n"], "v": nv}.get(k, ns)
            prepend_hook(tmpv[k], hook_t, os.path.join(OUT, f"kian_wedding_{name}.mp4"), TITLE, HOOK_SUB,
                         hook_src=src)
    shutil.rmtree(TMP, ignore_errors=True)
    print("done")


VOICE = "--voice" in sys.argv
if __name__ == "__main__":
    sys.argv = [a for a in sys.argv if a != "--voice"]
    main(float(sys.argv[1]) if len(sys.argv) > 1 else HOOK_T)
