"""«پهلوانِ کوه» — a living mountain village in the morning (one set for the whole film).

x east, y north, z up. The square is at the origin, the old mulberry tree with the wooden takht on its east side;
the path from the valley comes up from the south (y -30). Flat-roofed mud-brick houses in many colours, every door
on a real hinge (build() returns the hinge empties), shutters, carpets hung over the roof edges, laundry, pots of
geraniums, a tandoor, a stream with a little stone bridge, poplars, fruit trees, terraced fields and snowy
mountains all round.
"""
import bpy, math, random
from mathutils import Vector
import props as P

rnd = random.Random(11)
WALLS = [(0.80, 0.64, 0.44), (0.87, 0.77, 0.6), (0.84, 0.67, 0.58), (0.92, 0.9, 0.84), (0.74, 0.82, 0.86),
         (0.76, 0.58, 0.4), (0.9, 0.82, 0.66)]
DOORS = [(0.08, 0.42, 0.78), (0.05, 0.6, 0.55), (0.78, 0.14, 0.14), (0.18, 0.55, 0.2), (0.95, 0.68, 0.08),
         (0.45, 0.2, 0.6), (0.9, 0.42, 0.1)]
RUGS = [((0.7, 0.08, 0.1), (0.1, 0.15, 0.45), (0.95, 0.8, 0.3)), ((0.1, 0.35, 0.6), (0.85, 0.85, 0.8), (0.7, 0.1, 0.1)),
        ((0.55, 0.12, 0.3), (0.95, 0.6, 0.15), (0.1, 0.4, 0.3)), ((0.2, 0.5, 0.2), (0.9, 0.85, 0.7), (0.6, 0.1, 0.1))]
TAKHT = Vector((3.4, 1.0, 0.0))          # the wooden platform under the mulberry tree (Kaka Gul sits here)
TREE = Vector((4.6, 2.4, 0.0))
SQUARE_R = 9.0
M = {}
SET = []


def put(o):
    SET.append(o)
    return o


def mats():
    M["mud"] = [P.mat(f"Mud wall {k}", c, 0.95) for k, c in enumerate(WALLS)]
    M["door"] = [P.mat(f"Door {k}", c, 0.5) for k, c in enumerate(DOORS)]
    M["beam"] = P.mat("Roof beam", (0.38, 0.26, 0.16), 0.8)
    M["roof"] = P.mat("Flat roof", (0.7, 0.58, 0.42), 0.95)
    M["frame"] = P.mat("Window frame", (0.93, 0.91, 0.86), 0.6)
    M["glass"] = P.mat("Window dark", (0.14, 0.2, 0.26), 0.2)
    M["ground"] = P.mat("Village ground", (0.72, 0.6, 0.44), 0.95)
    M["path"] = P.mat("Path", (0.8, 0.7, 0.54), 0.95)
    M["grass"] = P.mat("Grass", (0.42, 0.62, 0.22), 0.9)
    M["field"] = [P.mat("Field green", (0.36, 0.6, 0.2), 0.9), P.mat("Field gold", (0.86, 0.72, 0.28), 0.9),
                  P.mat("Field light", (0.6, 0.76, 0.3), 0.9)]
    M["stone"] = P.mat("Field stone", (0.62, 0.6, 0.56), 0.9)
    M["water"] = P.mat("Stream", (0.25, 0.6, 0.85), 0.15)
    M["bark"] = P.mat("Bark", (0.36, 0.25, 0.16), 0.9)
    M["leaf"] = [P.mat("Leaves", (0.25, 0.55, 0.18), 0.8), P.mat("Leaves light", (0.45, 0.68, 0.2), 0.8),
                 P.mat("Poplar", (0.55, 0.7, 0.2), 0.8)]
    M["fruit"] = P.mat("Apricots", (0.98, 0.58, 0.12), 0.5)
    M["mountain"] = [P.mat("Mountain", (0.62, 0.56, 0.46), 0.95), P.mat("Mountain far", (0.62, 0.66, 0.78), 0.95)]
    M["snow"] = P.mat("Snow", (0.97, 0.97, 1.0), 0.6)
    M["takht"] = P.mat("Takht wood", (0.5, 0.32, 0.18), 0.6)
    M["clay"] = P.mat("Clay pot", (0.72, 0.38, 0.2), 0.8)
    M["flower"] = [P.mat("Geranium red", (0.92, 0.1, 0.18), 0.6), P.mat("Geranium pink", (0.98, 0.45, 0.65), 0.6),
                   P.mat("Flower yellow", (1.0, 0.85, 0.15), 0.6)]
    M["cloth"] = [P.mat(f"Laundry {k}", c, 0.9) for k, c in enumerate(
        [(0.9, 0.2, 0.25), (0.2, 0.5, 0.85), (0.98, 0.8, 0.2), (0.3, 0.7, 0.35), (0.95, 0.95, 0.92), (0.8, 0.35, 0.7)])]
    M["rug"] = [[P.mat(f"Rug {k}-{j}", c, 0.95) for j, c in enumerate(cols)] for k, cols in enumerate(RUGS)]
    M["rope"] = P.mat("Rope", (0.85, 0.8, 0.65), 0.9)
    M["bird"] = P.mat("Bird", (0.18, 0.16, 0.16), 0.8)
    M["wood"] = P.mat("Firewood", (0.55, 0.4, 0.25), 0.9)


