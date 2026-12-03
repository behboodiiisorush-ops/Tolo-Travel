"""Preview frames from again.blend: ../cast/bpy.sh preview_rest.py a b step -> preview/p_XXXX.png (half size)."""
import bpy, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "again.blend"))
sc = bpy.context.scene
a, b, st = [int(v) for v in sys.argv[-3:]]
sc.render.resolution_percentage = 50
sc.eevee.taa_render_samples = 2
for f in range(a, b + 1, st):
    out = os.path.join(HERE, "preview", f"p_{f:04d}.png")
    if os.path.exists(out):
        continue
    t0 = time.time()
    sc.frame_set(f)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("TIME", f, round(time.time() - t0, 1))
