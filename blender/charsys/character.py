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
    "l-eye-scale-incr": 1.85, "r-eye-scale-incr": 1.85,
    "l-eye-bag-decr": 1.0, "r-eye-bag-decr": 1.0,
    "l-eye-height2-incr": 2.6, "r-eye-height2-incr": 2.6, "l-eye-height1-incr": 1.0, "r-eye-height1-incr": 1.0,
    "l-eye-height3-incr": 1.0, "r-eye-height3-incr": 1.0, "l-eye-move-out": 0.0,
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
                 skin=(0.62, 0.42, 0.3), hair=("wavy", (0.03, 0.026, 0.03)), brow="eyebrow006",
                 clothes={"mindfront_knitted_sweater_01": (0.23, 0.42, 0.85), "mindfront_male_trousers_1": (0.1, 0.13, 0.27),
                          "culturalibre_sneakers": (0.93, 0.93, 0.93)}),
}


def _body_verts(body):
    """Indices of real body vertices (MakeHuman helper hulls - hair / tights proxies - excluded)."""
    g = body.vertex_groups.get("body")
    if g is None:
        return set(range(len(body.data.vertices)))
    gi = g.index
    return {v.index for v in body.data.vertices if any(e.group == gi and e.weight > 0.5 for e in v.groups)}


def _lerp_table(tab, x):
    """Piecewise-linear lookup in [(x, y), ...] (x ascending)."""
    if x <= tab[0][0]:
        return tab[0][1]
    for (x0, y0), (x1, y1) in zip(tab, tab[1:]):
        if x <= x1:
            t = (x - x0) / (x1 - x0)
            t = t * t * (3 - 2 * t)
            return y0 + (y1 - y0) * t
    return tab[-1][1]


# hair line: angle around the head (0 = forehead, 90 = over the ear, 180 = nape) -> height u
# (u = 0 at the eye line, 1 at the crown)
HAIRLINE = {
    "quiff": [(0, 0.50), (25, 0.47), (42, 0.36), (55, 0.24), (64, 0.0), (70, -0.1), (76, -0.1), (82, 0.06),
              (100, 0.04), (112, -0.25), (140, -0.55), (180, -0.66)],
}
HAIRLINE["wavy"] = HAIRLINE["quiff"]
# lock shape per style: top volume, fringe lift, wave amplitude / count, locks falling onto the forehead
HAIRSTYLE = {
    "quiff": dict(vol=0.008, fringe=0.026, wave=0.0, waves=0.0, fall=0, length=0.06),
    "wavy": dict(vol=0.017, fringe=0.03, wave=0.0045, waves=1.3, fall=0, length=0.07),   # the sheet's blue-sweater boy
}


class Head:
    """Head-centred measures in rest pose (the character faces -Y, x = 0 is the middle)."""
    def __init__(self, ch):
        self.pts, self.nrm = M.rest_positions(ch.body)
        self.keep = _body_verts(ch.body)
        hb = ch.rig.matrix_world @ ch.rig.data.bones["head"].head_local
        hp = [self.pts[i] for i in self.keep if self.pts[i].z > hb.z - 0.01 and abs(self.pts[i].x) < 0.13]
        self.top = max(p.z for p in hp)
        self.front = min(p.y for p in hp if abs(p.x) < 0.02)
        self.back = max(p.y for p in hp)
        ev = [o.matrix_world @ v.co for o in ch.parts.get("Eyes", []) for v in o.data.vertices]
        self.eye_z = sum(p.z for p in ev) / len(ev)
        self.eye_top = max(p.z for p in ev)
        self.eye_x = sum(abs(p.x) for p in ev) / len(ev)
        self.eye_r = (max(p.x for p in ev) - min(p.x for p in ev if p.x > 0)) / 2
        self.eye_y = min(p.y for p in ev)
        self.H = self.top - self.eye_z
        self.yc = (self.front + self.back) / 2 + 0.01
        # BVH of the head skin (helpers excluded) for projecting hair / brows onto the surface
        from mathutils.bvhtree import BVHTree
        polys = [p.vertices[:] for p in ch.body.data.polygons
                 if all(i in self.keep and self.pts[i].z > hb.z - 0.08 for i in p.vertices)]
        self.bvh = BVHTree.FromPolygons(self.pts, polys)

    def u(self, p):
        return (p.z - self.eye_z) / self.H

    def angle(self, p):
        return math.degrees(math.atan2(abs(p.x), -(p.y - self.yc)))

    def surf(self, p):
        """Closest skin point and its (outward) normal."""
        q, n, _, _ = self.bvh.find_nearest(p)
        return q, n.normalized()


