"""«تب رقص» — realistic POV film on a German night train (the permanent cast: من = POV arms, مامان, لنا).
Wagen 8 (Y -18.4 .. -0.5) is joined by a short gangway to the vestibule of Wagen 7 (Y 0 .. 2.8), which has the glass
sliding door at Y = 0 and the red uncoupling box on its +X wall. At T_CLUNK everything of Wagen 8 (and the people in it)
starts to drift back (-Y) over the night tracks.
    ../cast/bpy.sh scene.py --still 100,700           -> test/f_####.png
    ../cast/bpy.sh scene.py --render [--range A B]    -> frames/f_####.png (odd frames only; skips existing)
No flags, emblems, logos or place names; German signs (tex.py); no hijab.
"""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
import cast                      # noqa: E402
import props as P                # noqa: E402
from lines import (LINES, END, FPS, speaking, T, E, T_PA, T_UP, T_RUN, T_DOOR, T_LEVER, T_CLUNK,  # noqa: E402
                   T_OPEN)

args = sys.argv
random.seed(8)
sc = bpy.context.scene
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
TEX = os.path.join(HERE, "tex")
NF = int(END * FPS) + 1
FAST = "--fast" in args


def D(a):
    return math.radians(a)


def lerp(a, b, u):
    return a + (b - a) * u


def seg(t, a, b):
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def gap(t):
    """How far Wagen 8 has drifted back (m)."""
    d = t - T_CLUNK
    return 0.0 if d <= 0 else 0.06 * d + 0.0012 * d * d


# ==================================================================== materials
M_ = {}


def m(key):
    if key in M_:
        return M_[key]
    mk = {
        "wall": lambda: P.grime(P.mat("Wall panel", (0.86, 0.86, 0.84), 0.45), 3.0, 0.9, 0.1, 0.01),
        "wall_low": lambda: P.grime(P.mat("Wall low", (0.42, 0.45, 0.5), 0.5), 3.0, 0.85, 0.1, 0.01),
        "ceiling": lambda: P.mat("Ceiling", (0.93, 0.93, 0.91), 0.5),
        "floor": lambda: P.grime(P.mat("Floor", (0.2, 0.21, 0.23), 0.7), 6.0, 0.75, 0.1, 0.05),
        "seat": lambda: P.grime(P.mat("Seat fabric", (0.14, 0.2, 0.34), 0.95), 60.0, 0.75, 0.05, 0.2),
        "seat_shell": lambda: P.mat("Seat shell", (0.32, 0.33, 0.35), 0.45),
        "head_cover": lambda: P.mat("Headrest cover", (0.88, 0.88, 0.86), 0.9),
        "table": lambda: P.grime(P.mat("Table", (0.62, 0.6, 0.56), 0.35), 8.0, 0.85, 0.1, 0.0),
        "metal": lambda: P.mat("Steel", (0.62, 0.63, 0.65), 0.3, 1.0),
        "dark_metal": lambda: P.mat("Dark metal", (0.15, 0.15, 0.16), 0.4, 0.6),
        "win": lambda: P.mat("Night window", (0.01, 0.012, 0.02), 0.04),
        "glass": lambda: P.glass("Door glass", (0.92, 0.95, 0.95), 0.03),
        "strip": lambda: P.emit("Light strip", (1.0, 0.95, 0.86), 9.0),
        "strip8": lambda: P.emit("Light strip 8", (1.0, 0.95, 0.86), 9.0),
        "rubber": lambda: P.grime(P.mat("Bellows", (0.08, 0.08, 0.09), 0.8), 10.0, 0.8, 0.1, 0.2),
        "paint": lambda: P.grime(P.mat("Car paint", (0.85, 0.86, 0.87), 0.35, 0.1), 2.0, 0.8, 0.1, 0.02),
        "stripe": lambda: P.mat("Car stripe", (0.55, 0.06, 0.08), 0.35, 0.1),
        "red": lambda: P.mat("Handle red", (0.7, 0.05, 0.04), 0.35),
        "bread": lambda: P.grime(P.mat("Bread roll", (0.72, 0.48, 0.24), 0.6), 30.0, 0.7, 0.1, 0.3),
        "crumb": lambda: P.mat("Crumb", (0.92, 0.85, 0.7), 0.9),
        "cup": lambda: P.mat("Paper cup", (0.95, 0.95, 0.93), 0.6),
        "bag_brown": lambda: P.mat("Bag", (0.55, 0.42, 0.28), 0.9),
        "ballast": lambda: ballast(),
        "rail": lambda: P.mat("Rail", (0.55, 0.55, 0.56), 0.25, 1.0),
        "sky": lambda: P.emit("Far lights", (1.0, 0.8, 0.5), 25.0),
        "lamp": lambda: P.emit("Track lamp", (1.0, 0.85, 0.6), 60.0),
        "pole": lambda: P.mat("Pole", (0.2, 0.2, 0.2), 0.6, 0.5),
        "trees": lambda: P.mat("Tree line", (0.01, 0.015, 0.012), 0.9),
        "blood": lambda: P.mat("Blood smear", (0.35, 0.02, 0.02), 0.3),
        "display": lambda: P.image("Display", os.path.join(TEX, "display.png"), 3.0, 0.3),
        "display7": lambda: P.image("Display 7", os.path.join(TEX, "display7.png"), 3.0, 0.3),
        "lever": lambda: P.image("Lever box", os.path.join(TEX, "lever.png"), 0.0, 0.4),
        "notbremse": lambda: P.image("Notbremse", os.path.join(TEX, "notbremse.png"), 0.0, 0.4),
        "sticker": lambda: P.image("Sticker", os.path.join(TEX, "door_sticker.png"), 0.0, 0.5),
        "plate8": lambda: P.image("Plate 8", os.path.join(TEX, "wagen_plate.png"), 0.0, 0.5),
        "plate7": lambda: P.image("Plate 7", os.path.join(TEX, "wagen7_plate.png"), 0.0, 0.5),
        "ausgang": lambda: P.image("Ausgang", os.path.join(TEX, "ausgang.png"), 2.0, 0.5),
        "bag": lambda: P.image("Bistro bag", os.path.join(TEX, "bag.png"), 0.0, 0.9),
        "hammer": lambda: P.image("Hammer sign", os.path.join(TEX, "hammer.png"), 0.0, 0.5),
    }
    M_[key] = mk[key]()
    return M_[key]


