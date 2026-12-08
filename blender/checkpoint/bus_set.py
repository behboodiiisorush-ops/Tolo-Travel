"""The VIP night coach + the road outside, for the full film (film.py). Same coach as scene.py (the user's photo),
plus: a front door and a middle door (right side) that open, a driver's seat and wheel, a rear window, a big tree
by the road, the police car. Everything outside hangs on the empty "Outside" so the world can slide past the bus.
"""
import math, random
import bpy
from mathutils import Vector
import props as P

BW, BH, BL = 2.5, 2.2, 13.5
AISLE_X = -0.28
ROWS = [1.5 + i * 1.1 for i in range(10)]
JACKET = ((0.62, ROWS[9], 1.5), (0.46, 0.07, 0.56))          # (centre, size) of the wet jacket
SLEEVE = ((0.41, ROWS[9] + 0.03, 1.4), (0.1, 0.08, 0.5))
LEFT_X, R1_X, R2_X = -0.92, 0.36, 0.92
SEAT_TOP = 1.12
FRONT_DOOR = (0.15, 1.15)            # y range of the front door (right wall)
MID_ROW = 7                          # the middle door replaces the right pair of seats in this row
MID_DOOR = (ROWS[MID_ROW] - 0.5, ROWS[MID_ROW] + 0.5)
CAR = Vector((0.9, -7.0, -0.55))
TREE = Vector((5.4, -4.6, -0.6))
LINE_X = 4.4                         # where the passengers stand in a line by the tree (facing the road)
R = random.Random(8)
M_ = {}
OUT = []


def box(loc, size, m, name="Set", bevel=0.0):
    return P.box(loc, size, M_[m] if isinstance(m, str) else m, name, bevel=bevel)


def _in(y, rng, pad=0.0):
    return rng[0] - pad <= y <= rng[1] + pad


