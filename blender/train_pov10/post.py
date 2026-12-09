"""
Post-processing for «واگن آخر ۱۰ — رادیو» (vertical POV, the series' form): frames rendered on twos -> 24 fps, the
fisheye look of episodes 1-2, upscale to 1080x1920, the opening title, captions in the series style, the
channel branding on every frame (brand.overlay), the final question card with the credit.

    python3 post_pov.py   # frames/ + out/voice.wav, out/sfx.wav ->
                          #   out/last_wagon10_voice.mp4 (voices + effects, captions)
                          #   out/last_wagon10_sfx.mp4   (effects only, captions)
                          #   out/last_wagon10_captions.mp4 (captions, no sound)
                          #   out/last_wagon10_clean.mp4 (no captions, no sound)
"""
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, features

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "frames")
TMP = os.path.join(HERE, "post_tmp")
OUT = os.path.join(HERE, "out")
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS = 24
W, H = 1080, 1920
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from captions import CAPTIONS, CARD_SECONDS, END, NARRATION, NOTIFS, OPTIONS, QUESTION, TITLE  # noqa: E402
from brand import overlay as brand, CHANNEL  # noqa: E402

OPEN_T = 0.0
FILM = TITLE                       # «واگن آخر ۱۰ — رادیو»
HOOK_FRAME, HOOK_SUB = 1609, "عمو رحیم هنوز زنده‌ست…"   # the cover: the shadows at the water, Rahim in the boat
LAST = int(END * FPS)
SPEAKERS = {"Me": ("من", (60, 160, 80)), "Mom": ("مامان", (150, 40, 80)), "Lena": ("لنا", (210, 50, 45)),
            "Grandma": ("مامان‌بزرگ", (190, 30, 40)), "Rahim": ("عمو رحیم", (235, 120, 20))}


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
            if start in NARRATION:
                draw_text(d, (W // 2, int(H * 0.7)), text, int(72 * (0.85 + 0.15 * k)), stroke=10)
            else:
                name, col = SPEAKERS[who]
                y = int(H * 0.68)
                pill(d, W // 2, y - 105 - 50 * text.count("\n"), name, col)
                draw_text(d, (W // 2, y), text, int(76 * (0.85 + 0.15 * k)))
    for t0, t1, app, col, title, body in NOTIFS:          # the emergency alert, readable on top
        if t0 <= t <= t1:
            k = min(1.0, (t - t0) / 0.25, (t1 - t) / 0.25)
            y0 = int(170 - 300 * (1 - k))
            d.rounded_rectangle((60, y0, W - 60, y0 + 230), radius=40, fill=col, outline=(255, 255, 255), width=6)
            d.text((W // 2, y0 + 70), title, font=font(58), fill=(255, 255, 255), anchor="mm", direction="rtl",
                   language="fa")
            d.text((W // 2, y0 + 160), body, font=font(42), fill=(255, 240, 240), anchor="mm", direction="rtl",
                   language="fa")
    if t < OPEN_T:                      # (no opening title in this episode)
        black = Image.new("RGB", img.size, (0, 0, 0))
        k = min(1.0, max(0.0, (t - (OPEN_T - 0.7)) / 0.7))
        img = Image.blend(black, img, k)
        d2 = ImageDraw.Draw(img)
        a = min(1.0, t / 0.35) * (1 - k)
        if a > 0.02:
            col = tuple(int(c * a) for c in (255, 235, 150))
            draw_text(d2, (W // 2, H // 2 - 60), "همون شب...", int(120 * (0.92 + 0.08 * a)), fill=col, stroke=0)
    return brand(img, FILM)


def final_card(img, k):
    img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.6 * k)
    if k >= 0.05:
        d = ImageDraw.Draw(img)
        draw_text(d, (W // 2, 520), QUESTION, int(80 * (0.8 + 0.2 * k)), stroke=12)
        for i, (label, col) in enumerate(((OPTIONS[0], (30, 110, 200)), (OPTIONS[1], (200, 40, 45)))):
            y = 970 + i * 220
            d.rounded_rectangle((140, y - 80, W - 140, y + 80), radius=60, fill=col, outline=(255, 255, 255), width=8)
            fs = 54                           # shrink long answers so they never run under the A/B circle
            while fs > 34 and d.textlength(label, font=font(fs), direction="rtl", language="fa") > W - 300 - 190:
                fs -= 2
            d.text(((300 + W - 190) // 2, y), label, font=font(fs), fill=(255, 255, 255), anchor="mm",
                   direction="rtl", language="fa")
            d.ellipse((170, y - 45, 260, y + 45), fill=(255, 255, 255))
            d.text((215, y), "AB"[i], font=font(56), fill=col, anchor="mm")
        draw_text(d, (W // 2, 1480), "جوابت رو کامنت کن", 64, fill=(255, 230, 120), stroke=9)
        draw_text(d, (W // 2, 1640), CHANNEL, 40, fill=(230, 230, 230), stroke=6)   # no credit line (user rule)
    return brand(img, FILM)


def _job(n):
    i = int(n[2:7]) - 1                    # d_00001.png is frame index 0
    src = Image.open(os.path.join(TMP, n)).convert("RGB")
    overlay(src.copy(), i / FPS).save(os.path.join(TMP, f"c_{i:05d}.jpg"), quality=94)
    overlay(src, i / FPS, captions=False).save(os.path.join(TMP, f"k_{i:05d}.jpg"), quality=94)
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
                        f"lenscorrection=k1=0.22:k2=0.05:i=bilinear,scale={int(W * 1.2)}:{int(H * 1.2)}:flags=lanczos,"
                        f"crop={W}:{H}", "-q:v", "2", os.path.join(TMP, "d_%05d.jpg")], check=True)
    names = sorted(n for n in os.listdir(TMP) if n.startswith("d_"))
    with Pool(max(1, (os.cpu_count() or 2) - 1)) as pool:
        pool.map(_job, names, chunksize=8)
    i = len([n for n in os.listdir(TMP) if n.startswith("c_")])
    i = min(i, LAST)
    last = Image.open(os.path.join(FRAMES, sorted(os.listdir(FRAMES))[-1])).convert("RGB").resize((W, H))
    for j in range(CARD_SECONDS * FPS):
        card = final_card(last.copy(), min(1.0, j / 12))
        card.save(os.path.join(TMP, f"c_{LAST + j:05d}.jpg"), quality=94)
        card.save(os.path.join(TMP, f"k_{LAST + j:05d}.jpg"), quality=94)
    enc = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart"]
    cap, clean = os.path.join(OUT, "last_wagon10_captions.mp4"), os.path.join(OUT, "last_wagon10_clean.mp4")
    for pre, out in (("c", cap), ("k", clean)):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i",
                        os.path.join(TMP, pre + "_%05d.jpg")] + enc + [out], check=True)
        print(out)
    for wav, name in (("sfx.wav", "last_wagon10_sfx.mp4"), ("voice.wav", "last_wagon10_voice.mp4")):
        a = os.path.join(OUT, wav)
        if os.path.exists(a):
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", cap, "-i", a, "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", os.path.join(OUT, name)],
                           check=True)
            print(os.path.join(OUT, name))
    # hook cover first (the user's rule): the hook frame + the film's name, 1 s, with a real ElevenLabs hit
    from brand import hook_cover, prepend_cover
    cov = os.path.join(OUT, "wagon10_cover.png")
    src = Image.open(os.path.join(FRAMES, f"f_{HOOK_FRAME:04d}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
    hook_cover(src, FILM, HOOK_SUB).save(cov)
    hit = os.path.join(HERE, "el", "fx_hit.mp3")
    for v in ("last_wagon10_voice", "last_wagon10_sfx", "last_wagon10_captions", "last_wagon10_clean"):
        mp4 = os.path.join(OUT, v + ".mp4")
        if os.path.exists(mp4):
            raw = os.path.join(OUT, v + "_nocover.mp4")
            os.replace(mp4, raw)
            prepend_cover(raw, cov, mp4, 1.0, hit if v.endswith(("voice", "sfx")) and os.path.exists(hit) else None)
            os.remove(raw)
            print("cover:", mp4)


if __name__ == "__main__":
    main()
