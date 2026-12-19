"""Textures for «آخرین تله‌کابین» (system python, Pillow): German signs of a Swiss cable car, the cabin display,
the intercom, my phone screen. No real place names, no brands, no flags.   python3 textures.py -> tex/*.png"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
DJ = "/usr/share/fonts/truetype/dejavu/"
B = lambda s: ImageFont.truetype(DJ + "DejaVuSans-Bold.ttf", s)       # noqa: E731
R = lambda s: ImageFont.truetype(DJ + "DejaVuSans.ttf", s)            # noqa: E731
M = lambda s: ImageFont.truetype(DJ + "DejaVuSansMono-Bold.ttf", s)   # noqa: E731


def save(im, n):
    im.save(os.path.join(TEX, n))


def main():
    os.makedirs(TEX, exist_ok=True)
    # station name boards (white on dark grey, Swiss-style signage; generic words, no place name)
    for n, txt, sub in (("sign_berg", "BERGSTATION", "2134 m ü. M."), ("sign_tal", "TALSTATION", "1206 m ü. M.")):
        im = Image.new("RGB", (2000, 400), (38, 40, 44))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 2000, 22), fill=(200, 22, 30))
        d.text((90, 205), txt, font=B(170), fill=(245, 245, 245), anchor="lm")
        d.text((1920, 205), sub, font=R(90), fill=(200, 200, 205), anchor="rm")
        save(im, n + ".png")
    # timetable board: «Letzte Fahrt 17:30»
    im = Image.new("RGB", (1000, 1300), (245, 245, 242))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1000, 170), fill=(200, 22, 30))
    d.text((500, 88), "FAHRPLAN", font=B(110), fill=(255, 255, 255), anchor="mm")
    rows = [("Erste Fahrt", "08:30"), ("Fahrten", "alle 5 Min."), ("Letzte Fahrt", "17:30"), ("", ""),
            ("Bei Sturm", "kein Betrieb")]
    for i, (a, b) in enumerate(rows):
        y = 300 + i * 150
        d.text((60, y), a, font=B(66) if "Letzte" in a else R(62), fill=(200, 22, 30) if "Letzte" in a else (30, 30, 30),
               anchor="lm")
        d.text((940, y), b, font=B(70), fill=(30, 30, 30), anchor="rm")
    d.text((500, 1180), "Gondelbahn", font=R(60), fill=(110, 110, 110), anchor="mm")
    save(im, "fahrplan.png")
    # a red banner over the platform: «LETZTE FAHRT 17:30»
    im = Image.new("RGB", (1800, 300), (200, 22, 30))
    d = ImageDraw.Draw(im)
    d.text((900, 150), "LETZTE FAHRT 17:30", font=B(170), fill=(255, 255, 255), anchor="mm")
    save(im, "letzte.png")
    # small safety signs
    for n, lines in (("warn_lehnen", ["Nicht hinauslehnen", "Türen nicht öffnen"]),
                     ("warn_ausgang", ["AUSGANG", "→"]), ("warn_einstieg", ["EINSTIEG", "Bitte zügig einsteigen"])):
        im = Image.new("RGB", (900, 400), (250, 250, 250))
        d = ImageDraw.Draw(im)
        d.rectangle((10, 10, 890, 390), outline=(30, 30, 30), width=10)
        d.text((450, 140), lines[0], font=B(84), fill=(20, 20, 20), anchor="mm")
        d.text((450, 280), lines[1], font=R(62), fill=(40, 40, 40), anchor="mm")
        save(im, n + ".png")
    # the station clock face (18:47 at the valley station; 17:31 at the top station)
    import math
    for n, hh, mm in (("clock_1847", 18, 47), ("clock_1731", 17, 31)):
        im = Image.new("RGB", (800, 800), (20, 20, 20))
        d = ImageDraw.Draw(im)
        d.ellipse((20, 20, 780, 780), fill=(250, 250, 250))
        for k in range(60):
            a = math.radians(k * 6)
            r0 = 330 if k % 5 else 290
            w = 6 if k % 5 else 22
            d.line((400 + r0 * math.sin(a), 400 - r0 * math.cos(a), 400 + 365 * math.sin(a), 400 - 365 * math.cos(a)),
                   fill=(15, 15, 15), width=w)
        ah = math.radians((hh % 12 + mm / 60) * 30)
        am = math.radians(mm * 6)
        d.line((400, 400, 400 + 200 * math.sin(ah), 400 - 200 * math.cos(ah)), fill=(10, 10, 10), width=34)
        d.line((400, 400, 400 + 320 * math.sin(am), 400 - 320 * math.cos(am)), fill=(10, 10, 10), width=24)
        d.ellipse((370, 370, 430, 430), fill=(200, 22, 30))
        save(im, n + ".png")
    # the cabin display (LED matrix look): normal / STÖRUNG / BETRIEB
    for n, l1, l2, col in (("disp_ok", "Gute Fahrt!", "Talstation  2 Min.", (255, 170, 40)),
                           ("disp_err", "STÖRUNG", "Bitte Ruhe bewahren", (255, 40, 30)),
                           ("disp_run", "BETRIEB", "Fahrt wird fortgesetzt", (90, 255, 110))):
        im = Image.new("RGB", (1200, 360), (6, 6, 8))
        d = ImageDraw.Draw(im)
        d.text((600, 120), l1, font=M(120), fill=col, anchor="mm")
        d.text((600, 270), l2, font=M(68), fill=col, anchor="mm")
        for x in range(0, 1200, 6):                                  # LED pixel grid
            d.line((x, 0, x, 360), fill=(0, 0, 0), width=1)
        for y in range(0, 360, 6):
            d.line((0, y, 1200, y), fill=(0, 0, 0), width=1)
        save(im, n + ".png")
    # intercom panel: speaker grille + «NOTRUF» button label
    im = Image.new("RGB", (500, 800), (190, 192, 195))
    d = ImageDraw.Draw(im)
    for r in range(6):
        for c in range(6):
            d.ellipse((110 + c * 50, 90 + r * 50, 130 + c * 50, 110 + r * 50), fill=(40, 40, 42))
    d.text((250, 470), "NOTRUF", font=B(80), fill=(200, 22, 30), anchor="mm")
    d.text((250, 720), "Taste drücken", font=R(46), fill=(40, 40, 40), anchor="mm")
    save(im, "intercom.png")
    # my phone screen: «Kein Netz» + SOS only (German UI: the phone has a Swiss SIM... no: roaming lost)
    im = Image.new("RGB", (540, 1170), (12, 14, 20))
    d = ImageDraw.Draw(im)
    d.text((40, 40), "Kein Netz", font=B(34), fill=(255, 255, 255), anchor="lm")
    d.text((500, 40), "18%", font=B(34), fill=(255, 90, 80), anchor="rm")
    d.text((270, 330), "17:52", font=R(150), fill=(255, 255, 255), anchor="mm")
    d.rounded_rectangle((60, 560, 480, 760), 40, fill=(45, 18, 20))
    d.text((270, 620), "Kein Netz", font=B(64), fill=(255, 80, 70), anchor="mm")
    d.text((270, 700), "Nur Notrufe (SOS)", font=R(40), fill=(230, 230, 230), anchor="mm")
    d.rounded_rectangle((170, 1040, 370, 1060), 10, fill=(200, 200, 200))
    save(im, "phone_nonet.png")
    # Mahsa's phone: the camera app filming the valley (a dark blue view with the record dot)
    im = Image.new("RGB", (540, 1170), (20, 30, 50))
    d = ImageDraw.Draw(im)
    for y in range(1170):
        c = int(20 + 60 * y / 1170)
        d.line((0, y, 540, y), fill=(c // 2, c // 2 + 10, c + 30))
    for k in range(60):
        x, y = (k * 97) % 540, 700 + (k * 53) % 300
        d.ellipse((x, y, x + 6, y + 6), fill=(255, 210, 120))
    d.ellipse((240, 1040, 300, 1100), fill=(230, 30, 30))
    d.text((270, 60), "00:12", font=B(40), fill=(255, 255, 255), anchor="mm")
    save(im, "phone_cam.png")
    print("textures ->", TEX)


if __name__ == "__main__":
    main()
