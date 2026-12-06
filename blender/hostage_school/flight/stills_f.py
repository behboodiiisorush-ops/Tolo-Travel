"""Test stills from the built (and patched) sf.blend: ../../cast/bpy.sh stills_f.py 49,217,... -> test/s_XXXX.png"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "sf.blend"))
sc = bpy.context.scene
os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
for f in [int(v) for v in sys.argv[-1].split(",")]:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("STILL", f, flush=True)