def build():
    M_.update(
        carpet=P.mat("Carpet", (0.16, 0.19, 0.22), 0.9), wood=P.mat("Wood floor", (0.4, 0.24, 0.14), 0.5),
        wall=P.mat("Side wall", (0.78, 0.74, 0.68), 0.7), ceil=P.mat("Ceiling", (0.8, 0.68, 0.6), 0.8),
        bin=P.mat("Overhead bin", (0.82, 0.78, 0.72), 0.5), rail=P.mat("Bin rail", (0.6, 0.6, 0.62), 0.3, metal=0.6),
        leather=P.mat("Leather", (0.05, 0.05, 0.06), 0.45), pipe=P.mat("Piping", (0.5, 0.05, 0.22), 0.5),
        plastic=P.mat("Seat shell", (0.1, 0.1, 0.11), 0.5), curtain=P.mat("Curtain", (0.5, 0.06, 0.16), 0.9),
        tie=P.mat("Curtain tie", (0.75, 0.7, 0.6), 0.6), hatch=P.mat("Hatch", (0.25, 0.26, 0.28), 0.4),
        road=P.mat("Road", (0.06, 0.06, 0.08), 0.9), hills=P.mat("Hills", (0.06, 0.07, 0.14), 0.9),
        hills2=P.mat("Far hills", (0.1, 0.11, 0.22), 0.9), grass=P.mat("Verge", (0.05, 0.09, 0.07), 0.9),
        car=P.mat("Car", (0.85, 0.86, 0.9), 0.4), carw=P.mat("Car window", (0.05, 0.05, 0.08), 0.2),
        dash=P.mat("Dashboard", (0.1, 0.1, 0.12), 0.6), door=P.mat("Door glass", (0.08, 0.1, 0.14), 0.15),
        bark=P.mat("Bark", (0.16, 0.11, 0.08), 0.9), leaf=P.mat("Leaves", (0.04, 0.09, 0.06), 0.9),
        jacket=P.mat("Wet jacket", (0.55, 0.06, 0.09), 0.12),
    )
    screen = P.emit("Seat screen", (0.25, 0.4, 0.6), 0.9)
    box((0, BL / 2, -0.05), (BW, BL, 0.1), "wood", "Bus floor")
    box((AISLE_X, BL / 2, 0.003), (0.62, BL, 0.01), "carpet", "Aisle carpet")
    box((0, BL / 2, BH + 0.05), (BW, BL, 0.1), "ceil", "Bus ceiling")
    box((0, 3.0, BH - 0.02), (0.7, 0.9, 0.05), "hatch", "Roof hatch", bevel=0.02)
    for s in (-1, 1):
        x = s * (BW / 2 + 0.04)
        # low wall in pieces: the right side leaves gaps for the two doors
        cuts = [FRONT_DOOR, MID_DOOR] if s > 0 else []
        ys = [0.0] + [v for c in cuts for v in c] + [BL]
        for a, b in zip(ys[::2], ys[1::2]):
            box((x, (a + b) / 2, 0.42), (0.08, b - a, 0.84), "wall", "Side wall low")
        box((x, BL / 2, 1.98), (0.08, BL, 0.44), "wall", "Side wall high")
        for k in range(8):
            y = 0.7 + k * 1.7
            if s > 0 and (_in(y, FRONT_DOOR, 0.1) or _in(y, MID_DOOR, 0.1)):
                continue
            box((x, y, 1.3), (0.09, 0.16, 0.92), "wall", "Window pillar")
            box((s * (BW / 2 - 0.03), y, 1.62), (0.05, 0.34, 0.3), "curtain", "Curtain top", bevel=0.02)
            box((s * (BW / 2 - 0.03), y, 1.32), (0.05, 0.14, 0.34), "curtain", "Curtain waist", bevel=0.02)
            box((s * (BW / 2 - 0.03), y, 1.0), (0.05, 0.3, 0.34), "curtain", "Curtain skirt", bevel=0.02)
            box((s * (BW / 2 - 0.035), y, 1.3), (0.06, 0.16, 0.04), "tie", "Curtain tie")
        box((s * (BW / 2 - 0.3), BL / 2, 1.9), (0.6, BL, 0.2), "bin", "Overhead bin", bevel=0.05)
        P.cyl((s * (BW / 2 - 0.6), 0.3, 1.8), (s * (BW / 2 - 0.6), BL - 0.3, 1.8), 0.02, M_["rail"], "Bin rail")
        for k in range(7):
            y = 1.2 + k * 1.8
            P.cyl((s * (BW / 2 - 0.6), y, 1.8), (s * (BW / 2 - 0.45), y, 2.15), 0.03, M_["bin"], "Bin support")
    light = P.emit("Ceiling light", (0.6, 0.7, 1.0), 2.0)
    for s in (-1, 1):
        box((s * 0.55, BL / 2, BH - 0.005), (0.06, BL - 1.0, 0.012), light, "Ceiling light strip")
    # back wall with a rear window
    yb = BL + 0.04
    box((0, yb, 0.45), (BW, 0.08, 0.9), "wall", "Bus back low")
    box((0, yb, 2.0), (BW, 0.08, 0.4), "wall", "Bus back top")
    for s in (-1, 1):
        box((s * (BW / 2 - 0.15), yb, 1.35), (0.3, 0.08, 0.9), "wall", "Bus back side")
    # front: dashboard, pillars, driver's seat and wheel
    box((0, -0.15, 0.55), (BW, 0.5, 0.25), "dash", "Dashboard")
    for s in (-1, 1):
        box((s * (BW / 2 - 0.06), 0.0, 1.35), (0.12, 0.12, 1.9), "wall", "A pillar")
    box((0, 0.0, 2.1), (BW, 0.12, 0.2), "wall", "Windscreen top")
    box((AISLE_X + 0.2, 0.5, 1.92), (0.42, 0.06, 0.26), "plastic", "Front screen box", bevel=0.02)
    DRV = Vector((-0.78, 0.62, 0))
    box((DRV.x, DRV.y, 0.4), (0.5, 0.5, 0.14), "leather", "Driver seat", bevel=0.04)
    box((DRV.x, DRV.y + 0.27, 0.8), (0.5, 0.12, 0.8), "leather", "Driver seat back", bevel=0.05)
    box((DRV.x, DRV.y, 0.17), (0.3, 0.3, 0.34), "plastic", "Driver seat base")
    bpy.ops.mesh.primitive_torus_add(location=(DRV.x, 0.12, 0.98), rotation=(math.radians(-55), 0, 0),
                                     major_radius=0.2, minor_radius=0.02)
    wh = bpy.context.object
    wh.name = "Steering wheel"
    wh.data.materials.append(M_["plastic"])
    P.cyl((DRV.x, 0.0, 0.7), (DRV.x, 0.1, 0.95), 0.03, M_["plastic"], "Steering column")
    # door leaves (folding glass): animated by film.py
    doors = {}
    for nm, (a, b) in (("front", FRONT_DOOR), ("mid", MID_DOOR)):
        w = (b - a) / 2
        lv = []
        for k, yc in enumerate((a + w / 2, b - w / 2)):
            o = box((BW / 2 + 0.03, yc, 1.0), (0.05, w - 0.02, 1.9), "door", f"Door {nm} {k}", bevel=0.01)
            lv.append(o)
        doors[nm] = lv
    # seats (the right pair of the middle-door row is the door well)
    for r, y in enumerate(ROWS):
        for x in (LEFT_X, R1_X, R2_X):
            if r == MID_ROW and x > 0:
                continue
            seat(x, y, screen)
    # the wet jacket on the back seat (seen at the very end)
    # hung on the luggage rail above the back seat, so it shows over the seat backs from my seat
    outside()
    return dict(doors=doors, driver_seat=DRV, light=light, screen=screen, jacket=[])


