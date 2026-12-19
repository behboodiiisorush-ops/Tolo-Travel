"""Render frames of b.blend (one POV camera, 540x960):  ../cast/bpy.sh render_b.py 1-210 -> frames/B/f_XXXX.png
Frames already on disk are skipped."""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "b.blend"))
sc = bpy.context.scene
sc.render.use_persistent_data = False
sc.cycles.samples = int(os.environ.get("SAMPLES", "10"))
a, b = [int(v) for v in sys.argv[-1].split("-")]
out_dir = os.path.join(HERE, "frames", "B")
os.makedirs(out_dir, exist_ok=True)
sc.render.resolution_x, sc.render.resolution_y = 540, 960
for f in range(a, b + 1):
    out = os.path.join(out_dir, f"f_{f:04d}.png")
    if os.path.exists(out) and os.path.getsize(out) > 0:
        continue
    sc.frame_set(f)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
