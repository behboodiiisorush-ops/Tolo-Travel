"""«پیامِ کیان» — POV آرین, a locked classroom (studio cartoon cast, 16:9).

    ../cast/bpy.sh scene.py --still 30,250,...      -> test/r_XXXX.png
    ../cast/bpy.sh scene.py --render [a-b]          -> frames/f_XXXX.png (skips frames already there)
Layout (m): room x -4.5..4.5, y -3.6..3.6, h 3.0. Board on the front wall (+y), door on the left wall (-x)
near the front, windows (blinds) on the right wall (+x). Desks 5 columns x 4 rows, I sit in the centre of row 3.
"""
import bpy, sys, os, math, random
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.join(HERE, "..", "studio")
sys.path.insert(0, HERE)
sys.path.insert(0, STUDIO)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import characters as C  # noqa: E402
import pov             # noqa: E402
import props as P      # noqa: E402
from kcap import LINES, speaking, END, warp, unwarp  # noqa: E402

FPS = 24
N = int(END * FPS)
sc = bpy.context.scene
TEX = os.path.join(HERE, "textures")
RW, RD, RH = 9.0, 7.2, 3.0
XL, XR, YB, YF = -RW / 2, RW / 2, -RD / 2, RD / 2


def fr(t):
    """story time (old clock) -> frame"""
    return int(round(warp(t) * FPS)) + 1


def seg(t, a, b):
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def lerp(a, b, u):
    return a + (b - a) * u


def lerpv(a, b, u):
    return tuple(lerp(x, y, u) for x, y in zip(a, b))


def facing_of(d):
    return math.degrees(math.atan2(-d[0], d[1]))


def unwrap(a, ref):
    while a - ref > 180:
        a -= 360
    while a - ref < -180:
        a += 360
    return a


class Path:
    def __init__(self, pts):
        self.p = [Vector((x, y, 0)) for x, y in pts]
        self.s = [0.0]
        for a, b in zip(self.p, self.p[1:]):
            self.s.append(self.s[-1] + (b - a).length)
        self.L = max(1e-6, self.s[-1])

    def at(self, s):
        s = min(max(s, 0.0), self.L)
        for i in range(len(self.p) - 1):
            if s <= self.s[i + 1] or i == len(self.p) - 2:
                u = (s - self.s[i]) / max(1e-6, self.s[i + 1] - self.s[i])
                return self.p[i].lerp(self.p[i + 1], min(1.0, u))
        return self.p[-1]

    def facing(self, s, ahead=0.45):
        a, b = self.at(max(0.0, s - 0.05)), self.at(min(self.L, s + ahead))
        if (b - a).length < 1e-4:
            a, b = self.at(self.L - 0.5), self.at(self.L)
        return facing_of(b - a)


def walker(path, t0, t1):
    """position, facing, moving(0/1) along a path between t0 and t1"""
    u = seg(0, 0, 1)
    if t1 <= t0:
        u = 1.0
    else:
        x = min(1.0, max(0.0, (( _T[0]) - t0) / (t1 - t0)))
        u = x * x * (3 - 2 * x)
    s = u * path.L
    moving = 1.0 if t0 < _T[0] < t1 else 0.0
    return path.at(s), path.facing(s), moving, s


_T = [0.0]

# ================================================================== materials
wall_m = P.grime(P.mat("Wall paint", (0.86, 0.83, 0.74), 0.85), 5, 0.85, 0.1, 0.01)
wall_low = P.mat("Wall lower", (0.42, 0.55, 0.52), 0.6)
floor_m = P.grime(P.mat("Floor tiles", (0.62, 0.58, 0.52), 0.45), 8, 0.8, 0.15, 0.01)
ceil_m = P.mat("Ceiling", (0.9, 0.9, 0.88), 0.9)
wood = P.grime(P.mat("Desk wood", (0.72, 0.52, 0.32), 0.55), 6, 0.8, 0.1, 0.01)
wood_dark = P.mat("Teacher desk", (0.45, 0.3, 0.18), 0.5)
metal = P.mat("Chair metal", (0.25, 0.27, 0.3), 0.35, 0.8)
seat_m = P.mat("Chair seat", (0.2, 0.35, 0.55), 0.6)
trim = P.mat("Trim", (0.95, 0.95, 0.93), 0.5)
door_m = P.mat("Door", (0.48, 0.32, 0.2), 0.55)
dark = P.mat("Dark", (0.08, 0.08, 0.09), 0.5)
frost = P.mat("Frosted glass", (0.9, 0.93, 0.95), 0.35, trans=1.0)
glass = P.mat("Window glass", (0.9, 0.95, 1.0), 0.05, trans=1.0)
blind_m = P.mat("Blinds", (0.85, 0.84, 0.8), 0.6)
hall_m = P.mat("Hall wall", (0.7, 0.72, 0.68), 0.8)
red_m = P.mat("Alarm red", (0.8, 0.05, 0.05), 0.4)
paper = P.mat("Paper", (0.95, 0.94, 0.9), 0.9)
bag_cols = [(0.6, 0.15, 0.15), (0.15, 0.3, 0.6), (0.2, 0.45, 0.25), (0.15, 0.15, 0.17), (0.55, 0.45, 0.15)]
bag_m = [P.mat(f"Bag {i}", c, 0.7) for i, c in enumerate(bag_cols)]

# ================================================================== room
P.box((0, 0, -0.05), (RW + 6, RD + 6, 0.1), floor_m, "Floor")
P.box((0, 0, RH + 0.05), (RW + 0.2, RD + 0.2, 0.1), ceil_m, "Ceiling")
P.box((0, YF + 0.1, RH / 2), (RW + 0.4, 0.2, RH), wall_m, "Front wall")
P.box((0, YB - 0.1, RH / 2), (RW + 0.4, 0.2, RH), wall_m, "Back wall")
# left wall with the door hole (door centre y=2.3, width 1.0, height 2.15)
DOOR_Y, DOOR_W, DOOR_H = 2.3, 1.0, 2.15
P.box((XL - 0.1, (YB + DOOR_Y - DOOR_W / 2) / 2, RH / 2), (0.2, DOOR_Y - DOOR_W / 2 - YB, RH), wall_m, "Left wall A")
P.box((XL - 0.1, (YF + DOOR_Y + DOOR_W / 2) / 2, RH / 2), (0.2, YF - DOOR_Y - DOOR_W / 2, RH), wall_m, "Left wall B")
P.box((XL - 0.1, DOOR_Y, (RH + DOOR_H) / 2), (0.2, DOOR_W, RH - DOOR_H), wall_m, "Left wall C")
# right wall with three windows (sill 0.95, top 2.45)
WIN_Y, WIN_W, WS, WT = (-2.1, 0.0, 2.1), 1.5, 0.95, 2.45
ys = [YB] + sum([[y - WIN_W / 2, y + WIN_W / 2] for y in WIN_Y], []) + [YF]
for i in range(0, len(ys), 2):
    a, b = ys[i], ys[i + 1]
    P.box((XR + 0.1, (a + b) / 2, RH / 2), (0.2, b - a, RH), wall_m, "Right wall")
for y in WIN_Y:
    P.box((XR + 0.1, y, WS / 2), (0.2, WIN_W, WS), wall_m, "Under window")
    P.box((XR + 0.1, y, (WT + RH) / 2), (0.2, WIN_W, RH - WT), wall_m, "Over window")
    P.box((XR + 0.17, y, (WS + WT) / 2), (0.02, WIN_W, WT - WS), glass, "Window pane")
    P.box((XR - 0.02, y, WS), (0.12, WIN_W + 0.1, 0.04), trim, "Sill")
    for dy in (-WIN_W / 2, 0, WIN_W / 2):
        P.box((XR + 0.12, y + dy, (WS + WT) / 2), (0.06, 0.05, WT - WS), trim, "Window bar")
    # blinds: slats tilted half open (light comes through in stripes)
    z = WS + 0.06
    while z < WT - 0.02:
        P.box((XR - 0.06, y, z), (0.015, WIN_W - 0.04, 0.05), blind_m, "Blind slat", rot=(math.radians(55), 0, 0))
        z += 0.075
