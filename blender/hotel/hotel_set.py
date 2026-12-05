"""«هتل هزار اتاق» — the sets.

Lobby (origin): floor x -9..9, y -2..18, 12 m high. Glass front at y=-2 (the flood outside), entrance doors in the
middle. Two galleries of room doors (z 4.2 and 8.0) on the back and side walls, the grand staircase in the middle
of the back (y 10.5 -> 16, up to z 4.2), the chandelier, the reception desk on the right (x ~7, y 4..9) with the key
board on the right wall, the lift in the left wall at y=9 (cabin x -10.6..-9), the TV on the left wall at y=3.5,
the judge's armchair at (0, 9).
Room 199 + corridor: X0=40: room x 40..44.5, y 0..5 (door in the wall y=0, x 42.5..43.5, opening inwards),
corridor y -2.2..0 along x 34..50.
"""
import bpy, math, os
from mathutils import Vector
import props as P

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "textures")
OBJ = {}


# --- cheap materials: this machine renders EEVEE on the CPU, where procedural noise / brick / wood patterns cost
# most of a frame (measured: 15 of 25 s). Flat colours and one tiny checker image instead.
class _Cheap:
    def __getattr__(self, k):
        return getattr(_P, k)

    @staticmethod
    def grime(m, **kw):
        return m

    @staticmethod
    def wood(name, color=(0.55, 0.36, 0.2), planks=True, rough=0.35, scale=1.0):
        return _P.mat(name, color, rough)

    @staticmethod
    def tiles(name, c1, c2, mortar, size=0.4, rough=0.3, **kw):
        m = _P.mat(name, c1, rough)
        img = bpy.data.images.new(name + " checker", 2, 2)
        a_, b_ = _P.lin(c1) + (1,), _P.lin(c2) + (1,)
        img.pixels = list(a_ + b_ + b_ + a_)
        nt = m.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (0.5 / size, 0.5 / size, 1)
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image, tx.interpolation = img, "Closest"
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
        nt.links.new(tx.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
        return m


_P = P
P = _Cheap()


def _img_mat(name, path, emit=0.0, rough=0.5):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path)
    nt.links.new(tx.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(tx.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = emit
    return m


def _uv_plane(loc, size, m, rot, name):
    o = P.plane(loc, size, m, rot=rot, name=name)
    return o


def _keep(o, key=None):
    if key:
        OBJ[key] = o
    return o


def door_leaf(loc, facing, m_wood, m_brass, name, plate=None, w=1.0, h=2.2):
    """a closed wooden room door flat on a wall; facing: the wall's inner normal as 'x+', 'x-', 'y+', 'y-'."""
    x, y, z = loc
    th = 0.05
    if facing in ("y+", "y-"):
        d = P.box((x, y, z + h / 2), (w, th, h), m_wood, name, bevel=0.01)
        s = 1 if facing == "y+" else -1
        P.box((x, y + s * 0.03, z + h - 0.06), (w + 0.16, 0.04, 0.12), m_wood, name + " frame top")
        P.sphere((x + 0.38 * w, y + s * 0.06, z + 1.0), 0.03, m_brass, name + " knob")
        if plate is not None:
            pl = P.box((x, y + s * 0.035, z + 1.72), (0.2, 0.01, 0.09), plate, name + " plate")
            pl.rotation_euler.z = 0 if s > 0 else math.pi
    else:
        d = P.box((x, y, z + h / 2), (th, w, h), m_wood, name, bevel=0.01)
        s = 1 if facing == "x+" else -1
        P.box((x + s * 0.03, y, z + h - 0.06), (0.04, w + 0.16, 0.12), m_wood, name + " frame top")
        P.sphere((x + s * 0.06, y + 0.38 * w, z + 1.0), 0.03, m_brass, name + " knob")
        if plate is not None:
            P.box((x + s * 0.035, y, z + 1.72), (0.01, 0.2, 0.09), plate, name + " plate")
    return d


def lobby():
    M = {}
    M["floor"] = P.tiles("Lobby marble", (0.5, 0.46, 0.4), (0.09, 0.075, 0.065), (0.3, 0.27, 0.23), size=0.9,
                         rough=0.18, gap=0.004, width=0.9)
    M["paper"] = P.mat("Wallpaper red", (0.2, 0.035, 0.04), 0.8)
    P.grime(M["paper"], scale=3.0, dark=0.75, bump=0.02)
    M["wood"] = P.wood("Dark wood", (0.28, 0.15, 0.08), planks=False, rough=0.4)
    M["door"] = P.wood("Room door wood", (0.36, 0.2, 0.1), planks=False, rough=0.45)
    M["brass"] = P.mat("Brass", (0.82, 0.62, 0.3), 0.28, metal=1.0)
    M["carpet"] = P.mat("Red carpet", (0.3, 0.03, 0.04), 0.95)
    M["ceil"] = P.mat("Ceiling wood", (0.2, 0.12, 0.07), 0.6)
    M["stone"] = P.mat("Column stone", (0.42, 0.38, 0.32), 0.45)
    M["plate"] = P.mat("Door plate", (0.75, 0.6, 0.32), 0.3, metal=0.9)
    # floor, ceiling, walls
    P.box((0, 8, -0.05), (18.4, 20.4, 0.1), M["floor"], "Lobby floor")
    P.box((0, 8, 12.05), (18.4, 20.4, 0.1), M["ceil"], "Lobby ceiling")
    P.box((9.1, 8, 6), (0.2, 20.4, 12), M["paper"], "Wall R")
    P.box((8.98, 8, 0.6), (0.06, 20.4, 1.2), M["wood"], "Wainscot R")
    # left wall with the lift opening y 8.2..9.8, z 0..2.5
    P.box((-9.1, 3.0, 6), (0.2, 10.4, 12), M["paper"], "Wall L a")
    P.box((-9.1, 14.0, 6), (0.2, 8.4, 12), M["paper"], "Wall L b")
    P.box((-9.1, 9.0, 7.25), (0.2, 1.6, 9.5), M["paper"], "Wall L c")
    P.box((-8.98, 3.0, 0.6), (0.06, 10.4, 1.2), M["wood"], "Wainscot L a")
    P.box((-8.98, 14.0, 0.6), (0.06, 8.4, 1.2), M["wood"], "Wainscot L b")
    P.box((0, 18.1, 6), (18.4, 0.2, 12), M["paper"], "Wall back")
    P.box((0, 17.97, 0.6), (18.4, 0.06, 1.2), M["wood"], "Wainscot back")
    # glass front with mullions; the entrance doors in the middle
    glass = P.mat("Lobby glass", (0.4, 0.5, 0.6), 0.05, alpha=0.06)
    glass.surface_render_method = "BLENDED" if hasattr(glass, "surface_render_method") else glass.blend_method
    # (no glass sheet: a blended pane over the whole front cost half of every frame on this CPU renderer;
    #  the mullions and the dark flood outside read as the window)
    for x in range(-9, 10, 2):
        P.box((x, -2.0, 6), (0.12, 0.16, 12), M["wood"], "Mullion")
    for z in (0.05, 3.0, 6.0, 9.0, 11.95):
        P.box((0, -2.0, z), (18.4, 0.16, 0.12), M["wood"], "Transom")
    for s in (-1, 1):
        dd = P.box((s * 0.6, -1.96, 1.4), (1.16, 0.06, 2.8), M["wood"], f"Entrance door {'LR'[s > 0]}")
        for zz in (0.9, 1.6, 2.3):
            P.box((s * 0.6, -1.92, zz), (0.9, 0.03, 0.04), M["brass"], f"Entrance bar {'LR'[s > 0]}")
        P.cyl((s * 0.12, -1.86, 0.9), (s * 0.12, -1.86, 1.6), 0.02, M["brass"], f"Entrance handle {'LR'[s > 0]}")
        _keep(dd, f"entrance_{'LR'[s > 0]}")
    # columns along the sides
    for x in (-6.5, 6.5):
        for y in (1.5, 6.0, 10.5):
            P.cyl((x, y, 0), (x, y, 12), 0.32, M["stone"], "Column", verts=24)
            P.cyl((x, y, 0), (x, y, 0.3), 0.42, M["stone"], "Column base", verts=24)
            P.cyl((x, y, 3.9), (x, y, 4.2), 0.4, M["brass"], "Column ring", verts=24)
    # galleries (balconies) with railings and rows of room doors
    for zg in (4.2, 8.0):
        P.box((0, 16.6, zg - 0.12), (18.0, 3.0, 0.24), M["wood"], "Gallery back")
        for x in (-8.0, 8.0):
            P.box((x, 7.0, zg - 0.12), (2.0, 16.6, 0.24), M["wood"], "Gallery side")
        P.cyl((-7.0, 15.1, zg + 1.0), (7.0, 15.1, zg + 1.0), 0.04, M["brass"], "Rail")
        for x in (-7.0, 7.0):
            P.cyl((x, -0.9, zg + 1.0), (x, 15.1, zg + 1.0), 0.04, M["brass"], "Rail")
        for k in range(29):
            x = -7.0 + k * 0.5
            if abs(x) > 2.2 or zg > 5:
                P.cyl((x, 15.1, zg), (x, 15.1, zg + 1.0), 0.015, M["brass"], "Baluster")
        for k in range(33):
            y = -0.9 + k * 0.5
            for x in (-7.0, 7.0):
                P.cyl((x, y, zg), (x, y, zg + 1.0), 0.015, M["brass"], "Baluster")
        for k in range(7):
            door_leaf((-6.6 + k * 2.2, 17.98, zg), "y-", M["door"], M["brass"], "Gallery door", plate=M["plate"])
        for k in range(8):
            y = 0.2 + k * 2.0
            door_leaf((-8.98, y, zg), "x+", M["door"], M["brass"], "Gallery door", plate=M["plate"])
            door_leaf((8.98, y, zg), "x-", M["door"], M["brass"], "Gallery door", plate=M["plate"])
        for x in range(-7, 8, 2):                     # gallery sconces
            P.sphere((x, 17.9, zg + 2.3), 0.09, P.mat("Sconce", (1, 0.8, 0.55), emit=(1, 0.75, 0.45), strength=6),
                     "Sconce")
    under = []
    for zg in (4.2, 8.0):
        for x, y, sx, sy in ((0, 16.6, 16.0, 2.6), (-8.0, 7.0, 1.8, 15.0), (8.0, 7.0, 1.8, 15.0)):
            ul = P.area_light((x, y, zg - 0.3), (x, y, 0), 90 if zg < 5 else 50, sx, (1.0, 0.7, 0.42), size_y=sy,
                              name="Under gallery")
            ul.data.use_shadow = False
            under.append(ul)
    OBJ["under"] = under
    # grand staircase (back middle), red carpet
    n = 14
    for i in range(n):
        z = (i + 1) * 4.2 / n
        y = 10.5 + i * 5.5 / n
        P.box((0, y + 0.2, z / 2), (4.2, 0.42, z), M["stone"], "Step")
        P.box((0, y + 0.2, z + 0.006), (3.0, 0.43, 0.012), M["carpet"], "Step carpet")
    for x in (-2.15, 2.15):
        a, b = Vector((x, 10.5, 1.0)), Vector((x, 16.0, 5.2))
        P.cyl(a, b, 0.05, M["brass"], "Stair rail")
        for k in range(8):
            u = k / 7
            p = a.lerp(b, u)
            P.cyl((p.x, p.y, p.z - 1.0), (p.x, p.y, p.z), 0.02, M["brass"], "Stair baluster")
    # chandelier
    ch_m = P.mat("Crystal", (1.0, 0.92, 0.75), 0.1, emit=(1.0, 0.85, 0.6), strength=9.0)
    P.cyl((0, 7.5, 12), (0, 7.5, 10.2), 0.03, M["brass"], "Chandelier chain")
    for r, z, k in ((1.3, 9.9, 18), (0.8, 9.6, 12), (0.4, 9.3, 8)):
        bpy.ops.mesh.primitive_torus_add(location=(0, 7.5, z), major_radius=r, minor_radius=0.03)
        t = bpy.context.object
        t.name = "Chandelier ring"
        t.data.materials.append(M["brass"])
        for i in range(k):
            a = 2 * math.pi * i / k
            P.sphere((r * math.cos(a), 7.5 + r * math.sin(a), z - 0.1), 0.06, ch_m, "Chandelier crystal")
    bpy.ops.object.light_add(type="POINT", location=(0, 7.5, 9.3))
    L = bpy.context.object
    L.name = "Chandelier light"
    L.data.energy, L.data.color, L.data.shadow_soft_size = 2600, (1.0, 0.74, 0.48), 0.6
    _keep(L, "chandelier")
    # warm fills (they go out with the power)
    fills = []
    for x, y in ((-5, 3), (5, 3), (-5, 12), (5, 12)):
        fl = P.area_light((x, y, 11.5), (x, y, 0), 260, 4.0, (1.0, 0.8, 0.6), name="Lobby fill")
        fl.data.use_shadow = False
        fills.append(fl)
    OBJ["fills"] = fills
    # wall sconces at eye level (warm pools on the red walls)
    for y in (1.0, 5.0, 13.0):
        for x, s in ((-8.95, 1), (8.95, -1)):
            P.cyl((x, y, 2.4), (x + s * 0.2, y, 2.4), 0.02, M["brass"], "Wall sconce arm")
            P.sphere((x + s * 0.22, y, 2.5), 0.08, P.mat("Sconce bulb", (1, 0.85, 0.6), emit=(1, 0.8, 0.5),
                                                          strength=5), "Wall sconce")
    # rugs, sofas, plants
    rug = P.mat("Rug", (0.16, 0.035, 0.045), 0.95)
    P.grime(rug, scale=8.0, dark=0.6, bump=0.0)
    P.box((0, 5.5, 0.006), (7.0, 8.0, 0.012), rug, "Rug")
    sofa = P.mat("Sofa velvet", (0.12, 0.22, 0.2), 0.8)
    for x, y, rz in ((-4.6, 4.0, 90), (4.6, 4.0, -90), (-4.6, 8.0, 90), (4.6, 8.0, -90)):
        o = P.box((x, y, 0.25), (2.0, 0.85, 0.5), sofa, "Sofa", rot=(0, 0, math.radians(rz)), bevel=0.06)
        P.box((x - 0.35 * math.copysign(1, x), y, 0.65), (0.25, 2.0, 0.6), sofa, "Sofa back", bevel=0.05)
    pot = P.mat("Pot", (0.25, 0.2, 0.17), 0.5)
    leaf = P.mat("Leaf", (0.12, 0.28, 0.12), 0.7)
    for x, y in ((-8.2, -1.2), (8.2, -1.2), (-3.0, 10.2), (3.0, 10.2)):
        P.cyl((x, y, 0), (x, y, 0.6), 0.28, pot, "Pot")
        for k in range(6):
            a = k * 1.05
            P.sphere((x + 0.25 * math.cos(a), y + 0.25 * math.sin(a), 1.0 + 0.15 * (k % 2)), 0.3, leaf, "Plant",
                     scale=(0.6, 0.6, 1.3))
    # the judge's armchair (big, high back) and a little table
    chair = P.mat("Armchair leather", (0.35, 0.12, 0.08), 0.5)
    P.box((0, 9.0, 0.25), (1.0, 0.9, 0.5), chair, "Armchair seat", bevel=0.05)
    P.box((0, 9.45, 0.95), (1.0, 0.2, 1.4), chair, "Armchair back", bevel=0.05)
    for s in (-1, 1):
        P.box((s * 0.55, 9.0, 0.6), (0.18, 0.9, 0.3), chair, "Armchair arm", bevel=0.04)
    # reception desk (right), key board on the right wall
    P.box((7.2, 6.5, 0.55), (0.8, 5.0, 1.1), M["wood"], "Reception desk", bevel=0.02)
    P.box((7.2, 6.5, 1.12), (0.95, 5.1, 0.05), P.mat("Desk marble", (0.15, 0.13, 0.12), 0.15), "Reception top")
    bell = P.sphere((6.95, 5.2, 1.18), 0.05, M["brass"], "Desk bell", scale=(1, 1, 0.6))
    kb = _img_mat("Key board", os.path.join(TEX, "keyboard.png"), rough=0.6)
    o = P.plane((8.97, 6.5, 2.0), (3.6, 1.6), kb, rot=(math.pi / 2, 0, -math.pi / 2), name="Key board")
    _keep(o, "keyboard")
    # keys hanging on the hooks (one hook empty: 199) — positions match textures/keyboard.png
    key_m = P.mat("Key tag", (0.78, 0.6, 0.3), 0.3, metal=0.8)
    for r in range(4):
        for c in range(10):
            if (r, c) == (1, 9):          # 199
                continue
            y = 6.5 + 1.8 - (c + 0.5) * 0.36           # texture left = the viewer's left = +y
            z = 2.8 - (r + 0.5) * 0.4
            P.box((8.94, y, z + 0.03), (0.02, 0.05, 0.09), key_m, "Key tag")
    # TV on the left wall (screen texture is set per part)
    P.box((-8.95, 3.5, 2.6), (0.08, 1.75, 1.02), P.mat("TV frame", (0.03, 0.03, 0.03), 0.4), "TV frame")
    tv = P.plane((-8.9, 3.5, 2.6), (1.6, 0.9), P.mat("TV off", (0.02, 0.02, 0.025), 0.2),
                 rot=(math.pi / 2, 0, math.pi / 2), name="TV screen")
    _keep(tv, "tv")
    # the lift (left wall at y=9): brass frame, two sliding doors, floor indicator above
    P.box((-8.97, 9.0, 1.25), (0.08, 1.6, 2.5), M["brass"], "Lift frame")
    P.box((-10.6, 9.0, 1.3), (0.1, 1.6, 2.6), M["brass"], "Lift back")
    for s, nm in ((-1, "a"), (1, "b")):
        o = P.box((-8.94, 9.0 + s * 0.3, 1.15), (0.04, 0.6, 2.3), M["brass"], f"Lift door {nm}")
        _keep(o, f"liftdoor_{nm}")
    ind = _img_mat("Lift indicator", os.path.join(TEX, "lift_indicator.png"), emit=1.5)
    P.plane((-8.92, 9.0, 2.7), (0.7, 0.22), ind, rot=(math.pi / 2, 0, math.pi / 2), name="Lift indicator")
    P.sphere((-8.92, 10.05, 1.15), 0.04, P.mat("Call button", (1, 0.7, 0.3), emit=(1, 0.6, 0.2), strength=4),
             "Lift call button")
    # outside: the flood (night, water up the glass), rain sheet, lightning
    water = P.mat("Flood water", (0.05, 0.08, 0.09), 0.08)
    P.box((0, -12, 0.55), (60, 19.8, 1.1), water, "Flood")
    P.box((0, -30, 10), (80, 1, 30), P.mat("Night", (0.015, 0.02, 0.035), 0.9, emit=(0.02, 0.03, 0.05), strength=0.6),
          "Night backdrop")
    for k in range(10):                                  # dark silhouettes of drowned trees / lamp posts outside
        x = -14 + k * 3.3
        P.cyl((x, -9 - (k % 3) * 3, 0), (x + 0.3, -9 - (k % 3) * 3, 4 + (k % 4)), 0.12,
              P.mat("Silhouette", (0.01, 0.01, 0.012), 0.9), "Outside post")
    rain = P.mat("Rain", (0.2, 0.23, 0.28), 0.2, emit=(0.3, 0.34, 0.42), strength=0.5)      # opaque, thin
    import random
    rnd = random.Random(3)
    for k in range(160):
        x = rnd.uniform(-10, 10)
        y = rnd.uniform(-6, -2.3)
        z = rnd.uniform(1.0, 12)
        P.cyl((x, y, z), (x + 0.04, y, z + 0.5), 0.0025, rain, "Rain", verts=4)
    lt = P.area_light((0, -14, 10), (0, 6, 2), 0, 14.0, (0.75, 0.82, 1.0), name="Lightning")
    _keep(lt, "lightning")
    moon = P.area_light((-4, -8, 6), (0, 6, 1), 140, 10.0, (0.45, 0.55, 0.8), name="Night through glass")
    moon.data.use_shadow = False
    _keep(moon, "night")
    return M


def room199(X0=40.0):
    """room x X0..X0+4.5, y 0..5, h 3; the door in the wall y=0 at x X0+2.5..X0+3.5 (hinge at X0+2.5), corridor in front."""
    paper = P.mat("Room wallpaper", (0.55, 0.47, 0.36), 0.8)
    P.grime(paper, scale=5.0, dark=0.7, bump=0.01)
    floor = P.wood("Room floor", (0.32, 0.2, 0.12), planks=True, rough=0.5)
    cpaper = P.mat("Corridor wallpaper", (0.35, 0.08, 0.09), 0.8)
    P.grime(cpaper, scale=4.0, dark=0.7, bump=0.01)
    carpet = P.mat("Corridor carpet", (0.3, 0.05, 0.06), 0.95)
    wood = P.wood("Room door", (0.36, 0.2, 0.1), planks=False, rough=0.45)
    brass = P.mat("Brass room", (0.82, 0.62, 0.3), 0.28, metal=1.0)
    ceil = P.mat("Room ceiling", (0.75, 0.7, 0.6), 0.9)
    P.box((X0 + 2.25, 2.5, -0.05), (4.7, 5.2, 0.1), floor, "Room floor")
    P.box((X0 + 2.25, 2.5, 3.05), (4.7, 5.2, 0.1), ceil, "Room ceiling")
    P.box((X0 - 0.1, 2.5, 1.5), (0.2, 5.2, 3), paper, "Room wall L")
    P.box((X0 + 4.6, 2.5, 1.5), (0.2, 5.2, 3), paper, "Room wall R")
    P.box((X0 + 2.25, 5.1, 1.5), (4.7, 0.2, 3), paper, "Room wall back")
    # front wall with the door hole x X0+2.5..X0+3.5
    P.box((X0 + 1.2, 0.0, 1.5), (2.6, 0.2, 3), paper, "Room wall front a")
    P.box((X0 + 4.05, 0.0, 1.5), (1.1, 0.2, 3), paper, "Room wall front b")
    P.box((X0 + 3.0, 0.0, 2.65), (1.0, 0.2, 0.7), paper, "Room wall front c")
    for xa, xb in ((X0 - 0.2, X0 + 2.5), (X0 + 3.5, X0 + 4.7)):
        P.box(((xa + xb) / 2, -0.11, 1.4), (xb - xa, 0.02, 2.8), cpaper, "Corridor face")
    P.box((X0 + 3.0, -0.11, 2.6), (1.0, 0.02, 0.4), cpaper, "Corridor face top")
    P.box((X0 + 3.0, -0.12, 2.33), (1.16, 0.04, 0.08), wood, "Door 199 frame top")
    for xx in (X0 + 2.46, X0 + 3.54):
        P.box((xx, -0.12, 1.15), (0.08, 0.04, 2.36), wood, "Door 199 frame side")
    door = P.box((X0 + 3.0, 0.0, 1.15), (0.98, 0.05, 2.28), wood, "Door 199", bevel=0.01)
    hinge = P.empty("Door 199 hinge", (X0 + 2.5, 0.0, 0.0))
    P.parent_keep(door, hinge)
    pl = _img_mat("Plate 199", os.path.join(TEX, "plate199.png"), rough=0.3)
    plate = P.plane((X0 + 3.0, -0.03, 1.75), (0.26, 0.12), pl, rot=(math.pi / 2, 0, 0), name="Plate 199")
    P.parent_keep(plate, hinge)
    for y_, nm in ((-0.05, "out"), (0.05, "in")):
        k = P.sphere((X0 + 3.36, y_, 1.0), 0.03, brass, f"Knob 199 {nm}")
        P.parent_keep(k, hinge)
    OBJ["door199"] = hinge
    # corridor in front (y -2.2..0) with more doors and dim sconces
    P.box((X0 + 2.0, -1.1, -0.05), (18, 2.4, 0.1), carpet, "Corridor floor")
    P.box((X0 + 2.0, -1.1, 2.85), (18, 2.4, 0.1), ceil, "Corridor ceiling")
    P.box((X0 + 2.0, -2.3, 1.4), (18, 0.2, 2.8), cpaper, "Corridor wall far")
    for xx in (X0 - 4.0, X0 + 8.0):
        P.box((xx, 0.0, 1.4), (6.0, 0.2, 2.8), cpaper, "Corridor wall near")
    m_plate = P.mat("Corridor plate", (0.75, 0.6, 0.32), 0.3, metal=0.9)
    for x in (X0 - 5.0, X0 - 1.6, X0 + 6.5, X0 + 9.5):
        door_leaf((x, -2.18, 0), "y+", wood, brass, "Corridor door", plate=m_plate, h=2.2)
    for x in (X0 - 3.0, X0 + 1.0, X0 + 5.0, X0 + 9.0):
        P.sphere((x, -2.15, 2.1), 0.07, P.mat("Corridor sconce", (1, 0.8, 0.55), emit=(1, 0.7, 0.4), strength=4),
                 "Corridor sconce")
    # the corridor light that throws the shadows into the room (through the open door onto the back wall)
    bpy.ops.object.light_add(type="SPOT", location=(X0 + 3.0, -1.95, 1.45))
    sp = bpy.context.object
    sp.name = "Corridor spot"
    sp.data.energy, sp.data.spot_size, sp.data.shadow_soft_size = 900, math.radians(34), 0.02
    sp.data.color = (1.0, 0.78, 0.55)
    sp.rotation_euler = (Vector((0, 1, -0.02))).to_track_quat("-Z", "Y").to_euler()
    OBJ["corridor_spot"] = sp
    cfill = P.area_light((X0 + 2.0, -1.1, 2.7), (X0 + 2.0, -1.1, 0), 320, 6.0, (1.0, 0.75, 0.5), name="Corridor fill")
    cfill.data.use_shadow = False
    # inside: bed, nightstand with a dim lamp, wardrobe, window with the storm
    bedm = P.mat("Bed sheet", (0.82, 0.8, 0.74), 0.8)
    P.box((X0 + 1.3, 3.7, 0.25), (1.6, 2.2, 0.5), P.wood("Bed wood", (0.3, 0.17, 0.09), planks=False), "Bed frame")
    P.box((X0 + 1.3, 3.7, 0.56), (1.5, 2.1, 0.16), bedm, "Bed sheet", bevel=0.05)
    P.box((X0 + 1.3, 4.65, 0.72), (1.3, 0.35, 0.16), bedm, "Pillow", bevel=0.06)
    P.box((X0 + 1.3, 4.95, 0.9), (1.7, 0.1, 1.2), P.wood("Headboard", (0.3, 0.17, 0.09), planks=False), "Headboard")
    P.box((X0 + 2.45, 4.7, 0.3), (0.5, 0.45, 0.6), P.wood("Nightstand", (0.3, 0.17, 0.09), planks=False), "Nightstand")
    shade = P.mat("Lamp shade", (0.9, 0.78, 0.55), 0.7, emit=(1, 0.75, 0.45), strength=1.2)
    P.cyl((X0 + 2.4, 4.7, 0.6), (X0 + 2.4, 4.7, 0.95), 0.02, brass, "Lamp stem")
    lamp_shade = P.cyl((X0 + 2.4, 4.7, 0.9), (X0 + 2.4, 4.7, 1.12), 0.14, shade, "Lamp shade")
    OBJ["lamp_shade"] = lamp_shade
    bpy.ops.object.light_add(type="POINT", location=(X0 + 2.4, 4.7, 1.0))
    ll = bpy.context.object
    ll.name = "Room lamp"
    ll.data.energy, ll.data.color, ll.data.shadow_soft_size = 25, (1.0, 0.72, 0.42), 0.1
    OBJ["room_lamp"] = ll
    P.box((X0 + 0.35, 0.95, 1.1), (0.6, 1.3, 2.2), P.wood("Wardrobe", (0.3, 0.17, 0.09), planks=False), "Wardrobe")
    sky = P.mat("Storm window", (0.03, 0.04, 0.07), 0.5, emit=(0.05, 0.07, 0.13), strength=0.5)
    P.box((X0 + 4.49, 3.7, 1.6), (0.02, 1.1, 1.3), sky, "Room window")
    roomfill = P.area_light((X0 + 2.2, 2.5, 2.9), (X0 + 2.2, 2.5, 0), 40, 3.0, (0.55, 0.62, 0.85), name="Room fill")
    roomfill.data.use_shadow = False
    OBJ["room_fill"] = roomfill
    # the invitation card left on the bed (room part)
    card = _img_mat("Invitation", os.path.join(TEX, "invitation.png"), emit=0.15, rough=0.4)
    c = P.plane((X0 + 1.5, 3.3, 0.645), (0.18, 0.26), card, rot=(0, 0, 0.4), name="Card on bed")
    OBJ["card_bed"] = c


def lift_panel():
    """the button panel inside the lift cabin (cabin x -10.6..-9, y 8.2..9.8): on the wall y=8.22, facing +y."""
    pm = _img_mat("Lift panel", os.path.join(TEX, "lift_panel.png"), emit=0.35, rough=0.25)
    pan = P.plane((-9.6, 8.22, 1.45), (0.36, 0.72), pm, rot=(math.pi / 2, 0, math.pi), name="Lift panel")
    OBJ["panel"] = pan
    # cabin walls (brushed steel), ceiling light, floor
    steel = P.mat("Cabin steel", (0.62, 0.6, 0.56), 0.35, metal=0.9)
    P.box((-9.8, 8.15, 1.3), (1.6, 0.1, 2.6), steel, "Cabin wall a")
    P.box((-9.8, 9.85, 1.3), (1.6, 0.1, 2.6), steel, "Cabin wall b")
    P.box((-9.8, 9.0, 2.62), (1.6, 1.8, 0.05), steel, "Cabin ceiling")
    P.box((-9.8, 9.0, 0.01), (1.6, 1.8, 0.02), P.mat("Cabin floor", (0.12, 0.1, 0.09), 0.6), "Cabin floor")
    cl = P.area_light((-9.8, 9.0, 2.55), (-9.8, 9.0, 0), 22, 0.9, (1.0, 0.92, 0.8), name="Cabin light")
    OBJ["cabin_light"] = cl
    # the smudge over the top of the panel (hides the button with no number); my hand wipes it away
    sm = P.mat("Smudge", (0.08, 0.06, 0.05), 0.95, alpha=0.95)
    sm.surface_render_method = "BLENDED" if hasattr(sm, "surface_render_method") else sm.blend_method
    o = P.sphere((-9.6, 8.238, 1.74), 0.06, sm, "Smudge", scale=(1.35, 0.1, 1.0))
    OBJ["smudge"] = o
    glow = P.mat("Hidden button", (0.27, 0.26, 0.25), 0.3, emit=(1.0, 0.08, 0.04), strength=0.0)
    b = P.cyl((-9.6, 8.221, 1.74), (-9.6, 8.229, 1.74), 0.03, glow, "Hidden button", verts=24)
    OBJ["hidden_button"] = b


def join_static(keep=("Flood",)):
    """Merge every still set mesh into one object (hundreds of balusters, steps, rain streaks... cost a lot per frame
    as separate objects). Keeps what the film animates: OBJ entries, their children, and the names in `keep`."""
    held = set()
    for v in OBJ.values():
        for o in (v if isinstance(v, (list, tuple)) else [v]):
            held.add(o.name)
            for c in o.children_recursive:
                held.add(c.name)
    todo = [o for o in bpy.data.objects if o.type == "MESH" and o.name not in held and o.name not in keep
            and o.parent is None and not o.children]
    if len(todo) < 2:
        return None
    base = bpy.data.objects.new("Set static", bpy.data.meshes.new("Set static"))
    bpy.context.scene.collection.objects.link(base)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in todo:
        for md in list(o.modifiers):          # bevels are cosmetic: drop them rather than apply 1000 times
            o.modifiers.remove(md)
        o.select_set(True)
    base.select_set(True)
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.join()
    print("JOINED", len(todo), "set objects ->", len(base.data.polygons), "faces", flush=True)
    return base
