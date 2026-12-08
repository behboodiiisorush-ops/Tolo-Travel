"""The «اتوبوس شب» cast as charsys characters (blender/charsys/character.py: MPFB body, stylized head,
modelled hair and brows, cartoon eyes) — the user's sheet: hero (= «من»), glasses (= آرین), red, teacher,
plus passengers in other colours.   import people; ch = people.spawn("glasses", name="Arian")
"""
import os, sys, math
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "charsys"))
import character as K
import mpfb_tools as M
import props as P

SKIN = K.SHEET["hero"]["skin"]
SW, TR, SN = "mindfront_knitted_sweater_01", "mindfront_male_trousers_1", "culturalibre_sneakers"
BLACK = (0.03, 0.026, 0.03)


def _add(key, fa, sweater, trousers, hair=("wavy", BLACK), skin=SKIN, glasses=False, shoes=(0.93, 0.93, 0.93), **kw):
    d = dict(K.SHEET["hero"])
    d.update(fa=fa, skin=skin, hair=hair, glasses=glasses, clothes={SW: sweater, TR: trousers, SN: shoes})
    d.update(kw)
    K.SHEET[key] = d


_add("glasses", "آرین", (0.13, 0.15, 0.4), (0.45, 0.45, 0.5), glasses=True, height=0.5)
_add("red", "کیان", (0.7, 0.1, 0.14), (0.06, 0.06, 0.07), hair=("wavy", (0.14, 0.08, 0.06)), height=0.52)
_add("teacher", "آقای کاظمی", (0.5, 0.33, 0.2), (0.5, 0.44, 0.34), hair=("quiff", (0.5, 0.5, 0.52)), glasses=True,
     age=0.75, height=0.62, shoes=(0.3, 0.17, 0.1))
PAX_COL = [(0.85, 0.3, 0.12), (0.15, 0.55, 0.25), (0.9, 0.75, 0.15), (0.55, 0.2, 0.55), (0.95, 0.95, 0.95),
           (0.2, 0.6, 0.65)]
PAX_HAIR = [("quiff", BLACK), ("wavy", (0.3, 0.16, 0.08)), ("quiff", (0.5, 0.36, 0.2)), ("wavy", BLACK),
            ("quiff", (0.14, 0.08, 0.06)), ("wavy", (0.4, 0.4, 0.42))]
for i in range(6):
    _add(f"pax{i}", f"مسافر {i}", PAX_COL[i], (0.12, 0.13, 0.2), hair=PAX_HAIR[i])
# full film: Mahsa (shoulder-length hair, no hijab), the driver, the "police" (dark uniform + cap)
_add("mahsa", "مهسا", (0.55, 0.72, 0.92), (0.16, 0.16, 0.22), hair=("wavy", (0.05, 0.025, 0.015)), gender=0.0,
     height=0.45, weight=0.35, muscle=0.3, age=0.4, long_hair=True)
_add("driver", "راننده", (0.34, 0.4, 0.46), (0.14, 0.14, 0.16), hair=("quiff", (0.42, 0.42, 0.44)), age=0.72,
     height=0.55, weight=0.6, shoes=(0.12, 0.1, 0.09))
_add("officer", "مأمور", (0.05, 0.06, 0.1), (0.05, 0.06, 0.1), hair=("quiff", BLACK), age=0.5, height=0.62,
     weight=0.55, muscle=0.6, shoes=(0.03, 0.03, 0.03), cap=True)
# «آرم‌بند سفید»: Lena (Arian's younger sister, long dark hair, no hijab) and the soldier at the shelter door
# (olive uniform and a plain helmet: no badge, emblem or flag)
_add("lena", "لنا", (0.98, 0.78, 0.25), (0.2, 0.25, 0.42), hair=("wavy", (0.12, 0.06, 0.03)), gender=0.0,
     height=0.36, weight=0.3, muscle=0.25, age=0.3, long_hair=True, shoes=(0.95, 0.4, 0.45))
_add("soldier", "سرباز", (0.27, 0.3, 0.18), (0.24, 0.26, 0.16), hair=("quiff", BLACK), age=0.48, height=0.64,
     weight=0.6, muscle=0.7, shoes=(0.08, 0.07, 0.05), helmet=True)


# «آخرین صندلی»: Mom (the cast's مامان: shoulder-length dark hair, no hijab, a warm cardigan)
_add("mom", "مامان", (0.55, 0.32, 0.36), (0.18, 0.16, 0.2), hair=("wavy", (0.1, 0.05, 0.03)), gender=0.0,
     height=0.48, weight=0.5, muscle=0.3, age=0.68, long_hair=True, shoes=(0.25, 0.15, 0.12))