# dado (lower wall paint) + skirting
for (x, y, sx, sy) in ((0, YF - 0.005, RW, 0.01), (0, YB + 0.005, RW, 0.01)):
    P.box((x, y, 0.5), (sx, sy, 1.0), wall_low, "Dado")
P.box((XL + 0.005, (YB + DOOR_Y - DOOR_W / 2) / 2, 0.5), (0.01, DOOR_Y - DOOR_W / 2 - YB, 1.0), wall_low, "Dado")
P.box((XR - 0.005, 0, 0.45), (0.01, RD, 0.9), wall_low, "Dado")

# board, clock, loudspeaker, light switch, fire alarm, posters
board_m = P.image("Board", os.path.join(TEX, "board.png"), rough=0.35)
P.box((0.3, YF - 0.03, 1.6), (3.8, 0.04, 1.45), trim, "Board frame")
P.plane((0.3, YF - 0.055, 1.6), (3.6, 1.35), board_m, (math.radians(90), 0, math.pi), "Board")
P.box((0.3, YF - 0.1, 0.86), (3.6, 0.1, 0.04), trim, "Board tray")
P.cyl((2.9, YF - 0.02, 2.55), (2.9, YF - 0.06, 2.55), 0.17, trim, "Clock", 32)
P.cyl((2.9, YF - 0.06, 2.55), (2.9, YF - 0.07, 2.55), 0.15, P.mat("Clock face", (0.97, 0.97, 0.95), 0.4), "Clock face", 32)
hand = P.box((2.9, YF - 0.075, 2.6), (0.012, 0.005, 0.11), dark, "Clock hand")
SPK = Vector((-2.2, YF - 0.12, 2.6))
P.box(SPK, (0.42, 0.2, 0.3), P.mat("Speaker box", (0.88, 0.87, 0.83), 0.6), "PA speaker", bevel=0.02)
for k in range(5):
    P.box((SPK.x, SPK.y - 0.105, SPK.z - 0.1 + k * 0.05), (0.32, 0.005, 0.015), dark, "Speaker grille")
SWITCH = Vector((XL + 0.03, DOOR_Y - 0.85, 1.3))
P.box(SWITCH, (0.03, 0.09, 0.13), trim, "Light switch")
ALARM = Vector((XL + 0.05, 0.3, 2.35))
P.box(ALARM, (0.1, 0.18, 0.18), red_m, "Fire alarm bell")
strobe_m = P.emit("Strobe", (1.0, 0.1, 0.08), 0.0)
P.box(ALARM + Vector((0.06, 0, -0.16)), (0.06, 0.12, 0.06), strobe_m, "Fire strobe")
for i, (y, col) in enumerate(((-1.6, (0.3, 0.5, 0.75)), (-0.2, (0.85, 0.65, 0.3)), (1.2, (0.4, 0.65, 0.4)))):
    P.box((XL + 0.02, y, 1.9), (0.01, 0.7, 0.9), P.mat(f"Poster {i}", col, 0.8), "Poster")
for i, x in enumerate((-2.5, -1.0, 1.6, 3.2)):
    P.box((x, YB + 0.02, 1.9), (0.8, 0.01, 0.6), P.mat(f"Back poster {i}", ((0.8, 0.4, 0.3), (0.3, 0.6, 0.7), (0.8, 0.75, 0.4), (0.5, 0.4, 0.7))[i], 0.8), "Poster")
# cupboard at the back left
P.box((-3.6, YB + 0.35, 0.9), (1.4, 0.6, 1.8), wood_dark, "Cupboard", bevel=0.01)

# ceiling lights (fluorescent panels) - emission switched off at the lockdown
lamp_m = P.emit("Fluorescent", (1.0, 0.98, 0.92), 6.0)
ceil_lights = []
for x in (-2.4, 0.0, 2.4):
    for y in (-1.8, 0.4, 2.4):
        P.box((x, y, RH - 0.02), (1.2, 0.3, 0.04), lamp_m, "Lamp")
        li = P.area_light((x, y, RH - 0.06), (x, y, 0), 70, 1.2, (1.0, 0.97, 0.9), size_y=0.35, name="Ceiling light")
        ceil_lights.append(li)

# ================================================================== door + hallway
hinge = P.empty("Door hinge", (XL - 0.06, DOOR_Y - DOOR_W / 2, 0))
hinge.rotation_mode = "XYZ"
dparts = [P.box((XL - 0.06, DOOR_Y, 0.42), (0.05, DOOR_W - 0.04, 0.82), door_m, "Door low"),
          P.box((XL - 0.06, DOOR_Y, 1.95), (0.05, DOOR_W - 0.04, 0.4), door_m, "Door top"),
          P.box((XL - 0.06, DOOR_Y - 0.36, 1.34), (0.05, 0.24, 0.82), door_m, "Door side"),
          P.box((XL - 0.06, DOOR_Y + 0.36, 1.34), (0.05, 0.24, 0.82), door_m, "Door side"),
          P.box((XL - 0.06, DOOR_Y, 1.34), (0.02, 0.5, 0.82), frost, "Door glass")]
handle_piv = P.empty("Handle pivot", (XL - 0.0, DOOR_Y + 0.38, 1.02))
handle_piv.rotation_mode = "XYZ"
hp = [P.cyl((XL - 0.03, DOOR_Y + 0.38, 1.02), (XL + 0.03, DOOR_Y + 0.38, 1.02), 0.012, metal, "Handle neck"),
      P.box((XL + 0.035, DOOR_Y + 0.32, 1.02), (0.02, 0.13, 0.022), metal, "Handle lever")]
for o in hp:
    P.parent_keep(o, handle_piv)
P.parent_keep(handle_piv, hinge)
for o in dparts:
    P.parent_keep(o, hinge)
for side in (-1, 1):
    P.box((XL + 0.01, DOOR_Y + side * (DOOR_W / 2 + 0.03), DOOR_H / 2), (0.04, 0.06, DOOR_H), trim, "Door frame")
P.box((XL + 0.01, DOOR_Y, DOOR_H + 0.03), (0.04, DOOR_W + 0.12, 0.06), trim, "Door frame")
plate = P.image("Door plate", os.path.join(TEX, "door_plate.png"))
P.plane((XL - 0.3, DOOR_Y, 2.45), (0.4, 0.2), plate, (math.radians(90), 0, math.radians(-90)), "Plate")
# hallway beyond the door
HX = XL - 1.6
P.box((HX, 1.5, -0.04), (3.0, 12, 0.08), floor_m, "Hall floor")
P.box((HX - 1.5, 1.5, 1.5), (0.1, 12, 3.0), hall_m, "Hall far wall")
P.box((HX, 1.5, 3.0), (3.0, 12, 0.1), hall_m, "Hall ceiling")
hall_lights = []
for y in (-1.5, 2.3, 6.0):
    li = P.area_light((HX, y, 2.9), (HX, y, 0), 120, 0.8, (1.0, 0.95, 0.85), name="Hall light")
    hall_lights.append(li)

# ================================================================== desks
COLS = (-3.0, -1.5, 0.0, 1.5, 3.0)
ROWS = (1.8, 0.7, -0.4, -1.5)
SEAT_DY = -0.45
rnd = random.Random(7)


