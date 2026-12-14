import sys; sys.path.insert(0, "../brand")
from thumb import thumb
from PIL import Image
f = int(sys.argv[1]) if len(sys.argv) > 1 else 285
thumb(f"frames/f_{f:04d}.png", "out/money_thumb.png", "معمای خانوادگی",
      "کی پول رو برداشت؟", "پولش زیر گلدون نیست... تو پیداش کن!", "معما ۲", focus=0.5, focus_y=0.58, zoom=1.15)