def hz(x, y):
    """ground height: the village shelf is flat, the land rises gently towards the hills"""
    rise = max(0.0, math.hypot(x, y * 0.9) - 24.0)
    return min(9.0, 0.006 * rise * rise)


def ground():
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=90, y_subdivisions=90, size=200, location=(0, 0, 0))
    g = bpy.context.object; g.name = "Ground"
    for v in g.data.vertices:          # gentle valley: the village shelf is flat, the land rises north / east / west
        x, y = v.co.x, v.co.y
        r = math.hypot(x, y * 0.9)
        v.co.z = hz(x, y) + (0.6 * math.sin(x * 0.15) * math.cos(y * 0.11) if r > 24 else 0.0)
        if y < -20 and abs(x) < 26:     # the valley falls away to the south (the path comes up from there)
            v.co.z -= 0.08 * (-(y + 20)) ** 1.4 * max(0.0, 1 - abs(x) / 26)
    g.data.materials.append(M["ground"])
    for p in g.data.polygons:
        p.use_smooth = True
    put(g)
    # grass patches round the edge of the square, the path to the south
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=SQUARE_R, fill_type="NGON", location=(0, 0, 0.015))
    sq = bpy.context.object; sq.name = "Square"; sq.data.materials.append(M["path"]); put(sq)
    for k in range(26):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(10.5, 20)
        x, y = r * math.cos(a), r * math.sin(a)
        if abs(x) < 2.5 and y < 0:
            continue
        put(P.box((x, y, 0.02), (rnd.uniform(2, 5), rnd.uniform(2, 5), 0.04), M["grass"], "Grass patch",
                  rot=(0, 0, math.radians(rnd.uniform(0, 90)))))
    for k in range(14):
        y = -9 - k * 2.2
        put(P.box((0.3 * math.sin(k * 0.7), y, 0.02 - max(0, -y - 20) * 0.1), (2.2, 2.4, 0.05), M["path"], "Path"))


