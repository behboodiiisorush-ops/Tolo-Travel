"""«پیامِ کیان ۲» — POV کیان: the boys' toilet, the corridor, the classroom door from outside (studio cast, 16:9).

    ../cast/bpy.sh scene2.py --still 30,250,...      -> test/r_XXXX.jpg
    ../cast/bpy.sh scene2.py --render a-b            -> frames/f_XXXX.jpg (skips frames already there)
Layout (m): corridor x -1.5..1.5, y -14..6 (h 3). Class 104 door on the +x wall at y=3 (the door of part 1, outside).
Fire-alarm pull station on the -x wall at y=1.6. Toilet room x -7..-1.5, y -13..-7, entrance on the corridor's -x wall
at y=-10. Three stalls on the west wall (fronts at x=-5.6), Kian hides in the middle one (y=-10.4). Sinks on the north wall.
"""
import bpy, sys, os, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.join(HERE, "..", "studio")
sys.path.insert(0, HERE)
sys.path.insert(0, STUDIO)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import characters as C  # noqa: E402
import pov             # noqa: E402
import props as P      # noqa: E402
from caps2 import LINES, END, speaking  # noqa: E402

FPS = 24
N = int(END * FPS)
sc = bpy.context.scene
TEX = os.path.join(HERE, "textures")
RH = 3.0


def fr(t):
    return int(round(t * FPS)) + 1


def seg(t, a, b):
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def lerp(a, b, u):
    return a + (b - a) * u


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


def along(path, t, t0, t1, lin=False):
    """position, facing, moving, s along a path between t0 and t1"""
    x = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
    u = x if lin else x * x * (3 - 2 * x)
    s = u * path.L
    return path.at(s), path.facing(s), (1.0 if t0 < t < t1 else 0.0), s


# ================================================================== materials
wall_m = P.grime(P.mat("Wall paint", (0.86, 0.83, 0.74), 0.85), 5, 0.85, 0.1, 0.01)
wall_low = P.mat("Wall lower", (0.42, 0.55, 0.52), 0.6)
floor_m = P.grime(P.mat("Floor tiles", (0.62, 0.58, 0.52), 0.45), 8, 0.8, 0.15, 0.01)
ceil_m = P.mat("Ceiling", (0.9, 0.9, 0.88), 0.9)
tile_m = P.grime(P.mat("Wall tiles", (0.78, 0.86, 0.88), 0.25), 6, 0.85, 0.1, 0.01)
wc_floor = P.grime(P.mat("WC floor", (0.5, 0.52, 0.55), 0.35), 8, 0.75, 0.15, 0.01)
stall_m = P.mat("Stall panels", (0.32, 0.45, 0.62), 0.45)
porcelain = P.mat("Porcelain", (0.95, 0.95, 0.94), 0.12)
metal = P.mat("Metal", (0.62, 0.64, 0.66), 0.25, 0.9)
dark_metal = P.mat("Dark metal", (0.25, 0.27, 0.3), 0.35, 0.8)
trim = P.mat("Trim", (0.95, 0.95, 0.93), 0.5)
door_m = P.mat("Door", (0.48, 0.32, 0.2), 0.55)
dark = P.mat("Dark", (0.08, 0.08, 0.09), 0.5)
frost = P.mat("Frosted glass", (0.9, 0.93, 0.95), 0.35, trans=1.0)
red_m = P.mat("Alarm red", (0.8, 0.05, 0.05), 0.4)
board_m = P.mat("Notice board", (0.6, 0.45, 0.3), 0.8)

# ================================================================== corridor
CXL, CXR, CYB, CYF = -1.5, 1.5, -14.0, 6.0
P.box((0, -4, -0.05), (3.4, 20.4, 0.1), floor_m, "Corridor floor")
P.box((0, -4, RH + 0.05), (3.4, 20.4, 0.1), ceil_m, "Corridor ceiling")
P.box((0, CYF + 0.1, RH / 2), (3.4, 0.2, RH), wall_m, "Corridor end wall")
P.box((0, CYB - 0.1, RH / 2), (3.4, 0.2, RH), wall_m, "Corridor back wall")
# windows high on the end wall (daylight)
P.box((0, CYF - 0.005, 2.3), (1.8, 0.01, 0.8), P.emit("End window", (0.85, 0.9, 1.0), 3.0), "End window")
DOOR_Y, DOOR_W, DOOR_H = 3.0, 1.0, 2.15
WC_Y, WC_W = -10.0, 1.1


def wall_with_holes(x, holes, name, m=wall_m):
    """vertical wall along y at x, holes = [(yc, w, h)]"""
    ys = [CYB] + sum([[y - w / 2, y + w / 2] for y, w, h in sorted(holes)], []) + [CYF]
    sgn = 1 if x > 0 else -1
    for i in range(0, len(ys), 2):
        a, b = ys[i], ys[i + 1]
        if b - a > 0.01:
            P.box((x + 0.1 * sgn, (a + b) / 2, RH / 2), (0.2, b - a, RH), m, name)
    for y, w, h in holes:
        P.box((x + 0.1 * sgn, y, (h + RH) / 2), (0.2, w, RH - h), m, name + " over")
        # dado under
    for i in range(0, len(ys), 2):
        a, b = ys[i], ys[i + 1]
        if b - a > 0.01:
            P.box((x - 0.005 * sgn, (a + b) / 2, 0.5), (0.01, b - a, 1.0), wall_low, "Dado")


wall_with_holes(CXR, [(DOOR_Y, DOOR_W, DOOR_H)], "Corridor right wall")
wall_with_holes(CXL, [(WC_Y, WC_W, 2.2)], "Corridor left wall")


