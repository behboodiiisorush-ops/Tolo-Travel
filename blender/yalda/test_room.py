"""quick look at the room:  ../cast/bpy.sh test_room.py [lit|cut]"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "cast"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import room
R = room.build()
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 16; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
cut = "cut" in sys.argv
if cut:
    R["lamp"].data.energy = 0; R["lamp_mat"].node_tree.nodes["Emission"].inputs["Strength"].default_value = 0
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 26
os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
for name, pos, tgt in (("pov", (0, -0.95, 0.92), (0, 1.6, 0.6)), ("left", (0, -0.95, 0.92), (-2.6, 1.0, 1.0)),
                       ("back", (1.2, 2.6, 1.5), (-0.4, -1.5, 0.4))):
    cam.location = pos; cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(HERE, "test", f"room_{name}{'_cut' if cut else ''}.png"); bpy.ops.render.render(write_still=True)
