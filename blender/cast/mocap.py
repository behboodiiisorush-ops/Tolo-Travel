"""Put Mixamo motion capture (FBX, "Without Skin") on a cast character's game_engine rig.

    import mocap
    clip = mocap.load("blender/mocap/jog_in_circle.fbx")          # imported armature + its fps
    mocap.apply(ch, clip, start=1, length=None, speed=1.0,          # keys ch.rig frames start..
                offset=(x, y, 0), facing=0.0, in_place=False)

Retargeting is done in world space: every mapped target bone gets the source bone's rotation change
from its rest pose, so differences in bone rolls / rest poses between Mixamo and MakeHuman don't matter.
The hips also carry the source's root motion, scaled to the character's leg length.
"""
import bpy, math
from mathutils import Matrix, Quaternion, Vector

MAP = {
    "pelvis": "Hips", "spine_01": "Spine", "spine_02": "Spine1", "spine_03": "Spine2",
    "neck_01": "Neck", "head": "Head",
    "clavicle_l": "LeftShoulder", "upperarm_l": "LeftArm", "lowerarm_l": "LeftForeArm", "hand_l": "LeftHand",
    "clavicle_r": "RightShoulder", "upperarm_r": "RightArm", "lowerarm_r": "RightForeArm", "hand_r": "RightHand",
    "thigh_l": "LeftUpLeg", "calf_l": "LeftLeg", "foot_l": "LeftFoot", "ball_l": "LeftToeBase",
    "thigh_r": "RightUpLeg", "calf_r": "RightLeg", "foot_r": "RightFoot", "ball_r": "RightToeBase",
}
for s, S in (("l", "Left"), ("r", "Right")):
    for f, F in (("thumb", "Thumb"), ("index", "Index"), ("middle", "Middle"), ("ring", "Ring"), ("pinky", "Pinky")):
        for i in (1, 2, 3):
            MAP[f"{f}_0{i}_{s}"] = f"{S}Hand{F}{i}"


LAST = {}        # rig name -> (last keyed frame, {bone: quaternion}, hips height) for blending segments


class Clip:
    def __init__(self, arm, fps, first, last):
        self.arm, self.fps, self.first, self.last = arm, fps, first, last

    @property
    def seconds(self):
        return (self.last - self.first) / self.fps


def load(path, fps=None):
    before = set(bpy.data.objects)
    sc = bpy.context.scene
    keep_fps = sc.render.fps
    bpy.ops.import_scene.fbx(filepath=path, automatic_bone_orientation=False)
    file_fps = sc.render.fps / sc.render.fps_base
    sc.render.fps = keep_fps
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    for o in new:
        o.hide_render = True
        pass                       # (hide_viewport would stop it from being evaluated)
    act = arm.animation_data.action
    first, last = act.frame_range
    return Clip(arm, fps or file_fps, first, last)


def _src_name(arm, short):
    for b in arm.pose.bones:
        if b.name.split(":")[-1] == short:
            return b.name
    return None