def closed_door(x, y, plate):
    sgn = 1 if x > 0 else -1
    P.box((x + 0.02 * sgn, y, DOOR_H / 2), (0.05, DOOR_W - 0.02, DOOR_H), door_m, "Other door")
    P.box((x - 0.005 * sgn, y, 1.35), (0.02, 0.5, 0.8), frost, "Other door glass")
    P.box((x - 0.04 * sgn, y + 0.36, 1.02), (0.06, 0.13, 0.022), dark_metal, "Other handle")
    for side in (-1, 1):
        P.box((x - 0.01 * sgn, y + side * (DOOR_W / 2 + 0.03), DOOR_H / 2), (0.04, 0.06, DOOR_H), trim, "Door frame")
    P.box((x - 0.01 * sgn, y, DOOR_H + 0.03), (0.04, DOOR_W + 0.12, 0.06), trim, "Door frame")
    pm = P.image(plate, os.path.join(TEX, plate + ".png"))
    P.plane((x - 0.02 * sgn, y - 0.95, 1.75), (0.4, 0.2), pm, (math.radians(90), 0, math.radians(90 * sgn)), "Plate")


closed_door(CXR, -4.0, "plate103")
closed_door(CXL, -1.0, "plate102")
closed_door(CXL, -6.5, "plate101")
# notice boards, bench
for x, y in ((CXL, 2.5), (CXR, -8.0), (CXR, 0.0)):
    sgn = 1 if x > 0 else -1
    P.box((x - 0.02 * sgn, y, 1.55), (0.03, 1.2, 0.8), board_m, "Notice board")
    for k in range(3):
        P.box((x - 0.04 * sgn, y - 0.35 + k * 0.35, 1.55 + 0.1 * (k % 2)), (0.01, 0.22, 0.3), trim, "Paper")
P.box((CXR - 0.25, -1.6, 0.42), (0.35, 1.6, 0.05), P.mat("Bench", (0.5, 0.35, 0.2), 0.6), "Bench")
wcm = P.image("WC sign", os.path.join(TEX, "wc.png"))
P.plane((CXL + 0.02, WC_Y + 1.0, 2.0), (0.4, 0.2), wcm, (math.radians(90), 0, math.radians(-90)), "WC sign")

# ---------------------------------------------------------------- class 104 door (the door of part 1, from outside)
hinge = P.empty("Door hinge", (CXR + 0.06, DOOR_Y - DOOR_W / 2, 0))
hinge.rotation_mode = "XYZ"
dparts = [P.box((CXR + 0.06, DOOR_Y, 0.42), (0.05, DOOR_W - 0.04, 0.82), door_m, "Door low"),
          P.box((CXR + 0.06, DOOR_Y, 1.95), (0.05, DOOR_W - 0.04, 0.4), door_m, "Door top"),
          P.box((CXR + 0.06, DOOR_Y - 0.36, 1.34), (0.05, 0.24, 0.82), door_m, "Door side"),
          P.box((CXR + 0.06, DOOR_Y + 0.36, 1.34), (0.05, 0.24, 0.82), door_m, "Door side"),
          P.box((CXR + 0.06, DOOR_Y, 1.34), (0.02, 0.5, 0.82), frost, "Door glass")]
HANDLE = Vector((CXR - 0.03, DOOR_Y + 0.33, 1.02))
handle_piv = P.empty("Handle pivot", (CXR + 0.03, DOOR_Y + 0.38, 1.02))
handle_piv.rotation_mode = "XYZ"
hp = [P.cyl((CXR + 0.03, DOOR_Y + 0.38, 1.02), (CXR - 0.03, DOOR_Y + 0.38, 1.02), 0.012, dark_metal, "Handle neck"),
      P.box((CXR - 0.035, DOOR_Y + 0.32, 1.02), (0.02, 0.13, 0.022), dark_metal, "Handle lever")]
for o in hp:
    P.parent_keep(o, handle_piv)
P.parent_keep(handle_piv, hinge)
for o in dparts:
    P.parent_keep(o, hinge)
for side in (-1, 1):
    P.box((CXR - 0.01, DOOR_Y + side * (DOOR_W / 2 + 0.03), DOOR_H / 2), (0.04, 0.06, DOOR_H), trim, "Door frame")
P.box((CXR - 0.01, DOOR_Y, DOOR_H + 0.03), (0.04, DOOR_W + 0.12, 0.06), trim, "Door frame")
pm = P.image("plate104", os.path.join(TEX, "plate104.png"))
P.plane((CXR - 0.02, DOOR_Y - 0.95, 1.75), (0.4, 0.2), pm, (math.radians(90), 0, math.radians(90)), "Plate")
# the dark classroom behind it (only seen as a glow through the frosted glass); the teacher's desk against the door
P.box((4.0, 3.0, -0.05), (5.0, 6.0, 0.1), floor_m, "Class floor")
P.box((4.0, 3.0, RH + 0.05), (5.0, 6.0, 0.1), ceil_m, "Class ceiling")
P.box((6.6, 3.0, RH / 2), (0.2, 6.0, RH), wall_m, "Class far wall")
P.box((4.11, 6.1, RH / 2), (4.78, 0.2, RH), wall_m, "Class side wall")
P.box((4.11, -0.1, RH / 2), (4.78, 0.2, RH), wall_m, "Class side wall")
P.box((CXR + 0.45, DOOR_Y, 0.78), (0.75, 1.5, 0.05), door_m, "Teacher desk top")
P.box((CXR + 0.45, DOOR_Y, 0.4), (0.7, 1.45, 0.7), door_m, "Teacher desk")
class_glow = P.area_light((5.0, 3.0, 2.0), (2.0, 3.0, 1.0), 60, 2.0, (0.55, 0.65, 0.9), name="Class window glow")

# ---------------------------------------------------------------- fire alarm: pull station + two bells
PULL = Vector((CXL + 0.04, 1.6, 1.3))
P.box(PULL, (0.06, 0.16, 0.2), red_m, "Pull station", bevel=0.01)
pullm = P.image("Pull label", os.path.join(TEX, "pull.png"))
P.plane(PULL + Vector((0.035, 0, 0)), (0.14, 0.14), pullm, (math.radians(90), 0, math.radians(-90)), "Pull label")
pull_lever = P.box(PULL + Vector((0.05, 0, -0.02)), (0.03, 0.08, 0.04), P.mat("Lever white", (0.95, 0.95, 0.95), 0.4), "Pull lever")
strobe_m = P.emit("Strobe", (1.0, 0.1, 0.08), 0.0)
BELLS = [Vector((CXL + 0.06, 0.6, 2.45)), Vector((CXR - 0.06, -2.5, 2.45)), Vector((CXL + 0.06, -8.0, 2.45))]
for b in BELLS:
    P.cyl(b, b + Vector((0.08 if b.x < 0 else -0.08, 0, 0)), 0.1, red_m, "Fire bell", 24)
    P.box(b + Vector((0.05 if b.x < 0 else -0.05, 0, -0.17)), (0.06, 0.12, 0.06), strobe_m, "Fire strobe")

