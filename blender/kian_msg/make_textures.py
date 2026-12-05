"""Board, Arin's notebook (writing in 4 stages), phone screens, door sign -> textures/*.png"""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
FB = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
OUT = os.path.join(HERE, "textures")
os.makedirs(OUT, exist_ok=True)


def f(s):
    return ImageFont.truetype(FB, s, layout_engine=ImageFont.Layout.RAQM)


def rtl(d, xy, s, size, fill, anchor="rm"):
    d.text(xy, s, font=f(size), fill=fill, anchor=anchor, direction="rtl", language="fa")


# ---------------- whiteboard (2048 x 768 ~ 3.6 x 1.35 m)
W, H = 2048, 768
img = Image.new("RGB", (W, H), (238, 240, 236))
d = ImageDraw.Draw(img)
rnd = random.Random(3)
for _ in range(40):          # old marker ghosts
    x, y = rnd.randint(0, W), rnd.randint(0, H)
    d.line((x, y, x + rnd.randint(60, 300), y + rnd.randint(-10, 10)), fill=(222, 225, 222), width=rnd.randint(6, 20))
blue, red, black = (30, 60, 170), (190, 30, 40), (30, 30, 35)
rtl(d, (W - 80, 90), "تاریخ — درس ۴", 92, red)
rtl(d, (W - 80, 230), "انقلاب صنعتی  (۱۷۶۰ تا ۱۸۴۰)", 70, blue)
rtl(d, (W - 120, 340), "۱. ماشین بخار، کارخانه‌ها", 62, black)
rtl(d, (W - 120, 440), "۲. راه‌آهن، شهرها بزرگ‌تر شدند", 62, black)
rtl(d, (W - 120, 540), "۳. کار کودکان در معدن‌ها", 62, black)
rtl(d, (W - 120, 650), "تکلیف: صفحه‌ی ۵۸ تا ۶۲", 56, red)
d.line((700, 120, 700, 700), fill=(200, 205, 200), width=4)
rtl(d, (620, 140), "امتحان: شنبه", 62, red)
d.ellipse((260, 90, 660, 200), outline=red, width=6)
img = img.filter(ImageFilter.GaussianBlur(0.8))
img.save(os.path.join(OUT, "board.png"))

# ---------------- notebook (open, two pages) 1400 x 1000
NB = ["انقلاب صنعتی — ۱۷۶۰", "ماشین بخار: جیمز وات", "کارخانه‌ها، شهرها", "راه‌آهن و قطار بخار", "کار کودکان در "]
ink = (25, 45, 140)


