"""Post for «۳۰ ثانیه» (1080x1920): motion graphics (the countdown, pop-up words, red pulse), Persian captions,
branding, the 4-second hook in front and the cliffhanger end (arrow to the long video).
    python3 post.py [--test 100,300]  ->  out/sec30_short.mp4"""
import math, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from captions import CAPTIONS, END, TITLE  # noqa: E402
from script import NAMES  # noqa: E402
from brand import overlay, prepend_hook, cliffhanger_end  # noqa: E402
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
W, H, FPS = 1080, 1920, 24
TMP, OUT = os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
KEY = {"Me": "arian", "Lena": "lena", "Man": "man"}
COL = {"arian": (140, 230, 140), "lena": (150, 200, 255), "man": (255, 200, 120)}
POPS = [(5.5, "گیر کرد!", (255, 225, 40)), (9.1, "پریدم پایین!", (255, 255, 255)), (12.7, "درومد!", (120, 255, 140)),
        (15.6, "بالا!", (120, 255, 140)), (19.4, "هلمون داد!", (255, 70, 60)), (22.7, "قطار!!", (255, 225, 40))]
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def font(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


def text(d, xy, s, size, fill, stroke=8, alpha=255):
    d.text(xy, s, font=font(size), fill=fill + (alpha,), anchor="mm", direction="rtl", language="fa",
           stroke_width=stroke, stroke_fill=(0, 0, 0, alpha))


def remaining(t):
    return max(3.0, 30.0 - t * 27.0 / END)


def graphics(img, t):
    d = ImageDraw.Draw(img, "RGBA")
    rem = remaining(t)
    sec = int(math.ceil(rem))
    tick = rem - math.floor(rem)                           # 1 -> 0 within each second
    red = sec <= 10
    pulse = 1.0 + 0.12 * max(0.0, tick - 0.75) / 0.25
    # red heartbeat vignette under ten seconds
    if red:
        a = int(70 * (0.5 + 0.5 * math.sin(t * 2 * math.pi * 2.0)))
        for i in range(22):
            d.rectangle((i * 2, i * 2, W - i * 2, H - i * 2), outline=(220, 0, 0, max(0, a - i * 3)), width=2)
    # the countdown pill
    cx, cy, s = W // 2, 250, pulse
    bw, bh = int(330 * s), int(120 * s)
    d.rounded_rectangle((cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2), radius=int(55 * s),
                        fill=(200, 20, 20, 230) if red else (15, 15, 20, 210), outline=(255, 255, 255, 255), width=5)
    text(d, (cx, cy), f"۰۰:{sec:02d}".translate(FA), int(78 * s), (255, 255, 255), stroke=0)
    d.text((cx + bw // 2 + 40, cy), "⏱", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60),
           fill=(255, 255, 255, 255), anchor="mm") if False else None
    # pop-up words: bounce in, hold, fade
    for t0, s_, col in POPS:
        u = t - t0
        if 0 <= u <= 1.6:
            sc_ = 1.0 + 0.6 * math.exp(-u * 9) * math.cos(u * 30) if u < 0.5 else 1.0
            al = int(255 * min(1.0, (1.6 - u) / 0.35))
            text(d, (W // 2, int(H * 0.42)), s_, int(130 * sc_), col, stroke=12, alpha=al)


def caption(img, t):
    cur = [c for c in CAPTIONS if c[0] <= t <= c[1] + 0.3]
    if not cur:
        return
    a, b, who, x = cur[-1]
    k = KEY[who]
    d = ImageDraw.Draw(img, "RGBA")
    text(d, (W // 2, int(H * 0.79)), NAMES[k], 46, COL[k], stroke=5)
    text(d, (W // 2, int(H * 0.83)), x, 64, (255, 255, 255), stroke=8)


def frame(t):
    i = min(int(round(t * FPS)), int(END * FPS) - 1)
    f = i + 1 - (1 - (i + 1) % 2)
    return Image.open(os.path.join(HERE, "frames", f"f_{f:04d}.png")).convert("RGB").resize((W, H), Image.LANCZOS)


def main():
    test = [int(v) for v in sys.argv[sys.argv.index("--test") + 1].split(",")] if "--test" in sys.argv else None
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n = int(END * FPS)
    for i in (test or range(n)):
        t = i / FPS
        img = frame(t).convert("RGBA")
        graphics(img, t)
        caption(img, t)
        img = img.convert("RGB")
        overlay(img, TITLE)
        sig = ImageDraw.Draw(img, "RGBA")              # AGETOBUDI STUDIO standard: small, same corner every video
        sig.text((W - 24, H - 22), "AN ORIGINAL PRODUCTION BY AGETOBUDI STUDIO",
                 font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20),
                 fill=(255, 255, 255, 150), anchor="rd", stroke_width=2, stroke_fill=(0, 0, 0, 120))
        img.save(os.path.join(TMP, f"c_{i:05d}.jpg"), quality=93)
    if test:
        for i in test:
            shutil.copy(os.path.join(TMP, f"c_{i:05d}.jpg"), os.path.join(OUT, f"test_{i:05d}.jpg"))
        return
    aud = os.path.join(OUT, "voice.wav")
    raw = os.path.join(TMP, "raw.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(TMP, "c_%05d.jpg"), "-i", aud,
                    "-shortest", "-c:v", "libx264", "-b:v", "10M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", raw],
                   check=True)
    hooked = os.path.join(TMP, "hook.mp4")
    prepend_hook(raw, 19.0, hooked, TITLE, "نجاتمون داد… بعد هلمون داد!", secs=4.0)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", hooked],
                               capture_output=True, text=True).stdout)
    out = os.path.join(OUT, "sec30_short.mp4")
    cliffhanger_end(hooked, dur - 0.1, out, text="به نظرت چی میشه؟", sub="جوابت رو کامنت کن… ادامه‌اش رو اینجا ببین", hold=4.0)
    tmp = os.path.join(TMP, "hq.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-c:v", "libx264", "-b:v", "10M", "-minrate", "10M",
                    "-maxrate", "10M", "-bufsize", "10M", "-x264-params", "nal-hrd=cbr", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", tmp], check=True)
    shutil.move(tmp, out)
    print(out)


if __name__ == "__main__":
    main()
