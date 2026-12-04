"""The user's character sheet (5 soft 3D cartoon people) as studio characters (blender/studio/characters.py:
MakeHuman body + hand-built cartoon head with a face rig):
    hero   boy, black wavy hair, blue sweater with a navy collar, navy trousers, white sneakers   (= «من»)
    glasses  boy, black hair, round black glasses, navy sweater, grey trousers, white sneakers     (= آرین)
    red    boy, dark brown hair, red sweater, black trousers, white sneakers
    teacher  man ~55, grey hair, black round glasses, brown sweater, khaki trousers, brown shoes
    (the zombie of the sheet = any of them with zombie=1)
    import people; ch = people.spawn("glasses")
"""
import bpy, math
from mathutils import Vector
import characters as C
import props as P

SKIN = (0.93, 0.74, 0.62)
SW = "mindfront_knitted_sweater_01"
C.SHEET.update({
    "hero": dict(fa="من", desc="boy, black wavy hair, blue sweater, navy trousers, white sneakers",
                 gender=1.0, age=0.42, height=0.6, weight=0.42, skin=SKIN, hair=("messy", (0.05, 0.045, 0.05)),
                 clothes={SW: (0.23, 0.42, 0.85), "mindfront_male_trousers_1": (0.1, 0.13, 0.27),
                          "culturalibre_sneakers": (0.93, 0.93, 0.93)}),
    "glasses": dict(fa="آرین", desc="boy, black hair, round black glasses, navy sweater, grey trousers, white sneakers",
                    gender=1.0, age=0.4, height=0.5, weight=0.4, skin=SKIN, hair=("messy", (0.05, 0.045, 0.05)),
                    glasses=True,
                    clothes={SW: (0.13, 0.15, 0.4), "mindfront_male_trousers_1": (0.45, 0.45, 0.5),
                             "culturalibre_sneakers": (0.93, 0.93, 0.93)}),
    "red": dict(fa="کیان", desc="boy, dark brown hair, red sweater, black trousers, white sneakers",
                gender=1.0, age=0.4, height=0.52, weight=0.4, skin=SKIN, hair=("messy", (0.16, 0.09, 0.07)),
                clothes={SW: (0.7, 0.1, 0.14), "mindfront_male_trousers_1": (0.06, 0.06, 0.07),
                         "culturalibre_sneakers": (0.93, 0.93, 0.93)}),
    "teacher": dict(fa="آقای کاظمی", desc="man ~55, grey hair, round black glasses, brown sweater, khaki trousers",
                    gender=1.0, age=0.75, height=0.62, weight=0.48, skin=(0.9, 0.72, 0.6), hair=("short", (0.5, 0.5, 0.52)),
                    glasses=True,
                    clothes={SW: (0.5, 0.33, 0.2), "mindfront_male_trousers_1": (0.5, 0.44, 0.34),
                             "shoes03": (0.3, 0.17, 0.1)}),
})


def add_glasses(ch):
    """Round black glasses on the studio head (two rings + bridge + arms), bound to the head bone."""
    rig = ch.rig
    R = 0.13
    hc = rig.matrix_world @ rig.data.bones["head"].head_local + Vector((0, -0.005, 0.1))
    m = C._mat(f"{ch.name} glasses", (0.02, 0.02, 0.025), 0.3)
    re = R * 0.24
    parts = []
    for s in (1, -1):
        ec = hc + Vector((s * R * 0.38, -R * 0.72 - re * 0.75, R * 0.02))
        bpy.ops.mesh.primitive_torus_add(location=ec, rotation=(math.radians(90), 0, 0), major_radius=re * 1.25,
                                         minor_radius=re * 0.16, major_segments=32, minor_segments=8)
        o = bpy.context.object
        o.name = f"{ch.name} glasses ring"
        o.data.materials.append(m)
        bpy.ops.object.shade_smooth()
        parts.append(o)
        parts.append(P.cyl(ec + Vector((s * re * 1.25, 0, 0)), hc + Vector((s * R * 0.9, 0.0, R * 0.05)), re * 0.12, m,
                           f"{ch.name} glasses arm", verts=8))
    y = -R * 0.72 - re * 0.75
    parts.append(P.cyl(hc + Vector((-R * 0.38 + re * 1.2, y, R * 0.05)), hc + Vector((R * 0.38 - re * 1.2, y, R * 0.05)),
                       re * 0.12, m, f"{ch.name} glasses bridge", verts=8))
    for o in parts:
        C._bind(o, rig, "head")
    ch.objects += parts
    return parts


def spawn(key, name=None, zombie=0.0):
    ch = C.spawn(key, zombie=zombie, name=name)
    if C.SHEET[key].get("glasses"):
        add_glasses(ch)
    return ch
