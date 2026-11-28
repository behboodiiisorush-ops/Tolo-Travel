"""Patch s1.blend in place: shot 1.1 camera in front of the houses + the blue sky (Blender 5 Background node)."""
import bpy, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines1 import FPS  # noqa: E402
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "s1.blend"))
CAM11 = [(0.0, (31, -21.5, 13.5), (24, 0, 2.5)), (8.0, (25, -11.5, 3.0), (24, 0, 4.2))]


def seg(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


cam = bpy.data.objects["Cam 1.1"]
cam.animation_data_clear()
for f in range(1, int(8.0 * FPS) + 2):
    t = (f - 1) / FPS
    (a, la, ta), (b, lb, tb) = CAM11
    u = seg(t, a, b)
    loc, tgt = Vector(la).lerp(Vector(lb), u), Vector(ta).lerp(Vector(tb), u)
    cam.location = loc
    cam.rotation_quaternion = (tgt - loc).to_track_quat("-Z", "Y")
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
w = bpy.context.scene.world
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.42, 0.62, 0.92, 1)
bg.inputs["Strength"].default_value = 1.0
bpy.ops.wm.save_mainfile()
print("PATCHED")
