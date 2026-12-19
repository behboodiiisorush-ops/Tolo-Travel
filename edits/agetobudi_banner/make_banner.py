# agetobudi YouTube channel banner 2560x1440 — dark foggy forest, red glow, POV viewfinder; text in the safe area
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 2560, 1440
SX0, SY0, SX1, SY1 = (W - 1546) // 2, (H - 423) // 2, (W + 1546) // 2, (H + 423) // 2
r = np.random.default_rng(11)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# sky / fog gradient (cold blue)
bg = np.zeros((H, W, 3), np.float32)
fog = np.exp(-((yy - H * .55) / (H * .45)) ** 2)[..., None]
bg += np.array([10, 18, 30]) + fog * np.array([28, 58, 85])
img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8))

# tree layers: far = light + blurred, near = black + sharp
for layer, (n, col, blur, wmin, wmax) in enumerate([(70, (40, 66, 88), 10, 8, 24), (45, (22, 36, 50), 5, 16, 40),
                                                    (26, (8, 12, 18), 1.5, 30, 80)]):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for _ in range(n):
        x = r.uniform(-50, W + 50); w = r.uniform(wmin, wmax)
        if layer == 2 and SX0 - 60 < x < SX1 + 60 and r.random() < .7:
            continue                                   # keep the centre open for the text
        d.polygon([(x - w / 2, H), (x + w / 2, H), (x + w * .3, -20), (x - w * .3, -20)], fill=col + (255,))
        for _ in range(int(r.integers(2, 6))):          # branches
            y = r.uniform(0, H * .6); s = 1 if r.random() < .5 else -1; ln = r.uniform(60, 260) * (1 + layer * .4)
            d.line([(x, y), (x + s * ln, y - ln * r.uniform(.3, .9))], fill=col + (255,), width=max(2, int(w * .18)))
    L = L.filter(ImageFilter.GaussianBlur(blur))
    img.paste(L, (0, 0), L)
    # fog between layers
    f = np.clip(np.exp(-((yy - H * .62) / (H * .28)) ** 2) * .22, 0, 1)[..., None]
    a = np.array(img).astype(np.float32); a = a * (1 - f) + np.array([70, 100, 125]) * f
    img = Image.fromarray(a.astype(np.uint8))

a = np.array(img).astype(np.float32)
# red glow from the ground + vignette
red = np.exp(-(((xx - W / 2) / 1300) ** 2 + ((yy - H * 1.02) / 330) ** 2))[..., None]
a += red * np.array([230, 20, 20]) * .75
a += np.exp(-(((xx - W / 2) / 900) ** 2 + ((yy - H / 2) / 260) ** 2))[..., None] * np.array([0, 0, 0])
vig = np.clip(1.35 - np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 1.7, .2, 1)[..., None]
a *= vig
# dark plate behind the text for readability
plate = np.exp(-(((xx - W / 2) / 900) ** 4 + ((yy - H / 2) / 260) ** 4))[..., None]
a *= 1 - plate * .55
a += r.normal(0, 4, (H, W, 1))
# red embers
img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
E = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(E)
for _ in range(260):
    x = r.uniform(0, W); y = H - abs(r.normal(0, 360)); s = r.uniform(1.5, 5)
    d.ellipse((x - s, y - s, x + s, y + s), fill=(255, int(r.uniform(40, 110)), 40, int(r.uniform(90, 230))))
img = Image.alpha_composite(img, E.filter(ImageFilter.GaussianBlur(1.2)))

d = ImageDraw.Draw(img)
FA = lambda n: ImageFont.truetype('Vazirmatn-FD-ExtraBold.ttf', n)
AN = lambda n: ImageFont.truetype('Anton-Regular.ttf', n)
IN = lambda n: ImageFont.truetype('Inter.ttf', n)
RED = (235, 28, 36)

# viewfinder (outside the safe area: seen on desktop / TV)
m, cl, th = 150, 150, 10
for (x, y, sx, sy) in [(m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)]:
    d.rectangle(sorted([x, x + sx * cl]) + [0, 0][:0] and (min(x, x + sx * cl), min(y, y + sy * th), max(x, x + sx * cl), max(y, y + sy * th)), fill=(240, 240, 240))
    d.rectangle((min(x, x + sx * th), min(y, y + sy * cl), max(x, x + sx * th), max(y, y + sy * cl)), fill=(240, 240, 240))
d.ellipse((m + 50, m + 60, m + 90, m + 100), fill=RED)
d.text((m + 110, m + 80), 'REC  POV', font=IN(54), fill=(240, 240, 240), anchor='lm')
bx, by = W - m - 230, m + 55
d.rectangle((bx, by, bx + 160, by + 56), outline=(240, 240, 240), width=6); d.rectangle((bx + 160, by + 16, bx + 172, by + 40), fill=(240, 240, 240))
for i in range(4): d.rectangle((bx + 14 + i * 36, by + 13, bx + 40 + i * 36, by + 43), fill=(240, 240, 240))

# ---- safe area: logo + titles ----
logo = Image.open('../../blender/brand/agetobudi_logo_round.png').convert('RGBA').resize((400, 400), Image.LANCZOS)
lx, ly = SX0 + 40, H // 2 - 200
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((lx - 10, ly - 10, lx + 410, ly + 410), fill=(235, 30, 30, 200))
img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(30)))
img.alpha_composite(logo, (lx, ly))
d = ImageDraw.Draw(img)
tx = lx + 400 + 70            # text column left edge
cw = SX1 - 30 - tx            # column width
cx = tx + cw / 2
# line 1: داستان‌های POV
t1, t2 = 'داستان‌های ', 'POV'
f1, f2 = FA(150), AN(190)
w1 = d.textlength(t1, font=f1, direction='rtl', language='fa'); w2 = d.textlength(t2, font=f2)
x0 = cx - (w1 + w2) / 2
y1 = H / 2 - 95
d.text((x0, y1 + 8), t2, font=f2, fill=RED, anchor='lm', stroke_width=4, stroke_fill=(40, 0, 0))
d.text((x0 + w2 + w1, y1), t1, font=f1, fill=(255, 255, 255), anchor='rm', direction='rtl', language='fa',
       stroke_width=4, stroke_fill=(0, 0, 0))
# line 2: AGETOBUDI (spaced) with red bars
name = 'A G E T O B U D I'
d.text((cx, H / 2 + 62), name, font=AN(86), fill=(245, 245, 245), anchor='mm')
nw = d.textlength(name, font=AN(86))
d.rectangle((cx - nw / 2 - 150, H / 2 + 58, cx - nw / 2 - 30, H / 2 + 66), fill=RED)
d.rectangle((cx + nw / 2 + 30, H / 2 + 58, cx + nw / 2 + 150, H / 2 + 66), fill=RED)
# line 3: tagline
d.text((cx, H / 2 + 158), 'داستان رو از چشم خودت ببین', font=FA(56),
       fill=(215, 215, 215), anchor='mm', direction='rtl', language='fa')
out = img.convert('RGB'); out.save('agetobudi_banner.jpg', quality=92)
g = out.copy(); ImageDraw.Draw(g).rectangle((SX0, SY0, SX1, SY1), outline=(0, 255, 0), width=6)
g.resize((1280, 720)).save('/tmp/claude-0/-home-user-Tolo-Travel/ea4adb9f-4749-5562-99bd-ef71969f8cac/scratchpad/ab.jpg')
print('col', tx, cw, 'line1 width', w1 + w2)
