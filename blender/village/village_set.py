"""«روستای مه» — the village (one set for the whole film).

x east, y north, ground z = 0.
    road     dirt track from the south (y -40) up to the square (x≈0).
    square   y -4..12 around the well at WELL; Kazemi's woodpile just north of it.
    houses   stone houses round the square, doors facing it (H_W, H_E, H_E2, H_N1, H_N2) + far ones in the fog.
    bell     a wooden bell frame at the north end (y 18).
    barn     plank barn south-west, x -14..-6.5, y -18..-10, door in its east wall (y -15..-13) — the gaps between the
             planks let the grey daylight in.
"""
import bpy, math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vl as F
from mathutils import Vector, Matrix

WELL = (-4.2, 3.6)
CHOP = (1.6, 7.4)               # the stump where Kazemi chops (he faces north, his back to the road)
BARN = dict(x0=-14.0, x1=-6.5, y0=-18.0, y1=-10.0, h=3.6, door=(-15.0, -13.0))
BELL = (0.5, 19.0)
rnd = random.Random(7)


def m_all():
    M = {}
    M["stone"] = F.pbr("Stone_wall", "stacked_stone_wall", 2.2, tint=(0.82, 0.8, 0.76))
    M["stone2"] = F.pbr("Stone_wall2", "rustic_stone_wall", 2.0, tint=(0.8, 0.78, 0.74))
    M["plaster"] = F.pbr("Mossy_plaster", "worn_mossy_plasterwall", 2.5, tint=(0.8, 0.78, 0.72))
    M["roof"] = F.pbr("Roof_slate", "roof_slates_02", 2.0, tint=(0.6, 0.6, 0.62))
    M["planks"] = F.pbr("Planks", "weathered_planks", 1.6, tint=(0.8, 0.75, 0.68))
    M["planks2"] = F.pbr("Planks2", "worn_planks", 1.6, tint=(0.75, 0.7, 0.64))
    M["door"] = F.pbr("Door_wood", "old_planks_02", 1.2, tint=(0.62, 0.55, 0.48))
    M["mud"] = F.pbr("Ground_mud", "brown_mud_leaves_01", 3.0, tint=(0.75, 0.72, 0.66), bump=0.8)
    M["road"] = F.pbr("Road_mud", "dirt_floor", 2.5, tint=(0.42, 0.4, 0.36), bump=0.9, rough_mul=0.75)
    M["barnfloor"] = F.pbr("Barn_floor", "dirt_floor", 2.0, tint=(0.75, 0.7, 0.62))
    M["dark"] = F.mat("Interior_dark", (0.02, 0.018, 0.016), rough=1.0)
    M["beam"] = F.pbr("Beam_wood", "wood_planks_dirt", 1.0, tint=(0.6, 0.52, 0.44))
    M["hay"] = F.noise_bump(F.grime(F.mat("Hay", (0.62, 0.52, 0.3), rough=0.95), (0.38, 0.3, 0.16), 4.0, 0.5), 30.0, 0.6)
    M["iron"] = F.mat("Iron", (0.12, 0.11, 0.1), rough=0.6, metal=0.8)
    M["bronze"] = F.grime(F.mat("Bell_bronze", (0.42, 0.3, 0.16), rough=0.45, metal=1.0), (0.18, 0.24, 0.2), 3.0, 0.5)
    M["glass"] = F.mat("Window_dark", (0.03, 0.035, 0.04), rough=0.15)
    return M


