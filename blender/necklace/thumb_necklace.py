import sys; sys.path.insert(0, "../brand")
from thumb import thumb
from PIL import Image
f = int(sys.argv[1]) if len(sys.argv) > 1 else 265
thumb(f"frames/f_{f:04d}.png", "out/necklace_thumb.png", "معمای خانوادگی",
      "کی گردنبند رو برداشت؟", "دزد بین ماست... تو پیداش کن!", "معما", focus=0.5, focus_y=0.72, zoom=1.3)
