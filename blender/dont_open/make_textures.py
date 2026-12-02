"""Blood writing on the shelter wall (RGBA): «در رو باز نکن» and, at the end, a new line under it."""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
OUT = os.path.join(HERE, "textures")
RED = (120, 8, 10, 235)


def writing(text, size, w, h, seed):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    d.text((w // 2, int(h * 0.38)), text, font=f, fill=RED, anchor="mm", direction="rtl", language="fa")
    l, t, r, b = d.textbbox((w // 2, int(h * 0.38)), text, font=f, anchor="mm", direction="rtl", language="fa")
    for _ in range(int((r - l) / 22)):                      # drips running down from the letters
        x = rnd.uniform(l + 10, r - 10)
        y0 = rnd.uniform(t + (b - t) * 0.5, b - 5)
        y1 = y0 + rnd.uniform(20, h * 0.45)
        wd = rnd.uniform(3, 9)
        d.line((x, y0, x, y1), fill=RED, width=int(wd))
        d.ellipse((x - wd * 0.8, y1 - wd * 0.6, x + wd * 0.8, y1 + wd), fill=RED)
    rough = im.filter(ImageFilter.GaussianBlur(1.2))
    return rough


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    writing("در رو باز نکن", 230, 1600, 640, 3).save(os.path.join(OUT, "wall_writing.png"))
    a = writing("در رو باز نکن", 230, 1600, 640, 3)
    b = writing("هنوز نه...", 150, 1000, 420, 9)
    full = Image.new("RGBA", (1600, 1040), (0, 0, 0, 0))
    full.alpha_composite(a, (0, 0))
    full.alpha_composite(b, (420, 560))
    full.save(os.path.join(OUT, "wall_full.png"))
    print("ok")
