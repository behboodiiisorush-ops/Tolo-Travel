"""Blocky city street (reused by every blocky film).
build(box, mat) — box(name, size, loc, material, bevel=..) and mat(name, rgb, rough) come from the film script.
Front row of buildings faces the camera (-y) with its facade at y = FRONT."""
import math, random
import bpy

FRONT = 34.0


def prism(name, w, d, h, loc, m):
    """gable roof: ridge along x, width w (x), depth d (y), height h, base centred at loc"""
    x, y, z = loc
    v = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0), (-w / 2, 0, h), (w / 2, 0, h)]
    f = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, z)
    o.data.materials.append(m)
    return o


def build(box, mat, seed=7):
    rnd = random.Random(seed)
    WHITE = mat("trim", (0.9, 0.88, 0.84), 0.4)
    GLASS = mat("glass", (0.22, 0.42, 0.68), 0.06)
    DARKGLASS = mat("darkglass", (0.08, 0.12, 0.2), 0.08)
    DOOR = mat("door", (0.42, 0.24, 0.12), 0.5)
    ROOF = mat("roof", (0.62, 0.16, 0.12), 0.6)
    ROOF2 = mat("roof2", (0.22, 0.26, 0.32), 0.6)
    METAL = mat("metal", (0.55, 0.57, 0.6), 0.35)
    GRASS = mat("grass", (0.25, 0.62, 0.18), 0.8)
    LEAF = mat("leaf", (0.18, 0.55, 0.16), 0.7)
    TRUNK = mat("trunk", (0.42, 0.26, 0.12), 0.8)
    POLE = mat("pole", (0.18, 0.19, 0.21), 0.4)
    ROAD = mat("road", (0.2, 0.2, 0.23), 0.85)
    CURB = mat("curb", (0.78, 0.78, 0.76), 0.7)
    TILE = mat("tile", (0.74, 0.62, 0.48), 0.8)
    TILE2 = mat("tile2", (0.6, 0.48, 0.36), 0.8)
    WALLS = [(0.82, 0.34, 0.2), (0.92, 0.66, 0.12), (0.18, 0.45, 0.82), (0.28, 0.66, 0.32),
             (0.84, 0.36, 0.56), (0.78, 0.6, 0.4), (0.46, 0.36, 0.78), (0.72, 0.22, 0.24)]
    AWN = [((0.9, 0.15, 0.15), WHITE), ((0.1, 0.55, 0.3), WHITE), ((0.15, 0.35, 0.85), WHITE), ((0.95, 0.6, 0.1), WHITE)]

    # ---- ground: road, curbs, checker sidewalk, grass strips ----
    box("road", (90, 14, 0.2), (0, 18, -0.1), ROAD, bevel=0)
    for x in range(-42, 44, 6):
        box("stripe", (3, 0.35, 0.04), (x, 18, 0.01), WHITE, bevel=0)
    for y in (10.8, 25.2):
        box("curb", (90, 0.6, 0.35), (0, y, 0.08), CURB, bevel=0.05)
    box("walk", (90, 24, 0.2), (0, -1.0, -0.02), TILE, bevel=0)
    for x in range(-24, 25, 3):                       # checker tiles near the camera
        for y in range(-10, 11, 3):
            if (x // 3 + y // 3) % 2 == 0:
                box("t", (2.9, 2.9, 0.06), (x + 1.5, y + 1.5, 0.09), TILE2, bevel=0)
    box("walkFar", (90, 9, 0.2), (0, 29.9, -0.02), TILE, bevel=0)
    for x in (-20, 20):                               # grass beds with round-ish trees
        box("bed", (6, 2.4, 0.35), (x, 8.5, 0.1), GRASS, bevel=0.08)
        box("trunk", (0.6, 0.6, 3.2), (x, 8.5, 1.8), TRUNK, bevel=0.05)
        box("crown", (3.4, 3.4, 2.6), (x, 8.5, 4.6), LEAF, bevel=0.6)
        box("crown2", (2.4, 2.4, 1.8), (x + 0.3, 8.4, 6.2), LEAF, bevel=0.5)
    for x in (-12, 12):                               # street lamps
        box("lampPole", (0.3, 0.3, 7), (x, 10, 3.5), POLE, bevel=0.05)
        box("lampArm", (1.6, 0.25, 0.25), (x + 0.7 * (1 if x < 0 else -1), 10, 7), POLE, bevel=0.05)
        box("lampHead", (0.9, 0.6, 0.35), (x + 1.4 * (1 if x < 0 else -1), 10, 6.85), mat("lampglass", (1, 0.95, 0.75), 0.2, 2.0), bevel=0.1)
    for x in (-6, 6):                                 # benches
        box("benchSeat", (3.2, 0.9, 0.18), (x, 9.0, 0.9), DOOR, bevel=0.05)
        box("benchBack", (3.2, 0.18, 0.8), (x, 9.4, 1.4), DOOR, bevel=0.05)
        for lx in (-1.3, 1.3):
            box("benchLeg", (0.18, 0.8, 0.85), (x + lx, 9.0, 0.42), POLE, bevel=0.03)

    # ---- far sidewalk furniture ----
    for x in (-27, -9, 9, 27):
        box("planter", (2.2, 1.2, 0.9), (x, 31.5, 0.45), mat("planter", (0.6, 0.6, 0.62), 0.7), bevel=0.08)
        box("bush", (2.0, 1.0, 1.0), (x, 31.5, 1.3), LEAF, bevel=0.35)

    def window(x, z, w=1.4, h=1.7, shutters=None):
        box("winFrame", (w + 0.3, 0.3, h + 0.3), (x, FRONT - 0.1, z), WHITE, bevel=0.04)
        box("winGlass", (w, 0.3, h), (x, FRONT - 0.04, z), GLASS, bevel=0)
        box("winBar", (0.12, 0.34, h), (x, FRONT - 0.08, z), WHITE, bevel=0)
        box("winSill", (w + 0.6, 0.5, 0.18), (x, FRONT - 0.28, z - h / 2 - 0.18), WHITE, bevel=0.04)
        if shutters:
            for s in (-1, 1):
                box("shutter", (0.45, 0.14, h + 0.2), (x + s * (w / 2 + 0.45), FRONT - 0.1, z), shutters, bevel=0.03)

    def shopfront(x, w, awn):
        box("shopGlass", (w - 2.6, 0.3, 2.6), (x - 0.7, FRONT - 0.05, 1.8), DARKGLASS, bevel=0)
        box("shopFrame", (w - 2.2, 0.36, 0.25), (x - 0.7, FRONT - 0.08, 3.2), WHITE, bevel=0.03)
        box("shopDoor", (1.3, 0.3, 2.6), (x + w / 2 - 1.3, FRONT - 0.05, 1.3), DARKGLASS, bevel=0)
        box("shopDoorFrame", (1.6, 0.34, 0.2), (x + w / 2 - 1.3, FRONT - 0.07, 2.7), WHITE, bevel=0)
        a, b = awn
        n = int(w / 0.8)
        for k in range(n):                       # striped awning, tilted out over the walk
            sx = x - w / 2 + (k + 0.5) * (w / n)
            am = mat("awnA%.2f" % a[0], a, 0.7) if k % 2 == 0 else b
            box("awn", (w / n + 0.01, 1.6, 0.12), (sx, FRONT - 0.75, 3.75), am, bevel=0.02,
                rot=(math.radians(-25), 0, 0))
        box("awnLip", (w, 0.1, 0.35), (x, FRONT - 1.47, 3.3), mat("awnA%.2f" % a[0], a, 0.7), bevel=0.02)

    def ledge(x, w, z, m):
        box("ledge", (w + 0.5, 0.7, 0.3), (x, FRONT - 0.2, z), m, bevel=0.05)

    # ---- the front row: (kind, width, floors) placed left to right ----
    plan = [("house", 9, 2), ("shop", 8, 4), ("tower", 9, 8), ("shop", 7, 3), ("house", 8, 2),
            ("shop", 9, 5), ("tower", 8, 7), ("house", 9, 2), ("shop", 8, 4)]
    total = sum(p[1] for p in plan) + 0.6 * (len(plan) - 1)
    x = -total / 2
    for i, (kind, w, floors) in enumerate(plan):
        cx = x + w / 2
        wall = mat("wall%d" % i, WALLS[i % len(WALLS)], 0.75)
        FH = 3.2
        if kind == "house":
            h = 1.0 + floors * FH
            box("houseBody", (w, 8, h), (cx, FRONT + 4, h / 2), wall, bevel=0.08)
            prism("roof", w + 1.0, 9.2, 3.0, (cx, FRONT + 4, h), ROOF)
            box("chimney", (0.9, 0.9, 2.4), (cx + w * 0.25, FRONT + 5.5, h + 1.8), mat("brick", (0.7, 0.3, 0.2), 0.8), bevel=0.05)
            box("door", (1.5, 0.3, 2.5), (cx, FRONT - 0.05, 1.45), DOOR, bevel=0.04)
            box("doorFrame", (1.9, 0.34, 0.25), (cx, FRONT - 0.07, 2.8), WHITE, bevel=0.03)
            box("step", (2.4, 0.9, 0.2), (cx, FRONT - 0.45, 0.1), CURB, bevel=0.03)
            box("knob", (0.15, 0.15, 0.15), (cx + 0.5, FRONT - 0.25, 1.4), METAL, bevel=0.03)
            sh = mat("shut%d" % i, (0.15, 0.45, 0.3) if i % 2 else (0.2, 0.3, 0.6), 0.6)
            for wx in (-w * 0.3, w * 0.3):
                window(cx + wx, 1.9, 1.3, 1.5, sh)
            for f in range(1, floors):
                for wx in (-w * 0.3, 0, w * 0.3):
                    window(cx + wx, 1.9 + f * FH, 1.3, 1.5, sh)
        elif kind == "shop":
            h = floors * FH + 0.6
            box("body", (w, 8, h), (cx, FRONT + 4, h / 2), wall, bevel=0.08)
            shopfront(cx, w, AWN[i % len(AWN)])
            ledge(cx, w, 4.3, WHITE)
            for f in range(1, floors):
                for k in range(3):
                    window(cx - w / 3 + k * w / 3, 1.9 + f * FH, 1.4, 1.7)
                if f == 2:                                   # a little balcony
                    box("balcony", (2.6, 1.2, 0.2), (cx, FRONT - 0.6, 0.85 + f * FH), CURB, bevel=0.04)
                    box("rail", (2.6, 0.1, 0.8), (cx, FRONT - 1.15, 1.35 + f * FH), METAL, bevel=0.02)
            ledge(cx, w, h, WHITE)
            box("parapet", (w, 8, 0.6), (cx, FRONT + 4, h + 0.3), wall, bevel=0.05)
            if rnd.random() < 0.7:
                box("ac", (1.4, 1.0, 0.9), (cx + rnd.uniform(-2, 2), FRONT + 3, h + 0.75), METAL, bevel=0.1)
        else:   # tower with bands of windows and a water tank on the roof
            h = floors * FH + 1.0
            box("body", (w, 9, h), (cx, FRONT + 4.5, h / 2), wall, bevel=0.1)
            box("lobby", (w - 2, 0.3, 3.0), (cx, FRONT - 0.05, 1.6), DARKGLASS, bevel=0)
            box("canopy", (w - 1, 1.6, 0.25), (cx, FRONT - 0.8, 3.4), WHITE, bevel=0.05)
            for f in range(1, floors):
                ledge(cx, w, 0.3 + f * FH, WHITE)
                for k in range(-1, 2):
                    window(cx + k * w / 3.2, 1.9 + f * FH, 1.6, 1.8)
            box("roofEdge", (w + 0.4, 9.4, 0.5), (cx, FRONT + 4.5, h + 0.25), WHITE, bevel=0.05)
            bpy.ops.mesh.primitive_cylinder_add(radius=1.1, depth=2.2, location=(cx - 1.5, FRONT + 5, h + 2.0))
            bpy.context.object.data.materials.append(METAL)
            for lx in (-2.3, -0.7):
                box("tankLeg", (0.2, 0.2, 1.0), (cx + lx, FRONT + 5, h + 0.75), POLE, bevel=0)
        x += w + 0.6

    # ---- skyline behind (simple, a bit hazy) ----
    for k in range(12):
        bx = -50 + k * 9 + rnd.uniform(-1, 1)
        bh = rnd.choice([28, 34, 40, 46, 52])
        c = WALLS[(k + 3) % len(WALLS)]
        hz = tuple(0.7 * v + 0.3 * t for v, t in zip(c, (0.45, 0.6, 0.85)))
        m = mat("far%d" % k, hz, 0.8)
        box("far", (8, 8, bh), (bx, FRONT + 26, bh / 2), m, bevel=0.1)
        for f in range(2, int(bh / 3.5)):
            box("farWin", (6, 0.2, 1.0), (bx, FRONT + 21.9, f * 3.5), mat("farwin", (0.75, 0.85, 1.0), 0.3), bevel=0)
