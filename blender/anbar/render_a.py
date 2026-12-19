"""Render frames of a.blend for one camera:  ../cast/bpy.sh render_a.py K 1-450  -> frames/K/f_XXXX.png
CamK (Kian, top half) 540x600; CamA (Arian) 540x600 while the screen is split (frames <= SPLIT_END), 540x960 after
(Kian's phone has died: Arian fills the screen). Frames already on disk are skipped."""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
SPLIT_END = 1776
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "a.blend"))
sc = bpy.context.scene
sc.render.use_persistent_data = False
sc.cycles.samples = int(os.environ.get("SAMPLES", "10"))
cam = sys.argv[-2]
a, b = [int(v) for v in sys.argv[-1].split("-")]
sc.camera = bpy.data.objects["CamK" if cam == "K" else "CamA"]
out_dir = os.path.join(HERE, "frames", cam)
os.makedirs(out_dir, exist_ok=True)
for f in range(a, b + 1):
    out = os.path.join(out_dir, f"f_{f:04d}.png")
    if os.path.exists(out) and os.path.getsize(out) > 0:
        continue
    sc.render.resolution_x = 540
    sc.render.resolution_y = 600 if (cam == "K" or f <= SPLIT_END) else 960
    sc.frame_set(f)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
