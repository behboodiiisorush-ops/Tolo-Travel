"""
Post for «پهلوان‌ها ۱»: frames (540x960, on twos) -> 24 fps 1080x1920, opening title, captions with the speaker's
name, channel branding on every frame (brand.overlay), the final question card.
    python3 post.py  ->  out/pahlevan1_voice.mp4, _sfx.mp4, _captions.mp4, _clean.mp4
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, features

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "frames")
TMP = os.path.join(HERE, "post_tmp")
OUT = os.path.join(HERE, "out")
FONT = os.path.join(HERE, "..", "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS = 24
W, H = 1080, 1920
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
from captions import CAPTIONS, CARD_SECONDS, END, OPTIONS, QUESTION, TITLE, FILM, NAMES  # noqa: E402
from brand import overlay as brand, CHANNEL  # noqa: E402

LAST = int(END * FPS)
COLORS = {"bahram": (40, 140, 70), "jafar": (220, 140, 20), "sadegh": (130, 90, 50), "shahrokh": (110, 40, 130)}
SPEAKERS = {k: (NAMES[k], COLORS[k]) for k in NAMES}


def font(size):
    return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)


def draw_text(d, xy, text, size, fill=(255, 255, 255), stroke=9, max_w=W - 90):
    while size > 30:
        l, t, r, b = d.multiline_textbbox(xy, text, font=font(size), anchor="mm", align="center", direction="rtl",
                                          language="fa", stroke_width=stroke, spacing=18)
        if r - l <= max_w:
            break
        size -= 3
    d.multiline_text(xy, text, font=font(size), fill=fill, anchor="mm", align="center", direction="rtl",
                     language="fa", stroke_width=stroke, stroke_fill=(15, 15, 15), spacing=18)


def pill(d, cx, cy, text, color, size=44):
    f = font(size)
    l, t, r, b = d.textbbox((cx, cy), text, font=f, anchor="mm", direction="rtl", language="fa")
    d.rounded_rectangle((l - 30, t - 14, r + 30, b + 14), radius=(b - t) // 2 + 14, fill=color, outline=(15, 15, 15),
                        width=5)
    d.text((cx, cy), text, font=f, fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa")


def overlay(img, t, captions=True):
    d = ImageDraw.Draw(img)
    if captions:
        current = [c for c in CAPTIONS if c[0] <= t <= c[1]]
        for start, end, who, text in current[-1:]:
            k = min(1.0, (t - start) / 0.15)
            name, col = SPEAKERS[who]
            y = int(H * 0.72)
            pill(d, W // 2, y - 105 - 50 * text.count("\n"), name, col)
            draw_text(d, (W // 2, y), text, int(70 * (0.85 + 0.15 * k)))
    if t < TITLE + 0.6:                 # title over the establishing shot
        a = min(1.0, t / 0.4) * (1 - max(0.0, (t - TITLE) / 0.6))
        if a > 0.02:
            col = tuple(int(c * a + 0 * (1 - a)) for c in (255, 220, 90))
            layer = img.copy()
            d2 = ImageDraw.Draw(layer)
            draw_text(d2, (W // 2, int(H * 0.42)), "پهلوان‌ها", 170, fill=(255, 215, 80), stroke=14)
            draw_text(d2, (W // 2, int(H * 0.42) + 170), "قسمت ۱: گودِ روغنی", 78, fill=(255, 255, 255), stroke=10)
            img = Image.blend(img, layer, a)
    return brand(img, FILM)


def final_card(img, k):
    img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.6 * k)
    if k >= 0.05:
        d = ImageDraw.Draw(img)
        draw_text(d, (W // 2, 520), QUESTION, int(80 * (0.8 + 0.2 * k)), stroke=12)
        for i, (label, col) in enumerate(((OPTIONS[0], (30, 110, 200)), (OPTIONS[1], (200, 40, 45)))):
            y = 970 + i * 220
            d.rounded_rectangle((140, y - 80, W - 140, y + 80), radius=60, fill=col, outline=(255, 255, 255), width=8)
            d.text((W // 2 + 30, y), label, font=font(54), fill=(255, 255, 255), anchor="mm", direction="rtl",
                   language="fa")
            d.ellipse((170, y - 45, 260, y + 45), fill=(255, 255, 255))
            d.text((215, y), "AB"[i], font=font(56), fill=col, anchor="mm")
        draw_text(d, (W // 2, 1480), "جوابت رو کامنت کن", 64, fill=(255, 230, 120), stroke=9)
        draw_text(d, (W // 2, 1640), CHANNEL, 40, fill=(230, 230, 230), stroke=6)   # no credit line (user rule)
    return brand(img, FILM)


def _job(n):
    i = int(n[2:7]) - 1                    # d_00001.png is frame index 0
    src = Image.open(os.path.join(TMP, n)).convert("RGB")
    overlay(src.copy(), i / FPS).save(os.path.join(TMP, f"c_{i:05d}.png"))
    overlay(src, i / FPS, captions=False).save(os.path.join(TMP, f"k_{i:05d}.png"))
    os.remove(os.path.join(TMP, n))


def main():
    """resumable: keeps post_tmp/ (drawn frames survive a restart of the machine)"""
    from multiprocessing import Pool
    assert features.check("raqm"), "Pillow needs raqm for Persian text"
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    started = any(n.startswith(("c_", "d_")) for n in os.listdir(TMP))
    if not started:
        seq = os.path.join(TMP, "seq")
        os.makedirs(seq, exist_ok=True)
        for i in range(1, LAST + 1):          # rendered on twos: each drawing held for two frames
            p_ = os.path.join(seq, f"s_{i:04d}.png")
            if not os.path.lexists(p_):
                os.symlink(os.path.join(FRAMES, f"f_{i - (1 - i % 2):04d}.png"), p_)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i",
                        os.path.join(seq, "s_%04d.png"), "-vf",
                        f"scale={W}:{H}:flags=lanczos", os.path.join(TMP, "d_%05d.png")], check=True)
    names = sorted(n for n in os.listdir(TMP) if n.startswith("d_"))
    with Pool(max(1, (os.cpu_count() or 2) - 1)) as pool:
        pool.map(_job, names, chunksize=8)
    i = len([n for n in os.listdir(TMP) if n.startswith("c_")])
    i = min(i, LAST)
    last = Image.open(os.path.join(FRAMES, sorted(os.listdir(FRAMES))[-1])).convert("RGB").resize((W, H))
    for j in range(CARD_SECONDS * FPS):
        card = final_card(last.copy(), min(1.0, j / 12))
        card.save(os.path.join(TMP, f"c_{LAST + j:05d}.png"))
        card.save(os.path.join(TMP, f"k_{LAST + j:05d}.png"))
    enc = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart"]
    cap, clean = os.path.join(OUT, "pahlevan1_captions.mp4"), os.path.join(OUT, "pahlevan1_clean.mp4")
    for pre, out in (("c", cap), ("k", clean)):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i",
                        os.path.join(TMP, pre + "_%05d.png")] + enc + [out], check=True)
        print(out)
    for wav, name in (("sfx.wav", "pahlevan1_sfx.mp4"), ("voice.wav", "pahlevan1_voice.mp4")):
        a = os.path.join(OUT, wav)
        if os.path.exists(a):
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", cap, "-i", a, "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", os.path.join(OUT, name)],
                           check=True)
            print(os.path.join(OUT, name))


if __name__ == "__main__":
    main()
