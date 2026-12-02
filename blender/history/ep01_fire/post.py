"""Post for «آتش: اولین جرقه»: upscale, title, Persian subtitles (RTL, Vazirmatn + raqm), fade, question card, series line.
    out/fire_subs.mp4    Persian subtitles, no sound (for the narrator)
    out/fire_clean.mp4   no subtitles, no sound
    out/fire_sfx.mp4     subtitles + sound effects (if out/fire_sfx.wav exists)
    out/fire.mp4         subtitles + narrator + effects (if out/fire_mix.wav exists)
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, END, CARD, QUESTION, TITLE, SUBTITLE, SERIES  # noqa: E402
import json  # noqa: E402
_tj = os.path.join(HERE, "voices", "timing.json")
if os.path.exists(_tj):      # subtitles follow the recorded narrator (voice.py)
    LINES = [(t[0], t[1], text) for t, (_, _, text) in zip(json.load(open(_tj)), LINES)]
FONTS = os.path.join(HERE, "..", "..", "fonts")
SERIF = os.path.join(FONTS, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONTS, "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
SRC = os.path.join(HERE, "frames")
TMP, OUT = os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
NAME = "fire"
_fc = {}


def font(path, s):
    if (path, s) not in _fc:
        _fc[(path, s)] = ImageFont.truetype(path, s)
    return _fc[(path, s)]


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


def chunks(a, b, text, maxw, d, f):
    """Long narration -> 2-line pieces shown one after another, timed by their length."""
    lines = wrap(d, text, f, maxw)
    groups = [lines[i:i + 2] for i in range(0, len(lines), 2)]
    lens = [sum(len(x) for x in g) for g in groups]
    tot, t, out = sum(lens), a, []
    for g, n in zip(groups, lens):
        dt = (b - a) * n / tot
        out.append((t, t + dt, g))
        t += dt
    return out


def glow(img):
    """Soft bloom around the flames, sparks and eyes (bright pixels blurred and screened back on)."""
    hi = img.point(lambda v: max(0, v - 185) * 3)
    g = hi.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)
    return ImageChops.screen(img, g)


def subtitle(img, t):
    d = ImageDraw.Draw(img)
    f = font(SANS, 58)
    for a, b, text in LINES:
        if a <= t <= b:
            for c0, c1, g in chunks(a, b, text, W - 160, d, f):
                if c0 <= t <= c1:
                    y = 1500
                    for k, ln in enumerate(g):
                        d.text((W // 2, y + k * 86), ln, font=f, fill=(255, 250, 240), anchor="mm",
                               stroke_width=7, stroke_fill=(0, 0, 0), direction="rtl", language="fa")


def title(img, t):
    a = min(1.0, (t - 0.4) / 0.9, (6.0 - t) / 0.8)
    if a <= 0:
        return img
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    A = int(255 * a)
    kw = dict(anchor="mm", direction="rtl", language="fa")
    d.text((W // 2, 540), TITLE, font=font(SANS, 210), fill=(255, 196, 120, A),
           stroke_width=8, stroke_fill=(20, 12, 6, A), **kw)
    d.text((W // 2, 730), SUBTITLE, font=font(SANS, 80), fill=(250, 240, 225, A),
           stroke_width=6, stroke_fill=(20, 12, 6, A), **kw)
    d.text((W // 2, 840), SERIES, font=font(SANS, 40), fill=(220, 210, 195, A),
           stroke_width=4, stroke_fill=(20, 12, 6, A), **kw)
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def card(t):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    a = min(1.0, t / 0.8)
    f = font(SANS, 80)
    lines = wrap(d, QUESTION, f, W - 180)
    y0 = H // 2 - 50 * (len(lines) - 1)
    c = int(255 * a)
    for k, ln in enumerate(lines):
        d.text((W // 2, y0 + k * 120), ln, font=f, fill=(c, c, c), anchor="mm", direction="rtl", language="fa")
    d.text((W // 2, y0 - 200), "؟", font=font(SANS, 150), fill=(int(255 * a), int(150 * a), int(60 * a)), anchor="mm")
    d.text((W // 2, H - 220), SERIES, font=font(SANS, 38), fill=(int(160 * a),) * 3, anchor="mm", direction="rtl", language="fa")
    return img


def encode(pattern, out, audio=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(out)


def main():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n_pic = int(END * FPS)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(SRC, "f_%04d.png"),
                    "-frames:v", str(n_pic), "-vf", f"scale={W}:{H}:flags=lanczos,vignette=PI/5",
                    "-q:v", "2", os.path.join(TMP, "u_%04d.jpg")], check=True)
    names = sorted(n for n in os.listdir(TMP) if n.startswith("u_"))
    total = len(names) + int(CARD * FPS)
    black = Image.new("RGB", (W, H))
    for i in range(total):
        t = i / FPS
        if i < len(names):
            img = Image.open(os.path.join(TMP, names[i])).convert("RGB")
            os.remove(os.path.join(TMP, names[i]))
            img = glow(img)
            if t < 6.5:
                img = title(img, t)
            fade = min(1.0, max(0.0, (END - t) / 0.8), max(0.0, t / 0.6))
            if fade < 1:
                img = Image.blend(black, img, fade)
        else:
            img = card(t - len(names) / FPS)
        img.save(os.path.join(TMP, f"n_{i:04d}.jpg"), quality=94)
        if i < len(names):
            subtitle(img, t)
        img.save(os.path.join(TMP, f"c_{i:04d}.jpg"), quality=94)
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, NAME + "_subs.mp4"))
    encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(OUT, NAME + "_clean.mp4"))
    for wav, suffix in (("fire_sfx.wav", "_sfx"), ("fire_mix.wav", "")):
        p = os.path.join(OUT, wav)
        if os.path.exists(p):
            encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, NAME + suffix + ".mp4"), p)
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
