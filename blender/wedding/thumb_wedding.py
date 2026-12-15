"""Short thumbnail (1080x1920) for «سکه‌های عروس».   python3 thumb_wedding.py [frame] [focus_y] [zoom]"""
import sys; sys.path.insert(0, "../brand")
from thumb import thumb
f = int(sys.argv[1]) if len(sys.argv) > 1 else 664
fy = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
z = float(sys.argv[3]) if len(sys.argv) > 3 else 1.25
thumb(f"frames/main/f_{f:04d}.png", "out/wedding_thumb.png", "معمای عروسی",
      "کی سکه‌ها رو برداشت؟", "جواب توی سه تا فیلمِ گوشیه!", "معما", focus=0.5, focus_y=fy, zoom=z)