def add_glasses(ch):
    """Round black glasses: two rings, bridge and arms, bound to the head bone."""
    F = K.Head(ch)
    m = bpy.data.materials.new(ch.name + " glasses")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.01, 0.01, 0.012, 1)
    b.inputs["Roughness"].default_value = 0.3
    r = F.eye_r * 1.55
    y = F.eye_y - 0.012
    parts = []
    for s in (1, -1):
        c = Vector((s * F.eye_x, y, F.eye_z))
        bpy.ops.mesh.primitive_torus_add(location=c, rotation=(math.radians(90), 0, 0), major_radius=r,
                                         minor_radius=r * 0.11, major_segments=40, minor_segments=10)
        o = bpy.context.object
        o.name = ch.name + " glasses ring"
        o.data.materials.append(m)
        bpy.ops.object.shade_smooth()
        parts.append(o)
        parts.append(P.cyl(c + Vector((s * r, 0, 0.004)), Vector((s * (F.eye_x + r + 0.02), y + 0.085, F.eye_z + 0.008)),
                           r * 0.09, m, ch.name + " glasses arm", verts=8))
    parts.append(P.cyl(Vector((-(F.eye_x - r), y, F.eye_z + 0.005)), Vector((F.eye_x - r, y, F.eye_z + 0.005)), r * 0.09, m,
                       ch.name + " glasses bridge", verts=8))
    for o in parts:
        M.attach(o, ch.rig, "head")
    ch.objects += parts
    return parts


def _head_parts(ch, d):
    """Extra head pieces built in the rest pose: long hair (a soft shell behind the head down to the shoulders)
    and a police cap."""
    F = K.Head(ch)
    out = []
    if d.get("long_hair"):
        m = bpy.data.materials.get(ch.name + " hair")
        r = (F.back - F.front) / 2
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, location=(0, F.yc + r * 0.3, F.eye_z - F.H * 0.55))
        o = bpy.context.object
        o.name = ch.name + " long hair"
        o.scale = (F.eye_x * 2.15, r * 0.72, F.H * 1.25)
        bpy.ops.object.transform_apply(scale=True)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(o.data)
        cut = [v for v in bm.verts if v.co.y < -r * 0.1]                              # back half only: falls behind the face
        bmesh.ops.delete(bm, geom=cut, context="VERTS")
        bm.to_mesh(o.data)
        bm.free()
        if m:
            o.data.materials.append(m)
        o.modifiers.new("thick", "SOLIDIFY").thickness = 0.008
        bpy.ops.object.shade_smooth()
        out.append(o)
    if d.get("cap"):
        cm = P.mat(ch.name + " cap", (0.03, 0.04, 0.08), 0.6)
        z = F.top - F.H * 0.12
        out.append(P.cyl(Vector((0, F.yc, z)), Vector((0, F.yc, F.top + 0.035)), F.eye_x * 2.45, cm, ch.name + " cap", verts=32))
        b = P.box((0, F.front + 0.035, z + 0.005), (F.eye_x * 3.6, 0.07, 0.008), cm, ch.name + " cap brim", bevel=0.003)
        out.append(b)
    if d.get("helmet"):
        hm = P.mat(ch.name + " helmet", (0.2, 0.23, 0.13), 0.55)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16,
                                             location=(0, F.yc, F.top - F.H * 0.28))
        o = bpy.context.object
        o.name = ch.name + " helmet"
        o.scale = (F.eye_x * 2.55, (F.back - F.front) * 0.62, F.H * 0.62)
        bpy.ops.object.transform_apply(scale=True)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.002], context="VERTS")   # dome only
        bm.to_mesh(o.data)
        bm.free()
        o.data.materials.append(hm)
        o.modifiers.new("thick", "SOLIDIFY").thickness = 0.01
        bpy.ops.object.shade_smooth()
        out.append(o)
    for o in out:
        M.attach(o, ch.rig, "head")
    ch.objects += out
    return out


def spawn(key, name=None):
    ch = K.build(key, name=name)
    extra = [o for o in (getattr(ch, "hair", None) or []) if o is not None]
    ch.objects += [o for o in extra if o not in ch.objects]
    d = K.SHEET[key]
    if d.get("glasses") or d.get("long_hair") or d.get("cap") or d.get("helmet"):
        pb = ch.rig.pose.bones["head"]              # attach in the true rest pose (the head is pose-scaled)
        keep = tuple(pb.scale)
        pb.scale = (1, 1, 1)
        bpy.context.view_layer.update()
        if d.get("glasses"):
            add_glasses(ch)
        _head_parts(ch, d)
        pb.scale = keep
        bpy.context.view_layer.update()
    return ch
