"""German vertical Short (1080x1920) of «Flug ohne Wiederkehr», laid out like flight/post_short_f.py: the graded fisheye
POV cropped to the middle, the same frame blurred and darkened behind it, the German heading above, German captions
below (left-to-right, one or two rows at a time), the German question card, branding (moving logo) on every frame.
Frames are streamed from the rendered parts (out/partf_XX.mp4 of the Persian film) — nothing is written to disk.
    FLIGHT=<flight dir> python3 post_short_de.py [--from 29.3] [--test 900,2000]
    -> out/de_short.mp4 (German voices + effects, captions), out/de_short_clean.mp4 (no captions)"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
FLIGHT = os.environ.get("FLIGHT", os.path.join(HERE, "..", "flight"))
sys.path.insert(0, FLIGHT)
sys.path.insert(1, os.path.join(FLIGHT, "..", "ep1"))
sys.path.insert(2, os.path.join(FLIGHT, "..", "..", "brand"))
import post_f  # noqa: E402
from post_f import END, FPS  # noqa: E402
import beats as B  # noqa: E402
import post1  # noqa: E402
from post1 import font  # noqa: E402
import brand  # noqa: E402
from lines_de import TITLE, SERIES, QUESTION_TEXT, NAMES  # noqa: E402
from lines_f import LINES as LINES_FA, QUESTION  # noqa: E402
from lines_de import DE  # noqa: E402
VW, VH = 1080, 1920
CW = 1200
PW, PH = VW, int(1080 * VW / CW)
PY = (VH - PH) // 2 - 40
W, H = 1920, 1080
TM = json.load(open(os.path.join(HERE, "timing_de.json")))
LINES = [(TM[fn][0], TM[fn][1], who, DE[fn][0], fn) for a, b, who, text, fn in LINES_FA]
PARTS = [(591 + 590 * k, os.path.join(FLIGHT, "out", f"partf_{k + 2:02d}.mp4")) for k in range(6)]   # parts 02..07


def tl(d, s, f):
    return d.textlength(s, font=f)


def wrap(d, text, size, width):
    f, lines, cur = font(size), [], ""
    for w in text.split():
        s = (cur + " " + w).strip()
        if tl(d, s, f) > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = s
    return lines + [cur]


def chunks(text, size=62, width=VW - 120):
    """Pieces of at most two caption rows, split at sentence ends where possible."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    out = []
    for part in [p.strip() for p in text.replace("... ", "...|").replace(". ", ".|").replace("! ", "!|")
                 .replace("? ", "?|").split("|") if p.strip()]:
        if out and len(wrap(d, out[-1] + " " + part, size, width)) <= 2:
            out[-1] += " " + part
            continue
        rows = wrap(d, part, size, width)
        for k in range(0, len(rows), 2):
            out.append(" ".join(rows[k:k + 2]))
    return out