# ---------------------------------------------------------------- corridor lights
lamp_m = P.emit("Fluorescent", (1.0, 0.98, 0.92), 6.0)
hall_lights = []
for y in (-11.5, -7.0, -2.5, 2.0):
    P.box((0, y, RH - 0.02), (0.3, 1.2, 0.04), lamp_m, "Lamp")
    hall_lights.append(P.area_light((0, y, RH - 0.06), (0, y, 0), 110, 0.35, (1.0, 0.96, 0.88), size_y=1.2, name="Hall light"))

# ================================================================== toilet room
WX0, WX1, WY0, WY1 = -7.0, CXL, -13.0, -7.0
P.box(((WX0 + WX1) / 2, (WY0 + WY1) / 2, -0.04), (WX1 - WX0, WY1 - WY0, 0.08), wc_floor, "WC floor")
P.box(((WX0 + WX1) / 2, (WY0 + WY1) / 2, RH + 0.05), (WX1 - WX0, WY1 - WY0, 0.1), ceil_m, "WC ceiling")
P.box(((WX0 + WX1) / 2, WY1 + 0.1, RH / 2), (WX1 - WX0 + 0.2, 0.2, RH), tile_m, "WC north wall")
P.box(((WX0 + WX1) / 2, WY0 - 0.1, RH / 2), (WX1 - WX0 + 0.2, 0.2, RH), tile_m, "WC south wall")
P.box((WX0 - 0.1, (WY0 + WY1) / 2, RH / 2), (0.2, WY1 - WY0, RH), tile_m, "WC west wall")
# tile surface on the corridor wall's inner side
P.box((WX1 - 0.205, (WY0 + WC_Y - WC_W / 2) / 2, RH / 2), (0.01, WC_Y - WC_W / 2 - WY0, RH), tile_m, "WC east tiles")
P.box((WX1 - 0.205, (WY1 + WC_Y + WC_W / 2) / 2, RH / 2), (0.01, WY1 - WC_Y - WC_W / 2, RH), tile_m, "WC east tiles")
# high frosted window on the south wall (daylight)
P.box((-3.5, WY0 + 0.005, 2.35), (1.4, 0.01, 0.5), P.emit("WC window", (0.85, 0.9, 1.0), 2.5), "WC window")
P.area_light((-3.5, WY0 + 0.3, 2.35), (-3.5, -9.0, 0.5), 120, 1.4, (0.85, 0.9, 1.0), size_y=0.5, name="WC window light")
# sinks on the north wall
SINK_X = (-4.6, -3.6, -2.6)
for x in SINK_X:
    P.box((x, WY1 - 0.25, 0.82), (0.55, 0.45, 0.14), porcelain, "Sink", bevel=0.04)
    P.box((x, WY1 - 0.25, 0.9), (0.42, 0.32, 0.02), P.mat("Basin", (0.82, 0.84, 0.85), 0.1), "Basin")
    P.cyl((x, WY1 - 0.06, 0.92), (x, WY1 - 0.06, 1.05), 0.018, metal, "Tap")
    P.cyl((x, WY1 - 0.06, 1.05), (x, WY1 - 0.2, 1.03), 0.014, metal, "Spout")
    P.cyl((x, WY1 - 0.25, 0.0), (x, WY1 - 0.25, 0.75), 0.05, porcelain, "Sink foot")
P.box((-1.95, WY1 - 0.08, 1.2), (0.3, 0.14, 0.4), P.mat("Hand dryer", (0.85, 0.85, 0.86), 0.3), "Hand dryer", bevel=0.03)
P.box((-5.5, WY1 - 0.06, 1.3), (0.22, 0.1, 0.3), P.mat("Soap", (0.9, 0.9, 0.9), 0.3), "Soap box", bevel=0.02)
# stalls along the west wall: partitions at y=-12.5, -11.1, -9.7, -8.3; fronts at x=-5.6
STALL_YC = (-11.8, -10.4, -9.0)
SX = -5.6
PZ0, PZ1 = 0.15, 2.0
for y in (-12.5, -11.1, -9.7, -8.3):
    P.box(((WX0 + SX) / 2, y, (PZ0 + PZ1) / 2), (SX - WX0, 0.04, PZ1 - PZ0), stall_m, "Stall partition")
DW = 0.72
stall_doors = []
for yc in STALL_YC:
    # front panels on both sides of the door
    for a, b in ((yc - 0.7, yc - DW / 2), (yc + DW / 2, yc + 0.7)):
        P.box((SX, (a + b) / 2, (PZ0 + PZ1) / 2), (0.04, b - a - 0.01, PZ1 - PZ0), stall_m, "Stall front")
    # toilet
    P.box((WX0 + 0.12, yc, 0.75), (0.18, 0.5, 0.38), porcelain, "Cistern", bevel=0.03)
    P.cyl((WX0 + 0.45, yc, 0.0), (WX0 + 0.45, yc, 0.36), 0.17, porcelain, "Toilet base", 24)
    P.cyl((WX0 + 0.5, yc, 0.36), (WX0 + 0.5, yc, 0.42), 0.22, porcelain, "Toilet rim", 24)
    P.cyl((WX0 + 0.5, yc, 0.42), (WX0 + 0.5, yc, 0.435), 0.2, P.mat("Seat", (0.9, 0.9, 0.88), 0.3), "Seat", 24)
    P.cyl((WX0 + 0.02, yc + 0.35, 0.9), (WX0 + 0.14, yc + 0.35, 0.9), 0.06, P.mat("Paper roll", (0.97, 0.97, 0.95), 0.9), "Paper roll")
    # door: hinge at the +y edge, the leaf runs toward -y; opens inward (negative rotation)
    h = P.empty("Stall hinge", (SX, yc + DW / 2, 0))
    h.rotation_mode = "XYZ"
    leaf = P.box((SX, yc, (PZ0 + PZ1) / 2), (0.035, DW - 0.02, PZ1 - PZ0), stall_m, "Stall door")
    lock_ = P.box((SX - 0.03, yc - DW / 2 + 0.07, 1.0), (0.03, 0.06, 0.04), metal, "Stall latch")
    P.parent_keep(leaf, h)
    P.parent_keep(lock_, h)
    stall_doors.append(h)
