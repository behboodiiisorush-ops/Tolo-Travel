"""Post for «واگن آخر ۶»: upscale (rendered on twos), episode title, Persian captions with the speaker's name
(my thoughts in light blue, no box), fade to black, question card.
    python3 post.py [--upto SECONDS]
    out/wagon6_full.mp4        captions + mix (voices, music, effects)
    out/wagon6_nocaptions.mp4  mix, no captions
    out/wagon6_silent.mp4      captions, no sound
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import CAPTIONS, SPEAKER_FA, END, QUESTION, TITLE  # noqa: E402
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
CARD = 4.0
SRC = os.path.join(HERE, "frames")
TMP, OUT = os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
COL = {"me": (140, 230, 140), "me_t": (150, 210, 255), "lena": (255, 170, 200), "rahim": (255, 205, 110),
       "mom_speaker": (255, 120, 110)}


def font(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


def wrap(d, text, f, maxw):
    out = []
    for para in text.split("\n"):
        words, cur = para.split(), ""
        for w in words:
            test = (cur + " " + w).strip()
            if d.textlength(test, font=f, direction="rtl", language="fa") > maxw and cur:
                out.append(cur)
                cur = w
            else:
                cur = test
        out.append(cur)
    return out


def caption(img, who, text):
    d = ImageDraw.Draw(img)
    f, fs = font(68), font(42)
    lines = wrap(d, text, f, W - 150)
    y = 1400 - 42 * (len(lines) - 1)
    d.text((W // 2, y - 78), SPEAKER_FA[who], font=fs, fill=COL[who], anchor="mm", direction="rtl", language="fa",
           stroke_width=6, stroke_fill=(0, 0, 0))
    fill = (215, 235, 255) if who == "me_t" else (255, 255, 255)
    for k, ln in enumerate(lines):
        d.text((W // 2, y + k * 86), ln, font=f, fill=fill, anchor="mm", direction="rtl", language="fa",
               stroke_width=8, stroke_fill=(0, 0, 0))


def title(img, t):
    a = min(1.0, t / 0.4) * min(1.0, max(0.0, (4.2 - t) / 0.6))
    if a <= 0:
        return
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.text((W // 2, 170), TITLE, font=font(74), fill=(255, 225, 160, int(255 * a)), anchor="mm", direction="rtl",
           language="fa", stroke_width=8, stroke_fill=(0, 0, 0, int(255 * a)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"))


def card(t):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    a = min(1.0, t / 0.8)
    f = font(80)
    lines = wrap(d, QUESTION, f, W - 160)
    y0 = H // 2 - 60 * (len(lines) - 1)
    c = int(255 * a)
    for k, ln in enumerate(lines):
        d.text((W // 2, y0 + k * 120), ln, font=f, fill=(c, c, c), anchor="mm", direction="rtl", language="fa")
    d.text((W // 2, y0 - 200), "؟", font=font(140), fill=(int(230 * a), int(40 * a), int(50 * a)), anchor="mm")
    return img


def encode(pattern, out, audio=None, frames=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    if frames:
        cmd += ["-frames:v", str(frames)]
    cmd += ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print("wrote", os.path.relpath(out, HERE))


def main():
    upto = float(sys.argv[sys.argv.index("--upto") + 1]) if "--upto" in sys.argv else None
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n_pic = int(END * FPS)
    if upto:
        n_pic = min(n_pic, int(upto * FPS))
    seq = os.path.join(TMP, "seq")             # rendered on twos (1, 3, 5 ...): each drawing held for two frames
    os.makedirs(seq)
    for i in range(1, n_pic + 1):
        src = os.path.join(SRC, f"f_{i - (1 - i % 2):04d}.png")
        if not os.path.exists(src):
            n_pic = i - 1
            break
        os.symlink(src, os.path.join(seq, f"s_{i:04d}.png"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(seq, "s_%04d.png"),
                    "-frames:v", str(n_pic), "-vf", f"scale={W}:{H}:flags=lanczos,vignette=PI/6",
                    "-q:v", "2", os.path.join(TMP, "u_%04d.jpg")], check=True)
    names = sorted(n for n in os.listdir(TMP) if n.startswith("u_"))
    full = not upto and n_pic >= int(END * FPS) - 2
    total = len(names) + (int(CARD * FPS) if full else 0)
    for i in range(total):
        t = i / FPS
        if i < len(names):
            img = Image.open(os.path.join(TMP, names[i])).convert("RGB")
            os.remove(os.path.join(TMP, names[i]))
            fade = min(1.0, max(0.0, (END - t) / 0.8))
            if fade < 1:
                img = Image.blend(Image.new("RGB", img.size), img, fade)
            title(img, t)
        else:
            img = card(t - len(names) / FPS)
        img.save(os.path.join(TMP, f"n_{i:04d}.jpg"), quality=94)
        if i < len(names):
            for a, b, who, text in CAPTIONS:
                if a <= t <= b + 0.15:
                    caption(img, who, text)
        img.save(os.path.join(TMP, f"c_{i:04d}.jpg"), quality=94)
    mix = os.path.join(OUT, "mix.wav")
    has = os.path.exists(mix)
    if upto or not full:
        encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "wagon6_preview.mp4"), mix if has else None)
    else:
        encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "wagon6_full.mp4"), mix if has else None)
        encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(OUT, "wagon6_nocaptions.mp4"), mix if has else None)
        encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "wagon6_silent.mp4"))
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
