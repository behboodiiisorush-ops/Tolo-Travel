"""Mr Kazemi's living room (another Tehran flat, built on the necklace/yalda room): sage-green painted walls, a dinner
table for six with tea, fruit, sweets, a blue vase with the rent money (an envelope of banknotes) under it, Arin's new phone,
Mom's handbag; a gilded mirror with two candlesticks (آینه‌شمعدان) on a console by the front door, sofa, gas heater,
wall clock, painting, plain curtains, afternoon light.    import room; R = room.build()
Room: x -2.6..2.6, y -2.8..3.0, z 0..2.8. Table centre (0, KY). «من» sits at the south end looking +Y."""
import os, math, random
import bpy, bmesh
from mathutils import Vector
import props as P

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "yalda", "tex")
X0, X1, Y0, Y1, H = -2.6, 2.6, -2.8, 3.0, 2.8
KY = 0.15                                # korsi centre y
TOP = 0.76                               # table top
TX, TY = 0.95, 1.95                      # table size (long side along y)
SEAT_Z = 0.47                            # chair seat height
CHAIR_BACK = 0.08                        # chair seat centre behind the sitter's hip point
# seats (facing: 0 = +Y, 90 = -X, -90 = +X, 180 = -Y)
SEAT = {"me": (Vector((0.0, KY - 1.18, 0)), 0.0), "kazemi": (Vector((0.0, KY + 1.12, 0)), 180.0),
        "mom": (Vector((-0.74, KY - 0.22, 0)), -90.0), "kian": (Vector((-0.74, KY + 0.5, 0)), -90.0),
        "arin": (Vector((0.74, KY - 0.22, 0)), 90.0), "mahsa": (Vector((0.74, KY + 0.5, 0)), 90.0)}
VASE = Vector((0.28, KY + 0.27, 0))      # the vase; the money envelope under it, sticking out towards Mahsa
PHONE = Vector((0.42, KY - 0.2, 0))     # Arin's new phone
BAG = Vector((-0.33, KY - 0.44, 0))      # Mom's handbag
MIRROR = (-0.85, 0.35, 0.72, 1.92)       # mirror on the west wall: y0, y1, z0, z1
BAL = (0.55, 2.25)                        # balcony door x range in the north wall
ENT_Y = (1.15, 2.1)                       # front door y range in the west wall
KIT_Y = (-2.15, -1.15)                    # kitchen doorway y range in the west wall
CLOCK = Vector((-1.15, Y1 - 0.035, 2.02))
rnd = random.Random(9)


def imgmat(name, fn, rough=0.8, scale=None, coords="UV", emit=0.0):
    m = P.image(name, os.path.join(TEX, fn), strength=emit, rough=rough)
    if scale:
        nt = m.node_tree
        tx = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale[0], scale[1], 1)
        nt.links.new(tc.outputs[coords], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], tx.inputs["Vector"])
    return m