def desk(x, y, k):
    P.box((x, y, 0.72), (0.62, 0.45, 0.035), wood, "Desk top", bevel=0.006)
    P.box((x, y + 0.02, 0.58), (0.56, 0.38, 0.02), metal, "Desk shelf")
    for dx in (-0.28, 0.28):
        for dy in (-0.19, 0.19):
            P.cyl((x + dx, y + dy, 0), (x + dx, y + dy, 0.71), 0.012, metal, "Desk leg", 8)
    cy = y + SEAT_DY
    P.box((x, cy, 0.45), (0.4, 0.38, 0.03), seat_m, "Chair seat", bevel=0.01)
    P.box((x, cy - 0.2, 0.7), (0.4, 0.025, 0.3), seat_m, "Chair back", bevel=0.008)
    for dx in (-0.17, 0.17):
        for dy in (-0.16, 0.16):
            P.cyl((x + dx, cy + dy, 0), (x + dx, cy + dy, 0.44), 0.01, metal, "Chair leg", 8)
    for dx in (-0.17, 0.17):
        P.cyl((x + dx, cy - 0.2, 0.44), (x + dx, cy - 0.2, 0.86), 0.01, metal, "Chair back leg", 8)
    # book / notebook on each desk, a bag by some chairs
    P.box((x + rnd.uniform(-0.12, 0.12), y + rnd.uniform(-0.05, 0.05), 0.745), (0.3, 0.22, 0.012), paper, "Book",
          rot=(0, 0, rnd.uniform(-0.3, 0.3)))
    if k % 3 != 1:
        P.box((x + 0.36, cy + 0.05, 0.18), (0.14, 0.3, 0.36), bag_m[k % 5], "Bag", bevel=0.03)


k = 0
for y in ROWS:
    for x in COLS:
        desk(x, y, k)
        k += 1
ME_SEAT = (0.0, ROWS[2] + SEAT_DY)
KIAN_SEAT = (0.0, ROWS[1] + SEAT_DY)
# my notebook (writing in stages) + pen
nb = []
for s in range(5):
    m = P.image(f"Notebook {s}", os.path.join(TEX, f"notebook{s}.png"))
    o = P.plane((0.0, ROWS[2] - 0.04, 0.742), (0.44, 0.314), m, (0, 0, math.pi), f"Notebook {s}")
    nb.append(o)
pen = P.cyl((0.08, ROWS[2] - 0.1, 0.76), (0.18, ROWS[2] - 0.02, 0.8), 0.005, P.mat("Pen", (0.1, 0.2, 0.7), 0.4), "Pen")
# Kian's empty chair: his bag hangs on it, his jacket on the backrest
P.box((0.0, KIAN_SEAT[1] - 0.23, 0.62), (0.36, 0.06, 0.35), P.mat("Kian jacket", (0.45, 0.55, 0.72), 0.8), "Kian jacket", bevel=0.03)
# teacher desk (pushed to the door later)
tdesk = P.empty("Teacher desk", (-2.4, 2.75, 0))
tdesk.rotation_mode = "XYZ"
tparts = [P.box((-2.4, 2.75, 0.76), (1.5, 0.75, 0.05), wood_dark, "TD top", bevel=0.01),
          P.box((-2.4, 2.75 + 0.35, 0.4), (1.45, 0.04, 0.7), wood_dark, "TD front"),
          P.box((-3.12, 2.75, 0.38), (0.05, 0.72, 0.76), wood_dark, "TD side"),
          P.box((-1.68, 2.75, 0.38), (0.05, 0.72, 0.76), wood_dark, "TD side"),
          P.box((-2.6, 2.7, 0.83), (0.4, 0.3, 0.08), paper, "TD papers"),
          P.box((-2.0, 2.8, 0.8), (0.3, 0.22, 0.03), P.mat("TD book", (0.6, 0.15, 0.15), 0.6), "TD book")]
for o in tparts:
    P.parent_keep(o, tdesk)
TD_A, TD_B = (Vector((-2.4, 2.75, 0)), 0.0), (Vector((-3.88, 2.3, 0)), math.radians(90))
T_PUSH0, T_PUSH1 = 24.9, 27.4
for t_ in [T_PUSH0 + i * 0.1 for i in range(int((T_PUSH1 - T_PUSH0) / 0.1) + 1)]:
    u = seg(t_, T_PUSH0, T_PUSH1)
    u = u + 0.02 * math.sin(u * 40) * (1 - u)       # jerky shoves
    tdesk.location = TD_A[0].lerp(TD_B[0], u)
    tdesk.rotation_euler.z = lerp(TD_A[1], TD_B[1], u)
    tdesk.keyframe_insert("location", frame=fr(t_))
    tdesk.keyframe_insert("rotation_euler", index=2, frame=fr(t_))

# ================================================================== outside (through the blinds)
sky = P.emit("Sky", (0.75, 0.82, 0.95), 1.5)
P.plane((XR + 8, 0, 3), (0.1, 30), sky, (0, math.radians(90), 0), "Sky").scale = (1, 1, 1)
P.box((XR + 8, 0, 3), (0.1, 30, 8), sky, "Sky wall")
P.box((XR + 4, 0, -0.05), (8, 30, 0.1), P.mat("Yard", (0.45, 0.45, 0.42), 0.9), "Yard")
for y in (-5, -1.5, 3.5, 7):
    P.cyl((XR + 5, y, 0), (XR + 5, y, 2.5), 0.12, P.mat("Trunk", (0.25, 0.18, 0.12), 0.8), "Tree")
    P.sphere((XR + 5, y, 3.2), 1.2, P.mat("Leaves", (0.2, 0.32, 0.18), 0.8), "Tree top")
win_lights = []
for y in WIN_Y:
    li = P.area_light((XR + 0.6, y, 1.9), (XR - 2.5, y - 0.4, 0.4), 260, 1.4, (0.85, 0.9, 1.0), size_y=1.4, name="Window light")
    win_lights.append(li)
# flashlights outside at the end (two of them)
torches = []
for i, y in enumerate((-2.6, 1.6)):
    bpy.ops.object.light_add(type="SPOT", location=(XR + 3.0, y, 1.3))
    tl = bpy.context.object
    tl.name = f"Outside torch {i}"
    tl.data.spot_size = math.radians(22)
    tl.data.spot_blend = 0.4
    tl.data.color = (1.0, 0.95, 0.85)
    tl.data.shadow_soft_size = 0.05
    tl.rotation_mode = "XYZ"
    torches.append(tl)

# ================================================================== cast
SHEET = C.SHEET
SHEET["sara"] = dict(SHEET["nina"], fa="سارا", hair=("bob", (0.1, 0.07, 0.05)),
                     clothes={"mindfront_knitted_sweater_02": (0.95, 0.78, 0.2), "toigo_wool_pants": (0.15, 0.15, 0.17),
                              "culturalibre_sneakers": (0.92, 0.92, 0.9)})
SHEET["danial"] = dict(SHEET["arian"], fa="دانیال", hair=("short", (0.08, 0.06, 0.05)), skin=(0.72, 0.52, 0.38),
                       clothes={"elvs_crude_t-shirt_male": (0.08, 0.08, 0.09), "elvs_hooded_sweat_jacket1": (0.75, 0.12, 0.12),
                                "punkduck_male_classic_jeans": (0.09, 0.09, 0.1), "culturalibre_male_boots": (0.12, 0.12, 0.12)})
SHEET["me"] = dict(SHEET["me"], clothes={"elvs_hooded_sweat_jacket1": (0.18, 0.3, 0.55), "punkduck_male_classic_jeans": (0.14, 0.17, 0.26),
                                         "culturalibre_sneakers": (0.92, 0.92, 0.9)})
TOPS_M = ["elvs_hooded_sweat_jacket1", "elvs_male_shirt_untucked_bd1", "elvs_crude_t-shirt_male"]
TOPS_F = ["mindfront_knitted_sweater_02", "janexx_old_female_sweater"]
COLS_TOP = [(0.85, 0.25, 0.2), (0.2, 0.4, 0.7), (0.25, 0.55, 0.35), (0.9, 0.75, 0.3), (0.5, 0.3, 0.6), (0.35, 0.35, 0.38),
            (0.95, 0.95, 0.93), (0.2, 0.6, 0.65), (0.7, 0.45, 0.3), (0.12, 0.15, 0.25)]