def hair_weight(F, p, style, soft=0.05):
    """0 = skin .. 1 = hair, a soft edge `soft` (in u) wide just inside the hair line."""
    uh = _lerp_table(HAIRLINE[style], F.angle(p))
    return M.smooth(uh - 0.01, uh + soft, F.u(p))


def _hair_mat(name, rgb):
    m = bpy.data.materials.new(name)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = tuple(rgb) + (1,)
    b.inputs["Roughness"].default_value = 0.55
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.35
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = 0.08
        b.inputs["Coat Roughness"].default_value = 0.35
    return m


def scalp_cap(ch, F, style, mat, lift=0.0045, sink=0.0035):
    """Hair-coloured skin copy on the scalp. Its edge sinks into the skin, so the hair line is the clean
    curve where the two surfaces cross (not a torn row of base-mesh faces). Follows the rig and the face keys."""
    import bmesh
    body = ch.body
    sh = body.copy()
    sh.data = body.data.copy()
    sh.name = body.name + " scalp"
    for c in body.users_collection:
        c.objects.link(sh)
    for vg in list(sh.vertex_groups):
        if not vg.name.startswith(("DEF", "head", "neck", "spine")) and vg.name not in {b.name for b in ch.rig.data.bones}:
            sh.vertex_groups.remove(vg)
    w = [hair_weight(F, F.pts[i], style) if i in F.keep else 0.0 for i in range(len(F.pts))]
    wide = [hair_weight(F, F.pts[i], style, soft=0.0) if i in F.keep else 0.0 for i in range(len(F.pts))]
    g = sh.vertex_groups.new(name="hair")
    for i, x in enumerate(w):
        if x > 0:
            g.add([i], x, "REPLACE")
    bm = bmesh.new()
    bm.from_mesh(sh.data)
    keepv = set()
    for f in bm.faces:                                          # every face touching the hair region + one ring
        if any(wide[v.index] > 0 or w[v.index] > 0 for v in f.verts):
            keepv.update(v.index for v in f.verts)
    ring = set()
    for v in bm.verts:
        if v.index in keepv:
            for e in v.link_edges:
                ring.add(e.other_vert(v).index)
    keepv |= {i for i in ring if i in F.keep}
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keepv], context="VERTS")
    bm.to_mesh(sh.data)
    bm.free()
    for md in list(sh.modifiers):
        if md.type != "ARMATURE":
            sh.modifiers.remove(md)
    sd = sh.modifiers.new("smooth", "SUBSURF")
    sd.levels = sd.render_levels = 2
    d0 = sh.modifiers.new("sink", "DISPLACE")
    d0.strength, d0.mid_level = -sink, 0.0
    d1 = sh.modifiers.new("lift", "DISPLACE")
    d1.strength, d1.mid_level, d1.vertex_group = lift + sink, 0.0, "hair"
    sh.data.materials.clear()
    sh.data.materials.append(mat)
    for poly in sh.data.polygons:
        poly.material_index = 0
        poly.use_smooth = True
    return sh


def _tube(bm, path, widths, thick, side_ref, nseg=8):
    """Flat tapered tube along `path` (world points); its wide side lies along cross(tangent, side_ref[i])."""
    rings = []
    n = len(path)
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        up = side_ref[i] - t * side_ref[i].dot(t)
        up.normalize()
        sd = t.cross(up)
        ring = []
        for k in range(nseg):
            a = 2 * math.pi * k / nseg
            ring.append(bm.verts.new(p + sd * math.cos(a) * widths[i] + up * math.sin(a) * thick[i]))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(nseg):
            bm.faces.new((r0[k], r0[(k + 1) % nseg], r1[(k + 1) % nseg], r1[k]))
    bm.faces.new(list(reversed(rings[0])))
    tip = bm.verts.new(path[-1] + (path[-1] - path[-2]).normalized() * widths[-1] * 0.5)
    for k in range(nseg):
        bm.faces.new((rings[-1][k], rings[-1][(k + 1) % nseg], tip))


def _flow(F, p, n, style):
    """Comb direction on the scalp (tangent)."""
    ang, u = F.angle(p), F.u(p)
    top = M.smooth(0.15, 0.45, u) * M.smooth(120, 70, ang)
    side = 1.0 if p.x >= 0 else -1.0
    d_top = Vector((0.45, 1.0, 0.25))                 # combed back, swept to the character's left
    d_side = Vector((0.0, 0.55, -1.0))               # down and back over the sides
    d_back = Vector((0.0, 0.15, -1.0))               # straight down at the back
    d_sb = d_back.lerp(d_side, M.smooth(150, 100, ang))
    d_sb.x *= side
    d = d_sb.lerp(d_top, top)
    d -= n * d.dot(n)
    return d.normalized()


