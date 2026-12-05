"""Post for «هتل هزار اتاق»: frames (on twos, 540x960) -> 1080x1920, place stamps, red title, Persian captions
(Vazirmatn + raqm), my notes on screen, the invitation insert, black + question card; sound from out/mix.wav.
    python3 post.py [--upto SECONDS]  -> out/hotel_full.mp4, out/hotel_nocaptions.mp4, out/hotel_silent.mp4"""
import os, sys, glob, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
from captions import NAMES, TITLE, QUESTION
from timing import W, LINES_REAL, BEATS_REAL as B, PARTS_REAL as P, END_REAL as END
F = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
WD, HT, FPS = 1080, 1920, 12
CARD = 4.0
UPTO = float(sys.argv[sys.argv.index("--upto") + 1]) if "--upto" in sys.argv else END + CARD


def font(s):
    return ImageFont.truetype(F, s, layout_engine=ImageFont.Layout.RAQM)


def text_layer(lines, y, size, fill=(255, 255, 255, 255), stroke=6, sfill=(0, 0, 0, 255), anchor="ma", x=WD // 2, gap=1.25):
    im = Image.new("RGBA", (WD, HT), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, (tx, sz, col) in enumerate(lines):
        d.text((x, y), tx, font=font(sz), fill=col, anchor=anchor, direction="rtl", language="fa",
               stroke_width=stroke, stroke_fill=sfill)
        y += int(sz * gap)
    return im


def wrap(tx, sz, maxw=960):
    f, out, cur = font(sz), [], ""
    for w in tx.split(" "):
        t = (cur + " " + w).strip()
        if f.getlength(t, direction="rtl", language="fa") > maxw and cur:
            out.append(cur)
            cur = w
        else:
            cur = t
    return out + [cur]


LAY = []        # (t0, t1, image, fade seconds, is_caption)
for a, b, who, tx, _ in LINES_REAL:
    thought = who == "me_t"
    rows = [(NAMES[who], 40, (255, 214, 120, 255) if not thought else (150, 215, 255, 255))]
    rows += [(r, 58, (255, 255, 255, 255) if not thought else (225, 240, 255, 255)) for r in wrap(tx, 58)]
    LAY.append((a - 0.05, b + 0.25, text_layer(rows, 1500 - 36 * (len(rows) - 2), 58), 0.12, True))
LAY.append((0.4, 3.6, text_layer([("اتاق ۱۹۹ — نیمه‌شب", 52, (255, 255, 255, 255))], 150, 52), 0.4, False))
LAY.append((P["arrive"][0] + 0.6, P["arrive"][0] + 4.2, text_layer([("لابی — چند ساعت قبل", 52, (255, 255, 255, 255))], 150, 52), 0.4, False))
LAY.append((B["door199"] + 0.3, B["door199"] + 3.3, text_layer([("اتاق ۱۹۹", 52, (255, 255, 255, 255))], 150, 52), 0.4, False))
title = text_layer([(TITLE, 150, (215, 20, 25, 255))], 780, 150, stroke=10)
LAY.append((B["title"], P["hook"][1] + 0.2, title, 0.25, False))
# the invitation in my hand (insert, bottom left) over the first seconds of the lobby
inv = Image.open(os.path.join(HERE, "textures", "invitation.png")).convert("RGBA").resize((432, 624), Image.LANCZOS)
inv = inv.rotate(7, expand=True, resample=Image.BICUBIC)
ins = Image.new("RGBA", (WD, HT), (0, 0, 0, 0))
ins.alpha_composite(inv, (70, 1000 - 180))
LAY.append((P["arrive"][0] + 0.3, LINES_REAL[2][1] + 0.6, ins, 0.5, False))
# my notes during the trial (they stay until the lights go)
NOTES = [(66.4, "۱. کفش خیس — شاهرخ"), (69.6, "۲. نقاب‌دار کجا بود؟"), (72.4, "۳. دستکش — دکتر النا"), (75.6, "۴. جعفر و کلید ۱۹۹")]
for k, (ts, tx) in enumerate(NOTES):
    LAY.append((W(ts) + 0.4, B["thunder"], text_layer([(tx, 46, (255, 240, 170, 255))], 250 + k * 70, 46, anchor="ra", x=WD - 50,
                                                        stroke=5), 0.4, False))
for k, (ts, tx) in enumerate(NOTES + [(90.6, "۵. سایهٔ دوم — کلاه یا مو؟")]):
    LAY.append((W(97.0) + 0.3 + k * 0.9, B["black"], text_layer([(tx, 46, (255, 240, 170, 255))], 250 + k * 70, 46, anchor="ra",
                                                                 x=WD - 50, stroke=5), 0.4, False))
qrows = [(r, 92, (255, 255, 255, 255)) for r in wrap(QUESTION, 92, 940)]
question = text_layer(qrows, 860 - 60 * (len(qrows) - 1), 92, stroke=0)
BLACK = Image.new("RGBA", (WD, HT), (0, 0, 0, 255))
LIFT = [min(255, int(255 * (v / 255) ** 0.78 * 1.06)) for v in range(256)] * 3


def ramp(t, a, b, fd):
    return max(0.0, min(1.0, (t - a) / fd, (b - t) / fd)) if a <= t <= b else 0.0


def faded(im, k):
    if k >= 0.999:
        return im
    o = im.copy()
    o.putalpha(o.getchannel("A").point(lambda v: int(v * k)))
    return o


frames = sorted(glob.glob("frames/f_*.png"))
nums = {int(os.path.basename(f)[2:6]): f for f in frames}
total = int(round(min(UPTO, END + CARD) * FPS))


def run(out, captions, audio):
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WD}x{HT}", "-r", str(FPS), "-i", "-"]
    if audio:
        cmd += ["-i", "out/mix.wav", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "24", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last = None
    for i in range(total):
        t = i / FPS
        f = nums.get(2 * i + 1)
        if t >= END or f is None:
            base = last.copy() if (last is not None and t < END) else BLACK.copy()
        else:
            base = Image.open(f).convert("RGB").resize((WD, HT), Image.LANCZOS)
            if t >= P["hook"][1] and not (B["thunder"] + 0.6 <= t < B["power"]):
                base = base.point(LIFT)               # the lobby renders dark: lift the shadows a little
            base = base.convert("RGBA")
            last = base
        kb = max(ramp(t, B["title"] + 1.2, P["hook"][1] + 0.01, 1.2) if t < P["hook"][1] else 0.0,     # the opening fades out
                 min(1.0, max(0.0, (t - B["black"]) / 0.8)))                                           # the end
        if t < P["hook"][1] and t >= B["title"] + 1.2:
            kb = min(1.0, (t - B["title"] - 1.2) / 1.2)
        if kb > 0:
            base.alpha_composite(faded(BLACK, kb))
        for a, b, im, fd, cap in LAY:
            if cap and not captions:
                continue
            k = ramp(t, a, b, fd)
            if k > 0:
                base.alpha_composite(faded(im, k))
        if t >= END:
            base.alpha_composite(faded(question, min(1.0, (t - END) / 0.6)))
        p.stdin.write(base.convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
    print("wrote", out)


os.makedirs("out", exist_ok=True)
run("out/hotel_full.mp4", True, True)
if "--upto" not in sys.argv:
    run("out/hotel_nocaptions.mp4", False, True)
    run("out/hotel_silent.mp4", True, False)