def house(x, y, w, d, h, rot, k, name, door_side=0.0, two=False, rug=None, shutters=True):
    """Flat-roofed mud house; front faces local +y (rot deg). Returns the door hinge empty."""
    root = P.empty(name, (x, y, 0)); root.rotation_euler = (0, 0, math.radians(rot))
    mud = M["mud"][k % len(M["mud"])]
    t = 0.3
    dw, dh = 0.95, 1.95
    dx = door_side
    objs = []
    fy = d / 2
    # front wall with the door hole
    lw = (w / 2 + dx - dw / 2)
    rw = (w / 2 - dx - dw / 2)
    objs.append(P.box((-w / 2 + lw / 2, fy, h / 2), (lw, t, h), mud, name + " wall"))
    objs.append(P.box((w / 2 - rw / 2, fy, h / 2), (rw, t, h), mud, name + " wall"))
    objs.append(P.box((dx, fy, (dh + h) / 2), (dw, t, h - dh), mud, name + " wall"))
    objs.append(P.box((0, -fy, h / 2), (w, t, h), mud, name + " wall"))
    for sx in (-1, 1):
        objs.append(P.box((sx * w / 2, 0, h / 2), (t, d, h), mud, name + " wall"))
    objs.append(P.box((0, 0, h / 2), (w - 2 * t - 0.02, d - 2 * t - 0.02, h - 0.05),
                      P.mat("Room dark", (0.1, 0.08, 0.07), 0.9), name + " inside"))
    # flat roof: a mud slab with a low parapet, wooden beam ends poking out of the front
    objs.append(P.box((0, 0, h + 0.1), (w + 0.25, d + 0.25, 0.2), M["roof"], name + " roof"))
    for sx in (-1, 1):
        objs.append(P.box((sx * (w / 2 + 0.05), 0, h + 0.32), (0.15, d + 0.25, 0.25), mud, name + " parapet"))
    objs.append(P.box((0, -(d / 2 + 0.05), h + 0.32), (w + 0.25, 0.15, 0.25), mud, name + " parapet"))
    bx = -w / 2 + 0.35
    while bx < w / 2 - 0.2:
        objs.append(P.box((bx, fy + 0.22, h - 0.05), (0.12, 0.35, 0.12), M["beam"], name + " beam end"))
        bx += 0.55
    # windows: white frames, dark glass, coloured shutters (some half open)
    dcol = M["door"][(k + 2) % len(M["door"])]
    for wx in (-w / 2 + 0.8, w / 2 - 0.8):
        if abs(wx - dx) < 1.1 or w < 3.0:
            continue
        objs.append(P.box((wx, fy + 0.01, 1.5), (0.7, t + 0.04, 0.75), M["frame"], name + " window frame"))
        objs.append(P.box((wx, fy + 0.03, 1.5), (0.56, t + 0.04, 0.6), M["glass"], name + " window"))
        if shutters:
            for sx in (-1, 1):
                ang = rnd.choice((0, 15, 70, 95))
                sh = P.box((0, 0, 0), (0.32, 0.04, 0.66), dcol, name + " shutter")
                hg = P.empty(name + " shutter hinge", (wx + sx * 0.35, fy + t / 2 + 0.04, 1.5))
                hg.parent = root
                sh.parent = hg; sh.location = (-sx * 0.16, 0, 0)
                hg.rotation_euler = (0, 0, math.radians(sx * ang))
        # a pot of geraniums on the sill
        objs.append(P.cyl((wx, fy + 0.3, 1.08), (wx, fy + 0.3, 1.24), 0.1, M["clay"], name + " pot"))
        for j in range(5):
            objs.append(P.sphere((wx + rnd.uniform(-0.08, 0.08), fy + 0.3 + rnd.uniform(-0.05, 0.05), 1.3 + rnd.uniform(0, 0.08)),
                                 0.06, rnd.choice(M["flower"]), name + " flower"))
    # the door: planks + iron rings, on its hinge (opens inward; hinge on the left as seen from outside)
    objs.append(P.box((dx, fy + t / 2 + 0.04, dh + 0.06), (dw + 0.3, 0.1, 0.14), M["beam"], name + " lintel"))
    objs.append(P.box((dx, fy + 0.55, 0.06), (dw + 0.5, 0.7, 0.12), M["stone"], name + " step"))
    hinge = P.empty(name + " hinge", (dx - dw / 2 + 0.02, fy - 0.02, 0))
    hinge.parent = root
    door = P.box((dw / 2 - 0.02, 0, dh / 2), (dw - 0.04, 0.07, dh - 0.03), M["door"][k % len(M["door"])], name + " door",
                 bevel=0.01)
    door.parent = hinge
    for zz in (0.4, dh - 0.4):
        b = P.box((dw / 2 - 0.02, 0.045, zz), (dw - 0.12, 0.025, 0.08), M["beam"], name + " door brace"); b.parent = hinge
    ring = P.sphere((dw - 0.18, 0.07, 1.0), 0.035, P.mat("Iron", (0.15, 0.15, 0.16), 0.4, metal=0.8), name + " door ring")
    ring.parent = hinge
    if rug is not None:                       # a carpet hung over the roof edge: border, field, medallion (no stripes)
        cols = M["rug"][rug % len(M["rug"])]
        rx = rnd.uniform(-w / 4, w / 4)
        objs.append(P.box((rx, fy + 0.2, h - 0.62), (1.1, 0.03, 1.3), cols[0], name + " rug border"))
        objs.append(P.box((rx, fy + 0.215, h - 0.62), (0.86, 0.03, 1.06), cols[1], name + " rug field"))
        md = P.box((rx, fy + 0.23, h - 0.62), (0.34, 0.03, 0.34), cols[2], name + " rug medallion",
                   rot=(0, math.radians(45), 0))
        objs.append(md)
        for zz in (h - 0.95, h - 0.29):
            objs.append(P.box((rx, fy + 0.23, zz), (0.16, 0.03, 0.16), cols[0], name + " rug corner",
                              rot=(0, math.radians(45), 0)))
        for j in range(9):                    # fringe at the bottom
            objs.append(P.box((rx - 0.48 + j * 0.12, fy + 0.2, h - 1.32), (0.03, 0.02, 0.1), M["frame"], name + " rug fringe"))
    for o in objs:
        o.parent = root
    if two:                                   # a second, smaller storey set back on the roof
        h2 = house(0, 0, w * 0.6, d * 0.55, 2.2, 0, k + 3, name + " upper", door_side=0.0, two=False, shutters=True)
        up = bpy.data.objects[name + " upper"]
        up.parent = root
        up.location = (-w * 0.15, -d * 0.18, h + 0.2)
    SET.extend(objs)
    return hinge


