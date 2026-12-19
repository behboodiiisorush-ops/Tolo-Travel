"""Post for «صدای طبقه‌ی بالا»: frames were rendered on twos (odd frames, JPEG); upscaled to 1080x1920 with a
natural lens (no fisheye, user rule), the 4-s hook (the rip -> «آآآخ!») with the name big on it (brand.prepend_hook),
«تهران — ساعت ۱۲ شب» + night 1, a dip to black «شب سوم», the stairwell, the living room, the next night, then only
the question, then black.
Logo top-left, the name top-right on every frame (brand.overlay).  Captions in Persian (Vazirmatn).

    out/up_silent.mp4   captions, no sound          out/up_clean.mp4   no captions, no sound
    out/up_sfx.mp4      captions + effects          out/s8.mp4         captions + the user's voices + effects
"""
import json
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, features

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from captions import CAPTIONS, LINES, END, TITLE, QUESTION  # noqa: E402
from brand import overlay, prepend_hook  # noqa: E402

FRAMES = os.path.join(HERE, "frames")
TMP, OUT = os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS, W, H = 24, 1080, 1920
EV = json.load(open(os.path.join(HERE, "events.json")))
HOOK = (EV["rip"] - 1.6, EV["rip"] + 2.4)
HOOK_SUB = "هر شب ساعت ۱۲... از طبقه‌ی بالا این صدا میاد!"
CARD, BLACK = 5.0, 1.0
FLASH = "تهران — ساعت ۱۲ شب"
DIP = (EV["dip"], EV["n3"])                               # fade to black, «شب سوم», fade back in
NIGHT4 = EV["cut2"]                                       # «فردا شب»
SPEAKERS = {"Me": ("من", (40, 120, 210)), "Majid": ("مجید", (220, 120, 20)), "Nasrin": ("نسرین", (190, 40, 80))}
UNSEEN = {"Majid": ("صدای مرد طبقه‌ی بالا", (220, 120, 20)), "Nasrin": ("صدای زن طبقه‌ی بالا", (190, 40, 80))}
_pl = os.path.join(HERE, "voice", "placed.json")
if os.path.exists(_pl):                                   # the user's recording: real line times
    _p = json.load(open(_pl))
    CAPTIONS = [(_p[k][0], _p[k][1] + 0.3, who, text) for k, who, text in LINES if k in _p]


