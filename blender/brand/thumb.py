"""Vertical Short thumbnail (1080x1920) for every film (the user, 2026-12-05: «از این به بعد هر ویدیویی ساختی یک
تامبنیل هم براش بساز برای شرت»).

    from thumb import thumb
    thumb("frames/f_0300.png", "out/s2_thumb.jpg", series="مدرسه‌ی گروگان‌ها", title="تماس",
          hook="پدرم چی کار کرده؟", badge="قسمت ۲", focus=0.55)

A dramatic frame of the film, cropped to 9:16 around `focus` (0..1 across the frame) and `focus_y`, punchier colour,
dark gradients; the channel logo top-left, the series name in a pill at the top, a red episode badge, the big title
(white, thick black outline) and the hook line (yellow) in the middle-lower part (above the Shorts UI at the bottom).
"""
import os
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
LOGO = os.path.join(HERE, "agetobudi_logo_round.png")
W, H = 1080, 1920


def _f(size):
    return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)


def _fit(d, text, size, maxw):
    while size > 40:
        f = _f(size)
        b = d.textbbox((0, 0), text, font=f, direction="rtl", language="fa")
        if b[2] - b[0] <= maxw:
            return f, b
        size -= 6
    f = _f(size)
    return f, d.textbbox((0, 0), text, font=f, direction="rtl", language="fa")


def _text(d, cx, y, text, size, fill, stroke, sw, maxw=W - 120):
    f, b = _fit(d, text, size, maxw)
    w, h = b[2] - b[0], b[3] - b[1]
    d.text((cx - w / 2 - b[0], y - b[1]), text, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke,
           direction="rtl", language="fa")
    return y + h


def thumb(src, out, series, title, hook="", badge="", focus=0.5, focus_y=0.5, zoom=1.0):
    im = Image.open(src).convert("RGB") if isinstance(src, str) else src.convert("RGB")
    s = H * zoom / im.height
    im = im.resize((max(W, int(im.width * s)), int(im.height * s)), Image.LANCZOS)
    x0 = int(min(max(0, focus * im.width - W / 2), im.width - W))
    y0 = int(min(max(0, focus_y * im.height - H / 2), im.height - H))
    im = im.crop((x0, y0, x0 + W, y0 + H))
    im = ImageEnhance.Contrast(im).enhance(1.15)
    im = ImageEnhance.Color(im).enhance(1.25)
    im = ImageEnhance.Sharpness(im).enhance(1.3)
    # dark gradients top and bottom + a soft vignette
    sh = Image.new("L", (W, H), 0)
    px = sh.load()
    for y in range(H):
        a = 0
        if y < 420:
            a = int(170 * (1 - y / 420) ** 1.5)
        if y > 1050:
            a = max(a, int(225 * min(1, (y - 1050) / 600) ** 1.2))
        for x in range(0, W, 1):
            px[x, y] = a
    sh = ImageEnhance.Brightness(sh).enhance(1.0)
    vg = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vg).ellipse((-260, -200, W + 260, H + 200), fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    im = Image.composite(dark, im, sh)
    im = Image.composite(im, Image.blend(im, dark, 0.55), vg)
    d = ImageDraw.Draw(im)
    # logo + series pill
    lg = Image.open(LOGO).convert("RGBA").resize((150, 150), Image.LANCZOS)
    im.paste(lg, (40, 46), lg)
    if series:                                       # no pill when the film has no series name
        f, b = _fit(d, series, 58, W - 380)
        pw, ph = b[2] - b[0] + 70, b[3] - b[1] + 40
        px0 = W - 40 - pw
        d.rounded_rectangle((px0, 72, px0 + pw, 72 + ph), radius=ph // 2, fill=(250, 204, 21))
        d.text((px0 + 35 - b[0], 72 + 20 - b[1]), series, font=f, fill=(15, 15, 15), direction="rtl", language="fa")
    # badge, title, hook
    y = 1180
    if badge:
        f, b = _fit(d, badge, 64, W)
        bw, bh = b[2] - b[0] + 60, b[3] - b[1] + 34
        d.rounded_rectangle((W / 2 - bw / 2, y, W / 2 + bw / 2, y + bh), radius=18, fill=(220, 30, 40))
        d.text((W / 2 - (b[2] - b[0]) / 2 - b[0], y + 17 - b[1]), badge, font=f, fill="white", direction="rtl", language="fa")
        y += bh + 30
    y = _text(d, W / 2, y, title, 210, "white", "black", 14) + 40
    if hook:
        _text(d, W / 2, y, hook, 84, (255, 222, 40), "black", 9)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    im.save(out, quality=93)
    return out


if __name__ == "__main__":
    import sys
    thumb(*sys.argv[1:3], series=sys.argv[3], title=sys.argv[4], hook=sys.argv[5] if len(sys.argv) > 5 else "")
