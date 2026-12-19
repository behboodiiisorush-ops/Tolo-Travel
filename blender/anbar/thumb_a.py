"""Short thumbnail for «انبار آتش‌گرفته»: Kian in the flames over the figure in the smoking door -> out/anbar_thumb.png"""
import os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from thumb import thumb
k = Image.open(os.path.join(HERE, "frames/K/f_0860.png")).convert("RGB")
a = Image.open(os.path.join(HERE, "frames/A/f_2050.png")).convert("RGB")
a = a.crop((0, 200, 540, 800))
im = Image.new("RGB", (540, 1206), (230, 230, 230))
im.paste(k, (0, 0)); im.paste(a, (0, 606))
thumb(im, os.path.join(HERE, "out/anbar_thumb.png"), "داستان‌های POV", "انبار آتش‌گرفته", "فقط ۹۰ ثانیه وقت داشت...",
      "۹۰ ثانیه", focus=0.5, focus_y=0.5)
