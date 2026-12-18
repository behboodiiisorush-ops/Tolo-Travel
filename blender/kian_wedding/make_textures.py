"""Kian's phone screens + Persian signs -> textures/*.png
Screens that show a camera view use test/shot_*.jpg (renders of the scene) when they exist."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
FB = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
OUT = os.path.join(HERE, "textures")
os.makedirs(OUT, exist_ok=True)
PW, PH = 600, 1200


def f(s):
    return ImageFont.truetype(FB, s, layout_engine=ImageFont.Layout.RAQM)


def rtl(d, xy, s, size, fill, anchor="rm"):
    d.text(xy, s, font=f(size), fill=fill, anchor=anchor, direction="rtl", language="fa")


def shot(name, fallback=(30, 20, 40)):
    p = os.path.join(HERE, "test", name)
    if os.path.exists(p):
        im = Image.open(p).convert("RGB")
        w, h = im.size
        cw = int(h * PW / PH)          # centre crop to the phone's portrait
        im = im.crop(((w - cw) // 2, 0, (w + cw) // 2, h)).resize((PW, PH))
        return im
    im = Image.new("RGB", (PW, PH), fallback)
    return im


def notif(d, y, who, text, app="پیام"):
    d.rounded_rectangle((22, y, PW - 22, y + 170), 34, fill=(248, 248, 250))
    d.rounded_rectangle((PW - 100, y + 22, PW - 48, y + 74), 14, fill=(40, 170, 90))
    rtl(d, (PW - 116, y + 48), app + " • همین الان", 28, (110, 110, 118))
    if len(text) < 22:
        rtl(d, (PW - 46, y + 118), who + ": " + text, 38, (20, 20, 26))
    else:
        w = text.split(" ")
        k = len(w) // 2
        rtl(d, (PW - 46, y + 100), who + ": " + " ".join(w[:k]), 33, (20, 20, 26))
        rtl(d, (PW - 46, y + 145), " ".join(w[k:]), 33, (20, 20, 26))


def rec_ui(im):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, PW, 90), fill=(0, 0, 0))
    d.rectangle((0, PH - 210, PW, PH), fill=(0, 0, 0))
    d.ellipse((PW // 2 - 62, PH - 168, PW // 2 + 62, PH - 44), outline=(255, 255, 255), width=8)
    d.rounded_rectangle((PW // 2 - 30, PH - 136, PW // 2 + 30, PH - 76), 10, fill=(230, 40, 40))
    d.rounded_rectangle((PW // 2 - 70, 24, PW // 2 + 70, 66), 12, fill=(220, 40, 40))
    d.text((PW // 2, 45), "00:07", font=f(30), fill=(255, 255, 255), anchor="mm")
    return d


# ---- camera recording (the dance) and the same with the first message
im = shot("shot_dance.jpg")
rec_ui(im)
im.save(os.path.join(OUT, "ph_rec.png"))
d = ImageDraw.Draw(im)
notif(d, 110, "ناشناس", "کیان، از عروس دور شو.")
im.save(os.path.join(OUT, "ph_msg1.png"))

# ---- chat with the photo of Kian from behind
im = Image.new("RGB", (PW, PH), (236, 229, 221))
d = ImageDraw.Draw(im)
d.rectangle((0, 0, PW, 130), fill=(36, 46, 56))
d.ellipse((PW - 110, 30, PW - 40, 100), fill=(120, 120, 130))
rtl(d, (PW - 130, 52), "ناشناس", 40, (255, 255, 255))
rtl(d, (PW - 130, 98), "آنلاین", 26, (170, 200, 180))
b1 = (110, 170, PW - 30, 270)
d.rounded_rectangle(b1, 26, fill=(255, 255, 255))
rtl(d, (PW - 60, 220), "کیان، از عروس دور شو.", 34, (20, 20, 26))
ph = shot("shot_back.jpg", (60, 40, 50)).resize((400, 520))
d.rounded_rectangle((150, 300, PW - 30, 900), 26, fill=(255, 255, 255))
im.paste(ph, (170, 318))
rtl(d, (PW - 60, 868), "پیرهن آبی بهت میاد.", 34, (20, 20, 26))
d.rectangle((0, PH - 120, PW, PH), fill=(245, 245, 245))
d.rounded_rectangle((30, PH - 95, PW - 30, PH - 25), 34, fill=(255, 255, 255))
im.save(os.path.join(OUT, "ph_photo.png"))

# ---- dark lock screen, torch on, third message
def lock(name, time, items, call=None):
    im = Image.new("RGB", (PW, PH))
    d = ImageDraw.Draw(im)
    for y in range(PH):
        k = y / PH
        d.line((0, y, PW, y), fill=(int(10 + 18 * k), int(12 + 14 * k), int(30 + 40 * k)))
    d.text((PW // 2, 150), time, font=f(118), fill=(240, 242, 248), anchor="mm")
    rtl(d, (PW // 2, 245), "جمعه ۲۱ آذر", 36, (200, 205, 220), anchor="mm")
    y = 340
    for it in items:
        notif(d, y, *it)
        y += 190
    if call:
        d.rectangle((0, 0, PW, PH), fill=(18, 22, 30))
        d.ellipse((PW // 2 - 110, 200, PW // 2 + 110, 420), fill=(90, 90, 100))
        rtl(d, (PW // 2, 500), call, 64, (255, 255, 255), anchor="mm")
        rtl(d, (PW // 2, 575), "در حال تماس...", 36, (190, 190, 200), anchor="mm")
        d.ellipse((90, 900, 230, 1040), fill=(220, 50, 50))
        d.ellipse((PW - 230, 900, PW - 90, 1040), fill=(50, 190, 90))
    d.ellipse((60, PH - 150, 150, PH - 60), fill=(255, 255, 255) if "torch" in name else (60, 60, 70))
    d.ellipse((PW - 150, PH - 150, PW - 60, PH - 60), fill=(60, 60, 70))
    im.save(os.path.join(OUT, name + ".png"))


M3 = ("ناشناس", "ده دقیقه وقت داری. عروس رو ببر بیرون.")
lock("ph_torch", "۲۲:۱۷", [])
lock("ph_torch_msg3", "۲۲:۱۷", [M3])
lock("ph_call", "۲۲:۲۴", [], call="ناشناس")
lock("ph_last", "۲۲:۳۱", [("ناشناس", "این فقط شروع بود.")])


# ---- signs
def sign(name, w, h, bgc, lines, frame=None, script_col=(255, 255, 255)):
    im = Image.new("RGB", (w, h), bgc)
    d = ImageDraw.Draw(im)
    if frame:
        d.rectangle((12, 12, w - 12, h - 12), outline=frame, width=10)
        d.rectangle((30, 30, w - 30, h - 30), outline=frame, width=3)
    for (txt, size, y, col) in lines:
        rtl(d, (w // 2, y), txt, size, col or script_col, anchor="mm")
    im.save(os.path.join(OUT, name + ".png"))


GOLD = (160, 115, 35)
sign("banner", 2048, 512, (250, 244, 232), [("آرش و نگار", 210, 200, GOLD), ("پیوندتان مبارک", 100, 400, (150, 120, 70))], frame=GOLD)
sign("welcome", 800, 1100, (252, 248, 240), [("به جشن عروسی", 90, 330, (120, 95, 60)), ("ما", 90, 450, (120, 95, 60)),
                                             ("خوش آمدید", 120, 600, GOLD), ("آرش و نگار", 70, 800, (150, 120, 70)),
                                             ("۲۱ آذر", 60, 900, (150, 120, 70))], frame=GOLD)
sign("kitchen", 900, 300, (245, 245, 240), [("آشپزخانه", 120, 120, (30, 30, 35)), ("ورود مهمانان ممنوع", 64, 230, (190, 30, 30))],
     frame=(40, 40, 45))
sign("bonbast", 600, 240, (25, 70, 150), [("بن‌بست", 120, 120, (255, 255, 255))], frame=(255, 255, 255))
sign("soda", 512, 256, (200, 30, 40), [("نوشابه سارینا", 70, 90, (255, 255, 255)), ("خانواده", 50, 180, (255, 230, 120))])
sign("rice", 512, 512, (240, 236, 220), [("برنج ممتاز", 90, 180, (40, 110, 50)), ("دانه بلند", 60, 300, (150, 110, 40)),
                                         ("۱۰ کیلوگرم", 54, 400, (60, 60, 60))], frame=(40, 110, 50))
sign("plate", 520, 112, (250, 250, 250), [("۲۴  ب  ۳۶۷  |  ۶۸", 70, 58, (20, 20, 20))], frame=(20, 20, 20))
sign("dj", 900, 260, (20, 20, 24), [("دی‌جی شب", 110, 130, (120, 220, 255))])
print("textures ok")
