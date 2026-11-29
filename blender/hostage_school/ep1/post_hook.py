"""Scene 1 re-cut with a hook from the first second (the user: «از ثانیه اول هووک داشته باشه»).
Cold open (black-and-white, only red keeps colour, punch-in, flashes): the black cars, Arian, the teacher's stare,
the clock, an unknown voice «آرین... بالاخره پیدات کردم.», then a black card. Then the colour scene, its slow
opening trimmed. No new render: it re-cuts frames/ (1280x720) and re-uses out/s1_mix.wav for the colour part.
    out/s1h_final.mp4  captions + sound      out/s1h_captions.mp4  captions, no sound
    out/s1h_clean.mp4  no captions, sound    python3 post_hook.py --test   -> stills in test_hook/
"""
import os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines1 import LINES, NAMES, FPS  # noqa: E402
import post1  # noqa: E402
from post1 import W, H, TITLE, font, grade, caption, encode  # noqa: E402
from audio1 import decode, add, S, SR, write  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
from brand import overlay  # noqa: E402
SRC, TMP, OUT = os.path.join(HERE, "frames"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")

# (source seconds from, to, look): "bw" = cold-open flash-forward, "card" = black text card, "col" = the scene
CUTS = [
    (24.0, 25.4, "bw"),     # Arian — the unknown voice, from the first second
    (65.9, 66.8, "bw"),     # the black cars outside (close crop)
    (51.0, 51.8, "bw"),     # the teacher's long stare
    (58.0, 58.8, "bw"),     # the clock
    (0.0, 2.2, "card"),     # «امروز یه نفر اومده بود دنبال آرین.»
    (1.5, 7.5, "col"),      # 1.1 crane over the yard (+ series title)
    (9.5, 13.5, "col"),     # 1.2 corridor
    (15.0, 20.5, "col"),    # 1.3 classroom wide («۹:۴۱ صبح»)
    (24.0, 29.0, "col"),    # 1.4 Arian at the window
    (29.0, 67.0, "col"),    # 1.5 – 1.9 as before
]
HOOK_LINE = (0.25, 2.5, "unknown", "آرین... بالاخره پیدات کردم.")
CARD_TEXT = ["امروز ساعت ۹:۴۱...", "یه نفر اومده بود دنبال آرین."]
NAMES = dict(NAMES, unknown="صدای ناشناس")
post1.COL["unknown"] = (235, 50, 55)


def timeline():
    """[(out_t, cut_index, src_t, local_t)] for every output frame."""
    out, t0 = [], 0.0
    for k, (a, b, look) in enumerate(CUTS):
        n = int(round((b - a) * FPS))
        for j in range(n):
            out.append((t0 + j / FPS, k, a + j / FPS, j / FPS))
        t0 += n / FPS
    return out, t0


def starts():
    s, t0 = [], 0.0
    for a, b, _ in CUTS:
        s.append(t0)
        t0 += int(round((b - a) * FPS)) / FPS
    return s


def src_img(src_t, zoom=1.0, cx=None, cy=None):
    f = int(round(src_t * FPS)) + 1
    im = Image.open(os.path.join(SRC, f"f_{min(f, 1608):04d}.png")).convert("RGB")
    if zoom > 1.0:
        w, h = im.size
        cw, ch = w / zoom, h / zoom
        x0 = min(max(0.0, (cx if cx is not None else w / 2) - cw / 2), w - cw)
        y0 = min(max(0.0, (cy if cy is not None else h / 2) - ch / 2), h - ch)
        im = im.crop((x0, y0, x0 + cw, y0 + ch))
    return im.resize((W, H), Image.LANCZOS)


YY, XX = np.mgrid[0:H, 0:W]
VIG = np.clip(1.15 - 0.55 * (((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2), 0.3, 1.0)[..., None]


def noir(img, seed):
    """Black-and-white with hard contrast, grain, vignette; only saturated red keeps its colour."""
    a = np.asarray(img).astype(np.float32) / 255.0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    L = np.clip((0.3 * r + 0.59 * g + 0.11 * b - 0.04) * 1.35, 0, 1)
    L = L * L * (3 - 2 * L) * 0.75 + L * 0.25
    mx, mn = a.max(-1), a.min(-1)
    sat = (mx - mn) / (mx + 1e-4)
    hue = np.abs(g - b) / (mx - mn + 1e-4) * (r >= np.maximum(g, b)) + (r < np.maximum(g, b))
    red = np.clip((0.4 - hue) / 0.2, 0, 1) * np.clip((sat - 0.5) * 4, 0, 1) * np.clip((mx - 0.08) * 8, 0, 1)
    grey = np.repeat(L[..., None], 3, -1)
    col = np.stack([np.clip(r * 1.25 + 0.03, 0, 1), g * 0.35, b * 0.35], -1)
    o = grey * (1 - red[..., None]) + col * red[..., None]
    o = o + np.random.default_rng(seed).standard_normal((H // 2, W // 2)).repeat(2, 0).repeat(2, 1)[..., None] * 0.035
    return Image.fromarray((np.clip(o * VIG, 0, 1) * 255).astype(np.uint8))


def card(lt):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for k, ln in enumerate(CARD_TEXT):
        a = float(np.clip((lt - 0.15 - 0.55 * k) / 0.35, 0, 1)) * float(np.clip((2.2 - lt) / 0.2, 0, 1))
        c = (int(245 * a), int(245 * a), int(245 * a)) if k == 0 else (int(235 * a), int(45 * a), int(50 * a))
        d.text((W // 2, H // 2 - 60 + 120 * k), ln, font=font(84 if k else 64), fill=c, anchor="mm",
               direction="rtl", language="fa")
    return img


def titles(img, t, st):
    d = ImageDraw.Draw(img)
    a0 = st[5] + 0.3
    if a0 <= t < st[6] - 0.2:
        al = min(1.0, (t - a0) / 0.5, (st[6] - 0.2 - t) / 0.5)
        c = int(255 * al)
        d.text((W // 2, H - 250), TITLE, font=font(96), fill=(c, c, c), anchor="mm", direction="rtl", language="fa",
               stroke_width=int(8 * al), stroke_fill=(0, 0, 0))
        d.text((W // 2, H - 150), "قسمت ۱ — گروگان‌گیری", font=font(48), fill=(c, int(c * 0.85), int(c * 0.85)),
               anchor="mm", direction="rtl", language="fa", stroke_width=int(6 * al), stroke_fill=(0, 0, 0))
    b0 = st[7] + 0.3
    if b0 <= t < st[8] - 0.1:
        al = min(1.0, (t - b0) / 0.4, (st[8] - 0.1 - t) / 0.4)
        c = int(255 * al)
        d.text((W - 90, H - 110), "۹:۴۱ صبح", font=font(64), fill=(c, c, c), anchor="rm", direction="rtl",
               language="fa", stroke_width=int(6 * al), stroke_fill=(0, 0, 0))


def frame(i, t, k, src_t, lt, end):
    a, b, look = CUTS[k]
    if look == "card":
        img = card(lt)
    elif look == "bw":
        z = 1.0 + 0.10 * lt / (b - a) + 0.04
        img = noir(src_img(src_t, z + 1.0, 530, 300) if k == 1 else src_img(src_t, z), i)
        if lt < 2 / FPS:                                         # a white flash on every hard cut
            img = Image.blend(img, Image.new("RGB", img.size, (255, 255, 255)), 0.55 if lt < 1 / FPS else 0.25)
    else:
        img = grade(src_img(src_t))
        fade = min(1.0, max(0.0, (end - t) / 0.5), 0.15 + lt / 0.35 if k == 5 else 1.0)
        if fade < 1:
            img = Image.blend(Image.new("RGB", img.size), img, fade)
    return img


def captions_at(t, k, src_t):
    if HOOK_LINE[0] <= t <= HOOK_LINE[1]:
        return [(HOOK_LINE[2], HOOK_LINE[3])]
    if CUTS[k][2] != "col":
        return []
    return [(who, text) for a, b, who, text, _ in LINES if a <= src_t <= b]


def audio(end, st):
    n = int((end + 0.5) * SR)
    mix = decode(os.path.join(OUT, "s1_mix.wav"))
    col = np.zeros(n, np.float32)
    xf = int(0.12 * SR)
    for k, (a, b, look) in enumerate(CUTS):
        if look != "col":
            continue
        seg = mix[int(a * SR):int(b * SR) + xf].copy()
        seg[:xf] *= np.linspace(0, 1, xf)
        seg[-xf:] *= np.linspace(1, 0, xf)
        i = int(st[k] * SR)
        col[i:i + len(seg)] += seg[:n - i]
    v = np.zeros(n, np.float32)
    x = decode(os.path.join(HERE, "voices", "00_man_found.mp3"), ["loudnorm=I=-16:TP=-1.5"])
    x /= max(1e-4, np.sqrt((x ** 2).mean()) * 8)
    lead = np.argmax(np.abs(x) > 0.03 * np.abs(x).max()) / SR
    add(v, x, HOOK_LINE[0] - lead)
    fx = np.zeros(n, np.float32)
    add(fx, S("hook_impact"), 0.0, 0.9, max_len=4.0, fade_out=1.5)
    add(fx, S("phone_vibrate"), 0.0, 0.4, max_len=1.4, fade_out=0.3)
    add(fx, S("hook_impact"), st[1], 0.45, max_len=1.5, fade_out=0.8)
    add(fx, S("suvs"), st[1], 0.5, max_len=1.6, fade_out=0.6)
    add(fx, S("clock"), st[3], 0.6, max_len=0.8, fade_out=0.1)
    add(fx, S("heartbeat_riser"), 0.2, 0.55, fade_in=0.4, max_len=st[5] - 0.2)
    add(fx, S("whoosh"), st[5] - 0.9, 0.6, max_len=1.2, fade_out=0.2)
    env = np.convolve(np.abs(v), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    duck = 1.0 - 0.78 * np.clip(env / (env.max() * 0.15 + 1e-6), 0, 1)
    hook = v + fx * duck
    peak_col = np.abs(col).max()
    return hook / max(1e-6, np.abs(hook).max()) * peak_col + col


def main():
    tl, end = timeline()
    st = starts()
    test = "--test" in sys.argv
    tmp = os.path.join(HERE, "test_hook") if test else TMP
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    os.makedirs(OUT, exist_ok=True)
    pick = {int(v * FPS) for v in (0.1, 0.5, 1.5, 2.0, 2.6, 3.4, 4.5, 5.5, 7.0, 13.0, 16.5, 40.0)} if test else None
    for i, (t, k, src_t, lt) in enumerate(tl):
        if pick is not None and i not in pick:
            continue
        img = frame(i, t, k, src_t, lt, end)
        titles(img, t, st)
        overlay(img, TITLE)
        if not test:
            img.save(os.path.join(tmp, f"n_{i:04d}.jpg"), quality=93)
        for who, text in captions_at(t, k, src_t):
            caption(img, who, text) if who != "unknown" else _cap_unknown(img, text)
        img.save(os.path.join(tmp, f"c_{i:04d}.jpg"), quality=93)
        if i % 200 == 0:
            print("post", i, "/", len(tl), flush=True)
    if test:
        return
    mixp = os.path.join(OUT, "s1h_mix.wav")
    write(mixp, audio(end, st))
    encode(os.path.join(tmp, "c_%04d.jpg"), os.path.join(OUT, "s1h_final.mp4"), mixp)
    encode(os.path.join(tmp, "c_%04d.jpg"), os.path.join(OUT, "s1h_captions.mp4"))
    encode(os.path.join(tmp, "n_%04d.jpg"), os.path.join(OUT, "s1h_clean.mp4"), mixp)
    shutil.rmtree(tmp, ignore_errors=True)


def _cap_unknown(img, text):
    d = ImageDraw.Draw(img)
    d.text((W // 2, H - 175), NAMES["unknown"], font=font(40), fill=post1.COL["unknown"], anchor="mm",
           direction="rtl", language="fa", stroke_width=5, stroke_fill=(0, 0, 0))
    d.text((W // 2, H - 110), text, font=font(60), fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa",
           stroke_width=7, stroke_fill=(0, 0, 0))


if __name__ == "__main__":
    main()