MID = stall_doors[1]
MYC = STALL_YC[1]
TOILET_P = Vector((WX0 + 0.5, MYC, 0))
wc_lights = [P.area_light((-4.2, -9.0, RH - 0.06), (-4.2, -9.0, 0), 140, 1.2, (1.0, 0.97, 0.9), name="WC light"),
             P.area_light((-4.2, -12.0, RH - 0.06), (-4.2, -12.0, 0), 90, 1.2, (1.0, 0.97, 0.9), name="WC light"),
             P.area_light((-6.3, MYC, PZ1 + 0.6), (-6.3, MYC, 0), 25, 0.6, (1.0, 0.97, 0.9), name="Stall fill")]
for y in (-9.0, -12.0):
    P.box((-4.2, y, RH - 0.02), (1.2, 0.3, 0.04), lamp_m, "Lamp")

# ================================================================== cast
me = pov.POV("kian", name="Kian")
man = C.spawn("intruder", name="Man")

# ---------------------------------------------------------------- paths
SINK_P = Vector((-3.6, WY1 - 0.62, 0))
P_IN = Path([(0.0, -4.6), (0.0, -9.2), (-1.4, -10.0), (-2.9, -9.0), (SINK_P.x, SINK_P.y)])
P_STALL = Path([(-3.25, -8.35), (-4.4, -10.2), (-5.4, MYC), (-6.15, MYC)])
P_OUT = Path([(-6.15, MYC), (-4.9, MYC), (-2.5, -10.0), (-0.5, -9.0), (0.0, -6.0), (0.0, 1.6), (0.72, DOOR_Y)])
KD = Vector((0.72, DOOR_Y, 0))           # Kian in front of the door
KB = Vector((CXR - 0.55, DOOR_Y + 0.05, 0))    # close enough to bang on it
P_DRAG = Path([(KB.x, KB.y), (0.35, 2.0), (0.0, 0.3), (0.0, -7.5)])
FLOOR_PH = Vector((CXR - 0.32, DOOR_Y + 0.42, 0.012))
M_IN = Path([(0.0, -5.0), (0.0, -9.2), (-1.4, -10.0), (-3.6, -10.3), (-5.05, MYC)])
MAN_DOOR = Vector((-5.0, MYC, 0))
MS = Vector((0.95, 2.2, 0))              # man beside Kian at the door
M_ALARM = Path([(MS.x, MS.y), (-0.3, 1.9), (CXL + 0.42, PULL.y)])
M_BACK = Path([(CXL + 0.42, PULL.y), (0.0, 2.3), (0.4, 2.45)])
MB = Vector((0.4, 2.45, 0))


def look(frm, eye_z, tgt, base):
    d = Vector((tgt[0] - frm[0], tgt[1] - frm[1], 0))
    return unwrap(facing_of(d), base), math.degrees(math.atan2(tgt[2] - eye_z, max(0.05, d.length)))


def blend_keys(t, keys, hs):
    """keys: [(time, name, dur)] -> (hd, pt) eased between named head targets"""
    hd, pt = hs[keys[0][1]]
    for i, k in enumerate(keys):
        tk, name = k[0], k[1]
        du = k[2] if len(k) > 2 else 0.5
        if t >= tk:
            prev = (hd, pt)
            u = seg(t, tk, tk + du)
            hd, pt = lerp(prev[0], hs[name][0], u), lerp(prev[1], hs[name][1], u)
    return hd, pt


def man_head(t):
    return man.rig.location + Vector((0, 0, 1.68))


