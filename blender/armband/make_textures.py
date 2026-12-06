"""Facade textures for the city (no text, no signs, no logos).   python3 make_textures.py -> textures/*.png"""
import os, random
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "textures")
os.makedirs(OUT, exist_ok=True)
WALLS = [(178, 150, 120), (150, 120, 105), (196, 182, 160), (120, 112, 108), (170, 110, 90), (140, 150, 160)]
for k, wall in enumerate(WALLS):
    rnd = random.Random(k)
    W, H = 512, 1024
    im = Image.new("RGB", (W, H), wall)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8):                                   # faint plaster bands
        if rnd.random() < 0.15:
            d.line([(0, y), (W, y)], fill=tuple(max(0, c - 10) for c in wall))
    cols, rows = 4, 8
    for r in range(rows):
        for c in range(cols):
            x0 = 40 + c * (W - 80) // cols + 14
            y0 = 40 + r * (H - 220) // rows + 10
            x1, y1 = x0 + (W - 80) // cols - 34, y0 + (H - 220) // rows - 40
            lit = rnd.random() < 0.45
            glass = rnd.choice([(255, 214, 140), (255, 190, 110), (250, 236, 190)]) if lit else (34, 38, 52)
            d.rectangle([x0 - 5, y0 - 5, x1 + 5, y1 + 5], fill=tuple(max(0, c_ - 40) for c_ in wall))
            d.rectangle([x0, y0, x1, y1], fill=glass)
            d.line([((x0 + x1) // 2, y0), ((x0 + x1) // 2, y1)], fill=(60, 55, 50), width=3)
            if lit and rnd.random() < 0.5:                      # curtain
                d.rectangle([x0, y0, x0 + (x1 - x0) // 3, y1], fill=(200, 120, 90))
    # ground floor: a shop front (plain glass, warm light, no sign)
    d.rectangle([20, H - 170, W - 20, H - 10], fill=(70, 50, 40))
    d.rectangle([40, H - 150, W - 40, H - 30], fill=(255, 205, 140) if k % 2 == 0 else (240, 230, 200))
    for x in range(40, W - 40, 110):
        d.line([(x, H - 150), (x, H - 30)], fill=(70, 50, 40), width=6)
    im.save(os.path.join(OUT, f"facade{k}.png"))
# emission mask: windows glow, walls do not
for k in range(len(WALLS)):
    im = Image.open(os.path.join(OUT, f"facade{k}.png")).convert("RGB")
    px = im.load()
    m = Image.new("L", im.size, 0)
    mp = m.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            r, g, b = px[x, y]
            if r > 230 and g > 170:
                mp[x, y] = 255
    m.save(os.path.join(OUT, f"facade{k}_glow.png"))
print("ok")