def tree(x, y, s=1.0, fruit=False, kind=0):
    put(P.cyl((x, y, 0), (x, y, 2.2 * s), 0.18 * s, M["bark"], "Tree trunk", verts=10))
    for k in range(7):
        a = k * 0.9
        put(P.sphere((x + math.cos(a) * 1.0 * s * rnd.uniform(0.4, 1.0), y + math.sin(a) * 1.0 * s * rnd.uniform(0.4, 1.0),
                      (2.6 + rnd.uniform(0, 1.2)) * s), rnd.uniform(0.9, 1.4) * s, M["leaf"][kind], "Tree crown"))
    if fruit:
        for k in range(26):
            a = rnd.uniform(0, 6.28); r = rnd.uniform(0.6, 1.7) * s
            put(P.sphere((x + math.cos(a) * r, y + math.sin(a) * r, rnd.uniform(2.2, 3.8) * s), 0.09 * s, M["fruit"], "Fruit"))


def poplar(x, y, s=1.0):
    put(P.cyl((x, y, 0), (x, y, 1.2 * s), 0.12 * s, M["bark"], "Poplar trunk", verts=8))
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.9 * s, radius2=0.1, depth=7.5 * s, location=(x, y, 4.6 * s))
    c = bpy.context.object; c.name = "Poplar"; c.scale = (1, 1, 1); c.data.materials.append(M["leaf"][2])
    for p in c.data.polygons:
        p.use_smooth = True
    put(c)


