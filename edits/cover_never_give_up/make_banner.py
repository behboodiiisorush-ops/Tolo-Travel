# YouTube channel banner 2560x1440, text only: NEVER GIVE UP inside the safe area (1546x423, centred)
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 2560, 1440
SX0, SY0, SX1, SY1 = (W - 1546) // 2, (H - 423) // 2, (W + 1546) // 2, (H + 423) // 2
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
bg = np.zeros((H, W, 3), np.float32) + np.array([14, 14, 18])
glow = np.exp(-(((xx - W / 2) / 900) ** 2 + ((yy - H / 2) / 330) ** 2))[..., None]
bg += glow * np.array([255, 110, 20]) * .38
# diagonal speed stripes (outside the text, seen on TV / desktop)
r = np.random.default_rng(4)
st = Image.new('L', (W, H), 0); d = ImageDraw.Draw(st)
for _ in range(70):
    x = r.uniform(-400, W); w = r.uniform(4, 26); L = r.uniform(300, 1100); y = r.uniform(0, H)
    d.polygon([(x, y), (x + w, y), (x + w + L * .45, y - L), (x + L * .45, y - L)], fill=int(r.uniform(25, 90)))
st = np.array(st.filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
bg = bg * (1 - st * .5) + np.array([255, 120, 30]) * st * .5
bg *= np.clip(1.3 - np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 1.5, .25, 1)[..., None]
bg += r.normal(0, 5, (H, W, 1))
img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')

A = lambda n: ImageFont.truetype('Anton-Regular.ttf', n)
FA = ImageFont.truetype('Vazirmatn-FD-ExtraBold.ttf', 64)
t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
n = 400
while True:
    bw = sum(d.textlength(s, font=A(n)) for s in ('NEVER ', 'GIVE UP'))
    if bw <= 1440: break
    n -= 4
f = A(n)
x = W / 2 - bw / 2
cy = H / 2 - 82
d.text((x, cy), 'NEVER ', font=f, fill=(255, 255, 255, 255), anchor='lm')
d.text((x + d.textlength('NEVER ', font=f), cy), 'GIVE UP', font=f, fill=(255, 128, 30, 255), anchor='lm')
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(t.getchannel('A').filter(ImageFilter.GaussianBlur(18)).point(lambda a: int(a * .85)))
img = Image.alpha_composite(img, sh); img = Image.alpha_composite(img, t)
d = ImageDraw.Draw(img)
bb = d.textbbox((x, cy), 'NEVER GIVE UP', font=f, anchor='lm')
yl = bb[3] + 34
d.rectangle((W / 2 - 720, yl, W / 2 - 330, yl + 6), fill=(255, 128, 30))
d.rectangle((W / 2 + 330, yl, W / 2 + 720, yl + 6), fill=(255, 128, 30))
d.text((W / 2, yl + 3), 'KYOKUSHIN KARATE', font=A(58), fill=(235, 235, 235), anchor='mm')
d.text((W / 2, yl + 82), 'هرگز تسلیم نشو', font=FA, fill=(255, 128, 30), anchor='mm')
print('text box', bb, 'bottom', yl + 120, 'safe', (SX0, SY0, SX1, SY1))
out = img.convert('RGB'); out.save('never_give_up_banner.jpg', quality=92)
g = out.copy(); dg = ImageDraw.Draw(g); dg.rectangle((SX0, SY0, SX1, SY1), outline=(0, 255, 0), width=6)
g.resize((1280, 720)).save('/tmp/claude-0/-home-user-Tolo-Travel/ea4adb9f-4749-5562-99bd-ef71969f8cac/scratchpad/banner_check.jpg')
