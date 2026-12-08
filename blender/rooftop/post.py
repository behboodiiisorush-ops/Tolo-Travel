"""Post for «پشت بام»: frames on twos -> 24 fps 1080x1920, Persian captions with the speaker's name, channel branding on
every frame, fade to black, the question card; then the 4-second hook (the push and the fall) in front of every version.
    out/roof_voice.mp4     voices + effects, captions
    out/roof_sfx.mp4       effects only, captions
    out/roof_captions.mp4  captions, no sound
    out/roof_clean.mp4     no captions, no sound
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from captions import LINES, NAMES, END, QUESTION, OPTIONS, TITLE, HOOK_T0  # noqa: E402
from brand import overlay as brand, CHANNEL, prepend_hook  # noqa: E402
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
CARD = 6.0
FR = os.environ.get("FR", "frames_real")          # realistic re-make (comic look banned 8 Dec)
SRC = os.path.join(HERE, FR)
TAG = "roof_real" if FR == "frames_real" else "roof"
TMP, OUT = os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COL = {"me": (40, 90, 200), "arian": (60, 150, 80), "leader": (190, 35, 40)}
HOOK_SUB = "دوستم هلم داد..."


def font(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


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


def captions(img, t):
    d = ImageDraw.Draw(img)
    cur = [ln for ln in LINES if ln[0] <= t <= ln[1] + 0.6]
    for a, e, who, text, _ in cur[-1:]:
        k = min(1.0, (t - a) / 0.15)
        y = int(H * 0.70)
        pill(d, W // 2, y - 105, NAMES[who], COL[who])
        draw_text(d, (W // 2, y), text, int(76 * (0.85 + 0.15 * k)))


def final_card(img, k):
    img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.65 * k)
    if k >= 0.05:
        d = ImageDraw.Draw(img)
        draw_text(d, (W // 2, 560), QUESTION, int(86 * (0.8 + 0.2 * k)), stroke=12)
        for i, (label, col) in enumerate(((OPTIONS[0], (30, 110, 200)), (OPTIONS[1], (200, 40, 45)))):
            y = 970 + i * 220
            d.rounded_rectangle((140, y - 80, W - 140, y + 80), radius=60, fill=col, outline=(255, 255, 255), width=8)
            fs = 54
            while fs > 34 and d.textlength(label, font=font(fs), direction="rtl", language="fa") > W - 300 - 190:
                fs -= 2
            d.text(((300 + W - 190) // 2, y), label, font=font(fs), fill=(255, 255, 255), anchor="mm",
                   direction="rtl", language="fa")
            d.ellipse((170, y - 45, 260, y + 45), fill=(255, 255, 255))
            d.text((215, y), "AB"[i], font=font(56), fill=col, anchor="mm")
        draw_text(d, (W // 2, 1480), "جوابت رو کامنت کن", 64, fill=(255, 230, 120), stroke=9)
        draw_text(d, (W // 2, 1640), CHANNEL, 40, fill=(230, 230, 230), stroke=6)
    return img


def encode(pattern, out, audio=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(out)


def main():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n_pic = int(END * FPS)
    seq = os.path.join(TMP, "seq")
    os.makedirs(seq)
    for i in range(1, n_pic + 1):
        nm = f"f_{i - (1 - i % 2):04d}.png"
        kick = os.path.join(HERE, "frames_kick", nm)          # (old comic film only) the re-rendered fight wins
        os.symlink(kick if FR == "frames" and os.path.exists(kick) else os.path.join(SRC, nm), os.path.join(seq, f"s_{i:04d}.png"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(seq, "s_%04d.png"),
                    "-frames:v", str(n_pic), "-vf", f"scale={W}:{H}:flags=lanczos,vignette=PI/6",
                    "-q:v", "2", os.path.join(TMP, "u_%04d.jpg")], check=True)
    names = sorted(n for n in os.listdir(TMP) if n.startswith("u_"))
    last = None
    total = len(names) + int(CARD * FPS)
    for i in range(total):
        t = i / FPS
        if i < len(names):
            img = Image.open(os.path.join(TMP, names[i])).convert("RGB")
            os.remove(os.path.join(TMP, names[i]))
            last = img
            clean = img.copy()
            captions(img, t)
        else:
            k = min(1.0, (t - END) / 0.8)
            img = final_card(last.copy(), k)
            clean = img.copy()
        brand(clean, TITLE).save(os.path.join(TMP, f"n_{i:04d}.jpg"), quality=94)
        brand(img, TITLE).save(os.path.join(TMP, f"c_{i:04d}.jpg"), quality=94)
    raw = {}
    for v, pat, audio in (("voice", "c", "voice.wav"), ("sfx", "c", "sfx.wav"), ("captions", "c", None),
                          ("clean", "n", None)):
        a = os.path.join(OUT, audio) if audio else None
        raw[v] = os.path.join(TMP, f"raw_{v}.mp4")
        encode(os.path.join(TMP, f"{pat}_%04d.jpg"), raw[v], a)
    for v, p in raw.items():                   # the 4-second hook in front (user rule, 7 Dec)
        prepend_hook(p, HOOK_T0, os.path.join(OUT, f"{TAG}_{v}.mp4"), TITLE, HOOK_SUB, secs=4.0)
        print(os.path.join(OUT, f"{TAG}_{v}.mp4"))
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