def ground(M):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=140, location=(0, 0, 0))
    g = bpy.context.object; g.name = "Ground"
    tx = bpy.data.textures.new("ground_undul", "CLOUDS"); tx.noise_scale = 6.0
    d = g.modifiers.new("disp", "DISPLACE"); d.texture = tx; d.strength = 0.25; d.mid_level = 0.5
    d.texture_coords = "GLOBAL"
    # keep the road and the square flat: weight by distance (vertex group)
    vg = g.vertex_groups.new(name="rough")
    for v in g.data.vertices:
        x, y = v.co.x, v.co.y
        near_sq = math.hypot(x - 0, (y - 4) * 0.8) < 13
        near_rd = abs(x) < 4.5 and y < 0
        near_barn = BARN["x0"] - 3 < x < BARN["x1"] + 7 and BARN["y0"] - 3 < y < BARN["y1"] + 3
        vg.add([v.index], 0.0 if (near_sq or near_rd or near_barn) else 1.0, "REPLACE")
    d.vertex_group = "rough"
    g.data.materials.append(M["mud"])
    for p in g.data.polygons:
        p.use_smooth = True
    # the road (a slightly raised muddy strip) and the square
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=4, y_subdivisions=60, size=1, location=(0, -22, 0.012))
    r = bpy.context.object; r.name = "Road"; r.scale = (3.6, 44, 1)
    bpy.ops.object.transform_apply(scale=True)
    r.data.materials.append(M["road"])
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=11.5, fill_type="NGON", location=(0, 4.5, 0.01))
    s = bpy.context.object; s.name = "Square"; s.scale = (1.0, 0.85, 1)
    s.data.materials.append(M["road"])
    # a path to the barn door
    p = F.plane((-3.5, -14.0, 0.011), (7.5, 2.6), M["road"], name="BarnPath", rot=(0, 0, -8))


def prism(name, pts, depth, m, loc=(0, 0, 0), axis="y"):
    """A flat polygon pts [(u, z)] extruded `depth` (centred) along axis y (u = x) or x (u = y)."""
    me = bpy.data.meshes.new(name)
    n = len(pts)
    vs = []
    for s in (-depth / 2, depth / 2):
        for u, z in pts:
            vs.append((u, s, z) if axis == "y" else (s, u, z))
    fs = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    me.from_pydata(vs, [], fs); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.data.materials.append(m)
    return o


def house(M, x, y, w, d, h, rot, wall="stone", name="H", door=True, lit=False):
    """A stone house: walls (box shell), a dark interior, a gable slate roof, small shuttered windows and a wooden
    door on a hinge in the front wall. rot: the way the front faces (deg, 0 = +Y). Returns the door hinge empty."""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    root.location = (x, y, 0); root.rotation_euler = (0, 0, math.radians(rot))
    objs = []
    t = 0.35
    dw, dh = 1.0, 2.05
    # front wall (+y local) with a door hole in the middle
    fy = d / 2
    objs.append(F.box((-(w / 2 + dw / 2) / 2 - dw / 4 + dw / 4, fy, h / 2), (w / 2 - dw / 2, t, h), M[wall]))
    objs[-1].location.x = -(w / 4 + dw / 4)
    objs.append(F.box((w / 4 + dw / 4, fy, h / 2), (w / 2 - dw / 2, t, h), M[wall]))
    objs.append(F.box((0, fy, (dh + h) / 2), (dw, t, h - dh), M[wall]))
    objs.append(F.box((0, -fy, h / 2), (w, t, h), M[wall]))
    objs.append(F.box((-w / 2, 0, h / 2), (t, d, h), M[wall]))
    objs.append(F.box((w / 2, 0, h / 2), (t, d, h), M[wall]))
    # gables
    rh0 = w * 0.28
    for sy in (fy, -fy):
        objs.append(prism(name + "_gable", [(-w / 2, h), (w / 2, h), (0, h + rh0)], t, M[wall], loc=(0, sy, 0)))
    # inside: dark box so the open door shows a black room
    objs.append(F.box((0, 0, h / 2), (w - 2 * t - 0.02, d - 2 * t - 0.02, h - 0.02), M["dark"], name=name + "_in"))
    # roof: two slabs
    rh = rh0
    ang = math.atan2(rh, w / 2)
    L = math.hypot(w / 2, rh) + 0.45
    for s in (-1, 1):
        r = F.box((s * w / 4, 0, h + rh / 2 + 0.02), (L, d + 0.7, 0.14), M["roof"], name=name + "_roof",
                  rot=(0, s * math.degrees(ang), 0))
        objs.append(r)
    # windows (dark glass + closed/ajar shutters) on the front
    for wx in (-w / 2 + 0.9, w / 2 - 0.9):
        if abs(wx) < dw:
            continue
        objs.append(F.box((wx, fy + 0.01, 1.55), (0.6, t + 0.02, 0.7), M["glass"]))
        for k, sx in enumerate((-0.33, 0.33)):
            ajar = rnd.uniform(0, 25)
            sh = F.box((wx + sx, fy + t / 2 + 0.04, 1.55), (0.32, 0.04, 0.74), M["door"], name=name + "_shutter",
                       rot=(0, 0, (ajar if sx > 0 else -ajar)))
            objs.append(sh)
        objs.append(F.box((wx, fy + t / 2 + 0.06, 1.17), (0.85, 0.12, 0.08), M["beam"]))
    # a lintel beam over the door + step stone
    objs.append(F.box((0, fy + t / 2 + 0.03, dh + 0.08), (dw + 0.4, 0.14, 0.16), M["beam"]))
    objs.append(F.box((0, fy + 0.45, 0.06), (dw + 0.3, 0.5, 0.12), M["stone2"]))
    for o in objs:
        o.parent = root
    # the door on its hinge (hinge on the left as seen from outside)
    hinge = bpy.data.objects.new(name + "_hinge", None); bpy.context.scene.collection.objects.link(hinge)
    hinge.parent = root
    hinge.location = (-dw / 2 + 0.03, fy - t / 2 + 0.06, 0)
    if door:
        dr = F.box((dw / 2 - 0.03, 0.0, dh / 2), (dw - 0.06, 0.07, dh - 0.04), M["door"], name=name + "_door")
        dr.parent = hinge
        for zz in (0.35, dh - 0.35):
            b = F.box((dw / 2 - 0.03, 0.045, zz), (dw - 0.12, 0.03, 0.12), M["beam"], name=name + "_doorbrace")
            b.parent = hinge
        k = F.sphere((dw - 0.15, 0.08, 1.0), 0.035, M["iron"], name=name + "_knob"); k.parent = hinge
    bpy.context.view_layer.update()
    return hinge


