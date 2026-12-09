# The daytime Iranian city street used by the Ash films: Persian shop signs and street plates (made-up names),
# brick and travertine facades with window guards and balconies, flat roofs with coolers and water tanks,
# a water channel (جوی) along the kerb, plane trees, Iranian-looking cars with made-up plates, mountains in the north.
import bpy, bmesh, math, random
from mathutils import Matrix

def material(name, col, rough=0.35, coat=0.3, metal=0.0, emit=0.0, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = col; b.inputs["Emission Strength"].default_value = emit
    if trans: b.inputs["Transmission Weight"].default_value = trans
    return m

def _link(o):
    bpy.context.scene.collection.objects.link(o); return o

import os
SIGNS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "signs")
_imgmats = {}
def img_material(fn, emit=0.0, rough=0.45):
    key = (fn, emit)
    if key in _imgmats: return _imgmats[key]
    m = bpy.data.materials.new("img_" + fn); m.use_nodes = True; nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = rough
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(SIGNS, fn + ".png"), check_existing=True)
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
    if emit:
        nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emit
    _imgmats[key] = m; return m

def img_plane(fn, c, n, w, h, emit=0.0, name="sign"):
    """a picture (a sign) w x h centred at c, facing the outward normal n (a unit axis vector), readable from the front"""
    from mathutils import Vector
    n = Vector(n); up = Vector((0, 0, 1)); r = (-n).cross(up).normalized(); c = Vector(c)
    me = bpy.data.meshes.new(name); bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    vs = [bm.verts.new(c + r * (a * w / 2) + up * (b * h / 2)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(vs)
    for lp, (a, b) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = (a, b)
    bm.to_mesh(me); bm.free()
    o = _link(bpy.data.objects.new(name, me)); me.materials.append(img_material(fn, emit)); return o

def tex_material(name, c1, c2, mortar, scale=4.0, bw=0.25, rh=0.065, msize=0.006, rough=0.85):
    """brick / stone facade in world-like coordinates (X+Y along the wall, Z up)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = scale; br.inputs["Brick Width"].default_value = bw; br.inputs["Row Height"].default_value = rh
    br.inputs["Mortar Size"].default_value = msize; br.inputs["Color1"].default_value = c1; br.inputs["Color2"].default_value = c2
    br.inputs["Mortar"].default_value = mortar
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; nt.links.new(sp.outputs["X"], ad.inputs[0]); nt.links.new(sp.outputs["Y"], ad.inputs[1])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(ad.outputs[0], cb.inputs["X"]); nt.links.new(sp.outputs["Z"], cb.inputs["Y"])
    nt.links.new(cb.outputs[0], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], bs.inputs["Base Color"])
    return m

def ridged_material(name, col):
    """a rolling steel shop shutter (کرکره): horizontal ribs"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.45; bs.inputs["Metallic"].default_value = 0.7
    tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 1.2
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = tuple(c * 0.55 for c in col[:3]) + (1,)
    ramp.color_ramp.elements[1].color = col
    nt.links.new(wv.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bs.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.4
    nt.links.new(wv.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m

def joined(parts, name):
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = name; return o

_proto = {}
def rooftop_protos():
    """the things on every Iranian flat roof: evaporative coolers, water tanks, a stair head (خرپشته)"""
    if _proto: return _proto
    MET = material("cooler", (0.72, 0.73, 0.72, 1), 0.5, 0.1, 0.4); DK = material("louvre", (0.25, 0.26, 0.26, 1), 0.7, 0)
    p = [box((0, 0, 0.5), (1.0, 1.0, 1.0), MET, "cooler", 0.02)]
    for k in range(6): p.append(box((0.51, 0, 0.18 + k * 0.13), (0.03, 0.85, 0.05), DK, "louvre"))
    for k in range(6): p.append(box((0, 0.51, 0.18 + k * 0.13), (0.85, 0.03, 0.05), DK, "louvre"))
    p.append(box((-0.2, 0, 1.08), (0.35, 0.35, 0.16), MET, "fanbox"))
    p.append(box((-0.85, 0, 1.0), (1.3, 0.4, 0.3), MET, "duct"))
    c = joined(p, "proto_cooler"); _proto["cooler"] = c
    TK = material("tank", (0.15, 0.35, 0.65, 1), 0.4, 0.3)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.55, depth=1.3, vertices=24, location=(0, 0, 0.75)); t = bpy.context.object
    t.data.materials.append(TK); bpy.ops.object.shade_smooth()
    st = material("stand", (0.2, 0.2, 0.21, 1), 0.5, 0, 0.6); legs = [t]
    for a in (-0.35, 0.35):
        for b in (-0.35, 0.35): legs.append(box((a, b, 0.05), (0.06, 0.06, 0.1), st, "leg"))
    _proto["tank"] = joined(legs, "proto_tank")
    W = material("stairhead", (0.78, 0.74, 0.66, 1), 0.85, 0); D = material("stairdoor", (0.3, 0.33, 0.36, 1), 0.5, 0, 0.6)
    s_ = [box((0, 0, 1.25), (2.6, 3.2, 2.5), W, "stairhead"), box((0, 0, 2.55), (2.8, 3.4, 0.12), W, "lip"),
          box((1.31, 0.6, 1.0), (0.05, 0.9, 2.0), D, "door")]
    _proto["stair"] = joined(s_, "proto_stair")
    for o in _proto.values(): o.location = (0, 0, -100)
    return _proto

def put(proto_name, loc, rz=0.0):
    pr = rooftop_protos()[proto_name]
    o = _link(bpy.data.objects.new(proto_name, pr.data)); o.location = loc; o.rotation_euler = (0, 0, rz); return o

def rooftop(cx, cy, sx, sy, h, rnd):
    """props on a flat roof centred at (cx, cy) of size sx x sy at height h"""
    put("stair", (cx + rnd.uniform(-sx, sx) * 0.25, cy + rnd.uniform(-sy, sy) * 0.25, h), rnd.choice([0, math.pi / 2, math.pi]))
    for k in range(rnd.randint(1, 3)):
        put("cooler", (cx + rnd.uniform(-sx, sx) * 0.38, cy + rnd.uniform(-sy, sy) * 0.38, h), rnd.uniform(0, 6.3))
    if rnd.random() < 0.7: put("tank", (cx + rnd.uniform(-sx, sx) * 0.38, cy + rnd.uniform(-sy, sy) * 0.38, h))

def box(loc, size, mat_, name="box", bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object
    o.scale = size; o.name = name; o.data.materials.append(mat_)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        m = o.modifiers.new("bev", "BEVEL"); m.width = bevel; m.segments = 2; m.limit_method = "ANGLE"
    return o

def extrude_profile(pts, width, mat_, name, bevel=0.05, seg=3):
    """side profile pts [(u, z)] (u along the car's length) extruded across x = -w/2..w/2; returns an object
    whose length runs along +Y"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    L = [bm.verts.new((-width / 2, u, z)) for u, z in pts]
    Rr = [bm.verts.new((width / 2, u, z)) for u, z in pts]
    bm.faces.new(L[::-1]); bm.faces.new(Rr)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((L[i], L[j], Rr[j], Rr[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = _link(bpy.data.objects.new(name, me)); me.materials.append(mat_)
    if bevel:
        m = o.modifiers.new("bev", "BEVEL"); m.width = bevel; m.segments = seg; m.limit_method = "ANGLE"
        m.angle_limit = math.radians(25)
    for p in me.polygons: p.use_smooth = True
    return o

# ------------------------------------------------------------------ cars
CAR_TYPES = {
    #            body side profile (u, z)                                     greenhouse                                  width wheel-u  r
    "sedan": ([(0, .32), (0, .62), (.12, .78), (1.05, .9), (3.55, .96), (4.25, .9), (4.4, .74), (4.4, .32), (3.75, .24), (.65, .24)],
              [(1.08, .9), (1.75, 1.36), (2.95, 1.39), (3.6, .95)], 1.8, (0.85, 3.5), .34),
    "hatch": ([(0, .32), (0, .62), (.12, .78), (.95, .9), (3.75, .98), (3.85, .92), (3.85, .32), (3.3, .24), (.6, .24)],
              [(.98, .9), (1.6, 1.4), (3.5, 1.44), (3.8, 1.0)], 1.74, (0.78, 3.12), .33),
    "boxy":  ([(0, .34), (0, .7), (.05, .8), (1.0, .86), (3.6, .88), (4.42, .86), (4.47, .74), (4.47, .34), (3.8, .26), (.66, .26)],
              [(1.05, .86), (1.55, 1.34), (3.2, 1.36), (3.65, .88)], 1.66, (0.85, 3.5), .31),
    "small": ([(0, .32), (0, .64), (.08, .76), (.85, .84), (3.4, .9), (3.9, .86), (3.95, .72), (3.95, .32), (3.35, .24), (.6, .24)],
              [(.9, .84), (1.4, 1.32), (2.95, 1.36), (3.45, .9)], 1.62, (0.75, 3.2), .3),
    "suv":   ([(0, .42), (0, .78), (.12, .96), (.95, 1.08), (4.3, 1.12), (4.55, 1.05), (4.6, .85), (4.6, .42), (3.95, .34), (.7, .34)],
              [(.98, 1.08), (1.6, 1.72), (4.3, 1.74), (4.52, 1.1)], 1.92, (0.9, 3.7), .4),
}
def car(x, y, col, kind="sedan", flip=False, seed=0, taxi=False):
    body_pts, glass_pts, w, (wa, wb), r = CAR_TYPES[kind]
    paint = material("carpaint", col, 0.18, 1.0, 0.35)
    glass = material("carglass", (0.1, 0.14, 0.18, 1), 0.03, 1.0)
    trim = material("trim", (0.03, 0.03, 0.035, 1), 0.6, 0)
    chrome = material("chrome", (0.6, 0.6, 0.62, 1), 0.2, 0, 1.0)
    tyre = material("tyre", (0.02, 0.02, 0.02, 1), 0.85, 0)
    head = material("headlight", (1.0, 0.97, 0.85, 1), 0.1, 1.0, emit=0.6)
    tail = material("taillight", (0.7, 0.02, 0.02, 1), 0.2, 1.0, emit=0.4)
    length = body_pts[2][0] and max(u for u, _ in body_pts)
    parts = []
    # body outline: the top as given, then the underside with a round arch over each wheel
    top = [p for p in body_pts if p[1] > 0.3 or p[0] in (0, length)]
    top = top[:next(i for i, p in enumerate(top) if p[0] == length and p[1] <= top[0][1] + 0.01) + 1]
    zb = top[0][1] - 0.06; cz = r - 0.05; ra = r + 0.07
    out = list(top) + [(length, zb)]
    for wu in (wb, wa):
        out += [(wu + ra, zb), (wu + ra, cz)]
        out += [(wu + ra * math.cos(k * math.pi / 14), cz + ra * math.sin(k * math.pi / 14)) for k in range(1, 14)]
        out += [(wu - ra, cz), (wu - ra, zb)]
    out += [(0, zb)]
    body = extrude_profile(out, w, paint, "carbody", 0.06, 3)
    for wu in (wa, wb):
        bpy.ops.mesh.primitive_cylinder_add(radius=ra - 0.01, depth=w - 0.3, vertices=40, location=(0, wu, cz),
                                            rotation=(0, math.pi / 2, 0))
        bpy.context.object.data.materials.append(trim); parts.append(bpy.context.object)   # dark arch liner
    parts.append(body)
    g = extrude_profile(glass_pts + [(glass_pts[-1][0] - 0.05, glass_pts[0][1] - 0.02)], w - 0.08, glass, "carglass", 0.06, 3)
    parts.append(g)
    roof = [(glass_pts[1][0] - 0.03, glass_pts[1][1] - 0.04), (glass_pts[1][0] + 0.02, glass_pts[1][1] + 0.03),
            (glass_pts[2][0] - 0.02, glass_pts[2][1] + 0.03), (glass_pts[2][0] + 0.03, glass_pts[2][1] - 0.04)]
    parts.append(extrude_profile(roof, w - 0.04, paint, "carroof", 0.03, 3))
    # pillars (A, B, C) in body colour, a little wider than the glass
    for k, (u0, z0, u1, z1) in enumerate([(glass_pts[0][0], glass_pts[0][1], glass_pts[1][0], glass_pts[1][1]),
                                         ((glass_pts[1][0] + glass_pts[2][0]) / 2 - 0.05, glass_pts[0][1],
                                          (glass_pts[1][0] + glass_pts[2][0]) / 2 - 0.05, glass_pts[1][1]),
                                         (glass_pts[3][0], glass_pts[3][1], glass_pts[2][0], glass_pts[2][1])]):
        pp = [(u0 - 0.05, z0), (u1 - 0.05, z1), (u1 + 0.07, z1), (u0 + 0.07, z0)]
        parts.append(extrude_profile(pp, w - 0.05, paint, "pillar", 0.015, 2))
    # bumpers, grille, lights, mirrors, handles
    zb = body_pts[1][1] - 0.18
    parts.append(box((0, 0.04, zb), (w - 0.05, 0.12, 0.16), trim, "bumper", 0.03))
    parts.append(box((0, length - 0.04, zb), (w - 0.05, 0.12, 0.16), trim, "bumper", 0.03))
    parts.append(box((0, 0.01, body_pts[1][1] + 0.02), (0.7, 0.04, 0.12), trim, "grille", 0.01))
    for sx in (-1, 1):
        parts.append(box((sx * (w / 2 - 0.28), 0.04, body_pts[1][1] + 0.04), (0.34, 0.06, 0.1), head, "headlight", 0.02))
        parts.append(box((sx * (w / 2 - 0.22), length - 0.02, body_pts[1][1] + 0.08), (0.3, 0.05, 0.1), tail, "taillight", 0.02))
        parts.append(box((sx * (w / 2 + 0.06), glass_pts[0][0] + 0.15, glass_pts[0][1] + 0.05), (0.12, 0.08, 0.09), paint, "mirror", 0.03))
        for hu in (glass_pts[0][0] + 0.55, (glass_pts[1][0] + glass_pts[2][0]) / 2 + 0.3):
            parts.append(box((sx * (w / 2 + 0.005), hu, glass_pts[0][1] - 0.1), (0.02, 0.18, 0.035), chrome, "handle", 0.008))
        for wu in (wa, wb):
            bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=0.24, vertices=40, location=(sx * (w / 2 - 0.1), wu, r - 0.05),
                                                rotation=(0, math.pi / 2, 0))
            t = bpy.context.object; t.data.materials.append(tyre)
            m = t.modifiers.new("bev", "BEVEL"); m.width = 0.06; m.segments = 4; m.limit_method = "ANGLE"
            for p in t.data.polygons: p.use_smooth = True
            parts.append(t)
            bpy.ops.mesh.primitive_cylinder_add(radius=r * 0.62, depth=0.05, vertices=32,
                                                location=(sx * (w / 2 + 0.0), wu, r - 0.05), rotation=(0, math.pi / 2, 0))
            rim = bpy.context.object; rim.data.materials.append(chrome); parts.append(rim)
            for s in range(5):                                       # spokes look: dark holes in the rim
                a = s * 2 * math.pi / 5 + seed
                bpy.ops.mesh.primitive_cylinder_add(radius=r * 0.13, depth=0.03, vertices=16, rotation=(0, math.pi / 2, 0),
                    location=(sx * (w / 2 + 0.015), wu + math.cos(a) * r * 0.36, r - 0.05 + math.sin(a) * r * 0.36))
                bpy.context.object.data.materials.append(trim); parts.append(bpy.context.object)
            bpy.ops.mesh.primitive_cylinder_add(radius=r * 0.12, depth=0.04, vertices=16, rotation=(0, math.pi / 2, 0),
                                                location=(sx * (w / 2 + 0.02), wu, r - 0.05))
            bpy.context.object.data.materials.append(chrome); parts.append(bpy.context.object)
    zp = body_pts[1][1] - 0.18                                      # number plates (made-up digits, no badges)
    parts.append(img_plane("carplate", (0, -0.03, zp), (0, -1, 0), 0.52, 0.115, name="plate"))
    parts.append(img_plane("carplate", (0, length + 0.03, zp), (0, 1, 0), 0.52, 0.115, name="plate"))
    if taxi:
        ts = box((0, (glass_pts[1][0] + glass_pts[2][0]) / 2, glass_pts[1][1] + 0.12), (0.45, 0.16, 0.14), material("taxibox", (0.95, 0.8, 0.1, 1), 0.4, 0.3), "taxisign")
        parts.append(ts)
        for d_ in (-1, 1): parts.append(img_plane("taxi", (0, (glass_pts[1][0] + glass_pts[2][0]) / 2 + d_ * 0.085, glass_pts[1][1] + 0.12),
                                                  (0, d_, 0), 0.4, 0.12, name="taxitext"))
    # wheel arches: dark shadows on the body around the wheels
    # join and place
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
        bpy.context.view_layer.objects.active = p
        for md in list(p.modifiers):
            bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.ops.object.join(); o = bpy.context.object; o.name = "car"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.location = (x, y - length / 2 if not flip else y + length / 2, 0)
    if flip: o.rotation_euler = (0, 0, math.pi)
    return o

# ------------------------------------------------------------------ buildings
def window_grid(xf, n, y0, cols, z0, rows, dx=2.4, dz=3.2, wmat=None, fmat=None, smat=None, glass=None, balcony=None, grille=None):
    """a grid of framed windows on a facade at x = xf whose outward normal is n (+1 / -1); grille = steel guard bars (حفاظ)"""
    parts = []
    W, H = 1.15, 1.6
    parts.append(box((xf + n * 0.03, y0, z0), (0.04, W, H), glass, "pane"))
    parts.append(box((xf + n * 0.06, y0, z0), (0.05, 0.06, H), fmat, "mullion"))
    parts.append(box((xf + n * 0.06, y0, z0 + H * 0.22), (0.05, W, 0.05), fmat, "transom"))
    for dy in (-W / 2, W / 2): parts.append(box((xf + n * 0.07, y0 + dy, z0), (0.1, 0.1, H + 0.1), fmat, "frame"))
    parts.append(box((xf + n * 0.07, y0, z0 + H / 2), (0.1, W + 0.1, 0.1), fmat, "frame"))
    parts.append(box((xf + n * 0.11, y0, z0 - H / 2 - 0.05), (0.2, W + 0.3, 0.08), smat, "sill"))
    parts.append(box((xf + n * 0.05, y0, z0 + H / 2 + 0.16), (0.08, W + 0.36, 0.14), smat, "lintel"))
    if grille is not None and balcony is None:
        for k in range(6): parts.append(box((xf + n * 0.16, y0 - W / 2 + 0.08 + k * (W - 0.16) / 5, z0), (0.025, 0.025, H), grille, "bar"))
        for zz in (-H / 2 + 0.05, 0.0, H / 2 - 0.05): parts.append(box((xf + n * 0.16, y0, z0 + zz), (0.03, W, 0.03), grille, "bar"))
    if balcony is not None:
        parts.append(box((xf + n * 0.55, y0, z0 - H / 2 - 0.12), (1.1, W + 0.9, 0.14), smat, "balcony"))
        if balcony == "wall":                      # a solid stone parapet, very common in Iranian blocks
            parts.append(box((xf + n * 1.06, y0, z0 - H / 2 + 0.38), (0.1, W + 0.9, 0.85), smat, "parapet"))
            for e in (-1, 1): parts.append(box((xf + n * 0.58, y0 + e * (W + 0.9) / 2, z0 - H / 2 + 0.38), (1.0, 0.1, 0.85), smat, "parapet"))
        else:
            for k in range(12):
                parts.append(box((xf + n * 1.08, y0 - (W + 0.8) / 2 + k * (W + 0.8) / 11, z0 - H / 2 + 0.4), (0.025, 0.025, 0.85), balcony, "rail"))
            for e in (-1, 1): parts.append(box((xf + n * 0.58, y0 + e * (W + 0.9) / 2, z0 - H / 2 + 0.4), (1.05, 0.03, 0.85), balcony, "rail"))
            parts.append(box((xf + n * 1.08, y0, z0 - H / 2 + 0.84), (0.06, W + 0.95, 0.05), balcony, "handrail"))
    o = joined(parts, "windows")
    a = o.modifiers.new("cols", "ARRAY"); a.count = cols; a.use_relative_offset = False; a.use_constant_offset = True
    a.constant_offset_displace = (0, dx, 0)
    b = o.modifiers.new("rows", "ARRAY"); b.count = rows; b.use_relative_offset = False; b.use_constant_offset = True
    b.constant_offset_displace = (0, 0, dz)
    return o

SHOP_SIGNS = ["shop_bread", "shop_pharm", "shop_sweet", "shop_book", "shop_fruit", "shop_barber", "shop_mobile", "shop_cafe",
              "shop_nuts", "shop_clean", "shop_kebab"]
_sign_i = [0]; _plate_i = [0]
def storefront(xf, n, yc, w, awning_col, glass, fmat):
    """ground floor: the building's entrance door with its number, then a shop with a Persian sign board, glass,
    a half-rolled steel shutter (کرکره) and an awning"""
    ed = yc - n * (w / 2 - 0.9)                                   # entrance at one end
    DOOR = material("entrance", random.choice([(0.18, 0.2, 0.22, 1), (0.35, 0.22, 0.12, 1), (0.1, 0.25, 0.3, 1)]), 0.45, 0.2, 0.6)
    box((xf + n * 0.05, ed, 1.15), (0.08, 1.1, 2.3), DOOR, "entrance", 0.01)
    box((xf + n * 0.1, ed, 1.6), (0.03, 0.8, 0.9), glass, "entrglass")
    box((xf + n * 0.08, ed, 2.42), (0.12, 1.4, 0.14), fmat, "entrtop")
    box((xf + n * 0.22, ed, 2.62), (0.4, 1.6, 0.06), fmat, "canopy")
    img_plane(f"plate_{_plate_i[0] % 12}", (xf + n * 0.11, ed + n * 0.85, 2.05), (n, 0, 0), 0.3, 0.2); _plate_i[0] += 1
    sw = w - 2.2; sc_ = yc + n * 1.0                               # the shop
    box((xf + n * 0.04, sc_, 1.3), (0.05, sw - 0.3, 2.2), glass, "shopglass")
    box((xf + n * 0.08, sc_, 0.15), (0.12, sw - 0.2, 0.3), fmat, "shopbase")
    for k in range(1, 3): box((xf + n * 0.08, sc_ - (sw - 0.3) / 2 + k * (sw - 0.3) / 3, 1.3), (0.1, 0.08, 2.3), fmat, "shopmull")
    SHUT = ridged_material("shutter", (0.62, 0.64, 0.66, 1))
    drop = random.choice([0.35, 0.6, 0.9])
    box((xf + n * 0.14, sc_, 2.7 - drop / 2), (0.06, sw - 0.1, drop), SHUT, "shutter")
    box((xf + n * 0.2, sc_, 2.78), (0.3, sw, 0.26), SHUT, "shutterbox")
    img_plane(SHOP_SIGNS[_sign_i[0] % len(SHOP_SIGNS)], (xf + n * 0.13, sc_, 3.85), (n, 0, 0), min(sw, 4.4), min(sw, 4.4) * 0.225,
              emit=0.15); _sign_i[0] += 1
    box((xf + n * 0.07, sc_, 3.85), (0.1, min(sw, 4.4) + 0.12, min(sw, 4.4) * 0.225 + 0.12), fmat, "signframe")
    aw = material("awning", awning_col, 0.8, 0)
    o = box((xf + n * 0.6, sc_, 3.08), (1.2, sw, 0.05), aw, "awning")
    o.rotation_euler = (0, n * math.radians(14), 0)

def facade_material():
    k = random.random()
    if k < 0.4:   # yellow-brown Iranian facade brick (آجر نما)
        c = random.choice([(0.72, 0.5, 0.3, 1), (0.78, 0.58, 0.36, 1), (0.66, 0.42, 0.26, 1)])
        return tex_material("brick", c, tuple(x * 0.9 for x in c[:3]) + (1,), (0.85, 0.82, 0.75, 1)), \
               material("stonetrim", (0.88, 0.84, 0.74, 1), 0.7, 0)
    if k < 0.8:   # travertine / stone slabs (سنگ تراورتن)
        c = random.choice([(0.88, 0.83, 0.71, 1), (0.84, 0.78, 0.66, 1), (0.9, 0.88, 0.82, 1)])
        return tex_material("stone", c, tuple(x * 0.95 for x in c[:3]) + (1,), tuple(x * 0.82 for x in c[:3]) + (1,),
                            scale=1.0, bw=0.6, rh=0.4, msize=0.008, rough=0.6), \
               material("darktrim", random.choice([(0.35, 0.3, 0.26, 1), (0.6, 0.55, 0.48, 1)]), 0.6, 0)
    c = random.choice([(0.72, 0.72, 0.7, 1), (0.8, 0.76, 0.68, 1)])          # cement render, a little worn
    return material("cement", c, 0.9, 0), material("trim", tuple(min(1, x * 1.12) for x in c[:3]) + (1,), 0.7, 0)

def building(xs, sgn, y, w_, h, wall_col, shop_y=None):
    n = -sgn                                    # outward normal of the facade (toward the street)
    yc = y + w_ / 2; ww = w_ - 0.3
    WALL, TRIM = facade_material()
    FR = material("winframe", random.choice([(0.92, 0.92, 0.9, 1), (0.55, 0.56, 0.58, 1), (0.35, 0.22, 0.12, 1)]), 0.4, 0.1, 0.3)
    GLASS = material("winglass", (0.06, 0.09, 0.13, 1), 0.04, 1.0, 0.3)
    RAIL = material("rail", (0.12, 0.12, 0.13, 1), 0.4, 0.1, 0.7)
    GR = material("grille", random.choice([(0.15, 0.15, 0.16, 1), (0.85, 0.85, 0.83, 1)]), 0.45, 0, 0.6)
    is_shop = shop_y is not None and sgn < 0 and y + 1.5 < shop_y < y + w_ - 1.5
    SH = 3.4
    if is_shop:
        box((xs - 9, yc, h / 2), (6, ww, h), WALL, "bldg")
        box((xs - 3, yc, (h + SH) / 2), (6, ww, h - SH), WALL, "bldg")
        for e in (-1, 1): box((xs - 3, yc + e * (ww / 2 - 0.15), SH / 2), (6, 0.3, SH), WALL, "bldg")
    else:
        box((xs + sgn * 6, yc, h / 2), (12, ww, h), WALL, "bldg")
    for e in (-1, 1): box((xs + n * 0.06, yc + e * (ww / 2 - 0.2), h / 2), (0.14, 0.4, h), TRIM, "pilaster")
    box((xs + n * 0.1, yc, SH + 0.1), (0.2, ww, 0.25), TRIM, "band")
    box((xs + n * 0.15, yc, h - 0.15), (0.32, ww + 0.1, 0.3), TRIM, "cornice")
    for e in (-1, 1): box((xs + sgn * 6, yc + e * (ww / 2 - 0.1), h + 0.45), (12, 0.2, 0.9), TRIM, "parapet")   # flat roof, low wall
    box((xs + sgn * 0.1, yc, h + 0.45), (0.2, ww, 0.9), TRIM, "parapet"); box((xs + sgn * 11.9, yc, h + 0.45), (0.2, ww, 0.9), TRIM, "parapet")
    rooftop(xs + sgn * 6, yc, 10, ww - 1, h, random.Random(int(y * 10) + int(xs)))
    cols = max(1, int((ww - 1.0) // 2.4)); rows = max(1, int((h - SH - 1.2) // 3.2))
    y0 = yc - (cols - 1) * 2.4 / 2
    bal = random.choice([None, RAIL, "wall"]) if random.random() < 0.6 else None
    window_grid(xs, n, y0, cols, SH + 1.9, rows, wmat=WALL, fmat=FR, smat=TRIM, glass=GLASS, balcony=bal, grille=GR)
    if not is_shop:
        storefront(xs, n, yc, ww, random.choice([(0.6, 0.1, 0.08, 1), (0.1, 0.35, 0.2, 1), (0.12, 0.2, 0.45, 1),
                                                (0.75, 0.55, 0.15, 1), (0.25, 0.25, 0.27, 1)]), GLASS, FR)
    return is_shop

def shop_interior(xs, y0_, y1_):
    """a small Iranian supermarket: metal shelving with bottles, cans and packs, a lit drinks fridge, a counter with a till"""
    rnd = random.Random(11)
    SHELF = material("shelf", (0.82, 0.82, 0.8, 1), 0.45, 0, 0.5); BACK = material("shelfback", (0.6, 0.62, 0.64, 1), 0.6, 0, 0.3)
    PACKS = [material("pack", c, 0.45, 0.1) for c in [(0.85, 0.15, 0.1, 1), (0.1, 0.45, 0.8, 1), (0.95, 0.8, 0.15, 1), (0.2, 0.6, 0.3, 1),
                                                       (0.95, 0.95, 0.92, 1), (0.6, 0.25, 0.6, 1), (0.95, 0.5, 0.1, 1)]]
    BOT = [material("bottle", c, 0.08, 0.6, 0, trans=0.4) for c in [(0.2, 0.6, 0.25, 1), (0.9, 0.9, 0.95, 1), (0.6, 0.15, 0.1, 1)]]
    CAN = material("can", (0.7, 0.72, 0.74, 1), 0.25, 0.2, 0.9)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=0.28, vertices=12, location=(0, 0, 0.14)); b = bpy.context.object
    bpy.ops.mesh.primitive_cylinder_add(radius=0.015, depth=0.06, vertices=8, location=(0, 0, 0.31)); nk = bpy.context.object
    bot = joined([b, nk], "proto_bottle"); bot.data.materials.clear(); bot.data.materials.append(BOT[0]); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(radius=0.033, depth=0.12, vertices=12, location=(0, 0, 0.06)); can = bpy.context.object
    can.data.materials.append(CAN); bpy.ops.object.shade_smooth()
    pk = box((0, 0, 0.11), (0.12, 0.06, 0.22), PACKS[0], "pack", 0.004)
    for o in (bot, can, pk): o.location.z -= 100
    def inst(src, loc, mat):
        o = _link(bpy.data.objects.new(src.name, src.data)); o.location = loc
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat; return o
    units = [(y0_ + 1.0 + k * (y1_ - y0_ - 2.0) / 2) for k in range(3)]
    for k, sy in enumerate(units):
        if k == 2:                                            # the drinks fridge
            FR_ = material("fridge", (0.9, 0.9, 0.9, 1), 0.3, 0.2, 0.3)
            box((xs - 5.55, sy, 1.0), (0.6, 1.3, 2.0), FR_, "fridge", 0.02)
            box((xs - 5.22, sy, 1.05), (0.04, 1.1, 1.7), material("fridgeglass", (0.8, 0.9, 0.95, 1), 0.03, 0, trans=0.9), "fridgeglass")
            box((xs - 5.22, sy, 1.98), (0.05, 1.2, 0.12), material("fridgelight", (0.85, 0.95, 1.0, 1), 0.3, 0, emit=3.0), "fridgetop")
            for lv in range(4):
                z = 0.3 + lv * 0.42; box((xs - 5.5, sy, z - 0.01), (0.5, 1.1, 0.02), SHELF, "rack")
                for j in range(9): inst(can if lv % 2 else bot, (xs - 5.4, sy - 0.48 + j * 0.12, z), BOT[(j + lv) % 3] if lv % 2 == 0 else CAN)
            continue
        box((xs - 5.8, sy, 1.0), (0.05, 1.6, 2.0), BACK, "shelfback")
        for e in (-0.78, 0.78): box((xs - 5.55, sy + e, 1.0), (0.5, 0.04, 2.0), SHELF, "upright")
        for lv in range(5):
            z = 0.12 + lv * 0.42; box((xs - 5.55, sy, z - 0.015), (0.5, 1.56, 0.03), SHELF, "shelfboard")
            box((xs - 5.31, sy, z + 0.02), (0.02, 1.56, 0.05), PACKS[(lv + k) % 7], "pricestrip")
            if lv == 4: continue
            kind = rnd.choice(["pack", "pack", "bottle", "can"])
            j = 0; yy = sy - 0.7
            while yy < sy + 0.7:
                for d_ in (0.0, -0.14):
                    if kind == "pack": inst(pk, (xs - 5.42 + d_, yy, z), PACKS[(j // 3 + lv + k) % 7])
                    elif kind == "bottle": inst(bot, (xs - 5.42 + d_, yy, z), BOT[(j // 4) % 3])
                    else: inst(can, (xs - 5.42 + d_, yy, z), CAN)
                yy += 0.135 if kind == "pack" else 0.1; j += 1
    WOOD = material("counter", (0.3, 0.2, 0.12, 1), 0.5, 0.2)                # the counter with a till, scales and sweets
    box((xs - 2.2, y1_ - 0.9, 0.5), (1.4, 0.7, 1.0), WOOD, "counter", 0.01)
    box((xs - 2.2, y1_ - 0.9, 1.02), (1.5, 0.8, 0.04), material("countertop", (0.85, 0.84, 0.8, 1), 0.3, 0.3), "countertop")
    box((xs - 2.5, y1_ - 0.95, 1.12), (0.35, 0.3, 0.16), material("till", (0.12, 0.12, 0.13, 1), 0.4, 0.2), "till", 0.01)
    box((xs - 2.5, y1_ - 1.0, 1.3), (0.04, 0.26, 0.18), material("tillscreen", (0.3, 0.6, 0.9, 1), 0.2, 0, emit=1.5), "tillscreen")
    for j in range(4):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=0.16, vertices=16, location=(xs - 1.9 + j * 0.0, y1_ - 1.15 + j * 0.17, 1.12))
        bpy.context.object.data.materials.append(material("jar", (0.9, 0.95, 1.0, 1), 0.05, 0, trans=0.85))

def build(seed=4, shop_y=None):
    """shop_y: a shop with an open door and an interior on Ash's side (x = -3) at that y"""
    random.seed(seed)
    sc = bpy.context.scene
    ROAD = material("asphalt", (0.07, 0.07, 0.075, 1), 0.9, 0)
    def tiles():
        m = bpy.data.materials.new("pavement"); m.use_nodes = True; nt = m.node_tree
        bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.85
        tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
        br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 0.6; br.inputs["Row Height"].default_value = 0.6
        br.inputs["Color1"].default_value = (0.58, 0.56, 0.52, 1); br.inputs["Color2"].default_value = (0.5, 0.48, 0.45, 1)
        br.inputs["Mortar"].default_value = (0.3, 0.29, 0.27, 1); br.inputs["Mortar Size"].default_value = 0.012
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], bs.inputs["Base Color"])
        return m
    WALK = tiles()
    KERB = material("kerb", (0.7, 0.7, 0.68, 1), 0.8, 0)
    LINE = material("line", (0.9, 0.9, 0.85, 1), 0.6, 0)
    POLE = material("pole", (0.15, 0.16, 0.17, 1), 0.4, 0, 0.5)
    LEAF = material("leaf", (0.12, 0.35, 0.08, 1), 0.8, 0)
    BARK = material("bark", (0.2, 0.12, 0.06, 1), 0.9, 0)
    Y0, Y1 = -60, 25
    box((0, (Y0 + Y1) / 2, -0.06), (6, Y1 - Y0, 0.12), WALK)                 # sidewalk  x -3..3 (Ash at x=0)
    box((3.1, (Y0 + Y1) / 2, -0.03), (0.25, Y1 - Y0, 0.18), KERB)
    box((10.2, (Y0 + Y1) / 2, -0.1), (14, Y1 - Y0, 0.08), ROAD)               # road x 3.2..17.2
    for y in range(Y0, Y1, 6): box((10.2, y, -0.055), (0.18, 3, 0.01), LINE)
    box((17.4, (Y0 + Y1) / 2, -0.03), (0.25, Y1 - Y0, 0.18), KERB)
    box((20.5, (Y0 + Y1) / 2, -0.06), (6, Y1 - Y0, 0.12), WALK)
    COLS = [(0.75, 0.62, 0.48, 1), (0.62, 0.42, 0.33, 1), (0.82, 0.8, 0.74, 1), (0.55, 0.6, 0.62, 1), (0.7, 0.55, 0.42, 1),
            (0.85, 0.75, 0.6, 1)]
    for xs, sgn in ((-3.0, -1), (23.5, 1)):
        y = Y0
        while y < Y1:
            w_ = random.uniform(7, 12); h = random.choice([10.5, 13.5, 16.5, 16.5, 19.5])
            is_shop = building(xs, sgn, y, w_, h, random.choice(COLS), shop_y)
            if is_shop:
                yc = y + w_ / 2; ww = w_ - 0.3; SH = 3.4
                IN = material("shopwall", (0.85, 0.82, 0.74, 1), 0.8, 0)
                box((xs - 5.95, yc, SH / 2), (0.1, ww - 0.6, SH), IN); box((xs - 3, yc, SH - 0.05), (6, ww - 0.6, 0.1), IN)
                WF = material("woodfloor", (0.45, 0.28, 0.14, 1), 0.5, 0.2)
                fy0, fy1 = yc - (ww - 0.6) / 2, yc + (ww - 0.6) / 2
                hx0, hx1, hy0, hy1 = xs - 3.9, xs - 2.9, shop_y + 2.0, shop_y + 3.6      # the basement hatch
                for (ax, bx, ay, by) in ((xs - 6, hx0, fy0, fy1), (hx1, xs, fy0, fy1), (hx0, hx1, fy0, hy0), (hx0, hx1, hy1, fy1)):
                    box(((ax + bx) / 2, (ay + by) / 2, 0.01), (bx - ax, by - ay, 0.04), WF, "floor")
                DARKW = material("hatchwood", (0.22, 0.13, 0.06, 1), 0.7, 0)
                for (ax, bx, ay, by) in ((hx0 - 0.06, hx0, hy0, hy1), (hx1, hx1 + 0.06, hy0, hy1), (hx0 - 0.06, hx1 + 0.06, hy0 - 0.06, hy0),
                                         (hx0 - 0.06, hx1 + 0.06, hy1, hy1 + 0.06)):
                    box(((ax + bx) / 2, (ay + by) / 2, 0.025), (bx - ax, by - ay, 0.05), DARKW, "hatchrim")
                L_ = hy1 - hy0; cx_ = (hx0 + hx1) / 2
                lid = box((0, -L_ / 2, 0.03), (hx1 - hx0, L_, 0.05), DARKW, "hatchlid")
                for k in (0.25, 0.75):
                    bar = box((0, -L_ * k, 0.07), (hx1 - hx0 - 0.1, 0.07, 0.03), DARKW, "lidbar")
                    bpy.ops.object.select_all(action="DESELECT"); bar.select_set(True); lid.select_set(True)
                    bpy.context.view_layer.objects.active = lid; bpy.ops.object.join()
                lid.location = (cx_, hy1, 0.02); lid.rotation_euler = (math.radians(-105), 0, 0)   # hinged at the far edge, open
                CON = material("concrete", (0.32, 0.31, 0.29, 1), 0.95, 0)
                BD = -3.0                                                                         # basement floor
                box((xs - 3, yc, BD - 0.05), (6, ww - 0.6, 0.1), CON, "bfloor")
                box((xs - 3, fy0, BD / 2), (6, 0.1, -BD), CON, "bwall"); box((xs - 3, fy1, BD / 2), (6, 0.1, -BD), CON, "bwall")
                box((xs - 6, yc, BD / 2), (0.1, ww - 0.6, -BD), CON, "bwall"); box((xs, yc, BD / 2), (0.1, ww - 0.6, -BD), CON, "bwall")
                NST = 12; rise = -BD / NST; run = 0.22
                for k in range(NST):                                                              # steep steps down toward +y
                    zt = -rise * (k + 1); yy = hy0 + 0.11 + run * k
                    box(((hx0 + hx1) / 2, yy, zt + rise / 2 - 0.02), (hx1 - hx0 - 0.04, run + 0.02, 0.06), DARKW, "step")
                for e in (hx0 + 0.03, hx1 - 0.03):
                    st = box((e, hy0 + run * NST / 2, BD / 2), (0.05, 0.12, math.hypot(run * NST, -BD) + 0.2), DARKW, "stringer")
                    st.rotation_euler = (math.atan2(run * NST, -BD), 0, 0)
                CR = material("crate", (0.4, 0.3, 0.17, 1), 0.8, 0)
                for (bx_, by_, s_) in ((xs - 1.2, hy1 + 1.0, 0.7), (xs - 1.9, hy1 + 1.4, 0.5), (xs - 4.6, fy0 + 1.0, 0.8), (xs - 5.3, hy0, 0.6)):
                    box((bx_, by_, BD + s_ / 2), (s_, s_, s_), CR, "crate", bevel=0.02)
                bpy.ops.object.light_add(type="POINT", location=((hx0 + hx1) / 2 + 0.8, hy1 + 0.8, BD + 1.6)); BL = bpy.context.object
                BL.name = "basement_light"; BL.data.energy = 120; BL.data.color = (1.0, 0.45, 0.15); BL.data.shadow_soft_size = 0.1
                GL = material("shopglass", (0.7, 0.8, 0.85, 1), 0.05, 0.0, trans=0.92)
                d0, d1 = shop_y - 0.75, shop_y + 0.75; y0_, y1_ = yc - ww / 2 + 0.3, yc + ww / 2 - 0.3
                FR = material("frame", (0.12, 0.12, 0.13, 1), 0.4, 0)
                for a_, b_ in ((y0_, d0), (d1, y1_)):
                    if b_ - a_ > 0.1:
                        box((xs - 0.05, (a_ + b_) / 2, 1.55), (0.06, b_ - a_, 2.7), GL); box((xs - 0.05, (a_ + b_) / 2, 0.1), (0.15, b_ - a_, 0.2), FR)
                box((xs - 0.05, shop_y, 2.85), (0.15, 1.6, 1.1), FR)                            # over the door
                for e in (d0, d1): box((xs - 0.05, e, 1.2), (0.15, 0.08, 2.4), FR)
                aw = material("awning", (0.75, 0.1, 0.08, 1), 0.8, 0)
                a = box((xs + 0.75, yc, 3.3), (1.5, ww - 1.2, 0.06), aw, "awning"); a.rotation_euler = (0, math.radians(16), 0)
                img_plane("shop_super", (xs + 0.13, yc, 4.08), (1, 0, 0), 3.8, 0.855, emit=0.2)
                box((xs + 0.07, yc, 4.08), (0.1, 3.92, 0.97), FR, "signframe")
                box((xs + 0.2, yc, 3.55), (0.3, ww - 0.8, 0.26), ridged_material("shutter", (0.62, 0.64, 0.66, 1)), "shutterbox")
                shop_interior(xs, y0_, y1_)
                bpy.ops.object.light_add(type="AREA", location=(xs - 3, yc, SH - 0.15)); L = bpy.context.object
                L.data.energy, L.data.size, L.data.color = 350, 3, (1.0, 0.88, 0.7)
            y += w_
    WATER = material("jubwater", (0.05, 0.07, 0.07, 1), 0.05, 0.6)
    CONC = material("jubconc", (0.6, 0.59, 0.56, 1), 0.9, 0)
    box((2.8, (Y0 + Y1) / 2, -0.02), (0.36, Y1 - Y0, 0.02), WATER, "jube")                 # جوی آب along the kerb
    for e in (2.58, 3.02): box((e, (Y0 + Y1) / 2, 0.015), (0.08, Y1 - Y0, 0.06), CONC, "jubeedge")
    for y in range(Y0 + 8, Y1, 18): box((2.8, y, 0.03), (0.42, 1.2, 0.06), CONC, "jubebridge")   # little slabs to cross it
    for (yy, fn) in ((-9.0, "street_main"), (16.0, "street_alley")):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=2.9, location=(2.45, yy, 1.45)); bpy.context.object.data.materials.append(POLE)
        img_plane(fn, (2.49, yy, 2.62), (1, 0, 0), 0.9, 0.3); img_plane(fn, (2.41, yy, 2.62), (-1, 0, 0), 0.9, 0.3)
    BARK = material("bark_plane", (0.55, 0.5, 0.42, 1), 0.85, 0)                         # pale plane-tree (چنار) bark
    for y in range(Y0 + 4, Y1, 12):                                           # lamps and trees on Ash's side
        bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=5, location=(2.6, y, 2.5)); bpy.context.object.data.materials.append(POLE)
        box((2.25, y, 5.0), (0.8, 0.08, 0.08), POLE, bevel=0.02)
        box((1.85, y, 4.92), (0.45, 0.22, 0.1), material("lamp", (1, 0.95, 0.8, 1), 0.3, 0), bevel=0.03)
        ty = y + 6
        bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=4.0, location=(2.35, ty, 2.0)); bpy.context.object.data.materials.append(BARK)
        for k in range(4):                                                    # a leafy crown of several blobs
            bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(1.0, 1.4), subdivisions=3,
                                                  location=(2.3 + random.uniform(-0.7, 0.7), ty + random.uniform(-0.9, 0.9), 4.4 + random.uniform(-0.3, 1.0)))
            t_ = bpy.context.object; t_.data.materials.append(LEAF); bpy.ops.object.shade_smooth()
            d = t_.modifiers.new("d", "DISPLACE"); tx = bpy.data.textures.new("leafn", "CLOUDS"); tx.noise_scale = 0.4; d.texture = tx; d.strength = 0.25
    CARCOL = [(0.9, 0.9, 0.92, 1), (0.9, 0.9, 0.92, 1), (0.88, 0.88, 0.86, 1), (0.55, 0.57, 0.6, 1), (0.12, 0.12, 0.13, 1),
              (0.45, 0.08, 0.06, 1), (0.2, 0.28, 0.4, 1)]
    TAXI = (0.95, 0.72, 0.05, 1)
    for i, y in enumerate(range(Y0 + 7, Y1, 13)):
        car(4.4, y + random.uniform(-2, 2), TAXI if i == 2 else random.choice(CARCOL), random.choice(list(CAR_TYPES)), flip=False, seed=i,
            taxi=(i == 2))
    for i, y in enumerate(range(Y0 + 2, Y1, 17)):
        car(16.0, y, random.choice(CARCOL), random.choice(list(CAR_TYPES)), flip=True, seed=i)

    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.3, 0.52, 0.95, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    bpy.ops.object.light_add(type="SUN"); sun = bpy.context.object
    sun.data.energy = 4.0; sun.data.angle = math.radians(3); sun.rotation_euler = (math.radians(40), math.radians(15), math.radians(-60))

