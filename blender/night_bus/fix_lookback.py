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

# part 7 only: move the wet jacket up onto the luggage rail (it was hidden behind the seat backs) + a faint light on it
if PART == 7:
    from mathutils import Vector, Matrix
    src = open(os.path.join(HERE, "bus_set.py")).read()
    ns = {}
    exec("\n".join(l for l in src.splitlines() if l.startswith(("BW", "ROWS", "JACKET", "SLEEVE"))), ns)
    for name, (c, sz) in (("Wet jacket", ns["JACKET"]), ("Wet jacket sleeve", ns["SLEEVE"])):
        o = bpy.data.objects[name]
        mw = o.matrix_world.copy()
        pts = [mw @ v.co for v in o.data.vertices]
        lo = Vector([min(p[i] for p in pts) for i in range(3)])
        hi = Vector([max(p[i] for p in pts) for i in range(3)])
        c, sz = Vector(c), Vector(sz)
        for v, p in zip(o.data.vertices, pts):
            v.co = Vector([c[i] - sz[i] / 2 + (p[i] - lo[i]) / max(1e-6, hi[i] - lo[i]) * sz[i] for i in range(3)])
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
        print("MOVED", name)
    jl = bpy.data.objects.new("Jacket light", bpy.data.lights.new("Jacket light", "POINT"))
    sc.collection.objects.link(jl)
    J = ns["JACKET"][0]
    jl.location = (J[0] - 0.3, J[1] - 0.9, 1.75)
    jl.data.color, jl.data.shadow_soft_size = (0.7, 0.8, 1.0), 0.3
    for t_, e_ in ((0.0, 0.0), (104.0, 0.0), (105.5, 30.0)):
        jl.data.energy = e_
        jl.data.keyframe_insert("energy", frame=fr(t_))
    bpy.ops.wm.save_mainfile()
    print("JACKET FIXED")
