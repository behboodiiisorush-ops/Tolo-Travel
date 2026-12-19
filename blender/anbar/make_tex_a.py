"""The printed warehouse plan on the outside wall (no words: walls, racks, the blue rack, exits as green arrows,
a red dot). -> tex/plan.png"""
from PIL import Image, ImageDraw
W, H = 600, 840                      # board 0.6 x 0.84 m; plan x: -10..10 -> width, y: -15..15 -> height
im = Image.new("RGB", (W, H), (236, 234, 226))
d = ImageDraw.Draw(im)
def P(x, y):
    return (60 + (x + 10) / 20 * (W - 120), 60 + (15 - y) / 30 * (H - 120))
d.rectangle([P(-10, 15), P(10, -15)], outline=(20, 20, 24), width=8)
for xc in (-6, -2, 2, 6):
    for y0, y1 in ((-12, -1.2), (1.2, 12)):
        col = (160, 160, 165)
        d.rectangle([P(xc - 0.55, y1), P(xc + 0.55, y0)], fill=col, outline=(60, 60, 64), width=2)
d.rectangle([P(1.45, -3.9), P(2.55, -6.6)], fill=(40, 90, 220))           # the blue rack
d.rectangle([P(-1.0, 15.3), P(1.0, 14.7)], fill=(240, 240, 240))          # main door gap
d.rectangle([P(-10.3, 0.6), P(-9.7, -0.6)], fill=(240, 240, 240))         # side door gap
for (x, y), (dx, dy) in (((0, 13.2), (0, 1.2)), ((-8.4, 0), (-1.2, 0))):
    a, b = P(x, y), P(x + dx, y + dy)
    d.line([a, b], fill=(20, 160, 60), width=12)
    ux, uy = (b[0] - a[0]), (b[1] - a[1]); n = (ux * ux + uy * uy) ** .5; ux, uy = ux / n, uy / n
    d.polygon([(b[0] + ux * 22, b[1] + uy * 22), (b[0] - uy * 18, b[1] + ux * 18), (b[0] + uy * 18, b[1] - ux * 18)],
              fill=(20, 160, 60))
x, y = P(-10.9, 4)
d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(220, 30, 30))
im.save("tex/plan.png")
