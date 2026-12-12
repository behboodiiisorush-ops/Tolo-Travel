"""Draw the flat cartoon faces (2D decals) for blocky characters -> faces/<name>.png"""
from PIL import Image, ImageDraw
S = 1024
INK = (20, 16, 14, 255)
WH = (255, 255, 255, 255)
RED = (120, 20, 25, 255)
TONG = (225, 95, 95, 255)


def new():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def eye(d, cx, cy, w, h, look=(0, 0), lid=0.0):
    d.ellipse((cx - w, cy - h, cx + w, cy + h), fill=INK)
    d.ellipse((cx - w * 0.45 + look[0], cy - h * 0.6 + look[1], cx - w * 0.05 + look[0], cy - h * 0.15 + look[1]), fill=WH)
    if lid:   # sly half-closed: a thick flat lid line cuts the top
        top = cy - h + lid * 2 * h
        d.rectangle((cx - w - 6, cy - h - 6, cx + w + 6, top), fill=(0, 0, 0, 0))
        d.line((cx - w - 10, top, cx + w + 10, top), fill=INK, width=22)


def brow(d, x0, y0, x1, y1, w=34):
    d.line((x0, y0, x1, y1), fill=INK, width=w)
    for x, y in ((x0, y0), (x1, y1)):
        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=INK)


def sly(d):      # lying: half-lidded eyes looking aside, one brow up
    eye(d, 340, 470, 62, 80, look=(18, 0), lid=0.38)
    eye(d, 684, 470, 62, 80, look=(18, 0), lid=0.38)
    brow(d, 260, 330, 420, 350)
    brow(d, 610, 320, 770, 270)


def smirk():
    im, d = new(); sly(d)
    d.arc((380, 560, 720, 780), 20, 150, fill=INK, width=30)      # crooked smile
    return im


def talk():
    im, d = new(); sly(d)
    d.chord((400, 600, 700, 820), 0, 180, fill=RED)
    d.chord((470, 720, 630, 830), 180, 360, fill=TONG)
    d.rectangle((425, 712, 675, 748), fill=WH)
    d.arc((400, 600, 700, 820), 0, 180, fill=INK, width=14)
    d.line((400, 710, 700, 710), fill=INK, width=14)
    return im


def shock():
    im, d = new()
    for cx in (330, 694):
        d.ellipse((cx - 120, 330, cx + 120, 600), fill=WH, outline=INK, width=20)
        d.ellipse((cx - 50, 410, cx + 50, 530), fill=INK)
        d.ellipse((cx - 30, 420, cx - 5, 450), fill=WH)
    brow(d, 230, 230, 420, 200)
    brow(d, 604, 200, 794, 230)
    d.ellipse((440, 650, 584, 860), fill=RED, outline=INK, width=18)
    return im


def mom_smile():
    im, d = new()
    for cx in (340, 684):
        d.ellipse((cx - 55, 400, cx + 55, 540), fill=INK)
        d.ellipse((cx - 30, 420, cx - 5, 455), fill=WH)
        for k in (-1, 0, 1):                       # lashes
            d.line((cx + k * 40, 405, cx + k * 62, 360), fill=INK, width=14)
    brow(d, 260, 330, 410, 310, 26); brow(d, 614, 310, 764, 330, 26)
    d.arc((400, 560, 624, 740), 20, 160, fill=(150, 40, 50, 255), width=34)
    return im


def worried():
    im, d = new()
    for cx in (340, 684):
        d.ellipse((cx - 62, 400, cx + 62, 560), fill=INK)
        d.ellipse((cx - 32, 425, cx - 4, 460), fill=WH)
    brow(d, 250, 330, 410, 290); brow(d, 614, 290, 774, 330)
    d.arc((430, 680, 594, 800), 200, 340, fill=INK, width=28)
    return im


for name, fn in (("smirk", smirk), ("talk", talk), ("shock", shock), ("mom_smile", mom_smile), ("worried", worried)):
    fn().save("faces/%s.png" % name)
prev = Image.new("RGBA", (S * 3, S), (210, 150, 105, 255))
for i, n in enumerate(("smirk", "talk", "shock")):
    prev.alpha_composite(Image.open("faces/%s.png" % n), (i * S, 0))
prev.convert("RGB").resize((S * 3 // 4, S // 4)).save("faces/preview.png")
