"""The set of «پیامِ کیان: عروسی»: an Iranian garden wedding at night (باغ تالار).

Layout (m, z up). Main axis along y.
  garden walls x -14..14, y -24..15 (brick, 3.2 m)       long pool x -1.2..1.2, y -20..-3 with fountains
  lawn + cypress rows at x = ±3.6                         tables x ±(6..12), y -20..-3 (white cloths, flowers, fruit)
  dance floor x -5..5, y -1..7                            stage (جایگاه) x -4..4, y 8..11, 0.5 high, two chairs
  hall building y 11.5..15 behind the stage               DJ booth at x -8, y 5
  kitchen annex x 8.5..14, y 7..15 (door to the garden on its west face at y=10.2, back door at x=14, y=12)
  back alley x 14..18.6, y -6..26 (brick walls, jube, lamp, a parked hatchback at (16.9, 6.5))
build() returns a dict of handles: lights to switch off, the bouquet, the doors.
"""
import bpy, math, os, random
from mathutils import Vector
import props as P

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "textures")
R = random.Random(7)

KX0, KX1, KY0, KY1 = 8.5, 14.0, 7.0, 15.0      # kitchen
K_DOOR = Vector((KX0, 10.2, 0))
K_BACK = Vector((KX1, 12.0, 0))
FRIDGE = Vector((13.35, 8.4, 0))
CAR = Vector((16.9, 6.5, 0))
STAGE_Y = 9.6
BRIDE_SEAT = Vector((0.75, STAGE_Y, 0.5))
GROOM_SEAT = Vector((-0.75, STAGE_Y, 0.5))


# ------------------------------------------------------------------ helpers
def proto(name, objs):
    """move objects into a hidden collection -> instanced with inst()"""
    col = bpy.data.collections.new(name)
    for o in objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    return col


def inst(col, loc, rz=0.0, s=1.0, name=None):
    e = bpy.data.objects.new(name or col.name, None)
    e.instance_type = "COLLECTION"
    e.instance_collection = col
    e.location = loc
    e.rotation_euler = (0, 0, math.radians(rz))
    e.scale = (s, s, s)
    bpy.context.scene.collection.objects.link(e)
    return e


