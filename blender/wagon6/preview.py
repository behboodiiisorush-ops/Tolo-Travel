"""Quick review renders of wagon6.blend: ../cast/bpy.sh preview.py a b step -> preview/p_XXXX.png (half size, 1 sample)."""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "wagon6.blend"))
sc = bpy.context.scene
a, b, st = [int(v) for v in sys.argv[-3:]]
sc.render.resolution_percentage = 50
sc.eevee.taa_render_samples = 1
os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
for f in range(a, b + 1, st):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(HERE, "preview", f"p_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
