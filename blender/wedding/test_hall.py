import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast")); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
import hall
H = hall.build("22:14")
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 12; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.view_settings.view_transform = "AgX"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
cam = bpy.data.cameras.new("cam"); cam.lens = 28
co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
for d in H["disco"]: d.data.energy = 300
H["disco"][0].rotation_euler = (0.3, 0.2, 0); H["disco"][2].rotation_euler = (-0.3, 0.1, 0)
shots = {"stage": ((0.6, 2.5, 1.65), (1.0, 7.5, 1.2)),
         "floor": ((-1.5, -4.5, 1.65), (0.5, 3.0, 0.8)),
         "clock": ((-3.0, 2.2, 1.65), (-7.0, 4.2, 2.9)),
         "box": ((1.5, 6.4, 1.6), (1.55, 7.2, 1.15))}
os.makedirs("/tmp/claude-0/s/872042655652/scratchpad/hall", exist_ok=True)
for k, (p, t) in shots.items():
    co.location = p
    co.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"/tmp/claude-0/s/872042655652/scratchpad/hall/{k}.png"
    bpy.ops.render.render(write_still=True)
lid = bpy.data.objects["Coin lid"]
print("LID", [tuple(round(x, 3) for x in lid.matrix_world @ __import__("mathutils").Vector(c)) for c in lid.bound_box][:2], lid.hide_render)
