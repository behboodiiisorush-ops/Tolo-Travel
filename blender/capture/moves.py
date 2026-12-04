"""Saved moves of «سروش» (the user's look-alike, me3d.py) — reuse them in any film.

    import me3d, moves
    ch = me3d.spawn()
    speed = moves.treadmill_walk(ch, start=1, length=192, deck=0.2)    # walking on a treadmill (in place)
    clip = moves.video_walk()                                           # the walk tracked from his video IMG_3974

treadmill_walk: Mixamo walking_3 looped in place on the rig, feet grounded on a deck of height `deck`;
returns the speed (m/s) the planted foot moves back = the belt speed to animate.
moves.blend keeps both as actions (fake user): "soroush_treadmill_walk" (one 1 s cycle on the Soroush rig)
and "capture_IMG3974_walk" (source armature from the phone video, Mixamo bone names -> mocap.apply)."""
import os
import bpy
import mocap

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24


def _shoe_min(ch, f):
    sc = bpy.context.scene
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    z = 9.0
    for o in ch.parts.get("by_asset", {}).get("punkduck_comfortable_sneakers", []):
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        z = min(z, min((o.matrix_world @ v.co).z for v in me.vertices))
        ev.to_mesh_clear()
    return z


def _shift_z(rig, dz):
    rig.location.z += dz
    act = rig.animation_data.action if rig.animation_data else None
    curves = list(getattr(act, "fcurves", []) or [])
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    curves += list(bag.fcurves)
    except Exception:
        pass
    for fc in curves:
        if fc.data_path == "location" and fc.array_index == 2:
            for kp in fc.keyframe_points:
                kp.co.y += dz
                kp.handle_left.y += dz
                kp.handle_right.y += dz


def treadmill_walk(ch, start=1, length=192, facing=180.0, offset=(0.0, 0.15), deck=0.2):
    clip = mocap.load(os.path.join(HERE, "..", "mocap", "walking_3.fbx"))
    mocap.apply(ch, clip, start=start, length=length, loop=True, in_place=True, facing=facing,
                offset=(offset[0], offset[1], deck))
    low = min(_shoe_min(ch, f) for f in range(start, start + min(length, 30), 2))
    _shift_z(ch.rig, deck - low + 0.004)
    sc = bpy.context.scene
    rig = ch.rig
    samp = []
    for f in range(start, start + min(length, 50)):
        sc.frame_set(f)
        samp.append({b: (rig.matrix_world @ rig.pose.bones[b].head).copy() for b in ("ball_l", "ball_r")})
    v = []
    for b in ("ball_l", "ball_r"):
        zmin = min(x[b].z for x in samp)
        for i in range(1, len(samp)):
            if samp[i][b].z < zmin + 0.015 and samp[i - 1][b].z < zmin + 0.015:
                v.append((samp[i][b].y - samp[i - 1][b].y) * FPS)
    v.sort()
    return abs(v[len(v) // 2]) if v else 1.3


def video_walk(loop=True):
    import landmarks
    return landmarks.load(os.path.join(HERE, "raw", "pose.json"), 8.93, 10.93, loop=loop, name="CaptureIMG3974")
