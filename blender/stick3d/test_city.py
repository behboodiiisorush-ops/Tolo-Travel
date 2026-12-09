# quick look at the city: bpy.sh test_city.py
import bpy, sys, os, math, time
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import city
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; t0 = time.time()
city.build(shop_y=-4.0); print("build", time.time() - t0)
if "aerial" in sys.argv: city.skyline(); print("skyline", time.time() - t0)
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.use_denoising = True; sc.cycles.samples = 24
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.clip_end = 3000
def look(pos, tgt, lens, name, res=(540, 960)):
    cam.location = pos; d = Vector(tgt) - Vector(pos); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(HERE, "test", name + ".png"); t = time.time(); bpy.ops.render.render(write_still=True); print(name, time.time() - t)
which = sys.argv[1:] or ["street", "car", "wide"]
if "street" in which: look((0.5, -14, 1.6), (0, 5, 2.5), 24, "c_street")
if "car" in which: look((1.6, -9, 1.2), (4.4, -3, 0.7), 30, "c_car", (960, 540))
if "wide" in which: look((9, -20, 9), (-1, 0, 3), 22, "c_wide", (960, 540))
if "aerial" in which: look((60, -160, 90), (0, 200, 0), 24, "c_aerial", (960, 540))
if "shop" in which: look((1.5, -8, 1.6), (-3, -4, 1.5), 26, "c_shop")
if "side" in which:
    cars = sorted([o for o in bpy.data.objects if o.name.startswith("car")], key=lambda o: abs(o.location.y + 3))
    for k, c in enumerate(cars[:3]):
        p = c.location; look((p.x - 4.5, p.y - 3.5, 1.4), (p.x, p.y, 0.7), 30, f"c_side{k}", (960, 540))
