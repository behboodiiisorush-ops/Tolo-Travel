"""The «همزاد» people as library characters: the puppet cast restyled after the user's reference pictures (12 Dec 2026).
Same settings as scene.py (keep the two in step): me = boy, messy black hair, orange hoodie over a peach tee;
mom = a little older, dark-brown low bun, magenta sweater, blue cargo pants; hz = Mom's double (grey skin, black nails).
    build("me") / build("mom") / build("hz")  -> the finished puppet (rest pose)"""
import os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in ("puppets", "cast", "studio"):
    if os.path.join(B, p) not in sys.path:
        sys.path.insert(0, os.path.join(B, p))
import puppets as PP   # noqa: E402


def setup():
    PP.CAST["me"].update(age=0.42, weight=0.42, skin=(0.9, 0.7, 0.54), hair=("fluffy", (0.035, 0.03, 0.03)),
                         clothes={"elvs_crude_t-shirt_male": (0.98, 0.62, 0.48), "elvs_hooded_sweat_jacket1": (0.9, 0.45, 0.05),
                                  "cortu_cargo_pants": (0.07, 0.065, 0.07), "culturalibre_sneakers": (0.96, 0.95, 0.93)})
    PP.CAST["mom"].update(age=0.78, weight=0.52, skin=(0.9, 0.7, 0.56), hair=("lowbun", (0.2, 0.13, 0.09)),
                          clothes={"janexx_old_female_sweater": (0.86, 0.08, 0.36), "cortu_cargo_pants": (0.38, 0.5, 0.68),
                                   "culturalibre_sneakers": (0.96, 0.95, 0.93)})
    PP.HEAD = 1.12
    PP.C.HAIR["fluffy"] = dict(cap=(0.55, 0.0, -0.45, 1.08), tufts=[
        (0.25, -0.58, 0.86, 0.28), (-0.3, -0.56, 0.88, 0.28), (0.0, -0.62, 0.84, 0.26), (0.6, -0.3, 0.72, 0.34),
        (-0.6, -0.3, 0.74, 0.34), (0.2, 0.15, 1.02, 0.45), (-0.3, 0.1, 1.0, 0.45), (0.62, 0.3, 0.55, 0.36),
        (-0.62, 0.35, 0.5, 0.36), (0.0, -0.3, 1.04, 0.42), (0.45, -0.45, 0.98, 0.26), (-0.15, -0.45, 1.06, 0.3)])
    PP.C.HAIR["lowbun"] = dict(cap=(0.62, -0.1, -0.55, 1.05), tufts=[
        (0.0, 0.92, -0.22, 0.5), (0.0, 0.8, 0.08, 0.32), (0.8, -0.3, -0.12, 0.14), (-0.8, -0.3, -0.12, 0.14)])


def _part(ch, key):
    return [o for o in ch.objects if o.type == "MESH" and key in o.name.lower()]


def _centre(objs):
    vs = objs[0].data.vertices
    return sum((v.co for v in vs), Vector()) / len(vs)


def _shape(objs, s=(1, 1, 1), d=(0, 0, 0), about=None):
    for o in objs:
        vs = o.data.vertices
        if not len(vs):
            continue
        c = about if about is not None else sum((v.co for v in vs), Vector()) / len(vs)
        for v in vs:
            p = v.co - c
            v.co = c + Vector((p.x * s[0], p.y * s[1], p.z * s[2])) + Vector(d)


def retouch(ch, nose, eyes, brow_s, brow_d, mouth):
    _shape(_part(ch, " nose"), nose)
    for side in ("l", "r"):
        ball = _part(ch, f" eye {side}")
        if not ball:
            continue
        _shape(ball + _part(ch, f" pupil {side}") + _part(ch, f" glint {side}") + _part(ch, f" lid {side}"),
               (eyes,) * 3, about=_centre(ball))
        _shape(_part(ch, f" brow {side}"), brow_s, brow_d)
    _shape(_part(ch, " mouth"), mouth)
    for side in ("l", "r"):          # almond eyes, smaller iris
        ball = _part(ch, f" eye {side}")
        if ball:
            _shape(ball + _part(ch, f" lid {side}"), (1.0, 1.0, 0.72), about=_centre(ball))
            _shape(_part(ch, f" pupil {side}"), (0.78, 1.0, 0.7))


def build(key):
    setup()
    base = "me" if key == "me" else "mom"
    ch = PP.spawn(base, name="Hz") if key == "hz" else PP.spawn(base)
    if key == "me":
        retouch(ch, nose=(0.9, 1.1, 1.05), eyes=0.8, brow_s=(1.15, 1.2, 1.9), brow_d=(0, 0, -0.006), mouth=(0.85, 1, 1))
    else:
        retouch(ch, nose=(0.8, 0.9, 0.9), eyes=0.8, brow_s=(1.0, 1.0, 0.5), brow_d=(0, 0, 0.002), mouth=(0.8, 1, 1))
    PP.finish(ch, smile={"me": 0.0, "mom": 0.1, "hz": 0.45}[key])
    iris = PP.toon_mat("iris " + base, (0.16, 0.08, 0.04) if base == "me" else (0.14, 0.08, 0.05), 0.15)
    for o in _part(ch, " pupil"):
        for slot in o.material_slots:
            if slot.material and not slot.material.name.startswith("Hull"):
                slot.material = iris
    if key == "hz":
        import bpy
        grey = PP.toon_mat("Hz deadskin", (0.55, 0.58, 0.56), 0.2)
        for slot in ch.body.material_slots:
            if slot.material and not slot.material.name.startswith("Hull"):
                slot.material = grey
        nail = bpy.data.materials.new("nail"); nail.diffuse_color = (0.01, 0.01, 0.01, 1)
        for side in ("l", "r"):
            for k in range(4):
                me_ = bpy.data.meshes.new("nail")
                bpy.ops.mesh.primitive_cube_add(size=1)
                n = bpy.context.active_object; n.name = "Hz nail"
                n.scale = (0.012, 0.05, 0.008); n.data.materials.append(nail)
                n.parent = ch.rig; n.parent_type = "BONE"; n.parent_bone = "hand_" + side
                n.location = ((k - 1.5) * 0.02 * (1 if side == "l" else -1), 0.03, 0.0)
                bpy.data.meshes.remove(me_)
    return ch
