"""German U-Bahn signs (system python3 + Pillow) -> tex/*.png. Made-up station and line names."""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "tex"), exist_ok=True)
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F = lambda p, s: ImageFont.truetype(p, s)


def save(img, n):
    img.save(os.path.join(HERE, "tex", n + ".png"))


img = Image.new("RGB", (1024, 256), (20, 60, 140)); d = ImageDraw.Draw(img)
d.text((512, 128), "Lindenhof", font=F(B, 120), fill=(255, 255, 255), anchor="mm"); save(img, "station")
img = Image.new("RGB", (1024, 192), (10, 8, 6)); d = ImageDraw.Draw(img)
d.text((30, 60), "U4  Waldhof", font=F(B, 64), fill=(255, 170, 40), anchor="lm")
d.text((994, 60), "0 Min", font=F(B, 64), fill=(255, 60, 40), anchor="rm")
d.text((30, 145), "Zug fährt ein · Bitte zurücktreten", font=F(R, 44), fill=(255, 170, 40), anchor="lm"); save(img, "display")
img = Image.new("RGB", (1024, 160), (250, 250, 248)); d = ImageDraw.Draw(img)
d.text((512, 80), "Bitte hinter der weißen Linie bleiben", font=F(B, 52), fill=(30, 30, 30), anchor="mm"); save(img, "line_sign")
img = Image.new("RGB", (512, 256), (20, 120, 60)); d = ImageDraw.Draw(img)
d.text((256, 128), "Ausgang →", font=F(B, 80), fill=(255, 255, 255), anchor="mm"); save(img, "exit")
img = Image.new("RGB", (512, 512), (20, 60, 140)); d = ImageDraw.Draw(img)
d.text((256, 256), "U", font=F(B, 400), fill=(255, 255, 255), anchor="mm"); save(img, "u")
img = Image.new("RGB", (512, 128), (10, 8, 6)); d = ImageDraw.Draw(img)
d.text((256, 64), "U4 Waldhof", font=F(B, 70), fill=(255, 200, 60), anchor="mm"); save(img, "train_dest")
img = Image.new("RGB", (512, 256), (250, 210, 40)); d = ImageDraw.Draw(img)
d.text((256, 128), "Gleis 1", font=F(B, 110), fill=(20, 20, 20), anchor="mm"); save(img, "gleis")
print("tex ok")
