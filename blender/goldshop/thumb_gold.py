"""Short thumbnail (1080x1920) for «کی انگشتر رو برداشت؟».   python3 thumb_gold.py [frame] [focus_y] [zoom]
Default frame: Mr Rezaei's shocked face (45.3–47.8 s) — «یکیش نیست!»."""
import sys; sys.path.insert(0, "../brand")
from thumb import thumb
f = int(sys.argv[1]) if len(sys.argv) > 1 else 1105
fy = float(sys.argv[2]) if len(sys.argv) > 2 else 0.45
z = float(sys.argv[3]) if len(sys.argv) > 3 else 1.15
thumb(f"frames/main/f_{f:04d}.png", "out/gold_thumb.png", "معمای طلافروشی",
      "کی انگشتر رو برداشت؟", "جوابش توی فیلمه!", "معما", focus=0.5, focus_y=fy, zoom=z)