def kian_state(t):
    st = dict(arms="rest")
    rl = 0.0
    # ---- 0 - 7.4: walk to the sinks (glance back at the classroom at the start)
    if t < 7.4:
        pos, fc, mv, s = along(P_IN, t, -0.3, 7.4)
        st.update(walk=mv, phase=s / 0.62 * math.pi)
        hd, pt = fc, -6
        if t < 2.2:
            u = seg(t, 0.2, 0.9) * (1 - seg(t, 1.5, 2.2))
            hd = fc + 150 * u
            pt = -6 + 4 * u
        if t > 6.6:
            pt = lerp(-6, -40, seg(t, 6.6, 7.4))
        return pos, fc, st, hd, pt, rl
    # ---- 7.4 - 13.6: at the sink, the first bang, a step toward the doorway
    if t < 13.75:
        pos, fc = SINK_P.copy(), 0.0
        st.update(arms="desk")
        hs = {"sink": (0, -48), "door": look(SINK_P, 1.5, (-1.4, -10.0, 1.4), 0), "sound": (-120, 2)}
        hd, pt = blend_keys(t, [(7.4, "sink"), (9.05, "door", 0.3), (10.9, "sound", 0.8)], hs)
        if t > 9.0:
            rl = 2.5 * math.sin((t - 9.0) * 30) * math.exp(-(t - 9.0) * 5)
            st["arms"] = "rest"
        if t > 11.6:                         # two careful steps toward the doorway
            p2 = Vector((-3.25, -8.35, 0))
            u = seg(t, 11.6, 13.2)
            pos = SINK_P.lerp(p2, u)
            fc = lerp(0, facing_of(p2 - SINK_P), seg(t, 11.6, 11.9))
            st.update(walk=1.0 if 11.6 < t < 13.2 else 0.0, phase=u * 3.2 * math.pi)
            hd2, pt2 = look(pos, 1.5, (-1.4, -10.0, 1.5), fc)
            hd, pt = lerp(hd, hd2, seg(t, 11.6, 12.2)), lerp(pt, pt2, seg(t, 11.6, 12.2))
        return pos, fc, st, hd, pt, rl
    # ---- 13.6 - 15.2: second bang, run into the middle stall
    if t < 15.15:
        pos, fc, mv, s = along(P_STALL, t, 13.75, 15.15)
        st.update(run=0.6 * mv, phase=s / 0.7 * math.pi)
        hd, pt = fc, -8
        rl = 3 * math.sin((t - 13.6) * 28) * math.exp(-(t - 13.6) * 4)
        return pos, fc, st, hd, pt, rl
    # ---- 15.2 - 16.9: turn round, pull the door shut, climb onto the toilet
    if t < 16.9:
        p0 = Vector((-6.15, MYC, 0))
        fc = lerp(90, -90 if False else 270, seg(t, 15.15, 15.55))     # turn to face the door (+x)
        fc = unwrap(fc, 270)
        pos = p0
        st.update(arms="rest")
        hd, pt = fc, -10
        if t > 15.9:                          # climb: up onto the rim
            u = seg(t, 15.9, 16.8)
            pos = p0.lerp(Vector((TOILET_P.x + 0.08, MYC, 0)), u)
            st.update(z_extra=0.43 * u, crouch=0.7 * u, walk=1.0 if t < 16.6 else 0.0, phase=u * 2 * math.pi)
            pt = -10 - 25 * math.sin(u * math.pi)
        return pos, fc, st, hd, pt, rl
    # ---- 16.9 - 47.6: crouched on the toilet
    if t < 47.6:
        pos = Vector((TOILET_P.x + 0.08, MYC, 0))
        fc = 270.0
        st.update(z_extra=0.43, crouch=0.7)
        eye = 0.43 + 1.05
        hs = {"door": (270, -4), "gap": (272, -42), "ceil": (255, 38), "phone": (272, -30), "latch": (262, -14),
              "man": look(pos, eye, (MAN_DOOR.x, MAN_DOOR.y, 1.68), 270), "manlow": look(pos, eye, (MAN_DOOR.x, MAN_DOOR.y, 1.2), 270)}
        keys = [(16.9, "door"), (18.8, "ceil", 0.8), (24.6, "door"), (25.6, "phone"), (33.3, "door"), (34.3, "gap", 0.7),
                (36.9, "latch", 0.4), (37.75, "man", 0.2), (40.0, "manlow"), (43.2, "man"), (45.0, "manlow"), (47.0, "man")]
        hd, pt = blend_keys(t, keys, hs)
        hd += 0.7 * math.sin(t * 1.7) + 0.3 * math.sin(t * 3.1)
        pt += 0.5 * math.sin(t * 2.3)
        if t > 37.7:
            rl = 3.5 * math.sin((t - 37.7) * 26) * math.exp(-(t - 37.7) * 3)
            st["crouch"] = 0.7 - 0.15 * seg(t, 37.7, 38.2)
        if 40.2 < t < 42.9:                   # hands up, pleading
            st.update(arms="reach", reach=35 * seg(t, 40.2, 40.6) * (1 - seg(t, 42.5, 42.9)))
        return pos, fc, st, hd, pt, rl
    # ---- 47.6 - 61: down from the toilet, marched along the corridor to the class door
    if t < 61.0:
        if t < 48.6:
            u = seg(t, 47.6, 48.5)
            pos = Vector((TOILET_P.x + 0.08, MYC, 0)).lerp(Vector((-6.15, MYC, 0)), u)
            st.update(z_extra=0.43 * (1 - u), crouch=0.55 * (1 - u), walk=1.0, phase=u * 2 * math.pi)
            fc = 270.0
            hd, pt = look(pos, 1.5, (MAN_DOOR.x, MAN_DOOR.y, 1.68), fc)
            return pos, fc, st, hd, pt, rl
        pos, fc, mv, s = along(P_OUT, t, 48.6, 60.8, lin=False)
        fc = unwrap(fc, 270)
        st.update(walk=mv, phase=s / 0.6 * math.pi)
        hd, pt = fc, -12
        g = seg(t, 49.6, 50.3) * (1 - seg(t, 50.9, 51.6))        # glance back at the man
        hd = fc + 140 * g
        pt = -12 + 14 * g
        if t > 59.6:
            hd = lerp(hd, unwrap(270, fc), seg(t, 59.6, 60.8))
            pt = lerp(pt, -2, seg(t, 59.6, 60.8))
        return pos, fc, st, hd, pt, rl
    # ---- 61 - 104.3: at the door
    if t < 104.3:
        pos = KD.copy()
        fc = 270.0
        if t > 76.4:
            pos = KD.lerp(KB, seg(t, 76.4, 77.0))
            st.update(walk=1.0 if t < 77.0 else 0.0, phase=t * 6)
        eye = 1.5
        hs = {"door": (270, 0), "glass": look(pos, eye, (CXR, DOOR_Y, 1.4), 270), "handle": look(pos, eye, HANDLE, 270),
              "alarm": look(KD, eye, PULL, 270), "bell": look(KD, eye, BELLS[0], 270),
              "man": look(pos, eye, (MB.x, MB.y, 1.7), 270), "manS": look(KD, eye, (MS.x, MS.y, 1.7), 270),
              "pocket": (255, -72), "floor": look(KB, eye, FLOOR_PH, 270), "down": (285, -35), "fists": look(KB, eye, (CXR, DOOR_Y, 1.3), 270)}
        keys = [(61.0, "door"), (61.4, "handle", 0.4), (63.5, "manS", 0.4), (64.8, "alarm", 1.2), (67.2, "bell", 0.5),
                (68.6, "alarm", 0.4), (70.2, "man", 1.2), (72.4, "door", 0.8), (74.0, "man", 0.4), (76.0, "glass", 0.4), (77.0, "fists", 0.4),
                (83.0, "glass", 0.4), (87.2, "man", 0.25), (88.3, "glass", 0.3), (89.0, "pocket", 0.35), (93.3, "glass", 0.4),
                (96.4, "glass"), (99.6, "man", 0.4), (102.2, "door", 0.2), (102.7, "man", 0.3), (103.5, "down", 0.25)]
        hd, pt = blend_keys(t, keys, hs)
        hd += 0.6 * math.sin(t * 1.9)
        pt += 0.4 * math.sin(t * 2.6)
        if 77.0 < t < 82.9 or 88.6 < t < 89.1:
            st.update(arms="bang")
            rl = 0.8 * math.sin(t * 13)
        if 102.2 < t < 104.3:
            rl = 3.0 * math.sin((t - 102.2) * 24) * math.exp(-(t - 102.2) * 2)
            pos = pos + Vector((-0.12, -0.08, 0)) * seg(t, 102.2, 102.6)
        return pos, fc, st, hd, pt, rl
    # ---- 104.3 - end: dragged away backwards, eyes on the door and the phone on the floor
    pos, _, mv, s = along(P_DRAG, t, 104.3, 114.0, lin=True)
    pos = pos + Vector((-0.12, -0.08, 0))
    fc = unwrap(facing_of(Vector((CXR, DOOR_Y, 0)) - pos), 270)
    st.update(walk=1.0, phase=-s / 0.55 * math.pi)
    hs = {"phone": look(pos, 1.5, FLOOR_PH + Vector((0, 0.32, 0)), fc), "glass": look(pos, 1.5, (CXR, DOOR_Y, 1.4), fc)}
    hd, pt = blend_keys(t, [(104.3, "phone", 0.6), (106.8, "glass", 0.4), (108.7, "phone", 0.6), (110.6, "glass", 0.8)], hs)
    hd2, pt2 = look(pos, 1.5, FLOOR_PH, fc)
    rl = 2.0 * math.sin(t * 9)
    return pos, fc, st, hd, pt, rl


