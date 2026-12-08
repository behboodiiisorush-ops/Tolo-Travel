"""Smooth the one-frame pitch pops of the POV camera in sf2.blend (where a look-down window ends, the eye-level clamp
snapped the view up in one frame). Each step is spread over 24 frames by tilting the camera about its own X axis.
    ../../cast/bpy.sh cam_fix_f2.py        (saves sf2.blend; then re-render FIX_RANGES)"""
import bpy, math, os
from mathutils import Matrix, Quaternion, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
POPS = [1696, 3138, 3215, 3613]
HALF = 12
FIX_RANGES = [(p - HALF, p + HALF) for p in POPS]


def chans(cam):
    act = cam.animation_data.action
    fcs = {}
    if hasattr(act, "fcurves") and len(act.fcurves):
        it = act.fcurves
    else:
        it = [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in it:
        if fc.data_path == "rotation_quaternion":
            fcs[fc.array_index] = fc
    return fcs


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "sf2.blend"), load_ui=False)
    cam = bpy.data.objects["Cam POV"]
    fcs = chans(cam)
    q = lambda f: Quaternion([fcs[i].evaluate(f) for i in range(4)])
    pitch = lambda qq: math.asin(max(-1.0, min(1.0, (qq @ Vector((0, 0, -1))).z)))
    new = {}
    for p in POPS:
        dlt = pitch(q(p)) - pitch(q(p - 1))
        print("pop", p, round(math.degrees(dlt), 1))
        for f in range(p - HALF, p + HALF + 1):
            u = (f - (p - HALF)) / (2 * HALF)
            w = u * u * (3 - 2 * u)
            c = dlt * w if f < p else -dlt * (1 - w)
            new[f] = q(f) @ Quaternion(Vector((1, 0, 0)), c)
    for f, qq in new.items():
        for i in range(4):
            fc = fcs[i]
            for kp in fc.keyframe_points:
                if int(round(kp.co[0])) == f:
                    kp.co[1] = qq[i]
                    kp.handle_left[1] = kp.handle_right[1] = qq[i]
    prev, worst = None, 0
    for f in range(1, bpy.context.scene.frame_end + 1):
        pp = math.degrees(pitch(q(f)))
        if prev is not None and any(abs(f - p) <= HALF + 1 for p in POPS):
            worst = max(worst, abs(pp - prev))
        prev = pp
    print("worst step in fixed windows (deg):", round(worst, 1))
    bpy.ops.wm.save_mainfile()


if __name__ == "__main__":
    main()
