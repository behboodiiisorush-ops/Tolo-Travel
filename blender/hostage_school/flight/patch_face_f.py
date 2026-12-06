"""Clear blinks for «پرواز بی‌بازگشت» (the user, 2026-12-06: «چشم و لب همه چی، پلک زدن واضح باشه»), applied on sf.blend.
The old blink was a 4-frame triangle, sampled only every 3rd frame on the extras, so many blinks never showed.
Here every face with lids gets a real blink keyed on every frame: lids shut in 2 frames, stay shut 2 frames,
open in 3 (≈0.3 s), every 2.6–4.4 s per character (faster once the panic starts), sometimes a double blink.
The rest of the lid pose (wide-open fear) is kept. Idempotent: the original lid keys are stored and reused.
    ../../cast/bpy.sh patch_face_f.py"""
import math, os, random, sys
import bpy
from mathutils import Quaternion, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import beats as B  # noqa: E402
from lines_f import FPS  # noqa: E402

BLEND = os.path.join(HERE, "sf.blend")
PANIC = B.T_GRAB - 0.3


def blink_times(seed, end):
    rnd = random.Random(seed)
    t, out = rnd.uniform(0.3, 2.5), []
    while t < end:
        out.append(t)
        if rnd.random() < 0.18:
            out.append(t + 0.38)                    # a double blink now and then
        per = rnd.uniform(2.6, 4.4) * (0.7 if t > PANIC else 1.0)
        t += per
    return out


def shut(t, times):
    """0..1 lid closure at time t: 2 frames down, 2 shut, 3 up."""
    c, d, o = 2 / FPS, 2 / FPS, 3 / FPS
    v = 0.0
    for t0 in times:
        u = t - t0
        if u < -0.01 or u > c + d + o + 0.01:
            continue
        if u < c:
            k = u / c
        elif u < c + d:
            k = 1.0
        else:
            k = 1.0 - (u - c - d) / o
        v = max(v, min(1.0, max(0.0, k)))
    return v


def curves(action):
    try:
        return list(action.fcurves)
    except AttributeError:
        return [fc for l in action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    n = sc.frame_end
    done = 0
    for rig in bpy.data.objects:
        if rig.type != "ARMATURE" or "lid_l" not in rig.pose.bones or rig.animation_data is None or rig.animation_data.action is None:
            continue
        if rig.name.lower().startswith("arian"):
            continue
        fcs = {(fc.data_path, fc.array_index): fc for fc in curves(rig.animation_data.action)}
        times = blink_times(sum(map(ord, rig.name)) * 7 + 3, n / FPS + 1)
        for side in ("l", "r"):
            path = f'pose.bones["lid_{side}"].rotation_quaternion'
            if (path, 0) not in fcs:
                continue
            pb = rig.pose.bones[f"lid_{side}"]
            ax = (pb.bone.matrix_local.to_3x3().inverted() @ Vector((1, 0, 0))).normalized()
            key = f"lid_orig_{side}"
            if key not in rig:
                rig[key] = [2 * math.atan2(Vector([fcs[(path, i)].evaluate(f) for i in (1, 2, 3)]).dot(ax),
                                           fcs[(path, 0)].evaluate(f)) for f in range(1, n + 1)]
            ang = list(rig[key])
            base, prev = [], 0.0
            for a in ang:                           # drop the old thin blinks, keep the rest (wide eyes)
                if a < math.radians(12):
                    prev = a
                base.append(prev)
            for i in range(4):
                fcs[(path, i)].keyframe_points.clear()
                fcs[(path, i)].keyframe_points.add(n)
            for k in range(n):
                t = k / FPS
                a = max(base[k], math.radians(95) * shut(t, times))
                q = Quaternion(ax, a)
                for i in range(4):
                    kp = fcs[(path, i)].keyframe_points[k]
                    kp.co = (k + 1, q[i])
                    kp.interpolation = "LINEAR"
            for i in range(4):
                fcs[(path, i)].update()
        done += 1
    bpy.ops.wm.save_mainfile(filepath=BLEND)
    print("FACE_PATCHED", done, "faces")


main()
