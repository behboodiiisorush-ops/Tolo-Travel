"""Render frames A..B of film.blend through camera CAM -> frames/<cam>/f_XXXX.png (skips frames on disk).
    ../cast/bpy.sh render_range.py CAM A B        CAM = main | arin | mahsa | kian"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
CAM, A, B = sys.argv[-3], int(sys.argv[-2]), int(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "film.blend"))
sc = bpy.context.scene
sc.camera = bpy.data.objects["Camera" if CAM == "main" else f"Cam {CAM}"]
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.use_persistent_data = True
d = os.path.join(HERE, "frames", CAM)
os.makedirs(d, exist_ok=True)
for f in range(A, B + 1):
    out = os.path.join(d, f"f_{f:04d}.png")
    if os.path.exists(out) and os.path.getsize(out) > 0:
        continue
    sc.frame_set(f)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("RENDERED", CAM, f, flush=True)
