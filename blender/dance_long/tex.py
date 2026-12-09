"""German signs for the bistro car (system python3 + Pillow) -> tex/*.png. The wagon signs come from ../dance_train/tex."""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "tex"), exist_ok=True)
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def F(p, s):
    return ImageFont.truetype(p, s)


img = Image.new("RGB", (1024, 640), (28, 32, 36))
d = ImageDraw.Draw(img)
d.text((512, 70), "BORDBISTRO", font=F(B, 78), fill=(250, 210, 90), anchor="mm")
rows = [("Roggenbrötchen", "2,50 €"), ("Laugenbrezel", "2,20 €"), ("Kaffee", "2,90 €"), ("Kakao", "2,60 €"),
        ("Apfelschorle", "3,10 €")]
for i, (a, b) in enumerate(rows):
    y = 170 + i * 92
    d.text((70, y), a, font=F(R, 52), fill=(240, 240, 235), anchor="lm")
    d.text((954, y), b, font=F(B, 52), fill=(240, 240, 235), anchor="rm")
img.save(os.path.join(HERE, "tex", "menu.png"))
img = Image.new("RGB", (512, 200), (250, 245, 230))
d = ImageDraw.Draw(img)
d.text((256, 70), "Roggenbrötchen", font=F(B, 44), fill=(60, 30, 20), anchor="mm")
d.text((256, 145), "frisch · 2,50 €", font=F(R, 38), fill=(120, 40, 30), anchor="mm")
img.save(os.path.join(HERE, "tex", "price.png"))
img = Image.new("RGB", (512, 256), (20, 110, 60))
d = ImageDraw.Draw(img)
d.text((256, 90), "Wagen 7", font=F(B, 70), fill=(255, 255, 255), anchor="mm")
d.text((256, 180), "Bordbistro", font=F(R, 52), fill=(255, 255, 255), anchor="mm")
img.save(os.path.join(HERE, "tex", "bistro_sign.png"))
img = Image.new("RGB", (512, 256), (240, 240, 236))
d = ImageDraw.Draw(img)
d.text((256, 128), "← Wagen 8   ·   Wagen 6 →", font=F(B, 36), fill=(30, 30, 30), anchor="mm")
img.save(os.path.join(HERE, "tex", "dir.png"))
# the tickets in my hand
img = Image.new("RGB", (512, 256), (245, 245, 240))
d = ImageDraw.Draw(img)
d.rectangle((0, 0, 512, 46), fill=(190, 30, 30))
d.text((20, 23), "FAHRKARTE · Nachtzug 471", font=F(B, 28), fill=(255, 255, 255), anchor="lm")
d.text((20, 100), "Wagen 8   Platz 45, 46", font=F(B, 34), fill=(20, 20, 20), anchor="lm")
d.text((20, 160), "2 Erw. · 1 Kind   22:47", font=F(R, 30), fill=(60, 60, 60), anchor="lm")
img.save(os.path.join(HERE, "tex", "ticket.png"))
print("tex ok")