HAIRC = [(0.06, 0.05, 0.05), (0.27, 0.17, 0.1), (0.15, 0.1, 0.07), (0.4, 0.27, 0.15), (0.05, 0.04, 0.04)]
SKINS = [(0.86, 0.68, 0.55), (0.8, 0.6, 0.45), (0.72, 0.52, 0.38), (0.88, 0.7, 0.56), (0.62, 0.45, 0.33)]
extras_keys = []
for i in range(16):
    g = 1.0 if i % 2 == 0 else 0.0
    top = (TOPS_M if g else TOPS_F)[i % (3 if g else 2)]
    cl = {top: COLS_TOP[(i * 3) % 10]}
    if g:
        cl["punkduck_male_classic_jeans"] = (0.12 + 0.05 * (i % 3), 0.14, 0.22)
        cl["culturalibre_sneakers"] = (0.9, 0.9, 0.88)
        if top == "elvs_male_shirt_untucked_bd1":
            pass
        elif top == "elvs_hooded_sweat_jacket1":
            cl["elvs_crude_t-shirt_male"] = (0.1, 0.1, 0.1)
    else:
        cl["toigo_wool_pants"] = (0.1 + 0.04 * (i % 3), 0.12, 0.16)
        cl["culturalibre_sneakers"] = (0.92, 0.92, 0.9)
    style = (["messy", "short", "wavy"] if g else ["bob", "bun", "wavy"])[i % 3]
    SHEET[f"x{i}"] = dict(fa="", desc="", gender=g, age=0.38 + 0.02 * (i % 3), height=0.42 + 0.05 * ((i * 7) % 4),
                          weight=0.4 + 0.04 * (i % 4), skin=SKINS[i % 5], hair=(style, HAIRC[(i * 2) % 5]), clothes=cl)
    extras_keys.append(f"x{i}")

me = pov.POV("me", name="Me")
sara = C.spawn("sara", name="Sara")
danial = C.spawn("danial", name="Danial")
kazemi = C.spawn("kazemi", name="Kazemi")
kian = C.spawn("kian", name="Kian")
intr = C.spawn("intruder", name="Intruder")
intr2 = C.spawn("intruder", name="Intruder2")
extras = [C.spawn(k, name=f"Student{i}") for i, k in enumerate(extras_keys)]

# ---------------------------------------------------------------- seats and floor spots
seats = [(x, y + SEAT_DY) for y in ROWS for x in COLS]
seats.remove(ME_SEAT)
seats.remove(KIAN_SEAT)
SARA_SEAT, DAN_SEAT = (-1.5, ROWS[2] + SEAT_DY), (1.5, ROWS[2] + SEAT_DY)
seats.remove(SARA_SEAT)
seats.remove(DAN_SEAT)
ME_FLOOR = Vector((3.95, -2.55, 0))
SARA_FLOOR = Vector((3.25, -3.25, 0))
DAN_FLOOR = Vector((4.0, -1.75, 0))
KAZ_FLOOR = Vector((4.0, -0.9, 0))
spots = [(2.5, -3.25), (1.8, -3.25), (1.1, -3.25), (0.4, -3.25), (-0.3, -3.25), (-1.0, -3.25), (-1.7, -3.25),
         (4.0, -0.1), (4.0, 0.7), (4.0, 1.5), (2.9, -2.6), (2.2, -2.65), (1.5, -2.6), (0.8, -2.65), (3.3, -1.75),
         (3.3, -0.9)]


def door_face(p):
    return facing_of(Vector((XL, DOOR_Y, 0)) - Vector((p[0], p[1], 0)))


def aisle_path(a, b):
    """seat -> nearest aisle -> back -> spot"""
    ax = a[0] + (0.75 if a[0] < 2.9 else -0.75)
    return Path([a, (ax, a[1]), (ax, -2.2), (b[0], -2.2 if b[1] < -2.2 else b[1]), b])


extra_plan = []
order = sorted(range(16), key=lambda i: -seats[i][1])
for j, i in enumerate(range(16)):
    a = seats[i]
    b = spots[j]
    t0 = 21.6 + 0.25 * (i % 6) + rnd.uniform(0, 0.4)
    pth = aisle_path(a, b)
    t1 = t0 + pth.L / 1.6
    extra_plan.append((a, b, pth, t0, t1))

# ---------------------------------------------------------------- the hallway people
INT_PATH = Path([(HX - 0.4, -3.0), (HX + 0.5, 1.4), (XL - 0.55, DOOR_Y + 0.25)])
INT_AWAY = Path([(XL - 0.55, DOOR_Y + 0.25), (HX, 4.0), (HX - 0.6, 8.5)])

# ================================================================== per-frame animation
rnd2 = random.Random(3)