def man_state(t):
    st = dict(arms="rest")
    la = None
    if t < 30.4:
        return Vector((0, 40, 0)), 0.0, st, None
    if t < 34.5:
        pos, fc, mv, s = along(M_IN, t, 30.4, 34.5)
        st.update(walk=mv, phase=s / 0.7 * math.pi)
        return pos, fc, st, None
    kian_head = me.rig.location + Vector((0, 0, 1.45))
    if t < 47.6:
        pos, fc = MAN_DOOR.copy(), 90.0
        if 37.4 < t < 38.2:                       # kicks the door in (shoves it)
            st.update(arms="push", walk=0.6, phase=t * 9)
        la = Vector((TOILET_P.x, MYC, 1.5))
        if 38.6 < t < 39.7 or 43.4 < t < 44.7:
            st.update(arms="reach", reach=55)
        return pos, fc, st, la
    if t < 61.0:
        if t < 48.6:
            pos = MAN_DOOR.lerp(Vector((-4.75, MYC - 0.35, 0)), seg(t, 47.6, 48.4))
            st.update(arms="reach", reach=65, walk=1.0, phase=t * 6)
            return pos, 90.0, st, kian_head
        _, _, _, s = along(P_OUT, t, 48.6, 60.8)
        s2 = max(0.0, s - 1.0)
        pos = P_OUT.at(s2) + Vector((0.25, -0.2, 0)) * 0
        fc = P_OUT.facing(s2)
        st.update(walk=1.0 if 48.6 < t < 60.6 else 0.0, phase=s2 / 0.7 * math.pi, arms="reach", reach=45)
        if t > 59.6:
            u = seg(t, 59.6, 61.0)
            pos = pos.lerp(MS, u)
        return pos, fc, st, kian_head
    if t < 64.7:
        st.update(arms="reach" if 61.3 < t < 63.5 else "rest", reach=58)
        return MS.copy(), 270.0 + 20, st, HANDLE
    if t < 66.6:
        pos, fc, mv, s = along(M_ALARM, t, 64.7, 66.6)
        st.update(walk=mv, phase=s / 0.7 * math.pi)
        return pos, fc, st, None
    if t < 70.0:
        pos = Vector((CXL + 0.42, PULL.y, 0))
        st.update(arms="reach" if t < 67.4 else "rest", reach=75)
        fc = 90.0 if t < 67.4 else lerp(90, unwrap(facing_of(KD - pos), 90), seg(t, 67.4, 67.9))
        return pos, fc, st, (PULL if t < 67.4 else kian_head)
    if t < 72.0:
        pos, fc, mv, s = along(M_BACK, t, 70.0, 72.0)
        st.update(walk=mv, phase=s / 0.7 * math.pi)
        return pos, fc, st, None
    if t < 104.3:
        pos, fc = MB.copy(), facing_of(KD - MB)
        la = kian_head
        if t > 87.0:                               # steps right behind Kian, hand on his back
            pos = MB.lerp(Vector((0.45, 2.55, 0)), seg(t, 87.0, 87.5))
            st.update(arms="reach", reach=22)
        if 87.0 < t < 87.5:
            st.update(walk=1.0, phase=t * 7)
        if t > 102.2:                              # grabs him
            st.update(arms="reach", reach=70)
        return pos, fc, st, la
    pos, _, _, s = along(P_DRAG, t, 104.3, 114.0, lin=True)
    pos = pos + Vector((-0.35, -0.75, 0))
    fc = 180.0
    st.update(walk=1.0, phase=s / 0.7 * math.pi, arms="reach", reach=40)
    return pos, fc, st, None


# phone in Kian's hand (parented to the camera; screens switched by visibility)
ph_dark = P.mat("Phone dark", (0.06, 0.06, 0.07), 0.3)
phone = P.empty("Phone", (0, 0, 0))
ph_body = P.box((0, 0, 0), (0.072, 0.15, 0.008), ph_dark, "Phone body", bevel=0.006)
P.parent_keep(ph_body, phone)
SCR = ("ph_lock", "ph_msg1", "ph_msg2", "ph_silent", "ph_t0", "ph_t1", "ph_t2", "ph_t3")
screens = {}
for nm in SCR:
    m = P.image(nm, os.path.join(TEX, nm + ".png"), strength=1.6)
    o = P.plane((0, 0, 0.0045), (0.066, 0.138), m, (0, 0, 0), nm)
    P.parent_keep(o, phone)
    screens[nm] = o
