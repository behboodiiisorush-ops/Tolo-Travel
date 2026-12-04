"""Set check: ../cast/bpy.sh set_test.py -> test/set_*.png"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
import hotel_set as S   # noqa: E402
S.lobby(); S.room199(); S.lift_panel()
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 8
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.view_settings.view_transform = "AgX"
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (0.01, 0.01, 0.015, 1)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 22
SHOTS = {"lobby_back": ((-1.5, 2.0, 1.6), (0.0, 10.0, 2.4)), "lobby_glass": ((0, 9, 1.6), (0, -2, 1.6)),
         "lobby_right": ((2, 5, 1.6), (8.9, 6.5, 2.0)), "lobby_lift": ((-4, 7, 1.6), (-9, 9, 1.4)),
         "room_door": ((40.6, 4.2, 1.6), (43.0, 0, 1.2)), "room_back": ((42.5, 0.6, 1.6), (42.5, 5, 2.0)),
         "corridor": ((44.5, -1.4, 1.6), (43.0, 0, 1.4)), "lift_panel": ((-9.6, 9.3, 1.62), (-9.6, 8.2, 1.45))}
os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
for k, (a, b) in SHOTS.items():
    cam.location = a
    cam.rotation_euler = (Vector(b) - Vector(a)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(HERE, "test", f"set_{k}.png")
    bpy.ops.render.render(write_still=True)
