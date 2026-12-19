# YouTube cover «Never Give Up» (1280x720) from the user's certificate photo
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1280, 720
u = cv2.imread('up.png'); m = cv2.imread('mask.png', 0)
# grade: the photo is washed out -> more contrast and a warmer, punchier look
f = u.astype(np.float32) / 255
f = np.clip((f - .5) * 1.28 + .47, 0, 1)
hsv = cv2.cvtColor((f * 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
hsv[..., 1] *= 1.15
g = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)

# background: the dojo itself, blurred, dark, cool
bgs = cv2.resize(g, (W, int(W * g.shape[0] / g.shape[1])))[300:300 + H]
bgs = cv2.GaussianBlur(bgs, (0, 0), 18).astype(np.float32)
gray = bgs.mean(2, keepdims=True)
bg = (gray * np.array([1.25, .85, .55]) * .32)            # dark blue-ish (bgr)
yy, xx = np.mgrid[0:H, 0:W]
glow = np.exp(-(((xx - 900) / 420) ** 2 + ((yy - 330) / 330) ** 2))[..., None]
bg = bg + glow * np.array([20, 90, 255]) * .55              # orange glow behind them
vig = np.clip(1.25 - np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 1.2, .3, 1)[..., None]
bg = np.clip(bg * vig, 0, 255).astype(np.uint8)
canvas = Image.fromarray(cv2.cvtColor(bg, cv2.COLOR_BGR2RGB)).convert('RGBA')

# subject cut-out
s = 0.300
pw, ph = int(g.shape[1] * s), int(g.shape[0] * s)
rgba = np.dstack([cv2.cvtColor(g, cv2.COLOR_BGR2RGB), m])
subj = Image.fromarray(rgba).resize((pw, ph), Image.LANCZOS)
sx, sy = W - pw + 70, 28
# drop people standing in the background (a head and an arm behind the man on the right)
al = subj.getchannel('A'); da = ImageDraw.Draw(al)
for poly in [[(940, 248), (1046, 248), (1049, 268), (1003, 360), (936, 348)],
             [(1172, 236), (1236, 236), (1236, 292), (1206, 296), (1176, 266)]]:
    da.polygon([(x - sx, y - sy) for x, y in poly], fill=0)
subj.putalpha(al)

# big text BEHIND the people
A = lambda n: ImageFont.truetype('Anton-Regular.ttf', n)
txt = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
def fit(t, w):
    n = 300
    while d.textbbox((0, 0), t, font=A(n))[2] > w: n -= 4
    return A(n)
d.text((44, 40), 'NEVER', font=fit('NEVER', 540), fill=(255, 255, 255, 255))
d.text((44, 300), 'GIVE UP', font=fit('GIVE UP', 520), fill=(255, 128, 30, 255))
sh = txt.filter(ImageFilter.GaussianBlur(10))
shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shadow.putalpha(sh.getchannel('A').point(lambda a: int(a * .8)))
canvas = Image.alpha_composite(canvas, shadow)
canvas = Image.alpha_composite(canvas, txt)

# orange rim light around the people
a = np.array(subj.getchannel('A')).astype(np.float32)
rim = cv2.GaussianBlur(cv2.dilate(a, np.ones((9, 9))), (0, 0), 9) - a * .9
rim = np.clip(rim * 1.6, 0, 255).astype(np.uint8)
rimimg = Image.new('RGBA', (pw, ph), (255, 140, 40, 0)); rimimg.putalpha(Image.fromarray(rim))
layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
layer.paste(rimimg, (sx, sy), rimimg); layer.paste(subj, (sx, sy), subj)
canvas = Image.alpha_composite(canvas, layer)

# text in FRONT: small lines
d = ImageDraw.Draw(canvas)
fa = ImageFont.truetype('Vazirmatn-FD-ExtraBold.ttf', 58)
d.rounded_rectangle((44, 568, 470, 652), radius=16, fill=(255, 128, 30, 255))
d.text((257, 608), 'هرگز تسلیم نشو', font=fa, fill=(15, 15, 15), anchor='mm')
d.text((48, 672), 'KYOKUSHIN KARATE', font=A(34), fill=(235, 235, 235))
out = canvas.convert('RGB')
out.save('never_give_up_cover.jpg', quality=93)
out.save('never_give_up_cover.png')