def well(M):
    x, y = WELL
    outer = F.cyl((x, y, 0.42), 0.95, 0.84, M["stone"], name="Well", verts=40)
    F.cyl((x, y, 0.45), 0.72, 0.86, M["dark"], name="Well_hole", verts=40)
    F.cyl((x, y, 0.86), 1.0, 0.08, M["stone2"], name="Well_rim", verts=40)
    for sx in (-0.85, 0.85):
        F.box((x + sx, y, 1.3), (0.12, 0.12, 1.9), M["beam"], name="Well_post")
    F.cyl((x, y, 2.05), 0.07, 1.9, M["beam"], name="Well_axle", rot=(0, 90, 0))
    F.cyl((x, y, 1.55), 0.008, 1.0, M["iron"], name="Well_rope")
    F.place("wooden_bucket_01", (x + 0.5, y - 0.95, 0.0), 20)


def woodpile(M):
    x, y = CHOP
    F.place("tree_stump_01", (x, y + 0.65, 0.0), 30, scale=0.9)
    # split logs piled against a low wall + a few on the ground
    for i in range(26):
        r = 0.09 + rnd.uniform(-0.02, 0.025)
        row, col = divmod(i, 7)
        F.cyl((x + 1.4 + col * 0.21, y + 1.9, 0.1 + row * 0.18), r, 0.7, M["beam"], name="Log", rot=(90, 0, rnd.uniform(-6, 6)), verts=10)
    for i in range(7):
        F.cyl((x + rnd.uniform(-0.8, 0.9), y + 0.3 + rnd.uniform(0.2, 1.2), 0.08), 0.08, rnd.uniform(0.3, 0.45), M["beam"],
              name="Chip", rot=(90, 0, rnd.uniform(0, 180)), verts=8)
    F.box((x + 2.0, y + 2.25, 0.5), (1.9, 0.4, 1.0), M["stone2"], name="Low_wall")


def bell(M):
    x, y = BELL
    for sx in (-1.0, 1.0):
        F.box((x + sx, y, 2.3), (0.22, 0.22, 4.6), M["beam"], name="Bell_post", rot=(0, sx * 6, 0))
    F.box((x, y, 4.45), (2.6, 0.26, 0.26), M["beam"], name="Bell_beam")
    F.box((x, y, 4.75), (2.9, 1.0, 0.1), M["roof"], name="Bell_roof")
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.42, radius2=0.2, depth=0.6, location=(0, 0, 0))
    b = bpy.context.object; b.name = "Bell"
    b.data.materials.append(M["bronze"])
    for p in b.data.polygons:
        p.use_smooth = True
    piv = bpy.data.objects.new("Bell_pivot", None); bpy.context.scene.collection.objects.link(piv)
    piv.location = (x, y, 4.3)
    b.parent = piv; b.location = (0, 0, -0.38)
    return piv


