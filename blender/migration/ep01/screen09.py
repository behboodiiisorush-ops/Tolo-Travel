"""Put the Persian passport-site screen (../textures/laptop.png) onto the laptop in img/09.png -> img/09.png (keeps 09_orig.png)."""
import os, shutil
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(HERE, "img", "09_orig.png")
if not os.path.exists(src):
    shutil.copy(os.path.join(HERE, "img", "09.png"), src)
base = Image.open(src).convert("RGB")
scr = Image.open(os.path.join(HERE, "..", "textures", "laptop.png")).convert("RGB")
dst = [(144, 228), (562, 226), (597, 532), (176, 568)]          # TL TR BR BL of the screen in 09
w, h = scr.size
srcq = [(0, 0), (w, 0), (w, h), (0, h)]
A, B = [], []
for (x, y), (u, v) in zip(dst, srcq):
    A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    B += [u, v]
coef = np.linalg.solve(np.array(A, float), np.array(B, float))
warped = scr.transform(base.size, Image.PERSPECTIVE, coef, Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.8))
mask = Image.new("L", base.size, 0)
ImageDraw.Draw(mask).polygon(dst, fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(1.2))
# screens glow: slightly dim and cool to sit in the dark room
warped = Image.blend(warped, Image.new("RGB", base.size, (180, 195, 230)), 0.12)
out = Image.composite(warped, base, mask)
out.save(os.path.join(HERE, "img", "09.png"))
print("ok")
