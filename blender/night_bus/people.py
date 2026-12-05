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


def spawn(key, name=None):
    ch = K.build(key, name=name)
    extra = [o for o in (getattr(ch, "hair", None) or []) if o is not None]
    ch.objects += [o for o in extra if o not in ch.objects]
    if K.SHEET[key].get("glasses"):
        pb = ch.rig.pose.bones["head"]              # attach in the true rest pose (the head is pose-scaled)
        keep = tuple(pb.scale)
        pb.scale = (1, 1, 1)
        bpy.context.view_layer.update()
        add_glasses(ch)
        pb.scale = keep
        bpy.context.view_layer.update()
    return ch
