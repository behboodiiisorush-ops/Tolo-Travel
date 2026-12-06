"""Patch an already-built parts/part6.blend: hide my own body while I look back (84-88 s), same as film.py now does.
    ../cast/bpy.sh fix_lookback.py      then delete frames 2017-2119 and re-run chain_full.sh 6
"""
import bpy, os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys
PART = int(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else 6
A, B = {6: (84.05, 88.3), 7: (105.75, 110.45)}[PART]
path = os.path.join(HERE, "parts", f"part{PART}.blend")
bpy.ops.wm.open_mainfile(filepath=path)
sc = bpy.context.scene
fps = sc.render.fps / sc.render.fps_base
fr = lambda t: int(round(t * fps)) + 1
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.get("nb_who") == "me")
objs = [o for o in bpy.data.objects if o.parent == rig or (o.parent and o.parent.parent == rig)]
n = 0
for o in objs:
    if o.type not in ("MESH", "CURVE"):
        continue
    sc.frame_set(fr((A + B) / 2))
    if o.hide_render:           # head parts are always hidden
        continue
    for t_, h_ in ((0.0, False), (A, True), (B, False)):
        o.hide_render = h_
        o.keyframe_insert("hide_render", frame=max(1, fr(t_)))
    n += 1
    print("HIDE", o.name)
bpy.ops.wm.save_mainfile()
print("FIXED", n, "objects in", path, "frames", fr(A), "to", fr(B) - 1)
