"""Assemble the blocky test: frames + bold Persian captions (CapCut style) + ElevenLabs ambience.
out/test_ears.mp4 (with sound) and out/test_ears_nosound.mp4"""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FPS = 30
# (first frame, last frame, [(word, colour)...] in reading order)
W, Y = (255, 255, 255), (255, 214, 0)
CAPS = [(14, 44, [("من؟", W)]),
        (45, 75, [("اصلاً", W), ("نخوردم!", Y)]),
        (84, 150, [("گوشاش!", Y)])]
cap_dir = os.path.join(OUT, "caps"); os.makedirs(cap_dir, exist_ok=True)
font = ImageFont.truetype(FONT, 118, layout_engine=ImageFont.Layout.RAQM)


def caption(words):
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    widths = [d.textlength(w, font=font, direction="rtl") for w, _ in words]
    gap = 34
    x = 540 + (sum(widths) + gap * (len(words) - 1)) / 2   # start from the right (RTL)
    for (w, col), wd in zip(words, widths):
        x -= wd
        d.text((x, 1260), w, font=font, fill=col, stroke_width=14, stroke_fill=(0, 0, 0), direction="rtl")
        x -= gap
    return im


for i in range(1, 151):
    f = os.path.join(OUT, "frames", "%04d.png" % i)
    im = Image.open(f).convert("RGBA")
    for a, b, words in CAPS:
        if a <= i <= b:
            im.alpha_composite(caption(words))
    im.convert("RGB").save(os.path.join(cap_dir, "%04d.png" % i))

sfx = os.path.join(HERE, "sfx")
run = lambda *a: subprocess.run(a, check=True)
run("ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(cap_dir, "%04d.png"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", os.path.join(OUT, "test_ears_nosound.mp4"))
boing_ms = int(78 / FPS * 1000)
run("ffmpeg", "-v", "error", "-y", "-i", os.path.join(OUT, "test_ears_nosound.mp4"),
    "-i", os.path.join(sfx, "city_day.mp3"), "-i", os.path.join(sfx, "ears_boing.mp3"),
    "-filter_complex",
    "[1:a]loudnorm=I=-24,atrim=0:5,afade=t=out:st=4.6:d=0.4[a1];"
    "[2:a]loudnorm=I=-15,adelay=%d|%d[a2];[a1][a2]amix=inputs=2:normalize=0,atrim=0:5[a]" % (boing_ms, boing_ms),
    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
    os.path.join(OUT, "test_ears.mp4"))
print("done")
