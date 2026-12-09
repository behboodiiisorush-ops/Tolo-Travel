"""Builds the episode: Ken Burns on the stills, timed to the narration, crossfades, Persian captions.
    python3 build.py            -> out/ep01_picture.mp4 (no sound) + out/timeline.json
    (sound.py then mixes voice + effects and makes the final videos)"""
import os, sys, json, subprocess, re
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
IMG, VOICE, OUT = (os.path.join(HERE, d) for d in ("img", "voice", "out"))
FONT = os.path.join(HERE, "..", "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
W, H, FPS = 1920, 1080, 25
XF = 0.7            # crossfade seconds
PRE, GAP = 1.5, 1.1  # silence before the first line / after each line
SECTION_GAP = {4: 1.5, 11: 2.0, 16: 2.0, 23: 2.0, 28: 2.0, 32: 2.0, 38: 2.5, 41: 2.5}  # extra pause before line
TAIL = 4.0


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).decode())


def timeline():
    L = json.load(open(os.path.join(HERE, "lines.json")))
    t, shots = PRE, []
    for l in L:
        n = l["n"]
        t += SECTION_GAP.get(n, 0)
        if l.get("silent"):
            d, v = l["silent"], None
        else:
            v = os.path.join(VOICE, "L%02d.wav" % n)
            if not os.path.exists(v):   # ElevenLabs mp3 (voice/raw) -> wav with the silences trimmed
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(VOICE, "raw", "L%02d.mp3" % n),
                                "-af", "silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                                "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.15,areverse",
                                "-ar", "44100", "-ac", "1", v], check=True)
            d = dur(v)
        shots.append(dict(l, start=t, vlen=d, voice=v if v else None))
        t += d + GAP
    total = t + TAIL
    # each shot is on screen from its line's start (minus half a crossfade) to the next line's start
    for i, s in enumerate(shots):
        s["a"] = 0.0 if i == 0 else s["start"] - 0.35
        s["b"] = shots[i + 1]["start"] - 0.35 + XF if i + 1 < len(shots) else total
    return shots, total


# ---------- pictures ----------
_cache = {}


def src(name):
    if name not in _cache:
        im = Image.open(os.path.join(IMG, name + ".png")).convert("RGB")
        # one big upscale so the crops stay sharp
        _cache[name] = im.resize((W * 2, H * 2), Image.LANCZOS)
    return _cache[name]


def ease(x):
    return x * x * (3 - 2 * x)


def frame_of(s, t):
    im = src(s["img"])
    u = min(max((t - s["a"]) / max(s["b"] - s["a"], 1e-3), 0), 1)
    e = ease(u) * 0.85 + u * 0.15
    sw, sh = im.size
    if s["move"] == "pan":
        z = s["z0"]
        cw, ch = sw / z, sh / z
        cx = (cw / 2) + (sw - cw) * (0.15 + 0.7 * e) if (s["n"] % 2) else (sw - cw / 2) - (sw - cw) * (0.15 + 0.7 * e)
        cy = s["fy"] * sh
    else:
        z = s["z0"] + (s["z1"] - s["z0"]) * e
        cw, ch = sw / z, sh / z
        cx, cy = s["fx"] * sw, s["fy"] * sh
    cx = min(max(cx, cw / 2), sw - cw / 2)
    cy = min(max(cy, ch / 2), sh - ch / 2)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return im.resize((W, H), Image.BICUBIC, box=box, reducing_gap=None)


# ---------- captions ----------
def chunks(text, maxlen=58):
    parts = [p.strip() for p in re.split(r"(?<=[.!?؟:،])\s+", text) if p.strip()]
    out, cur = [], ""
    for p in parts:
        if cur and len(cur) + 1 + len(p) > maxlen:
            out.append(cur)
            cur = p
        else:
            cur = (cur + " " + p).strip()
    if cur:
        out.append(cur)
    return out


def caption_img(txt):
    f = ImageFont.truetype(FONT, 50, layout_engine=ImageFont.Layout.RAQM)
    im = Image.new("RGBA", (W, 170), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bb = d.textbbox((W / 2, 85), txt, font=f, anchor="mm", direction="rtl", language="fa")
    pad = 26
    d.rounded_rectangle([bb[0] - pad, bb[1] - 18, bb[2] + pad, bb[3] + 18], 18, fill=(0, 0, 0, 120))
    d.text((W / 2, 85), txt, font=f, anchor="mm", fill=(250, 246, 238), direction="rtl", language="fa",
           stroke_width=2, stroke_fill=(0, 0, 0))
    return im


def captions(shots):
    caps = []
    for s in shots:
        if not s["text"] or s["n"] in (41,):      # the question card already shows the text
            continue
        cs = chunks(s["text"])
        tot = sum(len(c) for c in cs)
        t = s["start"]
        for c in cs:
            d = s["vlen"] * len(c) / tot
            caps.append(dict(a=t, b=t + d, text=c))
            t += d
    return caps


# ---------- render ----------
G = {}


def init(shots, caps):
    G["shots"], G["caps"] = shots, caps
    G["capimg"] = {}


def render(fi):
    t = fi / FPS
    shots = G["shots"]
    act = [s for s in shots if s["a"] <= t < s["b"]]
    if not act:
        act = [shots[-1]]
    base = frame_of(act[0], t)
    if len(act) > 1:
        nxt = act[1]
        w = min(max((t - nxt["a"]) / XF, 0), 1)
        if w > 0:
            base = Image.blend(base, frame_of(nxt, t), ease(w))
    # fade in from black at the start, out at the end
    total = G["total"]
    k = min(t / 1.2, 1) * min((total - t) / 2.5, 1)
    if k < 1:
        base = Image.blend(Image.new("RGB", (W, H)), base, max(k, 0))
    for i, c in enumerate(G["caps"]):
        if c["a"] <= t < c["b"]:
            if i not in G["capimg"]:
                G["capimg"][i] = caption_img(c["text"])
            ci = G["capimg"][i]
            al = min((t - c["a"]) / 0.15, (c["b"] - t) / 0.15, 1)
            if al < 1:
                ci = ci.copy()
                ci.putalpha(ci.getchannel("A").point(lambda v: int(v * al)))
            base.paste(ci, (0, H - 220), ci)
    return base.tobytes()


def main():
    os.makedirs(OUT, exist_ok=True)
    shots, total = timeline()
    caps = captions(shots)
    json.dump(dict(total=total, shots=shots, caps=caps), open(os.path.join(OUT, "timeline.json"), "w"),
              ensure_ascii=False, indent=1)
    n = int(total * FPS)
    print("total %.1fs, %d frames, %d captions" % (total, n, len(caps)), flush=True)
    G["total"] = total
    end = int(sys.argv[1]) if len(sys.argv) > 1 else n
    out = os.path.join(OUT, "ep01_picture.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with Pool(4, initializer=init, initargs=(shots, caps)) as p:
        G_total = total
        for i, b in enumerate(p.imap(render_wrap, ((f, G_total) for f in range(end)), chunksize=25)):
            ff.stdin.write(b)
            if i % 1000 == 0:
                print(i, "/", end, flush=True)
    ff.stdin.close()
    ff.wait()
    print("->", out)


def render_wrap(a):
    G["total"] = a[1]
    return render(a[0])


if __name__ == "__main__":
    main()
