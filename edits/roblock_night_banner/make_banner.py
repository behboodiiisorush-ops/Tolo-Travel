# «Roblock Night» YouTube channel banner 2560x1440 — blocky night city, moon, extruded block title
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 2560, 1440
SX0, SY0, SX1, SY1 = (W - 1546) // 2, (H - 423) // 2, (W + 1546) // 2, (H + 423) // 2
r = np.random.default_rng(5)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
t = yy / H
sky = (np.array([18, 8, 48]) * (1 - t)[..., None] + np.array([70, 20, 110]) * t[..., None])
sky += np.exp(-(((xx - W / 2) / 1100) ** 2 + ((yy - H * .62) / 300) ** 2))[..., None] * np.array([90, 30, 140])
img = Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8)).convert('RGBA')
d = ImageDraw.Draw(img)
# square "pixel" stars
for _ in range(420):
    x, y = r.uniform(0, W), r.uniform(0, H * .75); s = int(r.choice([3, 4, 6, 8]))
    d.rectangle((x, y, x + s, y + s), fill=(255, 255, 255, int(r.uniform(90, 255))))
# blocky moon (top right, outside the safe area)
mx, my, R, c = 2150, 300, 150, 30
moon = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dm = ImageDraw.Draw(moon)
for i in range(-R, R, c):
    for j in range(-R, R, c):
        if (i + c / 2) ** 2 + (j + c / 2) ** 2 < R * R:
            v = int(r.uniform(225, 255))
            dm.rectangle((mx + i, my + j, mx + i + c - 2, my + j + c - 2), fill=(v, v, int(v * .85), 255))
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((mx - 260, my - 260, mx + 260, my + 260), fill=(255, 240, 200, 110))
img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(70)))
img = Image.alpha_composite(img, moon)

# voxel skyline: two layers of block buildings with lit windows
def skyline(base, hmin, hmax, col, wincol, dens, seed):
    rr = np.random.default_rng(seed)
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    x = -20
    while x < W:
        bw = int(rr.uniform(90, 240)); bh = int(rr.uniform(hmin, hmax))
        top = base - bh
        dl.rectangle((x, top, x + bw, H), fill=col)
        if rr.random() < .4:                      # stepped roof block
            dl.rectangle((x + bw * .25, top - 40, x + bw * .7, top), fill=col)
        for wy in range(int(top + 24), H, 44):
            for wx in range(int(x + 16), int(x + bw - 26), 38):
                if rr.random() < dens:
                    dl.rectangle((wx, wy, wx + 20, wy + 24), fill=wincol + (int(rr.uniform(150, 255)),))
        x += bw + int(rr.uniform(4, 30))
    return L
img = Image.alpha_composite(img, skyline(H - 120, 250, 620, (40, 20, 80, 255), (150, 120, 255), .25, 1).filter(ImageFilter.GaussianBlur(1.5)))
img = Image.alpha_composite(img, skyline(H, 220, 520, (14, 8, 30, 255), (255, 200, 80), .3, 2))

a = np.array(img).astype(np.float32)
plate = np.exp(-(((xx - W / 2) / 900) ** 4 + ((yy - H / 2) / 250) ** 4))[..., None]
a[..., :3] *= 1 - plate * .45
img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(img)

# title with a block (3D) extrusion
F = lambda n: ImageFont.truetype('ArchivoBlack-Regular.ttf', n)
title = 'ROBLOCK NIGHT'
n = 260
while d.textlength(title, font=F(n)) > 1400: n -= 4
f = F(n); tw = d.textlength(title, font=f)
x0, y0 = W / 2 - tw / 2 - 12, H / 2 - 70
L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
for k in range(26, 0, -1):                          # extrusion down-right
    dl.text((x0 + k, y0 + k), title, font=f, fill=(60 + k, 20, 120 + k * 2, 255), anchor='lm')
dl.text((x0, y0), title, font=f, fill=(255, 255, 255, 255), anchor='lm', stroke_width=6, stroke_fill=(25, 10, 60))
night_x = x0 + d.textlength('ROBLOCK ', font=f)
dl.text((night_x, y0), 'NIGHT', font=f, fill=(255, 205, 40, 255), anchor='lm', stroke_width=6, stroke_fill=(25, 10, 60))
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(L.getchannel('A').filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .7)))
img = Image.alpha_composite(img.convert('RGBA'), sh); img = Image.alpha_composite(img, L)
d = ImageDraw.Draw(img)
# subtitle bar
FA = ImageFont.truetype('Vazirmatn-FD-ExtraBold.ttf', 62)
sub = 'ماجراجویی‌های شبانه'
sw = d.textlength(sub, font=FA, direction='rtl', language='fa')
by = H / 2 + 120
d.rectangle((W / 2 - sw / 2 - 50, by - 50, W / 2 + sw / 2 + 50, by + 50), fill=(255, 205, 40))
d.rectangle((W / 2 - sw / 2 - 50 + 10, by + 50, W / 2 + sw / 2 + 60, by + 60), fill=(120, 60, 10))
d.rectangle((W / 2 + sw / 2 + 50, by - 40, W / 2 + sw / 2 + 60, by + 60), fill=(120, 60, 10))
d.text((W / 2, by), sub, font=FA, fill=(30, 12, 60), anchor='mm', direction='rtl', language='fa')
out = img.convert('RGB'); out.save('roblock_night_banner.jpg', quality=92)
g = out.copy(); ImageDraw.Draw(g).rectangle((SX0, SY0, SX1, SY1), outline=(0, 255, 0), width=6)
g.resize((1280, 720)).save('/tmp/claude-0/-home-user-Tolo-Travel/ea4adb9f-4749-5562-99bd-ef71969f8cac/scratchpad/rb.jpg')
print(n, tw)
