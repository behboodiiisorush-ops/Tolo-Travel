"""Post for «تب رقص» (vertical 1080x1920): frames on twos -> 24 fps, upscale, a light night grade, Persian captions
with the speaker's name, the channel branding on every frame, the question card (Mom / Lena) over the frozen last
picture, then the 4-second hook in front of every version.
    python3 post.py [--test 100,500]
    out/dance_captions.mp4 (captions + sound)   out/dance_clean.mp4 (no captions)   + *_voice.mp4 once takes exist
"""
import os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from lines import LINES, NAMES, END, FPS, TITLE, QUESTION, OPTIONS, HOOK_T0  # noqa: E402
from brand import overlay, prepend_hook  # noqa: E402
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
W, H = 1080, 1920
CARD = 6.0
SRC, TMP, OUT = os.path.join(HERE, "frames"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COL = {"arian": (140, 230, 140), "lena": (150, 200, 255), "mom": (255, 190, 150), "conductor": (255, 220, 110),
       "green": (130, 230, 170), "pa": (255, 160, 60)}
HOOK_SUB = "فقط یکی رو می‌تونی بکشی این‌ور"
YY, XX = np.mgrid[0:H, 0:W]
VIGN = np.clip(1.15 - 0.45 * (((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2), 0.5, 1.0)[..., None]


def font(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


def grade(img):
    a = np.asarray(img).astype(np.float32) / 255.0
    a = np.clip((a - 0.5) * 1.08 + 0.5, 0, 1)
    L = a.mean(-1, keepdims=True)
    warm, cool = np.array([1.06, 1.0, 0.9]), np.array([0.86, 0.95, 1.12])
    a = a * (cool + (warm - cool) * L) * VIGN
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def src(i):
    f = i + 1 - (1 - (i + 1) % 2)                 # on twos: even frames repeat the odd one before
    return os.path.join(SRC, f"f_{f:04d}.png")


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


def caption(img, who, text, y, size=62):
    d = ImageDraw.Draw(img)
    cx = img.width // 2
    d.text((cx, y - 74), NAMES[who], font=font(int(size * 0.7)), fill=COL[who], anchor="mm", direction="rtl",
           language="fa", stroke_width=5, stroke_fill=(0, 0, 0))
    for k, ln in enumerate(wrap(d, text, size, img.width - 120)):
        d.text((cx, y + k * int(size * 1.3)), ln, font=font(size), fill=(255, 255, 255), anchor="mm", direction="rtl",
               language="fa", stroke_width=7, stroke_fill=(0, 0, 0))


def card(img, k):
    img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.72 * k)
    if k < 0.05:
        return img
    d = ImageDraw.Draw(img)
    top, size = int(H * 0.33), 84
    ls = wrap(d, QUESTION, size, W - 140)
    for j, ln in enumerate(ls):
        d.text((W // 2, top + j * int(size * 1.35)), ln, font=font(size), fill=(255, 255, 255), anchor="mm",
               direction="rtl", language="fa", stroke_width=9, stroke_fill=(0, 0, 0))
    y = top + len(ls) * int(size * 1.35) + 130
    bw = 400
    for i, (label, col) in enumerate(((OPTIONS[0], (60, 150, 90)), (OPTIONS[1], (200, 50, 50)))):
        cx = W // 2 + (bw // 2 + 30) * (1 if i == 0 else -1)
        d.rounded_rectangle((cx - bw // 2, y - 75, cx + bw // 2, y + 75), radius=60, fill=col, outline=(255, 255, 255),
                            width=7)
        d.text((cx, y), label, font=font(70), fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa")
    d.text((W // 2, y + 200), "جوابت رو کامنت کن", font=font(58), fill=(255, 230, 120), anchor="mm", direction="rtl",
           language="fa", stroke_width=7, stroke_fill=(0, 0, 0))
    return img


def encode(pattern, out, audio=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)


def main():
    test = [int(v) for v in sys.argv[sys.argv.index("--test") + 1].split(",")] if "--test" in sys.argv else None
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n = int(END * FPS)
    total = n + int(CARD * FPS)
    cache = {}
    for i in (test or range(total)):
        t = i / FPS
        p = src(min(i, n - 1))
        if p not in cache:
            cache.clear()
            cache[p] = grade(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS))
        img = cache[p].copy()
        if t < 0.6:
            img = Image.blend(Image.new("RGB", img.size), img, t / 0.6)
        if t >= END:
            img = card(img, min(1.0, (t - END) / 0.6))
        clean = img.copy()
        overlay(clean, TITLE)
        clean.save(os.path.join(TMP, f"n_{i:04d}.jpg"), quality=93)
        cur = [ln for ln in LINES if ln[0] <= t <= ln[1] + 0.35 and t < END]
        for a, b, who, text, _ in cur[-1:]:
            caption(img, who, text, int(H * 0.78))
        overlay(img, TITLE)
        img.save(os.path.join(TMP, f"c_{i:04d}.jpg"), quality=93)
        if i % 240 == 0:
            print("post", i, "/", total, flush=True)
    if test:
        for i in test:
            shutil.copy(os.path.join(TMP, f"c_{i:04d}.jpg"), os.path.join(OUT, f"test_{i:04d}.jpg"))
        return
    sfx, voice = os.path.join(OUT, "sfx.wav"), os.path.join(OUT, "voice.wav")
    jobs = [("dance_captions", "c", sfx), ("dance_clean", "n", sfx)]
    if os.path.exists(voice):
        jobs += [("dance_voice", "c", voice), ("dance_voice_clean", "n", voice)]
    for name, pat, audio in jobs:
        raw = os.path.join(TMP, name + "_raw.mp4")
        encode(os.path.join(TMP, f"{pat}_%04d.jpg"), raw, audio if os.path.exists(audio) else None)
        prepend_hook(raw, HOOK_T0, os.path.join(OUT, name + ".mp4"), TITLE, HOOK_SUB, secs=4.0)
        print(os.path.join(OUT, name + ".mp4"), flush=True)
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