def seat(x, y, screen):
    box((x, y, 0.36), (0.5, 0.5, 0.16), "leather", "Seat cushion", bevel=0.04)
    box((x, y + 0.27, 0.74), (0.5, 0.12, 0.76), "leather", "Seat back", bevel=0.05)
    box((x, y + 0.205, SEAT_TOP - 0.03), (0.42, 0.012, 0.012), "pipe", "Seat piping")
    box((x, y + 0.335, 0.72), (0.5, 0.03, 0.72), "plastic", "Seat shell", bevel=0.02)
    box((x, y + 0.355, 0.86), (0.3, 0.012, 0.19), screen, "Seat screen")
    for s in (-1, 1):
        box((x + s * 0.27, y - 0.02, 0.55), (0.05, 0.4, 0.06), "plastic", "Arm rest", bevel=0.02)
        box((x + s * 0.252, y + 0.27, 0.8), (0.012, 0.125, 0.6), "pipe", "Seat side piping")
    box((x, y, 0.14), (0.3, 0.3, 0.28), "plastic", "Seat base")


WRAP = []                            # roadside posts / lane dashes: slide past and wrap round (film.py)
CP = []                              # the checkpoint: comes towards us while we brake, then stands
CP_CAR = Vector((4.2, -16.0, -0.55))
CP_MAN = Vector((-0.2, -11.0, -0.6))  # the second officer, standing in the middle of the road
WRAP_L = 120.0


