import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "cast"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import set_garden as S
import time; t0 = time.time()
H = S.build()
print("objects", len(bpy.data.objects), "build s", round(time.time() - t0, 1))
sc = bpy.context.scene
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 24; cam.data.sensor_width = 36
sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("SAMPLES", "16")); sc.cycles.use_denoising = True
sc.cycles.device = "CPU"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = float(os.environ.get("EXPO", "0"))
sc.render.image_settings.file_format = "JPEG"
views = {"dance": ((0.5, -1.0, 1.55), (0, 9.6, 1.4)), "garden": ((0.3, 5.0, 1.55), (0.5, -18, 1.2)),
         "kitchen": ((9.2, 10.4, 1.5), (13.5, 9.0, 0.9)), "alley": ((15.0, 13.0, 1.5), (17.0, 4.0, 1.0)),
         "tables": ((4.0, -2.0, 1.6), (9.0, -12, 0.6))}
for k in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else views:
    a, b = views[k]
    cam.location = a
    cam.rotation_euler = (Vector(b) - Vector(a)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(HERE, "test", f"set_{k}.jpg")
    t0 = time.time(); bpy.ops.render.render(write_still=True); print(k, "render s", round(time.time() - t0, 1))
