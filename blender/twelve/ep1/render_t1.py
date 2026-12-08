"""Render frames of t1.blend: ../../cast/bpy.sh render_t1.py a-b -> frames/f_XXXX.png (skips frames on disk);
    ../../cast/bpy.sh render_t1.py --still 12.5,36 -> test/r_<t>.png"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, os.environ.get("BLEND", "t1.blend")))
sc = bpy.context.scene
sc.render.use_persistent_data = False   # keeping data between frames turned hair into flat black shapes
if "--still" in sys.argv:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for tt in [float(v) for v in sys.argv[sys.argv.index("--still") + 1].split(",")]:
        sc.frame_set(int(round(tt * 24)) + 1)
        sc.render.filepath = os.path.join(HERE, "test", f"r_{tt:06.2f}.png")
        bpy.ops.render.render(write_still=True)
    sys.exit(0)
a, b = [int(v) for v in sys.argv[-1].split("-")]
os.makedirs(os.path.join(HERE, "frames"), exist_ok=True)
for f in range(a, b + 1):
    out = os.path.join(HERE, "frames", f"f_{f:04d}.png")
    if os.path.exists(out) and os.path.getsize(out) > 0:
        continue
    sc.frame_set(f)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
