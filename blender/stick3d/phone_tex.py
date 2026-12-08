# phone screens for «یخ‌زدگی» (system python: Pillow + raqm)
import os
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H_, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
def font(s): return ImageFont.truetype(F, s, layout_engine=ImageFont.Layout.RAQM)
W, H = 540, 1110
def base():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H; d.line([(0, y), (W, y)], fill=(int(30 + 40 * k), int(60 + 30 * k), int(120 - 40 * k)))
    d.text((W / 2, 230), "۱۷:۵۲", font=font(130), fill=(255, 255, 255), anchor="mm")
    return im, d
im, d = base(); im.save(os.path.join(H_, "out", "phone_lock.png"))
im, d = base()
d.rounded_rectangle((30, 380, W - 30, 800), 34, fill=(250, 250, 252))
d.rounded_rectangle((30, 380, W - 30, 470), 34, fill=(215, 30, 30)); d.rectangle((30, 440, W - 30, 470), fill=(215, 30, 30))
d.text((W / 2, 425), "⚠ هشدار فوری", font=font(44), fill=(255, 255, 255), anchor="mm")
for i, line in enumerate(["هرکی توی خیابونه", "یخ می‌زنه!", "سریع برید", "توی مغازه‌ها"]):
    d.text((W / 2, 530 + i * 66), line, font=font(48 if i != 1 else 56), fill=(20, 20, 24) if i != 1 else (200, 20, 20), anchor="mm")
im.save(os.path.join(H_, "out", "phone_msg.png"))