def apply(ch, clip, start=1, length=None, speed=1.0, offset=(0, 0, 0), facing=0.0, in_place=False,
          fps=24, put=None, src_from=0.0, loop=False, place=None, blend=0):
    """Key ch.rig for `length` frames from `start` (default: the rest of the clip). facing in degrees (0 = +Y).
    src_from: seconds into the clip to start from; loop: wrap around (for walk cycles);
    place: optional fn(j) -> (offset, facing) per frame j (moving along a path; use in_place=True).
    speed < 0 plays the clip backwards from src_from. blend: frames over which the body eases out of the pose
    the previous segment ended on (only when that segment ended on frame start-1)."""
    sc = bpy.context.scene
    src, tgt = clip.arm, ch.rig
    names = {t: _src_name(src, s) for t, s in MAP.items()}
    names = {t: s for t, s in names.items() if s and t in tgt.pose.bones}
    n = length or int(max(0.0, clip.seconds - src_from) * fps / abs(speed)) + 1
    prev = LAST.get(tgt.name)
    if not blend or prev is None or prev[0] != start - 1:
        prev = None
    # target placement: rig object at offset, rotated to `facing`
    rz = math.radians(facing) + math.pi
    tgt.location = offset
    tgt.rotation_mode = "XYZ"
    tgt.rotation_euler = (0, 0, rz)
    for i in range(3):
        tgt.keyframe_insert("location", index=i, frame=start)
    tgt.keyframe_insert("rotation_euler", index=2, frame=start)
    bpy.context.view_layer.update()
    T = tgt.matrix_world.copy()
    Tq = T.to_quaternion()
    # rest data
    S0 = src.matrix_world.copy()
    srest = {b.name: S0 @ b.bone.matrix_local for b in src.pose.bones}
    trest_arm = {b.name: b.bone.matrix_local.copy() for b in tgt.pose.bones}
    hips_src_rest = srest[names["pelvis"]].translation.copy()
    src_leg = (srest[names["thigh_l"]].translation - srest[names["foot_l"]].translation).length
    tgt_leg = (trest_arm["thigh_l"].translation - trest_arm["foot_l"].translation).length
    k = tgt_leg / max(1e-6, src_leg)
    # rest-pose difference (Mixamo T-pose vs MakeHuman A-pose): rotate each target bone's rest direction
    # onto the source bone's rest direction, in world space
    off = {}
    for t, sn in names.items():
        tdir = trest_arm[t].to_quaternion() @ Vector((0, 1, 0))      # armature space == source world (both face -Y)
        sdir = srest[sn].to_quaternion() @ Vector((0, 1, 0))
        off[t] = tdir.rotation_difference(sdir)
    order = [b for b in tgt.pose.bones]          # data order is parent-before-child
    keys = []
    prevq = {}
    for j in range(n):
        f = start + j
        sf = clip.first + src_from * clip.fps + j * speed * clip.fps / fps
        if loop:
            span = clip.last - clip.first
            sf = clip.first + (sf - clip.first) % span
        sf = min(max(sf, clip.first), clip.last)
        if place is not None:
            off_j, fac_j = place(j)
            Tm = Matrix.Translation(Vector(off_j)) @ Matrix.Rotation(math.radians(fac_j) + math.pi, 4, "Z")
            T, Tq = Tm, Tm.to_quaternion()
            tgt.location = off_j
            tgt.rotation_euler = (0, 0, math.radians(fac_j) + math.pi)
            for i in range(3):
                tgt.keyframe_insert("location", index=i, frame=start + j)
            tgt.keyframe_insert("rotation_euler", index=2, frame=start + j)
        sc.frame_set(int(sf), subframe=sf - int(sf))
        Rdes = {}                                    # desired armature-space rotation of each target bone
        for pb in order:
            b = pb.bone
            rest = trest_arm[pb.name]
            if pb.name in names:
                sn = names[pb.name]
                sw = (S0 @ src.pose.bones[sn].matrix).to_quaternion()
                delta = sw @ srest[sn].to_quaternion().inverted()          # world-space change from rest
                want = delta @ off[pb.name] @ rest.to_quaternion()
            else:
                pr = Rdes.get(b.parent.name) if b.parent else None
                if pr is None:
                    want = rest.to_quaternion()
                else:
                    want = pr @ (trest_arm[b.parent.name].to_quaternion().inverted() @ rest.to_quaternion())
            Rdes[pb.name] = want
            if b.parent:
                parent_now = Rdes[b.parent.name] @ trest_arm[b.parent.name].to_quaternion().inverted() \
                    @ rest.to_quaternion()
            else:
                parent_now = rest.to_quaternion()
            q = parent_now.inverted() @ want
            p0 = prevq.get(pb.name)
            if p0 is not None and p0.dot(q) < 0:
                q.negate()
            if prev is not None and j < blend and pb.name in prev[1]:
                u = (j + 1) / (blend + 1)
                q = prev[1][pb.name].slerp(q, u * u * (3 - 2 * u))
            prevq[pb.name] = q
            keys.append((pb.name, "rotation_quaternion", f, tuple(q)))
        # hips: root motion
        hw = (S0 @ src.pose.bones[names["pelvis"]].matrix).translation
        d = (hw - hips_src_rest) * k
        if in_place:
            d.x = d.y = 0.0
        if prev is not None and j < blend:
            u = (j + 1) / (blend + 1)
            d.z = prev[2] + (d.z - prev[2]) * u * u * (3 - 2 * u)
        last_z = d.z
        d_arm = d                                   # source world == target armature space
        rest = trest_arm["pelvis"]
        par = trest_arm["Root"] if "Root" in trest_arm else Matrix()
        loc = rest.to_quaternion().inverted() @ d_arm
        keys.append(("pelvis", "location", f, tuple(loc)))
    LAST[tgt.name] = (start + n - 1, dict(prevq), last_z)
    # write all keys (straight into the F-curves: keyframe_insert per bone per frame was 80% of the build time)
    data = {}
    for name, path, f, val in keys:
        if path == "rotation_quaternion":
            tgt.pose.bones[name].rotation_mode = "QUATERNION"
        dp = f'pose.bones["{name}"].{path}'
        for i, v in enumerate(val):
            data.setdefault((dp, i), []).append((f, v))
    bulk_keys(tgt, data)
    return n


def bulk_keys(obj, data):
    """data: {(data_path, index): [(frame, value), ...]} -> Bezier keys; replaces existing keys on those frames"""
    import numpy as np
    if not data:
        return
    if obj.animation_data is None or obj.animation_data.action is None:
        (dp, i), lst = next(iter(data.items()))
        obj.keyframe_insert(dp, index=i, frame=lst[0][0])
    act = obj.animation_data.action
    for (dp, i), lst in data.items():
        fc = act.fcurve_ensure_for_datablock(obj, dp, index=i)
        new = np.array(lst, np.float64)
        kp = fc.keyframe_points
        m = len(kp)
        if m:
            co = np.zeros(2 * m, np.float32)
            kp.foreach_get("co", co)
            co = co.reshape(-1, 2).astype(np.float64)
            keep = ~np.isin(np.round(co[:, 0]), np.round(new[:, 0]))
            allk = np.concatenate([co[keep], new])
        else:
            allk = new
        allk = allk[np.argsort(allk[:, 0], kind="stable")]
        kp.clear()
        kp.add(len(allk))
        kp.foreach_set("co", allk.astype(np.float32).ravel())
        fc.update()
