"""Render frames of border_run2.blend (EEVEE, on twos: odd frames only), skipping frames already on disk.
    ../cast/bpy.sh render2.py 1-1835"""
import os, sys
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "border_run2.blend"))
sc = bpy.context.scene
a, b = [int(v) for v in sys.argv[-1].split("-")]
os.makedirs(os.path.join(HERE, "frames"), exist_ok=True)
for f in range(a, b + 1):
    if f % 2 == 0:
        continue
    out = os.path.join(HERE, "frames", f"f_{f:04d}.png")
    if os.path.exists(out) and os.path.getsize(out) > 0:
        continue
    sc.frame_set(f)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
