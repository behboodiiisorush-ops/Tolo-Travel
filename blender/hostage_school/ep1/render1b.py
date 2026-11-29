"""Render frames of s1.blend: ../../cast/bpy.sh render.py a-b -> frames/f_XXXX.png (skips frames on disk).
The camera of each frame comes from the shot list (lines1.SHOTS)."""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines1b import FPS, shot_at  # noqa: E402
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "s1b.blend"))
sc = bpy.context.scene
a, b = [int(v) for v in sys.argv[-1].split("-")]
os.makedirs(os.path.join(HERE, "framesb"), exist_ok=True)
for f in range(a, b + 1):
    out = os.path.join(HERE, "framesb", f"f_{f:04d}.png")
    if os.path.exists(out) and os.path.getsize(out) > 0:
        continue
    sc.frame_set(f)
    sc.camera = bpy.data.objects["Cam " + shot_at((f - 1) / FPS)]
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
