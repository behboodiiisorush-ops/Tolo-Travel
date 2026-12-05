"""Render frames of one part: ../cast/bpy.sh render.py <part> a-b -> frames/f_XXXX.png (on twos, skips frames on disk)."""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
part, rng = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "blend", part + ".blend"))
sc = bpy.context.scene
sc.eevee.taa_render_samples = int(os.environ.get("SAMPLES", "4"))
a, b = [int(v) for v in rng.split("-")]
a, b = max(a, sc.frame_start), min(b, sc.frame_end)
os.makedirs(os.path.join(HERE, "frames"), exist_ok=True)
for f in range(a | 1, b + 1, 2):
    out = os.path.join(HERE, "frames", f"f_{f:04d}.png")
    if os.path.exists(out) and os.path.getsize(out) > 0:
        continue
    sc.frame_set(f)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