def hair_clumps(ch, F, style, mat, seed=3):
    """Modelled hair: flat tapered clumps that lie on the scalp, follow the comb flow and its curvature;
    the fringe rises into a quiff. One mesh, parented to the head bone."""
    import bmesh
    R = random.Random(seed)
    roots = [F.pts[i] for i in F.keep if hair_weight(F, F.pts[i], style) > 0.9 and F.pts[i].z > F.eye_z - 0.2]
    R.shuffle(roots)
    HS = HAIRSTYLE[style]
    bm = bmesh.new()
    used = []
    for r in roots:
        u, ang = F.u(r), F.angle(r)
        top = M.smooth(0.2, 0.45, u) * M.smooth(115, 75, ang)        # 1 on the top, 0 on the short sides / back
        if top < 0.25:                                                 # short sides / back: the smooth cap only
            continue
        gap = 0.0125
        if any((r - q).length < gap for q in used):
            continue
        used.append(r)
        uh = _lerp_table(HAIRLINE[style], ang)
        fringe = M.smooth(0.16, 0.0, u - uh) * M.smooth(60, 25, ang)   # roots right behind the forehead line
        L = (HS["length"] + 0.06 * top + 0.01 * fringe) * R.uniform(0.85, 1.15)
        W = (0.011 + 0.004 * top) * R.uniform(0.85, 1.15)
        N = 18
        p, (q, n) = r, F.surf(r)
        d = _flow(F, q, n, style)
        path, nrms = [], []
        for i in range(N):
            q, n = F.surf(p)
            if i > 3 and hair_weight(F, q, style) < 0.7:                  # never grow past the hair line
                break
            path.append(q)
            nrms.append(n)
            d = (d * 0.75 + _flow(F, q, n, style) * 0.25)
            d -= n * d.dot(n)
            d.normalize()
            p = q + d * (L / (N - 1))
        if len(path) < 4:
            continue
        k = len(path)
        ph = R.uniform(0, 2 * math.pi)
        widths, thick, out = [], [], []
        for i, (q, n) in enumerate(zip(path, nrms)):
            t = i / (k - 1)
            bump = math.sin(math.pi * min(1.0, t * 1.3)) ** 0.7
            h = 0.0012 + 0.0033 * M.smooth(0.0, 0.3, t) + (HS["vol"] * top + HS["fringe"] * fringe) * bump * (1 - 0.5 * t) - (0.0045 + 0.002 * top) * t ** 2.5
            tg = (path[min(i + 1, k - 1)] - path[max(i - 1, 0)]).normalized()
            wv = HS["wave"] * math.sin(2 * math.pi * HS["waves"] * t + ph) * M.smooth(0.0, 0.35, t)
            out.append(q + n * h + tg.cross(n) * wv)
            widths.append(W * (1.0 - 0.8 * t ** 1.8) * (0.55 + 0.45 * M.smooth(0.0, 0.3, t)))
            thick.append(W * (0.14 + 0.36 * top + 0.2 * fringe) * (1.0 - 0.6 * t) * (0.4 + 0.6 * M.smooth(0.0, 0.3, t)))
        path = out
        _tube(bm, path, widths, thick, nrms)
    for j in range(HS["fall"]):                                       # loose locks falling onto the forehead
        x = (-0.025 + 0.022 * j + R.uniform(-0.004, 0.004))
        uh = _lerp_table(HAIRLINE[style], 0)
        r0, n0 = F.surf(Vector((x, F.front + 0.02, F.eye_z + (uh + 0.18) * F.H)))
        N = 12
        L = 0.05 + 0.01 * R.uniform(-1, 1)
        p, path, nrms = r0, [], []
        for i in range(N):
            q, n = F.surf(p)
            path.append(q)
            nrms.append(n)
            d = Vector((0.25 * (1 if j % 2 else -1), -0.4, -1.0))
            d -= n * d.dot(n)
            p = q + d.normalized() * (L / (N - 1))
        out, widths, thick = [], [], []
        for i, (q, n) in enumerate(zip(path, nrms)):
            t = i / (N - 1)
            h = 0.004 + 0.012 * math.sin(math.pi * min(1.0, t * 1.6)) * (1 - 0.6 * t) + 0.002 * t
            out.append(q + n * h)
            widths.append(0.0075 * (1.0 - 0.85 * t ** 1.5))
            thick.append(0.0035 * (1.0 - 0.6 * t))
        _tube(bm, out, widths, thick, nrms)
    me = bpy.data.meshes.new(ch.name + " hair")
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new(ch.name + " hair", me)
    for c in ch.body.users_collection:
        c.objects.link(ob)
    me.materials.append(mat)
    sd = ob.modifiers.new("smooth", "SUBSURF")
    sd.levels = 0
    sd.render_levels = 1
    M.attach(ob, ch.rig, "head")
    return ob


