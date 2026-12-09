# The daytime city street used by the Ash films (no signs, flags or logos).
# Realistic shapes: cars with curved bodies, glass, wheels and lights; buildings with framed windows,
# sills, balconies, shopfronts with awnings, cornices and pitched roofs.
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
    "suv":   ([(0, .42), (0, .78), (.12, .96), (.95, 1.08), (4.3, 1.12), (4.55, 1.05), (4.6, .85), (4.6, .42), (3.95, .34), (.7, .34)],
              [(.98, 1.08), (1.6, 1.72), (4.3, 1.74), (4.52, 1.1)], 1.92, (0.9, 3.7), .4),
}
def car(x, y, col, kind="sedan", flip=False, seed=0):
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
def window_grid(xf, n, y0, cols, z0, rows, dx=2.4, dz=3.2, wmat=None, fmat=None, smat=None, glass=None, balcony=None):
    """a grid of framed windows on a facade at x = xf whose outward normal is n (+1 / -1)"""
    parts = []
    W, H = 1.15, 1.6
    cx, cz = 0.0, 0.0
    parts.append(box((xf + n * 0.03, y0, z0), (0.04, W, H), glass, "pane"))
    parts.append(box((xf + n * 0.06, y0, z0), (0.05, 0.06, H), fmat, "mullion"))
    for dy in (-W / 2, W / 2): parts.append(box((xf + n * 0.07, y0 + dy, z0), (0.1, 0.1, H + 0.1), fmat, "frame"))
    parts.append(box((xf + n * 0.07, y0, z0 + H / 2), (0.1, W + 0.1, 0.1), fmat, "frame"))
    parts.append(box((xf + n * 0.11, y0, z0 - H / 2 - 0.05), (0.2, W + 0.3, 0.08), smat, "sill"))
    parts.append(box((xf + n * 0.05, y0, z0 + H / 2 + 0.16), (0.08, W + 0.36, 0.14), smat, "lintel"))
    if balcony is not None:
        parts.append(box((xf + n * 0.55, y0, z0 - H / 2 - 0.12), (1.1, W + 0.9, 0.14), smat, "balcony"))
        parts.append(box((xf + n * 1.08, y0, z0 - H / 2 + 0.4), (0.04, W + 0.9, 0.9), balcony, "rail"))
        for e in (-1, 1): parts.append(box((xf + n * 0.58, y0 + e * (W + 0.9) / 2, z0 - H / 2 + 0.4), (1.05, 0.04, 0.9), balcony, "rail"))
        parts.append(box((xf + n * 1.08, y0, z0 - H / 2 + 0.86), (0.07, W + 0.95, 0.05), fmat, "handrail"))
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = "windows"
    a = o.modifiers.new("cols", "ARRAY"); a.count = cols; a.use_relative_offset = False; a.use_constant_offset = True
    a.constant_offset_displace = (0, dx, 0)
    b = o.modifiers.new("rows", "ARRAY"); b.count = rows; b.use_relative_offset = False; b.use_constant_offset = True
    b.constant_offset_displace = (0, 0, dz)
    return o

def storefront(xf, n, yc, w, awning_col, glass, fmat):
    """ground floor: big shop windows, a door, an awning (no signs)"""
    box((xf + n * 0.04, yc, 1.45), (0.05, w - 1.4, 2.5), glass, "shopglass")
    box((xf + n * 0.08, yc, 0.15), (0.12, w - 1.3, 0.3), fmat, "shopbase")
    box((xf + n * 0.08, yc, 2.75), (0.14, w - 1.3, 0.14), fmat, "shoptop")
    for k in range(1, 4): box((xf + n * 0.08, yc - (w - 1.4) / 2 + k * (w - 1.4) / 4, 1.45), (0.1, 0.08, 2.6), fmat, "shopmull")
    aw = material("awning", awning_col, 0.8, 0)
    o = box((xf + n * 0.75, yc, 3.05), (1.5, w - 1.2, 0.06), aw, "awning")
    o.rotation_euler = (0, n * math.radians(16), 0)
    box((xf + n * 1.5, yc, 2.82), (0.03, w - 1.2, 0.3), aw, "valance")

