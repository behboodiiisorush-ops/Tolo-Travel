"""TV screens (1280x720): a cheerful cartoon, and the emergency alerts (red, black band, warning triangle, Persian
text).  No channel logos, no flags, no emblems."""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
OUT = os.path.join(HERE, "textures")
W, H = 1280, 720


def f(size):
    return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)


def cartoon():
    im = Image.new("RGB", (W, H), (110, 190, 245))
    d = ImageDraw.Draw(im)
    d.ellipse((-200, 430, 700, 1000), fill=(110, 200, 90))
    d.ellipse((500, 470, 1500, 1100), fill=(90, 180, 75))
    d.ellipse((960, 70, 1150, 260), fill=(255, 215, 60))                    # smiling sun
    d.ellipse((1010, 140, 1030, 165), fill=(60, 40, 20))
    d.ellipse((1080, 140, 1100, 165), fill=(60, 40, 20))
    d.arc((1010, 150, 1100, 220), 20, 160, fill=(60, 40, 20), width=7)
    for cx, cy in ((250, 140), (560, 90)):                                 # clouds
        for dx, r in ((-60, 50), (0, 70), (60, 50)):
            d.ellipse((cx + dx - r, cy - r, cx + dx + r, cy + r), fill=(255, 255, 255))
    d.ellipse((470, 360, 650, 560), fill=(250, 140, 170))                  # a round pink character
    d.ellipse((520, 410, 548, 445), fill=(255, 255, 255))
    d.ellipse((575, 410, 603, 445), fill=(255, 255, 255))
    d.ellipse((530, 420, 545, 440), fill=(20, 20, 20))
    d.ellipse((585, 420, 600, 440), fill=(20, 20, 20))
    d.arc((525, 440, 600, 500), 20, 160, fill=(120, 30, 50), width=6)
    return im


def alert(lines, seed, glitch=0.0):
    rnd = random.Random(seed)
    im = Image.new("RGB", (W, H), (175, 10, 14))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 6):                                               # scan lines
        d.line((0, y, W, y), fill=(150, 6, 10), width=2)
    d.rectangle((0, 0, W, 150), fill=(12, 12, 12))
    d.rectangle((0, H - 70, W, H), fill=(12, 12, 12))
    # warning triangle (generic)
    d.polygon([(110, 120), (190, 25), (270, 120)], fill=(250, 210, 30))
    d.rectangle((184, 55, 196, 92), fill=(12, 12, 12))
    d.ellipse((183, 99, 197, 113), fill=(12, 12, 12))
    d.text((W - 80, 75), "هشدار اضطراری", font=f(84), fill=(255, 255, 255), anchor="rm", direction="rtl",
           language="fa")
    y = 330 if len(lines) == 2 else 400
    for k, ln in enumerate(lines):
        d.text((W // 2, y + k * 130), ln, font=f(76 if k == 0 else 84), fill=(255, 255, 255), anchor="mm",
               direction="rtl", language="fa", stroke_width=4, stroke_fill=(60, 0, 0))
    d.text((W // 2, H - 35), "این پیام تکرار می‌شود", font=f(34), fill=(220, 220, 220), anchor="mm",
           direction="rtl", language="fa")
    if glitch:                                                             # torn, shifted bands
        for _ in range(int(14 * glitch)):
            y0 = rnd.randint(0, H - 40)
            hgt = rnd.randint(3, 12)
            band = im.crop((0, y0, W, y0 + hgt))
            im.paste(band, (rnd.randint(-25, 25), y0))
        im = im.filter(ImageFilter.GaussianBlur(0.6))
    return im


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    cartoon().save(os.path.join(OUT, "tv_cartoon.png"))
    alert(["امشب به هیچ عنوان", "به ماه نگاه نکنید"], 1).save(os.path.join(OUT, "tv_alert1.png"))
    alert(["پرده‌ها را بکشید", "چراغ‌ها را خاموش کنید"], 2).save(os.path.join(OUT, "tv_alert2.png"))
    alert(["اگر کسی در زد و گفت مأمور است", "او مأمور نیست"], 3).save(os.path.join(OUT, "tv_alert3.png"))
    alert(["اگر به ماه نگاه کردید", "دیگر دیر شده است"], 4, glitch=0.5).save(os.path.join(OUT, "tv_alert4.png"))
    print("ok")
