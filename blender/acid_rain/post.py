"""Post for «باران»: 1 s hook cover + 4 s hook (story 49.5–53.5 s) + «۵۰ ثانیه قبل…» + story + question card.
Logo top-left and the name top-right on every frame (brand.overlay).
    out/baran_sfx.mp4       captions + ElevenLabs effects        (out/baran_sfx.wav from sound.py)
    out/baran_silent.mp4    captions, no sound
    out/baran_clean.mp4     no captions, no sound  (for the user's own voices)
Story frames: frames/f_####.png (this chat) and out/film_pov/f_####.png (worker chats), 1..N.
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from captions import LINES, END, HEAD, HOOK, QUESTION, TITLE, FLASH, NAMES, COL  # noqa: E402
from brand import overlay, hook_cover  # noqa: E402
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
CARD = 5.0
SRCS = [os.path.join(HERE, "frames"), os.path.join(HERE, "out", "film_pov")]
TMP, OUT = os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COVER_FRAME, COVER_SUB = 1273, "یه دکمه… یه انتخاب"


def font(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


def frame(n):
    for d in SRCS:
        p = os.path.join(d, f"f_{n:04d}.png")
        if os.path.exists(p) and os.path.getsize(p) > 0:
            return Image.open(p).convert("RGB")
    raise FileNotFoundError(f"story frame {n} missing")


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f, direction="rtl", language="fa") > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = test
    lines.append(cur)
    return lines


def caption(img, who, text):
    d = ImageDraw.Draw(img)
    f, fs = font(66), font(42)
    lines = wrap(d, text, f, W - 160)
    y = 1430 - 42 * (len(lines) - 1)
    d.text((W // 2, y - 78), NAMES[who], font=fs, fill=COL[who], anchor="mm", direction="rtl", language="fa",
           stroke_width=6, stroke_fill=(0, 0, 0))
    for k, ln in enumerate(lines):
        d.text((W // 2, y + k * 84), ln, font=f, fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa",
               stroke_width=8, stroke_fill=(0, 0, 0))


def flash(img, t):
    a = max(0.0, min(1.0, t / 0.25, (1.9 - t) / 0.4))
    if a <= 0:
        return
    d = ImageDraw.Draw(img)
    c = int(255 * a)
    d.text((W // 2, 300), FLASH, font=font(78), fill=(c, c, c), anchor="mm", direction="rtl", language="fa",
           stroke_width=8, stroke_fill=(0, 0, 0))


def card(t, last):
    a = min(1.0, t / 0.8)
    img = ImageEnhance.Brightness(last).enhance(max(0.18, 1 - 0.82 * a))
    d = ImageDraw.Draw(img)
    c = int(255 * a)
    d.text((W // 2, 700), "؟", font=font(150), fill=(int(220 * a), int(40 * a), int(40 * a)), anchor="mm")
    y = 880
    for k, s in enumerate(QUESTION):
        for ln in wrap(d, s, font(84), W - 160):
            d.text((W // 2, y), ln, font=font(84), fill=(c, c, c), anchor="mm", direction="rtl", language="fa",
                   stroke_width=6, stroke_fill=(0, 0, 0))
            y += 115
    return overlay(img, TITLE)


def encode(pattern, out, audio=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-shortest"]
    cmd += ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(out)


def main():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP); os.makedirs(OUT, exist_ok=True)
    n_story = int(round(END * FPS))
    seq = []                                          # (story_frame or None, kind, t_in_part)
    seq += [(None, "cover", i / FPS) for i in range(FPS)]
    a, b = int(round(HOOK[0] * FPS)) + 1, int(round(HOOK[1] * FPS))
    seq += [(n, "hook", (n - a) / FPS) for n in range(a, b + 1)][:int(round((HOOK[1] - HOOK[0]) * FPS))]
    seq += [(n, "story", (n - 1) / FPS) for n in range(1, n_story + 1)]
    seq += [(None, "card", i / FPS) for i in range(int(CARD * FPS))]
    cov = hook_cover(frame(COVER_FRAME), TITLE, COVER_SUB)
    cov.save(os.path.join(OUT, "baran_cover.png"))
    last = None
    for i, (n, kind, t) in enumerate(seq):
        if kind == "cover":
            img = cov.copy()
        elif kind == "card":
            img = card(t, last)
        else:
            img = frame(n)
            if kind == "story":
                last = img.copy()
            overlay(img, TITLE)
        if kind == "story":
            flash(img, t)
        img.save(os.path.join(TMP, f"n_{i:05d}.jpg"), quality=95)
        if kind in ("story", "hook"):
            st = (n - 1) / FPS
            for a0, b0, who, text, _tag in LINES:
                if a0 <= st <= b0:
                    caption(img, who, text)
        img.save(os.path.join(TMP, f"c_{i:05d}.jpg"), quality=95)
    encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(OUT, "baran_silent.mp4"))
    encode(os.path.join(TMP, "n_%05d.jpg"), os.path.join(OUT, "baran_clean.mp4"))
    wav = os.path.join(OUT, "baran_sfx.wav")
    if os.path.exists(wav):
        encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(OUT, "baran_sfx.mp4"), wav)
    vwav = os.path.join(OUT, "baran_voice.wav")
    if os.path.exists(vwav):
        encode(os.path.join(TMP, "c_%05d.jpg"), os.path.join(OUT, "baran.mp4"), vwav)
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
