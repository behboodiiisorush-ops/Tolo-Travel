"""Short thumbnail (1080x1920) for «آخرین تله‌کابین».   python3 thumb_cable.py [frame] [focus_y] [zoom]
Default frame: the door gap open over the gorge, Kian sliding towards it (47.8 s)."""
import sys; sys.path.insert(0, "../brand")
from thumb import thumb
f = int(sys.argv[1]) if len(sys.argv) > 1 else 1148
fy = float(sys.argv[2]) if len(sys.argv) > 2 else 0.45
z = float(sys.argv[3]) if len(sys.argv) > 3 else 1.1
thumb(f"frames/main/f_{f:04d}.png", "out/cable_thumb.png", "سفر به سوئیس",
      "آخرین تله‌کابین", "درِ کابین وسطِ آسمون باز شد!", "ترسناک", focus=0.5, focus_y=fy, zoom=z)
