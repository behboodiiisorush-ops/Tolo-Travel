"""German signs for «تب رقص» (system python3 + Pillow): tex/*.png, used by scene.py."""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "tex"), exist_ok=True)
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def F(p, s):
    return ImageFont.truetype(p, s)


def save(img, name):
    img.save(os.path.join(HERE, "tex", name + ".png"))


def lines_png(name, size, bg, rows):
    img = Image.new("RGB", size, bg)
    d = ImageDraw.Draw(img)
    for (x, y, txt, font, fs, col, anchor) in rows:
        d.text((x, y), txt, font=F(font, fs), fill=col, anchor=anchor)
    return img, d


AMB = (255, 160, 30)
# passenger information display above the end door (LED matrix look)
img, d = lines_png("display", (1024, 160), (8, 6, 4), [
    (30, 50, "Wagen 8", MONO, 54, AMB, "lm"), (994, 50, "22:47", MONO, 54, AMB, "rm"),
    (30, 120, "Nachtzug 471  ·  2. Klasse", MONO, 40, AMB, "lm")])
save(img, "display")
img, d = lines_png("display_alert", (1024, 160), (8, 4, 4), [
    (512, 48, "DURCHSAGE: NICHTS ESSEN!", MONO, 56, (255, 60, 40), "mm"),
    (512, 118, "Keine Backwaren aus dem Bordbistro", MONO, 40, AMB, "mm")])
save(img, "display_alert")
img, d = lines_png("display7", (1024, 160), (8, 6, 4), [
    (30, 50, "Wagen 7", MONO, 54, AMB, "lm"), (994, 50, "22:51", MONO, 54, AMB, "rm"),
    (30, 120, "Nächster Halt in 38 Min.", MONO, 40, AMB, "lm")])
save(img, "display7")
# red uncoupling box
img, d = lines_png("lever", (512, 640), (190, 22, 20), [
    (256, 70, "ENTKUPPLUNG", B, 58, (255, 255, 255), "mm"),
    (256, 135, "Nur für Zugpersonal", R, 36, (255, 235, 225), "mm"),
    (256, 590, "Bei Missbrauch Strafverfolgung", R, 24, (255, 220, 210), "mm")])
d.rectangle((40, 175, 472, 545), outline=(255, 255, 255), width=8)
save(img, "lever")
# emergency brake sign
img, d = lines_png("notbremse", (512, 256), (200, 20, 20), [
    (256, 95, "Notbremse", B, 76, (255, 255, 255), "mm"),
    (256, 185, "Missbrauch strafbar", R, 34, (255, 230, 225), "mm")])
save(img, "notbremse")
# door stickers
img, d = lines_png("door_sticker", (512, 200), (245, 245, 240), [
    (256, 70, "Bitte nicht anlehnen", B, 40, (30, 30, 30), "mm"),
    (256, 140, "Tür öffnet automatisch", R, 32, (60, 60, 60), "mm")])
save(img, "door_sticker")
img, d = lines_png("wagen_plate", (400, 400), (250, 250, 248), [
    (200, 120, "Wagen", B, 60, (30, 30, 30), "mm"), (200, 260, "8", B, 170, (30, 30, 30), "mm")])
save(img, "wagen_plate")
img, d = lines_png("wagen7_plate", (400, 400), (250, 250, 248), [
    (200, 120, "Wagen", B, 60, (30, 30, 30), "mm"), (200, 260, "7", B, 170, (30, 30, 30), "mm")])
save(img, "wagen7_plate")
img, d = lines_png("ausgang", (512, 160), (20, 120, 60), [
    (256, 80, "Ausgang  →", B, 70, (255, 255, 255), "mm")])
save(img, "ausgang")
# paper bag from the bistro
img, d = lines_png("bag", (512, 640), (200, 170, 120), [
    (256, 260, "Bordbistro", B, 70, (110, 40, 30), "mm"),
    (256, 340, "frisch gebacken", R, 40, (110, 60, 40), "mm")])
save(img, "bag")
# seat number tags
for a in range(31, 75, 2):
    img, d = lines_png(f"seat_{a}", (256, 128), (60, 70, 80), [(128, 64, f"{a}  {a + 1}", B, 64, (240, 240, 240), "mm")])
    save(img, f"seat_{a}")
img, d = lines_png("hammer", (256, 256), (240, 240, 235), [
    (128, 60, "Nothammer", B, 36, (200, 20, 20), "mm"), (128, 210, "Scheibe einschlagen", R, 22, (40, 40, 40), "mm")])
save(img, "hammer")
print("tex ok")
