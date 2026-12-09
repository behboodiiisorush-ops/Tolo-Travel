"""«تب رقص» — the long film (16:9, ~6 min) in the «واگن آخر» toon POV look (puppets, toon shading, Freestyle ink),
natural POV lens (no fisheye). One connected train: Wagen 8 (Y -18.4 .. -0.5), a short gangway, the vestibule of
Wagen 7 with the sliding glass door at Y 0 and the red uncoupling box, then the Bordbistro (Y 2.8 .. 16).
Beats are keyed to the line times (captions.T / E), so they follow the user's recordings when they arrive.
    ../cast/vendor/venv/bin/python film.py --still 100,2000     -> test/still_####.png
    ../cast/vendor/venv/bin/python film.py --save               -> dance_long.blend (render.py renders it)
"""
import math, os, random, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
import common as C                                        # noqa: E402
from common import toon, glow_mat, glass_mat, box, ball, rod, empty, parent_keep, D, seg, lerp  # noqa: E402
from captions import T, E, END, CAPTIONS                  # noqa: E402

sc = bpy.context.scene
FPS = 24
NF = int(END * FPS) + 1
TX8 = os.path.join(HERE, "..", "dance_train", "tex")
TX = os.path.join(HERE, "tex")
random.seed(8)
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
FRAMES = range(1, NF + 1, 2)            # on twos: key the odd frames only (post doubles them)
if "--frames" in sys.argv:              # build only around some frames (fast tests)
    want = [int(v) for v in sys.argv[sys.argv.index("--frames") + 1].split(",")]
    FRAMES = sorted({f for w in want for f in range(max(1, w - 4), min(NF, w + 4) + 1)})

# ---- story beats (seconds)
SIT_BACK = E["m04"] + 13.0              # back in our seats after the bistro
CLUNK = E["a11"] + 0.25                 # the coupler lets go
OPEN = CLUNK + 2.2                      # I pull the glass door open
DOOR_SHUT = T["k02"] - 0.2              # the conductor slides it shut
LEVER = E["a11"]


def gap(t):
    d = t - CLUNK
    return 0.0 if d <= 0 else 0.02 * d + 0.0004 * d * d


