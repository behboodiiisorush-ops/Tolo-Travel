"""Patch t1.blend -> t1_grab.blend: while Arian bends for the extinguisher (frames 1008-1046) the camera looked down into
my own collar; now it turns to the extinguisher on the wall (blended in and out) and my body is hidden."""
import bpy, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "t1.blend"))
sc = bpy.context.scene
cam = sc.camera
A, B = 1008, 1046
EXT = bpy.data.objects["Extinguisher wall"].matrix_world.translation.copy() + Vector((0.0, 0.0, 0.1))
def seg(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)
qs = {}
for f in range(A, B + 1):
    sc.frame_set(f)
    q0 = cam.matrix_world.to_quaternion()
    want = (EXT - cam.matrix_world.translation).normalized().to_track_quat("-Z", "Y")
    w = seg((f - A) / 8.0) * (1 - seg((f - (B - 8)) / 8.0))
    if q0.dot(want) < 0:
        want.negate()
    qs[f] = q0.slerp(want, w)
for f, q in qs.items():
    cam.rotation_quaternion = q
    cam.keyframe_insert("rotation_quaternion", frame=f)
me = [o for o in bpy.data.objects if o.type == "ARMATURE" and o.get("nb_who") == "me"][0]
for o in bpy.data.objects:
    if o.type == "MESH" and (o.parent == me) and not o.hide_render:
        for f, h in ((A + 2, True), (B - 2, False)):
            o.hide_render = h
            o.keyframe_insert("hide_render", frame=f)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "t1_grab.blend"))
print("PATCHED")
