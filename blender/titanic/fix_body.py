"""Patch a built parts/partN.blend: hide my own body (Arian's) on the frames where my eyes look back over my shoulder
or straight down into my collar (the head is masked, so the inside of the sweater showed).
    ../cast/bpy.sh fix_body.py -- 3 [--apply]     prints the bad frames; --apply keys hide_render and saves
"""
import bpy, os, sys, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[sys.argv.index("--") + 1:]
PART, APPLY = int(a[0]), "--apply" in a
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "parts", f"part{PART}.blend"))
sc = bpy.context.scene
cam = sc.camera
body = next(o for o in bpy.data.objects if o.type == "MESH" and any(m.name == "Hide my head" for m in o.modifiers))
rig = body.parent
mine = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and (o.parent == rig or (o.parent and o.parent.parent == rig))]
neck = rig.pose.bones["neck_01"] if "neck_01" in rig.pose.bones else rig.pose.bones["spine_03"]
bad = []
for f in range(sc.frame_start, sc.frame_end + 1):
    if (f - 1) % 2:
        continue
    sc.frame_set(f)
    d = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
    bf = rig.matrix_world.to_3x3() @ Vector((0, -1, 0))
    bf.z = 0
    bf.normalize()
    h = Vector((d.x, d.y, 0))
    yaw = math.degrees(h.angle(bf)) if h.length > 1e-3 else 0.0
    # where my collar is seen from: neck point in camera space
    npt = rig.matrix_world @ neck.head
    v = npt - cam.matrix_world.translation
    ang = math.degrees(v.angle(d)) if v.length > 1e-4 else 0
    pitch = math.degrees(math.asin(max(-1, min(1, d.z))))
    hit = yaw > 95 or ang < 40
    print(f"F {f} t={(f-1)/24:.2f} yaw={yaw:.0f} pitch={pitch:.0f} neckang={ang:.0f} {'BAD' if hit else ''}", flush=True)
    if hit:
        bad.append(f)
print("BAD", bad, flush=True)
if APPLY and bad:
    # runs of bad frames, padded one rendered frame each side
    runs, s = [], None
    for f in bad:
        if s is None or f != prev + 2:
            if s is not None:
                runs.append((s, prev))
            s = f
        prev = f
    runs.append((s, prev))
    for o in mine:
        if o.hide_render:
            continue
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=sc.frame_start)
        for a_, b_ in runs:
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=max(sc.frame_start, a_ - 2))
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=b_ + 3)
    bpy.ops.wm.save_mainfile()
    with open(os.path.join(HERE, "parts", f"part{PART}_bad.txt"), "w") as fh:
        fh.write(" ".join(str(f) for f in range(min(bad) - 2, max(bad) + 3) if any(a_ - 2 <= f <= b_ + 2 for a_, b_ in runs)))
    print("RUNS", runs, flush=True)
