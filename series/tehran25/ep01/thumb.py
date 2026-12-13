"""Cover image (1080x1920) for the vertical Short of «تهران؛ ساعت ۲۵» ep1, in the style of the reference Short:
one full-frame emotional scene, a taped paper note with the viewers' poll, small info chips top-right,
a big white outlined title and a tilted episode sticker. python3 thumb.py"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
FONT = os.path.join(HERE, '../../../blender/fonts/Vazirmatn-FD-ExtraBold.ttf')
LOGO = os.path.join(HERE, '../../../blender/brand/agetobudi_logo_round.png')
def f(sz): return ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)

def text(d, t, sz, cx, cy, col, stroke=0, sc=(0, 0, 0), anchor='c'):
    ft = f(sz); b = d.textbbox((0, 0), t, font=ft, direction='rtl', language='fa')
    w = b[2] - b[0]
    x = cx - w / 2 if anchor == 'c' else (cx - w if anchor == 'r' else cx)
    d.text((x - b[0], cy - (b[1] + b[3]) / 2), t, font=ft, fill=col, direction='rtl', language='fa',
           stroke_width=stroke, stroke_fill=sc)
    return w

# --- the scene: Nazanin at 23:00, phone at her ear, tears ---
im = Image.open(os.path.join(HERE, 'img/new_call.png')).convert('RGB')
a = np.asarray(im, np.float32) / 255
im = Image.fromarray((np.clip(a ** 0.78 * 1.12, 0, 1) * 255).astype(np.uint8))
sc = H / im.height * 1.02
im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
cx = int(0.47 * im.width)
img = im.crop((cx - W // 2, 0, cx + W // 2, H))
# soft vignette
yy, xx = np.mgrid[0:H, 0:W]
v = 1 - 0.35 * np.clip(np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * .45) / (H / 2)) ** 2) - 0.55, 0, 1)
img = Image.fromarray((np.asarray(img, np.float32) * v[..., None]).astype(np.uint8))

def paste_rot(base, layer, x, y, ang):
    r = layer.rotate(ang, Image.BICUBIC, expand=True)
    sh = Image.new('RGBA', r.size, (0, 0, 0, 0)); sh.putalpha(r.getchannel('A').point(lambda v: v * 0.45))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    base.paste((0, 0, 0), (x + 10, y + 14), sh)
    base.paste(r, (x, y), r)

# --- taped paper note: the viewers' poll (to be answered in the comments) ---
nw, nh = 500, 375
note = Image.new('RGBA', (nw, nh), (0, 0, 0, 0)); nd = ImageDraw.Draw(note)
nd.rectangle((0, 18, nw, nh), fill=(246, 241, 228, 255))
for i in range(0, nw, 7):  # torn bottom edge
    nd.polygon([(i, nh), (i + 3.5, nh - 6 - (i * 7) % 9), (i + 7, nh)], fill=(0, 0, 0, 0))
nd.rectangle((nw / 2 - 65, 0, nw / 2 + 65, 42), fill=(225, 215, 190, 220))   # tape
text(nd, 'نازنین چیکار کنه؟', 40, nw - 30, 82, (40, 40, 45), anchor='r')
nd.line((30, 115, nw - 30, 115), fill=(190, 180, 160, 255), width=3)
opts = ['۱. بیخیال بشه', '۲. بره پیش آرمان', '۳. بلاکش کنه']
for i, o in enumerate(opts):
    y = 160 + i * 58
    text(nd, o, 34, nw - 30, y, (50, 50, 55), anchor='r')
    nd.rounded_rectangle((40, y - 20, 80, y + 20), 6, outline=(70, 70, 75, 255), width=4)
text(nd, 'تو کامنتا بگو!', 30, nw / 2, nh - 28, (210, 50, 50))
img = img.convert('RGBA')
paste_rot(img, note, 30, 60, 3)

# --- info chips top-right (like the reference's budget chip) ---
def chip(txt, sz, y, icon_col, x1=W - 40):
    d = ImageDraw.Draw(img)
    ft = f(sz); b = d.textbbox((0, 0), txt, font=ft, direction='rtl', language='fa')
    w = b[2] - b[0] + 130
    x0 = x1 - w
    d.rounded_rectangle((x0 + 6, y + 8, x1 + 6, y + 98), 22, fill=(0, 0, 0, 90))
    d.rounded_rectangle((x0, y, x1, y + 90), 22, fill=(250, 248, 240), outline=(60, 60, 70), width=3)
    d.ellipse((x1 - 78, y + 17, x1 - 22, y + 73), fill=icon_col)
    text(d, txt, sz, x1 - 95, y + 45, (35, 35, 40), anchor='r')
    return d
d = chip('۲۳:۰۰  •  شماره‌ی ناشناس', 38, 690, (60, 200, 100))
d.arc((W - 40 - 66, 720, W - 40 - 34, 752), 315, 135, fill=(255, 255, 255), width=6)   # phone glyph
lg = Image.open(LOGO).convert('RGBA').resize((150, 150), Image.LANCZOS)
img.paste(lg, (W - 40 - 150, 800), lg)

# --- big title + tilted episode sticker ---
d = ImageDraw.Draw(img)
text(d, 'تهران؛ ساعت ۲۵', 150, W / 2, 1420, (255, 255, 255), 14, (25, 25, 30))
st = Image.new('RGBA', (330, 130), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
sd.rounded_rectangle((0, 0, 329, 129), 14, fill=(248, 246, 238, 255), outline=(30, 30, 35, 255), width=5)
text(sd, 'قسمت ۱', 72, 165, 64, (25, 25, 30))
paste_rot(img, st, 560, 1505, -4)
# hook line at the bottom
d = ImageDraw.Draw(img)
text(d, '«من خودم نرفتم…»', 66, W / 2, 1760, (255, 214, 0), 9, (25, 25, 30))

out = os.path.join(HERE, 'out/tehran25_ep01_cover.jpg')
img.convert('RGB').save(out, quality=93)
print(out)