SCREEN_T = [(0, "ph_lock"), (26.2, "ph_msg1"), (27.6, "ph_msg2"), (31.0, "ph_silent"), (89.0, "ph_t0"), (90.0, "ph_t1"),
            (91.2, "ph_t2"), (92.6, "ph_t3")]
PH_WIN = ((25.8, 33.4), (89.0, 93.4))


def phone_up(t):
    w = 0.0
    for a, b in PH_WIN:
        w = max(w, seg(t, a, a + 0.5) * (1 - seg(t, b - 0.5, b)))
    return w


# the same phone, dropped on the floor by the door
floor_ph = P.empty("Floor phone", (FLOOR_PH.x, FLOOR_PH.y, 0.85))
floor_ph.rotation_mode = "XYZ"
fb = P.box((0, 0, 0), (0.072, 0.15, 0.008), ph_dark, "Floor phone body", bevel=0.006)
fb.parent = floor_ph
fscreens = {}
for nm in ("ph_f0", "ph_f1", "ph_f2"):
    m = P.image(nm, os.path.join(TEX, nm + ".png"), strength=2.2)
    o = P.plane((0, 0, 0.0045), (0.066, 0.138), m, (0, 0, 0), nm)
    o.parent = floor_ph
    fscreens[nm] = o
FSCREEN_T = [(0, "ph_f0"), (105.6, "ph_f1"), (108.2, "ph_f2")]
floor_glow = P.area_light((FLOOR_PH.x, FLOOR_PH.y, 0.05), (FLOOR_PH.x, FLOOR_PH.y, 1.0), 0, 0.12, (0.75, 0.8, 1.0), name="Phone glow")
T_DROP = 103.6

# ---------------------------------------------------------------- keyed window (memory: only the frames rendered)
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
    for _ch in (me, man):
        _ch.animate = _windowed(_ch.animate)

print("animating", N, "frames", flush=True)
cam_keys = []
for f in range(1, N + 2):
    t = (f - 1) / FPS
    if f == 1:
        sc.frame_set(1)
    pos, fc, st, hd, pt, rl = kian_state(t)
    me.animate(f, t, pos, fc, hands="grip_l" if phone_up(t) > 0.25 else ("fist" if st.get("arms") == "bang" else "relaxed"), **st)
    cam_keys.append((f, hd, pt, rl, 0.06, 0.08))
    mp, mf, mst, mla = man_state(t)
    man.animate(f, t, mp, mf, look_at=mla, worry=0.0, **mst)

for ch in (me, man):
    ch.flush()

# ---- camera
me.bind_camera(1)
pov.drive_camera(me, cam_keys)
me.cam.data.lens = 18
me.cam.data.sensor_width = 36
me.cam.data.sensor_fit = "HORIZONTAL"
sc.camera = me.cam

# ---- phone in the left hand (same grip as part 1)
phone.parent = me.cam
phone.rotation_mode = "XYZ"
for f in range(1, N + 2, 2):
    t = (f - 1) / FPS
    w = phone_up(t)
    low = 1.0 if t > 80 else 0.0                     # typing blind at hip height: lower and flatter
    phone.location = (0.02 + 0.03 * low, lerp(-0.42, lerp(-0.075, -0.15, low), w), -0.33 - 0.03 * low)
    phone.rotation_euler = (math.radians(lerp(-40, lerp(-8, -22, low), w)), 0, math.radians(-4 - 6 * low))
    phone.keyframe_insert("location", frame=f)
    phone.keyframe_insert("rotation_euler", frame=f)
    name = [n for tt, n in SCREEN_T if t >= tt][-1]
    for nm, o in screens.items():
        o.hide_render = nm != name
        o.keyframe_insert("hide_render", frame=f)
grip = P.empty("Phone grip")
grip.parent = phone
grip.location = (-0.02, -0.075, -0.038)
_hb = me.rig.data.bones
_M = _hb["hand_l"].matrix_local.to_3x3()
_across = (_hb["index_01_l"].head_local - _hb["pinky_01_l"].head_local)
_t = (_M.transposed() @ _across)
_t.y = 0.0
_t.normalize()
_L = Matrix((_t, Vector((0, 1, 0)), _t.cross(Vector((0, 1, 0))))).transposed()
_F = Vector((0.72, 0.69, 0.0)).normalized()
_T = Vector((-0.69, 0.72, 0.0)).normalized()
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
for a, b in PH_WIN:
    for f_, v in ((fr(a + 0.2) - 8, 0.0), (fr(a + 0.5), 1.0), (fr(b - 0.4), 1.0), (fr(b - 0.4) + 8, 0.0)):
        _cr.influence = v
        _cr.keyframe_insert("influence", frame=f_)
for a, b in PH_WIN:
    me.reach("l", fr(a + 0.2), fr(a + 0.5), grip, fr(b - 0.4))

# ---- stall door: open inward when he arrives, he pulls it shut (right hand), the man kicks it in
for t_, a in ((0, -80), (15.2, -80), (15.75, 0), (37.75, 0), (37.92, -82), (38.1, -66), (38.3, -72)):
    MID.rotation_euler.z = math.radians(a)
    MID.keyframe_insert("rotation_euler", index=2, frame=fr(t_))
