"""Short thumbnail (1080x1920) for «آخرین تله‌کابین».   python3 thumb_cable.py [frame] [focus_y] [zoom]
Default frame (v2): Kian hanging out of the open door over the gorge, Arin holding his wrists (54.0 s, red light)."""
import sys; sys.path.insert(0, "../brand")
from thumb import thumb
f = int(sys.argv[1]) if len(sys.argv) > 1 else 1297
fy = float(sys.argv[2]) if len(sys.argv) > 2 else 0.75
z = float(sys.argv[3]) if len(sys.argv) > 3 else 1.35
thumb(f"frames/main/f_{f:04d}.png", "out/cable_thumb.png", "سفر به سوئیس",
      "آخرین تله‌کابین", "کیان از کابین آویزونه!", "ترسناک", focus=0.5, focus_y=fy, zoom=z)
