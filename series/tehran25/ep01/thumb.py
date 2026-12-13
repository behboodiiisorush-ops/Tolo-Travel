"""Cover image (1080x1920) for the vertical Short of «تهران؛ ساعت ۲۵» ep1. python3 thumb.py"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
FONT = os.path.join(HERE, '../../../blender/fonts/Vazirmatn-FD-ExtraBold.ttf')
LOGO = os.path.join(HERE, '../../../blender/brand/agetobudi_logo_round.png')
def f(sz): return ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)

def crop(path, cx, cy, w, h, zoom, gamma=1.0, gain=1.0):
    im = Image.open(os.path.join(HERE, path)).convert('RGB')
    if gamma != 1 or gain != 1:
        a = np.asarray(im, np.float32) / 255
        im = Image.fromarray((np.clip(a ** gamma * gain, 0, 1) * 255).astype(np.uint8))
    sc = max(w / im.width, h / im.height) * zoom
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    x = int(min(max(cx * im.width - w / 2, 0), im.width - w)); y = int(min(max(cy * im.height - h / 2, 0), im.height - h))
    return im.crop((x, y, x + w, y + h))

top = crop('img/new_arman.png', .46, .40, W, 1000, 1.35, 0.55, 1.2)
bot = crop('img/new_call.png', .47, .42, W, 1100, 1.3, 0.8, 1.1)
img = Image.new('RGB', (W, H))
img.paste(bot, (0, H - 1100))
# diagonal split: Arman on top
mask = Image.new('L', (W, H), 0)
ImageDraw.Draw(mask).polygon([(0, 0), (W, 0), (W, 820), (0, 1000)], fill=255)
tl = Image.new('RGB', (W, H)); tl.paste(top, (0, 0))
img = Image.composite(tl, img, mask)
d = ImageDraw.Draw(img, 'RGBA')
d.line([(0, 1000), (W, 820)], fill=(235, 40, 50), width=16)
# darken behind the headline
grad = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(grad)
for y in range(1150, H):
    gd.line([(0, y), (W, y)], fill=int(min(210, (y - 1150) * 0.5)))
img.paste(Image.new('RGB', (W, H), (0, 0, 0)), (0, 0), grad)
d = ImageDraw.Draw(img, 'RGBA')

def text(t, sz, cx, cy, col, stroke=10, sc=(0, 0, 0)):
    ft = f(sz); b = d.textbbox((0, 0), t, font=ft, direction='rtl', language='fa')
    d.text((cx - (b[2] - b[0]) / 2 - b[0], cy - (b[1] + b[3]) / 2), t, font=ft, fill=col, direction='rtl',
           language='fa', stroke_width=stroke, stroke_fill=sc)
    return b[2] - b[0]

# phone chip on the split
d.rounded_rectangle((250, 860, 830, 990), 65, fill=(20, 22, 30, 235), outline=(60, 210, 100), width=6)
d.ellipse((700, 880, 790, 970), fill=(60, 210, 100))
text('؟', 64, 745, 922, (255, 255, 255), 0)
text('شماره‌ی ناشناس • ۲۳:۰۰', 44, 470, 925, (255, 255, 255), 0)
# headline
text('بعد از ۳ سال', 86, W / 2, 1390, (255, 255, 255), 9)
d.rounded_rectangle((70, 1450, W - 70, 1640), 40, fill=(235, 40, 50))
text('زنگ زد!', 150, W / 2, 1540, (255, 255, 255), 8, (120, 0, 10))
text('«من خودم نرفتم…»', 70, W / 2, 1730, (255, 214, 0), 8)
text('تهران؛ ساعت ۲۵  |  قسمت ۱', 46, W / 2, 1840, (255, 255, 255), 5)
# logo + episode tag
lg = Image.open(LOGO).convert('RGBA').resize((210, 210), Image.LANCZOS)
img.paste(lg, (36, 36), lg)
d.rounded_rectangle((W - 300, 70, W - 40, 170), 30, fill=(255, 214, 0))
text('قسمت ۱', 54, W - 170, 118, (20, 20, 30), 0)
out = os.path.join(HERE, 'out/tehran25_ep01_cover.jpg')
img.save(out, quality=93)
print(out)
