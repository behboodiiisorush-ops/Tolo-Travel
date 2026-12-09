"""Channel profile picture options (800x800; YouTube shows it as a circle).  python3 avatar.py"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(HERE, "..")
FONT = os.path.join(M, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
S = 800


def f(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


def finish(im, name):
    im = ImageEnhance.Contrast(im.resize((S, S), Image.LANCZOS)).enhance(1.1)
    im.save(os.path.join(HERE, "avatar_%s.png" % name))
    return im


# A: Arash himself (the reference portrait), head and shoulders
a = Image.open(os.path.join(M, "ref", "arash_ref.jpg")).convert("RGB").crop((170, 40, 910, 780))
A = finish(a, "A")

# B: the open backpack on the bed (the episode's key object)
b = Image.open(os.path.join(M, "ep01", "img", "19.png")).convert("RGB").crop((160, 30, 720, 590))
B = finish(b, "B")

# C: name as a logo on dark blue, with a small backpack shape
C = Image.new("RGB", (S, S), (18, 26, 44))
g = Image.new("L", (S, S), 0)
ImageDraw.Draw(g).ellipse([100, 60, 700, 660], fill=110)
C.paste((200, 140, 70), (0, 0), g.filter(ImageFilter.GaussianBlur(140)))
d = ImageDraw.Draw(C)
cx = S // 2
# backpack: body, flap, pocket, strap
d.rounded_rectangle([cx - 110, 170, cx + 110, 430], 60, fill=(235, 225, 205))
d.rounded_rectangle([cx - 110, 170, cx + 110, 250], 50, fill=(200, 150, 80))
d.rounded_rectangle([cx - 70, 320, cx + 70, 400], 20, outline=(18, 26, 44), width=10)
d.arc([cx - 60, 110, cx + 60, 220], 180, 360, fill=(235, 225, 205), width=18)
d.text((cx, 560), "کوله‌پشتی", font=f(130), fill=(245, 238, 225), anchor="mm", direction="rtl", language="fa")
C.save(os.path.join(HERE, "avatar_C.png"))

# preview as YouTube shows it (circles)
prev = Image.new("RGB", (3 * 300 + 40, 340), (240, 240, 240))
mask = Image.new("L", (280, 280), 0)
ImageDraw.Draw(mask).ellipse([0, 0, 279, 279], fill=255)
for i, im in enumerate((A, B, C)):
    prev.paste(im.resize((280, 280), Image.LANCZOS), (20 + i * 300, 30), mask)
prev.save(os.path.join(HERE, "avatar_preview.png"))
print("ok")