def building(xs, sgn, y, w_, h, wall_col, shop_y=None):
    n = -sgn                                    # outward normal of the facade (toward the street)
    yc = y + w_ / 2; ww = w_ - 0.3
    WALL = material("wall", wall_col, 0.85, 0)
    TRIM = material("trim", tuple(min(1, c * 1.18) for c in wall_col[:3]) + (1,), 0.7, 0)
    FR = material("winframe", random.choice([(0.92, 0.92, 0.9, 1), (0.15, 0.15, 0.16, 1), (0.35, 0.22, 0.12, 1)]), 0.5, 0.1)
    GLASS = material("winglass", (0.06, 0.09, 0.13, 1), 0.04, 1.0, 0.3)
    RAIL = material("rail", (0.75, 0.85, 0.9, 1), 0.05, 0.3, trans=0.85)
    is_shop = shop_y is not None and sgn < 0 and y + 1.5 < shop_y < y + w_ - 1.5
    SH = 3.4
    if is_shop:
        box((xs - 9, yc, h / 2), (6, ww, h), WALL, "bldg")
        box((xs - 3, yc, (h + SH) / 2), (6, ww, h - SH), WALL, "bldg")
        for e in (-1, 1): box((xs - 3, yc + e * (ww / 2 - 0.15), SH / 2), (6, 0.3, SH), WALL, "bldg")
    else:
        box((xs + sgn * 6, yc, h / 2), (12, ww, h), WALL, "bldg")
    # pilasters at the corners, a band over the ground floor, a cornice on top
    for e in (-1, 1): box((xs + n * 0.06, yc + e * (ww / 2 - 0.2), h / 2), (0.14, 0.4, h), TRIM, "pilaster")
    box((xs + n * 0.1, yc, SH + 0.1), (0.2, ww, 0.25), TRIM, "band")
    box((xs + n * 0.15, yc, h - 0.15), (0.32, ww + 0.1, 0.3), TRIM, "cornice")
    box((xs + sgn * 6, yc, h + 0.4), (12.1, ww, 0.8), WALL, "parapet") if h > 9 else None
    if h <= 9:                                                              # a pitched roof on low houses
        ROOF = material("rooftiles", (0.45, 0.16, 0.08, 1), 0.7, 0)
        me = bpy.data.meshes.new("roof"); bm = bmesh.new()
        x0, x1 = xs - 0.4 * sgn * -1 * -1, xs + sgn * 12.3
        lo, hi = min(xs + n * 0.4, x1), max(xs + n * 0.4, x1); mid = (lo + hi) / 2
        vs = []
        for yy in (yc - ww / 2 - 0.3, yc + ww / 2 + 0.3):
            vs.append([bm.verts.new((lo, yy, h)), bm.verts.new((mid, yy, h + 3.2)), bm.verts.new((hi, yy, h))])
        bm.faces.new(vs[0][::-1]); bm.faces.new(vs[1])
        for i in range(3):
            j = (i + 1) % 3; bm.faces.new((vs[0][i], vs[0][j], vs[1][j], vs[1][i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        _link(bpy.data.objects.new("roof", me)); me.materials.append(ROOF)
    # upper floor windows
    cols = max(1, int((ww - 1.0) // 2.4)); rows = max(1, int((h - SH - 1.2) // 3.2))
    y0 = yc - (cols - 1) * 2.4 / 2
    bal = RAIL if random.random() < 0.45 else None
    window_grid(xs, n, y0, cols, SH + 1.9, rows, wmat=WALL, fmat=FR, smat=TRIM, glass=GLASS, balcony=bal)
    if not is_shop:
        storefront(xs, n, yc, ww, random.choice([(0.6, 0.1, 0.08, 1), (0.1, 0.35, 0.2, 1), (0.12, 0.2, 0.45, 1),
                                                (0.75, 0.55, 0.15, 1), (0.25, 0.25, 0.27, 1)]), GLASS, FR)
    return is_shop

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
            w_ = random.uniform(7, 12); h = random.choice([8, 12, 15, 18, 21]) + 0.0
            if h == 8: h = 7.0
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
                for k in range(3):                                                              # shelves with goods
                    sy = y0_ + 0.8 + k * (y1_ - y0_ - 1.6) / 2
                    box((xs - 5.5, sy, 1.0), (0.6, 1.6, 2.0), material("shelf", (0.55, 0.38, 0.2, 1), 0.6, 0))
                    for j in range(4):
                        box((xs - 5.15, sy - 0.6 + j * 0.4, 0.5 + (j % 3) * 0.55), (0.25, 0.3, 0.3),
                            material("goods", random.choice([(0.8, 0.2, 0.1, 1), (0.1, 0.5, 0.8, 1), (0.9, 0.8, 0.2, 1), (0.2, 0.6, 0.3, 1)]), 0.5, 0))
                box((xs - 2.2, y1_ - 0.9, 0.5), (1.4, 0.7, 1.0), material("counter", (0.3, 0.2, 0.12, 1), 0.5, 0.2))
                bpy.ops.object.light_add(type="AREA", location=(xs - 3, yc, SH - 0.15)); L = bpy.context.object
                L.data.energy, L.data.size, L.data.color = 350, 3, (1.0, 0.88, 0.7)
            y += w_
    for y in range(Y0 + 4, Y1, 12):                                           # lamps and trees on Ash's side
        bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=5, location=(2.6, y, 2.5)); bpy.context.object.data.materials.append(POLE)
        box((2.25, y, 5.0), (0.8, 0.08, 0.08), POLE, bevel=0.02)
        box((1.85, y, 4.92), (0.45, 0.22, 0.1), material("lamp", (1, 0.95, 0.8, 1), 0.3, 0), bevel=0.03)
        ty = y + 6
        bpy.ops.mesh.primitive_cylinder_add(radius=0.11, depth=2.8, location=(2.4, ty, 1.4)); bpy.context.object.data.materials.append(BARK)
        for k in range(4):                                                    # a leafy crown of several blobs
            bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.8, 1.1), subdivisions=3,
                                                  location=(2.4 + random.uniform(-0.5, 0.5), ty + random.uniform(-0.5, 0.5), 3.3 + random.uniform(-0.2, 0.6)))
            t_ = bpy.context.object; t_.data.materials.append(LEAF); bpy.ops.object.shade_smooth()
            d = t_.modifiers.new("d", "DISPLACE"); tx = bpy.data.textures.new("leafn", "CLOUDS"); tx.noise_scale = 0.4; d.texture = tx; d.strength = 0.25
    CARCOL = [(0.6, 0.05, 0.05, 1), (0.85, 0.85, 0.85, 1), (0.1, 0.25, 0.45, 1), (0.15, 0.15, 0.15, 1), (0.55, 0.57, 0.6, 1),
              (0.9, 0.9, 0.92, 1)]
    for i, y in enumerate(range(Y0 + 7, Y1, 13)):
        car(4.4, y + random.uniform(-2, 2), random.choice(CARCOL), random.choice(list(CAR_TYPES)), flip=False, seed=i)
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
    box((8, -20, -0.15), (700, 700, 0.1), GR, "ground_far")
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
    MATS = [winmat(c) for c in [(0.75, 0.62, 0.48, 1), (0.62, 0.42, 0.33, 1), (0.82, 0.8, 0.74, 1), (0.55, 0.6, 0.62, 1),
                                 (0.85, 0.75, 0.6, 1), (0.7, 0.55, 0.42, 1)]]
    ROOF = material("roof_far", (0.35, 0.33, 0.31, 1), 0.8, 0)
    LEAF = material("leaf_far", (0.13, 0.33, 0.1, 1), 0.85, 0)
    for bx in range(-260, 280, 52):
        for by in range(-300, 260, 52):
            if keep[0] - 40 < bx < keep[1] + 20 and keep[2] - 40 < by < keep[3] + 20: continue
            box((bx, by, -0.05), (42, 42, 0.12), PAVE, "block")
            for k in range(4):                                           # cars parked along the block
                car(bx - 23 + (k % 2) * 46, by + random.uniform(-15, 15), random.choice([(0.6, 0.05, 0.05, 1), (0.85, 0.85, 0.85, 1),
                    (0.1, 0.25, 0.45, 1), (0.15, 0.15, 0.15, 1)]), random.choice(list(CAR_TYPES)), flip=k % 2 == 1, seed=k) if random.random() < 0.3 else None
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
