"""Render the frames of one part: ../cast/bpy.sh render_part.py 3  (parts/part3.blend -> frames/f_XXXX.png, global
frame numbers, every STEP-th frame (odd frames: STEP=2); frames already on disk are skipped, so a restart carries on)."""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
part = int(sys.argv[-1])
STEP = int(os.environ.get("STEP", "2"))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "parts", f"part{part}.blend"))
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.render.use_persistent_data = True
os.makedirs(os.path.join(HERE, "frames"), exist_ok=True)
for f in range(sc.frame_start, sc.frame_end + 1):
    if (f - 1) % STEP:
        continue
    out = os.path.join(HERE, "frames", f"f_{f:04d}.png")
    if os.path.exists(out) and os.path.getsize(out) > 0:
        continue
    sc.frame_set(f)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("RENDERED", f, flush=True)