def outside():
    M_.update(sand=P.mat("Desert sand", (0.33, 0.27, 0.19), 0.95), dune=P.mat("Dune", (0.2, 0.17, 0.13), 0.95),
              dune2=P.mat("Far dune", (0.1, 0.1, 0.16), 0.95), line=P.mat("Lane paint", (0.85, 0.82, 0.7), 0.6),
              cone=P.mat("Barrier", (0.85, 0.25, 0.08), 0.5), white=P.mat("Barrier white", (0.9, 0.9, 0.88), 0.5),
              booth=P.mat("Booth", (0.35, 0.36, 0.33), 0.8))
    OUT.append(box((0, -80, -0.6), (9, 260, 0.1), "road", "Road"))
    for s in (-1, 1):
        OUT.append(box((s * 70, -80, -0.63), (131, 260, 0.1), "sand", "Desert"))
    for i in range(22):                                   # low far dunes on both sides and far ahead
        side = -1 if i % 2 else 1
        OUT.append(P.sphere((side * R.uniform(25, 60), R.uniform(-150, 20), -3.2), R.uniform(4, 9), M_["dune"],
                            "Dune", scale=(2.4, 1.6, 0.45)))
    for i in range(12):
        OUT.append(P.sphere((-90 + i * 16, -170 + R.uniform(-10, 10), -4), R.uniform(9, 14), M_["dune2"], "Far dune",
                            scale=(1.8, 0.6, 0.5)))
    for i in range(int(WRAP_L / 12)):                     # posts on both sides, lane dashes on the left
        y = -i * 12.0
        WRAP.append(P.cyl((4.6, y, -0.6), (4.6, y, 0.5), 0.05, M_["white"], "Road post", verts=8))
        WRAP.append(P.cyl((-4.6, y - 6, -0.6), (-4.6, y - 6, 0.5), 0.05, M_["white"], "Road post", verts=8))
        WRAP.append(box((-1.6, y, -0.548), (0.14, 3.0, 0.01), "line", "Lane dash"))
        WRAP.append(box((-1.6, y - 6, -0.548), (0.14, 3.0, 0.01), "line", "Lane dash"))
    # the checkpoint: police car on the right shoulder, a striped barrier across our lane, a dark booth
    CP.append(box(tuple(CP_CAR + Vector((0, 0, 0.45))), (1.8, 4.2, 0.6), "car", "Police car body", bevel=0.08))
    CP.append(box(tuple(CP_CAR + Vector((0, 0.3, 0.98))), (1.6, 2.0, 0.5), "carw", "Police car cabin", bevel=0.08))
    for k in range(6):
        CP.append(box((-3.0 + k * 0.9, -13.5, -0.05), (0.9, 0.12, 0.18), "cone" if k % 2 else "white", "Barrier"))
    for x in (-3.4, 2.4):
        CP.append(box((x, -13.5, -0.3), (0.12, 0.12, 0.6), "white", "Barrier leg"))
    CP.append(box((7.5, -22.0, 0.6), (2.2, 2.2, 2.4), "booth", "Booth", bevel=0.05))
    for i in range(4):
        CP.append(P.cyl((2.6 + i * 0.5, -9.5 - i * 1.2, -0.6), (2.6 + i * 0.5, -9.5 - i * 1.2, -0.15), 0.12,
                        M_["cone"], "Cone", verts=12))


def police_bar():
    red = P.emit("Bar red", (1.0, 0.1, 0.1), 0.0)
    blue = P.emit("Bar blue", (0.1, 0.3, 1.0), 0.0)
    CP.append(box(tuple(CP_CAR + Vector((-0.35, 0.3, 1.3))), (0.6, 0.25, 0.12), red, "Light bar red"))
    CP.append(box(tuple(CP_CAR + Vector((0.35, 0.3, 1.3))), (0.6, 0.25, 0.12), blue, "Light bar blue"))
    return red, blue


def figure(name, col, h=1.7):
    """A simple dark person for far away outside (the line by the tree, the officers)."""
    m = P.mat(name + " cloth", col, 0.8)
    sk = P.mat(name + " skin", (0.45, 0.3, 0.22), 0.6)
    root = P.empty(name)
    parts = [P.sphere((0, 0, h * 0.56), 0.2, m, name + " body", scale=(1.0, 0.7, 2.3)),
             P.sphere((0, 0, h * 0.92), 0.105, sk, name + " head"),
             P.sphere((0, 0, h * 0.97), 0.11, P.mat(name + " hair", (0.03, 0.03, 0.03), 0.8), name + " hair",
                      scale=(1.0, 1.0, 0.6))]
    for p in parts:
        p.parent = root
    return root, parts
