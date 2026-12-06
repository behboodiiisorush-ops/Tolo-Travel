"""Oxygen masks (the user, 2026-12-06: «افتادن اکسیژن ... باید زد ماسک، اینا همه باشن»), patched into sf.blend:
* when the dive starts every overhead panel pops and two yellow masks fall on their tubes, bounce and swing with the plane;
* the seated passengers put a mask on (one after another), Daniel and Sara after their last lines, and finally my own
  mask comes up in front of my face (POV) before «حالت اضطراری».
Idempotent: everything it makes lives in the collection «Masks» and is rebuilt on each run.
    ../../cast/bpy.sh patch_masks_f.py"""
import math, os, random, sys
import bpy
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import beats as B  # noqa: E402
from lines_f import END, FPS, E  # noqa: E402

BLEND = os.path.join(HERE, "sf.blend")
T_DROP = E("29_captain_empty") + 0.9           # right after the captain: the camera is free to see it
T_PAIR = E("32_arian_map") + 0.3                  # Daniel and Sara, after the last talk
T_ME = B.T_BRACE - 1.2
NO_MASK = ("arian", "bardia", "kaveh", "attendant", "captain")


def fr(t):
    return int(round(t * FPS)) + 1


def mat(name, col, rough=0.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    return m


def cup(name, coll, m_cup, m_band):
    """a mask: a soft cone cup (opening along -Z), with a thin band; origin at the rim centre."""
    me = bpy.data.meshes.new(name)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=20, radius1=0.055, radius2=0.025, depth=0.06,
                          matrix=Matrix.Translation((0, 0, 0.03)))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(m_cup)
    sol = o.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.004
    coll.objects.link(o)
    return o


def tube(name, coll, m, length):
    me = bpy.data.meshes.new(name)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.004, radius2=0.004, depth=length,
                          matrix=Matrix.Translation((0, 0, -length / 2)))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(m)
    coll.objects.link(o)
    return o


def key_hide(o, t_show, t_hide=None):
    for f, h in ((1, True), (fr(t_show), False)) + (((fr(t_hide), True),) if t_hide else ()):
        o.hide_render = h
        o.hide_viewport = h
        o.keyframe_insert("hide_render", frame=f)
        o.keyframe_insert("hide_viewport", frame=f)


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    old = bpy.data.collections.get("Masks")
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new("Masks")
    sc.collection.children.link(coll)
    m_cup = mat("Mask yellow", (0.98, 0.78, 0.08), 0.45)
    m_band = mat("Mask band", (0.92, 0.92, 0.9), 0.6)
    m_tube = mat("Mask tube", (0.85, 0.88, 0.9), 0.3)
    rnd = random.Random(42)
    end_f = fr(END)
    # 1) the drop from every overhead panel
    n = 0
    for psu in [o for o in sc.objects if o.name.startswith("PSU")]:
        c = psu.matrix_world @ (sum((Vector(v) for v in psu.bound_box), Vector()) / 8)
        for dx in (-0.07, 0.07):
            L = rnd.uniform(0.42, 0.55)
            piv = bpy.data.objects.new("Mask pivot", None)
            coll.objects.link(piv)
            piv.location = (c.x + dx, c.y + rnd.uniform(-0.04, 0.04), c.z - 0.03)
            tb = tube("Mask tube", coll, m_tube, L)
            tb.parent = piv
            mk = cup("Mask", coll, m_cup, m_band)
            mk.parent = piv
            mk.location = (0, 0, -L)
            mk.rotation_euler = (math.radians(rnd.uniform(-20, 20)), 0, 0)
            t0 = T_DROP + rnd.uniform(0.0, 0.25)
            key_hide(tb, t0)
            key_hide(mk, t0)
            ph, amp0 = rnd.uniform(0, 6.3), rnd.uniform(14, 24)
            for f in range(fr(t0) - 1, end_f + 1, 2):
                u = (f - 1) / FPS - t0
                if u < 0:
                    s = 0.02
                elif u < 0.18:
                    s = 1.12 * (u / 0.18) ** 2
                else:
                    s = 1.0 + 0.12 * math.exp(-(u - 0.18) / 0.12) * math.cos((u - 0.18) * 30)
                piv.scale = (1, 1, max(0.02, s))
                a = amp0 * math.exp(-max(0, u) / 1.6) + 6.0     # swing; keeps moving with the shaking plane
                piv.rotation_euler = (math.radians(a * math.sin(ph + u * 4.4)), math.radians(0.6 * a * math.sin(ph * 1.7 + u * 3.1)), 0)
                piv.keyframe_insert("scale", frame=f)
                piv.keyframe_insert("rotation_euler", frame=f)
            n += 1
    # 2) masks on the seated people's faces
    worn = 0
    for rig in [o for o in sc.objects if o.type == "ARMATURE" and o.name.endswith("_rig")]:
        who = rig.name[:-4]
        if who.lower() in NO_MASK or f"{who} mouth" not in bpy.data.objects:
            continue
        t_on = T_PAIR + rnd.uniform(0, 0.6) if who.lower() in ("daniel", "sara") else T_DROP + rnd.uniform(1.0, 3.5)
        sc.frame_set(fr(t_on))
        hb = rig.pose.bones["head"]
        hm = rig.matrix_world @ hb.matrix
        if hm.translation.z > 1.4:                     # standing: no mask
            continue
        mouth = bpy.data.objects[f"{who} mouth"]
        mc = mouth.matrix_world @ (sum((Vector(v) for v in mouth.bound_box), Vector()) / 8)
        el = bpy.data.objects[f"{who} eye l"].matrix_world.translation
        er = bpy.data.objects[f"{who} eye r"].matrix_world.translation
        mid = (el + er) / 2
        fwd = (mid - hm.translation)
        fwd.z = 0
        fwd.normalize()
        mk = cup(f"{who} mask", coll, m_cup, m_band)
        want = Matrix.Translation(mc + fwd * 0.035 + Vector((0, 0, 0.01))) @ (-fwd).to_track_quat("Z", "Y").to_matrix().to_4x4()
        mk.parent = rig
        mk.parent_type = "BONE"
        mk.parent_bone = "head"
        pw = rig.matrix_world @ hb.matrix @ Matrix.Translation((0, hb.bone.length, 0))
        mk.matrix_parent_inverse = pw.inverted()
        mk.matrix_basis = want
        mk.scale = (1.25, 1.25, 1.25)                   # big cartoon faces
        key_hide(mk, t_on)
        worn += 1
    # 3) my own mask, right in front of the camera
    cam = sc.camera
    mk = cup("My mask", coll, m_cup, m_band)
    mk.parent = cam
    for f, z, y in ((fr(T_ME) - 6, -0.16, -0.16), (fr(T_ME), -0.075, -0.075), (fr(T_ME) + 4, -0.07, -0.07)):
        mk.location = (0.0, y, z)
        mk.rotation_euler = (math.radians(-35), 0, 0)
        mk.keyframe_insert("location", frame=f)
        mk.keyframe_insert("rotation_euler", frame=f)
    key_hide(mk, T_ME - 0.25)
    bpy.ops.wm.save_mainfile(filepath=BLEND)
    print("MASKS_PATCHED", n, "dropping;", worn, "worn; mine at", round(T_ME, 1))


main()