def barn(M):
    B = BARN
    x0, x1, y0, y1, h = B["x0"], B["x1"], B["y0"], B["y1"], B["h"]
    pw, gap = 0.22, 0.018

    def plank_wall(axis, c, a0, a1, holes=()):
        a = a0
        k = 0
        while a < a1 - 1e-3:
            w = min(pw, a1 - a)
            mid = a + w / 2
            hole = any(ha <= mid <= hb for ha, hb in holes)
            if not hole:
                hh = h + rnd.uniform(-0.05, 0.05)
                m = M["planks"] if k % 3 else M["planks2"]
                if axis == "x":
                    F.box((c, mid, hh / 2), (0.05, w - gap, hh), m, name="Barn_plank")
                else:
                    F.box((mid, c, hh / 2), (w - gap, 0.05, hh), m, name="Barn_plank")
            a += w
            k += 1
    plank_wall("x", x1, y0, y1, holes=[B["door"], (B["door"][0] - 0.95, B["door"][0] - 0.62)])   # door + a broken plank          # east wall with the door
    plank_wall("x", x0, y0, y1)
    plank_wall("y", y0, x0, x1)
    plank_wall("y", y1, x0, x1)
    # frame beams
    for (xx, yy) in ((x0, y0), (x0, y1), (x1, y0), (x1, y1), (x1, B["door"][0] - 0.1), (x1, B["door"][1] + 0.1)):
        F.box((xx, yy, h / 2), (0.2, 0.2, h), M["beam"], name="Barn_post")
    F.box((x1, (B["door"][0] + B["door"][1]) / 2, 2.4), (0.22, 2.4, 0.2), M["beam"], name="Barn_lintel")
    F.box((x1 + 0.02, (B["door"][0] + B["door"][1]) / 2, 3.0), (0.06, 2.2, 1.2), M["planks"], name="Barn_over_door")
    # roof (gable along x)
    ww = y1 - y0
    rh = 1.6
    ang = math.atan2(rh, ww / 2)
    L = math.hypot(ww / 2, rh) + 0.5
    for s in (-1, 1):
        F.box(((x0 + x1) / 2, (y0 + y1) / 2 + s * ww / 4, h + rh / 2), (x1 - x0 + 0.8, L, 0.12), M["planks2"],
              name="Barn_roof", rot=(-s * math.degrees(ang), 0, 0))
    for sx in (x0, x1):
        prism("Barn_gable", [(y0, h), (y1, h), ((y0 + y1) / 2, h + rh)], 0.05, M["planks"], loc=(sx, 0, 0), axis="x")
    # floor inside
    F.plane(((x0 + x1) / 2, (y0 + y1) / 2, 0.02), (x1 - x0, y1 - y0), M["barnfloor"], name="Barn_floor")
    for xx in (x0 + 1.5, (x0 + x1) / 2, x1 - 1.5):
        F.box((xx, (y0 + y1) / 2, h - 0.1), (0.2, y1 - y0, 0.22), M["beam"], name="Barn_tie")
    # hay bales, barrels, crates, tools inside
    for i, (bx, by, bz) in enumerate(((x0 + 0.9, y0 + 0.9, 0), (x0 + 0.9, y0 + 2.2, 0), (x0 + 0.9, y0 + 1.55, 0.55),
                                       (x0 + 2.4, y0 + 0.9, 0), (x0 + 0.9, y1 - 1.0, 0), (x0 + 2.3, y1 - 1.0, 0),
                                       (x0 + 1.6, y1 - 1.0, 0.55))):
        F.box((bx, by, bz + 0.28), (1.2, 0.6, 0.55), M["hay"], name="Hay", rot=(0, 0, rnd.uniform(-8, 8)), bevel=0.05)
    F.plane((x0 + 3.5, y0 + 3.5, 0.03), (3.0, 2.5), M["hay"], name="Hay_floor", rot=(0, 0, 20))
    F.place("wooden_barrels_01", (x0 + 4.5, y1 - 0.9, 0.02), 0)
    F.place("wooden_crate_01", (x1 - 1.0, y0 + 0.8, 0.02), 15)
    F.place("wooden_crate_02", (x1 - 1.0, y0 + 1.9, 0.02), -10)
    F.place("wooden_ladder", (x0 + 0.25, (y0 + y1) / 2 + 0.6, 0.0), 90, tilt=(0, -12))
    F.place("wicker_basket_01", (x0 + 3.0, y0 + 0.6, 0.02), 0)
    F.place("rusted_spade_01", (x1 - 0.3, y1 - 0.6, 0.0), 0, tilt=(12, 0))
    lan = F.place("wooden_lantern_01", (x0 + 4.0, (y0 + y1) / 2 + 1.5, h - 1.0), 0)
    # the door: one big plank door on a hinge at its north edge, swung open outward (east) at the start
    d0, d1 = B["door"]
    hinge = bpy.data.objects.new("Barn_hinge", None); bpy.context.scene.collection.objects.link(hinge)
    hinge.location = (x1 + 0.06, d1, 0)
    dw = d1 - d0 - 0.04
    k = 0
    a = 0.0
    while a < dw - 1e-3:
        w = min(pw, dw - a)
        p = F.box((0, -(a + w / 2), 1.15), (0.05, w - 0.012, 2.3), M["planks2"] if k % 2 else M["planks"], name="Barn_door")
        p.parent = hinge
        a += w; k += 1
    for zz in (0.4, 1.15, 1.9):
        b = F.box((0.05, -dw / 2, zz), (0.04, dw, 0.13), M["beam"], name="Barn_door_brace"); b.parent = hinge
    # the bar Arian drops across the door (in two iron brackets)
    for yy in (d0 - 0.3, d1 + 0.3):
        F.box((x1 - 0.12, yy, 1.2), (0.1, 0.1, 0.25), M["iron"], name="Barn_bracket")
    bar = F.box((0, 0, 0), (0.1, 2.9, 0.14), M["beam"], name="Barn_bar")
    return hinge, bar, lan