def vertical(img):
    x0 = (img.width - CW) // 2
    pic = img.crop((x0, 0, x0 + CW, 1080)).resize((PW, PH), Image.LANCZOS)
    bg = img.resize((int(img.width * VH / img.height), VH), Image.BILINEAR)
    bx = (bg.width - VW) // 2
    bg = bg.crop((bx, 0, bx + VW, VH)).filter(ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    bg.paste(pic, (0, PY))
    d = ImageDraw.Draw(bg)
    d.rectangle((0, PY - 3, VW, PY), fill=(0, 0, 0))
    d.rectangle((0, PY + PH, VW, PY + PH + 3), fill=(0, 0, 0))
    return bg


def brand_de(img, t):
    """Only the German title, left-to-right at the top right. No logo and no channel name: the German version goes on
    another channel (the user, 2026-12-07)."""
    m = 34
    ImageDraw.Draw(img).text((VW - m, m + 52), TITLE, font=brand._font(64), fill=(255, 255, 255), anchor="rm",
                             stroke_width=6, stroke_fill=(0, 0, 0))


def heading(img, t):
    if t < QUESTION[0]:
        ImageDraw.Draw(img).text((VW // 2, PY - 90), SERIES, font=font(64), fill=(255, 205, 205), anchor="mm",
                                 stroke_width=5, stroke_fill=(0, 0, 0))


def question(img, t):
    q0 = QUESTION[0]
    if t < q0:
        return
    al = min(1.0, (t - q0) / 0.5)
    c = int(255 * al)
    d = ImageDraw.Draw(img)
    ls = wrap(d, QUESTION_TEXT, 88, VW - 140)
    for k, ln in enumerate(ls):
        d.text((VW // 2, VH // 2 + (k - (len(ls) - 1) / 2) * 116), ln, font=font(88),
               fill=(c, int(c * 0.2), int(c * 0.2)), anchor="mm", stroke_width=int(7 * al), stroke_fill=(0, 0, 0))


def caption(img, who, text, a, b, t):
    cs = chunks(text)
    tot = sum(len(c) for c in cs)
    x, k = (t - a) / max(0.01, b - a) * tot, 0
    for k, c in enumerate(cs):
        x -= len(c)
        if x < 0:
            break
    d = ImageDraw.Draw(img)
    y = PY + PH + 90
    d.text((VW // 2, y), NAMES[who], font=font(44), fill=post_f.post1.COL[who], anchor="mm", stroke_width=5,
           stroke_fill=(0, 0, 0))
    for r, ln in enumerate(wrap(d, cs[k], 62, VW - 120)):
        d.text((VW // 2, y + 85 + 82 * r), ln, font=font(62), fill=(255, 255, 255), anchor="mm", stroke_width=7,
               stroke_fill=(0, 0, 0))


def source(i0, i1):
    """Graded-ready 1920x1080 fisheye frames i0..i1-1 (film frame i = rendered frame i+1), streamed from the parts."""
    lst = os.path.join(HERE, "out", "parts_de.txt")
    first = [p for p in PARTS if p[0] <= i0 + 1][-1]
    with open(lst, "w") as f:
        for s, p in PARTS:
            if s >= first[0]:
                f.write(f"file '{p}'\n")
    vf = (f"trim=start_frame={i0 + 1 - first[0]},setpts=PTS-STARTPTS,scale=2286:1286:flags=lanczos,"
          f"lenscorrection=k1=0.15:k2=0.03:i=bilinear,crop={W}:{H}")
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf", vf, "-frames:v",
                           str(i1 - i0), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    for i in range(i0, i1):
        buf = pr.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            buf = None
        yield i, (Image.fromarray(np.frombuffer(buf, np.uint8).reshape(H, W, 3)) if buf else Image.new("RGB", (W, H)))
    pr.stdout.close()
    pr.wait()


def encoder(path, t0):
    mix = os.path.join(HERE, "out", "de_mix.wav")
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}",
                             "-r", str(FPS), "-i", "-", "-ss", str(t0), "-i", mix, "-af", "afade=t=in:d=0.25",
                             "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-shortest",
                             "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
                             "-movflags", "+faststart", path], stdin=subprocess.PIPE)


def frame(t, img):
    """As post_f.frame: grade, a white flash then black at the impact, red pulses on the hits."""
    img = Image.new("RGB", (W, H)) if t >= B.T_IMPACT else post1.grade(img)
    u = t - B.T_IMPACT
    if -0.35 <= u < 0.0:
        img = Image.blend(img, Image.new("RGB", img.size, (255, 255, 255)), (u + 0.35) / 0.35)
    for t1 in (B.T_PUNCH, B.T_TACKLE):
        v = t - t1
        if 0 <= v < 0.3:
            img = Image.blend(img, Image.new("RGB", img.size, (160, 0, 0)), 0.22 * (1 - v / 0.3))
    return img


def render(i, t, img):
    img = frame(t, img)
    v = vertical(img)
    heading(v, t)
    question(v, t)
    brand_de(v, t)
    c = v.copy()
    for a, b, who, text, _ in LINES:
        if a <= t <= b and t < QUESTION[0]:
            caption(c, who, text, a, b, t)
    return v, c


def main():
    t0 = float(sys.argv[sys.argv.index("--from") + 1]) if "--from" in sys.argv else 29.3
    i0, n = int(round(t0 * FPS)), int(END * FPS)
    if "--test" in sys.argv:
        for f in [int(v) for v in sys.argv[sys.argv.index("--test") + 1].split(",")]:
            for i, img in source(f, f + 1):
                v, c = render(i, i / FPS, img)
                c.save(os.path.join(HERE, "out", f"de_test_{i:04d}.jpg"), quality=90)
        return
    outs = [encoder(os.path.join(HERE, "out", "de_short.mp4"), t0),
            encoder(os.path.join(HERE, "out", "de_short_clean.mp4"), t0)]
    for i, img in source(i0, n):
        v, c = render(i, i / FPS, img)
        outs[0].stdin.write(c.tobytes())
        outs[1].stdin.write(v.tobytes())
        if i % 200 == 0:
            print("short", i, "/", n, flush=True)
    for p in outs:
        p.stdin.close()
        p.wait()
    print("done")


if __name__ == "__main__":
    main()
