"""German Short thumbnail for «Flug ohne Wiederkehr» (same frame and layout as flight/thumb_f.py, German text drawn
left-to-right) -> out/de_thumb.jpg.   FLIGHT=<flight dir> python3 thumb_de.py [frame]"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FLIGHT = os.environ.get("FLIGHT", os.path.join(HERE, "..", "flight"))
BRAND = os.path.join(FLIGHT, "..", "..", "brand")
FONT = os.path.join(FLIGHT, "..", "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
F = int(sys.argv[1]) if len(sys.argv) > 1 else 3430
part = (F - 1) // 590 + 1
off = F - (590 * (part - 1) + 1)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(FLIGHT, "out", f"partf_{part:02d}.mp4"), "-vf",
                      f"select=eq(n\\,{off}),scale=1920:1080:flags=lanczos", "-frames:v", "1", "-f", "rawvideo",
                      "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
fr = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3))
fr = ImageEnhance.Color(ImageEnhance.Contrast(fr).enhance(1.12)).enhance(1.2)
W, H = 1080, 1920
sq = fr.crop((780, 0, 1860, 1080)).resize((1080, 1080), Image.LANCZOS)
im = fr.resize((3413, 1920)).crop((1166, 0, 2246, 1920)).filter(ImageFilter.GaussianBlur(30))
im.paste(sq, (0, 140))
sh = Image.new("L", (W, H))
ImageDraw.Draw(sh).rectangle((0, 1220, W, H), fill=255)
grad = np.clip((np.arange(H) - 1220) / 500.0, 0, 1)[:, None] * np.ones((1, W))
sh = Image.fromarray((grad * 235).astype(np.uint8))
im = Image.composite(Image.new("RGB", (W, H)), im, sh)
d = ImageDraw.Draw(im)


def fit(text, size, width):
    while size > 30 and d.textlength(text, font=ImageFont.truetype(FONT, size)) > width:
        size -= 4
    return ImageFont.truetype(FONT, size)


lg = Image.open(os.path.join(BRAND, "agetobudi_logo_round.png")).convert("RGBA").resize((150, 150), Image.LANCZOS)
im.paste(lg, (40, 44), lg)
LATIN = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"   # Vazirmatn-FD draws Persian digits
BADGE = "Folge 1" if os.path.exists(LATIN) else "Folge eins"
f = ImageFont.truetype(LATIN, 64) if os.path.exists(LATIN) else fit(BADGE, 64, 400)
b = d.textbbox((0, 0), BADGE, font=f)
bw, bh = b[2] - b[0] + 60, b[3] - b[1] + 34
d.rounded_rectangle((W / 2 - bw / 2, 1180, W / 2 + bw / 2, 1180 + bh), radius=16, fill=(220, 30, 40))
d.text((W / 2, 1180 + bh / 2), BADGE, font=f, fill="white", anchor="mm")
y = 1180 + bh + 40
for line in ("Flug ohne", "Wiederkehr"):
    f = fit(line, 150, 960)
    d.text((W / 2, y), line, font=f, fill="white", anchor="mt", stroke_width=12, stroke_fill="black")
    y += 168
for line in ("Die Masken fallen…", "stürzen wir ab?"):
    f = fit(line, 64, 960)
    d.text((W / 2, y + 16), line, font=f, fill=(255, 222, 40), anchor="mt", stroke_width=7, stroke_fill="black")
    y += 82
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
im.save(os.path.join(HERE, "out", "de_thumb.jpg"), quality=93)
print(os.path.join(HERE, "out", "de_thumb.jpg"))
