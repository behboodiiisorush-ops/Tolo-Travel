"""YouTube thumbnails (1280x720) from the episode stills.  python3 thumb.py -> thumb/A.png B.png C.png"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
W, H = 1280, 720


def f(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


def base(name, crop=None):
    im = Image.open(os.path.join(HERE, "img", name + ".png")).convert("RGB")
    if crop:
        im = im.crop(crop)
    im = im.resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.15)
    im = ImageEnhance.Color(im).enhance(1.15)
    # vignette
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse([-200, -150, W + 200, H + 150], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(120))
    return Image.composite(im, ImageEnhance.Brightness(im).enhance(0.45), v)


def text(im, xy, s, size, fill, anchor="mm", stroke=10):
    d = ImageDraw.Draw(im)
    d.text(xy, s, font=f(size), fill=fill, anchor=anchor, direction="rtl", language="fa",
           stroke_width=stroke, stroke_fill=(0, 0, 0))


def tag(im):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([W - 300, H - 92, W - 24, H - 24], 14, fill=(200, 40, 40))
    text(im, (W - 162, H - 60), "کوله‌پشتی ۱", 40, (255, 255, 255), stroke=0)


def stamp(im, xy, s, size, angle):
    t = Image.new("RGBA", (900, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    bb = d.textbbox((450, 150), s, font=f(size), anchor="mm", direction="rtl", language="fa")
    d.rounded_rectangle([bb[0] - 30, bb[1] - 20, bb[2] + 30, bb[3] + 20], 18, outline=(230, 40, 40), width=12)
    d.text((450, 150), s, font=f(size), fill=(230, 40, 40), anchor="mm", direction="rtl", language="fa")
    t = t.rotate(angle, resample=Image.BICUBIC, expand=True)
    im.paste(t, (int(xy[0] - t.width / 2), int(xy[1] - t.height / 2)), t)


os.makedirs(os.path.join(HERE, "thumb"), exist_ok=True)

# A: hiding from the searchlight
a = base("29")
text(a, (470, 105), "قاچاقی", 140, (255, 214, 60))
text(a, (130, 115), "از مرز", 100, (255, 255, 255))
tag(a)
a.save(os.path.join(HERE, "thumb", "A.png"))

# B: alone in the snow at night + «رد شد»
b = base("01")
text(b, (1040, 160), "بدون", 120, (255, 255, 255))
text(b, (1040, 300), "گذرنامه", 140, (255, 214, 60))
stamp(b, (1060, 490), "رد شد", 110, 12)
tag(b)
b.save(os.path.join(HERE, "thumb", "B.png"))

# C: running downhill
c = base("31")
text(c, (980, 140), "بدوید!", 170, (255, 214, 60))
tag(c)
c.save(os.path.join(HERE, "thumb", "C.png"))
print("ok")