def notebook(stage):
    W, H = 1400, 1000
    img = Image.new("RGB", (W, H), (246, 244, 236))
    d = ImageDraw.Draw(img)
    for y in range(120, H, 62):
        d.line((30, y, W - 30, y), fill=(170, 195, 225), width=2)
    d.line((W // 2, 0, W // 2, H), fill=(190, 185, 175), width=6)
    d.line((W - 110, 0, W - 110, H), fill=(230, 150, 150), width=2)
    rtl(d, (W - 130, 92), "۱۴ آذر", 40, ink)
    lines = NB[:stage + 1] if stage < 4 else NB
    for i, s in enumerate(lines):
        if i == len(lines) - 1 and stage < 4:
            s = s[:max(3, int(len(s) * (0.5 + 0.17 * stage)))]
        rtl(d, (W - 130, 170 + i * 62 + 22), s, 44, ink)
    # left page: a doodle + a note
    rtl(d, (W // 2 - 60, 170 + 22), "سؤال برای امتحان؟", 40, (160, 30, 40))
    d.rectangle((140, 360, 520, 600), outline=ink, width=4)
    d.line((140, 360, 330, 250), fill=ink, width=4)
    d.line((520, 360, 330, 250), fill=ink, width=4)
    d.ellipse((200, 640, 260, 700), outline=ink, width=4)
    d.ellipse((400, 640, 460, 700), outline=ink, width=4)
    return img.filter(ImageFilter.GaussianBlur(0.6))


for s in range(5):
    notebook(s).save(os.path.join(OUT, f"notebook{s}.png"))

# ---------------- phone screens 600 x 1200
PW, PH = 600, 1200


def bg(top=(14, 18, 40), bot=(34, 36, 80)):
    img = Image.new("RGB", (PW, PH))
    d = ImageDraw.Draw(img)
    for y in range(PH):
        k = y / PH
        d.line((0, y, PW, y), fill=tuple(int(a + (b - a) * k) for a, b in zip(top, bot)))
    return img, d


def notif(d, y, app, who, text, col=(248, 248, 250), red=False):
    d.rounded_rectangle((24, y, PW - 24, y + 150), 34, fill=(255, 235, 236) if red else col,
                        outline=(220, 30, 40) if red else None, width=6 if red else 0)
    d.rounded_rectangle((PW - 100, y + 22, PW - 48, y + 74), 14, fill=(220, 28, 38) if red else (40, 170, 90))
    rtl(d, (PW - 116, y + 48), app, 30, (110, 110, 118))
    rtl(d, (PW - 60, y + 110), who + ": " + text, 40 if len(text) < 18 else 34, (200, 20, 30) if red else (20, 20, 26))


def lock(name, time, items):
    img, d = bg()
    d.text((PW // 2, 140), time, font=f(118), fill=(240, 242, 248), anchor="mm")
    rtl(d, (PW // 2, 235), "پنج‌شنبه ۱۴ آذر", 36, (200, 205, 220), anchor="mm")
    y = 330
    for it in items:
        notif(d, y, *it)
        y += 170
    img.save(os.path.join(OUT, name + ".png"))


lock("ph_lock", "۰۹:۴۷", [])
lock("ph_chat1", "۰۹:۴۹", [("گروه کلاس", "امیر", "کجایید؟؟"), ("گروه کلاس", "رضا", "پلیس میاد؟؟")])
lock("ph_chat2", "۰۹:۴۹", [("گروه کلاس", "امیر", "کجایید؟؟"), ("گروه کلاس", "رضا", "پلیس میاد؟؟"),
                           ("پیام", "مامان", "عزیزم جواب بده تو رو خدا")])


def call(name, status):
    img, d = bg((8, 30, 20), (10, 14, 18))
    d.ellipse((PW // 2 - 110, 190, PW // 2 + 110, 410), fill=(40, 120, 200))
    rtl(d, (PW // 2, 300), "۱۱۰", 90, (255, 255, 255), anchor="mm")
    rtl(d, (PW // 2, 500), "پلیس ۱۱۰", 70, (240, 240, 245), anchor="mm")
    rtl(d, (PW // 2, 590), status, 46, (160, 220, 170), anchor="mm")
    for i, (x, lab) in enumerate(((140, "بی‌صدا"), (300, "صفحه‌کلید"), (460, "بلندگو"))):
        d.ellipse((x - 60, 760, x + 60, 880), fill=(50, 56, 60))
        rtl(d, (x, 920), lab, 28, (200, 200, 205), anchor="mm")
    d.ellipse((PW // 2 - 70, 1010, PW // 2 + 70, 1150), fill=(225, 40, 40))
    img.save(os.path.join(OUT, name + ".png"))


call("ph_call0", "در حال تماس...")
for i, s in enumerate(("۰۰:۰۴", "۰۰:۱۲", "۰۰:۲۱", "۰۰:۵۳", "۰۲:۴۰")):
    call(f"ph_call{i + 1}", s)


def chat(name, banner=False):
    img, d = bg((236, 229, 221), (236, 229, 221))
    d.rectangle((0, 0, PW, 150), fill=(30, 80, 70))
    d.ellipse((PW - 130, 35, PW - 50, 115), fill=(120, 160, 200))
    rtl(d, (PW - 150, 60), "کیان", 48, (255, 255, 255))
    rtl(d, (PW - 150, 115), "آخرین بازدید ۰۹:۳۸", 28, (190, 220, 210))
    y = 240
    for s in ("کجایی؟؟؟", "کیان جواب بده", "تو رو خدا بگو خوبی"):
        w = 60 + 30 * len(s)
        d.rounded_rectangle((PW - 30 - w, y, PW - 30, y + 90), 26, fill=(215, 245, 200))
        rtl(d, (PW - 55, y + 45), s, 38, (20, 30, 20))
        d.text((PW - 40 - w + 10, y + 70), "✓", font=f(26), fill=(140, 140, 140))
        y += 130
    if banner:
        d.rounded_rectangle((20, 20, PW - 20, 220), 34, fill=(255, 236, 236), outline=(225, 25, 35), width=8)
        rtl(d, (PW - 60, 70), "کیان  •  همین الان", 34, (150, 40, 45))
        rtl(d, (PW // 2, 150), "باز نکن", 96, (215, 15, 25), anchor="mm")
        d.rounded_rectangle((30, 600, 320, 700), 26, fill=(255, 255, 255))
        rtl(d, (290, 650), "باز نکن", 46, (200, 15, 25))
    img.save(os.path.join(OUT, name + ".png"))


chat("ph_kian")
chat("ph_kian_msg", banner=True)

# hallway poster / door number plate (no real names)
img = Image.new("RGB", (400, 200), (40, 70, 120))
d = ImageDraw.Draw(img)
rtl(d, (200, 100), "کلاس ۱۰۴", 80, (255, 255, 255), anchor="mm")
img.save(os.path.join(OUT, "door_plate.png"))
print("ok")