def skyline(seed=7, keep=(-16, 32, -64, 28)):
    """the rest of the city for aerial shots: blocks of houses around the main street (cheap boxes with window rows)"""
    random.seed(seed)
    GR = material("ground_far", (0.08, 0.08, 0.085, 1), 0.9, 0)                  # asphalt between the blocks
    hx0, hx1, hy0, hy1 = -10.0, -2.0, -6.0, 8.0                                   # leave the shop's basement open
    for (a, b, c, d) in ((-342, hx0, -370, 330), (hx1, 358, -370, 330), (hx0, hx1, -370, hy0), (hx0, hx1, hy1, 330)):
        box(((a + b) / 2, (c + d) / 2, -0.15), (b - a, d - c, 0.1), GR, "ground_far")
    PAVE = material("pave_far", (0.55, 0.53, 0.5, 1), 0.85, 0)
    def winmat(col):
        m = bpy.data.materials.new("facade_far"); m.use_nodes = True; nt = m.node_tree
        bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.8
        tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
        br.inputs["Scale"].default_value = 0.33; br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.6
        br.inputs["Mortar Size"].default_value = 0.35; br.inputs["Color1"].default_value = (0.1, 0.13, 0.17, 1)
        br.inputs["Color2"].default_value = (0.12, 0.15, 0.2, 1); br.inputs["Mortar"].default_value = col
        br.offset = 0.0
        sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; nt.links.new(sp.outputs["X"], ad.inputs[0]); nt.links.new(sp.outputs["Y"], ad.inputs[1])
        cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(ad.outputs[0], cb.inputs["X"]); nt.links.new(sp.outputs["Z"], cb.inputs["Y"])
        nt.links.new(cb.outputs[0], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], bs.inputs["Base Color"])
        br.inputs["Mortar Size"].default_value = 0.22
        return m
    MATS = [winmat(c) for c in [(0.78, 0.6, 0.4, 1), (0.7, 0.5, 0.32, 1), (0.88, 0.83, 0.71, 1), (0.84, 0.78, 0.66, 1),
                                 (0.9, 0.88, 0.82, 1), (0.74, 0.72, 0.68, 1)]]
    ROOF = material("roof_far", (0.35, 0.33, 0.31, 1), 0.8, 0)
    LEAF = material("leaf_far", (0.13, 0.33, 0.1, 1), 0.85, 0)
    for bx in range(-260, 280, 52):
        for by in range(-300, 260, 52):
            if keep[0] - 22 < bx < keep[1] + 22 and keep[2] - 22 < by < keep[3] + 22: continue
            box((bx, by, -0.05), (42, 42, 0.12), PAVE, "block")
            if random.random() < 0.12:                                   # a small park
                for k in range(6):
                    bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(3, 5), subdivisions=2,
                        location=(bx + random.uniform(-15, 15), by + random.uniform(-15, 15), 3))
                    bpy.context.object.data.materials.append(LEAF)
                continue
            for i in range(2):
                for j in range(2):
                    h = random.choice([7, 10, 13, 16, 20, 26]); w = random.uniform(14, 18); d = random.uniform(14, 18)
                    c = (bx - 10 + i * 20, by - 10 + j * 20, h / 2)
                    box(c, (w, d, h), random.choice(MATS), "far")
                    box((c[0], c[1], h + 0.25), (w + 0.4, d + 0.4, 0.5), ROOF, "farroof")
                    rooftop(c[0], c[1], w, d, h + 0.5, random.Random(bx * 1000 + by * 7 + i * 2 + j))
    mountains()