def me_state(t):
    """returns pos, facing, body-state dict, camera heading, pitch, roll"""
    st = dict(arms="rest")
    hd, pt, rl = 0.0, -8.0, 0.0
    # ---- seated part (0 - 22)
    if t < 22.0:
        pos, fc = Vector((ME_SEAT[0], ME_SEAT[1] + 0.05, 0)), 0.0
        st.update(sit=1.0)
        hd, pt = 0.0, -50.0                         # writing in the notebook
        if t > 1.7:                                 # bang -> look up at Sara
            u = seg(t, 1.75, 2.25)
            hd, pt = lerp(0, 72, u), lerp(-50, -6, u)
        if t > 4.5:
            u = seg(t, 4.5, 5.0)
            hd, pt = lerp(72, -70, u), -6
        if t > 7.6:
            u = seg(t, 7.6, 8.1)
            hd, pt = lerp(-70, 4, u), lerp(-6, 6, u)
        if t > 10.6:                                # Kian's empty chair in front of me
            u = seg(t, 10.6, 11.3)
            hd, pt = lerp(4, 0, u), lerp(6, -24, u)
        if t > 14.2:                                # second bang: jerk up to Kazemi
            u = seg(t, 14.2, 14.55)
            hd, pt = lerp(0, 6, u), lerp(-24, 4, u)
            rl = 3 * math.sin((t - 14.2) * 30) * math.exp(-(t - 14.2) * 5)
        if t > 16.9:                                # the loudspeaker
            u = seg(t, 16.9, 17.4)
            sp = SPK - Vector((ME_SEAT[0], ME_SEAT[1], 1.15))
            hd, pt = lerp(6, facing_of(sp), u), lerp(4, 18, u)
        if t > 20.2:                                # Kazemi at the switch / pointing
            u = seg(t, 20.2, 20.7)
            hd, pt = lerp(hd, facing_of(Vector((XL + 0.5, DOOR_Y - 0.8)) - Vector(ME_SEAT)), u), lerp(pt, 2, u)
        if t > 21.2:
            st["sit"] = 1 - seg(t, 21.3, 22.0)
            st["lean"] = 20 * seg(t, 21.3, 22.0)
        return pos, fc, st, hd, pt, rl
    # ---- walk to the teacher desk (22 - 24.9)
    p_go = Path([(ME_SEAT[0], ME_SEAT[1] + 0.05), (-0.75, ME_SEAT[1] + 0.1), (-0.75, 2.2), (-1.4, 2.55)])
    if t < 24.9:
        u = seg(t, 22.0, 24.6)
        s = u * p_go.L
        pos = p_go.at(s)
        fc = p_go.facing(s)
        st.update(walk=1.0 if t < 24.6 else 0.0, phase=s / 0.62 * math.pi)
        hd, pt = fc, -10
        if t > 24.4:
            hd = lerp(fc, 90, seg(t, 24.4, 24.9))
        return pos, fc, st, hd, pt, rl
    # ---- push (24.9 - 27.4): I stand at the desk's +x end and shove toward the door
    if t < 27.6:
        u = seg(t, T_PUSH0, T_PUSH1)
        dpos = TD_A[0].lerp(TD_B[0], u)
        pos = dpos + Vector((0.95, -0.1 * (1 - u) + 0.05, 0))
        fc = 90.0
        st.update(arms="push", walk=0.6 if T_PUSH0 < t < T_PUSH1 else 0.0, phase=t * 7.0)
        hd, pt = 90 + 4 * math.sin(t * 7.5), -22 + 3 * math.sin(t * 7.5 + 1)
        return pos, fc, st, hd, pt, rl
    # ---- run crouched to the back corner (27.6 - 30.3)
    p_back = Path([(TD_B[0].x + 0.95, TD_B[0].y + 0.05), (-0.75, 2.0), (-0.75, -2.2), (2.6, -2.25), (ME_FLOOR.x - 0.3, ME_FLOOR.y + 0.2),
                   (ME_FLOOR.x, ME_FLOOR.y)])
    if t < 30.3:
        u = seg(t, 27.6, 30.2)
        s = u * p_back.L
        pos = p_back.at(s)
        fc = p_back.facing(s)
        st.update(run=0.5 if t < 30.0 else 0.0, crouch=0.35 + 0.4 * seg(t, 29.6, 30.3), phase=s / 0.7 * math.pi, arms="rest")
        hd, pt = fc, -14
        if t > 29.6:
            hd = lerp(fc, unwrap(door_face(ME_FLOOR), fc), seg(t, 29.6, 30.3))
        return pos, fc, st, hd, pt, rl
    # ---- on the floor in the corner (30.3 - end)
    pos = ME_FLOOR
    fc = door_face(ME_FLOOR)
    st.update(crouch=0.92, arms="rest")
    base = fc
    look_pts = []

    def at(p, z=0.7):
        d = Vector((p[0], p[1], 0)) - Vector((pos[0], pos[1], 0))
        return unwrap(facing_of(d), base), math.degrees(math.atan2(z - 0.85, d.length))
    hs = {"door": at((XL, DOOR_Y), 1.35), "sara": at(SARA_FLOOR, 0.85), "dan": at(DAN_FLOOR, 0.9),
          "kaz": at(KAZ_FLOOR, 0.95), "phone": (base + 4, -38), "win": (unwrap(base - 95, base), 42),
          "ceil": (unwrap(base - 40, base), 55), "danup": at(DAN_FLOOR, 1.5), "dandoor": at((1.2, 0.6), 1.4)}
    keys = [(30.3, "door"), (30.9, "sara"), (33.0, "phone"), (37.0, "sara"), (38.7, "kaz"), (40.8, "phone"),
            (47.8, "phone"), (51.0, "sara"), (53.6, "door"), (59.5, "sara"), (61.5, "dan"), (63.8, "door"),
            (64.3, "danup"), (66.2, "danup"), (69.3, "door"), (73.1, "dandoor"), (76.9, "door"), (79.5, "phone"),
            (81.7, "kaz"), (83.6, "door"), (85.8, "kaz"), (87.4, "ceil"), (89.3, "win"), (91.2, "sara"), (92.8, "phone"),
            (95.3, "win"), (96.2, "door")]
    cur = keys[0]
    hd, pt = hs["door"]
    for i, (tk, name) in enumerate(keys):
        if t >= tk:
            prev = hs[keys[i - 1][1]] if i else hs["door"]
            u = seg(t, tk, tk + 0.55)
            hd, pt = lerp(prev[0], hs[name][0], u), lerp(prev[1], hs[name][1], u)
    # breathing / shaking camera on the floor
    hd += 0.8 * math.sin(t * 1.7) + 0.4 * math.sin(t * 3.1)
    pt += 0.6 * math.sin(t * 2.3)
    if 56.8 < t < 58.8 or 69.6 < t < 73.0:
        rl = 0.6 * math.sin(t * 23)
    return pos, fc, st, hd, pt, rl


# phone in my hand (parented to the camera; screens switched by visibility)
phone = P.empty("Phone", (0, 0, 0))
ph_body = P.box((0, 0, 0), (0.072, 0.15, 0.008), dark, "Phone body", bevel=0.006)
P.parent_keep(ph_body, phone)
screens = {}
for nm in ("ph_lock", "ph_chat1", "ph_chat2", "ph_call0", "ph_call1", "ph_call2", "ph_call3", "ph_call4", "ph_call5",
           "ph_kian", "ph_kian_msg"):
    m = P.image(nm, os.path.join(TEX, nm + ".png"), strength=1.6)
    o = P.plane((0, 0, 0.0045), (0.066, 0.138), m, (0, 0, 0), nm)
    P.parent_keep(o, phone)
    screens[nm] = o
SCREEN_T = [(0, "ph_lock"), (33.0, "ph_chat1"), (35.1, "ph_chat2"), (40.8, "ph_call0"), (42.5, "ph_call1"),
            (45.5, "ph_call2"), (49.0, "ph_call3"), (50.8, "ph_kian"), (79.5, "ph_kian_msg"), (92.7, "ph_call5")]


def phone_up(t):
    w = 0.0
    for a, b in ((32.8, 54.2), (79.3, 81.9), (92.6, 95.6)):
        w = max(w, seg(t, a, a + 0.5) * (1 - seg(t, b - 0.5, b)))
    return w


def _mem(tag):
    if os.environ.get("PROGRESS"):
        import resource
        print("MEM", tag, int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), flush=True)

# ---------------------------------------------------------------- loop
# Only key the characters on the frames this run renders (+ a margin): keying all 22 rigs over the whole film
# keeps millions of keys in memory (OOM at 14 GB). Story state is computed for every frame as before.
_KEEP = None
if "--render" in sys.argv:
    _i = sys.argv.index("--render")
    if _i + 1 < len(sys.argv) and "-" in sys.argv[_i + 1]:
        _a, _b = map(int, sys.argv[_i + 1].split("-"))
        _KEEP = set(range(max(1, _a - 3), _b + 4))
elif "--still" in sys.argv:
    _KEEP = set()
    for _v in sys.argv[sys.argv.index("--still") + 1].split(","):
        _KEEP |= set(range(max(1, int(_v) - 3), int(_v) + 4))
if _KEEP is not None:
    _KEEP.add(1)

    def _windowed(fn):
        def w(frame, *a, **k):
            if frame in _KEEP:
                return fn(frame, *a, **k)
        return w
    for _ch in [me, sara, danial, kazemi, kian, intr, intr2] + extras:
        _ch.animate = _windowed(_ch.animate)