def scatter(M):
    # fences along the road
    for side in (-1, 1):
        for i in range(14):
            yy = -38 + i * 2.6
            if side < 0 and -17 < yy < -11:
                continue
            xx = side * (3.1 + rnd.uniform(-0.1, 0.1))
            F.box((xx, yy, 0.55), (0.1, 0.1, 1.1 + rnd.uniform(-0.1, 0.1)), M["beam"], name="Fence_post",
                  rot=(rnd.uniform(-4, 4), rnd.uniform(-4, 4), 0))
            if i < 13 and rnd.random() > 0.15:
                F.box((xx, yy + 1.3, 0.75 + rnd.uniform(-0.05, 0.05)), (0.06, 2.6, 0.08), M["beam"], name="Fence_rail",
                      rot=(rnd.uniform(-3, 3), 0, 0))
                F.box((xx, yy + 1.3, 0.35), (0.06, 2.6, 0.08), M["beam"], name="Fence_rail")
    props = [("wine_barrel_01", (-5.2, 8.6), 0), ("wooden_barrels_01", (6.0, 1.0), 40), ("wooden_crate_01", (-5.0, -1.5), 10),
             ("wooden_crate_02", (-4.6, -2.3), 35), ("Barrel_02", (5.4, 9.2), 0), ("wicker_basket_01", (-3.4, 9.6), 0),
             ("old_tyre", (6.6, -2.2), 0), ("wooden_stool_01", (-4.8, 2.6), 15), ("wooden_ladder", (6.5, 11.7), 0),
             ("rusted_spade_01", (-5.6, 7.5), 0), ("wooden_bucket_01", (3.6, 8.9), 0)]
    for n, (x, y), r in props:
        F.place(n, (x, y, 0.0), r)
    for k in range(40):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(13, 30)
        x, y = rr * math.cos(a), 4 + rr * math.sin(a)
        if abs(x) < 5 and y < 0:
            continue
        F.place(rnd.choice(["shrub_01", "shrub_02", "shrub_04", "nettle_plant", "dry_branches_medium_01"]), (x, y, 0.0),
                rnd.uniform(0, 360), scale=rnd.uniform(0.8, 1.4))
    for k in range(70):
        x = rnd.uniform(-30, 30); y = rnd.uniform(-40, 28)
        if (abs(x) < 3.0 and y < 0) or math.hypot(x, (y - 4.5) * 0.85) < 10.5:
            continue
        if BARN["x0"] - 0.5 < x < BARN["x1"] + 0.5 and BARN["y0"] - 0.5 < y < BARN["y1"] + 0.5:
            continue
        F.place(rnd.choice(["grass_medium_01", "grass_medium_02"]), (x, y, 0.0), rnd.uniform(0, 360), scale=rnd.uniform(1.0, 1.8))
    for (x, y, s, r) in ((-9, 16, 1.4, 20), (11, 15, 1.2, 80), (-16, 4, 1.6, 0), (15, -6, 1.3, 140), (-5, -30, 1.4, 60),
                         (7, -24, 1.3, 210), (-18, -22, 1.5, 300), (18, 10, 1.5, 100)):
        F.place(rnd.choice(["dead_tree_trunk", "dead_tree_trunk_02"]), (x, y, 0.0), r, scale=s)
    for (x, y, s) in ((4.4, -9, 0.6), (-4.2, -6, 0.5), (9, 13.5, 0.8), (-11, 11, 0.9), (12, -12, 1.0)):
        F.place("boulder_01", (x, y, -0.1), rnd.uniform(0, 360), scale=s)


