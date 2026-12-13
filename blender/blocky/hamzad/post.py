"""«همزاد» — assemble the vertical film from frames/f_XXXX.png (540x960 renders).

    python3 post.py            # -> out/hamzad.mp4 (captions + SFX), out/hamzad_nosound.mp4 (captions, silent),
                               #    out/hamzad_clean.mp4 (no captions, SFX — for the user's own voices)
    python3 post.py --preview  # same, but missing frames reuse the last rendered one (while the render runs)
    python3 post.py --still 40 # one finished frame at 40 s -> out/still_40.png

Per frame: upscale to 1080x1920 -> fisheye (strong barrel + round mask on the peephole shot) -> grade()
(dark, near B&W, only red kept) -> logo intro / title / captions / question card -> brand.overlay on every frame.
Sound: ElevenLabs effects in sfx/ (flow «Hamzad SFX»), mixed with ffmpeg. No voices (the user picks them).
"""
import json, os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
import lines as L
from grade import grade
from brand import overlay

W, H = 1080, 1920
FPS = L.FPS
N = L.fr(L.END)
FONT = os.path.join(HERE, "..", "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
LOGO = os.path.join(HERE, "..", "..", "brand", "agetobudi_logo.png")
OUT = os.path.join(HERE, "out")
SFX = os.path.join(HERE, "sfx")
_fc = {}


def font(s):
    if s not in _fc:
        _fc[s] = ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]


# ---------- fisheye (barrel) remap, precomputed ----------
def barrel_map(k1, k2, zoom=1.0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx, ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (W / 2)      # normalised by width (keeps it round)
    r2 = nx * nx + ny * ny
    f = (1 + k1 * r2 + k2 * r2 * r2) / ((1 + k1 * 0.5 + k2 * 0.25) * zoom)
    sx, sy = nx * f * (W / 2) + W / 2, ny * f * (W / 2) + H / 2
    sx, sy = np.clip(sx, 0, W - 1.001), np.clip(sy, 0, H - 1.001)
    x0, y0 = sx.astype(np.int32), sy.astype(np.int32)
    return x0, y0, (sx - x0)[..., None], (sy - y0)[..., None]


def remap(a, m):
    x0, y0, fx, fy = m
    p00, p01 = a[y0, x0], a[y0, x0 + 1]
    p10, p11 = a[y0 + 1, x0], a[y0 + 1, x0 + 1]
    return (p00 * (1 - fx) + p01 * fx) * (1 - fy) + (p10 * (1 - fx) + p11 * fx) * fy


FISH = barrel_map(-0.10, -0.02)            # gentle POV fisheye (edges pulled in => wide-lens look)
PEEP = barrel_map(-0.45, -0.10, 0.85)      # door-viewer lens
yy, xx = np.mgrid[0:H, 0:W]
_d = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2)
PEEP_MASK = np.clip((470 - _d) / 40, 0, 1)[..., None].astype(np.float32)


# ---------- frames ----------
_last = [None]


def src(i, preview):
    p = os.path.join(HERE, "frames", "f_%04d.png" % i)
    if os.path.exists(p):
        _last[0] = p
        return Image.open(p).convert("RGB")
    if preview:
        for j in range(i, 0, -1):                       # nearest earlier rendered frame
            q = os.path.join(HERE, "frames", "f_%04d.png" % j)
            if os.path.exists(q):
                return Image.open(q).convert("RGB")
        for j in range(i, N + 1):
            q = os.path.join(HERE, "frames", "f_%04d.png" % j)
            if os.path.exists(q):
                return Image.open(q).convert("RGB")
        return Image.new("RGB", (W, H), (10, 10, 12))
    raise SystemExit("missing frame %s (render not finished; use --preview)" % p)


def picture(i, preview):
    t = (i - 1) / FPS
    shot = L.shot_at(t)[0]
    img = src(i, preview).resize((W, H), Image.BICUBIC)
    a = np.asarray(img).astype(np.float32)
    if shot == "outside":
        a = 255 * (a / 255) ** 0.62 * 1.15           # the exterior is dim night blue: lift it before the dark grade
    if shot == "peephole":
        a = remap(a, PEEP) * PEEP_MASK
    else:
        a = remap(a, FISH)
    img = grade(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), seed=i)
    # short dip to black at every cut (2 frames out, 3 in) — keeps the hard POV switches readable
    s = [x for x in L.SHOTS if x[1] <= t < x[2]]
    if s:
        t0, t1 = s[0][1], s[0][2]
        k = min(1.0, (t - t0) * FPS / 3 + 0.25, (t1 - t) * FPS / 2 + 0.3)
        if shot == "outside":
            k = min(1.0, (t - t0) / 0.8)                 # slow fade in after the logo
        if k < 1:
            img = Image.blend(Image.new("RGB", (W, H)), img, max(0.0, k))
    return img, t, shot