def mesh_obj(name, verts, faces, m, smooth=True, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if uv:
        lay = me.uv_layers.new()
        for poly in me.polygons:
            for li in poly.loop_indices:
                lay.data[li].uv = uv(me.vertices[me.loops[li].vertex_index].co)
    return o


def quilt():
    """the big korsi quilt: flat over the table, falling softly to the floor, with wrinkles"""
    N = 64; S = 1.25; verts, faces = [], []
    for j in range(N + 1):
        for i in range(N + 1):
            x, y = -S + 2 * S * i / N, -S + 2 * S * j / N
            r = max(abs(x), abs(y))
            if r < 0.5: z = KTOP - 0.005
            else:
                u = min(1, (r - 0.5) / 0.72); z = 0.03 + (KTOP - 0.03) * (1 - u) ** 1.6
            z += 0.018 * math.sin(x * 9 + y * 3) * math.sin(y * 7) * min(1, max(0, r - 0.45) * 3)
            verts.append((x, y + KY, z))
    for j in range(N):
        for i in range(N):
            a = j * (N + 1) + i; faces.append((a, a + 1, a + N + 2, a + N + 1))
    m = P.mat("Quilt", (0.32, 0.1, 0.12), 0.95)
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    br = nt.nodes.new("ShaderNodeTexNoise"); br.inputs["Scale"].default_value = 18; br.inputs["Detail"].default_value = 4
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (0.16, 0.025, 0.04, 1)
    mx.inputs[7].default_value = (0.24, 0.05, 0.06, 1); nt.links.new(br.outputs["Fac"], mx.inputs[0])
    nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
    bs.inputs["Sheen Weight"].default_value = 0.12
    o = mesh_obj("Korsi quilt", verts, faces, m)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.03
    return o


def termeh_cover():
    """the termeh cloth on top, a bit larger than the table, its edges hanging down"""
    N = 30; S = 0.68; verts, faces = [], []
    for j in range(N + 1):
        for i in range(N + 1):
            x, y = -S + 2 * S * i / N, -S + 2 * S * j / N
            r = max(abs(x), abs(y)); z = KTOP + 0.012
            if r > 0.5: z -= (r - 0.5) * 1.1
            verts.append((x, y + KY, z))
    for j in range(N):
        for i in range(N):
            a = j * (N + 1) + i; faces.append((a, a + 1, a + N + 2, a + N + 1))
    o = mesh_obj("Termeh", verts, faces, imgmat("Termeh", "termeh.png", 0.6),
                 uv=lambda co: ((co.x + S) / (2 * S), (co.y - KY + S) / (2 * S)))
    return o


def pomegranate(loc, r=0.045, cut=False):
    m = P.mat("Pomegranate", (0.55, 0.05, 0.07), 0.35)
    o = P.sphere(loc, r, m, "Pomegranate", (1, 1, 0.92))
    P.cyl((loc[0], loc[1], loc[2] + r * 0.85), (loc[0], loc[1], loc[2] + r * 1.15), r * 0.22, m, "Pomegranate crown", 8)
    return o


def build(view="night"):
    sc = bpy.context.scene
    R = {}
    # ---------------------------------------------------------------- shell
    floor = P.box((0, (Y0 + Y1) / 2, -0.05), (X1 - X0, Y1 - Y0, 0.1), P.wood("Parquet", (0.45, 0.3, 0.18)), "Floor")
    carpet = P.plane((0, KY, 0.004), (3.3, 4.4), imgmat("Carpet", "carpet.png", 0.95), name="Carpet")
    WALLM = P.mat("Wall paint", (0.62, 0.69, 0.58), 0.9)                 # sage green paint
    nt_ = WALLM.node_tree; bs_ = nt_.nodes["Principled BSDF"]
    nz = nt_.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60
    bm = nt_.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.04
    nt_.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt_.links.new(bm.outputs["Normal"], bs_.inputs["Normal"])
    P.box((0, (Y0 + Y1) / 2, H + 0.05), (X1 - X0, Y1 - Y0, 0.1), P.mat("Ceiling", (0.92, 0.9, 0.86), 0.9), "Ceiling")
    def wall_with_holes(axis, c, a0, a1, holes, name):
        """a wall along y (axis 'x', at x = c) or along x (axis 'y', at y = c) with door holes [(lo, hi, top)]"""
        cuts = sorted(holes); pos = a0
        for lo, hi, top in cuts + [(a1, a1, 0)]:
            if lo > pos:
                if axis == "x": P.box((c, (pos + lo) / 2, H / 2), (0.1, lo - pos, H), WALLM, name)
                else: P.box(((pos + lo) / 2, c, H / 2), (lo - pos, 0.1, H), WALLM, name)
            if hi > lo and top < H:
                if axis == "x": P.box((c, (lo + hi) / 2, (top + H) / 2), (0.1, hi - lo, H - top), WALLM, name)
                else: P.box(((lo + hi) / 2, c, (top + H) / 2), (hi - lo, 0.1, H - top), WALLM, name)
            pos = max(pos, hi)
    wall_with_holes("y", Y1 + 0.05, X0, X1, [(BAL[0], BAL[1], 2.25)], "North wall")
    wall_with_holes("y", Y0 - 0.05, X0, X1, [], "South wall")
    wall_with_holes("x", X0 - 0.05, Y0, Y1, [(ENT_Y[0], ENT_Y[1], 2.12), (KIT_Y[0], KIT_Y[1], 2.15)], "West wall")
    wall_with_holes("x", X1 + 0.05, Y0, Y1, [], "East wall")
    SKIRT = P.mat("Skirting", (0.38, 0.25, 0.16), 0.5)
    for (a, b, c, axis) in ((X0, X1, Y1 - 0.01, "y"), (X0, X1, Y0 + 0.01, "y"), (Y0, Y1, X1 - 0.01, "x")):
        if axis == "y": P.box(((a + b) / 2, c, 0.05), (b - a, 0.02, 0.1), SKIRT, "Skirting")
        else: P.box((c, (a + b) / 2, 0.05), (0.02, b - a, 0.1), SKIRT, "Skirting")
    # ---------------------------------------------------------------- the dinner table (6 chairs), the necklace
    TW = P.wood("Table wood", (0.32, 0.18, 0.09), planks=False)
    P.box((0, KY, TOP - 0.02), (TX, TY, 0.04), TW, "Table top", bevel=0.01)
    P.box((0, KY, TOP - 0.08), (TX - 0.1, TY - 0.1, 0.08), TW, "Table apron")
    for ex in (-1, 1):
        for ey in (-1, 1):
            P.box((ex * (TX / 2 - 0.08), KY + ey * (TY / 2 - 0.08), (TOP - 0.1) / 2), (0.06, 0.06, TOP - 0.1), TW, "Table leg")
    CLOTH = P.mat("Table runner", (0.62, 0.12, 0.1), 0.85)
    P.box((0, KY, TOP + 0.002), (0.42, TY - 0.1, 0.004), CLOTH, "Table runner (termeh)")
    T = TOP + 0.004
    PLATE = P.mat("China", (0.95, 0.94, 0.9), 0.15)
    GL = P.glass("Tea glass"); TEA = P.mat("Tea", (0.55, 0.18, 0.04), 0.05, trans=0.6)
    R["glasses"] = {}
    for who, (pos, fc) in SEAT.items():
        a = math.radians(fc); fw = Vector((-math.sin(a), math.cos(a), 0))
        if who == "me":
            continue
        p = pos + fw * 0.5
        bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=0.012, location=(p.x, p.y, T + 0.006), vertices=40)
        bpy.context.object.data.materials.append(PLATE); bpy.context.object.name = "Plate"
        g = pos + fw * 0.42 + Vector((fw.y, -fw.x, 0)) * (0.17 if who == "mahsa" else -0.17)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.008, location=(g.x, g.y, T + 0.004), vertices=24)
        bpy.context.object.data.materials.append(PLATE)
        P.cyl((g.x, g.y, T + 0.008), (g.x, g.y, T + 0.088), 0.022, GL, "Estekan", 20)
        if True:
            P.cyl((g.x, g.y, T + 0.01), (g.x, g.y, T + 0.07), 0.019, TEA, "Tea", 20)
        R["glasses"][who] = g
    # my own plate and glass, right under the camera
    mp = SEAT["me"][0] + Vector((0, 0.5, 0))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=0.012, location=(mp.x, mp.y, T + 0.006), vertices=40)
    bpy.context.object.data.materials.append(PLATE)
    P.cyl((mp.x + 0.2, mp.y - 0.05, T + 0.008), (mp.x + 0.2, mp.y - 0.05, T + 0.088), 0.022, GL, "Estekan", 20)
    P.cyl((mp.x + 0.2, mp.y - 0.05, T + 0.01), (mp.x + 0.2, mp.y - 0.05, T + 0.07), 0.019, TEA, "Tea", 20)
    # teapot by Mahsa, a bowl of fruit, a plate of sweets
    tp = Vector((0.3, KY + 0.8, 0))
    P.sphere((tp.x, tp.y, T + 0.08), 0.08, P.mat("Teapot", (0.92, 0.92, 0.95), 0.15), "Teapot", (1, 1, 0.9))
    P.cyl((tp.x + 0.07, tp.y, T + 0.07), (tp.x + 0.14, tp.y, T + 0.13), 0.012, P.mat("Teapot", (0.92, 0.92, 0.95), 0.15), "Spout")
    P.cyl((tp.x, tp.y, T + 0.15), (tp.x, tp.y, T + 0.17), 0.03, P.mat("Teapot lid", (0.8, 0.6, 0.3), 0.3, metal=0.8), "Lid")
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(-0.24, KY + 0.66, T + 0.03)); b = bpy.context.object
    b.scale = (1, 1, 0.4); b.data.materials.append(P.mat("Fruit bowl", (0.8, 0.62, 0.3), 0.2, metal=0.85)); b.name = "Fruit bowl"
    FRUIT = [P.mat("Apple", (0.65, 0.08, 0.06), 0.4), P.mat("Orange", (0.95, 0.5, 0.08), 0.5),
             P.mat("Cucumber", (0.18, 0.35, 0.1), 0.5), P.mat("Banana", (0.95, 0.85, 0.3), 0.5)]
    for k in range(7):
        a_ = k / 7 * 6.28
        P.sphere((-0.24 + 0.07 * math.cos(a_), KY + 0.66 + 0.07 * math.sin(a_), T + 0.09 + 0.02 * (k % 2)), 0.04,
                 FRUIT[k % 4], "Fruit", (1, 1, 0.95) if k % 4 != 2 else (2.2, 0.7, 0.7))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.11, depth=0.015, location=(0.0, KY - 0.05, T + 0.008), vertices=32)
    bpy.context.object.data.materials.append(P.mat("Sweets plate", (0.85, 0.7, 0.35), 0.25, metal=0.8))
    SW = [P.mat("Sweet", c, 0.6) for c in ((0.85, 0.65, 0.35), (0.95, 0.88, 0.7), (0.55, 0.3, 0.15))]
    for k in range(11):
        a_, rr = rnd.uniform(0, 6.28), rnd.uniform(0, 0.07)
        P.box((0.0 + rr * math.cos(a_), KY - 0.05 + rr * math.sin(a_), T + 0.03), (0.035, 0.035, 0.022), rnd.choice(SW), "Sweet",
              rot=(0, 0, a_), bevel=0.006)
    # the blue vase with a few flowers; the rent money (an envelope of banknotes) under it, sticking out to Mahsa's side
    VX = VASE
    VM = P.mat("Vase", (0.08, 0.22, 0.55), 0.15)
    P.cyl((VX.x, VX.y, T), (VX.x, VX.y, T + 0.03), 0.06, VM, "Vase foot", 32)
    P.sphere((VX.x, VX.y, T + 0.1), 0.085, VM, "Vase body", (1, 1, 1.15))
    P.cyl((VX.x, VX.y, T + 0.17), (VX.x, VX.y, T + 0.25), 0.035, VM, "Vase neck", 32)
    GOLDV = P.mat("Vase gold", (0.95, 0.72, 0.3), 0.2, metal=1.0)
    P.cyl((VX.x, VX.y, T + 0.235), (VX.x, VX.y, T + 0.255), 0.042, GOLDV, "Vase rim", 32)
    STEM = P.mat("Stem", (0.15, 0.4, 0.12), 0.6)
    FLW = [P.mat("Flower r", (0.85, 0.1, 0.15), 0.6), P.mat("Flower w", (0.95, 0.92, 0.85), 0.6),
           P.mat("Flower y", (0.95, 0.75, 0.15), 0.6)]
    for k in range(6):
        a_ = k / 6 * 6.28 + 0.3
        tip = (VX.x + 0.07 * math.cos(a_), VX.y + 0.07 * math.sin(a_), T + 0.4 + 0.04 * (k % 3))
        P.cyl((VX.x, VX.y, T + 0.2), tip, 0.004, STEM, "Stem", 6)
        P.sphere(tip, 0.028, FLW[k % 3], "Flower", (1, 1, 0.7))
    money = P.empty("Money", (VX.x, VX.y, T))
    ENV = P.mat("Envelope", (0.97, 0.95, 0.9), 0.7)
    NOTE = P.mat("Banknote", (0.45, 0.62, 0.42), 0.7)
    NOTE2 = P.mat("Banknote 2", (0.72, 0.52, 0.35), 0.7)
    ang = math.radians(15)
    ex, ey = VX.x + 0.07, VX.y - 0.06
    P.parent_keep(P.box((ex, ey, T + 0.004), (0.24, 0.12, 0.006), ENV, "Envelope", rot=(0, 0, ang), bevel=0.002), money)
    for k in range(5):
        d_ = 0.035 + 0.012 * k
        P.parent_keep(P.box((ex + d_ * math.cos(ang) + 0.04, ey + d_ * math.sin(ang) - 0.01 + 0.004 * k, T + 0.009 + 0.0012 * k),
                            (0.16, 0.075, 0.0012), NOTE if k % 2 else NOTE2, "Banknote", rot=(0, 0, ang + 0.05 * (k - 2))), money)
    R["money"] = money
    # the same envelope, to be held in Mahsa's hand for a moment
    hm = P.empty("Money in hand", (0, 0, 0))
    P.parent_keep(P.box((0, 0, 0), (0.22, 0.11, 0.008), ENV, "Envelope in hand"), hm)
    P.parent_keep(P.box((0.04, 0.0, 0.006), (0.16, 0.075, 0.003), NOTE, "Banknote in hand"), hm)
    R["money_hand"] = hm
    # Arin's new phone, screen on
    ph = P.box((PHONE.x, PHONE.y, T + 0.006), (0.075, 0.155, 0.009), P.mat("Phone body", (0.75, 0.72, 0.68), 0.25, metal=0.6),
               "Arin phone", rot=(0, 0, math.radians(15)), bevel=0.004)
    R["phone_glow"] = P.emit("Arin phone screen", (0.55, 0.75, 1.0), 1.2)
    P.parent_keep(P.plane((PHONE.x, PHONE.y, T + 0.0112), (0.066, 0.142), R["phone_glow"], (0, 0, math.radians(15)),
                          "Arin phone screen"), ph)
    R["phone"] = ph
    # Mom's handbag (red leather, a zip on top, two handles)
    BAGM = P.mat("Handbag", (0.45, 0.06, 0.07), 0.45)
    bx, by = BAG.x, BAG.y
    P.box((bx, by, T + 0.09), (0.26, 0.11, 0.17), BAGM, "Handbag", rot=(0, 0, math.radians(-8)), bevel=0.025)
    P.box((bx, by, T + 0.178), (0.22, 0.012, 0.006), P.mat("Zip", (0.75, 0.65, 0.4), 0.3, metal=0.9), "Handbag zip",
          rot=(0, 0, math.radians(-8)))
    for e in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.006, location=(bx, by + e * 0.03, T + 0.18),
                                         rotation=(math.pi / 2, 0, math.radians(-8)))
        h_ = bpy.context.object; h_.scale = (1, 0.8, 1); h_.data.materials.append(BAGM); h_.name = "Handbag handle"
    # chairs
    CW = P.wood("Chair wood", (0.3, 0.17, 0.08), planks=False); CF = P.mat("Chair seat", (0.5, 0.38, 0.22), 0.85)
    R["chairs"] = {}
    for who, (pos, fc) in SEAT.items():
        a = math.radians(fc); fw = Vector((-math.sin(a), math.cos(a), 0)); sd = Vector((fw.y, -fw.x, 0))
        c = pos - fw * CHAIR_BACK
        root = P.empty(f"Chair {who}", (c.x, c.y, 0))
        parts = [P.box((c.x, c.y, SEAT_Z - 0.03), (0.46, 0.46, 0.06), CF, "Chair seat", rot=(0, 0, a), bevel=0.02)]
        for e1 in (-1, 1):
            for e2 in (-1, 1):
                q = c + fw * e1 * 0.19 + sd * e2 * 0.19
                parts.append(P.box((q.x, q.y, (SEAT_Z - 0.06) / 2), (0.04, 0.04, SEAT_Z - 0.06), CW, "Chair leg", rot=(0, 0, a)))
        for e2 in (-1, 1):
            q = c - fw * 0.21 + sd * e2 * 0.19
            parts.append(P.box((q.x, q.y, SEAT_Z + 0.25), (0.04, 0.04, 0.5), CW, "Chair post", rot=(0, 0, a)))
        q = c - fw * 0.21
        parts.append(P.box((q.x, q.y, SEAT_Z + 0.42), (0.035, 0.42, 0.14), CW, "Chair back", rot=(0, 0, a), bevel=0.01))
        for p_ in parts:
            P.parent_keep(p_, root)
        R["chairs"][who] = root
    # ---------------------------------------------------------------- furniture
    SOFA = P.mat("Sofa", (0.55, 0.45, 0.3), 0.85); SOFAW = P.wood("Sofa wood", (0.3, 0.17, 0.08), planks=False)
    P.box((X1 - 0.45, 0.3, 0.25), (0.8, 2.2, 0.2), SOFA, "Sofa seat", bevel=0.05)
    P.box((X1 - 0.12, 0.3, 0.6), (0.18, 2.2, 0.6), SOFA, "Sofa back", bevel=0.06)
    for e in (-1, 1): P.box((X1 - 0.45, 0.3 + e * 1.15, 0.42), (0.8, 0.14, 0.4), SOFAW, "Sofa arm", bevel=0.03)
    for dx in (-0.35, 0.3):
        for dy in (-1.0, 1.0): P.box((X1 - 0.45 + dx, 0.3 + dy, 0.08), (0.06, 0.06, 0.16), SOFAW, "Sofa leg")
    # the gilded mirror and two candlesticks (aayeneh-shamdan) on a console by the front door, west wall
    my0, my1, mz0, mz1 = MIRROR
    GILT = P.mat("Gilt", (0.95, 0.7, 0.28), 0.22, metal=1.0)
    MIR = P.mat("Mirror", (0.92, 0.92, 0.92), 0.0, metal=1.0)
    P.box((X0 + 0.025, (my0 + my1) / 2, (mz0 + mz1) / 2), (0.02, my1 - my0, mz1 - mz0), MIR, "Mirror")
    for (yc, zc, sy, sz) in ((my0 - 0.04, (mz0 + mz1) / 2, 0.08, mz1 - mz0 + 0.16), (my1 + 0.04, (mz0 + mz1) / 2, 0.08, mz1 - mz0 + 0.16),
                             ((my0 + my1) / 2, mz0 - 0.04, my1 - my0 + 0.16, 0.08), ((my0 + my1) / 2, mz1 + 0.04, my1 - my0 + 0.16, 0.08)):
        P.box((X0 + 0.04, yc, zc), (0.05, sy, sz), GILT, "Mirror frame", bevel=0.015)
    P.sphere((X0 + 0.05, (my0 + my1) / 2, mz1 + 0.14), 0.09, GILT, "Mirror crest", (0.4, 1.6, 0.8))
    CW_ = P.wood("Console", (0.28, 0.15, 0.07), planks=False)
    P.box((X0 + 0.2, (my0 + my1) / 2, 0.66), (0.34, my1 - my0 + 0.1, 0.04), CW_, "Console top", bevel=0.008)
    for e in (-1, 1):
        P.box((X0 + 0.2, (my0 + my1) / 2 + e * (my1 - my0) / 2, 0.32), (0.04, 0.04, 0.64), CW_, "Console leg")
    for e in (-1, 1):
        cy = (my0 + my1) / 2 + e * 0.42
        P.cyl((X0 + 0.2, cy, 0.68), (X0 + 0.2, cy, 0.7), 0.06, GILT, "Candlestick foot", 24)
        P.cyl((X0 + 0.2, cy, 0.7), (X0 + 0.2, cy, 0.98), 0.014, GILT, "Candlestick", 16)
        for k in range(3):
            P.sphere((X0 + 0.2, cy, 0.76 + k * 0.07), 0.022, GILT, "Candlestick knob")
        P.cyl((X0 + 0.2, cy, 0.98), (X0 + 0.2, cy, 1.12), 0.012, P.mat("Candle", (0.95, 0.93, 0.88), 0.6), "Candle", 16)
    # gas heater (bokhari) with its flue pipe, north wall left
    HM = P.mat("Heater", (0.55, 0.15, 0.1), 0.35, metal=0.4)
    P.box((-2.0, Y1 - 0.25, 0.42), (0.7, 0.3, 0.8), HM, "Heater", bevel=0.03)
    for k in range(5): P.box((-2.0, Y1 - 0.41, 0.25 + k * 0.1), (0.5, 0.01, 0.03), P.mat("Grille", (0.1, 0.1, 0.1), 0.5, metal=0.6), "Heater grille")
    P.cyl((-2.0, Y1 - 0.25, 0.82), (-2.0, Y1 - 0.25, 2.2), 0.06, P.mat("Pipe", (0.7, 0.7, 0.7), 0.3, metal=0.9), "Flue")
    P.cyl((-2.0, Y1 - 0.25, 2.2), (-2.0, Y1 + 0.02, 2.2), 0.06, P.mat("Pipe2", (0.7, 0.7, 0.7), 0.3, metal=0.9), "Flue")
    # painting on the east wall, a lamp shade, a plant
    fr = P.box((X1 - 0.03, 0.3, 1.65), (0.04, 1.05, 0.72), P.mat("Frame", (0.6, 0.45, 0.2), 0.3, metal=0.6), "Frame", bevel=0.01)
    P.plane((X1 - 0.055, 0.3, 1.65), (0.92, 0.6), imgmat("Painting", "painting.png", 0.6), (math.pi / 2, 0, -math.pi / 2), "Painting")
    P.cyl((X1 - 0.35, Y1 - 0.35, 0.0), (X1 - 0.35, Y1 - 0.35, 0.35), 0.14, P.mat("Pot", (0.6, 0.3, 0.15), 0.7), "Pot", 24)
    LEAF = P.mat("Leaves", (0.15, 0.35, 0.12), 0.6)
    for k in range(9):
        a = k / 9 * 6.28
        P.sphere((X1 - 0.35 + 0.12 * math.cos(a), Y1 - 0.35 + 0.12 * math.sin(a), 0.6 + 0.2 * (k % 3) / 2), 0.09, LEAF, "Leaf", (1, 0.5, 1.6))
    # the wall clock
    P.cyl(CLOCK + Vector((0, 0.03, 0)), CLOCK + Vector((0, -0.008, 0)), 0.215, P.mat("Clock ring", (0.35, 0.22, 0.1), 0.4), "Clock ring", 48)
    P.plane(tuple(CLOCK + Vector((0, -0.012, 0))), (0.4, 0.4), imgmat("Clock face", "clockface.png", 0.4), (math.pi / 2, 0, 0), "Clock face")
    HAND = P.mat("Clock hands", (0.05, 0.04, 0.03), 0.4)
    R["hour"] = P.empty("Hour pivot", tuple(CLOCK + Vector((0, -0.02, 0)))); R["minute"] = P.empty("Minute pivot", tuple(CLOCK + Vector((0, -0.025, 0))))
    for piv, L_, w in ((R["hour"], 0.1, 0.014), (R["minute"], 0.16, 0.009)):
        hnd = P.box(tuple(piv.location + Vector((0, 0, L_ / 2 - 0.02))), (w, 0.004, L_), HAND, "Clock hand")
        P.parent_keep(hnd, piv)
    # ---------------------------------------------------------------- balcony door (aluminium sliding), curtains, view
    ALU = P.mat("Aluminium", (0.75, 0.76, 0.78), 0.3, metal=0.9)
    bx0, bx1 = BAL; bw = (bx1 - bx0) / 2
    for (x, y) in ((bx0, Y1), (bx1, Y1)): P.box((x, y, 1.12), (0.06, 0.12, 2.25), ALU, "Door frame")
    P.box(((bx0 + bx1) / 2, Y1, 2.22), (bx1 - bx0, 0.12, 0.06), ALU, "Door frame")
    GLS = P.mat("Door glass", (0.85, 0.9, 0.95), 0.03, alpha=0.1)
    panels = []
    for k in range(2):
        cx = bx0 + bw / 2 + k * bw; py = Y1 - 0.02 + k * 0.04
        parts = [P.box((cx, py, 1.1), (bw, 0.02, 2.1), GLS, "Door pane")]
        for (dx, dz, sx, sz) in ((-bw / 2, 0, 0.05, 2.15), (bw / 2, 0, 0.05, 2.15), (0, -1.05, bw, 0.08), (0, 1.05, bw, 0.05)):
            parts.append(P.box((cx + dx, py, 1.1 + dz), (sx, 0.045, sz), ALU, "Door panel frame"))
        pv = P.empty(f"Balcony panel {k}", (cx, py, 0))
        for p_ in parts: P.parent_keep(p_, pv)
        panels.append(pv)
    R["bal_panels"] = panels
    bf = P.box((1.4, Y1 + 0.75, -0.03), (2.4, 1.4, 0.06), P.tiles("Balcony tiles", (0.7, 0.68, 0.64), (0.65, 0.62, 0.58), (0.4, 0.4, 0.4), 0.3), "Balcony floor")
    RAIL = P.mat("Rail", (0.12, 0.12, 0.13), 0.4, metal=0.7)
    P.box((1.4, Y1 + 1.42, 1.0), (2.4, 0.04, 0.05), RAIL, "Balcony rail")
    for k in range(25): P.box((0.22 + k * 0.098, Y1 + 1.42, 0.5), (0.02, 0.02, 1.0), RAIL, "Balcony bar")
    for e in (0.2, 2.6): P.box((e, Y1 + 0.75, 1.4), (0.1, 1.4, 2.8), P.mat("Balcony wall", (0.8, 0.76, 0.68), 0.9), "Balcony wall")
    melon = P.sphere((2.2, Y1 + 0.5, 0.14), 0.14, P.mat("Watermelon", (0.1, 0.32, 0.1), 0.35), "Watermelon", (1.15, 1, 0.95))
    R["melon"] = melon
    R["view_night"] = P.plane((1.4, Y1 + 9, 1.8), (26, 14), imgmat("View night", "view_night.png", 1.0, emit=2.5), (math.pi / 2, 0, 0), "View")
    R["view_morning"] = P.plane((1.4, Y1 + 8.9, 1.8), (26, 14), imgmat("View morning", "view_morning.png", 1.0, emit=2.2), (math.pi / 2, 0, 0), "View morning")
    R["snow"] = P.box((1.4, Y1 + 0.75, 0.005), (2.3, 1.35, 0.02), P.mat("Snow", (0.95, 0.96, 1.0), 0.6), "Snow")
    CUR = P.mat("Curtain", (0.55, 0.32, 0.2), 0.95)                      # plain terracotta curtains
    TUL = P.mat("Tulle", (0.95, 0.94, 0.9), 0.9, alpha=0.5)
    for side, (a, b) in enumerate(((bx0 - 0.55, bx0 + 0.15), (bx1 - 0.15, bx1 + 0.45))):
        N = 40; verts = []; faces = []
        for j in range(2):
            for i in range(N + 1):
                x = a + (b - a) * i / N
                verts.append((x, Y1 - 0.12 - 0.05 * math.sin(i / N * math.pi * 7), 0.02 + j * 2.45))
        faces = [(i, i + 1, N + 2 + i, N + 1 + i) for i in range(N)]
        mesh_obj("Curtain", verts, faces, CUR, uv=lambda co, a=a, b=b: ((co.x - a) / (b - a), co.z / 2.5))
    P.cyl((bx0 - 0.6, Y1 - 0.12, 2.5), (bx1 + 0.5, Y1 - 0.12, 2.5), 0.015, ALU, "Curtain rod")
    # ---------------------------------------------------------------- front door (wooden) and the kitchen
    DW = P.wood("Front door", (0.4, 0.24, 0.12), planks=False)
    y0, y1 = ENT_Y
    piv = P.empty("Front door hinge", (X0 + 0.02, y1 - 0.02, 0))
    door = P.box((X0 + 0.02, (y0 + y1) / 2, 1.05), (0.05, y1 - y0 - 0.04, 2.08), DW, "Front door", bevel=0.005)
    for (dz, sz) in ((0.55, 0.7), (1.5, 0.7)):
        P.parent_keep(P.box((X0 + 0.05, (y0 + y1) / 2, dz), (0.015, y1 - y0 - 0.25, sz), P.wood("Door panel", (0.35, 0.2, 0.1), planks=False), "Door panel"), door)
    handle_piv = P.empty("Handle pivot", (X0 + 0.07, y0 + 0.1, 1.0))
    hnd = P.box((X0 + 0.08, y0 + 0.16, 1.0), (0.02, 0.13, 0.025), P.mat("Brass", (0.8, 0.62, 0.28), 0.25, metal=0.9), "Handle", bevel=0.005)
    P.parent_keep(hnd, handle_piv); P.parent_keep(handle_piv, door); P.parent_keep(door, piv)
    R["door"], R["handle"] = piv, handle_piv
    for (y, dz, sy, sz) in ((y0 - 0.04, 1.06, 0.07, 2.12), (y1 + 0.04, 1.06, 0.07, 2.12), ((y0 + y1) / 2, 2.15, y1 - y0 + 0.16, 0.07)):
        P.box((X0 + 0.03, y, dz), (0.08, sy, sz), P.wood("Door casing", (0.3, 0.17, 0.08), planks=False), "Door casing")
    P.box((X0 - 0.6, (y0 + y1) / 2, 1.4), (1.0, 1.2, 2.8), P.mat("Hallway dark", (0.02, 0.02, 0.02), 1.0), "Hallway")
    k0, k1 = KIT_Y                                                     # kitchen beyond the doorway
    P.box((X0 - 1.5, (k0 + k1) / 2, -0.05), (3.0, 2.5, 0.1), P.tiles("Kitchen floor", (0.85, 0.83, 0.8), (0.8, 0.78, 0.75), (0.5, 0.5, 0.5), 0.4), "Kitchen floor")
    P.box((X0 - 2.6, (k0 + k1) / 2, 0.45), (0.6, 2.4, 0.9), P.mat("Cabinets", (0.85, 0.85, 0.82), 0.4), "Kitchen cabinets")
    P.box((X0 - 2.6, (k0 + k1) / 2, 0.92), (0.62, 2.42, 0.04), P.mat("Counter", (0.3, 0.3, 0.32), 0.25), "Counter")
    P.cyl((X0 - 2.6, (k0 + k1) / 2 + 0.3, 0.94), (X0 - 2.6, (k0 + k1) / 2 + 0.3, 1.14), 0.09, P.mat("Kettle", (0.8, 0.8, 0.82), 0.15, metal=1.0), "Kettle", 24)
    for e in (-1, 1): P.box((X0 - 1.5, (k0 + k1) / 2 + e * 1.25, 1.4), (3.0, 0.1, 2.8), P.mat("Kitchen wall", (0.9, 0.88, 0.82), 0.8), "Kitchen wall")
    P.box((X0 - 2.95, (k0 + k1) / 2, 1.4), (0.1, 2.5, 2.8), P.mat("Kitchen wall", (0.9, 0.88, 0.82), 0.8), "Kitchen wall")
    P.box((X0 - 1.5, (k0 + k1) / 2, 2.85), (3.0, 2.5, 0.1), P.mat("Kitchen ceil", (0.9, 0.9, 0.88), 0.8), "Kitchen ceiling")
    bpy.ops.object.light_add(type="AREA", location=(X0 - 1.5, (k0 + k1) / 2, 2.7)); KL = bpy.context.object
    KL.name = "Kitchen light"; KL.data.energy = 0; KL.data.size = 1.0; R["kitchen_light"] = KL
    # ---------------------------------------------------------------- lights: ceiling lamp (until the cut), moon, morning
    P.sphere((0, KY, H - 0.25), 0.18, P.emit("Lamp shade", (1.0, 0.85, 0.6), 4.0), "Ceiling lamp", (1, 1, 0.6))
    R["lamp_mat"] = bpy.data.materials["Lamp shade"]
    R["lamp"] = P.area_light((0, KY, H - 0.4), (0, KY, 0), 260, 1.2, (1.0, 0.82, 0.6), name="Ceiling light")
    R["moon"] = P.area_light((1.4, Y1 + 1.2, 2.4), (0.6, KY, 0.2), 25, 2.0, (0.55, 0.65, 1.0), name="Moonlight")
    R["morning"] = P.area_light((1.4, Y1 + 0.3, 1.2), (0.4, KY, 0.4), 0, 2.0, (0.92, 0.96, 1.0), size_y=2.2, name="Morning light")
    R["white"] = P.plane(((bx0 + bx1) / 2, Y1 + 0.15, 1.1), (bx1 - bx0, 2.2), P.emit("White", (1, 1, 1), 0.0), (math.pi / 2, 0, 0), "White light")
    R["balcony"] = P.area_light((1.4, Y1 + 0.8, 2.6), (1.4, Y1 + 0.6, 0), 45, 1.8, (0.55, 0.65, 1.0), name="Balcony night")
    R["fill"] = P.area_light((0, -2.4, 2.4), (0, 1.0, 0.6), 6, 2.0, (0.5, 0.55, 0.8), name="Night fill")
    w = bpy.data.worlds.new("Yalda world"); sc.world = w
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.012, 0.02, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    R["world"] = w
    return R