def build():
    O = {}
    M = m_all()
    O["M"] = M
    ground(M)
    # houses round the square: (x, y, w, d, h, front facing, wall)
    O["doors"] = {}
    for name, (x, y, w, d, h, rot, wall) in dict(
            H_W=(-8.3, 4.5, 5.0, 4.6, 2.9, -90, "stone"),
            H_E=(8.3, 6.0, 5.4, 4.6, 3.0, 90, "plaster"),
            H_E2=(8.1, -2.5, 4.4, 4.2, 2.8, 90, "stone2"),
            H_N1=(-3.4, 14.0, 5.2, 4.4, 3.0, 180, "stone2"),
            H_N2=(4.6, 14.6, 4.6, 4.4, 2.8, 180, "stone"),
            H_W2=(-8.0, -4.2, 4.2, 4.0, 2.7, -90, "plaster")).items():
        O["doors"][name] = house(M, x, y, w, d, h, rot, wall, name)
    for i, (x, y, rot) in enumerate(((-13, 18, 160), (14, 19, 200), (-18, 9, -100), (19, 2, 90), (-17, -6, -80),
                                     (13, -14, 100), (2, 26, 180), (-9, 26, 170))):
        house(M, x, y, rnd.uniform(4, 5.5), rnd.uniform(4, 5), rnd.uniform(2.7, 3.1), rot,
              rnd.choice(["stone", "stone2", "plaster"]), f"HF{i}")
    well(M)
    woodpile(M)
    O["bell"] = bell(M)
    O["barn_door"], O["barn_bar"], O["lantern"] = barn(M)
    scatter(M)
    # light: grey overcast sky + a weak cold sun; a dim warm lantern in the barn
    sun = F.light("SUN", (0, 0, 20), 1.2, (0.78, 0.82, 0.9), rot=(50, 10, 35), name="L_sun")
    sun.data.angle = math.radians(12)
    bx = (BARN["x0"] + BARN["x1"]) / 2
    O["barn_lamp"] = F.light("POINT", (BARN["x0"] + 4.0, (BARN["y0"] + BARN["y1"]) / 2 + 1.5, BARN["h"] - 1.15), 25.0,
                             (1.0, 0.62, 0.3), size=0.08, name="L_lantern")
    O["barn_fill"] = F.light("AREA", (bx, (BARN["y0"] + BARN["y1"]) / 2, BARN["h"] - 0.3), 30.0, (0.7, 0.75, 0.85),
                             size=5.0, name="L_barn_fill")
    return O
