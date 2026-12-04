"""Stylized 3D human characters after the user's reference sheet — production pipeline (Blender Python, headless).

Method (no primitive spheres / cylinders for the body or face):
  base      MakeHuman / MPFB human: real anatomy, clean quad topology, UVs, weights, face shape keys, fingers
  stylize   MakeHuman face / body targets (bigger eyes, round young head, small nose, slim neck) + a larger head
  eyes      separate high-poly eyeballs with iris / pupil texture, lashes, eyebrows (fitted assets)
  hair      a hair-coloured scalp shell + shaped, tapered curve clumps grown from the scalp (HAIR styles)
  clothes   fitted MakeHuman garments (real folds / thickness), recoloured per character
  rig       MPFB game_engine rig (all our mocap / animation tools use it); face shape keys for expressions

    import character
    ch = character.build("hero")          # -> cast.Character (body, rig, parts, hair objects)
"""
import math, random
import bpy
from mathutils import Vector
import cast
import mpfb_tools as M
import props as P

# face / body shape: MakeHuman target name -> weight
STYLE = {
    "l-eye-scale-incr": 1.0, "r-eye-scale-incr": 1.0,
    "l-eye-height2-incr": 0.8, "r-eye-height2-incr": 0.8, "l-eye-height1-incr": 0.5, "r-eye-height1-incr": 0.5,
    "l-eye-height3-incr": 0.5, "r-eye-height3-incr": 0.5,
    "head-round": 0.45, "head-age-decr": 0.7, "head-scale-vert-incr": 0.2, "head-scale-horiz-incr": 0.3,
    "forehead-scale-vert-incr": 0.3,
    "nose-scale-horiz-decr": 0.55, "nose-scale-vert-decr": 0.45, "nose-scale-depth-decr": 0.45, "nose-point-up": 0.3,
    "mouth-scale-horiz-decr": 0.25, "mouth-lowerlip-volume-incr": 0.3, "mouth-upperlip-volume-incr": 0.2,
    "l-cheek-volume-incr": 0.4, "r-cheek-volume-incr": 0.4, "chin-width-decr": 0.3, "chin-height-decr": 0.2,
    "l-ear-scale-incr": 0.3, "r-ear-scale-incr": 0.3,
    "neck-scale-horiz-decr": 0.7, "neck-scale-depth-decr": 0.7,
}
HEAD_SCALE = 1.22          # cartoon proportion: the head (with eyes, hair, brows) is larger than life

SHEET = {
    "hero": dict(fa="من", gender=1.0, age=0.42, height=0.6, weight=0.4, muscle=0.42,
                 skin=(0.96, 0.76, 0.63), hair=("quiff", (0.035, 0.03, 0.035)), brow="eyebrow006",
                 clothes={"mindfront_knitted_sweater_01": (0.23, 0.42, 0.85), "mindfront_male_trousers_1": (0.1, 0.13, 0.27),
                          "culturalibre_sneakers": (0.93, 0.93, 0.93)}),
}


class Face:
    """Reference points of the stylized head in rest pose (the character faces -Y)."""
    def __init__(self, ch):
        self.pts, self.nrm = M.rest_positions(ch.body)
        rig = ch.rig
        h = rig.matrix_world @ rig.data.bones["head"].head_local
        face = [p for p in self.pts if h.z - 0.02 < p.z < h.z + 0.3 and abs(p.x - h.x) < 0.09]
        self.nose = min(face, key=lambda p: p.y)
        self.top = max(p.z for p in face)
        eyes = ch.parts.get("Eyes", [])
        ev = [o.matrix_world @ v.co for o in eyes for v in o.data.vertices]
        self.eye_z = sum(p.z for p in ev) / len(ev)
        self.eye_x = sum(abs(p.x - self.nose.x) for p in ev) / len(ev)
        self.eye_y = min(p.y for p in ev)
        self.H = self.top - self.eye_z                    # eye line -> crown


def _scalp_weight(p, F):
    S = M.smooth
    z, dy = (p.z - F.eye_z) / F.H, p.y - F.nose.y
    front = S(0.56, 0.66, z)                              # hair line on the forehead
    side = S(0.22, 0.34, z) * S(0.045, 0.065, dy)         # temples, above the ears
    back = S(-0.35, -0.2, z) * S(0.135, 0.155, dy)        # down to the nape
    return max(front, side, back)


def _shell(ch, attr, mat, lift, keep=("ARMATURE", "MASK"), thresh=0.5, subdiv=1):
    """A thin layer copied from the body where colour attribute `attr` > thresh (follows the rig and the face)."""
    import bmesh
    body = ch.body
    sh = body.copy()
    sh.data = body.data.copy()
    sh.name = f"{body.name} {attr}"
    for c in body.users_collection:
        c.objects.link(sh)
    at = sh.data.color_attributes[attr]
    vals = [at.data[i].color[0] for i in range(len(sh.data.vertices))]
    bm = bmesh.new()
    bm.from_mesh(sh.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if vals[v.index] < thresh], context="VERTS")
    bm.to_mesh(sh.data)
    bm.free()
    for md in list(sh.modifiers):
        if md.type not in keep:
            sh.modifiers.remove(md)
    d = sh.modifiers.new("lift", "DISPLACE")
    d.strength, d.mid_level = lift, 0.0
    if subdiv:
        sd = sh.modifiers.new("smooth", "SUBSURF")
        sd.levels = sd.render_levels = subdiv
    sh.data.materials.clear()
    sh.data.materials.append(mat)
    for poly in sh.data.polygons:
        poly.material_index = 0
    return sh