def ballast():
    """Track bed seen from a train at speed: grey stones smeared into streaks along Y (moves with the mapping)."""
    mt = bpy.data.materials.new("Ballast")
    nt = mt.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (6.0, 0.08, 6.0)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 4.0
    nz.inputs["Detail"].default_value = 8.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.015, 0.015, 0.016, 1)
    ramp.color_ramp.elements[1].color = (0.3, 0.28, 0.26, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.95
    mt["mapping"] = mp.name
    return mt


ALL8 = []      # everything that belongs to Wagen 8 (parented to CAR8 at the end)


def B(loc, size, key, name="box", rot=(0, 0, 0), car8=False, bevel=0.0):
    o = P.box(loc, size, m(key) if isinstance(key, str) else key, name, rot, bevel)
    if car8:
        ALL8.append(o)
    return o


def sign(loc, size, key, facing, car8=False, name="sign"):
    """A flat sign. facing: '+y' '-y' '+x' '-x' = the direction its front looks."""
    rot = {"-y": (D(90), 0, 0), "+y": (D(90), 0, D(180)), "+x": (D(90), 0, D(90)), "-x": (D(90), 0, D(-90))}[facing]
    o = P.plane(loc, size, m(key), rot, name)
    if car8:
        ALL8.append(o)
    return o


# ==================================================================== the cars
W2, H_ = 1.4, 2.3          # half width, ceiling height


def side_walls(y0, y1, car8, windows=True, x_sides=(-1, 1)):
    """Walls along a car from y0 to y1 with a window band (0.82 .. 1.78 m) and the outer paint."""
    L = y1 - y0
    for sx in x_sides:
        x = sx * (W2 + 0.03)
        B((x, (y0 + y1) / 2, 0.41), (0.06, L, 0.82), "wall_low", "Wall low", car8=car8)
        B((x, (y0 + y1) / 2, 2.04), (0.06, L, 0.52), "wall", "Wall top", car8=car8)
        B((sx * (W2 + 0.09), (y0 + y1) / 2, 1.15), (0.04, L, 2.6), "paint", "Car side", car8=car8)
        if not windows:
            B((x, (y0 + y1) / 2, 1.3), (0.06, L, 0.96), "wall", "Wall mid", car8=car8)
            continue
        # piers + glass
        y = y0
        while y < y1 - 0.01:
            pier = min(0.32, y1 - y)
            B((x, y + pier / 2, 1.3), (0.07, pier, 0.96), "wall", "Pier", car8=car8)
            y += pier
            wl = min(1.5, y1 - y)
            if wl > 0.05:
                B((sx * (W2 + 0.06), y + wl / 2, 1.3), (0.012, wl, 0.96), "win", "Window", car8=car8)
                B((x - sx * 0.02, y + wl / 2, 0.835), (0.12, wl, 0.03), "seat_shell", "Sill", car8=car8)
            y += wl
        # luggage rack
        B((sx * 1.12, (y0 + y1) / 2, 1.98), (0.5, L, 0.02), "metal", "Rack", car8=car8)
        B((sx * 0.87, (y0 + y1) / 2, 2.0), (0.025, L, 0.05), "metal", "Rack lip", car8=car8)


def seat(x, y, facing, car8=True, num=None):
    """One seat; facing +1 = the passenger looks +Y."""
    s = facing
    B((x, y, 0.42), (0.46, 0.5, 0.11), "seat", "Seat cushion", car8=car8, bevel=0.03)
    B((x, y, 0.2), (0.4, 0.42, 0.36), "seat_shell", "Seat base", car8=car8)
    back = B((x, y - s * 0.26, 0.82), (0.46, 0.1, 0.72), "seat", "Seat back", rot=(D(-8 * s), 0, 0), car8=car8,
             bevel=0.03)
    B((x, y - s * 0.31, 0.8), (0.46, 0.04, 0.74), "seat_shell", "Seat shell", rot=(D(-8 * s), 0, 0), car8=car8)
    B((x, y - s * 0.2, 1.13), (0.36, 0.06, 0.16), "head_cover", "Headrest", rot=(D(-8 * s), 0, 0), car8=car8)
    return back


def build_car8():
    y0, y1 = -18.4, -0.5
    B((0, (y0 + y1) / 2, -0.04), (2 * W2, y1 - y0, 0.08), "floor", "Floor 8", car8=True)
    B((0, (y0 + y1) / 2, H_ + 0.04), (2 * W2, y1 - y0, 0.08), "ceiling", "Ceiling 8", car8=True)
    side_walls(y0, y1, True)
    # light strips + ceiling coves
    for sx in (-1, 1):
        B((sx * 0.55, (y0 + y1) / 2, H_ - 0.02), (0.08, y1 - y0 - 0.4, 0.02), "strip8", "Strip", car8=True)
        B((sx * 0.95, (y0 + y1) / 2, H_ - 0.08), (0.7, y1 - y0, 0.05), "ceiling", "Cove", car8=True)
    # end walls with a door opening (0.9 wide, 2.0 high) — near end (gangway) and far end
    for ye, nm in ((y1, "near"), (y0, "far")):
        for sx in (-1, 1):
            B((sx * 0.925, ye, H_ / 2), (0.95, 0.08, H_), "wall", "End wall " + nm, car8=True)
        B((0, ye, 2.15), (0.9, 0.08, 0.3), "wall", "End lintel " + nm, car8=True)
    # outer end faces (seen across the gap)
    for sx in (-1, 1):
        B((sx * 0.98, y1 + 0.05, 1.15), (1.06, 0.04, 2.6), "paint", "End face", car8=True)
        B((sx * 0.98, y1 + 0.07, 0.9), (1.06, 0.02, 0.12), "stripe", "Stripe", car8=True)
    B((0, y1 + 0.05, 2.33), (0.9, 0.04, 0.26), "paint", "End face top", car8=True)
    B((0, y1 + 0.05, -0.55), (2 * W2 + 0.2, 0.04, 1.1), "dark_metal", "End skirt", car8=True)
    # far end door (closed glass) + display above
    B((0, y0 + 0.02, 1.0), (0.88, 0.03, 1.98), "glass", "Far door", car8=True)
    sign((0, y0 + 0.06, 2.12), (0.75, 0.12), "display", "+y", True, "Display far")
    # ceiling-hung display mid-car (two-sided)
    for fac, dy in (("+y", 0.01), ("-y", -0.01)):
        sign((0, -9.0 + dy, 2.06), (0.9, 0.14), "display", fac, True, "Display mid")
    B((0, -9.0, 2.06), (0.92, 0.015, 0.16), "dark_metal", "Display box", car8=True)
    # seats: 2+2, aisle |x| < 0.33; our table bay at Y -5.55 / -6.75 on both sides
    rows_fwd = [-1.55, -2.47, -3.39, -4.31] + [-7.75 - 0.92 * i for i in range(12)]
    for y in rows_fwd:
        if y < y0 + 0.5:
            continue
        for x in (-1.1, -0.6, 0.6, 1.1):
            seat(x, y, +1)
    for x in (-1.1, -0.6, 0.6, 1.1):
        seat(x, -5.5, -1)          # facing back (the camera sits at x 0.6)
        seat(x, -6.75, +1)         # facing forward (Mom 0.6, Lena 1.1)
    for sx in (-1, 1):
        B((sx * 0.86, -6.12, 0.74), (0.95, 0.62, 0.035), "table", "Table", car8=True, bevel=0.01)
        B((sx * 1.3, -6.12, 0.37), (0.06, 0.12, 0.74), "seat_shell", "Table leg", car8=True)
    # on our table: the bistro bag, the bitten bread roll, a paper cup, a phone
    B((0.42, -6.3, 0.857), (0.15, 0.08, 0.2), "bag_brown", "Bag", car8=True)
    sign((0.42, -6.259, 0.857), (0.15, 0.2), "bag", "+y", True, "Bag print")
    roll = P.sphere((0.8, -5.98, 0.79), 0.06, m("bread"), "Bread roll", (1.35, 0.9, 0.62))
    roll.rotation_euler = (0, 0, D(25))
    cut = P.sphere((0.73, -5.93, 0.8), 0.04, m("crumb"), "Bite cutter")
    bo = roll.modifiers.new("bite", "BOOLEAN")
    bo.object = cut
    bo.operation = "DIFFERENCE"
    cut.hide_render = True
    cut.display_type = "WIRE"
    ALL8.append(roll)
    ALL8.append(cut)
    for i in range(5):
        ALL8.append(P.sphere((0.74 + 0.03 * math.cos(i * 1.3), -5.9 + 0.025 * math.sin(i * 2.1), 0.759), 0.006,
                             m("crumb"), "Crumb"))
    ALL8.append(P.cyl((1.15, -5.95, 0.757), (1.15, -5.95, 0.86), 0.035, m("cup"), "Cup"))
    B((0.95, -5.82, 0.762), (0.07, 0.15, 0.008), "dark_metal", "Phone", car8=True)
    # emergency brake handle + sign, hammer, near the gangway end
    B((-1.36, -1.0, 1.9), (0.04, 0.22, 0.06), "red", "Notbremse handle", car8=True)
    sign((-1.365, -1.0, 2.05), (0.28, 0.14), "notbremse", "+x", True)
    sign((1.365, -1.0, 1.55), (0.18, 0.18), "hammer", "-x", True)
    B((1.35, -1.0, 1.42), (0.03, 0.04, 0.14), "red", "Hammer", car8=True)
    sign((0.9, -0.55, 1.6), (0.24, 0.24), "plate8", "+y", True, "Wagen 8 plate")
    sign((0, -0.56, 2.12), (0.75, 0.12), "display", "+y", True, "Display near")
    # blood: on the floor where the dancer bit her, and a smear on the seat
    B((-0.15, -9.6, 0.003), (0.35, 0.22, 0.002), "blood", "Blood", car8=True)
    # gangway floor plate (belongs to Wagen 8) + bellows half
    B((0, -0.26, -0.03), (1.0, 0.5, 0.06), "dark_metal", "Bridge plate", car8=True)
    for i in range(4):
        y = -0.47 + i * 0.065
        for sx in (-1, 1):
            B((sx * 0.62, y, 1.05), (0.12, 0.05, 2.25), "rubber", "Bellows side", car8=True)
        B((0, y, 2.2), (1.36, 0.05, 0.12), "rubber", "Bellows top", car8=True)
    # coupler half under the floor
    ALL8.append(P.cyl((0, -0.6, -0.55), (0, -0.25, -0.55), 0.09, m("dark_metal"), "Coupler 8"))
    B((0, -0.2, -0.55), (0.26, 0.1, 0.26), "dark_metal", "Coupler head 8", car8=True)


def build_vestibule7():
    y0, y1 = 0.0, 2.8
    B((0, (y0 + y1) / 2, -0.04), (2 * W2, y1 - y0, 0.08), "floor", "Floor 7")
    B((0, (y0 + y1) / 2, H_ + 0.04), (2 * W2, y1 - y0, 0.08), "ceiling", "Ceiling 7")
    B((0, 1.4, H_ - 0.02), (0.5, 1.6, 0.02), "strip", "Strip 7")
    # side walls: an outer door on each side (y 0.9 .. 1.8) with a window
    for sx in (-1, 1):
        x = sx * (W2 + 0.03)
        B((x, 0.45, H_ / 2), (0.06, 0.9, H_), "wall", "Vest wall")
        B((x, 2.3, H_ / 2), (0.06, 1.0, H_), "wall", "Vest wall")
        B((x, 1.35, 0.5), (0.05, 0.9, 1.0), "paint", "Outer door")
        B((x, 1.35, 1.95), (0.05, 0.9, 0.7), "paint", "Outer door")
        B((sx * (W2 + 0.05), 1.35, 1.3), (0.012, 0.6, 0.6), "win", "Door window")
        for dy in (-0.33, 0.33):
            B((x, 1.35 + dy, 1.3), (0.05, 0.24, 0.6), "paint", "Outer door")
        B((x - sx * 0.04, 1.65, 1.1), (0.03, 0.04, 0.3), "dark_metal", "Grab")
        sign((x - sx * 0.035, 1.35, 2.15), (0.4, 0.12), "ausgang", "-x" if sx > 0 else "+x", False, "Ausgang")
    # front wall to the Wagen 7 seats, with a closed glass door and a display
    for sx in (-1, 1):
        B((sx * 0.925, y1, H_ / 2), (0.95, 0.08, H_), "wall", "Front wall 7")
    B((0, y1, 2.15), (0.9, 0.08, 0.3), "wall", "Front lintel 7")
    B((0, y1 + 0.01, 1.0), (0.88, 0.03, 1.98), "glass", "Door to 7")
    B((0, y1 + 1.2, 1.0), (2.4, 0.05, 2.2), P.emit("Wagen 7 glow", (0.95, 0.9, 0.8), 1.2), "Wagen 7 beyond")
    sign((0, y1 - 0.05, 2.12), (0.75, 0.12), "display7", "-y", False, "Display 7")
    sign((-0.9, y1 - 0.05, 1.6), (0.24, 0.24), "plate7", "-y", False, "Wagen 7 plate")
    # the end wall at Y 0 with the sliding glass door (pocket at +X)
    for sx in (-1, 1):
        B((sx * 0.925, y0, H_ / 2), (0.95, 0.08, H_), "wall", "End wall 7")
    B((0, y0, 2.15), (0.9, 0.08, 0.3), "wall", "End lintel 7")
    for sx in (-1, 1):
        B((sx * 0.98, y0 - 0.05, 1.15), (1.06, 0.04, 2.6), "paint", "End face 7")
        B((sx * 0.98, y0 - 0.07, 0.9), (1.06, 0.02, 0.12), "stripe", "Stripe 7")
    B((0, y0 - 0.05, 2.33), (0.9, 0.04, 0.26), "paint", "End face 7 top")
    B((0, y0 - 0.05, -0.55), (2 * W2 + 0.2, 0.04, 1.1), "dark_metal", "End skirt 7")
    for i in range(3):
        y = -0.03 - i * 0.065
        for sx in (-1, 1):
            B((sx * 0.62, y, 1.05), (0.12, 0.05, 2.25), "rubber", "Bellows 7")
        B((0, y, 2.2), (1.36, 0.05, 0.12), "rubber", "Bellows 7 top")
    P.cyl((0, 0.1, -0.55), (0, -0.15, -0.55), 0.09, m("dark_metal"), "Coupler 7")
    door = P.empty("Door", (0, 0.06, 0))
    g = B((0, 0.06, 1.0), (0.9, 0.025, 1.96), "glass", "Door glass")
    fr_ = []
    for (lx, lz, sx_, sz_) in ((-0.43, 1.0, 0.04, 1.98), (0.43, 1.0, 0.04, 1.98), (0, 1.97, 0.9, 0.04),
                               (0, 0.03, 0.9, 0.06)):
        fr_.append(B((lx, 0.06, lz), (sx_, 0.035, sz_), "dark_metal", "Door frame"))
    hb = B((-0.36, 0.1, 1.05), (0.03, 0.03, 0.5), "metal", "Door handle")
    st = sign((0, 0.083, 0.92), (0.3, 0.12), "sticker", "+y", False, "Door sticker")
    for o in [g, hb, st] + fr_:
        P.parent_keep(o, door)
    # the red uncoupling box on the +X wall
    sign((W2 - 0.005, 0.42, 1.35), (0.34, 0.42), "lever", "-x", False, "Lever box")
    lever = P.empty("Lever pivot", (W2 - 0.06, 0.42, 1.28))
    lv = P.cyl((W2 - 0.06, 0.42, 1.28), (W2 - 0.16, 0.42, 1.43), 0.018, m("metal"), "Lever")
    knob = P.sphere((W2 - 0.16, 0.42, 1.43), 0.035, m("red"), "Lever knob")
    P.parent_keep(lv, lever)
    P.parent_keep(knob, lever)
    return door, lever


def build_outside():
    """Track bed, rails, poles with lamps passing, a dark tree line, far lights; the train runs along +Y."""
    gnd = P.plane((0, -20, -1.15), (40, 120), m("ballast"), name="Ballast")
    for x in (-0.72, 0.72):
        B((x, -20, -1.07), (0.07, 120, 0.15), "rail", "Rail")
    for sx in (-1, 1):
        P.box((sx * 14, -20, 2.0), (0.5, 120, 6.0), m("trees"), "Tree line")
    moving = []
    for i in range(8):
        sx = 1 if i % 2 else -1
        p = P.cyl((sx * 3.0, 0, -1.15), (sx * 3.0, 0, 4.2), 0.07, m("pole"), "Pole")
        lamp = P.sphere((sx * 3.0, 0, 4.2), 0.09, m("lamp"), "Lamp")
        P.parent_keep(lamp, p)
        moving.append((p, i * 9.0, 72.0, 28.0))
    for i in range(14):
        sx = 1 if i % 2 else -1
        l = P.sphere((sx * random.uniform(40, 90), 0, random.uniform(0.5, 6)), 0.25, m("sky"), "Far light")
        moving.append((l, random.uniform(0, 160), 160.0, 3.0))
    return gnd, moving


# ==================================================================== people
cast.CAST["conductor"] = dict(
    fa="مأمور قطار", role="Train conductor, 58, navy uniform jacket, grey hair (one film).",
    gender=1.0, age=0.8, height=0.58, weight=0.62, muscle=0.5, skin="old_caucasian_male", skin_tint=(0.96, 0.82, 0.72),
    hair="short04", hair_set=(0.55, 0.54, 0.52), brow="eyebrow006",
    clothes={"male_casualsuit01": (0.06, 0.08, 0.2), "shoes03": (0.06, 0.06, 0.06)})
cast.CAST["green"] = dict(
    fa="زن ژاکت سبز", role="Passenger, 35, green sweater, blonde bob.",
    gender=0.0, age=0.55, height=0.5, weight=0.5, muscle=0.4, skin="middleage_caucasian_female",
    skin_tint=(0.98, 0.84, 0.74), hair="bob02", hair_col=(0.55, 0.42, 0.25), brow="eyebrow010",
    clothes={"toigo_fisherman_sweater": (0.12, 0.42, 0.2), "toigo_wool_pants": (0.25, 0.25, 0.28),
             "toigo_flats": (0.2, 0.15, 0.12)})
cast.CAST["dancer"] = dict(
    fa="مرد رقصان", role="Passenger poisoned by the bread, 45, white shirt, bleeding hands.",
    gender=1.0, age=0.66, height=0.6, weight=0.55, muscle=0.5, skin="middleage_caucasian_male",
    skin_tint=(0.95, 0.8, 0.7), hair="elvs_short_side_do", hair_col=(0.32, 0.22, 0.14), brow="eyebrow004",
    clothes={"namuhekam_male_polo_shirt": (0.82, 0.82, 0.8), "cortu_cargo_pants": (0.22, 0.22, 0.2),
             "shoes03": (0.1, 0.08, 0.06)})
Q = "extra" if FAST else "hero"
mom = cast.spawn("mom", quality=Q)
lena = cast.spawn("lena", quality=Q, bite=("middle_02_r", (0, 0, 0), 0.5))
cond = cast.spawn("conductor", quality=Q)
green = cast.spawn("green", quality=Q, bite=("neck_01", (0.05, 0.02, 0), 0.5))
dancer = cast.spawn("dancer", quality=Q, zombie=0.22, seed=3)
d2 = cast.spawn_extra("passerby", 21, zombie=0.2)
d3 = cast.spawn_extra("passerby", 34, zombie=0.2)
pas = [cast.spawn_extra("passerby", i) for i in (5, 12, 17)]
povb = cast.spawn("me", quality=Q, name="PovArms")

# POV arms: only the arms (and sleeves) of «من» are rendered
ARM_GROUPS = [g for g in ("clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r",
                          "hand_l", "hand_r")]
for o in povb.objects:
    if o.type != "MESH":
        continue
    vg = o.vertex_groups
    names = [g.name for g in vg]
    keep = [n for n in names if any(n.startswith(p) for p in ("upperarm", "lowerarm", "hand", "thumb", "index", "middle",
                                                                 "ring", "pinky"))]
    if not keep:
        o.hide_render = True
        o.hide_viewport = True
        continue
    tgt = vg.new(name="pov_keep")
    idx = {vg[n].index for n in keep}
    up = {vg[n].index for n in names if n.startswith("upperarm")}
    for v in o.data.vertices:
        w = sum(g.weight for g in v.groups if g.group in idx)
        wu = sum(g.weight for g in v.groups if g.group in up)
        if w > 0.35 and not (wu > 0.5 and v.co.z > 1.3 and abs(v.co.x) < 0.24):
            tgt.add([v.index], 1.0, "REPLACE")
    mk = o.modifiers.new("pov", "MASK")
    mk.vertex_group = "pov_keep"

# ---- seat heights for the sit pose
SEAT_Z = 0.0


def dance(ch, f, t, pos, facing, phase0=0.0, k=1.0, **kw):
    """The ergot dance: wild jerky steps, flailing arms, head thrown about, a fixed grin."""
    ph = 2 * math.pi * 1.9 * t + phase0
    sw = math.sin(ph * 0.5)
    a1 = 120 + 45 * math.sin(ph * 1.3) * k
    a2 = 110 + 50 * math.sin(ph * 1.1 + 2.0) * k
    st = dict(walk=0.9 * k, phase=ph, arms="rest", arm_l=(a1, 40 + 35 * math.sin(ph * 2.1), 30, 0, 25),
              arm_r=(a2, 45 + 35 * math.sin(ph * 1.7 + 1), 30, 0, 25),
              look=(35 * math.sin(ph * 0.7) * k, 18 * math.sin(ph * 1.6) * k), lean=10 * k * math.sin(ph * 0.45),
              smile=1.0, worry=1.6, zombie=0.0, seed=ch.seed)
    st.update(kw)
    ch.animate(f, t, pos, facing + 30 * sw * k, **st)


def run_path(pts, t):
    """pts [(t, x, y)] -> (x, y, speed) with linear interpolation."""
    if t <= pts[0][0]:
        return pts[0][1], pts[0][2], 0.0
    for (ta, xa, ya), (tb, xb, yb) in zip(pts, pts[1:]):
        if ta <= t <= tb:
            u = (t - ta) / max(1e-6, tb - ta)
            sp = math.hypot(xb - xa, yb - ya) / max(1e-6, tb - ta)
            return lerp(xa, xb, u), lerp(ya, yb, u), sp
    return pts[-1][1], pts[-1][2], 0.0


def anim_people():
    ph = {"mom": 0.0, "lena": 0.0, "cond": 0.0, "green": 0.0}
    last = {}
    MOM_P = [(22.9, 0.6, -6.5), (23.6, 0.05, -6.0), (26.0, 0.0, -3.6), (28.6, 0.0, -1.4), (30.3, -0.18, -0.3)]
    LENA_P = [(23.1, 1.0, -6.5), (23.9, 0.12, -6.2), (26.2, 0.15, -4.2), (28.8, 0.12, -1.9), (30.5, 0.22, -0.24)]
    COND_P = [(18.4, 0.0, 2.2), (20.0, 0.0, -4.4), (21.9, 0.0, -4.4), (22.3, 0.0, -4.0), (24.2, 0.0, -0.6),
              (25.0, 0.65, 0.6), (49.2, 0.65, 0.6), (49.8, 0.95, 0.42), (52.6, 0.95, 0.42), (53.4, 0.75, 1.05)]
    GREEN_P = [(19.6, -0.6, -9.4), (20.2, -0.05, -9.0), (21.8, 0.0, -6.4), (23.6, 0.0, -1.0), (25.0, -0.7, 1.4)]
    for f in range(1, NF + 1):
        t = (f - 1) / FPS
        g = gap(t)
        # ---------------- Mom
        tk = speaking("mom", t)
        if t < 22.9:
            look = (-6, 0) if t < 2.5 else ((-40, 2) if 2.5 <= t < 9.0 else (0, 25) if 9.4 <= t < 14.6 else (18, -8))
            if 15.0 <= t < 17.6:
                look = (25, -6)                     # at Lena
            if 19.4 <= t < 22.0:
                look = (-25, 6)
            mom.animate(f, t, (0.6, -6.75, 0.0), 0, sit=1, arms="rest", arm_l=(28, 70, 62, 0, 0), arm_r=(28, 70, 62, 0, 0),
                        look=look,
                        worry=0.4 if t < 2.5 else 1.6, talking=tk)
        elif t < 30.3:
            x, y, sp = run_path(MOM_P, t)
            ph["mom"] += 2 * math.pi * 1.6 / FPS * min(1.0, sp / 1.5 + 0.2)
            up = seg(t, 22.9, 23.5)
            mom.animate(f, t, (x, y, 0), lerp(0, 0, up), sit=1 - up, walk=0.4 * up, run=0.6 * up, phase=ph["mom"],
                        arms="hold", look=(10, 0) if t > 25.5 else (-30, 0), worry=1.9, talking=tk)
        elif t < T_CLUNK + 0.2:
            # at the glass: hands on it, shouting through it
            bang = 30.3 <= t < 31.4
            mom.animate(f, t, (-0.18, -0.3, 0), 0, arms="bang" if bang else "reach", reach=95, lean=8,
                        look=(4, 8), worry=2.0, talking=tk, scream=0.4 if bang else 0.0)
        else:
            mom.animate(f, t, (-0.2, -0.16 - g, 0), 0, arms="reach", reach=70 + 10 * seg(t, 59, 61), lean=22,
                        look=((-25, -12) if 59.4 <= t < 62 else (0, 6)), worry=2.0, talking=tk)
        # ---------------- Lena
        tk = speaking("lena", t)
        if t < 23.1:
            look = (0, 0)
            if t < 4.2:
                look = (-35, 0)                     # at the dancer down the aisle
            if 15.2 <= t < 17.6:
                look = (-25, -10)
            if 19.4 <= t < 22.5:
                look = (-30, 6)
            lena.animate(f, t, (1.1, -6.75, 0.0), 0, sit=1, arms="rest", arm_l=(30, 75, 60), arm_r=(30, 75, 60), look=look, worry=1.2 if t > 15 else 0.9,
                         talking=tk)
        elif t < 30.5:
            x, y, sp = run_path(LENA_P, t)
            ph["lena"] += 2 * math.pi * 2.2 / FPS
            up = seg(t, 23.1, 23.7)
            lena.animate(f, t, (x, y, 0), 0, sit=1 - up, run=0.8 * up, phase=ph["lena"], arms="run", worry=2.0,
                         talking=tk)
        elif t < T_CLUNK + 0.2:
            tw = 47.6 <= t < 52.0                  # twitching
            j = 6 * math.sin(t * 31) if tw else 0
            lena.animate(f, t, (0.22, -0.24, 0), 0, arms="reach" if not 30.5 <= t < 31.2 else "bang", reach=118,
                         look=(4 + j, 18 + j), worry=2.0, talking=tk, lean=-4 + j * 0.5,
                         scream=0.3 if 42 <= t < 44.5 else 0.0)
        else:
            tw = t < 55
            j = 5 * math.sin(t * 29) if tw else 0
            lena.animate(f, t, (0.22, -0.12 - g, 0), 0, arms="reach", reach=100, look=(j, 22), lean=15,
                         worry=2.0, talking=tk, scream=0.5 if speaking("lena", t) else 0.0)
        # ---------------- conductor
        tk = speaking("conductor", t)
        x, y, sp = run_path(COND_P, t)
        if t < 18.4:
            cond.animate(f, t, (0, 2.6, 0), 180, look=(0, 0))      # out of sight behind the front door
            cond.hide(f, True)
        else:
            cond.hide(f, False)
            ph["cond"] += 2 * math.pi * 1.7 / FPS
            fac = 180 if t < 22.1 else 0 if t < 24.9 else 180
            if 49.2 <= t < 52.6:
                fac = -90                           # at the red box
            r = min(1.0, sp / 2.0)
            kw = dict(run=r, phase=ph["cond"], arms="run" if r > 0.4 else "rest")
            if 20.0 <= t < 21.9:
                kw.update(arms="rest", arm_r=(150, 20, 20, 0, 10), arm_l=(40, 30))   # waving everyone forward
            if 29.4 <= t < 30.3:
                kw.update(arm_r=(70, 15, 40))      # pulls the door shut
            if 49.8 <= t < 52.4:
                pull = seg(t, T_LEVER, T_LEVER + 0.35)
                kw.update(arm_r=(95 - 40 * pull, 20 + 30 * pull, 40), arm_l=(80, 30, 40))
            cond.animate(f, t, (x, y, 0), fac, look=(0, 0), worry=1.2, talking=tk, **kw)
        # ---------------- woman in green
        tk = speaking("green", t)
        x, y, sp = run_path(GREEN_P, t)
        if t < 19.6:
            bit = 6.3 <= t < 8.4
            green.animate(f, t, (-0.6, -9.4, 0), 0, sit=1, arms="hug" if bit else "rest",
                          look=(-30, 10) if bit else (-15, 0) if t > 4 else (10, 0),
                          worry=2.0 if t > 5.5 else 0.6, scream=0.8 if bit else 0.0, talking=tk)
        elif t < 25.0:
            ph["green"] += 2 * math.pi * 1.8 / FPS
            up = seg(t, 19.6, 20.2)
            green.animate(f, t, (x, y, 0), 0 if t < 24.4 else 160, sit=1 - up, run=0.8 * up, phase=ph["green"],
                          arms="run", worry=2.0, talking=tk, arm_l=(95, 80, 40))   # holds her bitten neck
        else:
            green.animate(f, t, (-0.7, 1.4, 0), 160, arms="hug", worry=2.0, talking=tk,
                          scream=0.4 if tk else 0.0, look=(0, -5 if t < 52 else -15))
        # ---------------- the dancers (Wagen 8; after the clunk they drift away with it)
        if t < 5.4:
            dance(dancer, f, t, (0.0, -12.4, 0), 180)
        elif t < 6.3:
            u = seg(t, 5.4, 6.3)
            dance(dancer, f, t, (lerp(0.0, -0.2, u), lerp(-12.4, -9.95, u), 0), 180 + 20 * u)
        elif t < 8.6:
            dancer.animate(f, t, (-0.25, -9.95, 0), 200, arms="hug", lean=35, look=(0, -30), smile=1, zombie=0.0,
                           worry=1.5)
        else:
            y = min(-1.45, -10.0 + 0.15 * (t - 8.6))
            dance(dancer, f, t, (0.0, y - g, 0), 180 + 180, phase0=1.0)
        for ch, y0, v, x0, p0 in ((d2, -16.8, 0.31, -0.1, 2.0), (d3, -17.9, 0.29, 0.15, 4.0)):
            y = min(-2.0 if ch is d2 else -2.6, y0 + v * max(0, t - 15))
            dance(ch, f, t, (x0, y - g, 0), 0, phase0=p0, k=0.85)
        for ch, (x, y) in zip(pas, ((-1.1, -12.42), (-0.6, -14.26), (1.1, -16.1))):
            ch.animate(f, t, (x, y - g, 0), 0, sit=1, arms="hug" if t > 7 else "rest",
                       look=(0, -10) if t > 7 else (0, 0), worry=2.0 if t > 6.5 else 0.3)
    for ch in [mom, lena, cond, green, dancer, d2, d3] + pas:
        ch.flush()


# ==================================================================== camera
CAM_KEYS = [  # (t, x, y, z, yaw, pitch)
    (0.0, 0.62, -5.45, 1.22, 186, -7), (1.6, 0.62, -5.45, 1.22, 186, -6),
    (2.3, 0.62, -5.45, 1.22, 175, -2), (4.6, 0.62, -5.45, 1.22, 175, -2),
    (5.0, 0.62, -5.45, 1.22, 186, -6), (6.0, 0.62, -5.45, 1.22, 186, -6),
    (6.4, 0.62, -5.45, 1.22, 175, -3), (8.8, 0.62, -5.45, 1.22, 175, -3),
    (9.6, 0.62, -5.45, 1.22, 178, 12), (13.4, 0.62, -5.45, 1.22, 178, 12),
    (14.0, 0.62, -5.45, 1.22, 184, -32), (15.0, 0.62, -5.45, 1.22, 184, -30),
    (15.5, 0.62, -5.45, 1.22, 181, -6), (17.4, 0.62, -5.45, 1.22, 181, -6),
    (17.9, 0.62, -5.45, 1.22, 188, -8), (19.3, 0.62, -5.45, 1.22, 188, -8),
    (20.1, 0.4, -5.5, 1.42, 30, 2), (21.8, 0.4, -5.5, 1.42, 30, 2),
    (22.6, 0.2, -5.5, 1.6, 0, 0), (24.0, 0.05, -3.9, 1.6, 0, -2),
    (24.6, 0.05, -3.5, 1.6, 168, -6), (25.6, 0.05, -2.9, 1.6, 168, -6),
    (26.2, 0.02, -2.4, 1.6, 0, -2), (27.6, 0.0, -0.4, 1.6, 0, 0), (28.2, 0.0, 0.6, 1.6, 0, 0),
    (28.9, 0.05, 0.9, 1.6, 180, -4), (29.3, 0.05, 0.85, 1.6, 180, -4),
    (29.6, 0.05, 0.85, 1.6, 238, -6), (29.95, 0.05, 0.85, 1.6, 238, -6),
    (30.3, 0.02, 0.6, 1.6, 180, -6), (36.6, 0.02, 0.5, 1.6, 181, -4),
    (37.1, 0.02, 0.5, 1.6, 240, -6), (39.2, 0.02, 0.5, 1.6, 240, -6),
    (39.7, 0.02, 0.45, 1.6, 180, -6), (41.9, 0.02, 0.45, 1.6, 180, -6),
    (42.3, 0.02, 0.4, 1.58, 197, -34), (44.6, 0.02, 0.4, 1.58, 197, -34),
    (45.0, 0.02, 0.45, 1.6, 181, -4), (47.7, 0.02, 0.45, 1.6, 181, -4),
    (48.1, 0.02, 0.45, 1.6, 195, -28), (49.3, 0.02, 0.45, 1.6, 195, -28),
    (49.8, 0.1, 0.55, 1.6, 248, -6), (51.6, 0.1, 0.55, 1.6, 248, -6),
    (52.2, 0.02, 0.35, 1.6, 180, -12), (53.2, 0.0, 0.12, 1.56, 180, -22),
    (55.1, 0.0, 0.08, 1.55, 181, -24), (55.6, 0.0, 0.08, 1.55, 180, -55), (56.6, 0.0, 0.08, 1.55, 180, -52),
    (57.1, 0.0, 0.2, 1.6, 318, -4), (58.6, 0.0, 0.2, 1.6, 318, -4),
    (59.2, 0.0, 0.08, 1.55, 179, -20), (62.2, 0.0, 0.08, 1.55, 179, -20),
    (62.6, 0.0, 0.08, 1.55, 190, -30), (63.8, 0.0, 0.08, 1.55, 190, -30),
    (64.2, 0.0, 0.08, 1.56, 178, -8), (65.5, 0.0, 0.08, 1.56, 178, -8),
    (65.9, 0.0, 0.08, 1.55, 179, -20), (68.4, 0.0, 0.08, 1.55, 179, -20),
    (68.8, 0.0, 0.08, 1.55, 190, -30), (END, 0.0, 0.06, 1.55, 186, -28),
]


def cam_state(t):
    ks = CAM_KEYS
    if t <= ks[0][0]:
        k = ks[0]
        return Vector(k[1:4]), k[4], k[5]
    for a, b in zip(ks, ks[1:]):
        if a[0] <= t <= b[0]:
            u = seg(t, a[0], b[0])
            ya, yb = a[4], b[4]
            if yb - ya > 180:
                ya += 360
            elif ya - yb > 180:
                yb += 360
            pos = Vector([lerp(a[i], b[i], u if i == 3 else (t - a[0]) / max(1e-6, b[0] - a[0])) for i in (1, 2, 3)])
            return pos, lerp(ya, yb, u), lerp(a[5], b[5], u)
    k = ks[-1]
    return Vector(k[1:4]), k[4], k[5]


def noise(t, s):
    return (math.sin(t * 1.7 + s) * 0.6 + math.sin(t * 3.1 + 2 * s) * 0.3 + math.sin(t * 7.3 + 3 * s) * 0.1)


cam = bpy.data.objects.new("POV", bpy.data.cameras.new("POV"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 18
cam.data.sensor_width = 36
cam.data.clip_start = 0.06


def anim_camera(door, lever):
    prev = None
    run_ph = 0.0
    for f in range(1, NF + 1):
        t = (f - 1) / FPS
        pos, yaw, pitch = cam_state(t)
        sp = 0.0 if prev is None else (pos - prev).length * FPS
        prev = pos.copy()
        moving = min(1.0, sp / 2.5)
        run_ph += 2 * math.pi * 1.6 / FPS * moving
        bob = 0.03 * moving * abs(math.sin(run_ph))
        amp = 0.5 + 2.2 * moving + (1.5 if t > T_CLUNK else 0.0)
        jolt = 0.0
        if T_CLUNK <= t < T_CLUNK + 0.6:
            jolt = 3.0 * math.exp(-(t - T_CLUNK) * 6) * math.sin((t - T_CLUNK) * 40)
        p = pos + Vector((0, 0, bob))
        cam.location = p
        cam.rotation_euler = (D(90 + pitch + amp * noise(t, 1.0) + jolt), D(amp * 0.5 * noise(t, 4.0)),
                              D(yaw + amp * noise(t, 7.0)))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        # POV arms: shown only when Arian opens the door and reaches out
        show = t >= 52.2
        fwd = Vector((-math.sin(D(yaw)), math.cos(D(yaw)), 0))
        base = p - fwd * 0.2 - Vector((0, 0, 1.52))
        st = dict(arms="rest", look=(0, 0))
        if t < 52.2:
            base = Vector((0, 6, -5))                       # parked out of sight
        if 52.2 <= t < 53.3:
            u = seg(t, 52.2, 52.6)
            st.update(arm_r=(lerp(10, 75, u), lerp(10, 55, u), 40, 0, 10), arm_l=(10, 15))
        elif t >= 53.3:
            u = seg(t, 53.3, 53.9)
            reach = lerp(44, 52, seg(t, 59, 61)) + 4 * math.sin(t * 2.1)
            st.update(arm_r=(lerp(75, reach, u), lerp(55, 10, u), 40, -10, lerp(5, -12, u)),
                      arm_l=(lerp(10, 60, seg(t, 56, 57)), 40, 40, 0, 0) if t < 62 else (55, 45, 40))
        povb.animate(f, t, tuple(base), yaw, **st)
        povb.hide(f, not show)
        # the glass door: open, shut at T_DOOR, pulled open again at T_OPEN
        u = seg(t, T_DOOR, T_DOOR + 0.55) - seg(t, T_OPEN, T_OPEN + 0.6)
        door.location = (lerp(0.86, 0.0, u), 0, 0)
        door.keyframe_insert("location", frame=f)
        lever.rotation_euler = (0, 0, 0)
        lever.rotation_euler = (D(0), D(0), D(0))
        pull = seg(t, T_LEVER, T_LEVER + 0.35)
        lever.rotation_euler = (0, D(70 * pull), 0)
        lever.keyframe_insert("rotation_euler", frame=f)
    povb.flush()


# ==================================================================== build
door, lever = build_vestibule7()
build_car8()
gnd, moving = build_outside()
CAR8 = P.empty("Car8")
for o in ALL8:
    if o.parent is None:
        P.parent_keep(o, CAR8)

# lights: ceiling area lights in Wagen 8 (they fail after the clunk), one in the vestibule
L8 = []
for y in (-2.0, -5.0, -8.0, -11.0, -14.0, -17.0):
    l = P.area_light((0, y, 2.2), (0, y, 0), 70, 1.2, (1.0, 0.92, 0.82), 0.4, "Car8 light")
    P.parent_keep(l, CAR8)
    L8.append(l)
P.area_light((0, 1.4, 2.2), (0, 1.4, 0), 55, 1.2, (1.0, 0.93, 0.85), 0.5, "Vestibule light")
P.area_light((0, 0.45, 2.0), (0, -0.4, 1.2), 45, 0.6, (1.0, 0.93, 0.85), None, "Door fill")
# light spilling out of the open door onto the track bed and the gap
spill = P.area_light((0, 0.3, 1.0), (0, -1.2, -1.15), 260, 1.0, (1.0, 0.9, 0.75), None, "Gap spill")
spill8 = P.area_light((0, -0.7, 1.2), (0, 0.2, -1.15), 120, 0.8, (1.0, 0.9, 0.75), None, "Gap spill 8")
P.parent_keep(spill8, CAR8)
world = bpy.data.worlds.new("Night")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.012, 0.016, 0.03, 1)
bg.inputs["Strength"].default_value = 0.6
moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
sc.collection.objects.link(moon)
moon.data.energy = 0.35
moon.data.color = (0.6, 0.7, 1.0)
moon.rotation_euler = (D(55), D(10), D(30))

anim_people()
anim_camera(door, lever)
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    CAR8.location = (0, -gap(t), 0)
    CAR8.keyframe_insert("location", frame=f)
    # train speed: track bed + poles stream back
    v = 27.0
    mp = m("ballast").node_tree.nodes[m("ballast")["mapping"]]
    mp.inputs["Location"].default_value = (0, -v * t * 0.08, 0)
    mp.inputs["Location"].keyframe_insert("default_value", frame=f)
    for o, off, L, spd in moving:
        y = 30.0 - ((spd * t + off) % L)
        o.location.y = y
        o.keyframe_insert("location", index=1, frame=f)
    # Wagen 8 lights flicker and drop to emergency level after the clunk
    k = 1.0
    if t >= T_CLUNK:
        d = t - T_CLUNK
        k = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(d * 37)) * math.exp(-d * 2.5)
        if d > 1.5:
            k = 0.3 + 0.05 * math.sin(d * 13)
    for l in L8:
        l.data.energy = 70 * k
        l.data.keyframe_insert("energy", frame=f)
    s8 = m("strip8").node_tree.nodes["Emission"].inputs["Strength"]
    s8.default_value = 9.0 * k
    s8.keyframe_insert("default_value", frame=f)
# the display switches to the announcement at T_PA (swap image on both display materials)
alert = bpy.data.images.load(os.path.join(TEX, "display_alert.png"))
nt = m("display").node_tree
ti = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
ti2 = nt.nodes.new("ShaderNodeTexImage")
ti2.image = alert
mix = nt.nodes.new("ShaderNodeMix")
mix.data_type = "RGBA"
nt.links.new(ti.outputs["Color"], mix.inputs[6])
nt.links.new(ti2.outputs["Color"], mix.inputs[7])
pb = nt.nodes["Principled BSDF"]
nt.links.new(mix.outputs[2], pb.inputs["Base Color"])
nt.links.new(mix.outputs[2], pb.inputs["Emission Color"])
for fr_, v in ((1, 0.0), (int(T_PA * FPS), 0.0), (int(T_PA * FPS) + 1, 1.0), (NF, 1.0)):
    blink = v
    mix.inputs[0].default_value = v
    mix.inputs[0].keyframe_insert("default_value", frame=fr_)
for f_ in range(int(T_PA * FPS) + 1, int(22 * FPS)):       # the alert blinks
    t = (f_ - 1) / FPS
    mix.inputs[0].default_value = 1.0 if (t * 2.0) % 1.0 < 0.7 else 0.0
    mix.inputs[0].keyframe_insert("default_value", frame=f_)

# ==================================================================== render
sc.render.engine = "CYCLES"
sc.cycles.samples = 6 if FAST else 14
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 3
sc.cycles.transparent_max_bounces = 12
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
sc.cycles.blur_glossy = 1.0
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, NF
sc.frame_step = 2
sc.render.use_persistent_data = True
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.image_settings.file_format = "PNG"

if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "dance_train.blend"))
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(x) for x in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"f_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--render" in args:
    a, b = 1, NF
    if "--range" in args:
        i = args.index("--range")
        a, b = int(args[i + 1]), int(args[i + 2])
    os.makedirs(os.path.join(HERE, "frames"), exist_ok=True)
    sc.frame_start, sc.frame_end = a + (1 - a % 2), b
    sc.render.filepath = os.path.join(HERE, "frames", "f_")
    sc.render.use_overwrite = False
    sc.render.use_placeholder = True
    bpy.ops.render.render(animation=True)