# ============================================================ materials
def img_mat(name, path, glow=0.55):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path, check_existing=True)
    t = nt.nodes.new("ShaderNodeBsdfToon")
    t.inputs["Size"].default_value = 0.6
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Strength"].default_value = glow
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tx.outputs["Color"], t.inputs["Color"])
    nt.links.new(tx.outputs["Color"], e.inputs["Color"])
    nt.links.new(t.outputs[0], add.inputs[0])
    nt.links.new(e.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


M = dict(
    wall=toon("Wall", (0.88, 0.88, 0.86), 0.25), low=toon("Wall low", (0.42, 0.5, 0.6), 0.2),
    floor=toon("Floor", (0.25, 0.27, 0.3), 0.15), ceil=toon("Ceiling", (0.95, 0.95, 0.93), 0.35),
    seat=toon("Seat", (0.18, 0.3, 0.62), 0.22), shell=toon("Seat shell", (0.55, 0.57, 0.6), 0.2),
    head=toon("Headrest", (0.96, 0.96, 0.94), 0.35), table=toon("Table", (0.78, 0.76, 0.72), 0.25),
    metal=toon("Steel", (0.7, 0.72, 0.75), 0.3), dark=toon("Dark metal", (0.16, 0.16, 0.18), 0.1),
    strip=glow_mat("Light strip", (1.0, 0.96, 0.86), 2.5), strip8=glow_mat("Light strip 8", (1.0, 0.96, 0.86), 2.5),
    rubber=toon("Bellows", (0.1, 0.1, 0.11), 0.05), paint=toon("Car paint", (0.92, 0.92, 0.9), 0.3),
    stripe=toon("Car stripe", (0.78, 0.1, 0.1), 0.3), red=toon("Red", (0.85, 0.08, 0.06), 0.35),
    glass=glass_mat(), dglass=None, wood=toon("Counter wood", (0.55, 0.36, 0.2), 0.2), bread=toon("Bread", (0.72, 0.46, 0.22), 0.3),
    crumb=toon("Crumb", (0.95, 0.88, 0.7), 0.4), spot=toon("Ergot", (0.08, 0.06, 0.07), 0.0),
    cup=toon("Cup", (0.97, 0.97, 0.95), 0.4), coffee=toon("Coffee machine", (0.2, 0.2, 0.22), 0.15),
    blood=toon("Blood", (0.6, 0.02, 0.03), 0.2), pole=toon("Pole", (0.12, 0.12, 0.13), 0.0),
    lamp=glow_mat("Track lamp", (1.0, 0.85, 0.55), 12.0), far=glow_mat("Far light", (1.0, 0.78, 0.45), 8.0),
    trees=toon("Tree line", (0.02, 0.03, 0.04), 0.0), rail=toon("Rail", (0.55, 0.56, 0.6), 0.2),
    display=img_mat("Display", os.path.join(TX8, "display.png"), 1.6),
    display7=img_mat("Display 7", os.path.join(TX8, "display7.png"), 1.6),
    lever=img_mat("Lever box", os.path.join(TX8, "lever.png"), 0.5),
    notbremse=img_mat("Notbremse", os.path.join(TX8, "notbremse.png"), 0.4),
    sticker=img_mat("Sticker", os.path.join(TX8, "door_sticker.png"), 0.4),
    plate8=img_mat("Plate 8", os.path.join(TX8, "wagen_plate.png"), 0.4),
    ausgang=img_mat("Ausgang", os.path.join(TX8, "ausgang.png"), 1.2),
    bag=img_mat("Bistro bag", os.path.join(TX8, "bag.png"), 0.3),
    menu=img_mat("Menu", os.path.join(TX, "menu.png"), 1.0), price=img_mat("Price", os.path.join(TX, "price.png"), 0.6),
    bistro=img_mat("Bistro sign", os.path.join(TX, "bistro_sign.png"), 0.9),
    dirs=img_mat("Direction", os.path.join(TX, "dir.png"), 0.5),
)


def ballast():
    m = bpy.data.materials.new("Ballast")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (5.0, 0.08, 5.0)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 4.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.04, 0.04, 0.045, 1)
    ramp.color_ramp.elements[1].color = (0.32, 0.3, 0.28, 1)
    t = nt.nodes.new("ShaderNodeBsdfToon")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Strength"].default_value = 0.25
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], t.inputs["Color"])
    nt.links.new(ramp.outputs["Color"], e.inputs["Color"])
    nt.links.new(t.outputs[0], add.inputs[0])
    nt.links.new(e.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m, mp


M["ballast"], BALLAST_MAP = ballast()


def door_glass():
    """clear glass for the doors (the common roof glass glows and washes out faces behind it)"""
    m = bpy.data.materials.new("Door glass")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs[0].default_value = (0.9, 0.95, 0.95, 1)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (0.7, 0.8, 0.85, 1)
    e.inputs["Strength"].default_value = 0.025
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(e.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


M["dglass"] = door_glass()

ALL8 = []


def B(loc, size, key, name="box", car8=False, rot=None, bevel=0.0):
    o = box(loc, size, M[key] if isinstance(key, str) else key, name, bevel)
    if rot:
        o.rotation_euler = rot
    if car8:
        ALL8.append(o)
    return o


def sign(loc, size, key, facing, car8=False, name="sign"):
    rot = {"-y": (D(90), 0, 0), "+y": (D(90), 0, D(180)), "+x": (D(90), 0, D(90)), "-x": (D(90), 0, D(-90))}[facing]
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    o.name = name
    o.data.materials.append(M[key])
    if car8:
        ALL8.append(o)
    return o


# ============================================================ the train
W2, H_ = 1.4, 2.3


def side_walls(y0, y1, car8, windows=True):
    L = y1 - y0
    for sx in (-1, 1):
        x = sx * (W2 + 0.03)
        B((x, (y0 + y1) / 2, 0.41), (0.06, L, 0.82), "low", "Wall low", car8)
        B((x, (y0 + y1) / 2, 2.04), (0.06, L, 0.52), "wall", "Wall top", car8)
        B((sx * (W2 + 0.1), (y0 + y1) / 2, 1.15), (0.04, L, 2.6), "paint", "Car side", car8)
        y = y0
        while y < y1 - 0.01:
            pier = min(0.34, y1 - y)
            B((x, y + pier / 2, 1.3), (0.07, pier, 0.96), "wall", "Pier", car8)
            y += pier
            wl = min(1.45, y1 - y)
            if wl > 0.05 and windows:
                B((sx * (W2 + 0.06), y + wl / 2, 1.3), (0.012, wl, 0.96), "glass", "Window", car8)
                B((x - sx * 0.04, y + wl / 2, 0.835), (0.12, wl, 0.03), "shell", "Sill", car8)
            elif wl > 0.05:
                B((x, y + wl / 2, 1.3), (0.07, wl, 0.96), "wall", "Wall", car8)
            y += wl
        B((sx * 1.1, (y0 + y1) / 2, 1.98), (0.5, L, 0.02), "metal", "Rack", car8)
        B((sx * 0.86, (y0 + y1) / 2, 2.0), (0.025, L, 0.05), "metal", "Rack lip", car8)
        B((sx * 0.55, (y0 + y1) / 2, H_ - 0.02), (0.1, L - 0.4, 0.02), "strip8" if car8 else "strip", "Strip", car8)
    B((0, (y0 + y1) / 2, -0.04), (2 * W2, L, 0.08), "floor", "Floor", car8)
    B((0, (y0 + y1) / 2, H_ + 0.04), (2 * W2, L, 0.08), "ceil", "Ceiling", car8)


def end_wall(ye, car8, face):
    for sx in (-1, 1):
        B((sx * 0.925, ye, H_ / 2), (0.95, 0.08, H_), "wall", "End wall", car8)
        B((sx * 0.98, ye + face * 0.06, 1.15), (1.06, 0.04, 2.6), "paint", "End face", car8)
        B((sx * 0.98, ye + face * 0.085, 0.9), (1.06, 0.02, 0.12), "stripe", "Stripe", car8)
    B((0, ye, 2.15), (0.9, 0.08, 0.3), "wall", "Lintel", car8)
    B((0, ye + face * 0.06, 2.33), (0.9, 0.04, 0.26), "paint", "End face top", car8)
    B((0, ye + face * 0.06, -0.55), (2 * W2 + 0.2, 0.04, 1.1), "dark", "End skirt", car8)


def seat(x, y, s, car8=True):
    B((x, y, 0.42), (0.46, 0.5, 0.11), "seat", "Seat cushion", car8, bevel=0.03)
    B((x, y, 0.2), (0.38, 0.4, 0.36), "shell", "Seat base", car8)
    B((x, y - s * 0.26, 0.82), (0.46, 0.1, 0.72), "seat", "Seat back", car8, rot=(D(-8 * s), 0, 0), bevel=0.03)
    B((x, y - s * 0.205, 1.13), (0.36, 0.05, 0.16), "head", "Headrest", car8, rot=(D(-8 * s), 0, 0))


ROWS = [-1.55, -2.47, -3.39, -4.31] + [-7.75 - 0.92 * i for i in range(12)]


def build_car8():
    y0, y1 = -18.4, -0.5
    side_walls(y0, y1, True)
    end_wall(y1, True, +1)
    end_wall(y0, True, -1)
    B((0, y0 + 0.02, 1.0), (0.88, 0.03, 1.98), "glass", "Far door", True)
    sign((0, y0 + 0.07, 2.12), (0.75, 0.12), "display", "+y", True, "Display far")
    for fac, dy in (("+y", 0.012), ("-y", -0.012)):
        sign((0, -9.0 + dy, 2.06), (0.9, 0.14), "display", fac, True, "Display mid")
    B((0, -9.0, 2.06), (0.93, 0.02, 0.17), "dark", "Display box", True)
    for y in ROWS:
        if y > y0 + 0.5:
            for x in (-1.1, -0.6, 0.6, 1.1):
                seat(x, y, +1)
    for x in (-1.1, -0.6, 0.6, 1.1):
        seat(x, -5.5, -1)
        seat(x, -6.75, +1)
    for sx in (-1, 1):
        B((sx * 0.86, -6.12, 0.74), (0.95, 0.62, 0.035), "table", "Table", True, bevel=0.01)
        B((sx * 1.3, -6.12, 0.37), (0.06, 0.12, 0.74), "shell", "Table leg", True)
    B((-1.36, -1.0, 1.9), (0.04, 0.22, 0.06), "red", "Notbremse", True)
    sign((-1.365, -1.0, 2.05), (0.28, 0.14), "notbremse", "+x", True)
    sign((0.9, -0.6, 1.6), (0.24, 0.24), "plate8", "+y", True)
    sign((0, -0.6, 2.12), (0.75, 0.12), "display", "+y", True, "Display near")
    # gangway: bridge plate + bellows half + coupler (belong to Wagen 8)
    B((0, -0.26, -0.03), (1.0, 0.5, 0.06), "dark", "Bridge plate", True)
    for i in range(4):
        y = -0.47 + i * 0.065
        for sx in (-1, 1):
            B((sx * 0.62, y, 1.05), (0.12, 0.05, 2.25), "rubber", "Bellows", True)
        B((0, y, 2.2), (1.36, 0.05, 0.12), "rubber", "Bellows top", True)
    ALL8.append(rod((0, -0.62, -0.55), (0, -0.25, -0.55), 0.09, M["dark"], "Coupler 8"))
    B((0, -0.2, -0.55), (0.26, 0.1, 0.26), "dark", "Coupler head 8", True)
    B((-0.15, -9.35, 0.004), (0.35, 0.22, 0.004), "blood", "Blood", True)
    # our table: the bistro bag, a cup, the half-eaten roll lands here when we come back
    B((0.42, -6.3, 0.857), (0.15, 0.08, 0.2), M["bag"], "Bag", True)
    ALL8.append(rod((1.15, -5.95, 0.757), (1.15, -5.95, 0.86), 0.035, M["cup"], "Cup"))
    table_roll = bread_roll((0.85, -6.0, 0.8), "Table roll", bitten=True)
    for o in table_roll:
        ALL8.append(o)
    return table_roll


def bread_roll(loc, name, bitten=False, k=1.0):
    x, y, z = loc
    parts = [ball((x, y, z), 0.06 * k, M["bread"], name, scale=(1.35, 0.9, 0.62))]
    rnd = random.Random(len(name))
    for i in range(6):                                  # the black ergot grains in the rye
        a = rnd.uniform(0, 6.28)
        parts.append(ball((x + 0.06 * k * math.cos(a), y + 0.04 * k * math.sin(a), z + 0.03 * k), 0.008 * k, M["spot"],
                          name + " grain", scale=(1.6, 0.8, 0.8), seg=8))
    if bitten:
        parts.append(ball((x - 0.06 * k, y + 0.02 * k, z + 0.005), 0.032 * k, M["crumb"], name + " bite",
                          scale=(0.6, 1, 0.8), seg=10))
    return parts


def build_vestibule():
    y0, y1 = 0.0, 2.8
    B((0, 1.4, -0.04), (2 * W2, 2.8, 0.08), "floor", "Floor 7")
    B((0, 1.4, H_ + 0.04), (2 * W2, 2.8, 0.08), "ceil", "Ceiling 7")
    B((0, 1.4, H_ - 0.02), (0.5, 1.6, 0.02), "strip", "Strip 7")
    for sx in (-1, 1):
        x = sx * (W2 + 0.03)
        B((x, 0.45, H_ / 2), (0.06, 0.9, H_), "wall", "Vest wall")
        B((x, 2.3, H_ / 2), (0.06, 1.0, H_), "wall", "Vest wall")
        B((x, 1.35, 0.5), (0.05, 0.9, 1.0), "paint", "Outer door")
        B((x, 1.35, 1.95), (0.05, 0.9, 0.7), "paint", "Outer door")
        B((sx * (W2 + 0.05), 1.35, 1.3), (0.012, 0.6, 0.6), "glass", "Door window")
        for dy in (-0.33, 0.33):
            B((x, 1.35 + dy, 1.3), (0.05, 0.24, 0.6), "paint", "Outer door")
        B((x - sx * 0.04, 1.75, 1.1), (0.03, 0.04, 0.3), "dark", "Grab")
        sign((x - sx * 0.035, 1.35, 2.15), (0.4, 0.12), "ausgang", "-x" if sx > 0 else "+x", False, "Ausgang")
    end_wall(y0, False, -1)
    for i in range(3):
        y = -0.03 - i * 0.065
        for sx in (-1, 1):
            B((sx * 0.62, y, 1.05), (0.12, 0.05, 2.25), "rubber", "Bellows 7")
        B((0, y, 2.2), (1.36, 0.05, 0.12), "rubber", "Bellows 7 top")
    rod((0, 0.1, -0.55), (0, -0.15, -0.55), 0.09, M["dark"], "Coupler 7")
    door = empty("Door", (0, 0.06, 0))
    parts = [B((0, 0.06, 1.0), (0.9, 0.025, 1.96), "dglass", "Door glass")]
    for lx, lz, sx_, sz_ in ((-0.43, 1.0, 0.04, 1.98), (0.43, 1.0, 0.04, 1.98), (0, 1.97, 0.9, 0.04),
                             (0, 0.03, 0.9, 0.06)):
        parts.append(B((lx, 0.06, lz), (sx_, 0.035, sz_), "dark", "Door frame"))
    parts.append(B((-0.36, 0.1, 1.05), (0.03, 0.03, 0.5), "metal", "Door handle"))
    parts.append(sign((0, 0.081, 0.92), (0.3, 0.12), "sticker", "+y", False, "Door sticker"))
    for o in parts:
        parent_keep(o, door)
    sign((W2 - 0.005, 0.42, 1.35), (0.34, 0.42), "lever", "-x", False, "Lever box")
    lever = empty("Lever pivot", (W2 - 0.06, 0.42, 1.28))
    for o in (rod((W2 - 0.06, 0.42, 1.28), (W2 - 0.17, 0.42, 1.43), 0.02, M["metal"], "Lever"),
              ball((W2 - 0.17, 0.42, 1.43), 0.04, M["red"], "Lever knob")):
        parent_keep(o, lever)
    lever.rotation_mode = "XYZ"
    return door, lever


def build_bistro():
    """Wagen 7 = the Bordbistro: automatic glass door, counter with a glass case of rye rolls, menu board."""
    y0, y1 = 2.8, 16.0
    side_walls(y0, y1, False)
    for sx in (-1, 1):
        B((sx * 0.925, y0, H_ / 2), (0.95, 0.08, H_), "wall", "Bistro end wall")
        B((sx * 0.925, y1, H_ / 2), (0.95, 0.08, H_), "wall", "Bistro far wall")
    B((0, y0, 2.15), (0.9, 0.08, 0.3), "wall", "Bistro lintel")
    B((0, y1, 1.15), (0.9, 0.08, 2.3), "wall", "Bistro far door")
    sign((0, y0 - 0.05, 2.12), (0.5, 0.25), "bistro", "-y", False, "Bistro sign")
    sign((-0.9, y0 + 0.05, 1.7), (0.4, 0.2), "dirs", "+y", False, "Directions")
    bd = empty("Bistro door", (0, y0, 0))
    for o in (B((0, y0, 1.0), (0.9, 0.03, 1.96), "glass", "Bistro door glass"),
              B((-0.43, y0, 1.0), (0.04, 0.04, 1.98), "dark", "Bistro door frame"),
              B((0.43, y0, 1.0), (0.04, 0.04, 1.98), "dark", "Bistro door frame")):
        parent_keep(o, bd)
    # counter on the +X side
    B((0.95, 8.0, 0.5), (0.9, 4.0, 1.0), "wood", "Counter", bevel=0.02)
    B((0.95, 8.0, 1.02), (0.95, 4.05, 0.04), "table", "Counter top")
    B((0.6, 7.6, 1.2), (0.3, 1.4, 0.32), "glass", "Display case")
    B((0.6, 7.6, 1.045), (0.3, 1.4, 0.01), "shell", "Display shelf")
    for i in range(7):
        for o in bread_roll((0.55 + 0.08 * (i % 2), 7.05 + 0.18 * i, 1.09), f"Case roll {i}"):
            pass
    sign((0.44, 7.6, 1.12), (0.22, 0.09), "price", "-x", False, "Price tag")
    B((1.25, 9.2, 1.3), (0.3, 0.4, 0.55), "coffee", "Coffee machine", bevel=0.03)
    B((1.12, 9.2, 1.2), (0.05, 0.08, 0.05), "metal", "Spout")
    for i in range(4):
        rod((1.3, 6.4 + 0.1 * i, 1.04), (1.3, 6.4 + 0.1 * i, 1.14), 0.035, M["cup"], "Stacked cup")
    sign((W2 - 0.01, 8.0, 1.75), (1.4, 0.88), "menu", "-x", False, "Menu board")
    B((1.25, 8.0, 1.75), (0.3, 3.8, 0.03), "wood", "Shelf")
    # standing tables on the -X side
    for y in (11.2, 13.2):
        B((-1.1, y, 1.05), (0.5, 0.7, 0.04), "table", "Stand table", bevel=0.01)
        rod((-1.1, y, 0.0), (-1.1, y, 1.05), 0.04, M["metal"], "Table post")
    return bd


def build_outside():
    P = bpy.ops.mesh.primitive_plane_add
    P(size=1, location=(0, -10, -1.15))
    g = bpy.context.object
    g.scale = (40, 140, 1)
    g.data.materials.append(M["ballast"])
    for x in (-0.72, 0.72):
        box((x, -10, -1.07), (0.07, 140, 0.15), M["rail"], "Rail")
    for sx in (-1, 1):
        box((sx * 14, -10, 2.0), (0.5, 140, 6.0), M["trees"], "Tree line")
    moving = []
    for i in range(8):
        sx = 1 if i % 2 else -1
        p = rod((sx * 3.0, 0, -1.15), (sx * 3.0, 0, 4.2), 0.07, M["pole"], "Pole")
        lamp = ball((sx * 3.0, 0, 4.2), 0.1, M["lamp"], "Lamp")
        parent_keep(lamp, p)
        moving.append((p, i * 9.0, 72.0, 28.0))
    for i in range(14):
        sx = 1 if i % 2 else -1
        l = ball((sx * random.uniform(40, 90), 0, random.uniform(0.5, 6)), 0.3, M["far"], "Far light")
        moving.append((l, random.uniform(0, 160), 160.0, 3.0))
    return moving


# ============================================================ people
Person, LOOKS = C.Person, C.LOOKS


def head_hair(p, col, scale=(1, 0.95, 0.9), off=(0, -0.14, 0.16)):
    return C.hair_cap(p, col, scale=scale, off=off, r=1.04)


def make_conductor():
    L = dict(skin=(0.93, 0.74, 0.62), top=(0.1, 0.13, 0.3), pants=(0.1, 0.13, 0.3), shoes=(0.06, 0.06, 0.06),
             hair=(0.55, 0.54, 0.52), iris=(0.3, 0.4, 0.55), brow=1.4, brow_col=(0.5, 0.5, 0.5), lid=0.4,
             buttons=(0.9, 0.8, 0.4), collar=(0.95, 0.95, 0.95), nose=(1.2, 1.1, 1.1), belly=0.6, width=1.05)
    p = Person("Conductor", 1.04, 0.2, L)
    R, hc, head = p.R, p.head_c, p.p["head"]
    head_hair(p, L["hair"])
    p.add(ball(hc + Vector((0, 0.95 * R, -0.33 * R)), 0.28 * R, toon("Conductor mustache", (0.5, 0.5, 0.5)),
               "mustache", scale=(1.8, 0.6, 0.55)), head)
    cap = toon("Conductor cap", (0.1, 0.13, 0.3))
    bpy.ops.mesh.primitive_cylinder_add(radius=1.0 * R, depth=0.42 * R, location=hc + Vector((0, 0, 0.75 * R)),
                                        vertices=28)
    p.add(C.finish(bpy.context.object, cap, "cap", smooth=True), head)
    p.add(box(hc + Vector((0, 0.95 * R, 0.56 * R)), (1.3 * R, 0.7 * R, 0.08 * R), toon("Visor", (0.05, 0.05, 0.06)),
              "cap visor"), head)
    p.add(box(hc + Vector((0, 0.0, 0.72 * R)), (2.04 * R, 2.04 * R, 0.1 * R), toon("Cap band", (0.8, 0.1, 0.1)),
              "cap band"), head)
    z = 0.86 * p.s + 0.29 * p.s
    p.add(box((0, 0.15, z + 0.12), (0.06, 0.02, 0.3), toon("Tie", (0.8, 0.1, 0.1)), "tie"), p.p["torso"])
    return p


def make_dancer():
    L = dict(skin=(0.9, 0.72, 0.6), top=(0.95, 0.95, 0.93), pants=(0.25, 0.25, 0.22), shoes=(0.2, 0.13, 0.08),
             hair=(0.32, 0.22, 0.14), iris=(0.3, 0.3, 0.2), lid=0.0, eye=1.25, gloves=(0.75, 0.08, 0.08),
             lips=(0.65, 0.2, 0.2), collar=(0.95, 0.95, 0.93), nose=(1.1, 1.1, 1.0))
    p = Person("Dancer", 1.02, 0.2, L)
    R, hc, head = p.R, p.head_c, p.p["head"]
    head_hair(p, L["hair"])
    for k in range(5):                                           # messy hair tufts
        a = k * 1.3
        p.add(ball(hc + Vector((0.6 * math.cos(a) * R, -0.2 * R, (0.85 + 0.1 * math.sin(a)) * R)), 0.28 * R,
                   toon("Dancer hair", L["hair"]), "tuft", scale=(0.6, 0.6, 1.3)), head)
    for k in range(4):                                           # blood stains on the shirt
        p.add(ball((0.08 * (k - 1.5), 0.14, 0.86 * p.s + 0.2 + 0.08 * k), 0.04, M["blood"], "stain",
                   scale=(1, 0.3, 1.4), seg=8), p.p["torso"])
    return p


def make_green():
    L = dict(skin=(0.97, 0.82, 0.72), top=(0.15, 0.55, 0.28), pants=(0.3, 0.3, 0.34), shoes=(0.2, 0.15, 0.12),
             hair=(0.85, 0.68, 0.35), iris=(0.3, 0.5, 0.6), lashes=True, lips=(0.8, 0.3, 0.35), blush=(0.95, 0.6, 0.6),
             collar=(0.15, 0.5, 0.25))
    p = Person("Green", 0.96, 0.2, L)
    R, hc, head = p.R, p.head_c, p.p["head"]
    head_hair(p, L["hair"], scale=(1.08, 1.0, 0.95))
    for sx in (-1, 1):
        p.add(ball(hc + Vector((sx * 0.85 * R, -0.1 * R, -0.35 * R)), 0.38 * R, toon("Green hair", L["hair"]), "bob",
                   scale=(0.55, 0.9, 1.3)), head)
    bite = p.add(ball(hc + Vector((0.6 * R, -0.1 * R, -1.35 * R)), 0.25 * R, M["blood"], "bite", scale=(1, 0.6, 1)),
                 p.p["neck"])
    return p, bite


def make_young():
    L = dict(skin=(0.82, 0.6, 0.45), top=(0.95, 0.5, 0.12), pants=(0.2, 0.3, 0.5), shoes=(0.95, 0.95, 0.95),
             hair=(0.08, 0.06, 0.05), iris=(0.25, 0.18, 0.1), lid=0.2, gloves=None)
    L.pop("gloves")
    p = Person("Young", 1.0, 0.2, L)
    R, hc, head = p.R, p.head_c, p.p["head"]
    head_hair(p, L["hair"], scale=(1.02, 0.98, 0.85))
    band = toon("Headphones", (0.12, 0.12, 0.14))
    bpy.ops.mesh.primitive_torus_add(location=hc + Vector((0, -0.05 * R, 0.15 * R)), rotation=(0, D(90), 0),
                                     major_radius=1.08 * R, minor_radius=0.07 * R, major_segments=24, minor_segments=6)
    p.add(C.finish(bpy.context.object, band, "headphone band", True), head)
    for sx in (-1, 1):
        p.add(ball(hc + Vector((sx * 1.05 * R, 0, -0.05 * R)), 0.3 * R, band, "ear cup", scale=(0.5, 1, 1)), head)
    hp = p.hand_world("R")
    phone = p.add(box(hp + Vector((0, 0.05, 0.05)), (0.07, 0.012, 0.14), toon("Young phone", (0.1, 0.1, 0.12)),
                      "phone"), p.p["elbowR"])
    return p, phone


def make_seller():
    L = dict(skin=(0.86, 0.64, 0.5), top=(0.95, 0.95, 0.93), pants=(0.15, 0.15, 0.17), shoes=(0.1, 0.1, 0.1),
             hair=(0.25, 0.12, 0.06), iris=(0.3, 0.2, 0.1), lashes=True, lips=(0.75, 0.3, 0.35), lid=0.3)
    p = Person("Seller", 0.95, 0.2, L)
    R, hc, head = p.R, p.head_c, p.p["head"]
    head_hair(p, L["hair"])
    p.add(ball(hc + Vector((0, -0.9 * R, -0.1 * R)), 0.4 * R, toon("Seller hair", L["hair"]), "ponytail",
               scale=(0.7, 0.7, 1.4)), head)
    z = 0.86 * p.s
    p.add(box((0, 0.14, z + 0.1), (0.38, 0.02, 0.7), toon("Apron", (0.6, 0.1, 0.12)), "apron"), p.p["torso"])
    p.add(ball(hc + Vector((0, 0, 0.75 * R)), 0.9 * R, toon("Seller cap", (0.6, 0.1, 0.12)), "cap",
               scale=(1.05, 1.05, 0.35)), head)
    return p


mom, lena = C.make_mom(), C.make_lena()
cond, dancer = make_conductor(), make_dancer()
green, green_bite = make_green()
young, young_phone = make_young()
seller = make_seller()
extras = [C.make_extra(i) for i in (1, 3, 5, 6)]
lena_bunny = [o for o in bpy.data.objects if o.name.startswith("Lena bunny")]
floor_bunny = C.bunny((0.1, -4.35, 0.12), empty("Floor bunny root", (0.1, -4.35, 0.12)), "Floor bunny")
roll_lena = bread_roll((0, 0, 0), "Lena roll", bitten=True, k=0.9)
roll_root = empty("Lena roll root")
for o in roll_lena:
    parent_keep(o, roll_root)
roll_young = bread_roll((0, 0, 0), "Young roll", bitten=True)
young_roll_root = empty("Young roll root")
for o in roll_young:
    parent_keep(o, young_roll_root)
burn = [ball((0, 0, 0), 0.02, toon("Burn", (0.95, 0.15, 0.1), 0.9), f"Lena burn {i}") for i in range(3)]


def hand_follow(obj, person, side, f, off=(0, 0, 0)):
    obj.location = person.hand_world(side) + Vector(off)
    obj.keyframe_insert("location", frame=f)


def dance(p, f, t, pos, facing, k=1.0, seed=0.0):
    ph = 2 * math.pi * 1.8 * t + seed
    p.pose(f, t, (pos[0], pos[1], pos[2] if len(pos) > 2 else 0), facing + 35 * math.sin(ph * 0.5) * k,
           run=0.75 * k, run_rate=2.2, lean=-6,
           reach=(140 + 35 * math.sin(ph * 1.3), -35 + 30 * math.sin(ph * 0.9)),
           reach2=(130 + 40 * math.sin(ph * 1.1 + 2), 35 + 30 * math.sin(ph * 0.7 + 1)),
           look=(30 * math.sin(ph * 0.7) * k, 15 * math.sin(ph * 1.6) * k), worry=-0.6,
           z=0.05 * abs(math.sin(ph)) * k)


def path(pts, t):
    """pts [(t, x, y)] -> (x, y, speed)"""
    if t <= pts[0][0]:
        return pts[0][1], pts[0][2], 0.0
    for (ta, xa, ya), (tb, xb, yb) in zip(pts, pts[1:]):
        if ta <= t <= tb:
            u = (t - ta) / max(1e-6, tb - ta)
            return lerp(xa, xb, u), lerp(ya, yb, u), math.hypot(xb - xa, yb - ya) / max(1e-6, tb - ta)
    return pts[-1][1], pts[-1][2], 0.0


def walker(p, f, t, pts, facing_fn=None, **kw):
    x, y, sp = path(pts, t)
    run = min(1.0, sp / 2.2) if sp > 0.05 else 0.0
    fac = facing_fn(t) if facing_fn else kw.pop("facing", 0)
    p.pose(f, t, (x, y, 0), fac, run=max(run, 0.35 if sp > 0.05 else 0.0), run_rate=1.3 + sp * 0.6, **kw)


# ---- paths (Wagen 8 local Y for the people who stay in it; gap() is added after the clunk)
a, b = E["m02"], T["s01"]
MOM_BISTRO = [(a + 0.5, 0.6, -6.75), (a + 1.5, 0.0, -6.6), (a + 7.3, 0.0, -0.5), (a + 11.0, 0.0, 3.6),
              (b - 2.0, 0.2, 7.2)]
LENA_BISTRO = [(a + 1.0, 1.1, -6.75), (a + 2.3, 0.0, -6.6), (a + 8.2, 0.0, -0.5), (a + 11.8, 0.0, 3.6),
               (b - 1.2, 0.15, 8.75)]
c = E["m04"]
MOM_BACK = [(c + 0.8, 0.2, 7.2), (c + 1.6, 0.0, 6.8), (c + 4.5, 0.0, 3.6), (c + 8.0, 0.0, -0.5), (c + 11.0, 0.0, -6.6),
            (c + 12.0, 0.6, -6.75)]
LENA_BACK = [(c + 1.2, 0.15, 8.75), (c + 2.2, 0.0, 7.8), (c + 5.2, 0.0, 3.6), (c + 8.8, 0.0, -0.5),
             (c + 11.6, 0.0, -6.6), (c + 12.6, 1.1, -6.75)]
k1, d3 = E["k01"], E["d03"]
MOM_RUN = [(k1 + 0.6, 0.6, -6.75), (k1 + 1.4, 0.0, -6.5), (T["l06"] - 0.4, 0.45, -3.5), (T["m10"] + 0.6, 0.5, -3.4),
           (T["a07"] + 0.4, 0.55, -3.3), (d3 + 0.6, 0.55, -3.3), (d3 + 1.2, 0.0, -3.0), (DOOR_SHUT + 0.3, 0.0, -1.0),
           (T["k02"] + 1.3, -0.18, -0.3)]
LENA_RUN = [(k1 + 0.9, 1.1, -6.75), (k1 + 1.9, 0.0, -6.4), (T["l06"] - 0.4, 0.05, -4.05), (T["m10"] + 0.8, 0.1, -3.8),
            (T["a07"] + 0.5, 0.75, -3.6), (d3 + 0.8, 0.75, -3.6), (d3 + 1.4, 0.05, -3.4),
            (DOOR_SHUT + 0.5, 0.05, -1.3), (T["k02"] + 1.5, 0.22, -0.24)]
COND = [(T["k01"] - 2.5, 0.0, 2.3), (T["k01"] - 0.3, 0.0, -4.4), (E["k01"] + 0.4, 0.0, -4.4), (E["k01"] + 0.9, 0.0, -4.0),
        (E["k01"] + 3.5, 0.0, -0.5), (E["k01"] + 4.5, 1.0, 0.4), (T["k05"] - 1.2, 1.0, 0.4), (T["k05"] - 0.4, 1.0, 0.45),
        (OPEN + 0.6, 1.0, 0.45), (OPEN + 1.6, 0.75, 1.05)]
GREEN_RUN = [(E["k01"], -0.6, -9.59), (E["k01"] + 0.7, -0.05, -9.2), (E["k01"] + 3.0, 0.0, -5.0),
             (E["k01"] + 5.5, 0.0, -0.4), (E["k01"] + 6.8, -0.9, 2.3)]


def anim_people(door, lever):
    for f in FRAMES:
        t = (f - 1) / FPS
        g = gap(t)
        # ------------------------------------------------ Mom
        if t < E["m02"] + 0.5:
            look = (0, 0)
            if T["a01"] <= t < E["l01"]:
                look = (35, -10)
            mom.pose(f, t, (0.6, -6.75, 0), 0, sit=1, seat_h=0.5, look=look, worry=0.0)
        elif t < T["s01"] - 2.0:
            walker(mom, f, t, MOM_BISTRO, facing=0, worry=0.0)
        elif t < E["m04"] + 0.8:
            reach = (70, 10) if T["l02"] - 3.0 <= t < T["l02"] - 1.0 else None   # hands Lena a roll
            mom.pose(f, t, (0.2, 7.2, 0), -90 + (60 if reach else 0), look=(30 if t > E["s02"] else 0, 0),
                     reach=reach, worry=0.0)
        elif t < SIT_BACK - 1.0:
            walker(mom, f, t, MOM_BACK, facing=180, worry=0.0)
        elif t < E["k01"] + 0.6:
            look = (0, 0)
            if T["d01"] <= t < E["d02"] + 6:
                look = (-40, 0)
            if T["m06"] <= t < E["m08"]:
                look = (35, -15)
            hold = T["m07"] <= t < E["l05"]
            mom.pose(f, t, (0.6, -6.75, 0), 0, sit=1, seat_h=0.5, look=look, worry=2.0 if t > T["p01"] else 0.6,
                     reach=(60, 20) if hold else None, reach2=(60, -10) if hold else None)
        elif t < T["k02"] + 1.3:
            facing = 0
            if T["l06"] - 0.4 <= t < T["a07"] + 0.4:
                facing = 160                                     # turned back to Lena / the bunny
            walker(mom, f, t, MOM_RUN, facing=facing, worry=2.0)
        elif t < CLUNK + 0.2:
            fight = T["m15"] - 0.5 <= t < E["m15"] + 0.5
            bang = T["k02"] + 1.3 <= t < T["k02"] + 2.6
            mom.pose(f, t, (-0.18, -0.3, 0), 160 if fight else 0, worry=2.0,
                     reach=(72 + (25 * math.sin(t * 14) if bang else 0), 10), reach2=(72, -10),
                     look=(0, 8), lean=8)
        else:
            mom.pose(f, t, (-0.2, -0.3 - g, 0), 0, worry=2.0, reach=(70 + 8 * math.sin(t * 2), 5),
                     reach2=(60, -10), look=(-25, -12) if T["m16"] <= t < E["m16"] else (0, 8), lean=-20)
        # ------------------------------------------------ Lena (+ her bunny, her roll, her burning fingertips)
        if t < E["m02"] + 1.0:
            lena.pose(f, t, (1.1, -6.75, 0), 0, sit=1, seat_h=0.42, worry=0.0,
                      reach=(90, 0) if T["l01"] <= t < E["l01"] else None)
        elif t < T["s01"] - 1.2:
            walker(lena, f, t, LENA_BISTRO, facing=0, worry=0.0)
        elif t < E["m04"] + 1.2:
            eat = T["l02"] <= t < T["l02"] + 1.5
            lena.pose(f, t, (0.15, 8.75, 0), -90 + (40 if t > T["l02"] - 1.5 else 0), worry=0.0,
                      reach2=(150, -40) if eat else ((70, -10) if t >= T["l02"] - 1.5 else None))
        elif t < SIT_BACK - 0.4:
            walker(lena, f, t, LENA_BACK, facing=180, worry=0.0, reach2=(45, -10))
        elif t < E["k01"] + 0.9:
            look = (0, 0)
            if T["l03"] <= t < E["l03"]:
                look = (-60, 0)
            lena.pose(f, t, (1.1, -6.75, 0), 0, sit=1, seat_h=0.42, look=look,
                      worry=2.0 if t > T["l03"] else 0.3,
                      reach=(60, 10) if T["m07"] <= t < E["l05"] else None,
                      reach2=(60, -10) if T["m07"] <= t < E["l05"] else None)
        elif t < T["k02"] + 1.5:
            facing = 0
            if T["l06"] - 0.4 <= t < T["a07"] + 0.5:
                facing = 180
            walker(lena, f, t, LENA_RUN, facing=facing, worry=2.0,
                   reach=(100, 0) if T["l06"] <= t < E["l06"] else None)
        elif t < CLUNK + 0.2:
            j = 5 * math.sin(t * 31) if T["g05"] - 1 <= t < CLUNK else 0
            lena.pose(f, t, (0.22, -0.24, 0), 0 + j, worry=2.0, reach=(125, 10), reach2=(125, -10), look=(j, 18))
        else:
            lena.pose(f, t, (0.22, -0.24 - g, 0), 0, worry=2.0, reach=(110 + 6 * math.sin(t * 2.6), 10),
                      reach2=(100, -10), look=(5 * math.sin(t * 23) if t < CLUNK + 6 else 0, 20), lean=-15)
        C.show(lena_bunny, f, t < T["l06"] - 0.4)
        C.show(floor_bunny, f, T["l06"] - 0.4 <= t < T["a07"] + 1.6)
        C.show(roll_lena, f, T["l02"] - 1.5 <= t < SIT_BACK)
        if T["l02"] - 1.5 <= t < SIT_BACK:
            hand_follow(roll_root, lena, "L", f, (0, 0.04, 0.02))
        show_burn = t >= T["l07"] - 0.5
        C.show(burn, f, show_burn)
        if show_burn:
            hp = lena.hand_world("R")
            for i, o in enumerate(burn):
                o.location = hp + Vector((0.03 * (i - 1), 0.02, 0.05))
                o.keyframe_insert("location", frame=f)
        # ------------------------------------------------ the conductor
        if t < T["k01"] - 2.5:
            cond.pose(f, t, (0, 2.3, 0), 180)
            C.show([o for o in bpy.data.objects if o.name.startswith("Conductor")], f, False) if False else None
        else:
            x, y, sp = path(COND, t)
            fac = 180 if t < E["k01"] + 0.7 else (0 if t < E["k01"] + 4.0 else 180)
            if T["k05"] - 0.6 <= t < OPEN + 0.6:
                fac = -90
            kw = {}
            if T["k01"] <= t < E["k01"]:
                kw = dict(wave=1.0)
            if DOOR_SHUT - 0.6 <= t < DOOR_SHUT + 0.6:
                kw = dict(reach=(80, 30))
            if T["k04"] <= t < E["k04"] + 3:
                kw = dict(reach=(90, 10))
            if T["k05"] <= t < OPEN:
                pull = seg(t, LEVER - 0.2, LEVER + 0.25)
                kw = dict(reach=(95 - 45 * pull, 0), reach2=(80, 0))
            run = min(1.0, sp / 2.2) if sp > 0.05 else 0.0
            cond.pose(f, t, (x, y, 0), fac, run=max(run, 0.35 if sp > 0.05 else 0.0), worry=1.5 if t > T["k02"] else 1.0,
                      **kw)
        # ------------------------------------------------ the woman in green
        bit = T["g02"] - 0.4 <= t < E["y02"] + 1.0
        if t < E["k01"]:
            green.pose(f, t, (-0.6, -9.59, 0), 0, sit=1, seat_h=0.5, worry=2.0 if t > T["g02"] - 0.5 else
                       (1.2 if T["g01"] <= t < E["g01"] + 2 else 0.2),
                       look=(-30, 10) if bit else ((-20, 0) if T["g01"] <= t < E["g01"] else (0, 0)),
                       reach=(120, -20) if t > T["g02"] else None, hug=1.0 if bit else 0.0)
        elif t < E["k01"] + 6.8:
            walker(green, f, t, GREEN_RUN, facing=0, worry=2.0, reach=(120, -20))
        else:
            green.pose(f, t, (-0.9, 2.3, 0), -131, worry=2.0, reach=(120, -20), look=(0, -5 if t < OPEN else -15),
                       hug=0.4 if t > T["g05"] else 0.0)
        C.show([green_bite], f, t > T["g02"])
        # ------------------------------------------------ the dancer (the first one)
        if t < T["d02"] - 1.5:
            tap = T["a03"] - 3 <= t
            dancer.pose(f, t, (-1.1, -6.75, 0), 0, sit=1, seat_h=0.5, worry=-0.5,
                        reach2=(95 + 8 * math.sin(t * 18), 40) if tap else None,
                        look=(-50, 0) if t < T["d01"] else (40, 5))
        elif t < E["d02"] + 1.0:
            u = seg(t, T["d02"] - 1.5, T["d02"])
            dance(dancer, f, t, (lerp(-1.1, -0.1, u), lerp(-6.75, -7.2, u)), 0, k=u)
        elif t < T["g02"] - 0.8:
            u = seg(t, E["d02"] + 1.0, T["g02"] - 0.8)
            dance(dancer, f, t, (lerp(-0.1, -0.2, u), lerp(-7.2, -9.1, u)), 180 if u > 0.1 else 0)
        elif t < E["y02"]:
            dancer.pose(f, t, (-0.3, -9.25, 0), -150, lean=-35, hug=1.0, worry=-0.6, z=-0.15)
        elif t < E["y02"] + 3.0:
            dancer.pose(f, t, (0.0, -9.6, 0), 0, crouch=1.0, worry=-0.6, look=(0, 20))      # knocked to the floor
        else:
            y = min(-1.6, -9.4 + 0.25 * max(0.0, t - (E["y02"] + 3.0)))
            dance(dancer, f, t, (0.05, y - g), 0 if t > E["k01"] else 180, seed=1.0)
        # ------------------------------------------------ the young man (films, pulls him off, then dances)
        if t < T["y01"] - 1.0:
            young.pose(f, t, (-0.6, -7.75, 0), 0, sit=1, seat_h=0.5, look=(0, -20))
        elif t < E["y02"] + 1.0:
            film = t < T["g02"] - 0.6
            x = -0.2 if film else lerp(-0.2, -0.1, seg(t, T["g02"] - 0.6, T["y02"]))
            young.pose(f, t, (x, -8.0 if film else -8.9, 0), 180, reach=(90, 0) if film else (80, 0),
                       reach2=(80, 0) if not film else None, worry=1.5 if t > T["g02"] else 0.5)
        elif t < E["y04"]:
            eat = T["y03"] - 1.0 <= t
            young.pose(f, t, (-0.15, -8.4, 0), 10, reach=(70, 10) if eat else None, worry=2.0,
                       look=(0, -25) if T["y03"] <= t < E["y03"] else (0, 0),
                       z=0.02 * math.sin(t * 30) if t > T["y04"] else 0.0)
        else:
            y = min(-2.1, -8.4 + 0.3 * max(0.0, t - E["y04"]))
            if T["d03"] - 2.0 <= t < E["d03"] + 0.5:
                y = min(y, -5.4)
            dance(young, f, t, (-0.1, y - g), 0, seed=2.5)
        C.show(roll_young, f, T["y03"] - 1.0 <= t < E["y04"])
        if T["y03"] - 1.0 <= t < E["y04"]:
            hand_follow(young_roll_root, young, "R", f, (0, 0.04, 0.03))
        C.show([young_phone], f, t < T["g02"] - 0.6)
        # ------------------------------------------------ the bistro seller
        talkie = T["s01"] - 3 <= t < E["m04"] + 3
        seller.pose(f, t, (1.15, 8.0, 0), 90, worry=0.0, look=(0, -10) if T["a02"] <= t < E["s02"] else (0, 0),
                    reach=(60, 0) if T["m03"] <= t < T["a02"] else None)
        # ------------------------------------------------ passengers
        for i, (p, (x, y)) in enumerate(zip(extras, ((1.1, -9.59), (-1.1, -11.43), (0.6, -13.27), (-1.15, 12.2)))):
            if i < 3:
                scared = t > T["g02"]
                p.pose(f, t, (x, y - g, 0), 0, sit=1, seat_h=0.5, worry=2.0 if scared else 0.0,
                       hug=0.8 if scared else 0.0, look=(0, -15) if scared else (0, 0))
            else:
                p.pose(f, t, (x, y, 0), 180, worry=0.0, reach=(70, 0))
        # ------------------------------------------------ doors, lever
        u = seg(t, DOOR_SHUT, DOOR_SHUT + 0.5) - seg(t, OPEN, OPEN + 0.6)
        door.location = (lerp(0.86, 0.0, u), 0, 0)
        door.keyframe_insert("location", frame=f)
        lever.rotation_euler = (0, D(70 * seg(t, LEVER - 0.2, LEVER + 0.25)), 0)
        lever.keyframe_insert("rotation_euler", frame=f)


# ============================================================ camera
SEAT = (0.6, -5.45, 1.22)


def cam_keys():
    K = []

    def k(t, pos, yaw, pitch):
        K.append((t, pos[0], pos[1], pos[2], yaw, pitch))
    S = SEAT
    k(0.0, S, 268, -2)
    k(5.5, S, 268, -2)
    k(6.8, S, 182, -6)
    k(T["a01"] - 0.3, S, 182, -6)
    k(T["a01"] + 0.2, S, 191, -12)
    k(E["l01"], S, 191, -12)
    k(E["l01"] + 0.6, S, 182, -6)
    a = E["m02"]
    k(a + 2.0, S, 182, -4)
    k(a + 3.0, (0.3, -5.5, 1.6), 0, -4)
    k(a + 6.0, (0.0, -2.6, 1.6), 0, -3)
    k(a + 9.0, (0.0, 0.3, 1.6), 0, -3)
    k(a + 11.5, (0.0, 3.0, 1.6), 0, -2)
    k(T["s01"] - 1.5, (-0.05, 6.8, 1.6), 0, -4)
    k(T["s01"] - 0.3, (-0.25, 7.95, 1.6), 272, -4)
    k(E["s01"], (-0.25, 7.95, 1.6), 272, -2)
    k(T["m03"] + 0.3, (-0.25, 7.95, 1.6), 212, -8)
    k(E["m03"], (-0.25, 7.95, 1.6), 212, -8)
    k(T["a02"] + 0.4, (-0.15, 7.7, 1.55), 282, -36)
    k(E["a02"], (-0.15, 7.7, 1.55), 282, -36)
    k(T["s02"] + 0.4, (-0.25, 7.95, 1.6), 272, -2)
    k(E["s02"], (-0.25, 7.95, 1.6), 272, -2)
    k(T["l02"] - 1.0, (-0.25, 7.95, 1.6), 330, -22)
    k(E["l02"], (-0.25, 7.95, 1.6), 330, -22)
    k(T["m04"] + 0.3, (-0.25, 7.95, 1.6), 212, -8)
    c = E["m04"]
    k(c + 1.2, (-0.25, 7.95, 1.6), 212, -8)
    k(c + 2.2, (-0.05, 7.4, 1.6), 180, -4)
    k(c + 5.5, (0.0, 3.6, 1.6), 180, -3)
    k(c + 9.0, (0.0, -0.5, 1.6), 180, -3)
    k(c + 11.8, (0.25, -5.0, 1.6), 180, -6)
    k(SIT_BACK, S, 182, -6)
    k(SIT_BACK + 1.0, S, 262, 0)
    k(T["a03"] - 0.8, S, 262, 0)
    k(T["a03"] - 0.1, S, 132, -6)
    k(E["a03"], S, 132, -6)
    k(T["m05"] + 0.3, S, 182, -6)
    k(E["m05"], S, 182, -6)
    k(T["d01"] - 0.6, S, 132, -4)
    k(E["d01"], S, 132, -4)
    k(T["g01"] - 0.2, S, 165, -2)
    k(E["g01"], S, 165, -2)
    k(T["d02"] - 1.6, S, 140, -2)
    k(E["d02"], S, 155, 0)
    k(T["l03"] - 0.2, S, 165, 0)
    k(T["l03"] + 0.3, S, 191, -10)
    k(T["l03"] + 2.2, S, 191, -10)
    k(T["l03"] + 2.8, S, 168, -2)
    k(T["a04"] + 0.3, S, 188, -8)
    k(E["a04"], S, 188, -8)
    k(T["y01"] - 0.2, S, 155, 0)
    k(E["y01"], S, 160, -2)
    k(T["g02"] - 0.6, S, 166, -4)
    k(E["y02"] + 2.0, S, 166, -6)
    k(T["p01"] - 1.0, S, 170, 12)
    k(E["p01"] - 0.5, S, 170, 12)
    k(T["m06"], S, 182, -6)
    k(E["m06"], S, 182, -6)
    k(T["l04"] + 0.2, S, 190, -10)
    k(E["l04"], S, 190, -10)
    k(T["m07"] + 0.3, S, 186, -30)
    k(E["l05"], S, 188, -24)
    k(T["a05"] + 0.3, S, 182, -6)
    k(E["m08"], S, 182, -6)
    k(T["y03"] - 0.6, S, 150, -4)
    k(E["y04"] + 2.0, S, 155, -2)
    k(T["k01"] - 1.0, S, 165, 0)
    k(T["k01"] - 0.2, (0.45, -5.5, 1.4), 30, 4)
    k(E["k01"], (0.45, -5.5, 1.4), 30, 4)
    k(E["k01"] + 0.8, (0.2, -5.4, 1.6), 0, 0)
    k(T["a06"] - 0.8, (0.05, -4.8, 1.6), 0, -2)
    k(T["a06"], (0.05, -4.6, 1.6), 172, -4)
    k(E["a06"], (0.05, -4.5, 1.6), 172, -4)
    k(E["m09"], (0.05, -4.2, 1.6), 178, -6)
    k(T["l06"] - 0.7, (0.0, -2.6, 1.6), 0, -2)
    k(T["l06"] - 0.1, (0.0, -2.6, 1.6), 180, -18)
    k(E["m10"], (0.0, -2.7, 1.6), 180, -18)
    k(T["a07"] + 0.9, (0.05, -4.05, 1.4), 180, -30)
    k(T["a07"] + 1.4, (0.05, -3.85, 1.0), 180, -60)
    k(E["a07"], (0.05, -3.85, 1.05), 180, -55)
    k(E["a07"] + 0.7, (0.05, -4.1, 1.6), 180, 0)
    k(E["d03"], (0.05, -4.1, 1.6), 180, 2)
    k(E["d03"] + 0.6, (0.05, -3.8, 1.6), 0, -2)
    k(E["d03"] + 2.2, (0.0, -1.4, 1.6), 0, -2)
    k(E["d03"] + 3.3, (0.0, 0.6, 1.6), 0, -2)
    k(T["g03"] + 0.7, (0.05, 0.9, 1.6), 180, -4)
    k(T["k02"] - 0.9, (0.05, 0.85, 1.6), 180, -4)
    k(T["k02"] - 0.5, (0.05, 0.85, 1.6), 238, -8)
    k(T["k02"] + 0.6, (0.05, 0.85, 1.6), 238, -8)
    k(T["k02"] + 1.1, (0.02, 1.5, 1.6), 180, -5)
    for key, yaw, pitch in (("m11", 182, -4), ("k03", 222, -6), ("a09", 180, -6), ("g04", 49, -4), ("m12", 182, -4),
                            ("k04", 222, -6), ("a10", 180, -6), ("l07", 192, -26), ("m13", 181, -4), ("m14", 181, -4),
                            ("g05", 192, -22), ("m15", 181, -2)):
        k(T[key] - 0.1, (0.02, 1.5, 1.6), yaw, pitch)
        k(E[key], (0.02, 1.5, 1.6), yaw, pitch)
    k(T["k05"] - 0.2, (0.05, 1.4, 1.6), 233, -8)
    k(E["a11"] + 0.4, (0.1, 1.3, 1.6), 233, -8)
    k(CLUNK + 1.0, (0.05, 1.0, 1.6), 180, -10)
    k(OPEN - 0.3, (0.02, 0.42, 1.6), 180, -10)
    k(OPEN + 0.8, (0.02, 0.45, 1.6), 180, -12)
    k(OPEN + 2.0, (0.02, 1.2, 1.6), 180, -12)
    k(T["a12"] - 0.6, (0.0, 1.2, 1.58), 180, -14)
    for key, yaw, pitch in (("a12", 180, -14), ("g06", 181, -42), ("k06", 262, -4), ("m16", 180, -12), ("l08", 187, -20),
                            ("g07", 178, -4), ("m17", 180, -12), ("l09", 187, -20), ("a13", 182, -16),
                            ("m18", 181, -12)):
        y = 1.2 - 0.5 * seg(T[key], T["a12"], END)
        k(T[key] - 0.1, (0.0, y, 1.58), yaw, pitch)
        k(E[key], (0.0, y, 1.58), yaw, pitch)
    k(END, (0.0, 0.7, 1.58), 184, -16)
    K.sort()
    return K


CAM_K = cam_keys()


def cam_state(t):
    ks = CAM_K
    if t <= ks[0][0]:
        return Vector(ks[0][1:4]), ks[0][4], ks[0][5]
    for a, b in zip(ks, ks[1:]):
        if a[0] <= t <= b[0]:
            u = seg(t, a[0], b[0])
            ya, yb = a[4], b[4]
            if yb - ya > 180:
                ya += 360
            elif ya - yb > 180:
                yb += 360
            lin = (t - a[0]) / max(1e-6, b[0] - a[0])
            pos = Vector([lerp(a[i], b[i], lin) for i in (1, 2, 3)])
            return pos, lerp(ya, yb, u), lerp(a[5], b[5], u)
    return Vector(ks[-1][1:4]), ks[-1][4], ks[-1][5]


def noise(t, s):
    return math.sin(t * 1.7 + s) * 0.6 + math.sin(t * 3.1 + 2 * s) * 0.3 + math.sin(t * 7.3 + 3 * s) * 0.1


cd = bpy.data.cameras.new("POV")
cd.lens = 24
cd.sensor_fit = "HORIZONTAL"
cd.sensor_width = 36
cd.clip_start = 0.04
cam = bpy.data.objects.new("POV camera", cd)
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "XYZ"
arms = C.POVArms(cam)
pbunny = C.pov_bunny(cam, 0.9)
OUT_L, OUT_R = (-0.3, -0.95, -0.2), (0.3, -0.95, -0.2)


def anim_camera():
    prev, ph = None, 0.0
    for f in FRAMES:
        t = (f - 1) / FPS
        pos, yaw, pitch = cam_state(t)
        sp = 0.0 if prev is None else (pos - prev).length * FPS / 2
        prev = pos.copy()
        mv = min(1.0, sp / 2.0)
        ph += 2 * math.pi * 1.6 / FPS * 2 * mv
        bob = 0.025 * mv * abs(math.sin(ph))
        amp = 0.4 + 1.6 * mv + (1.2 if t > CLUNK else 0.0)
        jolt = 0.0
        if CLUNK <= t < CLUNK + 0.7:
            jolt = 3.0 * math.exp(-(t - CLUNK) * 6) * math.sin((t - CLUNK) * 40)
        cam.location = pos + Vector((0, 0, bob))
        cam.rotation_euler = (D(90 + pitch + amp * noise(t, 1) + jolt), D(amp * 0.4 * noise(t, 4)),
                              D(yaw + amp * noise(t, 7)))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        # POV hands (camera space: x right, y up, -z forward)
        L, R = OUT_L, OUT_R
        if T["a07"] + 1.2 <= t < E["a07"]:
            R = (0.05, -0.14, -0.45)                          # grabbing the bunny off the floor
        if T["a09"] <= t < E["a09"]:
            L, R = (-0.22, -0.05, -0.5), (0.22, -0.05, -0.5)  # palms on the glass
        if T["a11"] - 0.3 <= t < E["a11"] + 0.5:
            R = (0.3, -0.12, -0.62)                           # reaching for the conductor's arm
        if OPEN - 0.5 <= t < OPEN + 0.8:
            R = (0.16 + 0.3 * seg(t, OPEN, OPEN + 0.6), -0.08, -0.5)   # pulling the door open
        if t >= T["a12"] - 0.3:
            w = 0.03 * math.sin(t * 2.2)
            R = (0.08 + w, -0.22, -0.72)                      # reaching out over the gap
        bunny_on = t >= T["a07"] + 1.6
        if bunny_on and L == OUT_L:
            # Lena's bunny in my left hand: shown up in the picture right after I grab it, then held low
            L = (-0.2, -0.16, -0.45) if t < E["d03"] + 0.6 else (-0.26, -0.42, -0.42)
        arms.set(f, "L", L)
        arms.set(f, "R", R)
        C.show([pbunny], f, bunny_on)
        if bunny_on:
            pbunny.location = Vector(L) + Vector((0.0, 0.08, 0.0))
            pbunny.keyframe_insert("location", frame=f)


# ============================================================ build
door, lever = build_vestibule()
build_car8()
bistro_door = build_bistro()
moving = build_outside()
CAR8 = empty("Car8")
for o in ALL8:
    if o.parent is None:
        parent_keep(o, CAR8)
L8 = []
for y in (-2.0, -5.0, -8.0, -11.0, -14.0, -17.0):
    bpy.ops.object.light_add(type="AREA", location=(0, y, 2.2))
    l = C.no_cam(bpy.context.object)
    l.data.energy, l.data.size = 32, 1.2
    parent_keep(l, CAR8)
    L8.append(l)
for y, e in ((1.4, 28), (6.0, 32), (9.5, 32), (13.0, 28)):
    bpy.ops.object.light_add(type="AREA", location=(0, y, 2.2))
    l = C.no_cam(bpy.context.object)
    l.data.energy, l.data.size = e, 1.2
bpy.ops.object.light_add(type="AREA", location=(0, 0.3, 1.0))
spill = C.no_cam(bpy.context.object)
spill.data.energy, spill.data.size = 35, 1.0
spill.rotation_euler = (D(-60), 0, 0)
C.setup_render(sc, samples=6, res=(960, 540), sky=(0.02, 0.025, 0.05), sky_strength=1.0)
sc.render.fps = FPS
sc.view_settings.exposure = -0.55          # the user: «نورش خیلی زیاد نباشه چند درجه کمتر کن»
sc.frame_start, sc.frame_end = 1, NF
sc.frame_step = 2

anim_people(door, lever)
anim_camera()
for f in FRAMES:
    t = (f - 1) / FPS
    CAR8.location = (0, -gap(t), 0)
    CAR8.keyframe_insert("location", frame=f)
    BALLAST_MAP.inputs["Location"].default_value = (0, -27.0 * t * 0.08, 0)
    BALLAST_MAP.inputs["Location"].keyframe_insert("default_value", frame=f)
    for o, off, Ln, spd in moving:
        o.location.y = 30.0 - ((spd * t + off) % Ln)
        o.keyframe_insert("location", index=1, frame=f)
    k = 1.0
    if t >= CLUNK:
        d = t - CLUNK
        k = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(d * 37)) * math.exp(-d * 2.5)
        if d > 1.5:
            k = 0.3 + 0.05 * math.sin(d * 13)
    for l in L8:
        l.data.energy = 32 * k
        l.data.keyframe_insert("energy", frame=f)
    s8 = M["strip8"].node_tree.nodes["Emission"].inputs["Strength"]
    s8.default_value = 2.5 * k
    s8.keyframe_insert("default_value", frame=f)
    o = seg(t, E["m02"] + 8.5, E["m02"] + 9.3) - seg(t, T["s01"] - 6, T["s01"] - 5) + \
        seg(t, E["m04"] + 3.5, E["m04"] + 4.3) - seg(t, E["m04"] + 7.0, E["m04"] + 8.0)
    bistro_door.location = (lerp(0, 0.88, max(0.0, min(1.0, o))), bistro_door.location.y, 0)
    bistro_door.keyframe_insert("location", frame=f)
# the display switches to the announcement just before p01 (blinking)
alert = bpy.data.images.load(os.path.join(TX8, "display_alert.png"))
nt = M["display"].node_tree
ti = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
ti2 = nt.nodes.new("ShaderNodeTexImage")
ti2.image = alert
mix = nt.nodes.new("ShaderNodeMix")
mix.data_type = "RGBA"
nt.links.new(ti.outputs["Color"], mix.inputs[6])
nt.links.new(ti2.outputs["Color"], mix.inputs[7])
for n in nt.nodes:
    if n.type in ("BSDF_TOON", "EMISSION"):
        nt.links.new(mix.outputs[2], n.inputs["Color"])
TPA = T["p01"] - 2.0
for f in FRAMES:
    t = (f - 1) / FPS
    v = 0.0 if t < TPA else (1.0 if t > TPA + 15 or (t * 2.0) % 1.0 < 0.7 else 0.0)
    mix.inputs[0].default_value = v
    mix.inputs[0].keyframe_insert("default_value", frame=f)

if "--save" in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "dance_long.blend"))
if "--saveas" in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, sys.argv[sys.argv.index("--saveas") + 1]))
if "--still" in sys.argv:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for fr in sys.argv[sys.argv.index("--still") + 1].split(","):
        sc.frame_set(int(fr))
        sc.render.filepath = os.path.join(HERE, "test", f"still_{int(fr):04d}.png")
        bpy.ops.render.render(write_still=True)
