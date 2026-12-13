"""The Yalda living room of a Tehran flat: Persian carpet, a korsi under a big quilt with a termeh cover, pomegranates,
watermelon, nuts, tea glasses, candles, the diwan of Hafez; sofa, glass china cabinet, gas heater, wall clock, a painting,
floral curtains on an aluminium sliding balcony door (night or snowy-morning view outside), the wooden front door and
the kitchen doorway.    import room; R = room.build()
Room: x -2.6..2.6, y -2.8..3.0, z 0..2.8. Korsi centre (0, KY). «من» sits on the south side looking +Y."""
import os, math, random
import bpy, bmesh
from mathutils import Vector
import props as P

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
X0, X1, Y0, Y1, H = -2.6, 2.6, -2.8, 3.0, 2.8
KY = 0.15                                # korsi centre y
KTOP = 0.47                              # top of the quilt over the table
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
    WALLM = imgmat("Wallpaper", "wallpaper.png", 0.85, scale=(2.2, 2.2), coords="Object")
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
    # ---------------------------------------------------------------- korsi
    WOOD = P.wood("Korsi wood", (0.35, 0.2, 0.1), planks=False)
    P.box((0, KY, KTOP - 0.04), (0.9, 0.9, 0.04), WOOD, "Korsi table")
    R["quilt"] = quilt(); R["termeh"] = termeh_cover()
    T = KTOP + 0.015
    # tray of fruit: pomegranates, an opened one, watermelon slices
    PLATE = P.mat("China", (0.95, 0.94, 0.9), 0.15)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.17, depth=0.03, location=(0.0, KY + 0.16, T + 0.015), vertices=40)
    bpy.context.object.data.materials.append(PLATE); bpy.context.object.name = "Fruit plate"
    for k, (dx, dy) in enumerate(((-0.06, 0.04), (0.06, 0.05), (0.0, -0.05), (0.02, 0.12))):
        pomegranate((dx, KY + 0.16 + dy, T + 0.07))
    SEED = P.mat("Pomegranate seeds", (0.75, 0.05, 0.12), 0.1, trans=0.3)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.1, depth=0.02, location=(-0.24, KY - 0.12, T + 0.01), vertices=32)
    bpy.context.object.data.materials.append(PLATE)
    for k in range(70):
        a, rr = rnd.uniform(0, 6.28), rnd.uniform(0, 0.075)
        P.sphere((-0.24 + rr * math.cos(a), KY - 0.12 + rr * math.sin(a), T + 0.028 + rnd.uniform(0, 0.015)), 0.008, SEED, "Seed")
    RIND, FLESH = P.mat("Melon rind", (0.12, 0.35, 0.12), 0.4), P.mat("Melon flesh", (0.85, 0.1, 0.12), 0.3)
    BLK = P.mat("Melon seed", (0.02, 0.02, 0.02), 0.3)
    for k in range(3):                                                 # watermelon slices: half rounds standing on the plate
        cx, cy = 0.26 + (k - 1) * 0.055, KY + 0.12
        N = 16; R_ = 0.085; verts = []
        for side in (0, 1):
            yy = cy + side * 0.028
            verts.append((cx, yy, T + 0.02))
            verts += [(cx + R_ * math.cos(math.pi * i / N), yy, T + 0.02 + R_ * math.sin(math.pi * i / N)) for i in range(N + 1)]
        n = N + 2
        faces = [tuple([0] + list(range(1, N + 2)))[::-1], tuple([n] + list(range(n + 1, n + N + 2)))]
        faces += [(i, i + 1, n + i + 1, n + i) for i in range(1, N + 1)] + [(0, 1, n + 1, n), (N + 1, 0, n, n + N + 1)]
        o = mesh_obj("Melon slice", verts, faces, FLESH, smooth=False)
        o.data.materials.append(RIND)
        for pi_ in range(2, 2 + N): o.data.polygons[pi_].material_index = 1
        o.rotation_euler = (0, 0, math.radians(-25 + k * 25))
        for q in range(4):
            a_ = 0.5 + q * 0.6
            P.sphere((cx + 0.05 * math.cos(a_), cy - 0.002, T + 0.02 + 0.05 * math.sin(a_)), 0.005, BLK, "Melon seed", (0.6, 0.3, 1))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.13, depth=0.02, location=(0.26, KY + 0.12, T + 0.01), vertices=32)
    bpy.context.object.data.materials.append(PLATE)
    NUT = [P.mat("Nut", c, 0.6) for c in ((0.7, 0.55, 0.35), (0.5, 0.33, 0.18), (0.85, 0.8, 0.6), (0.35, 0.5, 0.2))]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, location=(0.25, KY - 0.2, T + 0.02)); b = bpy.context.object
    b.scale = (1, 1, 0.45); b.data.materials.append(P.mat("Nut bowl", (0.75, 0.55, 0.25), 0.2, metal=0.8))
    for k in range(45):
        a, rr = rnd.uniform(0, 6.28), rnd.uniform(0, 0.07)
        P.sphere((0.25 + rr * math.cos(a), KY - 0.2 + rr * math.sin(a), T + 0.045 + rnd.uniform(0, 0.02)), 0.011,
                 rnd.choice(NUT), "Nut", (1.4, 1, 0.8))
    GL = P.glass("Tea glass"); TEA = P.mat("Tea", (0.55, 0.18, 0.04), 0.05, trans=0.6)
    for (gx, gy) in ((-0.05, KY - 0.33), (-0.34, KY + 0.05), (0.08, KY + 0.38), (0.36, KY - 0.02), (-0.2, KY + 0.36)):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.008, location=(gx, gy, T + 0.004), vertices=24)
        bpy.context.object.data.materials.append(PLATE)
        P.cyl((gx, gy, T + 0.008), (gx, gy, T + 0.088), 0.022, GL, "Estekan", 20)
        P.cyl((gx, gy, T + 0.01), (gx, gy, T + 0.07), 0.019, TEA, "Tea", 20)
    # the diwan of Hafez (on Mahsa's side; film.py moves it into her hands)
    book = P.box((-0.12, KY + 0.36, T + 0.02), (0.15, 0.21, 0.035), imgmat("Hafez", "hafez.png", 0.5), "Hafez", bevel=0.004)
    book.rotation_euler = (0, 0, math.radians(8)); R["book"] = book
    # candles: three on a plate in the middle, two in glass holders
    WAX = P.mat("Wax", (0.95, 0.9, 0.8), 0.5, trans=0.2)
    R["candles"] = []
    for k, (cx, cy, h) in enumerate(((-0.06, KY - 0.04, 0.16), (0.03, KY - 0.01, 0.12), (-0.01, KY - 0.1, 0.09),
                                     (-0.38, KY - 0.3, 0.07), (0.38, KY + 0.35, 0.08))):
        P.cyl((cx, cy, T), (cx, cy, T + h), 0.022, WAX, f"Candle {k}", 20)
        fl = P.sphere((cx, cy, T + h + 0.022), 0.009, P.emit(f"Flame {k}", (1.0, 0.62, 0.22), 30.0), f"Flame {k}", (1, 1, 2.2))
        bpy.ops.object.light_add(type="POINT", location=(cx, cy, T + h + 0.05)); L = bpy.context.object
        L.name = f"Candle light {k}"; L.data.energy = 4.5; L.data.color = (1.0, 0.6, 0.28); L.data.shadow_soft_size = 0.02
        R["candles"].append((fl, L, (cx, cy, T + h)))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=0.015, location=(-0.01, KY - 0.05, T + 0.007), vertices=32)
    bpy.context.object.data.materials.append(P.mat("Brass plate", (0.8, 0.6, 0.25), 0.25, metal=0.9))
    # cushions (poshti) behind the people
    CUSH = [P.mat("Cushion", c, 0.9) for c in ((0.6, 0.12, 0.1), (0.15, 0.25, 0.4), (0.55, 0.4, 0.15))]
    for k, (cx, cy, rz) in enumerate(((-1.55, KY, 90), (0.0, KY + 1.55, 0), (1.55, KY, 90))):
        o = P.cyl((cx - 0.3 * (rz == 0), cy - 0.3 * (rz == 90), 0.17), (cx + 0.3 * (rz == 0), cy + 0.3 * (rz == 90), 0.17), 0.16,
                  CUSH[k], "Poshti", 24)
    # ---------------------------------------------------------------- furniture
    SOFA = P.mat("Sofa", (0.55, 0.45, 0.3), 0.85); SOFAW = P.wood("Sofa wood", (0.3, 0.17, 0.08), planks=False)
    P.box((X1 - 0.45, 0.3, 0.25), (0.8, 2.2, 0.2), SOFA, "Sofa seat", bevel=0.05)
    P.box((X1 - 0.12, 0.3, 0.6), (0.18, 2.2, 0.6), SOFA, "Sofa back", bevel=0.06)
    for e in (-1, 1): P.box((X1 - 0.45, 0.3 + e * 1.15, 0.42), (0.8, 0.14, 0.4), SOFAW, "Sofa arm", bevel=0.03)
    for dx in (-0.35, 0.3):
        for dy in (-1.0, 1.0): P.box((X1 - 0.45 + dx, 0.3 + dy, 0.08), (0.06, 0.06, 0.16), SOFAW, "Sofa leg")
    # glass china cabinet (buffet) on the west wall
    BW = P.wood("Buffet", (0.32, 0.18, 0.09), planks=False)
    P.box((X0 + 0.04, -0.05, 0.95), (0.04, 1.6, 1.9), BW, "Buffet back")
    for e in (-1, 1): P.box((X0 + 0.25, -0.05 + e * 0.78, 0.95), (0.45, 0.04, 1.9), BW, "Buffet side", bevel=0.005)
    P.box((X0 + 0.25, -0.05, 1.88), (0.47, 1.62, 0.06), BW, "Buffet top", bevel=0.01)
    P.box((X0 + 0.25, -0.05, 0.3), (0.45, 1.6, 0.6), BW, "Buffet base", bevel=0.01)
    P.area_light((X0 + 0.3, -0.05, 1.82), (X0 + 0.3, -0.05, 0.5), 6, 0.3, (1.0, 0.85, 0.6), 1.3, "Buffet light")
    P.box((X0 + 0.48, -0.05, 1.2), (0.02, 1.45, 1.2), P.mat("Buffet glass", (0.85, 0.9, 0.95), 0.03, alpha=0.06), "Buffet glass")
    for sz in (0.85, 1.25, 1.65):
        P.box((X0 + 0.27, -0.05, sz), (0.38, 1.5, 0.02), BW, "Buffet shelf")
        for k in range(6):
            P.cyl((X0 + 0.3, -0.7 + k * 0.26, sz + 0.01), (X0 + 0.3, -0.7 + k * 0.26, sz + 0.18), 0.05,
                  PLATE if k % 2 else P.mat("Blue china", (0.2, 0.3, 0.6), 0.2), "China", 20)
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
    CUR = imgmat("Curtain", "curtain.png", 0.95, scale=(2, 2))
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
    R["balcony"] = P.area_light((1.4, Y1 + 0.8, 2.6), (1.4, Y1 + 0.6, 0), 18, 1.8, (0.55, 0.65, 1.0), name="Balcony night")
    R["fill"] = P.area_light((0, -2.4, 2.4), (0, 1.0, 0.6), 6, 2.0, (0.5, 0.55, 0.8), name="Night fill")
    w = bpy.data.worlds.new("Yalda world"); sc.world = w
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.012, 0.02, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    R["world"] = w
    return R
