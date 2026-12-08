"""Aim an arm of a mocap-driven character at a point (on top of the Mixamo motion): for every frame of [f0, f1] the
upper arm and forearm are turned (in world space) so the straight arm points at target(f), blended by weight(f) 0..1,
and keyed. Used for handing over / taking the flash drive in ep3."""
import bpy
from mathutils import Quaternion


def reach(rig, side, f0, f1, target, weight):
    sc = bpy.context.scene
    names = [f"upperarm_{side}", f"lowerarm_{side}"]
    for f in range(f0, f1 + 1):
        w = weight(f)
        if w <= 0.0:
            continue
        sc.frame_set(f)
        tgt = target(f)
        for nm in names:
            pb = rig.pose.bones[nm]
            m = rig.matrix_world @ pb.matrix
            head = m.translation.copy()
            v = (m.to_3x3() @ pb.bone.y_axis.__class__((0, 1, 0))).normalized()
            d = (tgt - head).normalized()
            q = Quaternion().slerp(v.rotation_difference(d), w)
            rot = q.to_matrix().to_4x4() @ m.to_3x3().to_4x4()
            rot.translation = head
            pb.matrix = rig.matrix_world.inverted() @ rot
            bpy.context.view_layer.update()
            pb.keyframe_insert("rotation_quaternion", frame=f)
