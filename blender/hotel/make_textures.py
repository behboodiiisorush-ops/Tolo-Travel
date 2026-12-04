"""Textures for «هتل هزار اتاق»: key board (hook 199 empty), plate 199, the invitation (no name, no signature),
the lift panel (a smudge hides the top), the lift indicator, the TV news (flood)."""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
OUT = os.path.join(HERE, "textures")
os.makedirs(OUT, exist_ok=True)
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def font(s):
    return ImageFont.truetype(F, s, layout_engine=ImageFont.Layout.RAQM)


def fa(d, xy, txt, s, fill, anchor="mm"):
    d.text(xy, txt, font=font(s), fill=fill, anchor=anchor, direction="rtl", language="fa")


# key board: 4 rows x 10 hooks, 180..219; 199 (row 1, col 9) is empty
W, H = 1800, 800
im = Image.new("RGB", (W, H), (62, 34, 20))
d = ImageDraw.Draw(im)
d.rectangle((14, 14, W - 14, H - 14), outline=(150, 110, 55), width=10)
for r in range(4):
    for c in range(10):
        n = 180 + r * 10 + c
        x = int((c + 0.5) * W / 10)
        y = int((r + 0.5) * H / 4)
        d.ellipse((x - 9, y - 50, x + 9, y - 32), fill=(190, 150, 80))
        fa(d, (x, y + 40), str(n).translate(FA), 46, (225, 195, 130))
im.save(os.path.join(OUT, "keyboard.png"))
# door plate 199
im = Image.new("RGB", (520, 240), (196, 152, 78))
d = ImageDraw.Draw(im)
d.rectangle((8, 8, 511, 231), outline=(110, 80, 35), width=8)
fa(d, (260, 122), "۱۹۹", 150, (50, 32, 14))
im.save(os.path.join(OUT, "plate199.png"))
# the invitation: black card, gold border, no name, no signature
im = Image.new("RGB", (540, 780), (16, 14, 14))
d = ImageDraw.Draw(im)
d.rectangle((24, 24, 515, 755), outline=(196, 156, 80), width=6)
d.rectangle((44, 44, 495, 735), outline=(120, 92, 46), width=2)
fa(d, (270, 170), "دعوت‌نامه", 74, (214, 176, 96))
fa(d, (270, 330), "شما دعوت شده‌اید", 44, (214, 176, 96))
fa(d, (270, 410), "هتل هزار اتاق", 44, (214, 176, 96))
fa(d, (270, 490), "اتاق شما آماده است", 38, (170, 140, 80))
d.line((150, 620, 390, 620), fill=(120, 92, 46), width=2)
fa(d, (270, 660), "امضا: —", 30, (120, 92, 46))
im.save(os.path.join(OUT, "invitation.png"))
# lift panel (360 x 720): brushed steel, 2 x 6 numbered buttons; the top centre left blank (smudge + hidden button)
im = Image.new("RGB", (360, 720), (150, 148, 142))
d = ImageDraw.Draw(im)
for y in range(0, 720, 3):
    g = 140 + (y * 37 % 17)
    d.line((0, y, 360, y), fill=(g, g - 2, g - 6))
d.rectangle((6, 6, 353, 713), outline=(90, 88, 84), width=6)
labels = ["۱۱", "۱۲", "۹", "۱۰", "۷", "۸", "۵", "۶", "۳", "۴", "۱", "۲"]
for k, lb in enumerate(labels):
    r, c = divmod(k, 2)
    x = 110 if c == 0 else 250
    y = 200 + r * 82
    d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=(70, 68, 66), outline=(210, 205, 195), width=4)
    fa(d, (x, y + 2), lb, 30, (240, 236, 226))
fa(d, (180, 690), "همکف", 26, (40, 40, 40))
im.save(os.path.join(OUT, "lift_panel.png"))
# lift indicator above the doors
im = Image.new("RGB", (700, 220), (20, 12, 8))
d = ImageDraw.Draw(im)
d.polygon([(110, 150), (150, 70), (190, 150)], fill=(255, 150, 60))
fa(d, (420, 112), "همکف", 90, (255, 150, 60))
im.save(os.path.join(OUT, "lift_indicator.png"))
# TV: news about the flood (no logos, no place names)
im = Image.new("RGB", (960, 540), (24, 40, 70))
d = ImageDraw.Draw(im)
for k in range(14):                                       # muddy water
    y = 250 + k * 14
    d.rectangle((0, y, 960, y + 14), fill=(60 + k * 3, 52 + k * 2, 38 + k))
for x in (120, 300, 520, 760):                            # half-drowned posts
    d.rectangle((x, 140, x + 16, 300), fill=(20, 20, 24))
d.rectangle((0, 430, 960, 500), fill=(190, 30, 40))
fa(d, (480, 465), "هشدار سیل — از ساختمان خارج نشوید", 40, "white")
d.rectangle((24, 24, 170, 70), fill=(190, 30, 40))
fa(d, (97, 47), "فوری", 32, "white")
im.save(os.path.join(OUT, "tv_flood.png"))
print("textures ok")