print("animating", N, "frames", "(keyed:", len(_KEEP) if _KEEP else "all", ")", flush=True)
cam_keys = []
for f in range(1, int(os.environ.get("ANIM_END", N + 2))):
    treal = (f - 1) / FPS
    t = unwarp(treal)
    _T[0] = t
    if os.environ.get("PROGRESS") and f % 20 == 0:
        import resource
        print("PROG", f, round(t, 2), int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), flush=True)
    sc.frame_set(f) if f == 1 else None
    pos, fc, st, hd, pt, rl = me_state(t)
    me.animate(f, t, pos, fc, talking=speaking("me", treal), hands="grip_l" if phone_up(t) > 0.25 else "relaxed", **st)
    up = 0.0
    cam_keys.append((f, hd, pt, rl, 0.06, 0.08))

    # ---- Sara
    if t < 22.2:
        sp, sf = Vector((SARA_SEAT[0], SARA_SEAT[1] + 0.05, 0)), 0.0
        sst = dict(sit=1.0, arms="desk")
        la = me.rig.location + Vector((0, 0, 1.15)) if 2.0 < t < 4.7 else None
        if la is not None:
            sf = -55
    else:
        pth = Path([(SARA_SEAT[0], SARA_SEAT[1]), (-0.75, SARA_SEAT[1]), (-0.75, -2.3), (2.8, -2.4), (SARA_FLOOR.x, SARA_FLOOR.y)])
        u = seg(t, 22.0, 26.0)
        s = u * pth.L
        sp, sf = pth.at(s), pth.facing(s)
        sst = dict(crouch=0.3 + 0.62 * seg(t, 25.6, 26.4), walk=1.0 if t < 26 else 0.0, phase=s / 0.55 * math.pi, arms="rest")
        la = None
        if t > 26.0:
            sf = unwrap(facing_of(Vector((XL, DOOR_Y, 0)) - SARA_FLOOR), sf) + 20
            la = Vector((ME_FLOOR.x, ME_FLOOR.y, 0.85)) if (30.8 < t < 33 or 36.8 < t < 38.8 or 50.8 < t < 53.6
                                                           or 59.4 < t < 61.3 or 89.2 < t < 92.8) else None
            if la is None and 87.5 < t < 93:
                la = Vector((XR, 0.0, 2.6))
            if la is None:
                la = Vector((XL, DOOR_Y, 1.4))
    sara.animate(f, t, sp, sf, look_at=la, talking=speaking("sara", treal), worry=0.6 if t < 2 else 1.5,
                 brows="worried" if t > 2 else "neutral", **sst)

    # ---- Danial
    if t < 22.0:
        dp, df = Vector((DAN_SEAT[0], DAN_SEAT[1] + 0.05, 0)), 0.0
        dst = dict(sit=1.0, arms="desk", lean=-10 if 4.6 < t < 7.8 else 0)
        dla = me.rig.location + Vector((0, 0, 1.15)) if 4.6 < t < 7.8 else None
        if dla is not None:
            df = 40
        mouth = dict(smile=0.7) if 4.6 < t < 8.0 else {}
    elif t < 27.6:
        pth = Path([(DAN_SEAT[0], DAN_SEAT[1]), (0.75, DAN_SEAT[1]), (0.75, 2.2), (-1.35, 2.15)])
        if t < 24.9:
            u = seg(t, 22.0, 24.7)
            s = u * pth.L
            dp, df = pth.at(s), pth.facing(s)
            dst = dict(walk=1.0 if t < 24.7 else 0.0, phase=s / 0.62 * math.pi)
        else:
            u = seg(t, T_PUSH0, T_PUSH1)
            dp = TD_A[0].lerp(TD_B[0], u) + Vector((0.9, -0.5, 0))
            df = 90
            dst = dict(arms="push", walk=0.5 if T_PUSH0 < t < T_PUSH1 else 0.0, phase=t * 7 + 1)
        dla, mouth = None, {}
    else:
        pth = Path([(TD_B[0].x + 0.9, TD_B[0].y - 0.5), (0.75, 1.0), (0.75, -2.2), (3.4, -2.1), (DAN_FLOOR.x, DAN_FLOOR.y)])
        u = seg(t, 27.7, 30.6)
        s = u * pth.L
        dp, df = pth.at(s), pth.facing(s)
        cr = 0.35 + 0.57 * seg(t, 30.0, 30.8)
        dst = dict(crouch=cr, run=0.5 if t < 30.4 else 0.0, phase=s / 0.7 * math.pi)
        dla = Vector((ME_FLOOR.x, ME_FLOOR.y, 0.85)) if 28.4 < t < 30.6 else Vector((XL, DOOR_Y, 1.3))
        mouth = {}
        if t > 30.6:
            df = door_face(DAN_FLOOR) - 10
        # fire alarm: he stands up and wants to go, Kazemi pulls him down
        stand = seg(t, 64.2, 64.8) * (1 - seg(t, 68.4, 69.2))
        # Kian at the door: he gets up and walks toward the door, Kazemi stops him
        go = seg(t, 73.1, 74.6)
        back = seg(t, 86.0, 87.6)
        if t > 73.0:
            g = go * (1 - back)
            dp = DAN_FLOOR.lerp(Vector((1.6, 0.4, 0)), g)
            stand = max(stand, g if t < 87.6 else 0.0)
            df = facing_of(Vector((1.6, 0.4, 0)) - DAN_FLOOR) if go < 1 and back < 0.5 else df
            if back > 0.01:
                df = facing_of(DAN_FLOOR - Vector((1.6, 0.4, 0)))
            dst["walk"] = 1.0 if (73.1 < t < 74.6 or 86.0 < t < 87.6) else 0.0
            dst["phase"] = t * 5
            if t > 87.6:
                df = door_face(DAN_FLOOR) - 10
        dst["crouch"] = dst["crouch"] * (1 - stand)
        dst["run"] = dst.get("run", 0) * (1 - stand)
        if stand > 0.5:
            dla = Vector((XL, DOOR_Y, 1.4))
    danial.animate(f, t, dp, df, look_at=dla, talking=speaking("danial", treal),
                   worry=0.3 if t < 14 else 1.4, mouth=mouth, brows="worried" if t > 14 else "neutral", **dst)

    # ---- Kazemi
    BOARD_P = Vector((0.9, YF - 0.7, 0))
    if t < 7.6:
        kp, kf = BOARD_P, 0.0
        kst = dict(arms="chalk")
        kla = Vector((0.9 + 0.4 * math.sin(t * 1.3), YF, 1.7))
        if t > 2.0:                          # half turn at the first bang
            kf = lerp(0, 30, seg(t, 2.0, 2.4)) * (1 - seg(t, 3.5, 4.0))
    elif t < 18.4:
        kp, kf = BOARD_P, lerp(0, 180, seg(t, 7.6, 8.2))
        kst = dict(arms="rest")
        kla = None
        if 8.0 < t < 10.2:
            kla = danial.rig.location + Vector((0, 0, 1.1))
        if t > 14.2:
            kla = Vector((XL, DOOR_Y, 1.6))
            kf = lerp(180, 120, seg(t, 14.2, 14.6))
        if 15.2 < t < 17.0:
            kla = me.rig.location + Vector((0, 0, 1.15))
    elif t < 21.3:                       # to the light switch
        pth = Path([(BOARD_P.x, BOARD_P.y), (XL + 0.5, SWITCH.y + 0.1)])
        u = seg(t, 18.4, 20.2)
        s = u * pth.L
        kp, kf = pth.at(s), pth.facing(s)
        kst = dict(walk=1.0 if t < 20.2 else 0.0, phase=s / 0.7 * math.pi, arms="reach" if t > 20.0 else "rest", reach=70)
        kla = SWITCH if t > 19.6 else None
        if t > 20.0:
            kf = 90
    elif t < 27.5:                       # commands, then follows the kids to the back
        kp, kf = Vector((XL + 0.5, SWITCH.y + 0.1, 0)), lerp(90, 225, seg(t, 20.6, 21.2))
        kst = dict(arms="rest")
        kla = Vector((0, -2, 1.0))
        if t > 23.8:
            pth = Path([(kp.x, kp.y), (-2.25, 0.0), (-2.25, -2.2), (3.0, -2.15), (KAZ_FLOOR.x - 0.6, KAZ_FLOOR.y), (KAZ_FLOOR.x, KAZ_FLOOR.y)])
            u = seg(t, 23.8, 28.6)
            s = u * pth.L
            kp, kf = pth.at(s), pth.facing(s)
            kst = dict(walk=1.0, phase=s / 0.7 * math.pi, crouch=0.2)
            kla = None
    else:
        pth = Path([(XL + 0.5, SWITCH.y + 0.1), (-2.25, 0.0), (-2.25, -2.2), (3.0, -2.15), (KAZ_FLOOR.x - 0.6, KAZ_FLOOR.y), (KAZ_FLOOR.x, KAZ_FLOOR.y)])
        u = seg(t, 23.8, 28.6)
        s = u * pth.L
        kp, kf = pth.at(s), pth.facing(s)
        kst = dict(walk=1.0 if t < 28.6 else 0.0, phase=s / 0.7 * math.pi, crouch=0.2 + 0.7 * seg(t, 28.2, 28.9))
        kla = None
        if t > 28.8:
            kf = door_face(KAZ_FLOOR) - 25
            kla = Vector((XL, DOOR_Y, 1.4))
            if 38.6 < t < 40.8 or 81.6 < t < 87.6:
                kla = Vector((ME_FLOOR.x, ME_FLOOR.y, 0.85))
            # stands up to hold Danial (66.2) and to block him (74.8)
            up1 = seg(t, 65.9, 66.4) * (1 - seg(t, 68.6, 69.3))
            up2 = seg(t, 74.4, 75.0) * (1 - seg(t, 86.6, 87.6))
            kup = max(up1, up2)
            kst["crouch"] *= (1 - kup)
            if up2 > 0:
                kp = KAZ_FLOOR.lerp(Vector((2.3, 0.0, 0)), up2)
                kf = facing_of(Vector((1.6, 0.4, 0)) - kp)
                kst["walk"] = 1.0 if (74.4 < t < 75.0 or 86.6 < t < 87.6) else 0.0
                kst["phase"] = t * 5
                kla = danial.rig.location + Vector((0, 0, 1.4))
            if kup > 0.3:
                kst["arms"] = "reach"
                kst["reach"] = 55
            if 59.4 < t < 63.1:
                kla = Vector((XL, DOOR_Y, 1.4))
    kazemi.animate(f, t, kp, kf, look_at=kla, talking=speaking("kazemi", treal), worry=0.2 if t < 14 else 1.2,
                   brows="angry" if 7.8 < t < 10.2 else ("worried" if t > 14 else "neutral"), **kst)

    # ---- extras
    for i, ch in enumerate(extras):
        a, b, pth, t0, t1 = extra_plan[i]
        if t < t0:
            p, fcx = Vector((a[0], a[1] + 0.05, 0)), 0.0
            est = dict(sit=1.0, arms="desk" if i % 3 else "write", seed=i)
            ela = None
            if 1.8 < t < 4.0 and i % 4 == 0:
                fcx = 25 * (1 if i % 8 == 0 else -1)
            if t > 14.25:
                ela = Vector((XL, DOOR_Y, 1.6))
                fcx = -25 if a[0] > -2 else 0
        else:
            u = seg(t, t0, t1)
            s = u * pth.L
            p, fcx = pth.at(s), pth.facing(s)
            est = dict(walk=1.0 if t < t1 else 0.0, crouch=0.3 + 0.62 * seg(t, t1 - 0.4, t1 + 0.4), phase=s / 0.5 * math.pi, seed=i)
            ela = None
            if t > t1:
                fcx = door_face(b) + rnd2.uniform(-6, 6) * 0 + (i % 3 - 1) * 10
                ela = Vector((XL, DOOR_Y, 1.4))
                if 87.5 < t < 93 and i % 2:
                    ela = Vector((XR, 0, 2.6))
                if 64.4 < t < 69 and i % 3 == 0:
                    ela = danial.rig.location + Vector((0, 0, 1.4))
        ch.animate(f, t, p, fcx, look_at=ela, worry=0.3 if t < 14 else 1.5, brows="worried" if t > 14.2 else "neutral", **est)

    # ---- intruder passing behind the door glass (55 - 59.2), handle rattle 56.9-58.7
    if 54.6 < t < 59.6:
        if t < 56.8:
            u = seg(t, 54.6, 56.8)
            s = u * INT_PATH.L
            ip, iff = INT_PATH.at(s), INT_PATH.facing(s)
            ist = dict(walk=1.0, phase=s / 0.7 * math.pi)
        elif t < 58.8:
            ip, iff = INT_PATH.at(INT_PATH.L), -90.0
            ist = dict(arms="reach", reach=60)
        else:
            u = seg(t, 58.8, 59.6)
            s = u * INT_AWAY.L
            ip, iff = INT_AWAY.at(s), INT_AWAY.facing(s)
            ist = dict(walk=1.0, phase=s / 0.7 * math.pi)
    elif 69.2 < t < 81.0:                # the second one stands behind Kian at the door
        ip, iff = Vector((XL - 1.05, DOOR_Y - 0.15, 0)), -90.0
        ist = dict(arms="reach", reach=40)
    else:
        ip, iff, ist = Vector((HX - 0.5, -6.0, 0)), 0.0, {}
    intr.animate(f, t, ip, iff, **ist)
    # Kian at the door
    if 69.2 < t < 81.0:
        kip, kif = Vector((XL - 0.42, DOOR_Y + 0.1, 0)), -90.0
        kist = dict(arms="bang", talking=speaking("kian", treal), worry=2.0, brows="worried")
    else:
        kip, kif, kist = Vector((HX - 0.5, -8.0, 0)), 0.0, {}
    kian.animate(f, t, kip, kif, **kist)
    intr2.animate(f, t, Vector((XR + 3.2, 1.4, 0)) if t > 86.5 else Vector((XR + 3.2, 12, 0)), 90.0)

    # ---- notebook writing stages, pen moving
    stage = min(4, int(t / 0.45)) if t < 2.0 else 3
    for s_, o in enumerate(nb):
        o.hide_render = (s_ != stage)
        o.keyframe_insert("hide_render", frame=f)

