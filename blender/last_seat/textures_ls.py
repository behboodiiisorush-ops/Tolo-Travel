"""Textures for «آخرین صندلی»: the TV news screen and Kian's note.  python3 textures_ls.py -> tex/*.png"""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
os.makedirs(os.path.join(HERE, "tex"), exist_ok=True)


def F(s):
    return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)


def ctext(d, cx, y, s, font, fill):
    w = d.textlength(s, font=font, direction="rtl")
    d.text((cx - w / 2, y), s, font=font, fill=fill, direction="rtl")


# --- TV: a plain news screen (no channel logo): dark studio, red "urgent" strip, the headline
W, H = 1280, 720
im = Image.new("RGB", (W, H), (14, 22, 44))
d = ImageDraw.Draw(im)
for y in range(H):                                   # soft vertical gradient
    k = y / H
    d.line([(0, y), (W, y)], fill=(int(18 + 20 * k), int(28 + 18 * k), int(58 + 30 * k)))
# a map-like grey shape and a big arrow out of the city (no real place)
d.ellipse((150, 120, 560, 430), outline=(120, 140, 170), width=6)
d.polygon([(560, 280), (760, 200), (760, 250), (980, 250), (980, 310), (760, 310), (760, 360)], fill=(230, 70, 60))
ctext(d, 355, 250, "شهر", F(54), (200, 210, 230))
d.rectangle((0, 470, W, 560), fill=(200, 20, 30))
ctext(d, W / 2, 478, "خبر فوری", F(62), (255, 255, 255))
d.rectangle((0, 560, W, 700), fill=(245, 245, 245))
ctext(d, W / 2, 575, "آخرین اتوبوس خروج از شهر: ساعت ۸", F(70), (20, 20, 30))
d.rectangle((1080, 30, 1250, 100), fill=(0, 0, 0))
ctext(d, 1165, 32, "۷:۴۸", F(50), (255, 255, 255))
im.save(os.path.join(HERE, "tex", "tv_news.png"))

# --- Kian's note: torn notebook paper, blue lines, the words in blue "pen", a little bus drawn under them
W, H = 900, 640
rnd = random.Random(4)
im = Image.new("RGB", (W, H), (246, 242, 228))
d = ImageDraw.Draw(im)
for y in range(90, H, 70):
    d.line([(30, y), (W - 30, y)], fill=(170, 190, 225), width=3)
d.line([(W - 110, 0), (W - 110, H)], fill=(230, 150, 150), width=3)
ink = (25, 45, 150)
f = F(84)
ctext(d, W / 2 - 40, 120, "داداش،", f, ink)
ctext(d, W / 2 - 20, 250, "اتوبوس بعدی منتظرتم.", F(70), ink)
# a child's drawing of a bus and a heart
bx, by = 250, 430
d.rounded_rectangle((bx, by, bx + 300, by + 120), 18, outline=ink, width=7)
for k in range(4):
    d.rectangle((bx + 25 + 65 * k, by + 22, bx + 75 + 65 * k, by + 62), outline=ink, width=5)
for wx in (bx + 60, bx + 240):
    d.ellipse((wx - 28, by + 100, wx + 28, by + 156), outline=ink, width=7)
hx, hy = 680, 470
d.polygon([(hx, hy + 70), (hx - 55, hy + 10), (hx - 30, hy - 25), (hx, hy), (hx + 30, hy - 25), (hx + 55, hy + 10)], outline=(200, 30, 50), width=7)
# torn top edge + fold lines + grain
mask = Image.new("L", (W, H), 255)
md = ImageDraw.Draw(mask)
pts = [(0, 0)] + [(x, rnd.randint(0, 18)) for x in range(0, W + 1, 25)] + [(W, 0)]
md.polygon(pts, fill=0)
d.line([(W / 2, 0), (W / 2, H)], fill=(215, 210, 195), width=4)
d.line([(0, H / 2), (W, H / 2)], fill=(215, 210, 195), width=4)
im = im.filter(ImageFilter.GaussianBlur(0.6))
bg = Image.new("RGB", (W, H), (40, 40, 45))
im = Image.composite(im, bg, mask)
im.save(os.path.join(HERE, "tex", "note.png"))
print("ok")
