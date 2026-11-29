"""CCTV look for the feeds + the phone frame around the parking clip.  Every film frame gets a file (the renders
are on twos), JPEG to keep the repo small.

    python3 post_feed.py parking | 4 | 5 | stills
"""
import os
import random
import shutil
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FEED = os.path.join(HERE, "feeds")
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
sys.path.insert(0, HERE)


def cctv(im, label, stamp, seed):
    r = random.Random(seed)
    im = im.convert("L").convert("RGB")
    im = ImageEnhance.Contrast(im).enhance(1.25)
    im = ImageEnhance.Brightness(im).enhance(1.1)
    w, h = im.size
    px = im.load()
    for _ in range(w * h // 9):
        x, y = r.randrange(w), r.randrange(h)
        v = px[x, y][0] + r.randint(-28, 28)
        v = max(0, min(255, v))
        px[x, y] = (v, v, v)
    d = ImageDraw.Draw(im)
    for y in range(0, h, 3):
        d.line([(0, y), (w, y)], fill=(0, 0, 0), width=1) if r.random() < 0.0 else None
    f = ImageFont.truetype(FONT, max(10, h // 16))
    d.text((8, 6), label, font=f, fill=(235, 235, 235))
    d.text((w - 8, 6), stamp, font=f, fill=(235, 235, 235), anchor="ra")
    d.ellipse([w - 18, h - 18, w - 8, h - 8], fill=(220, 30, 30))
    return im


def fill_twos(files):
    """{frame: path} for odd frames -> list over every frame (even = previous odd)."""
    fs = sorted(files)
    out = []
    for f in range(fs[0], fs[-1] + 2):
        src = files.get(f) or files.get(f - 1) or out[-1][1]
        out.append((f, src))
    return out


def run_seq(raw, dst, label, stamp_fn, phone=False, k0=0):
    os.makedirs(dst, exist_ok=True)
    files = {int(n[2:6]): os.path.join(raw, n) for n in os.listdir(raw) if n.endswith(".png")}
    for k, (f, src) in enumerate(fill_twos(files)):
        im = cctv(Image.open(src), label, stamp_fn(k), f)
        if phone:
            W, H = 540, 1170
            ph = Image.new("RGB", (W, H), (0, 0, 0))
            vid = im.resize((W, int(W * im.size[1] / im.size[0])))
            ph.paste(vid, (0, (H - vid.size[1]) // 2))
            d = ImageDraw.Draw(ph)
            y = (H + vid.size[1]) // 2 + 30
            d.line([(30, y), (W - 30, y)], fill=(90, 90, 90), width=4)
            d.line([(30, y), (30 + (W - 60) * k / max(1, len(files) * 2), y)], fill=(230, 230, 230), width=4)
            im = ph
        im.save(os.path.join(dst, f"f_{k0 + k:05d}.jpg"), quality=82)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "parking":
        run_seq(os.path.join(FEED, "parking_raw"), os.path.join(FEED, "parking"), "CAM 07   B2",
                lambda k: f"02:13:{(41 + k // 24) % 60:02d}", phone=True)
    elif what in ("4", "5"):
        if what == "5" and len(sys.argv) > 2:
            # before the double appears, monitor 5 shows the empty car 2 (same still as monitor 2)
            pre = int(sys.argv[2])
            dst = os.path.join(FEED, "monitor5")
            os.makedirs(dst, exist_ok=True)
            st = cctv(Image.open(os.path.join(FEED, "rawstills", "monitor2.png")), "CAM 09", "02:13:00", 5)
            for k in range(pre):
                st.save(os.path.join(dst, f"f_{k:05d}.jpg"), quality=82)
        pre = int(sys.argv[2]) if what == "5" and len(sys.argv) > 2 else 0
        run_seq(os.path.join(FEED, "raw" + what), os.path.join(FEED, f"monitor{what}"),
                {"4": "CAM 03", "5": "CAM 09"}[what], lambda k: "02:13:00", k0=pre)
    elif what == "stills":
        for n in ("monitor1", "monitor2", "monitor3", "monitor6"):
            p = os.path.join(FEED, "rawstills", n + ".png")
            os.makedirs(os.path.join(FEED, n), exist_ok=True)
            cctv(Image.open(p), "CAM 0" + n[-1], "02:13:00", 1).save(os.path.join(FEED, n, "still.jpg"), quality=82)
    print("ok", what)