_mem("flush")
for ch in [me, sara, danial, kazemi, kian, intr, intr2] + extras:
    ch.flush()

_mem("camera")
# ---- camera
me.bind_camera(1)
pov.drive_camera(me, cam_keys)
me.cam.data.lens = 18
for t_, L in ((0, 18), (53.6, 18), (55.0, 34), (59.0, 34), (60.0, 18), (69.4, 18), (70.6, 30), (73.0, 30),
              (73.8, 18), (79.4, 18), (80.2, 26), (81.6, 26), (82.2, 18)):
    me.cam.data.lens = L
    me.cam.data.keyframe_insert("lens", frame=fr(t_))
me.cam.data.sensor_width = 36
me.cam.data.sensor_fit = "HORIZONTAL"
sc.camera = me.cam

_mem("phone")
# ---- phone: parented to the camera, slides up into view; left hand holds it (IK)
phone.parent = me.cam
phone.rotation_mode = "XYZ"
for f in range(1, N + 2, 2):
    t = unwarp((f - 1) / FPS)
    w = phone_up(t)
    phone.location = (0.02, lerp(-0.42, -0.075, w), -0.33)
    phone.rotation_euler = (math.radians(lerp(-40, -8, w)), 0, math.radians(-4))
    phone.keyframe_insert("location", frame=f)
    phone.keyframe_insert("rotation_euler", frame=f)
    name = [n for tt, n in SCREEN_T if t >= tt][-1]
    for nm, o in screens.items():
        o.hide_render = nm != name
        o.keyframe_insert("hide_render", frame=f)
# left hand really holds the phone: wrist below-left behind it (IK), palm against the back, fingers reaching
# up-right and curling round the right edge, thumb along the left edge (Copy Rotation from a palm frame)
from mathutils import Matrix
grip = P.empty("Phone grip")                     # wrist position (IK target), in phone space
grip.parent = phone
grip.location = (-0.02, -0.075, -0.038)
_hb = me.rig.data.bones
_M = _hb["hand_l"].matrix_local.to_3x3()
_across = (_hb["index_01_l"].head_local - _hb["pinky_01_l"].head_local)
_t = (_M.transposed() @ _across)
_t.y = 0.0
_t.normalize()                                    # thumb side, in hand-bone space (orthogonal to the bone's Y)
_L = Matrix((_t, Vector((0, 1, 0)), _t.cross(Vector((0, 1, 0))))).transposed()
_F = Vector((0.72, 0.69, 0.0)).normalized()      # fingers: up-right across the phone's back
_T = Vector((-0.69, 0.72, 0.0)).normalized()     # thumb side: towards the left edge
_T = (_T - _F * _T.dot(_F)).normalized()
_G = Matrix((_T, _F, _T.cross(_F))).transposed()
palm = P.empty("Phone palm")
palm.parent = phone
palm.matrix_parent_inverse = Matrix.Identity(4)
palm.rotation_mode = "QUATERNION"
palm.rotation_quaternion = (_G @ _L.transposed()).to_quaternion()
_cr = me.rig.pose.bones["hand_l"].constraints.new("COPY_ROTATION")
_cr.target = palm
_cr.influence = 0.0
for a, b in ((32.8, 54.2), (79.3, 81.9), (92.6, 95.6)):
    for f_, v in ((fr(a + 0.2) - 8, 0.0), (fr(a + 0.5), 1.0), (fr(b - 0.4), 1.0), (fr(b - 0.4) + 8, 0.0)):
        _cr.influence = v
        _cr.keyframe_insert("influence", frame=f_)