def eyebrows(ch, F, mat):
    """Modelled eyebrows: tapered, slightly arched strips on the brow ridge, bound to the face skin
    (Surface Deform), so they move with the rig and the brow / expression shape keys."""
    import bmesh
    bm = bmesh.new()
    for s in (-1, 1):
        N = 28
        path, nrms, wid, th = [], [], [], []
        x0, x1 = F.eye_x - F.eye_r * 1.25, F.eye_x + F.eye_r * 1.95
        zb = F.eye_top + 0.012
        for i in range(N):
            t = i / (N - 1)
            x = x0 + (x1 - x0) * t
            z = zb + 0.0035 * math.sin(math.pi * t) - 0.003 * t * t
            q, n = F.surf(Vector((s * x, F.eye_y - 0.05, z)))
            q, n = F.surf(q + n * 0.002)
            path.append(q + n * 0.0012)
            nrms.append(n)
            wid.append(0.0135 * (0.45 + 0.55 * M.smooth(0.0, 0.22, t)) * (1.0 - 0.72 * M.smooth(0.35, 1.0, t)))
            th.append(0.0032 * (0.6 + 0.4 * M.smooth(0.0, 0.2, t)) * (1.0 - 0.5 * t))
        for _ in range(3):                                   # smooth the projected line (no kinks from the skin faces)
            path = [path[0]] + [(path[i - 1] + path[i] * 2 + path[i + 1]) / 4 for i in range(1, N - 1)] + [path[-1]]
            nrms = [nrms[0]] + [(nrms[i - 1] + nrms[i] * 2 + nrms[i + 1]).normalized() for i in range(1, N - 1)] + [nrms[-1]]
        _tube(bm, path, wid, th, nrms, nseg=12)
    me = bpy.data.meshes.new(ch.name + " brows")
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new(ch.name + " brows", me)
    for c in ch.body.users_collection:
        c.objects.link(ob)
    me.materials.append(mat)
    md = ob.modifiers.new("skin", "SURFACE_DEFORM")
    md.target = ch.body
    try:
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.object.surfacedeform_bind(modifier=md.name)
        ok = md.is_bound
    except Exception as e:
        print("surface deform bind failed:", e)
        ok = False
    if not ok:
        ob.modifiers.remove(md)
        M.attach(ob, ch.rig, "head")
    sd = ob.modifiers.new("smooth", "SUBSURF")
    sd.levels, sd.render_levels = 1, 2
    return ob


def make_hair(ch, style, rgb):
    F = Head(ch)
    mat = _hair_mat(ch.name + " hair", rgb)
    brow_mat = _hair_mat(ch.name + " brows", tuple(c * 1.1 for c in rgb))
    brow_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.75
    return [scalp_cap(ch, F, style, mat), hair_clumps(ch, F, style, mat), eyebrows(ch, F, brow_mat)]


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


IRIS = dict(pupil=0.36, iris=0.86, ring=0.06)          # angular radii (rad) on the eyeball, cartoon proportions
IRIS_COL = ((0.008, 0.004, 0.003), (0.035, 0.015, 0.006), (0.11, 0.045, 0.016))   # pupil, inner iris, outer iris