def mountains():
    for k, (x, y, r, h, far) in enumerate([(-75, 120, 45, 55, 1), (15, 150, 60, 75, 1), (95, 110, 48, 60, 1), (-130, 30, 40, 45, 1),
                                           (130, 0, 42, 44, 1), (-45, 75, 22, 16, 0), (48, 72, 24, 17, 0), (-80, -60, 30, 20, 0),
                                           (85, -65, 30, 22, 0)]):
        bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=r, radius2=0, depth=h, location=(x, y, h / 2 - 2))
        m = bpy.context.object; m.name = "Mountain"
        tx = bpy.data.textures.new(f"mt{k}", "CLOUDS"); tx.noise_scale = 6
        sub = m.modifiers.new("sub", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
        dd = m.modifiers.new("disp", "DISPLACE"); dd.texture = tx; dd.strength = 3.0
        m.data.materials.append(M["mountain"][far])
        put(m)
        if far:                                 # snow caps
            bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=r * 0.33, radius2=0, depth=h * 0.33, location=(x, y, h - 2 - h * 0.165 + 0.3))
            s = bpy.context.object; s.name = "Snow cap"; s.data.materials.append(M["snow"])
            sub = s.modifiers.new("sub", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
            put(s)


def fields():
    """terraced fields stepping up the slope north-west and north-east"""
    for side in (-1, 1):
        for row in range(6):
            for col in range(4):
                x = side * (16 + col * 6.5); y = 14 + row * 4.2
                z = hz(x, y)
                put(P.box((x, y, z + 0.25), (6.0, 3.9, 0.5), M["field"][(row + col) % 3], "Terrace"))
                put(P.box((x, y - 1.95, z + 0.2), (6.0, 0.25, 0.6), M["stone"], "Terrace wall"))


def stream():
    pts = [(-30, -6), (-20, -4), (-12, -6.5), (-6, -8), (0, -9), (8, -8.5), (16, -10), (28, -12)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); a = math.degrees(math.atan2(y1 - y0, x1 - x0))
        put(P.box(((x0 + x1) / 2, (y0 + y1) / 2, 0.02), (L + 0.3, 1.4, 0.06), M["water"], "Stream", rot=(0, 0, math.radians(a))))
        for s in (-1, 1):
            for j in range(int(L)):
                u = j / L
                put(P.sphere((x0 + (x1 - x0) * u - s * 0.8 * math.sin(math.radians(a)), y0 + (y1 - y0) * u + s * 0.8 * math.cos(math.radians(a)), 0.05),
                             rnd.uniform(0.15, 0.3), M["stone"], "Stream stone", scale=(1, 1, 0.5)))
    # the little stone bridge where the path crosses
    put(P.box((0.2, -9.0, 0.22), (2.4, 2.2, 0.25), M["stone"], "Bridge"))
    for sx in (-1.15, 1.35):
        put(P.box((sx, -9.0, 0.5), (0.2, 2.2, 0.35), M["stone"], "Bridge wall"))
    for k in range(6):
        poplar(-14 + k * 5.5 + rnd.uniform(-1, 1), -11.5 + rnd.uniform(-0.8, 0.8), rnd.uniform(0.9, 1.15))


def takht():
    """the raised wooden platform under the mulberry tree, a red carpet and cushions on it"""
    x, y = TAKHT.x, TAKHT.y
    put(P.box((x, y, 0.42), (2.2, 1.6, 0.1), M["takht"], "Takht"))
    for sx in (-1, 1):
        for sy in (-1, 1):
            put(P.box((x + sx * 1.0, y + sy * 0.7, 0.2), (0.12, 0.12, 0.4), M["takht"], "Takht leg"))
    cols = M["rug"][0]
    put(P.box((x, y, 0.48), (2.0, 1.4, 0.03), cols[0], "Takht carpet"))
    put(P.box((x, y, 0.495), (1.6, 1.0, 0.02), cols[1], "Takht carpet middle"))
    put(P.box((x, y, 0.505), (0.6, 0.4, 0.02), cols[2], "Takht carpet medallion"))
    for k in range(3):
        put(P.box((x - 0.8 + k * 0.8, y + 0.65, 0.62), (0.55, 0.2, 0.3), M["rug"][1][k % 3], "Cushion", bevel=0.05))
    # a teapot and two glasses
    put(P.sphere((x + 0.5, y - 0.2, 0.58), 0.09, P.mat("Teapot", (0.85, 0.85, 0.88), 0.2, metal=0.6), "Teapot"))
    for gx in (0.25, 0.35):
        put(P.cyl((x + gx, y - 0.35, 0.51), (x + gx, y - 0.35, 0.6), 0.025, P.mat("Tea glass", (0.7, 0.25, 0.1), 0.1), "Tea glass"))
    # the old mulberry tree
    tx, ty = TREE.x, TREE.y
    put(P.cyl((tx, ty, 0), (tx + 0.2, ty, 3.0), 0.42, M["bark"], "Mulberry trunk", verts=14))
    for a, l in ((40, 2.4), (150, 2.6), (260, 2.2)):
        ar = math.radians(a)
        put(P.cyl((tx, ty, 2.4), (tx + math.cos(ar) * l, ty + math.sin(ar) * l, 3.8), 0.18, M["bark"], "Mulberry branch", verts=8))
    for k in range(16):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.5, 3.2)
        put(P.sphere((tx + math.cos(a) * r, ty + math.sin(a) * r, rnd.uniform(3.6, 5.6)), rnd.uniform(1.2, 1.9),
                     M["leaf"][k % 2], "Mulberry crown"))


