"""Delivery sample: two stills of «همزاد» with captions, side by side -> out/sample.png"""
from PIL import Image, ImageDraw, ImageFont
F = "../../fonts/Vazirmatn-FD-ExtraBold.ttf"
big = ImageFont.truetype(F, 84, layout_engine=ImageFont.Layout.RAQM)
tag = ImageFont.truetype(F, 52, layout_engine=ImageFont.Layout.RAQM)
W, Y = (255, 255, 255), (255, 214, 0)


def cap(im, words, y=1300):
    d = ImageDraw.Draw(im)
    ws = [d.textlength(w, font=big, direction="rtl") for w, _ in words]
    x = 540 + (sum(ws) + 26 * (len(words) - 1)) / 2
    for (w, c), wd in zip(words, ws):
        x -= wd
        d.text((x, y), w, font=big, fill=c, stroke_width=11, stroke_fill=(0, 0, 0), direction="rtl")
        x -= 26


def label(im, text, col):
    d = ImageDraw.Draw(im)
    tw = d.textlength(text, font=tag, direction="rtl")
    d.rounded_rectangle((540 - tw / 2 - 30, 70, 540 + tw / 2 + 30, 160), 40, fill=col)
    d.text((540 - tw / 2, 78), text, font=tag, fill=(255, 255, 255), direction="rtl")


if __name__ == "__main__":
    a = Image.open("out/pov_me.png").convert("RGB")
    b = Image.open("out/pov_mom.png").convert("RGB")
    cap(a, [("مامان...", W), ("خوابم", W), ("نمی‌بره", Y)])
    cap(b, [("باشه", W), ("عزیزم،", W), ("الان", W), ("برات", W), ("میارم", Y)])
    label(a, "از چشم من", (30, 70, 160))
    label(b, "از چشم مامان", (170, 120, 60))
    c = Image.new("RGB", (2200, 1920), (0, 0, 0))
    c.paste(a, (0, 0)); c.paste(b, (1120, 0))
    c.save("out/sample.png")
    c.resize((1100, 960)).save("out/sample_small.png")