def mountains():
    """a snowy mountain range on the northern horizon (like the mountains above many Iranian cities)"""
    me = bpy.data.meshes.new("mountains"); bm = bmesh.new()
    NX, NY = 120, 24; X0, X1, Y0_, Y1_ = -2200, 2200, 1150, 1700
    rnd = random.Random(3); ph = [rnd.uniform(0, 6.3) for _ in range(6)]
    grid = []
    for j in range(NY + 1):
        row = []
        for i in range(NX + 1):
            x = X0 + (X1 - X0) * i / NX; yy = Y0_ + (Y1_ - Y0_) * j / NY; v = j / NY
            ridge = (0.55 + 0.25 * math.sin(x / 310 + ph[0]) + 0.15 * math.sin(x / 97 + ph[1]) + 0.08 * math.sin(x / 41 + ph[2]))
            z = 430 * ridge * math.sin(math.pi * min(1, v * 1.3)) ** 0.8 + 18 * math.sin(x / 23 + yy / 31 + ph[3]) * v - 20
            row.append(bm.verts.new((x, yy, z)))
        grid.append(row)
    for j in range(NY):
        for i in range(NX): bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    bm.to_mesh(me); bm.free(); o = _link(bpy.data.objects.new("mountains", me))
    for p_ in me.polygons: p_.use_smooth = True
    m = bpy.data.materials.new("mountain"); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.9
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sp.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.02; nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    mp = nt.nodes.new("ShaderNodeMath"); mp.operation = "MULTIPLY_ADD"; mp.inputs[1].default_value = 90; nt.links.new(nz.outputs["Fac"], mp.inputs[0])
    nt.links.new(sp.outputs["Z"], mp.inputs[2])
    ramp = nt.nodes.new("ShaderNodeMapRange"); ramp.inputs["From Min"].default_value = 250; ramp.inputs["From Max"].default_value = 300
    nt.links.new(mp.outputs[0], ramp.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs[6].default_value = (0.38, 0.36, 0.38, 1); mix.inputs[7].default_value = (0.92, 0.94, 0.98, 1)
    nt.links.new(ramp.outputs[0], mix.inputs[0]); nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
    me.materials.append(m)
