"""Thumbnails for «۱۲ دقیقه» ep1 -> out/t1_thumb.jpg (Short 1080x1920) + out/t1_thumb_long.jpg (16:9):
the flood wave rolling down the valley seen from the school roof, the red 12:00.
    python3 thumb_t1.py [still.png]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
import thumb as TH  # noqa: E402
from thumb import thumb  # noqa: E402
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter  # noqa: E402
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "test", "r_055.50.png")
fr = Image.open(SRC).convert("RGB")
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
v = fr.resize((1080, 1920), Image.LANCZOS)
d = ImageDraw.Draw(v)                                  # the red clock on the picture
f = TH._f(150)
d.rounded_rectangle((300, 300, 780, 500), 34, fill=(0, 0, 0), outline=(230, 30, 35), width=8)
d.text((540, 400), "۱۲:۰۰", font=f, fill=(255, 60, 55), anchor="mm")
print(thumb(v, os.path.join(HERE, "out", "t1_thumb.jpg"), series="", title="۱۲ دقیقه",
            hook="سد شکست... موج داره میاد!", badge="قسمت ۱", focus=0.5, focus_y=0.5, zoom=1.0))
# 16:9: the wave on the left half (blurred copy behind), title, clock and hook on the right
LW, LH = 1280, 720
im = fr.resize((LW, int(LW * fr.height / fr.width)), Image.LANCZOS).crop((0, 600, LW, 600 + LH)).filter(ImageFilter.GaussianBlur(18))
im = ImageEnhance.Brightness(im).enhance(0.55)
fg = fr.resize((405, 720), Image.LANCZOS)
im.paste(fg, (60, 0))
d = ImageDraw.Draw(im)
lg = Image.open(TH.LOGO).convert("RGBA").resize((100, 100), Image.LANCZOS)
im.paste(lg, (LW - 120, 20), lg)
cx = 870
fb, b = TH._fit(d, "قسمت ۱", 48, 400)
bw, bh = b[2] - b[0] + 46, b[3] - b[1] + 26
d.rounded_rectangle((cx - bw / 2, 70, cx + bw / 2, 70 + bh), radius=14, fill=(220, 30, 40))
d.text((cx - (b[2] - b[0]) / 2 - b[0], 83 - b[1]), "قسمت ۱", font=fb, fill="white", direction="rtl", language="fa")
ft, b = TH._fit(d, "۱۲ دقیقه", 150, 640)
d.text((cx - (b[2] - b[0]) / 2 - b[0], 170 - b[1]), "۱۲ دقیقه", font=ft, fill="white", stroke_width=10, stroke_fill="black",
       direction="rtl", language="fa")
d.rounded_rectangle((cx - 170, 390, cx + 170, 500), 24, fill=(0, 0, 0), outline=(230, 30, 35), width=6)
d.text((cx, 445), "۱۲:۰۰", font=TH._f(84), fill=(255, 60, 55), anchor="mm")
y = 545
for line in ("سد شکست...", "موج داره میاد!"):
    fh, b = TH._fit(d, line, 56, 640)
    d.text((cx - (b[2] - b[0]) / 2 - b[0], y - b[1]), line, font=fh, fill=(255, 222, 40), stroke_width=6, stroke_fill="black",
           direction="rtl", language="fa")
    y += b[3] - b[1] + 24
im.save(os.path.join(HERE, "out", "t1_thumb_long.jpg"), quality=93)
print(os.path.join(HERE, "out", "t1_thumb_long.jpg"))