_mem("reach_l")
for a, b in ((32.8, 54.2), (79.3, 81.9), (92.6, 95.6)):
    me.reach("l", fr(a + 0.2), fr(a + 0.5), grip, fr(b - 0.4))
# writing hand: right hand on the pen, moving across the page
pen_t = P.empty("Pen target")
_mem("pen")
for f in range(1, fr(2.2)):
    t = unwarp((f - 1) / FPS)
    pen_t.location = (0.06 - 0.12 * ((t * 0.9) % 1.0), ROWS[2] - 0.07, 0.77 + 0.004 * math.sin(t * 25))
    pen_t.keyframe_insert("location", frame=f)
me.reach("r", 1, 2, pen_t, fr(1.9))
pen.parent = pen_t
pen.location = (0.03, -0.02, 0.02)
# push: both hands on the desk end
push_t = P.empty("Push target")
push_t.parent = tdesk
push_t.location = (-2.4 + 0.72, 2.75, 0.8)
me.reach("r", fr(24.8), fr(25.0), push_t, fr(27.4))

_mem("lights")
# ================================================================== lights over time
for li in ceil_lights:
    for t_, e in ((0, 70), (20.45, 70), (20.5, 0)):
        li.data.energy = e
        li.data.keyframe_insert("energy", frame=fr(t_))
lamp_m.node_tree.nodes["Emission"].inputs["Strength"].default_value = 6.0
em = lamp_m.node_tree.nodes["Emission"].inputs["Strength"]
for t_, e in ((0, 6.0), (20.45, 6.0), (20.5, 0.05)):
    em.default_value = e
    em.keyframe_insert("default_value", frame=fr(t_))
for li in win_lights:
    for t_, e in ((0, 160), (20.5, 160), (21.0, 230)):
        li.data.energy = e
        li.data.keyframe_insert("energy", frame=fr(t_))
H_DIM = P.area_light((0, 0, RH - 0.3), (0, 0, 0), 0, 6.0, (0.5, 0.6, 0.85), name="Dark fill")
for t_, e in ((0, 0), (20.5, 0), (20.6, 90)):
    H_DIM.data.energy = e
    H_DIM.data.keyframe_insert("energy", frame=fr(t_))
# fire alarm: red strobe + red glow 63.8 - 79
bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"
red = P.area_light(ALARM + Vector((0.4, 0, 0)), (0, 0, 0.5), 0, 0.3, (1.0, 0.05, 0.03), name="Alarm glow")
st_in = strobe_m.node_tree.nodes["Emission"].inputs["Strength"]
f = fr(63.8)
red.data.keyframe_insert("energy", frame=f - 1)
st_in.keyframe_insert("default_value", frame=f - 1)
k = 0
while f < fr(80.0):
    on = k % 2 == 0
    red.data.energy = 900 if on else 0
    st_in.default_value = 40 if on else 0
    red.data.keyframe_insert("energy", frame=f)
    st_in.keyframe_insert("default_value", frame=f)
    k += 1
    f += 6
red.data.energy = 0
st_in.default_value = 0
red.data.keyframe_insert("energy", frame=f)
st_in.keyframe_insert("default_value", frame=f)
bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER"
# flashlights sweep across the ceiling (87.4 - 97)
for i, tl in enumerate(torches):
    for t_ in [86.0 + 0.25 * j for j in range(48)]:
        on = t_ > 87.3 + 0.6 * i
        tl.data.energy = 2500 if on else 0
        tl.data.keyframe_insert("energy", frame=fr(t_))
        sweep = math.sin((t_ - 87.3) * (0.9 + 0.3 * i) + i * 2)
        tgt = Vector((XR - 3.5, (0.5 if i else -1.5) + 2.4 * sweep, RH - 0.2 + 0.6 * math.cos(t_ * 0.7 + i)))
        tl.rotation_euler = (tgt - tl.location).to_track_quat("-Z", "Y").to_euler()
        tl.keyframe_insert("rotation_euler", frame=fr(t_))
# door: handle rattles (56.9 - 58.7), shakes on knocks (69.6 - 80)
handle_piv.keyframe_insert("rotation_euler", index=0, frame=fr(56.8))
f = fr(56.9)
k = 0
while f < fr(58.7):
    handle_piv.rotation_euler.x = math.radians(-38 if k % 2 == 0 else -4)
    handle_piv.keyframe_insert("rotation_euler", index=0, frame=f)
    k += 1
    f += 3
handle_piv.rotation_euler.x = 0
handle_piv.keyframe_insert("rotation_euler", index=0, frame=fr(58.8))
for f in range(fr(56.9), fr(81.0)):
    t = unwarp((f - 1) / FPS)
    a = 0.0
    if 56.9 < t < 58.7:
        a = 0.35 * abs(math.sin(t * 22))
    if 69.6 < t < 80.5:
        a = 0.6 * abs(math.sin(t * 13)) * (0.6 + 0.4 * math.sin(t * 2.1))
    hinge.rotation_euler.z = math.radians(a)
    hinge.keyframe_insert("rotation_euler", index=2, frame=f)

_mem("render_settings")
# ================================================================== render settings
sc.render.engine = "CYCLES"
sc.cycles.samples = int(os.environ.get("SAMPLES", "12"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 1
sc.cycles.transmission_bounces = 3
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
sc.cycles.adaptive_threshold = 0.05
sc.cycles.use_light_tree = True
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
sc.render.use_persistent_data = False             # 21 characters: keep only one copy in memory (OOM at 14 GB)
sc.render.use_simplify = True
sc.cycles.texture_limit_render = "1024"            # skin/clothes maps capped at 1K (picture is 960x540)
sc.cycles.texture_limit = "1024"
sc.render.simplify_subdivision_render = int(os.environ.get("SUBDIV", "0"))   # 540p cartoon: no subdivision (memory)
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = float(os.environ.get("EXPOSURE", "0.3"))
if sc.world is None:
    sc.world = bpy.data.worlds.new("World")
sc.world.color = (0.03, 0.035, 0.05)
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 93
if os.environ.get("OUTLINES", "none") == "hull":
    for ch in [sara, danial, kazemi, kian] + extras:
        C.hull_outlines(ch, thickness=0.003)
args = sys.argv
if "--memdbg" in args:
    import resource
    dg = bpy.context.evaluated_depsgraph_get()
    sc.frame_set(5)
    rows = []
    for o in sc.objects:
        if o.type == "MESH" and not o.hide_render:
            e = o.evaluated_get(dg)
            m = e.to_mesh()
            rows.append((len(m.polygons), o.name, [md.type for md in o.modifiers]))
            e.to_mesh_clear()
    rows.sort(reverse=True)
    print("TOTAL faces", sum(r[0] for r in rows), "objects", len(rows))
    for r in rows[:25]:
        print("MESH", r)
    imgs = sorted(((i.size[0] * i.size[1], i.name) for i in bpy.data.images), reverse=True)
    print("IMAGES", len(imgs), "MPix", sum(a for a, _ in imgs) / 1e6, imgs[:8])
    print("RSS MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, flush=True)
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"r_{f:04d}.jpg")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "scene.blend"))
if "--render" in args:
    i = args.index("--render")
    if i + 1 < len(args) and "-" in args[i + 1]:
        a, b = args[i + 1].split("-")
        sc.frame_start, sc.frame_end = int(a), int(b)
    os.makedirs(os.path.join(HERE, "frames"), exist_ok=True)
    sc.render.filepath = os.path.join(HERE, "frames", "f_")
    sc.frame_step = 2
    sc.render.use_overwrite = False
    sc.render.use_placeholder = True
    bpy.ops.render.render(animation=True)