def torus(loc, R_, r, m, name="torus", rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(location=loc, major_radius=R_, minor_radius=r, rotation=rot,
                                     major_segments=32, minor_segments=8)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def cone(loc, r1, r2, h, m, name="cone", verts=24):
    bpy.ops.mesh.primitive_cone_add(location=(loc[0], loc[1], loc[2] + h / 2), radius1=r1, radius2=r2, depth=h, vertices=verts)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def ico(loc, r, m, name="blob", sub=2, scale=(1, 1, 1), disp=0.0, seed=0):
    bpy.ops.mesh.primitive_ico_sphere_add(location=loc, radius=r, subdivisions=sub)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(m)
    if disp:
        tx = bpy.data.textures.new(f"{name} n", "CLOUDS")
        tx.noise_scale = 0.25
        d = o.modifiers.new("disp", "DISPLACE")
        d.texture = tx
        d.strength = disp
        d.texture_coords = "GLOBAL"
    bpy.ops.object.shade_smooth()
    return o


def curve_line(pts, r, m, name="wire", sag=0.0):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 2
    sp = cu.splines.new("POLY")
    a, b = Vector(pts[0]), Vector(pts[1])
    n = 16
    sp.points.add(n)
    for i in range(n + 1):
        u = i / n
        p = a.lerp(b, u) - Vector((0, 0, sag * 4 * u * (1 - u)))
        sp.points[i].co = (p.x, p.y, p.z, 1)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def foliage_mat(name, c1, c2):
    m = P.mat(name, c1, 0.75)
    nt = m.node_tree
    p = P._bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = 45
    nt.links.new(tc.outputs["Object"], v.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = P.lin(c1) + (1,)
    mx.inputs[7].default_value = P.lin(c2) + (1,)
    nt.links.new(v.outputs["Distance"], mx.inputs[0])
    nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = 0.8
    nt.links.new(v.outputs["Distance"], b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Subsurface Weight"].default_value = 0.15
    return m


def img_plane(loc, w, h, name, tex, rz=0.0, strength=0.0, rough=0.7):
    o = P.plane(loc, (w, h), P.image(name, os.path.join(TEX, tex + ".png"), strength, rough), rot=(math.radians(90), 0, math.radians(rz)), name=name)
    return o


# ------------------------------------------------------------------ build
def build():
    H = dict(lights=[], emit_mats=[], bulbs=[])
    # ---------------- materials
    brick = P.tiles("Brick", (0.66, 0.42, 0.3), (0.58, 0.36, 0.26), (0.78, 0.74, 0.66), size=0.075, width=0.23, offset=0.5,
                    gap=0.012, rough=0.8, wall=True)
    brick_floor = P.tiles("Garden bricks", (0.6, 0.44, 0.34), (0.52, 0.38, 0.3), (0.45, 0.42, 0.38), size=0.11, width=0.23,
                          offset=0.5, gap=0.01, rough=0.75)
    stone = P.grime(P.mat("Travertine", (0.86, 0.8, 0.68), 0.55), 6, 0.85, 0.15, 0.02)
    pool_tile = P.tiles("Pool tiles", (0.12, 0.42, 0.62), (0.1, 0.36, 0.56), (0.85, 0.88, 0.9), size=0.1, rough=0.15, gap=0.01)
    water = P.mat("Water", (0.25, 0.42, 0.5), 0.02, trans=1.0)
    P._bsdf(water).inputs["IOR"].default_value = 1.33
    grass = foliage_mat("Lawn", (0.16, 0.3, 0.1), (0.09, 0.2, 0.06))
    cypress_m = foliage_mat("Cypress", (0.08, 0.2, 0.1), (0.04, 0.12, 0.06))
    bush_m = foliage_mat("Box hedge", (0.14, 0.3, 0.12), (0.07, 0.18, 0.06))
    trunk_m = P.grime(P.mat("Bark", (0.3, 0.22, 0.16), 0.9), 12, 0.6, 0.1, 0.05)
    cloth = P.grime(P.mat("Table cloth", (0.97, 0.96, 0.94), 0.85), 20, 0.93, 0.05, 0.01)
    gold = P.mat("Gold", (0.9, 0.72, 0.38), 0.3, 0.9)
    satin = P.mat("Chair cover", (0.96, 0.95, 0.93), 0.6)
    sash = P.mat("Sash", (0.75, 0.6, 0.38), 0.4, 0.3)
    rose_w = P.mat("White roses", (0.97, 0.95, 0.94), 0.6)
    rose_p = P.mat("Pink roses", (0.95, 0.62, 0.7), 0.6)
    rose_r = P.mat("Red roses", (0.65, 0.05, 0.1), 0.6)
    leaf = foliage_mat("Leaves", (0.15, 0.35, 0.13), (0.08, 0.22, 0.08))
    glass_m = P.glass("Glassware")
    bottle_m = P.glass("Water bottle", (0.85, 0.93, 1.0))
    fruit = [P.mat("Orange", (0.95, 0.5, 0.08), 0.45), P.mat("Apple", (0.7, 0.08, 0.08), 0.3),
             P.mat("Banana", (0.95, 0.85, 0.3), 0.5), P.mat("Cucumber", (0.25, 0.45, 0.15), 0.4),
             P.mat("Grapes", (0.35, 0.12, 0.3), 0.25)]
    plate_m = P.mat("Porcelain", (0.96, 0.96, 0.95), 0.15)
    steel = P.mat("Steel", (0.75, 0.76, 0.78), 0.25, 1.0)
    dark_steel = P.mat("Dark steel", (0.2, 0.21, 0.23), 0.4, 0.8)
    black = P.mat("Black plastic", (0.03, 0.03, 0.035), 0.4)
    plaster = P.grime(P.mat("Hall plaster", (0.9, 0.86, 0.78), 0.8), 4, 0.8, 0.1, 0.02)
    kashi = P.tiles("Kashi", (0.1, 0.38, 0.62), (0.95, 0.92, 0.85), (0.85, 0.8, 0.7), size=0.15, rough=0.2, gap=0.02)
    wood_m = P.wood("Dance floor", (0.32, 0.2, 0.12), True, 0.32, 1.4)
    door_m = P.wood("Door wood", (0.4, 0.25, 0.14), False, 0.5)
    win_m = P.emit("Hall window", (1.0, 0.82, 0.55), 3.0)
    H["emit_mats"].append(win_m)
    bulb_m = P.emit("Bulbs", (1.0, 0.78, 0.45), 18.0)
    H["emit_mats"].append(bulb_m)
    cable = P.mat("Cable", (0.05, 0.05, 0.05), 0.5)
    asphalt = P.grime(P.mat("Asphalt", (0.16, 0.16, 0.17), 0.85), 8, 0.7, 0.1, 0.05)
    cement = P.grime(P.mat("Cement", (0.6, 0.58, 0.55), 0.85), 5, 0.75, 0.1, 0.03)
    tile_k = P.tiles("Kitchen tiles", (0.9, 0.9, 0.88), (0.86, 0.86, 0.84), (0.6, 0.6, 0.58), size=0.2, rough=0.2, gap=0.01, wall=True)
    floor_k = P.tiles("Kitchen floor", (0.45, 0.43, 0.4), (0.4, 0.38, 0.36), (0.25, 0.25, 0.25), size=0.3, rough=0.4, gap=0.01)

    # ---------------- sky (night) + moon
    w = bpy.data.worlds.new("Night")
    bpy.context.scene.world = w
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gr = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], gr.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.5
    ramp.color_ramp.elements[0].color = (0.012, 0.014, 0.03, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.002, 0.003, 0.009, 1)
    nt.links.new(gr.outputs[2], ramp.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise")       # faint clouds
    nz.inputs["Scale"].default_value = 3
    nz.inputs["Detail"].default_value = 6
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "ADD"
    mx.inputs[0].default_value = 0.02
    nt.links.new(ramp.outputs[0], mx.inputs[6])
    nt.links.new(nz.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(55), 0, math.radians(-30)))
    moon = bpy.context.object
    moon.name = "Moon"
    moon.data.energy = 0.22
    moon.data.color = (0.6, 0.7, 1.0)

    # ---------------- ground
    P.box((0, -4.5, -0.05), (28, 39, 0.1), brick_floor, "Garden paving")
    for sx in (-1, 1):   # lawns either side of the pool
        P.box((sx * 3.3, -11.5, 0.03), (3.6, 17, 0.06), grass, "Lawn")
        P.box((sx * 1.45, -11.5, 0.08), (0.3, 17.2, 0.16), stone, "Lawn kerb")
    # pool
    P.box((0, -11.5, -0.3), (2.4, 17, 0.1), pool_tile, "Pool bottom")
    for sx in (-1, 1):
        P.box((sx * 1.27, -11.5, -0.05), (0.14, 17.3, 0.6), stone, "Pool edge")
    for y in (-20.1, -2.9):
        P.box((0, y, -0.05), (2.6, 0.14, 0.6), stone, "Pool edge")
    P.box((0, -11.5, 0.12), (2.4, 17, 0.02), water, "Water")
    jet = P.mat("Fountain water", (0.9, 0.95, 1.0), 0.05, trans=1.0)
    for y in (-18, -14.5, -11, -7.5, -4.5):
        P.cyl((0, y, 0.1), (0, y, 0.25), 0.12, stone, "Fountain head")
        cone((0, y, 0.25), 0.018, 0.004, 0.7, jet, "Fountain jet", 8)
    # cypress rows + boxwood
    cy_parts = [P.cyl((0, 0, 0), (0, 0, 0.8), 0.12, trunk_m, "Cypress trunk"),
                ico((0, 0, 3.0), 0.62, cypress_m, "Cypress", 4, (1, 1, 4.4), disp=0.16),
                ico((0.12, 0.05, 4.6), 0.42, cypress_m, "Cypress", 3, (1, 1, 3.2), disp=0.12),
                ico((-0.1, -0.08, 1.8), 0.66, cypress_m, "Cypress", 3, (1, 1, 2.0), disp=0.14)]
    CY = proto("Cypress", cy_parts)
    for sx in (-1, 1):
        for y in range(-20, -2, 3):
            inst(CY, (sx * 3.6, y + 0.5, 0), R.uniform(0, 360), R.uniform(0.9, 1.1))
            for k in range(3):
                ico((sx * 2.0, y + k * 1.0, 0.25), 0.32, bush_m, "Boxwood", 2, (1, 1, 0.75), disp=0.08)
        for y in range(-24, 6, 4):           # cypresses along the side walls too (not where the kitchen stands)
            inst(CY, (sx * 13.2, y, 0), R.uniform(0, 360), R.uniform(0.95, 1.15))

    # ---------------- garden walls + lamps
    for sx in (-1, 1):
        P.box((sx * 14.1, -4.5, 1.6), (0.25, 39, 3.2), brick, "Garden wall")
        P.box((sx * 14.1, -4.5, 3.25), (0.4, 39, 0.1), stone, "Wall cap")
    P.box((0, -24.1, 1.6), (28, 0.25, 3.2), brick, "Garden wall")
    lamp_glass = P.emit("Lamp glass", (1.0, 0.8, 0.5), 25)
    H["emit_mats"].append(lamp_glass)
    for sx in (-1, 1):
        for y in (-20, -12, -4):
            P.box((sx * 13.85, y, 2.3), (0.1, 0.18, 0.3), dark_steel, "Wall lamp")
            P.box((sx * 13.75, y, 2.3), (0.1, 0.14, 0.24), lamp_glass, "Wall lamp glass")
            H["lights"].append(P.area_light((sx * 13.6, y, 2.3), (sx * 10, y, 0), 60, 0.3, (1.0, 0.75, 0.45), name="Wall light"))

    # ---------------- tables (one prototype, instanced)
    parts = [P.cyl((0, 0, 0.74), (0, 0, 0.76), 0.85, cloth, "Table top", 48),
             cone((0, 0, 0.0), 0.92, 0.86, 0.75, cloth, "Table skirt", 48),
             P.cyl((0, 0, 0.76), (0, 0, 0.9), 0.07, glass_m, "Vase"),
             P.cyl((0, 0, 0.76), (0, 0, 0.8), 0.22, plate_m, "Fruit bowl", 24)]
    for k in range(9):
        a = k * 0.7
        parts.append(P.sphere((0.1 * math.cos(a), 0.1 * math.sin(a), 0.84 + 0.04 * (k % 3)), 0.045, fruit[k % 5], "Fruit"))
    for k in range(9):
        a = k * 2.1
        parts.append(P.sphere((0.06 * math.cos(a), 0.06 * math.sin(a), 1.0 + 0.06 * (k % 3)), 0.06,
                              [rose_w, rose_p, rose_w][k % 3], "Centre rose", (1, 1, 0.8)))
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        parts.append(ico((0.1 * math.cos(a), 0.1 * math.sin(a), 0.95), 0.07, leaf, "Centre leaves", 1, (1.6, 0.6, 0.3)))
    for k in range(8):
        a = k * math.pi / 4
        c, s = math.cos(a), math.sin(a)
        parts.append(P.cyl((0.62 * c, 0.62 * s, 0.76), (0.62 * c, 0.62 * s, 0.77), 0.12, plate_m, "Plate", 24))
        parts.append(P.cyl((0.52 * c + 0.12 * s, 0.52 * s - 0.12 * c, 0.76), (0.52 * c + 0.12 * s, 0.52 * s - 0.12 * c, 0.88), 0.03, glass_m, "Glass"))
        # chair with a white cover + gold sash
        cx, cy = 1.15 * c, 1.15 * s
        ch = [P.box((cx, cy, 0.45), (0.46, 0.46, 0.06), satin, "Chair seat", bevel=0.02),
              cone((cx, cy, 0.0), 0.27, 0.25, 0.45, satin, "Chair skirt", 4),
              P.box((cx + 0.21 * c, cy + 0.21 * s, 0.75), (0.06, 0.44, 0.6), satin, "Chair back", rot=(0, 0, a), bevel=0.03),
              P.box((cx + 0.24 * c, cy + 0.24 * s, 0.68), (0.02, 0.46, 0.09), sash, "Sash", rot=(0, 0, a))]
        ch[1].rotation_euler.z = a + math.pi / 4
        parts += ch
    for k in range(2):
        parts.append(P.cyl((0.25 - 0.5 * k, 0.3, 0.76), (0.25 - 0.5 * k, 0.3, 1.02), 0.035, bottle_m, "Water bottle"))
    TB = proto("Table", parts)
    tables, rots = [], []
    for sx in (-1, 1):
        for i, y in enumerate((-19, -15.5, -12, -8.5, -5)):
            for x in (6.5, 10.5):
                tables.append(Vector((sx * x + R.uniform(-0.3, 0.3), y + R.uniform(-0.3, 0.3), 0)))
                rots.append(R.uniform(0, 45))
                inst(TB, tables[-1], rots[-1])
    H["tables"] = list(zip(tables, rots))

    # ---------------- dance floor + stage + flower wall
    P.box((0, 3.0, 0.02), (10, 8, 0.04), wood_m, "Dance floor")
    for x in (-5.05, 5.05):
        P.box((x, 3.0, 0.03), (0.1, 8, 0.06), gold, "Dance floor trim")
    P.box((0, STAGE_Y, 0.25), (8.6, 3.2, 0.5), P.mat("Stage carpet", (0.55, 0.08, 0.1), 0.9), "Stage")
    P.box((0, STAGE_Y - 1.62, 0.25), (8.6, 0.04, 0.5), gold, "Stage edge")
    for k in range(3):                         # steps
        P.box((0, STAGE_Y - 1.75 - 0.3 * k, 0.4 - 0.15 * k - 0.075), (2.2, 0.3, 0.15 * (3 - k)), P.mat("Step carpet", (0.55, 0.08, 0.1), 0.9), "Step")
    # the two seats (جایگاه)
    for x, nm in ((GROOM_SEAT.x, "Groom seat"), (BRIDE_SEAT.x, "Bride seat")):
        P.box((x, STAGE_Y, 0.95), (0.75, 0.7, 0.14), satin, nm, bevel=0.04)
        P.box((x, STAGE_Y + 0.33, 1.55), (0.8, 0.1, 1.2), satin, nm + " back", bevel=0.05)
        torus((x, STAGE_Y + 0.36, 2.0), 0.35, 0.035, gold, nm + " crest", rot=(math.radians(90), 0, 0))
        for sx in (-1, 1):
            P.box((x + sx * 0.38, STAGE_Y, 1.15), (0.08, 0.68, 0.08), gold, nm + " arm", bevel=0.02)
            for sy in (-1, 1):
                P.cyl((x + sx * 0.33, STAGE_Y + sy * 0.3, 0.5), (x + sx * 0.33, STAGE_Y + sy * 0.3, 0.9), 0.035, gold, nm + " leg")
    # flower wall behind the seats
    P.box((0, STAGE_Y + 1.35, 2.0), (6.5, 0.15, 3.0), P.mat("Flower wall base", (0.2, 0.3, 0.15), 0.8), "Flower wall")
    fw = []
    for i in range(2200):
        x, z = R.uniform(-3.2, 3.2), R.uniform(0.6, 3.45)
        if abs(x) < 2.4 and z < 3.0 and R.random() < 0.0:
            continue
        m = R.choice([rose_w, rose_w, rose_p, rose_w, rose_p, rose_r]) if R.random() < 0.85 else leaf
        fw.append((x, z, m))
    rose_protos = {}
    for m in (rose_w, rose_p, rose_r, leaf):
        o = ico((0, 0, 0), 0.055, m, "Rose " + m.name, 2, (1, 0.7, 1), disp=0.03)
        rose_protos[m.name] = proto("Rose " + m.name, [o])
    for x, z, m in fw:
        inst(rose_protos[m.name], (x, STAGE_Y + 1.25, z), R.uniform(0, 360), R.uniform(0.8, 1.3))
    img_plane((0, STAGE_Y + 1.15, 3.75), 4.8, 1.2, "Banner", "banner", strength=1.2)
    # flower arch posts
    for sx in (-1, 1):
        P.cyl((sx * 3.6, STAGE_Y - 1.2, 0.5), (sx * 3.6, STAGE_Y - 1.2, 3.6), 0.05, gold, "Arch post")
        for i in range(40):
            z = R.uniform(0.7, 3.6)
            inst(rose_protos[R.choice([rose_w.name, rose_p.name, leaf.name])], (sx * 3.6 + R.uniform(-0.15, 0.15), STAGE_Y - 1.2 + R.uniform(-0.15, 0.15), z), R.uniform(0, 360), 1.3)
    curve_line(((-3.6, STAGE_Y - 1.2, 3.6), (3.6, STAGE_Y - 1.2, 3.6)), 0.05, gold, "Arch top", sag=-0.5)
    # the bride's bouquet (on her seat after she is gone)
    bq = [cone((0, 0, -0.18), 0.02, 0.05, 0.18, P.mat("Ribbon", (0.95, 0.93, 0.9), 0.4), "Bouquet stems", 12)]
    for k in range(14):
        a = k * 2.4
        rr = 0.03 + 0.012 * k
        bq.append(ico((rr * math.cos(a), rr * math.sin(a), 0.02 - 0.003 * k), 0.035, rose_w if k % 3 else rose_p, "Bouquet rose", 2, (1, 1, 0.8)))
    bouquet = P.empty("Bouquet")
    for o in bq:
        o.parent = bouquet
    H["bouquet"] = bouquet
    # welcome easel
    for sx in (-1, 1):
        P.cyl((-6.8 + sx * 0.3, -2.0, 0), (-6.8 + sx * 0.25, -1.9, 1.8), 0.02, gold, "Easel leg")
    img_plane((-6.8, -2.06, 1.3), 0.8, 1.1, "Welcome sign", "welcome", rz=180, strength=0.2)

    # ---------------- DJ booth, speakers, light truss
    P.box((-8.2, 5.0, 0.5), (1.8, 0.8, 1.0), black, "DJ booth", bevel=0.02)
    img_plane((-8.2, 4.58, 0.55), 1.6, 0.46, "DJ sign", "dj", rz=0, strength=2.0)
    P.box((-8.2, 5.0, 1.04), (0.9, 0.5, 0.06), dark_steel, "Mixer")
    for sx in (-1, 1):
        sp = Vector((sx * 6.0, 7.6, 0))
        P.cyl(sp, sp + Vector((0, 0, 1.4)), 0.025, dark_steel, "Speaker stand")
        P.box(sp + Vector((0, 0, 1.75)), (0.5, 0.45, 0.75), black, "Speaker", bevel=0.03)
        for z, r in ((1.62, 0.15), (1.95, 0.07)):
            P.cyl(sp + Vector((0, -0.23, z)), sp + Vector((0, -0.24, z)), r, dark_steel, "Woofer", 24)
    for sx in (-1, 1):
        P.cyl((sx * 5.4, 7.8, 0), (sx * 5.4, 7.8, 4.2), 0.06, steel, "Truss post")
    P.cyl((-5.4, 7.8, 4.2), (5.4, 7.8, 4.2), 0.06, steel, "Truss beam")
    cols = [(1.0, 0.2, 0.6), (0.3, 0.4, 1.0), (1.0, 0.6, 0.2), (0.4, 1.0, 0.6)]
    H["movers"] = []
    for i, x in enumerate((-3.6, -1.2, 1.2, 3.6)):
        P.box((x, 7.8, 4.05), (0.25, 0.25, 0.3), black, "Moving head", bevel=0.03)
        bpy.ops.object.light_add(type="SPOT", location=(x, 7.7, 3.9))
        s = bpy.context.object
        s.name = "Mover"
        s.data.energy = 900
        s.data.spot_size = math.radians(22)
        s.data.spot_blend = 0.5
        s.data.color = cols[i]
        H["lights"].append(s)
        H["movers"].append(s)

    # ---------------- string lights (ریسه) across the garden
    poles = []
    for sx in (-1, 1):
        for y in (-20, -14, -8, -2, 4):
            p = Vector((sx * 5.0, y, 0))
            P.cyl(p, p + Vector((0, 0, 4.2)), 0.05, dark_steel, "Light pole")
            poles.append(p + Vector((0, 0, 4.2)))
    bulb_o = P.sphere((0, 0, 0), 0.035, bulb_m, "Bulb")
    BULB = proto("Bulb", [bulb_o])
    def string(a, b, sag):
        curve_line((a, b), 0.006, cable, "String", sag)
        n = int((b - a).length / 0.45)
        for i in range(1, n):
            u = i / n
            p = a.lerp(b, u) - Vector((0, 0, sag * 4 * u * (1 - u) + 0.05))
            H["bulbs"].append(inst(BULB, p, 0))
    for y in (-20, -14, -8, -2, 4):
        string(Vector((-5.0, y, 4.2)), Vector((5.0, y, 4.2)), 0.7)
    for sx in (-1, 1):
        for y0, y1 in ((-20, -14), (-14, -8), (-8, -2), (-2, 4)):
            string(Vector((sx * 5.0, y0, 4.2)), Vector((sx * 5.0, y1, 4.2)), 0.5)
            string(Vector((sx * 5.0, y0, 4.2)), Vector((sx * 13.9, y0 + 3, 3.1)), 0.6)
    string(Vector((-5.0, 4, 4.2)), Vector((-4.0, 7.8, 4.2)), 0.3)
    string(Vector((5.0, 4, 4.2)), Vector((4.0, 7.8, 4.2)), 0.3)
    # the bulbs light the garden through a few soft warm lights
    for y in (-18, -12, -6, 0, 4.5):
        for x in (-8.5, 0, 8.5):
            H["lights"].append(P.area_light((x, y, 3.6), (x, y, 0), 260 if x else 220, 3.5, (1.0, 0.72, 0.42), name="String glow"))
    H["lights"].append(P.area_light((0, STAGE_Y - 2.5, 4.0), (0, STAGE_Y, 1.2), 700, 3.0, (1.0, 0.85, 0.7), name="Stage key"))
    H["lights"].append(P.area_light((0, STAGE_Y + 0.6, 3.9), (0, STAGE_Y + 1.3, 1.5), 250, 3.0, (1.0, 0.8, 0.75), name="Flower wall light"))

    # ---------------- the hall building (behind the stage)
    HY = 11.6
    P.box((-3.0, HY + 1.8, 3.5), (22, 3.6, 7.0), plaster, "Hall")
    P.box((-3.0, HY - 0.02, 6.6), (22, 0.08, 0.5), kashi, "Kashi band")
    P.box((-3.0, HY + 1.8, 7.1), (22.4, 3.8, 0.2), stone, "Hall cornice")
    for x in (-12, -9, -6, 6):
        if abs(x) < 4.5:
            continue
        for z in (1.8, 4.7):
            P.box((x, HY - 0.03, z), (1.3, 0.06, 1.8), win_m, "Hall window")
            P.box((x, HY - 0.07, z + 0.95), (1.5, 0.08, 0.12), stone, "Window head")
            torus((x, HY - 0.06, z + 0.9), 0.65, 0.05, stone, "Window arch", rot=(math.radians(90), 0, 0))
            for k in (-1, 1):
                P.box((x + k * 0.7, HY - 0.06, z), (0.1, 0.06, 1.9), stone, "Window jamb")
            P.box((x, HY - 0.06, z - 0.95), (1.6, 0.18, 0.08), stone, "Sill")
            P.box((x, HY - 0.06, z), (0.04, 0.05, 1.8), dark_steel, "Mullion")
    # ---------------- kitchen annex
    P.box(((KX0 + KX1) / 2, (KY0 + KY1) / 2, -0.04), (KX1 - KX0, KY1 - KY0, 0.08), floor_k, "Kitchen floor")
    P.box(((KX0 + KX1) / 2, (KY0 + KY1) / 2, 3.1), (KX1 - KX0 + 0.3, KY1 - KY0 + 0.3, 0.2), cement, "Kitchen roof")
    def kwall(a, b, holes, name, outer):
        """wall from a to b (axis aligned), holes = [(centre along, width, height)]"""
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        d = (b - a).normalized()
        cuts = [0.0] + sum([[c - w_ / 2, c + w_ / 2] for c, w_, h_ in sorted(holes)], []) + [L]
        for i in range(0, len(cuts), 2):
            u0, u1 = cuts[i], cuts[i + 1]
            if u1 - u0 > 0.01:
                c = a + d * ((u0 + u1) / 2)
                sz = (u1 - u0, 0.22, 3.0) if abs(d.x) > 0.5 else (0.22, u1 - u0, 3.0)
                P.box((c.x, c.y, 1.5), sz, outer, name)
                sz2 = (u1 - u0, 0.01, 3.0) if abs(d.x) > 0.5 else (0.01, u1 - u0, 3.0)
                inward = Vector(((KX0 + KX1) / 2 - c.x, (KY0 + KY1) / 2 - c.y))
                inward = Vector((inward.x, 0)).normalized() if abs(d.x) < 0.5 else Vector((0, inward.y)).normalized()
                ci = c + inward * 0.12
                P.box((ci.x, ci.y, 1.5), sz2, tile_k, name + " tiles")
        for c_, w_, h_ in holes:
            c = a + d * c_
            sz = (w_, 0.22, 3.0 - h_) if abs(d.x) > 0.5 else (0.22, w_, 3.0 - h_)
            P.box((c.x, c.y, (3.0 + h_) / 2), sz, outer, name + " over")
    kwall((KX0, KY0), (KX0, KY1), [(K_DOOR.y - KY0, 1.0, 2.15)], "Kitchen west wall", plaster)
    kwall((KX1, KY0), (KX1, KY1), [(K_BACK.y - KY0, 0.95, 2.1)], "Kitchen east wall", brick)
    kwall((KX0, KY0), (KX1, KY0), [(3.0, 1.4, 1.2)], "Kitchen south wall", plaster)
    kwall((KX0, KY1), (KX1, KY1), [], "Kitchen north wall", plaster)
    # windows (frosted, moonlight) — the 1.2 m hole above sill height on the south wall
    P.box((KX0 + 3.0, KY0, 0.6), (1.4, 0.22, 1.2), plaster, "Under window")
    P.box((KX0 + 3.0, KY0, 1.9), (1.4, 0.04, 1.0), P.glass("Kitchen window glass", (0.8, 0.85, 0.9), 0.25), "Kitchen window")
    P.box((KX0 + 3.0, KY0, 2.65), (1.4, 0.22, 0.5), plaster, "Over window")
    # the kitchen sign + doors (hinged)
    img_plane((KX0 - 0.13, K_DOOR.y, 2.5), 0.9, 0.3, "Kitchen sign", "kitchen", rz=90)
    doors = {}
    for nm, pos, ax, width, h in (("kdoor", K_DOOR, "x", 1.0, 2.15), ("back", K_BACK, "x", 0.95, 2.1)):
        hinge = P.empty(nm + " hinge", (pos.x, pos.y - width / 2, 0))
        leaf_ = P.box((pos.x, pos.y, h / 2), (0.05, width - 0.02, h), door_m if nm == "kdoor" else dark_steel, nm + " leaf", bevel=0.01)
        handle = P.box((pos.x - 0.05, pos.y + width / 2 - 0.12, 1.0), (0.06, 0.14, 0.025), steel, nm + " handle")
        handle2 = P.box((pos.x + 0.05, pos.y + width / 2 - 0.12, 1.0), (0.06, 0.14, 0.025), steel, nm + " handle")
        for o in (leaf_, handle, handle2):
            P.parent_keep(o, hinge)
        hinge.rotation_mode = "XYZ"
        doors[nm] = hinge
    H["doors"] = doors
    # kitchen contents
    for x0, x1, y in ((9.0, 12.6, 14.55),):     # steel counter along the north wall
        P.box(((x0 + x1) / 2, y, 0.45), (x1 - x0, 0.7, 0.9), steel, "Counter", bevel=0.01)
    for i, x in enumerate((9.6, 10.9, 12.2)):     # gas burners with huge pots (دیگ)
        P.box((x, 14.5, 0.98), (1.0, 0.6, 0.12), dark_steel, "Burner")
        r = 0.42 if i != 1 else 0.5
        P.cyl((x, 14.45, 1.04), (x, 14.45, 1.04 + 0.6), r, steel, "Pot (دیگ)", 32)
        torus((x, 14.45, 1.64), r, 0.02, steel, "Pot rim")
        P.cyl((x, 14.45, 1.64), (x, 14.45, 1.66), r - 0.02, P.mat("Pot lid", (0.65, 0.66, 0.68), 0.3, 1.0), "Pot lid", 32)
    P.box((13.6, 13.4, 0.45), (0.7, 2.2, 0.9), steel, "Side counter", bevel=0.01)
    for k in range(5):                            # stacked rice trays + rice sacks
        P.box((13.6, 13.0, 0.93 + 0.06 * k), (0.55, 0.75, 0.05), steel, "Rice tray")
    rice_m = P.image("Rice sack", os.path.join(TEX, "rice.png"), 0, 0.9)
    for k, (x, y) in enumerate(((9.2, 7.6), (9.75, 7.6), (9.45, 7.65))):
        P.box((x, y, 0.22 + (0.44 if k == 2 else 0)), (0.5, 0.3, 0.44), rice_m, "Rice sack", bevel=0.06)
    soda_m = P.image("Soda crate", os.path.join(TEX, "soda.png"), 0, 0.5)
    for i in range(3):
        for j in range(4):
            P.box((11.0 + i * 0.5, 7.45, 0.15 + j * 0.3), (0.45, 0.32, 0.28), soda_m, "Soda crate")
    P.box((12.9, 10.6, 0.45), (0.9, 1.6, 0.9), steel, "Prep table", bevel=0.01)
    P.box((12.9, 10.6, 0.15), (0.85, 1.5, 0.02), steel, "Prep shelf")
    for k in range(8):                            # tea glasses on a tray + samovar
        P.cyl((12.7 + 0.08 * (k % 4), 10.2 + 0.1 * (k // 4), 0.9), (12.7 + 0.08 * (k % 4), 10.2 + 0.1 * (k // 4), 0.99), 0.025, glass_m, "Tea glass")
    P.cyl((12.9, 11.0, 0.9), (12.9, 11.0, 1.35), 0.17, steel, "Samovar", 24)
    P.sphere((12.9, 11.0, 1.4), 0.12, steel, "Samovar top")
    # the big double fridge (Negar hides beside it, in the corner)
    P.box((FRIDGE.x, FRIDGE.y, 1.05), (0.8, 1.3, 2.1), P.mat("Fridge", (0.85, 0.86, 0.87), 0.2, 0.6), "Fridge", bevel=0.02)
    P.box((FRIDGE.x - 0.42, FRIDGE.y, 1.05), (0.02, 0.02, 2.0), dark_steel, "Fridge gap")
    for sy in (-1, 1):
        P.box((FRIDGE.x - 0.44, FRIDGE.y + sy * 0.12, 1.2), (0.04, 0.03, 0.5), steel, "Fridge handle")
    for k in range(6):                            # stacked plastic chairs
        P.box((9.4, 12.0, 0.45 + 0.08 * k), (0.5, 0.5, 0.04), P.mat("Plastic chair", (0.95, 0.95, 0.93), 0.4), "Stacked chair")
    P.box((9.4, 12.22, 0.9), (0.5, 0.05, 0.8), P.mat("Plastic chair", (0.95, 0.95, 0.93), 0.4), "Stacked chair back")
    H["kitchen_lights"] = [P.area_light((11.2, 11.0, 2.95), (11.2, 11.0, 0), 160, 1.5, (0.9, 0.95, 1.0), name="Kitchen tube")]
    H["lights"] += H["kitchen_lights"]
    P.box((11.2, 11.0, 2.97), (1.4, 0.2, 0.05), P.mat("Tube", (0.95, 0.95, 0.95), 0.3), "Tube fitting")
    # moonlight through the window
    P.area_light((KX0 + 3.0, KY0 - 1.0, 2.0), (KX0 + 3.0, KY0 + 3, 0.0), 30, 1.2, (0.5, 0.6, 1.0), name="Window moon")

    # ---------------- back alley (کوچه)
    P.box((16.3, 10, -0.06), (4.6, 34, 0.1), asphalt, "Alley asphalt")
    P.box((18.4, 10, -0.04), (0.5, 34, 0.1), cement, "Alley pavement")
    P.box((17.95, 10, -0.1), (0.35, 34, 0.12), P.mat("Jube", (0.2, 0.2, 0.2), 0.6), "Jube (جوی)")
    P.box((14.1, 0, 1.6), (0.25, 13.5, 3.2), brick, "Alley wall south")   # garden wall seen from the alley already exists
    P.box((14.1, 20.5, 1.6), (0.25, 11, 3.2), brick, "Alley wall north")
    # houses on the far side: brick facades, windows with grilles, metal doors
    grille = P.mat("Grille", (0.15, 0.25, 0.2), 0.5, 0.6)
    house_door = P.mat("Metal house door", (0.25, 0.35, 0.3), 0.5, 0.5)
    for i, y in enumerate(range(-6, 26, 6)):
        P.box((18.9, y + 3, 3.5), (0.3, 6, 7.0), brick if i % 2 else P.tiles("Facade stone", (0.85, 0.8, 0.7), (0.8, 0.74, 0.64), (0.7, 0.66, 0.6), size=0.3, width=0.6, gap=0.006, wall=True), "House facade")
        P.box((18.7, y + 1.5, 1.1), (0.06, 1.0, 2.2), house_door, "House door")
        P.box((18.66, y + 1.8, 1.15), (0.04, 0.08, 0.04), steel, "Door knob")
        for z in (1.6, 4.4):
            P.box((18.72, y + 4.0, z), (0.04, 1.4, 1.2), P.emit("House window", (1.0, 0.78, 0.5), 0.35 if (i + int(z)) % 3 else 0.02), "House window")
            for k in range(6):
                P.box((18.66, y + 3.35 + 0.26 * k, z), (0.02, 0.02, 1.2), grille, "Window grille")
        P.box((18.6, y + 4.0, 5.6), (0.5, 1.6, 0.08), cement, "Balcony")
    img_plane((18.68, 18.0, 2.6), 0.6, 0.24, "Bonbast sign", "bonbast", rz=-90)
    # electric pole + street lamp + wires
    P.cyl((15.0, 2.0, 0), (15.0, 2.0, 7.5), 0.1, cement, "Electric pole")
    P.cyl((15.0, 2.0, 6.0), (16.2, 2.0, 6.2), 0.03, dark_steel, "Lamp arm")
    P.box((16.3, 2.0, 6.1), (0.5, 0.25, 0.12), dark_steel, "Street lamp")
    al = P.emit("Street lamp glass", (1.0, 0.72, 0.35), 20)
    P.box((16.3, 2.0, 6.03), (0.42, 0.2, 0.02), al, "Street lamp glass")
    P.area_light((16.3, 2.0, 5.95), (16.3, 2.0, 0), 900, 0.6, (1.0, 0.68, 0.35), name="Street lamp light")
    # a second street lamp further up the alley + a bulb over the kitchen back door
    P.cyl((18.55, 15.0, 0), (18.55, 15.0, 6.5), 0.09, cement, "Electric pole")
    P.cyl((18.55, 15.0, 6.0), (17.4, 15.0, 6.2), 0.03, dark_steel, "Lamp arm")
    P.box((17.3, 15.0, 6.1), (0.5, 0.25, 0.12), dark_steel, "Street lamp")
    P.box((17.3, 15.0, 6.03), (0.42, 0.2, 0.02), al, "Street lamp glass")
    P.area_light((17.3, 15.0, 5.95), (17.3, 15.0, 0), 900, 0.6, (1.0, 0.68, 0.35), name="Street lamp light")
    P.box((14.32, 12.0, 2.45), (0.14, 0.2, 0.2), lamp_glass, "Back door lamp")
    P.area_light((14.5, 12.0, 2.4), (15.6, 11.0, 0), 140, 0.3, (1.0, 0.75, 0.45), name="Back door lamp light")
    curve_line(((15.0, 2.0, 7.3), (15.0, 26.0, 7.0)), 0.01, cable, "Wire", 0.6)
    curve_line(((15.0, 2.0, 7.0), (18.7, 8.0, 6.0)), 0.008, cable, "Wire", 0.4)
    # a gas meter box + a plant pot by a door (alley clutter)
    P.box((18.6, 7.6, 1.2), (0.3, 0.5, 0.6), P.mat("Meter box", (0.85, 0.78, 0.3), 0.5, 0.3), "Gas meter box")
    P.cyl((18.5, 13.4, 0), (18.5, 13.4, 0.45), 0.25, P.mat("Clay pot", (0.6, 0.33, 0.22), 0.8), "Pot")
    ico((18.5, 13.4, 0.75), 0.4, leaf, "Geranium", 2, (1, 1, 0.8), disp=0.1)
    # parked hatchback (made-up make), facing +y
    build_car(CAR)
    return H


def build_car(c):
    """small Iranian-style hatchback from a real side profile, made-up badge, plate without region"""
    import bmesh
    body = P.mat("Car paint", (0.8, 0.8, 0.82), 0.25, 0.4)
    P._bsdf(body).inputs["Coat Weight"].default_value = 1.0
    glass = P.mat("Car glass", (0.04, 0.05, 0.06), 0.04)
    rubber = P.mat("Tyre", (0.03, 0.03, 0.03), 0.8)
    rim = P.mat("Rim", (0.7, 0.7, 0.72), 0.3, 1.0)
    chrome = P.mat("Chrome", (0.85, 0.85, 0.87), 0.1, 1.0)
    head = P.mat("Headlight", (0.95, 0.95, 1.0), 0.05)
    tail = P.mat("Tail light", (0.6, 0.02, 0.02), 0.2)
    dark = P.mat("Car trim", (0.06, 0.06, 0.06), 0.5)
    x, y = c.x, c.y
    W = 1.62
    # side profile (y forward, z up): hatchback
    prof = [(-1.9, 0.32), (-1.95, 0.62), (-1.88, 0.95), (-1.62, 1.38), (-0.75, 1.45), (0.25, 1.4), (0.95, 1.0),
            (1.85, 0.86), (1.95, 0.62), (1.9, 0.32), (1.55, 0.3), (1.5, 0.55), (0.95, 0.55), (0.9, 0.3),
            (-0.95, 0.3), (-1.0, 0.55), (-1.55, 0.55), (-1.6, 0.32)]
    me = bpy.data.meshes.new("Car body")
    bm = bmesh.new()
    vs = [bm.verts.new((-W / 2, py, pz)) for py, pz in prof]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.x += W
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Car body", me)
    bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, 0)
    o.data.materials.append(body)
    bv = o.modifiers.new("bevel", "BEVEL")
    bv.width = 0.09
    bv.segments = 4
    bv.limit_method = "ANGLE"
    o.modifiers.new("smooth", "WEIGHTED_NORMAL")
    for p in o.data.polygons:
        p.use_smooth = True
    # glass: windscreen, rear, sides (dark panels just outside the shell)
    def quad(pts, m, name):
        mm = bpy.data.meshes.new(name)
        mm.from_pydata([Vector(q) for q in pts], [], [list(range(len(pts)))])
        ob = bpy.data.objects.new(name, mm)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (x, y, 0)
        ob.data.materials.append(m)
        return ob
    hw = W / 2 - 0.1
    quad([(-hw, 0.9, 1.02), (hw, 0.9, 1.02), (hw * 0.92, 0.27, 1.38), (-hw * 0.92, 0.27, 1.38)], glass, "Windscreen")
    quad([(-hw, -1.86, 0.98), (hw, -1.86, 0.98), (hw * 0.92, -1.63, 1.35), (-hw * 0.92, -1.63, 1.35)], glass, "Rear glass")
    for sx in (-1, 1):
        xx = sx * (W / 2 + 0.006)
        quad([(xx, -1.55, 1.0), (xx, 0.85, 1.0), (xx, 0.22, 1.36), (xx, -1.5, 1.36)], glass, "Side glass")
        quad([(xx, -0.35, 1.0), (xx, -0.28, 1.0), (xx, -0.28, 1.37), (xx, -0.35, 1.37)], dark, "B pillar")
        P.box((x + sx * (W / 2 + 0.07), y + 0.8, 1.02), (0.1, 0.17, 0.11), body, "Mirror", bevel=0.03)
        for yy in (-1.25, 1.22):
            P.cyl((x + sx * 0.68, y + yy, 0.3), (x + sx * 0.8, y + yy, 0.3), 0.3, rubber, "Tyre", 32)
            P.cyl((x + sx * 0.805, y + yy, 0.3), (x + sx * 0.815, y + yy, 0.3), 0.19, rim, "Rim", 24)
            for k in range(5):
                a_ = k * 2 * math.pi / 5
                P.box((x + sx * 0.817, y + yy + 0.1 * math.cos(a_), 0.3 + 0.1 * math.sin(a_)), (0.01, 0.05, 0.05), chrome, "Lug")
        P.box((x + sx * (W / 2 + 0.01), y + 0.1, 0.88), (0.02, 0.18, 0.025), chrome, "Door handle")
        P.box((x + sx * (W / 2 + 0.01), y - 0.9, 0.88), (0.02, 0.18, 0.025), chrome, "Door handle")
        P.box((x + sx * (W / 2 + 0.005), y - 0.3, 0.95), (0.01, 2.3, 0.008), dark, "Door line")
        P.box((x + sx * 0.55, y + 1.93, 0.76), (0.34, 0.05, 0.15), head, "Headlight", bevel=0.02)
        P.box((x + sx * 0.6, y - 1.93, 0.82), (0.24, 0.05, 0.22), tail, "Tail light", bevel=0.02)
    P.box((x, y + 1.95, 0.66), (0.5, 0.03, 0.12), dark, "Car grille")
    P.box((x, y + 1.97, 0.4), (W - 0.02, 0.1, 0.17), dark, "Bumper", bevel=0.03)
    P.box((x, y - 1.97, 0.4), (W - 0.02, 0.1, 0.17), dark, "Bumper", bevel=0.03)
    P.cyl((x, y + 1.965, 0.66), (x, y + 1.98, 0.66), 0.045, chrome, "Badge (made-up)", 24)
    plate = img_plane((x, y - 2.03, 0.55), 0.52, 0.11, "Car plate", "plate", rz=180)
    return plate