door_pull = P.empty("Stall door pull")
door_pull.parent = MID
door_pull.location = (-0.06, -DW + 0.12, 1.0)
me.reach("r", fr(15.15), fr(15.3), door_pull, fr(15.8))
# the latch: his right hand on it (37.0 - 37.6) just before the kick
me.reach("r", fr(36.9), fr(37.15), door_pull, fr(37.6))
# ---- fists on the class door (77.0 - 82.9, right fist again 88.6 - 89.1): IK hands hammering the wood
bang_t = {"l": P.empty("Bang L"), "r": P.empty("Bang R")}
for f in range(fr(76.4), fr(89.6) + 1):
    t = (f - 1) / FPS
    for side, ph, yo, z in (("l", 0.0, 0.2, 1.42), ("r", math.pi, -0.16, 1.36)):
        hit = 0.5 + 0.5 * math.cos(t * 2 * math.pi * 2.4 + ph)          # 1 = on the door
        bang_t[side].location = (CXR - 0.05 - 0.22 * (1 - hit) ** 1.6, DOOR_Y + yo, z + 0.05 * (1 - hit))
        bang_t[side].keyframe_insert("location", frame=f)
me.reach("l", fr(77.0), fr(77.25), bang_t["l"], fr(82.9))
me.reach("r", fr(77.1), fr(77.35), bang_t["r"], fr(82.9))
me.reach("r", fr(88.5), fr(88.65), bang_t["r"], fr(89.1))
# the other two stall doors stand half open
for h, a in ((stall_doors[0], -35), (stall_doors[2], -60)):
    h.rotation_euler.z = math.radians(a)

# ---- class door: the handle rattles when the man tries it; the door shakes under Kian's fists
handle_piv.keyframe_insert("rotation_euler", index=0, frame=fr(61.4))
f = fr(61.5)
k = 0
while f < fr(63.3):
    handle_piv.rotation_euler.x = math.radians(38 if k % 2 == 0 else 4)
    handle_piv.keyframe_insert("rotation_euler", index=0, frame=f)
    k += 1
    f += 3
handle_piv.rotation_euler.x = 0
handle_piv.keyframe_insert("rotation_euler", index=0, frame=fr(63.4))
for f in range(fr(61.4), fr(89.5)):
    t = (f - 1) / FPS
    a = 0.0
    if 61.5 < t < 63.3:
        a = 0.35 * abs(math.sin(t * 22))
    if 77.0 < t < 82.9 or 88.6 < t < 89.1:
        a = 0.6 * abs(math.sin(t * 13)) * (0.6 + 0.4 * math.sin(t * 2.1))
    hinge.rotation_euler.z = math.radians(-a)
    hinge.keyframe_insert("rotation_euler", index=2, frame=f)

# ---- the pull lever goes down
for t_, z in ((0, 0.0), (66.8, 0.0), (67.0, -0.05)):
    pull_lever.location.z = PULL.z - 0.02 + z
    pull_lever.keyframe_insert("location", index=2, frame=fr(t_))

# ---- the phone falls out of his pocket by the door and lights up
floor_ph.keyframe_insert("location", frame=1)
for t_, z, rx, rz in ((T_DROP - 0.01, 0.85, 0.6, 0.3), (T_DROP + 0.3, 0.012, 0.0, 0.9), (T_DROP + 0.42, 0.05, 0.08, 1.0),
                      (T_DROP + 0.55, 0.012, 0.0, 1.05)):
    floor_ph.location = (FLOOR_PH.x + (0.1 if t_ > T_DROP else 0), FLOOR_PH.y, z)
    floor_ph.rotation_euler = (rx, 0, rz)
    floor_ph.keyframe_insert("location", frame=fr(t_))
    floor_ph.keyframe_insert("rotation_euler", frame=fr(t_))
bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"
for o in [fb] + list(fscreens.values()):
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=1)
    o.hide_render = False
    o.keyframe_insert("hide_render", frame=fr(T_DROP))
for f in range(fr(T_DROP), N + 2, 2):
    t = (f - 1) / FPS
    name = [n for tt, n in FSCREEN_T if t >= tt][-1]
    for nm, o in fscreens.items():
        o.hide_render = nm != name
        o.keyframe_insert("hide_render", frame=f)
for t_, e in ((0, 0), (T_DROP, 0), (T_DROP + 0.1, 3.0)):
    floor_glow.data.energy = e
    floor_glow.data.keyframe_insert("energy", frame=fr(t_))

# ---- fire alarm 66.9 - 96.0: red strobes + red glow along the corridor
reds = [P.area_light(b + Vector((0.4 if b.x < 0 else -0.4, 0, -0.2)), (0, b.y, 0.5), 0, 0.3, (1.0, 0.05, 0.03), name="Alarm glow")
        for b in BELLS]
st_in = strobe_m.node_tree.nodes["Emission"].inputs["Strength"]
f = fr(66.9)
for r in reds:
    r.data.keyframe_insert("energy", frame=1)
st_in.keyframe_insert("default_value", frame=1)
k = 0
while f < fr(96.0):
    on = k % 2 == 0
    for r in reds:
        r.data.energy = 700 if on else 0
        r.data.keyframe_insert("energy", frame=f)
    st_in.default_value = 40 if on else 0
    st_in.keyframe_insert("default_value", frame=f)
    k += 1
    f += 6
for r in reds:
    r.data.energy = 0
    r.data.keyframe_insert("energy", frame=f)
st_in.default_value = 0
st_in.keyframe_insert("default_value", frame=f)
for idb in [r.data for r in reds] + [strobe_m.node_tree, floor_glow.data]:
    ad = idb.animation_data
    if ad and ad.action:
        fcs = list(getattr(ad.action, "fcurves", []) or [])
        for ly in getattr(ad.action, "layers", []):
            for sp in ly.strips:
                for cb in sp.channelbags:
                    fcs += list(cb.fcurves)
        for fc_ in fcs:
            for kp in fc_.keyframe_points:
                kp.interpolation = "CONSTANT"
bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER"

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
sc.render.use_persistent_data = False
sc.render.use_simplify = True
sc.cycles.texture_limit_render = "1024"
sc.cycles.texture_limit = "1024"
sc.render.simplify_subdivision_render = int(os.environ.get("SUBDIV", "0"))
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = float(os.environ.get("EXPOSURE", "0.3"))
if sc.world is None:
    sc.world = bpy.data.worlds.new("World")
sc.world.color = (0.03, 0.035, 0.05)
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 93
args = sys.argv
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"r_{f:04d}.jpg")
        bpy.ops.render.render(write_still=True)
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