def eyebrows(ch, F, mat):
    """Modelled eyebrows: an arched strip of the brow ridge, lifted off the skin (moves with the face shapes)."""
    S = M.smooth

    def fn(p, n):
        dx = abs(p.x - F.nose.x)
        u = (dx - (F.eye_x - 0.024)) / 0.05                 # 0 at the inner end .. 1 at the outer end
        if u < -0.1 or u > 1.1 or p.y > F.eye_y + 0.04:
            return (0, 0, 0)
        zc = F.eye_z + 0.03 + 0.008 * math.sin(max(0.0, min(1.0, u)) * math.pi * 0.75)     # gentle arch
        half = 0.0055 * (1.0 - 0.45 * max(0.0, u))                                          # tapers outwards
        v = S(half + 0.0025, half - 0.001, abs(p.z - zc)) * S(-0.1, 0.02, u) * S(1.1, 0.95, u)
        return (v, v, v)
    M.paint(ch.body, "brows", fn)
    return _shell(ch, "brows", mat, 0.0035, thresh=0.35, subdiv=2)


def _hair_mat(name, rgb):
    m = bpy.data.materials.new(name)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = tuple(rgb) + (1,)
    b.inputs["Roughness"].default_value = 0.55
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.25
    return m


def scalp_cap(ch, F, mat):
    """Hair-coloured shell on the scalp under the clumps (short sides and back are just this shell)."""
    M.paint(ch.body, "hairmask", lambda p, n: (_scalp_weight(p, F),) * 3)
    return _shell(ch, "hairmask", mat, 0.006)


def hair_clumps(ch, style, rgb, seed=3):
    """Shaped hair: tapered curve clumps grown from scalp points along a styled flow."""
    F = Face(ch)
    nose, pts, nrm = F.nose, F.pts, F.nrm
    mat = _hair_mat(ch.name + " hair", rgb)
    cap = scalp_cap(ch, F, mat)
    brows = eyebrows(ch, F, mat)
    R = random.Random(seed)
    roots = [(p, n) for p, n in zip(pts, nrm) if _scalp_weight(p, F) > 0.6]
    cu = bpy.data.curves.new(ch.name + " hair", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.015
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    cu.resolution_u = 8
    top_z = max(p.z for p, _ in roots)
    R.shuffle(roots)
    used = []
    for p, n in roots:
        if any((p - q).length < 0.017 for q in used):
            continue
        used.append(p)
        up = (p.z - F.eye_z) / F.H                                  # 0 at the eye line .. 1 at the crown
        dy = p.y - nose.y
        if style == "quiff" and up > 0.6:                          # long top: rises, sweeps to one side and back
            front = M.smooth(0.1, 0.02, dy)                         # 1 at the fringe .. 0 at the back of the top
            L = (0.05 + 0.04 * front) * R.uniform(0.92, 1.08)
            flow = Vector((0.5 + R.uniform(-0.08, 0.08), 0.45 - 0.75 * front, 0.1)).normalized()
            lift = 0.7 + 0.3 * front
            k = [p, p + n * L * 0.45 * lift + flow * L * 0.15,
                 p + n * L * 0.7 * lift + flow * L * 0.6,
                 p + n * L * 0.5 * lift + flow * L * 1.0 + Vector((0, 0.01, 0))]
            rad = (1.25, 1.2, 0.85, 0.12)
        else:                                                        # short sides and back: only the scalp shell
            continue
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(len(k) - 1)
        for bp, co, r in zip(sp.bezier_points, k, rad):
            bp.co = co
            bp.radius = r
            bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new(ch.name + " hair", cu)
    for c in ch.body.users_collection:
        c.objects.link(ob)
    cu.materials.append(mat)
    M.attach(ob, ch.rig, "head")
    return [cap, ob, brows]


def stylized_skin(ch, rgb):
    """Clean animation skin: mostly one warm colour, a little of the texture for lips / lids, soft subsurface."""
    M.recolor(ch.body, lambda nt, c: M.mix(nt, c, P.lin(rgb), 0.72))
    for ms in ch.body.material_slots:
        m = ms.material
        if m and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Roughness"].default_value = 0.45
                    if "Subsurface Weight" in n.inputs:
                        n.inputs["Subsurface Weight"].default_value = 0.25
                        n.inputs["Subsurface Radius"].default_value = (0.6, 0.25, 0.15)
                        n.inputs["Subsurface Scale"].default_value = 0.02


def build(key, name=None):
    d = SHEET[key]
    body, rig, parts = M.build_human(
        name or key.capitalize(), gender=d["gender"], age=d["age"], height=d["height"], weight=d["weight"],
        muscle=d["muscle"], skin="young_caucasian_male" if d["gender"] > 0.5 else "young_caucasian_female",
        skin_type="ENHANCED_SSS", hair=None, brow=None, clothes=list(d["clothes"]),
        subdiv=2, style=STYLE)
    ch = cast.Character(key, d, body, rig, parts, "hero")
    stylized_skin(ch, d["skin"])
    for o in parts.get("Eyebrows", []):
        M.tint(o, d["hair"][1])
    for asset, col in d["clothes"].items():
        for o in parts.get("by_asset", {}).get(asset, []):
            M.set_color(o, col, keep=0.22)
            for ms in o.material_slots:
                if ms.material and ms.material.node_tree:
                    for n in ms.material.node_tree.nodes:
                        if n.type == "BSDF_PRINCIPLED":
                            n.inputs["Roughness"].default_value = 0.85          # matte knit / cotton
    ch.hair = hair_clumps(ch, d["hair"][0], d["hair"][1])
    pb = rig.pose.bones["head"]
    pb.scale = (HEAD_SCALE,) * 3
    return ch
