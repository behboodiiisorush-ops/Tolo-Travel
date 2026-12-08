"""Re-key one camera in s1.blend: bpy.sh patch_cam.py 1.6  (keys from CAMS below; same easing as scene1.camera)."""
import bpy, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines1 import FPS, fr  # noqa: E402
Z1, H = 3.2, 1.05
SA = Vector((25.0, 4.0, Z1 + H))
CAMS = {"1.6": ([(41.0, (24.1, 2.6, Z1 + 1.25), SA), (47.0, (24.25, 2.75, Z1 + 1.22), SA + Vector((0, 0, 0.02)))], 38)}
name = sys.argv[-1]
keys, lens = CAMS[name]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "s1.blend"))


def seg(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


cam = bpy.data.objects["Cam " + name]
cam.animation_data_clear()
cam.data.lens = lens
for f in range(fr(keys[0][0]), fr(keys[-1][0]) + 1):
    t = (f - 1) / FPS
    for (a, la, ta), (b, lb, tb) in zip(keys, keys[1:]):
        if a <= t <= b:
            u = seg(t, a, b)
            loc, tgt = Vector(la).lerp(Vector(lb), u), Vector(ta).lerp(Vector(tb), u)
    cam.location = loc
    cam.rotation_quaternion = (Vector(tgt) - loc).to_track_quat("-Z", "Y")
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
bpy.ops.wm.save_mainfile()
print("PATCHED", name)
