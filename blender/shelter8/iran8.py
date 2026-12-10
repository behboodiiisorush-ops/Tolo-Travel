"""«پناهگاه ۸» set dressing for Iran (the user, 9 Dec: ask the country, build it the way it really looks):
a forest road in the north of Iran (broadleaf Hyrcanian forest, not cone pines), an abandoned roadside petrol
station with Persian signs (generic words, no company names or logos), a kiosk «سوپرمارکت و کافه‌ی جاده»,
an abandoned old Iranian-style sedan (made-up, no badge), guard rail and Persian road signs.
Signs are Pillow/raqm textures from make_textures8.py (Blender text cannot join Persian letters)."""
import math
import os
import random

import bpy
from mathutils import Vector

from pcommon import toon, glow_mat, glass_mat, finish, box, ball, rod, empty, parent_keep, D

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "textures")
_img = {}


def img_mat(name, png, emit=0.0, alpha=False, rough=0.7):
    key = (name, png, emit)
    if key in _img:
        return _img[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(TEX, png), check_existing=True)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = rough
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
    if emit:
        nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(tx.outputs["Alpha"], bs.inputs["Alpha"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    _img[key] = m
    return m


def plane(loc, w, h, m, name, rot=(D(90), 0, 0)):
    """an upright picture plane (faces -Y before rot[2]); UVs fill the plane"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, name)


def cyl(loc, r, depth, m, name, rot=(0, 0, 0), verts=24, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    return finish(bpy.context.object, m, name, smooth)


def tube(points, r, m, name):
    """a bent hose / cable: a bezier curve with a round bevel"""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def lumpy(o, strength=0.25, scale=1.2, seed=0):
    """displace + smooth: turns a primitive into an organic shape (leaf mass, stone)"""
    tex = bpy.data.textures.new(f"lump{seed}", "CLOUDS")
    tex.noise_scale = scale
    d = o.modifiers.new("Displace", "DISPLACE")
    d.texture = tex
    d.strength = strength
    o.modifiers.new("Smooth", "SMOOTH").iterations = 2
    for p in o.data.polygons:
        p.use_smooth = True
    return o


# ================================================================== the forest (broadleaf, Hyrcanian)
def tree_templates():
    rnd = random.Random(11)
    bark = toon("Bark", (0.2, 0.15, 0.11), 0.03)
    leaves = [toon("Leaves a", (0.1, 0.2, 0.09), 0.04), toon("Leaves b", (0.13, 0.25, 0.1), 0.04),
              toon("Leaves c", (0.08, 0.16, 0.08), 0.04)]
    tpls = []
    for k in range(4):
        parts = []
        h = rnd.uniform(6.5, 10)
        bpy.ops.mesh.primitive_cone_add(radius1=0.32, radius2=0.14, depth=h, location=(0, 0, h / 2), vertices=10)
        parts.append(finish(bpy.context.object, bark, "Trunk", True))
        for b in range(3):                                 # a few branches
            a = rnd.uniform(0, 6.28)
            z = h * rnd.uniform(0.45, 0.75)
            parts.append(rod((0, 0, z), (1.6 * math.cos(a), 1.6 * math.sin(a), z + 1.4), 0.08, bark, "Branch"))
        for c in range(7):                                 # leaf masses: lumpy, overlapping
            a = rnd.uniform(0, 6.28)
            rr = rnd.uniform(0.6, 2.0)
            bpy.ops.mesh.primitive_ico_sphere_add(radius=rnd.uniform(1.3, 2.2), subdivisions=3,
                                                  location=(rr * math.cos(a), rr * math.sin(a),
                                                            h * rnd.uniform(0.75, 1.05)))
            o = finish(bpy.context.object, leaves[(k + c) % 3], "Leaf mass")
            o.scale = (1, 1, rnd.uniform(0.7, 0.95))
            parts.append(lumpy(o, 0.55, 0.9, k * 10 + c))
        bpy.ops.object.select_all(action="DESELECT")
        for o in parts:
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            for mo in list(o.modifiers):
                bpy.ops.object.modifier_apply(modifier=mo.name)
        bpy.context.view_layer.objects.active = parts[0]
        bpy.ops.object.convert(target="MESH")
        bpy.ops.object.join()
        t = bpy.context.object
        t.name = f"Tree tpl {k}"
        t.location = (0, 0, -200)
        tpls.append(t)
    return tpls


def forest(road_y, x0, x1, keep_out):
    """broadleaf trees both sides of the road; keep_out(x, y) -> True where nothing may stand (the station)"""
    rnd = random.Random(9)
    tpls = tree_templates()
    col = bpy.context.scene.collection
    bush_m = toon("Undergrowth", (0.09, 0.17, 0.08), 0.03)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.9, subdivisions=2, location=(0, 0, -200))
    bush = lumpy(finish(bpy.context.object, bush_m, "Bush tpl"), 0.35, 0.8, 99)
    x = x1
    while x > x0:
        for sy in (-1, 1):
            for row in range(4):
                px = x + rnd.uniform(-2.5, 2.5)
                py = road_y + sy * (9.5 + row * 4.2 + rnd.uniform(0, 2.5))
                if keep_out(px, py):
                    continue
                o = rnd.choice(tpls).copy()
                o.location = (px, py, 0)
                s = rnd.uniform(0.8, 1.25)
                o.scale = (s, s, s * rnd.uniform(0.9, 1.15))
                o.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
                col.objects.link(o)
            if rnd.random() < 0.7:
                py = road_y + sy * rnd.uniform(5.6, 7.5)
                if not keep_out(x, py):
                    b = bush.copy()
                    b.location = (x + rnd.uniform(-1, 1), py, 0.3)
                    b.scale = (rnd.uniform(0.8, 1.6),) * 3
                    col.objects.link(b)
        x -= rnd.uniform(3.2, 4.6)


# ================================================================== road furniture
def guard_rail(x0, x1, y):
    steel = toon("Guard rail", (0.62, 0.63, 0.64), 0.06)
    post = toon("Guard rail post", (0.35, 0.35, 0.37), 0.03)
    box(((x0 + x1) / 2, y, 0.62), (abs(x1 - x0), 0.06, 0.32), steel, "Guard rail beam", bevel=0.02)
    box(((x0 + x1) / 2, y + 0.04, 0.62), (abs(x1 - x0), 0.02, 0.08), toon("Rail crease", (0.45, 0.46, 0.47)),
        "Guard rail crease")
    x = min(x0, x1)
    while x < max(x0, x1):
        box((x, y - 0.1, 0.38), (0.12, 0.1, 0.76), post, "Guard rail post")
        x += 2.0


def road_sign(png, loc, w, h, pole_h=2.2, face=0.0, alpha=True):
    pole = toon("Sign pole", (0.55, 0.56, 0.58), 0.05)
    cyl((loc[0], loc[1], pole_h / 2), 0.045, pole_h, pole, "Sign pole", verts=12)
    o = plane((loc[0], loc[1] - 0.06, pole_h + h / 2 - 0.1), w, h, img_mat(f"sign {png}", png, 0.0, alpha), "Road sign",
              rot=(D(90), 0, face))
    if alpha:
        o.active_material.blend_method = "HASHED" if hasattr(o.active_material, "blend_method") else None
    return o


# ================================================================== the petrol station
def station(stop_x, bus_y, pump, stand):
    """returns (lamp materials, lamp lights, the hose he uses)"""
    con = toon("Concrete", (0.55, 0.53, 0.5), 0.06)
    con_dark = toon("Concrete stain", (0.33, 0.31, 0.29), 0.03)
    white = toon("Canopy white", (0.86, 0.86, 0.83), 0.08)
    steel = toon("Steel", (0.6, 0.61, 0.62), 0.08)
    dark = toon("Station dark", (0.05, 0.05, 0.06), 0.02)
    yellow = toon("Kerb yellow", (0.85, 0.7, 0.12), 0.08)
    cx, cy = stop_x - 9.5, bus_y + 1.4
    # forecourt: concrete slabs with joints and oil stains
    box((cx + 2, cy, 0.03), (18, 12, 0.06), con, "Forecourt")
    for k in range(-8, 10, 3):
        box((cx + k, cy, 0.062), (0.04, 12, 0.005), con_dark, "Slab joint")
    rnd = random.Random(4)
    for _ in range(9):
        o = cyl((cx + rnd.uniform(-6, 6), cy + rnd.uniform(-4, 4), 0.064), rnd.uniform(0.3, 0.9), 0.004, con_dark,
                "Oil stain", verts=16)
        o.scale = (1, rnd.uniform(0.5, 1), 1)
    # canopy: a thick roof with a printed fascia on every side, round steel columns on plinths
    W_, D_, Z = 12.0, 8.5, 4.6
    box((cx, cy, Z), (W_, D_, 0.7), white, "Canopy", bevel=0.06)
    box((cx, cy, Z - 0.36), (W_ - 0.3, D_ - 0.3, 0.03), toon("Canopy soffit", (0.7, 0.7, 0.68), 0.05), "Canopy soffit")
    fm = img_mat("Fascia", "fascia.png", 0.15)
    for s in (-1, 1):
        plane((cx, cy + s * (D_ / 2 + 0.01), Z), W_ - 0.4, 0.6, fm, "Canopy fascia", rot=(D(90), 0, D(0 if s < 0 else 180)))
        plane((cx + s * (W_ / 2 + 0.01), cy, Z), D_ - 0.4, 0.6, fm, "Canopy fascia",
              rot=(D(90), 0, D(90 if s > 0 else -90)))
    for dx in (-4.3, 4.3):
        for dy in (-3.4, 3.4):
            cyl((cx + dx, cy + dy, Z / 2), 0.17, Z, steel, "Canopy column", verts=20)
            box((cx + dx, cy + dy, 0.25), (0.6, 0.6, 0.5), yellow, "Column plinth", bevel=0.04)
            for b in range(4):                                       # black/yellow hazard bands
                box((cx + dx, cy + dy, 0.08 + 0.12 * b), (0.62, 0.62, 0.05), dark if b % 2 else yellow, "Plinth band")
    # tube lamps under the canopy: one still flickers, the others are dead
    lamp_m = glow_mat("Canopy lamp", (0.75, 0.95, 1.0), 6.0)
    dead_m = toon("Dead tube", (0.75, 0.78, 0.78), 0.02)
    lamps = []
    for k, (lx, ly) in enumerate(((-3, -1.8), (0, -1.8), (3, -1.8), (-3, 1.8), (0, 1.8), (3, 1.8))):
        box((cx + lx, cy + ly, Z - 0.42), (1.4, 0.22, 0.08), steel, "Lamp housing", bevel=0.02)
        box((cx + lx, cy + ly, Z - 0.47), (1.3, 0.12, 0.03), lamp_m if k == 4 else dead_m, "Lamp tube")
    bpy.ops.object.light_add(type="AREA", location=(cx, cy + 1.8, Z - 0.55))
    lt = bpy.context.object
    lt.data.energy = 900
    lt.data.size = 1.2
    lt.data.color = (0.75, 0.92, 1.0)
    # two pump islands: kerbed, with a pump, holstered nozzles and hoses, a bin and a water can
    hose_m = toon("Hose", (0.04, 0.04, 0.045), 0.01)
    noz_m = toon("Nozzle", (0.12, 0.45, 0.2), 0.08)
    for k, dx in enumerate((0.0, -3.4)):
        p = pump + Vector((dx, 0, 0))
        box((p.x, p.y, 0.14), (2.2, 1.0, 0.24), yellow, "Pump island", bevel=0.05)
        box((p.x, p.y, 0.27), (2.05, 0.85, 0.04), con, "Island top")
        body = box((p.x, p.y, 1.05), (0.62, 0.5, 1.55), toon("Pump body", (0.82, 0.82, 0.78), 0.08), "Pump", bevel=0.05)
        box((p.x, p.y, 1.95), (0.7, 0.56, 0.3), toon("Pump head", (0.1, 0.42, 0.26), 0.1), "Pump head", bevel=0.04)
        face = img_mat(f"Pump face {k}", "pump_benzin.png" if k == 0 else "pump_gasoil.png", 0.05)
        for s in (-1, 1):
            plane((p.x + s * 0.312, p.y, 1.15), 0.44, 0.8, face, "Pump face", rot=(D(90), 0, D(-90 if s > 0 else 90)))
        for s in (-1, 1):                                            # nozzles in their holsters + hoses
            hx = p.x + s * 0.33
            box((hx, p.y - 0.17, 1.15), (0.08, 0.1, 0.16), dark, "Holster")
            box((hx + s * 0.05, p.y - 0.17, 1.12), (0.08, 0.06, 0.22), noz_m, "Nozzle", bevel=0.02)
            tube([(hx, p.y - 0.17, 1.9), (hx + s * 0.25, p.y - 0.35, 1.2), (hx + s * 0.18, p.y - 0.3, 0.45),
                  (hx + s * 0.06, p.y - 0.2, 0.9)], 0.022, hose_m, "Pump hose coil")
        box((p.x + 0.85, p.y, 0.55), (0.32, 0.32, 0.55), toon("Bin", (0.2, 0.32, 0.2), 0.05), "Bin", bevel=0.04)
    used = tube([pump + Vector((-0.33, -0.17, 1.9)), pump + Vector((-0.6, -0.3, 1.3)), stand + Vector((0.5, 0.1, 0.8)),
                 stand + Vector((0.3, 0.05, 0.95))], 0.024, hose_m, "Pump hose")
    # price board on two posts by the road
    bx, by = cx + 5.5, cy + 5.2
    for s in (-1, 1):
        cyl((bx + s * 0.55, by, 1.9), 0.06, 3.8, steel, "Board post", verts=12)
    plane((bx, by - 0.05, 3.0), 1.3, 2.4, img_mat("Price board", "price_board.png", 0.05), "Price board",
          rot=(D(90), 0, D(180)))
    # the kiosk: plastered walls, window frames with dark glass, a door with «تعطیل», the shop sign, an AC unit
    kx, ky = stop_x - 10.0, bus_y + 8.4
    wall = toon("Kiosk plaster", (0.78, 0.72, 0.6), 0.05)
    frame = toon("Window frame", (0.35, 0.36, 0.38), 0.05)
    box((kx, ky, 1.6), (7.0, 3.6, 3.2), wall, "Kiosk", bevel=0.04)
    box((kx, ky, 3.28), (7.4, 4.0, 0.16), toon("Kiosk roof edge", (0.45, 0.42, 0.38), 0.04), "Kiosk roof", bevel=0.03)
    fy = ky - 1.81
    for wx in (-2.2, 0.9, 2.6):
        box((kx + wx, fy, 1.55), (1.5 if wx != 0.9 else 1.3, 0.06, 1.4), frame, "Window frame")
        box((kx + wx, fy - 0.02, 1.55), (1.36 if wx != 0.9 else 1.16, 0.04, 1.26), toon("Shop glass", (0.05, 0.07, 0.08), 0.02),
            "Window glass")
        box((kx + wx, fy - 0.05, 0.82), (1.6 if wx != 0.9 else 1.4, 0.14, 0.06), con, "Window sill")
    box((kx - 0.6, fy, 1.15), (1.0, 0.06, 2.3), frame, "Door frame")
    box((kx - 0.6, fy - 0.02, 1.12), (0.86, 0.04, 2.16), toon("Door glass", (0.07, 0.09, 0.1), 0.02), "Door glass")
    plane((kx - 0.6, fy - 0.05, 1.45), 0.4, 0.24, img_mat("Closed card", "closed.png", 0.03), "Closed card",
          rot=(D(90), 0, 0))
    plane((kx, fy - 0.12, 2.75), 5.6, 1.0, img_mat("Shop sign", "shop_sign.png", 0.4), "Shop sign", rot=(D(90), 0, 0))
    box((kx + 2.9, fy - 0.25, 2.3), (0.8, 0.45, 0.55), toon("AC unit", (0.85, 0.85, 0.82), 0.05), "AC unit", bevel=0.03)
    chair = toon("Plastic chair", (0.85, 0.85, 0.85), 0.08)
    for k in range(3):
        c = Vector((kx - 3.0 + 0.8 * k, fy - 1.0, 0))
        box((c.x, c.y, 0.45), (0.45, 0.45, 0.05), chair, "Chair seat", bevel=0.02)
        box((c.x, c.y + 0.22, 0.72), (0.45, 0.05, 0.5), chair, "Chair back", bevel=0.02)
        for lx in (-0.2, 0.2):
            for ly in (-0.2, 0.2):
                rod((c.x + lx, c.y + ly, 0), (c.x + lx * 0.9, c.y + ly * 0.9, 0.44), 0.02, chair, "Chair leg")
    for k, colr in enumerate(((0.55, 0.12, 0.1), (0.12, 0.25, 0.55), (0.55, 0.12, 0.1))):     # oil drums
        cyl((kx + 3.9 + 0.65 * k, fy + 0.4, 0.45), 0.3, 0.9, toon(f"Drum {k}", colr, 0.05), "Oil drum")
        cyl((kx + 3.9 + 0.65 * k, fy + 0.4, 0.92), 0.29, 0.03, dark, "Drum lid")
    tyre = toon("Old tyre", (0.05, 0.05, 0.05), 0.01)
    for k in range(4):                                              # a stack of old tyres
        bpy.ops.mesh.primitive_torus_add(location=(kx - 4.2, fy + 0.2, 0.13 + 0.24 * k), major_radius=0.36,
                                         minor_radius=0.12, major_segments=24, minor_segments=10)
        finish(bpy.context.object, tyre, "Tyre stack", True)
    return lamp_m, lt, used


# ================================================================== the abandoned sedan
def sedan(loc, yaw_deg, body_rgb=(0.55, 0.52, 0.45)):
    """an old Iranian-style 4-door sedan from a side profile (made-up, no badge): long bonnet and boot,
    chrome bumpers, round headlights, wheels, mirrors, a plate"""
    root = empty("Sedan", loc)
    paint = toon("Sedan paint", body_rgb, 0.06)
    chrome = toon("Chrome", (0.75, 0.76, 0.78), 0.15)
    glass = toon("Sedan glass", (0.06, 0.08, 0.1), 0.03)
    dark = toon("Sedan dark", (0.05, 0.05, 0.05), 0.0)
    L, Wd = 4.3, 1.62
    prof = [(-2.15, 0.32), (2.15, 0.32), (2.2, 0.55), (2.12, 0.78), (1.2, 0.86), (0.75, 1.36), (-0.75, 1.38),
            (-1.25, 0.88), (-2.12, 0.84), (-2.2, 0.6)]
    me = bpy.data.meshes.new("Sedan body")
    hw = Wd / 2
    verts = [(x, -hw, z) for x, z in prof] + [(x, hw, z) for x, z in prof]
    n = len(prof)
    faces = [list(range(n))[::-1], list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, n + j, n + i])
    me.from_pydata(verts, [], faces)
    body = bpy.data.objects.new("Sedan body", me)
    bpy.context.scene.collection.objects.link(body)
    body.location = loc
    body.data.materials.append(paint)
    bv = body.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.06
    bv.segments = 3
    parent_keep(body, root)
    parts = []
    for s in (-1, 1):                                               # side windows (front + rear), door lines
        y = s * (hw + 0.005)
        for x0, x1 in ((-0.62, -0.05), (0.05, 0.62)):
            o = plane(((x0 + x1) / 2, y, 1.12), x1 - x0, 0.38, glass, "Side window", rot=(D(90), 0, D(0 if s < 0 else 180)))
            parts.append(o)
        parts.append(box((0.0, y, 0.62), (0.02, 0.02, 0.55), dark, "Door line"))
        parts.append(box((-1.05, y, 0.62), (0.02, 0.02, 0.5), dark, "Door line"))
        parts.append(box((0.55, y * 1.02, 0.8), (0.18, 0.03, 0.03), chrome, "Door handle"))
        parts.append(box((0.95, y * 1.08, 0.98), (0.12, 0.1, 0.08), paint, "Mirror", bevel=0.02))
    parts.append(plane((0.98, 0, 1.1), 1.4, 0.62, glass, "Windscreen", rot=(D(90), D(-48), D(90))))
    parts.append(plane((-1.0, 0, 1.12), 1.4, 0.6, glass, "Rear screen", rot=(D(90), D(45), D(90))))
    for s in (-1, 1):                                               # round headlights, tail lights
        parts.append(ball((2.2, s * 0.58, 0.62), 0.11, toon("Headlight glass", (0.82, 0.82, 0.76), 0.2), "Headlight",
                          scale=(0.4, 1, 1)))
        parts.append(box((-2.2, s * 0.6, 0.66), (0.04, 0.3, 0.12), toon("Tail light", (0.6, 0.05, 0.05), 0.2), "Tail light"))
    parts.append(box((2.2, 0, 0.6), (0.04, 0.6, 0.16), dark, "Grille"))
    for x in (2.27, -2.27):
        parts.append(box((x, 0, 0.36), (0.1, Wd + 0.04, 0.1), chrome, "Bumper", bevel=0.03))
    parts.append(plane((2.33, 0, 0.36), 0.52, 0.12, img_mat("Plate", "plate.png", 0.05), "Plate", rot=(D(90), 0, D(-90))))
    tyre = toon("Sedan tyre", (0.05, 0.05, 0.05), 0.0)
    hub = toon("Hub cap", (0.6, 0.6, 0.62), 0.1)
    for x in (1.35, -1.35):
        for s in (-1, 1):
            parts.append(cyl((x, s * (hw - 0.05), 0.32), 0.32, 0.2, tyre, "Sedan tyre", rot=(D(90), 0, 0)))
            parts.append(cyl((x, s * (hw + 0.03), 0.32), 0.17, 0.04, hub, "Hub cap", rot=(D(90), 0, 0)))
            parts.append(box((x, s * (hw - 0.02), 0.62), (0.8, 0.05, 0.06), dark, "Wheel arch"))
    for o in parts:
        o.location = o.location + Vector(loc)
        parent_keep(o, root)
    root.rotation_euler = (0, 0, D(yaw_deg))
    return root
