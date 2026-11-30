"""Post for «روستای مه»: upscale 540x960 -> 1080x1920, Persian captions, name + logo, question card.
    out/vl_captions.mp4   captions, no sound
    out/vl_clean.mp4      no captions, no sound
    out/vl_sfx.mp4        captions + ElevenLabs effects only        (out/vl_sfx.wav from sound.py)
    out/vl_voice.mp4      captions + voices + effects               (out/vl_voice.wav from sound.py)
"""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from captions import LINES, END, QUESTION, TITLE  # noqa: E402
from brand import overlay  # noqa: E402
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
CARD = 5.0
SRC = os.path.join(HERE, "frames")
TMP, OUT = os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
NAMES = {"me": "من", "arian": "آرین", "kazemi": "پیرمرد", "villagers": "روستایی‌ها", "arian_z": "آرین"}
COL = {"me": (255, 230, 90), "arian": (140, 200, 255), "kazemi": (255, 90, 80), "villagers": (255, 90, 80),
       "arian_z": (255, 90, 80)}


HOOK_FRAME, HOOK_SUB = 625, "تو مال اینجا نیستی…"   # hook cover (the old man turns: milky eyes)


def font(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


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
    f, fs = font(72), font(44)
    lines = wrap(d, text, f, W - 140)
    y = 1400 - 45 * (len(lines) - 1)
    d.text((W // 2, y - 80), NAMES[who], font=fs, fill=COL[who], anchor="mm", direction="rtl", language="fa",
           stroke_width=6, stroke_fill=(0, 0, 0))
    for k, ln in enumerate(lines):
        d.text((W // 2, y + k * 90), ln, font=f, fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa",
               stroke_width=9, stroke_fill=(0, 0, 0))


def card(t):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    a = min(1.0, t / 0.8)
    c = int(255 * a)
    q = [s.replace("👻", "").replace("😂", "").strip() for s in QUESTION]
    d.text((W // 2, 640), "؟", font=font(150), fill=(int(230 * a), int(40 * a), int(50 * a)), anchor="mm")
    y = 820
    for k, s in enumerate(q):
        f = font(80 if k == 0 else 62)
        for ln in wrap(d, s, f, W - 160):
            col = (c, c, c) if k == 0 else (int(255 * a), int(90 * a), int(90 * a))
            d.text((W // 2, y), ln, font=f, fill=col, anchor="mm", direction="rtl", language="fa")
            y += 105
        y += 50
    overlay(img, TITLE)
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
    os.makedirs(TMP); os.makedirs(OUT, exist_ok=True)
    n_pic = int(END * FPS)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(SRC, "f_%04d.png"),
                    "-frames:v", str(n_pic), "-vf", f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6,vignette=PI/6",
                    "-q:v", "2", os.path.join(TMP, "u_%04d.jpg")], check=True)
    names = sorted(n for n in os.listdir(TMP) if n.startswith("u_"))
    total = len(names) + int(CARD * FPS)
    for i in range(total):
        t = i / FPS
        if i < len(names):
            img = Image.open(os.path.join(TMP, names[i])).convert("RGB")
            os.remove(os.path.join(TMP, names[i]))
            overlay(img, TITLE)
        else:
            img = card(t - len(names) / FPS)
        img.save(os.path.join(TMP, f"n_{i:04d}.jpg"), quality=95)
        for a, b, who, text in LINES:
            if a <= t <= b and i < len(names):
                caption(img, who, text)
        img.save(os.path.join(TMP, f"c_{i:04d}.jpg"), quality=95)
    encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, "vl_captions.mp4"))
    encode(os.path.join(TMP, "n_%04d.jpg"), os.path.join(OUT, "vl_clean.mp4"))
    for name in ("vl_sfx", "vl_voice"):
        wav = os.path.join(OUT, name + ".wav")
        if os.path.exists(wav):
            encode(os.path.join(TMP, "c_%04d.jpg"), os.path.join(OUT, name + ".mp4"), wav)
    shutil.rmtree(TMP, ignore_errors=True)
    # hook cover first (the user's rule): the old man + the film's name, 1 s, with the real ElevenLabs hit
    from brand import hook_cover, prepend_cover
    cov = os.path.join(OUT, "vl_cover.png")
    hook_cover(Image.open(os.path.join(SRC, f"f_{HOOK_FRAME:04d}.png")).convert("RGB").resize((W, H), Image.LANCZOS),
               TITLE, HOOK_SUB).save(cov)
    for v in ("vl_voice", "vl_sfx", "vl_captions", "vl_clean"):
        mp4 = os.path.join(OUT, v + ".mp4")
        if os.path.exists(mp4):
            raw = os.path.join(OUT, v + "_nocover.mp4")
            os.replace(mp4, raw)
            prepend_cover(raw, cov, mp4, 1.0, os.path.join(HERE, "el", "hit.mp3") if v in ("vl_voice", "vl_sfx") else None)


if __name__ == "__main__":
    main()