def cartoon_eyes(ch, eyes_obj):
    """Big cartoon eyes on MPFB's high-poly eyes: drop the cornea shells, then draw pupil / iris / limbal ring /
    sclera on the eyeballs procedurally (angle from each eyeball's front pole, per pixel), glossy coat for the
    catch-lights."""
    import bmesh
    me = eyes_obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    seen, parts = set(), []
    for v in bm.verts:
        if v.index in seen:
            continue
        st, comp = [v], []
        seen.add(v.index)
        while st:
            x = st.pop()
            comp.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen:
                    seen.add(y.index)
                    st.append(y)
        cen = sum((w.co for w in comp), Vector()) / len(comp)
        parts.append((sum((w.co - cen).length for w in comp) / len(comp), cen, comp))
    ball_r = min(p[0] for p in parts)
    shells = [v for r, c, comp in parts if r > ball_r * 1.05 for v in comp]
    centre = next(c for r, c, comp in parts if r <= ball_r * 1.05)
    bmesh.ops.delete(bm, geom=shells, context="VERTS")
    bm.to_mesh(me)
    bm.free()
    cx, cy, cz = abs(centre.x), centre.y, centre.z               # local (rest) space; both eyes mirror in x
    at = me.attributes.new("eye_rest", "FLOAT_VECTOR", "POINT")    # rest position: the iris stays put when the eye turns
    for v in me.vertices:
        at.data[v.index].vector = v.co

    m = bpy.data.materials.new(ch.name + " eyes")
    nt = m.node_tree
    N, Lk = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    tc = N.new("ShaderNodeAttribute")
    tc.attribute_name = "eye_rest"
    sep = N.new("ShaderNodeSeparateXYZ")
    Lk.new(tc.outputs["Vector"], sep.inputs[0])

    def op(kind, a, b=None):
        n = N.new("ShaderNodeMath")
        n.operation = kind
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                Lk.new(v, n.inputs[i])
        return n.outputs[0]
    dx = op("SUBTRACT", op("ABSOLUTE", sep.outputs[0]), cx)
    dy = op("SUBTRACT", sep.outputs[1], cy)
    dz = op("SUBTRACT", sep.outputs[2], cz)
    ln = op("SQRT", op("ADD", op("ADD", op("MULTIPLY", dx, dx), op("MULTIPLY", dy, dy)), op("MULTIPLY", dz, dz)))
    ang = op("ARCCOSINE", op("DIVIDE", op("MULTIPLY", dy, -1.0), op("MAXIMUM", ln, 1e-5)))   # 0 at the front pole
    ramp = N.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    p, ir, rg = IRIS["pupil"], IRIS["iris"], IRIS["ring"]
    e[0].position, e[0].color = p - 0.01, IRIS_COL[0] + (1,)
    e[1].position, e[1].color = min(1.0, ir + rg + 0.015), (0.93, 0.91, 0.89, 1)
    for pos, col in ((p + 0.01, IRIS_COL[1]), (ir - 0.12, IRIS_COL[2]), (ir - 0.02, IRIS_COL[1]),
                     (ir + rg * 0.5, (0.02, 0.01, 0.006))):
        el = e.new(pos)
        el.color = col + (1,)
    Lk.new(ang, ramp.inputs[0])
    Lk.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.08
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
        bsdf.inputs["Coat Roughness"].default_value = 0.02
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.0
    me.materials.clear()
    me.materials.append(m)
    for poly in me.polygons:
        poly.material_index = 0
    return m


def _big_targets():
    """MPFB clamps target weights to 1; cartoon eyes need more. Patch while the body + eyes are built/fitted."""
    orig = M.TargetService.load_target

    def load(obj, path, *, weight=0.0, name=None):
        r = orig(obj, path, weight=min(weight, 1.0), name=name)
        if weight > 1.0:
            kb = obj.data.shape_keys.key_blocks[name]
            kb.slider_max = max(kb.slider_max, weight)
            kb.value = weight
        return r
    M.TargetService.load_target = staticmethod(load)
    return orig


def build(key, name=None):
    d = SHEET[key]
    orig = _big_targets()
    try:
        body, rig, parts = M.build_human(
        name or key.capitalize(), gender=d["gender"], age=d["age"], height=d["height"], weight=d["weight"],
        muscle=d["muscle"], skin="young_caucasian_male" if d["gender"] > 0.5 else "young_caucasian_female",
        skin_type="ENHANCED_SSS", hair=None, brow=None, clothes=list(d["clothes"]),
        subdiv=2, style=STYLE)
    finally:
        M.TargetService.load_target = orig
    ch = cast.Character(key, d, body, rig, parts, "hero")
    stylized_skin(ch, d["skin"])
    for o in parts.get("Eyes", []):
        cartoon_eyes(ch, o)
    for o in parts.get("Eyelashes", []):              # cartoon look: no realistic lash cards
        o.hide_render = o.hide_viewport = True
    for asset, col in d["clothes"].items():
        for o in parts.get("by_asset", {}).get(asset, []):
            M.set_color(o, col, keep=0.22)
            for ms in o.material_slots:
                if ms.material and ms.material.node_tree:
                    for n in ms.material.node_tree.nodes:
                        if n.type == "BSDF_PRINCIPLED":
                            n.inputs["Roughness"].default_value = 0.85          # matte knit / cotton
    ch.hair = make_hair(ch, d["hair"][0], d["hair"][1])
    pb = rig.pose.bones["head"]
    pb.scale = (HEAD_SCALE,) * 3
    return ch