# ---------- graphics ----------
def logo_card(t):
    """0 .. 2.6 s: the user's logo fades in on black, slowly grows, fades out."""
    img = Image.new("RGB", (W, H), (0, 0, 0))
    a = min(1, t / 0.6) * min(1, (2.6 - t) / 0.5)
    s = int(760 * (0.92 + 0.05 * t / 2.6))
    lg = Image.open(LOGO).convert("RGBA").resize((s, s), Image.LANCZOS)
    lg.putalpha(lg.getchannel("A").point(lambda v: int(v * max(0, a))))
    img.paste(lg, ((W - s) // 2, (H - s) // 2 - 40), lg)
    return img


def title(img, t):
    """the film's name over the house exterior (3.4 .. 7.4 s)."""
    a = min(1, (t - 3.4) / 0.7, (7.4 - t) / 0.5)
    if a <= 0:
        return img
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cy = int(H * 0.62)
    d.text((W // 2, cy), L.TITLE, font=font(230), fill=(240, 240, 240, 255), anchor="mm",
           direction="rtl", language="fa", stroke_width=10, stroke_fill=(0, 0, 0, 255))
    d.rectangle((W // 2 - 190, cy + 150, W // 2 + 190, cy + 162), fill=(200, 10, 10, 255))
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.paste(lay, (0, 0), lay)
    return img


def wrap(text, f, maxw):
    words, rows, cur = text.split(" "), [], ""
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    for w in words:
        nxt = (cur + " " + w).strip()
        if cur and d.textlength(nxt, font=f, direction="rtl", language="fa") > maxw:
            rows.append(cur)
            cur = w
        else:
            cur = nxt
    if cur:
        rows.append(cur)
    return rows


def caption(img, t):
    cur = [x for x in L.LINES if x[0] <= t < x[1]]
    if not cur:
        return img
    t0, t1, who, text = cur[0]
    a = min(1, (t - t0) / 0.15, (t1 - t) / 0.15)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f = font(68)
    rows = wrap(text, f, 900)
    y = int(H * 0.72) - (len(rows) - 1) * 46
    d.text((W // 2, y - 78), L.NAMES[who], font=font(44), fill=(225, 40, 40, 255) if who != "me" else (200, 200, 200, 255),
           anchor="mm", direction="rtl", language="fa", stroke_width=5, stroke_fill=(0, 0, 0, 255))
    for r in rows:
        d.text((W // 2, y), r, font=f, fill=(255, 255, 255, 255), anchor="mm", direction="rtl", language="fa",
               stroke_width=8, stroke_fill=(0, 0, 0, 255))
        y += 92
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.paste(lay, (0, 0), lay)
    return img


def question(t):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    a = min(1, (t - 74.2) / 0.6, (L.END - t) / 0.5)
    a = max(0, a)
    c = int(245 * a)
    y = H // 2 - 70
    for k, r in enumerate(L.QUESTION):
        d.text((W // 2, y), r, font=font(84), fill=(c, c, c) if k == 0 else (c, int(c * 0.12), int(c * 0.12)),
               anchor="mm", direction="rtl", language="fa", stroke_width=4, stroke_fill=(0, 0, 0))
        y += 140
    return img


def frame(i, preview, captions=True):
    t = (i - 1) / FPS
    shot = L.shot_at(t)[0]
    if shot == "logo":
        img = logo_card(t)
    elif shot == "question":
        img = question(t)
    else:
        img, t, shot = picture(i, preview)
        if shot == "outside":
            img = title(img, t)
        if captions:
            img = caption(img, t)
    return overlay(img, L.TITLE)


# ---------- voices (voices.py): captions follow the spoken lines ----------
VT = os.path.join(HERE, "voices", "timing.json")
if os.path.exists(VT):
    _vt = json.load(open(VT))
    L.LINES = [(a, b + 0.25, w, txt) for (a, b), (_, _, w, txt) in zip(_vt, L.LINES)]


# ---------- sound ----------
CUES = [  # (file, start s, volume dB, length or None)
    ("logo_whoosh", 0.15, -4, None),
    ("outside_night", 2.6, -10, 5.0),
    ("fridge_open", 19.5, -10, None),
    ("front_door_close", 24.9, -8, None),
    ("knock", 28.6, -3, None),
    ("heartbeat", 35.2, -8, None),
    ("stinger", 39.0, -6, None),
    ("heartbeat", 42.4, -7, None),
    ("stinger", 45.4, -5, None),
    ("key_door_open", 47.0, -8, None),
    ("run_steps", 47.7, -7, None),
    ("stinger", 69.3, -4, None),
    ("end_boom", 74.0, -4, None),
]


def mix(wav):
    dur = L.END
    ins, parts, k = [], [], 0
    # beds: quiet room (7.6..74, looped) and the horror drone (low from 7.6, up from 25.4)
    ins += ["-stream_loop", "-1", "-i", os.path.join(SFX, "night_room.mp3")]
    parts.append("[0]atrim=0:%.2f,asetpts=N/SR/TB,volume=-17dB,afade=t=in:st=0:d=1.2,afade=t=out:st=%.2f:d=1.5,adelay=7600|7600[b0]"
                 % (74.0 - 7.6, 74.0 - 7.6 - 1.5))
    ins += ["-stream_loop", "-1", "-i", os.path.join(SFX, "horror_drone.mp3")]
    parts.append("[1]atrim=0:%.2f,asetpts=N/SR/TB,volume='if(lt(t,17.8),0.10,0.10+0.32*min(1,(t-17.8)/20))':eval=frame,"
                 "afade=t=in:st=0:d=2,afade=t=out:st=%.2f:d=1.2,adelay=7600|7600[b1]" % (74.2 - 7.6, 74.2 - 7.6 - 1.2))
    k = 2
    labels = ["[b0]", "[b1]"]
    for name, st, db, ln in CUES:
        ins += ["-i", os.path.join(SFX, name + ".mp3")]
        tr = "atrim=0:%.2f,afade=t=out:st=%.2f:d=0.8," % (ln, ln - 0.8) if ln else ""
        ms = int(st * 1000)
        parts.append("[%d]%svolume=%ddB,adelay=%d|%d[c%d]" % (k, tr, db, ms, ms, k))
        labels.append("[c%d]" % k)
        k += 1
    if os.path.exists(VT):           # voices on top: the beds and effects duck under every spoken line
        GAIN = {7: 4}
        vl = []
        for i, (st, _) in enumerate(json.load(open(VT))):
            ins += ["-i", os.path.join(HERE, "voices", "v%02d.wav" % i)]
            ms = int(st * 1000)
            parts.append("[%d]volume=%ddB,adelay=%d|%d[c%d]" % (k, 0 + GAIN.get(i, 0), ms, ms, k))
            vl.append("[c%d]" % k)
            k += 1
        parts.append("%samix=inputs=%d:normalize=0:duration=longest[sfx]" % ("".join(labels), len(labels)))
        parts.append("%samix=inputs=%d:normalize=0:duration=longest,apad,atrim=0:%.2f,asplit=2[vox][key]" % ("".join(vl), len(vl), dur))
        parts.append("[sfx][key]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=350:makeup=1[duck]")
        labels = ["[duck]", "[vox]"]
    parts.append("%samix=inputs=%d:normalize=0:duration=longest,atrim=0:%.2f,alimiter=limit=0.9,"
                 "loudnorm=I=-16:TP=-1.5[out]" % ("".join(labels), len(labels), dur))
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(parts), "-map", "[out]",
                    "-ar", "48000", "-ac", "2", wav], check=True)


# ---------- main ----------
def encoder(path):
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "4.5M", "-bufsize", "9M",
                             "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)


def main():
    os.makedirs(OUT, exist_ok=True)
    preview = "--preview" in sys.argv
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        frame(L.fr(t), preview).save(os.path.join(OUT, "still_%g.png" % t))
        return
    if "--sound" in sys.argv:
        mix(os.path.join(OUT, "mix.wav"))
        return
    cap_v, clean_v = os.path.join(OUT, "_cap.mp4"), os.path.join(OUT, "_clean.mp4")
    e1, e2 = encoder(cap_v), encoder(clean_v)
    for i in range(1, N + 1):
        t = (i - 1) / FPS
        shot = L.shot_at(t)[0]
        if shot in ("logo", "question"):
            a = b = frame(i, preview)
        else:
            base, t, shot = picture(i, preview)
            if shot == "outside":
                base = title(base, t)
            a = overlay(caption(base.copy(), t), L.TITLE)
            b = overlay(base, L.TITLE)
        e1.stdin.write(a.tobytes())
        e2.stdin.write(b.tobytes())
        if i % 120 == 0:
            print("frame", i, "/", N, flush=True)
    for e in (e1, e2):
        e.stdin.close()
        e.wait()
    wav = os.path.join(OUT, "mix.wav")
    mix(wav)
    tag = "_preview" if preview else ""
    av = ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", cap_v, "-i", wav] + av + [os.path.join(OUT, "hamzad%s.mp4" % tag)], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", clean_v, "-i", wav] + av + [os.path.join(OUT, "hamzad_clean%s.mp4" % tag)], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", cap_v, "-c", "copy", "-movflags", "+faststart",
                    os.path.join(OUT, "hamzad_nosound%s.mp4" % tag)], check=True)
    os.remove(cap_v)
    os.remove(clean_v)
    print("done", OUT)


if __name__ == "__main__":
    main()
