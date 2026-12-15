"""render a few views of the empty shop:  ../cast/bpy.sh test_shop.py"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
import shop  # noqa: E402

S = shop.build()
sc = bpy.context.scene
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.sensor_width = 36
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
VIEWS = {"door": ((1.9, -1.2, 1.6), (0, 4.5, 1.2), 24),
         "counter": ((-0.4, 2.3, 1.45), (0.2, 4.8, 1.0), 30),
         "mirror": ((0.8, 2.6, 1.55), (-0.2, 6.0, 1.3), 35),
         "trays": ((0.0, 2.9, 1.35), (0.0, 3.7, 1.0), 40),
         "side": ((1.5, 1.0, 1.5), (-3.0, 3.0, 1.4), 28),
         "out": ((0.5, -3.8, 1.7), (1.0, 2.0, 1.5), 26),
         "hero": ((-2.2, 1.0, 1.75), (0.6, 5.2, 1.2), 22),
         "price": ((-1.8, 2.6, 1.7), (-2.0, 4.2, 2.4), 40),
         "monitor": ((1.6, 4.6, 1.3), (1.6, 6.0, 1.2), 40),
         "card": ((-2.3, 2.9, 1.15), (-2.3, 3.6, 1.05), 45),
         "towers": ((-0.6, 4.6, 1.75), (-0.9, 6.0, 1.6), 30)}
want = sys.argv[sys.argv.index("--") + 1].split(",") if "--" in sys.argv else list(VIEWS)
for k in want:
    loc, tgt, lens = VIEWS[k]
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    sc.render.filepath = os.path.join(HERE, "test", f"shop_{k}.png")
    bpy.ops.render.render(write_still=True)
    print("wrote", k)
