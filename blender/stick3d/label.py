# writes the names under the lineup (system python: Pillow + raqm)
import json, os
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.abspath(__file__))
d_ = json.load(open(os.path.join(H_, "out", "cast_lineup.json")))
img = Image.open(os.path.join(H_, "out", "cast_lineup.png")).convert("RGB"); d = ImageDraw.Draw(img)
font = ImageFont.truetype(os.path.join(H_, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf"), 38, layout_engine=ImageFont.Layout.RAQM)
W, H = img.size
for t, x in zip(d_["names"], d_["x"]):
    x *= W; tw = d.textlength(t, font=font)
    d.rounded_rectangle((x - tw / 2 - 14, H - 112, x + tw / 2 + 14, H - 50), 14, fill=(20, 20, 24))
    d.text((x - tw / 2, H - 110), t, font=font, fill=(255, 255, 255))
img.save(os.path.join(H_, "out", "cast_names.png"))
