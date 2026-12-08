"""Thumbnails for «آخرین صندلی» -> out/ls_thumb.jpg (Short 1080x1920) + out/ls_thumb_long.jpg (16:9):
the soldier blocks the bus door, the last seat.   python3 thumb_ls.py [still.png]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
import thumb as TH  # noqa: E402
from thumb import thumb  # noqa: E402
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter  # noqa: E402
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "test", "r_023.00.png")
TITLE, HOOK = "آخرین صندلی", "فقط یه نفر جا داره!"
fr = Image.open(SRC).convert("RGB")
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
v = fr.resize((1080, 1920), Image.LANCZOS)
print(thumb(v, os.path.join(HERE, "out", "ls_thumb.jpg"), series="", title=TITLE, hook=HOOK, badge="کی سوار میشه؟",
            focus=0.5, focus_y=0.45, zoom=1.0))
LW, LH = 1280, 720
im = fr.resize((LW, int(LW * fr.height / fr.width)), Image.LANCZOS).crop((0, 500, LW, 500 + LH)).filter(ImageFilter.GaussianBlur(18))
im = ImageEnhance.Brightness(im).enhance(0.55)
im.paste(fr.resize((405, 720), Image.LANCZOS), (60, 0))
d = ImageDraw.Draw(im)
lg = Image.open(TH.LOGO).convert("RGBA").resize((100, 100), Image.LANCZOS)
im.paste(lg, (LW - 120, 20), lg)
cx = 870
ft, b = TH._fit(d, TITLE, 140, 640)
d.text((cx - (b[2] - b[0]) / 2 - b[0], 190 - b[1]), TITLE, font=ft, fill="white", stroke_width=10, stroke_fill="black",
       direction="rtl", language="fa")
y = 430
for line in ("فقط یه نفر", "جا داره!"):
    fh, b = TH._fit(d, line, 78, 640)
    d.text((cx - (b[2] - b[0]) / 2 - b[0], y - b[1]), line, font=fh, fill=(255, 222, 40), stroke_width=7, stroke_fill="black",
           direction="rtl", language="fa")
    y += b[3] - b[1] + 30
im.save(os.path.join(HERE, "out", "ls_thumb_long.jpg"), quality=93)
print(os.path.join(HERE, "out", "ls_thumb_long.jpg"))