def props_around():
    # a tandoor, firewood, clay jars, laundry lines, sacks
    put(P.cyl((-4.5, 5.6, 0), (-4.5, 5.6, 0.75), 0.55, M["clay"], "Tandoor", verts=20))
    put(P.sphere((-4.5, 5.6, 0.75), 0.55, M["clay"], "Tandoor top", scale=(1, 1, 0.45)))
    for k in range(18):
        put(P.cyl((-6.8 + (k % 6) * 0.13, 4.4, 0.1 + (k // 6) * 0.15), (-6.8 + (k % 6) * 0.13, 5.3, 0.1 + (k // 6) * 0.15),
                  0.07, M["wood"], "Firewood", verts=8))
    for k, (x, y) in enumerate(((-2.8, 6.4), (-2.2, 6.6), (6.6, -3.4), (7.0, -3.0), (-7.4, -2.6))):
        put(P.sphere((x, y, 0.35), 0.35, M["clay"], "Jar", scale=(1, 1, 1.25)))
    for (a, b) in (((-7.5, 7.5, 2.0), (-2.5, 9.5, 2.0)), ((5.5, 8.6, 2.1), (9.5, 6.2, 2.1))):
        a, b = Vector(a), Vector(b)
        put(P.cyl(a, b, 0.008, M["rope"], "Laundry line", verts=6))
        for k in range(6):
            p = a.lerp(b, 0.1 + k * 0.15)
            dvec = (b - a).normalized()
            o = put(P.box((p.x, p.y, p.z - 0.32), (0.45, 0.02, 0.6), M["cloth"][k % 6], "Laundry",
                          rot=(0, 0, math.atan2(dvec.y, dvec.x))))
            o["sway"] = k
        for e in (a, b):
            put(P.cyl((e.x, e.y, 0), (e.x, e.y, e.z + 0.1), 0.05, M["beam"], "Laundry pole", verts=8))


def birds(n=14):
    """small dark birds circling over the village (animated by the film script)"""
    out = []
    for k in range(n):
        root = P.empty(f"Bird {k}")
        for s in (-1, 1):
            w = P.box((s * 0.12, 0, 0), (0.22, 0.06, 0.01), M["bird"], f"Bird {k} wing")
            w.rotation_euler = (0, math.radians(s * 20), 0)
            w.parent = root
        b = P.sphere((0, 0, 0), 0.05, M["bird"], f"Bird {k} body", scale=(0.7, 1.4, 0.7)); b.parent = root
        out.append(root)
    return out


HOUSES = [   # (x, y, w, d, h, facing deg, colour, name, door x, two storeys, rug)
    (-7.0, 9.0, 5.2, 4.4, 3.0, 200, 0, "H_N1", 0.6, True, 0),
    (0.0, 11.5, 4.6, 4.2, 2.9, 180, 1, "H_N2", -0.5, False, 1),
    (7.4, 10.0, 5.0, 4.4, 3.1, 155, 2, "H_N3", 0.4, True, None),
    (-11.0, 1.5, 4.8, 4.4, 2.9, 268, 3, "H_W1", 0.0, False, 2),
    (-10.0, -5.0, 4.4, 4.0, 2.8, 300, 4, "H_W2", 0.5, False, None),
    (11.5, 2.0, 5.0, 4.4, 3.0, 90, 5, "H_E1", -0.4, True, 3),
    (10.5, -5.5, 4.4, 4.0, 2.8, 60, 6, "H_E2", 0.3, False, 1),
    (-15.0, 13.0, 5.0, 4.4, 3.0, 220, 2, "H_F1", 0.0, True, None),
    (15.0, 14.0, 5.0, 4.4, 3.0, 140, 0, "H_F2", 0.0, False, 2),
    (-19.0, 4.0, 4.6, 4.2, 2.8, 270, 5, "H_F3", 0.0, False, None),
    (20.0, 4.0, 4.6, 4.2, 2.8, 90, 3, "H_F4", 0.0, True, None),
    (-3.5, 18.0, 4.8, 4.4, 3.0, 180, 6, "H_F5", 0.0, True, 3),
    (6.0, 19.0, 4.6, 4.2, 2.9, 175, 4, "H_F6", 0.0, False, None),
]


def build():
    mats()
    ground()
    doors = {}
    for (x, y, w, d, h, rot, k, name, dx, two, rug) in HOUSES:
        z = hz(x, y)
        doors[name] = house(x, y, w, d, h, rot, k, name, dx, two, rug)
        bpy.data.objects[name].location.z = z
    takht()
    props_around()
    stream()
    fields()
    mountains()
    for (x, y, s, fr_) in ((-5.5, 13.5, 1.0, True), (9.8, 13.0, 1.1, True), (-13.5, 8.0, 0.9, False), (13.5, 9.0, 1.0, True),
                           (-14.0, -9.0, 1.0, True), (14.0, -10.0, 0.9, False), (-22, 12, 1.2, True), (22, 12, 1.1, True)):
        tree(x, y, s, fr_, 1 if fr_ else 0)
    for k in range(8):
        poplar(-24 + k * 1.4, 22 + rnd.uniform(-0.5, 0.5), rnd.uniform(1.0, 1.3))
        poplar(16 + k * 1.4, 21 + rnd.uniform(-0.5, 0.5), rnd.uniform(1.0, 1.3))
    return dict(doors=doors, birds=birds(), set=SET)