def font(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


def pill(d, cx, cy, text, color, size=44):
    f = font(size)
    l, t, r, b = d.textbbox((cx, cy), text, font=f, anchor="mm", direction="rtl", language="fa")
    d.rounded_rectangle((l - 30, t - 14, r + 30, b + 14), radius=(b - t) // 2 + 14, fill=color,
                        outline=(15, 15, 15), width=5)
    d.text((cx, cy), text, font=f, fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa")


def caption(img, st):
    d = ImageDraw.Draw(img)
    for a, b, who, text in CAPTIONS:
        if a <= st <= b:
            k = min(1.0, (st - a) / 0.15)
            y = int(H * 0.72)
            name, col = (UNSEEN if who in UNSEEN and (st < EV["open"] or st > EV["cut2"]) else SPEAKERS)[who]
            rows = text.split("\n")
            size = 60
            while size > 34 and max(d.textlength(r, font=font(size), direction="rtl", language="fa")
                                    for r in rows) > W - 110:
                size -= 2
            fz = font(int(size * (0.85 + 0.15 * k)))
            pill(d, W // 2, y - 105 - 48 * (len(rows) - 1), name, col)
            d.multiline_text((W // 2, y), "\n".join(rows), font=fz, fill=(255, 255, 255), anchor="mm", align="center",
                             direction="rtl", language="fa", stroke_width=9, stroke_fill=(15, 15, 15))


def title_at(img, text, a):
    if a > 0:
        c = int(255 * a)
        ImageDraw.Draw(img).text((W // 2, 330), text, font=font(78), fill=(c, c, c), anchor="mm",
                                 direction="rtl", language="fa", stroke_width=8, stroke_fill=(0, 0, 0))


def flash(img, t):
    title_at(img, FLASH, max(0.0, min(1.0, t / 0.25, (2.6 - t) / 0.4)))
    a, b = DIP
    k = max(0.0, min(1.0, (t - a) / 0.5, (b - t) / 0.5))       # the dip between night 1 and night 3
    if k > 0:
        img.paste(Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), k))
        ImageDraw.Draw(img).text((W // 2, H // 2), "شب سوم", font=font(96), fill=(int(255 * k),) * 3, anchor="mm",
                                 direction="rtl", language="fa", stroke_width=8, stroke_fill=(0, 0, 0))
    title_at(img, "فردا شب", max(0.0, min(1.0, (t - NIGHT4) / 0.25, (NIGHT4 + 2.6 - t) / 0.4)))


def card(last, t):
    a = min(1.0, t / 0.6)
    img = Image.blend(last, Image.new("RGB", last.size, (0, 0, 0)), 0.45 * a)
    d = ImageDraw.Draw(img)
    c = int(255 * a)
    d.multiline_text((W // 2, 1180), QUESTION, font=font(int(62 * (0.85 + 0.15 * a))), fill=(c, c, c), anchor="mm",
                     align="center", direction="rtl", language="fa", stroke_width=8, stroke_fill=(0, 0, 0))
    overlay(img, TITLE)
    if t > CARD:
        img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), min(1.0, (t - CARD) / 0.5))
    return img


def pipe(out):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                             "-movflags", "+faststart", out], stdin=subprocess.PIPE)


def mux(video, audio, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", audio, "-c:v", "copy", "-c:a", "aac", "-b:a",
                    "192k", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-shortest", "-movflags", "+faststart", out],
                   check=True)
    return out


def main():
    assert features.check("raqm")
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(os.path.join(TMP, "odd"))
    os.makedirs(OUT, exist_ok=True)
    n_story = int(round(END * FPS))
    odd = [f for f in range(1, n_story + 1, 2)]
    for k, f in enumerate(odd):
        os.symlink(os.path.join(FRAMES, f"f_{f:04d}.jpg"), os.path.join(TMP, "odd", f"o_{k:05d}.jpg"))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(TMP, "odd", "o_%05d.jpg"),
                    "-vf", f"scale={W}:{H}:flags=lanczos", "-q:v", "2", os.path.join(TMP, "d_%05d.jpg")], check=True)

    def frame(n):                     # story frame n (1-based) -> the odd frame at or before it
        return Image.open(os.path.join(TMP, f"d_{(n - 1) // 2 + 1:05d}.jpg")).convert("RGB")

    pc, pn = pipe(os.path.join(TMP, "b_silent.mp4")), pipe(os.path.join(TMP, "b_clean.mp4"))
    last = frame(n_story)
    for n in range(1, n_story + 1):
        t = (n - 1) / FPS
        img = frame(n)
        overlay(img, TITLE)
        flash(img, t)
        pn.stdin.write(img.tobytes())
        caption(img, t)
        pc.stdin.write(img.tobytes())
    for k in range(int((CARD + BLACK) * FPS)):
        img = card(last, k / FPS)
        pn.stdin.write(img.tobytes())
        pc.stdin.write(img.tobytes())
    for p in (pc, pn):
        p.stdin.close()
        p.wait()
    shutil.rmtree(os.path.join(TMP, "odd"))
    for f in os.listdir(TMP):
        if f.startswith("d_"):
            os.remove(os.path.join(TMP, f))
    body = [(os.path.join(TMP, "b_silent.mp4"), "up_silent.mp4"), (os.path.join(TMP, "b_clean.mp4"), "up_clean.mp4")]
    for wav, mp4 in (("up_story_sfx.wav", "up_sfx.mp4"), ("up_story_voice.wav", "up.mp4")):
        if os.path.exists(os.path.join(OUT, wav)):
            body.append((mux(os.path.join(TMP, "b_silent.mp4"), os.path.join(OUT, wav), os.path.join(TMP, "b_" + mp4)),
                         mp4))
    for b, mp4 in body:
        prepend_hook(b, HOOK[0], os.path.join(OUT, mp4), TITLE, HOOK_SUB, secs=HOOK[1] - HOOK[0])
        print(os.path.join(OUT, mp4))
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
