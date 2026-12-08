"""«۱۲ دقیقه» قسمت ۱ «آژیر» — POV of «من», in the style of «اتوبوس شب» (night_bus: charsys cast from people.py,
soft stylized look, necks turn to targets, POV camera snaps and holds, my phone in my right hand, Cycles 540x960).
Story and times: lines_t1.py (fitted to the ElevenLabs takes). Cast: cast_t1.blend (build_cast_t1.py).
Set: a school on a hillside; the classroom (2nd floor) looks east down the valley to the dam far up-valley.
    ../../cast/bpy.sh film_t1.py --still 3,10.5,30,47,56   test stills (seconds) -> test/s_<t>.png
    ../../cast/bpy.sh film_t1.py --save                     -> t1.blend (render_t1.py renders it)
"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "cast"))
args = sys.argv
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_t1.blend"))
import mocap              # noqa: E402
import props as P         # noqa: E402
import anim               # noqa: E402
import cast               # noqa: E402
import lipsync            # noqa: E402
from lines_t1 import LINES, T, E, END, FPS  # noqa: E402

sc = bpy.context.scene
sc.render.fps = FPS
N = int(END * FPS) + 1
sc.frame_start, sc.frame_end = 1, N
FR = range(1, N + 1)
MOC = os.path.join(HERE, "..", "..", "mocap")
RND = random.Random(12)


def fr(t):
    return int(round(t * FPS)) + 1


def tof(f):
    return (f - 1) / FPS


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


CLIP = {}


def clip(name):
    if name not in CLIP:
        CLIP[name] = mocap.load(os.path.join(MOC, name + ".fbx"))
    return CLIP[name]


def heading(a, b):
    return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))


# ------------------------------------------------------------------ beats (seconds)
T_GLASS = 0.5                          # the glass starts to tremble
T_ALARM = T("02_alert") - 0.5          # every phone screams
T_CRACK = E("02_alert") - 1.6          # the dam cracks (seen through the window)
T_BREAK = T_CRACK + 0.7                # the water bursts out
T_CLOCK = T_BREAK + 0.9                # 12:00 starts (post)
T_STAND = E("05_kazemi_run") - 0.6     # everybody gets up
CUT = 34.6                             # blink -> the landing under the roof door
T_GRAB = T("08_arian_back") - 0.9      # Arian takes the extinguisher
HITS = [E("08_arian_back") + 0.2, E("08_arian_back") + 1.5, E("08_arian_back") + 2.8]
T_LOCK = HITS[-1] + 0.45               # the padlock breaks
T_DOOR = T_LOCK + 0.35                 # the door swings open: daylight
T_OUT = T_DOOR + 1.0                   # I walk out onto the roof
T_WAVE = T("09_me_wave") - 1.2         # I see the wave
T_RING = T("13_kian_door") - 2.2       # my phone rings: Kian
T_EAR = T("13_kian_door") - 0.7
T_EAR_OFF = E("14_me_coming") + 0.6
T_BACK = E("16_arian_go") + 0.3        # Arian and I run back to the stairs
T_BLACK = T_BACK + 4.4
ROOF = 3.3

# ------------------------------------------------------------------ materials
def M(name, rgb, rough=0.6):
    return P.mat(name, rgb, rough)


WALL = M("wall", (0.86, 0.84, 0.78))
WALL2 = M("corridor wall", (0.74, 0.8, 0.82))
FLOOR = M("floor", (0.56, 0.5, 0.42), 0.4)
CEIL = P.mat("ceiling", (0.93, 0.93, 0.9), 0.8, emit=(0.93, 0.93, 0.9), strength=0.35)
DESK = M("desk", (0.72, 0.56, 0.36), 0.45)
METAL = M("metal", (0.25, 0.27, 0.3), 0.35)
CHAIR = M("chair", (0.2, 0.42, 0.62), 0.5)
BOARD = P.emit("whiteboard", (0.93, 0.95, 0.95), 0.6)
FRAME = M("window frame", (0.92, 0.92, 0.9), 0.4)
LOCKER = M("locker", (0.3, 0.55, 0.58), 0.4)
CONC = M("concrete", (0.6, 0.6, 0.6), 0.8)
ROOFM = M("roof", (0.5, 0.5, 0.52), 0.85)
DOORM = M("steel door", (0.36, 0.4, 0.44), 0.4)
RED = M("extinguisher", (0.75, 0.06, 0.05), 0.35)
DARK = M("dark", (0.03, 0.03, 0.035), 0.9)
LAMP = P.emit("ceiling lamp", (1.0, 0.98, 0.92), 1.6)


def box(loc, size, m, name="Set", rot=(0, 0, 0), bevel=0.0):
    return P.box(loc, size, m, name, rot=rot, bevel=bevel)


def visible(o, keys):
    for t, v in keys:
        o.hide_render = not v
        o.keyframe_insert("hide_render", frame=max(1, fr(t)))


# ------------------------------------------------------------------ the classroom: x -4..4, y 0..8, floor 0, ceiling 3
WX = 4.0                                        # east wall with the windows (the valley)
WINS = [(1.0, 2.6), (3.2, 4.8), (5.4, 7.0)]     # window spans in y
SILL, HEAD = 0.85, 2.6
box((0, 4, -0.05), (8.4, 8.4, 0.1), FLOOR, "Class floor")
box((0, 4, 3.05), (8.4, 8.4, 0.1), CEIL, "Class ceiling")
box((0, -0.05, 1.5), (8.3, 0.1, 3.0), WALL, "South wall")
box((0, 8.05, 1.5), (8.3, 0.1, 3.0), WALL, "North wall")
box((-4.05, 2.95, 1.5), (0.1, 6.1, 3.0), WALL, "West wall a")           # door gap y 6.0-7.1
box((-4.05, 7.55, 1.5), (0.1, 0.9, 3.0), WALL, "West wall b")
box((-4.05, 6.55, 2.6), (0.1, 1.1, 0.8), WALL, "West wall over door")
# the east wall around the three windows
box((WX + 0.05, 4.0, SILL / 2), (0.1, 8.2, SILL), WALL, "East wall low")
box((WX + 0.05, 4.0, (HEAD + 3.0) / 2), (0.1, 8.2, 3.0 - HEAD), WALL, "East wall high")
ys = [0.0] + [v for w in WINS for v in w] + [8.0]
for a, b in zip(ys[0::2], ys[1::2]):
    if b - a > 0.01:
        box((WX + 0.05, (a + b) / 2, (SILL + HEAD) / 2), (0.1, b - a, HEAD - SILL), WALL, "East pier")
for a, b in WINS:
    for z in (SILL, HEAD):
        box((WX + 0.02, (a + b) / 2, z), (0.16, b - a + 0.08, 0.06), FRAME, "Window frame")
    for y in (a, b):
        box((WX + 0.02, y, (SILL + HEAD) / 2), (0.16, 0.06, HEAD - SILL), FRAME, "Window frame")
    box((WX - 0.12, (a + b) / 2, SILL - 0.02), (0.3, b - a, 0.05), FRAME, "Sill")
box((-0.5, 0.06, 1.55), (4.0, 0.04, 1.25), BOARD, "Whiteboard")
box((-0.5, 0.12, 0.9), (4.0, 0.12, 0.04), METAL, "Board tray")
box((-0.8, 0.9, 0.38), (1.3, 0.6, 0.76), DESK, "Teacher desk", bevel=0.01)
LAMPS = []
for x in (-2.0, 2.0):
    for y in (2.0, 6.0):
        LAMPS.append(box((x, y, 2.97), (1.2, 0.3, 0.04), LAMP, "Ceiling lamp"))
# desks: pairs; students face the board (-Y)
COLX = [-2.6, -1.8, -0.4, 0.4, 1.8, 2.6]
ROWY = [2.3, 3.6, 4.9, 6.2]
for r in ROWY:
    for cx in (-2.2, 0.0, 2.2):
        box((cx, r - 0.5, 0.72), (1.5, 0.5, 0.04), DESK, "Desk top", bevel=0.01)
        for dx in (-0.68, 0.68):
            box((cx + dx, r - 0.5, 0.36), (0.04, 0.44, 0.7), METAL, "Desk leg")
    for x in COLX:
        box((x, r + 0.06, 0.42), (0.42, 0.4, 0.04), CHAIR, "Chair seat")
        box((x, r + 0.28, 0.66), (0.42, 0.04, 0.42), CHAIR, "Chair back")
        for dx in (-0.18, 0.18):
            for dy in (-0.14, 0.24):
                box((x + dx, r + dy, 0.2), (0.025, 0.025, 0.4), METAL, "Chair leg")
# bags and books on the desks
BAG = [M(f"bag {k}", c) for k, c in enumerate(((0.7, 0.2, 0.15), (0.15, 0.3, 0.55), (0.2, 0.45, 0.25), (0.15, 0.15, 0.17)))]
for k, r in enumerate(ROWY):
    for x in COLX:
        if RND.random() < 0.6:
            box((x + RND.uniform(-0.15, 0.15), r - 0.48, 0.755), (0.22, 0.3, 0.03), M("book", (0.9, 0.88, 0.8)), "Book",
                rot=(0, 0, RND.uniform(-0.4, 0.4)))
        if RND.random() < 0.5:
            box((x + 0.24, r + 0.12, 0.2), (0.3, 0.18, 0.4), BAG[(k + int(x * 3)) % 4], "Bag", bevel=0.04)
# the glass of water on Arian's desk (it trembles)
GLASS_P = Vector((2.02, 3.6 - 0.62, 0.74))
glass = P.cyl(GLASS_P, GLASS_P + Vector((0, 0, 0.12)), 0.035, P.glass("Glass", (0.92, 0.97, 1.0)), "Water glass", verts=24)
water = P.cyl(GLASS_P + Vector((0, 0, 0.005)), GLASS_P + Vector((0, 0, 0.085)), 0.031, M("water", (0.55, 0.75, 0.9), 0.05),
              "Glass water", verts=24)
for f in range(1, fr(T_STAND) + 1):
    t = tof(f)
    a = 0.0035 * seg(t, T_GLASS, T_GLASS + 1.5) * (1.0 + 0.6 * seg(t, T_CRACK, T_BREAK))
    for o, k in ((glass, 1.0), (water, 1.0)):
        o.location = GLASS_P + Vector((0, 0, 0.06 if o is glass else 0.045)) + Vector((a * math.sin(t * 61), a * math.cos(t * 47), 0)) * k
        o.keyframe_insert("location", frame=f)
    water.rotation_euler = (6 * a * math.sin(t * 23), 6 * a * math.cos(t * 19), 0)
    water.keyframe_insert("rotation_euler", frame=f)

# ------------------------------------------------------------------ corridor (west of the class): x -6.6..-4, y -4..15
CX = -5.3
box((CX, 5.5, -0.05), (2.8, 19.0, 0.1), FLOOR, "Corridor floor")
box((CX, 5.5, 3.05), (2.8, 19.0, 0.1), CEIL, "Corridor ceiling")
box((-6.65, 5.5, 1.5), (0.1, 19.0, 3.0), WALL2, "Corridor west wall")
box((-3.95, -2.0, 1.5), (0.1, 4.0, 3.0), WALL2, "Corridor east wall a")
box((-3.95, 11.5, 1.5), (0.1, 7.0, 3.0), WALL2, "Corridor east wall b")
box((CX, 15.05, 1.5), (2.8, 0.1, 3.0), WALL2, "Corridor north wall")
box((CX, -4.05, 1.5), (2.8, 0.1, 3.0), WALL2, "Corridor south wall")
for y in [-3.0 + 0.62 * k for k in range(26)]:
    box((-6.42, y, 1.0), (0.36, 0.58, 1.9), LOCKER, "Locker", bevel=0.01)
for y in (-2.0, 2.5, 7.0, 11.5):
    box((CX, y, 2.97), (0.3, 1.4, 0.04), LAMP, "Corridor lamp")
box((CX, 14.9, 1.2), (1.4, 0.2, 2.2), DARK, "Stairs opening")              # the stairs up (dark)

# ------------------------------------------------------------------ the roof: slab, parapet, the stair house with the steel door
box((-3.85, 6.0, ROOF - 0.15), (16.3, 26.0, 0.3), ROOFM, "Roof slab")
for (x, y, sx, sy) in ((-3.85, -7.0, 16.3, 0.25), (-3.85, 19.0, 16.3, 0.25), (-12.0, 6.0, 0.25, 26.0), (4.3, 6.0, 0.25, 26.0)):
    box((x, y, ROOF + 0.5), (sx, sy, 1.0), CONC, "Parapet")
HX0, HX1, HY0, HY1 = -6.6, -4.0, 11.0, 15.0       # the stair house
H_TOP = ROOF + 2.8
box((HX0, (HY0 + HY1) / 2, (ROOF + H_TOP) / 2), (0.16, HY1 - HY0, H_TOP - ROOF), CONC, "Stair house W")
box(((HX0 + HX1) / 2, HY1, (ROOF + H_TOP) / 2), (HX1 - HX0, 0.16, H_TOP - ROOF), CONC, "Stair house N")
box(((HX0 + HX1) / 2, HY0, (ROOF + H_TOP) / 2), (HX1 - HX0, 0.16, H_TOP - ROOF), CONC, "Stair house S")
DY0, DY1, DH = 13.0, 14.0, 2.1                    # the door in the east wall (x = HX1)
box((HX1, (HY0 + DY0) / 2, (ROOF + H_TOP) / 2), (0.16, DY0 - HY0, H_TOP - ROOF), CONC, "Stair house E a")
box((HX1, (DY1 + HY1) / 2, (ROOF + H_TOP) / 2), (0.16, HY1 - DY1, H_TOP - ROOF), CONC, "Stair house E b")
box((HX1, (DY0 + DY1) / 2, (ROOF + DH + H_TOP) / 2), (0.16, DY1 - DY0, H_TOP - ROOF - DH), CONC, "Stair house E top")
box(((HX0 + HX1) / 2, (HY0 + HY1) / 2, H_TOP + 0.08), (HX1 - HX0 + 0.3, HY1 - HY0 + 0.3, 0.16), CONC, "Stair house roof")
# the stairs coming up from the south inside the stair house
for k in range(7):
    box(((HX0 + HX1) / 2, 11.3 + 0.22 * k, ROOF - 1.4 + 0.2 * k), (HX1 - HX0 - 0.3, 0.26, 0.2), CONC, "Step")
box(((HX0 + HX1) / 2, 11.6, ROOF - 1.6), (HX1 - HX0 - 0.3, 1.2, 0.05), DARK, "Stair well dark")
hinge = P.empty("Door hinge", (HX1, DY1, ROOF))
leaf = box((0.03, -(DY1 - DY0) / 2, DH / 2), (0.06, DY1 - DY0 - 0.02, DH - 0.02), DOORM, "Roof door")
leaf.parent = hinge
handle = box((-0.06, -(DY1 - DY0) + 0.12, 1.05), (0.05, 0.12, 0.03), METAL, "Door handle")
handle.parent = hinge
lock = box((-0.1, -(DY1 - DY0) + 0.1, 0.95), (0.05, 0.07, 0.08), M("padlock", (0.75, 0.6, 0.2), 0.3), "Padlock", bevel=0.01)
chain = P.cyl((HX1 - 0.08, DY0 + 0.02, ROOF + 1.05), (HX1 - 0.08, DY0 + 0.2, ROOF + 1.0), 0.012, METAL, "Chain")
for f in FR:
    t = tof(f)
    hinge.rotation_euler.z = math.radians(98) * seg(t, T_DOOR, T_DOOR + 0.7)
    hinge.keyframe_insert("rotation_euler", index=2, frame=f) if (T_DOOR - 0.1 <= t <= T_DOOR + 0.8 or f == 1) else None
lock.parent = hinge
for t, z in ((0.0, 0.95), (T_LOCK, 0.95), (T_LOCK + 0.35, -0.0)):
    lock.location.z = z
    lock.keyframe_insert("location", index=2, frame=fr(t))
lock.keyframe_insert("rotation_euler", frame=fr(T_LOCK))
lock.rotation_euler = (0.8, 0.4, 1.2)
lock.keyframe_insert("rotation_euler", frame=fr(T_LOCK + 0.35))
visible(chain, [(0, True), (T_LOCK, False)])
# the fire extinguisher on the north wall of the stair house; Arian takes it
EXT_P = Vector((-5.0, HY1 - 0.2, ROOF + 0.75))


def extinguisher(name):
    root = P.empty(name)
    parts = [P.cyl((0, 0, -0.25), (0, 0, 0.18), 0.08, RED, name + " body", verts=20),
             P.sphere((0, 0, 0.18), 0.08, RED, name + " top"), box((0, 0, 0.29), (0.05, 0.05, 0.1), METAL, name + " valve"),
             box((0.06, 0, 0.32), (0.14, 0.03, 0.02), METAL, name + " lever")]
    for o in parts:
        o.parent = root
    return root, parts


ext_wall, ext_wall_parts = extinguisher("Extinguisher wall")
ext_wall.location = EXT_P
box((EXT_P.x, HY1 - 0.1, EXT_P.z), (0.25, 0.04, 0.5), METAL, "Extinguisher bracket")
ext_hand, ext_hand_parts = extinguisher("Extinguisher hand")
# lights in the stair house: a dim bulb, a thin line of day under the door
bulb = P.sphere(((HX0 + HX1) / 2, 13.0, H_TOP - 0.15), 0.06, P.emit("bulb", (1.0, 0.85, 0.6), 12.0), "Bulb")
bulb_l = P.area_light(((HX0 + HX1) / 2, 13.0, H_TOP - 0.25), ((HX0 + HX1) / 2, 13.0, ROOF), 60, 0.3, (1.0, 0.85, 0.65),
                      name="Stair house bulb")
slit = box((HX1 + 0.02, (DY0 + DY1) / 2, ROOF + 0.01), (0.04, DY1 - DY0, 0.015), P.emit("day slit", (1, 1, 1), 25.0), "Day slit")
# roof clutter: water tanks, an AC unit, a satellite-less antenna pole
TANK = M("water tank", (0.85, 0.85, 0.82), 0.4)
for p in ((-9.5, 16.0), (-9.5, 13.6)):
    P.cyl((p[0], p[1], ROOF), (p[0], p[1], ROOF + 1.6), 0.9, TANK, "Water tank", verts=24)
box((-1.0, 16.8, ROOF + 0.5), (1.6, 0.9, 1.0), M("ac unit", (0.78, 0.8, 0.8), 0.5), "AC unit", bevel=0.03)
box((0.5, -4.0, ROOF + 0.5), (1.6, 0.9, 1.0), M("ac unit", (0.78, 0.8, 0.8), 0.5), "AC unit", bevel=0.03)

# ------------------------------------------------------------------ outside: the building, the hillside, the valley, the dam, the wave
OUT_FLOOR = -3.4                                 # the school yard (the classroom is on the 2nd floor)
FACADE = M("facade", (0.78, 0.72, 0.62), 0.8)
EX = 4.15                                         # the east facade (the classroom's window wall)
box((EX, 6.0, (OUT_FLOOR + 0.0) / 2), (0.1, 26.0, -OUT_FLOOR), FACADE, "Facade E low")
box((EX, 6.0, 3.15), (0.1, 26.0, 0.3), FACADE, "Facade E band")
box((EX, -3.5, 1.5), (0.1, 7.0, 3.0), FACADE, "Facade E south")
box((EX, 13.5, 1.5), (0.1, 11.0, 3.0), FACADE, "Facade E north")
for (x, y, sx, sy) in ((-4.0, -7.0, 16.3, 0.1), (-4.0, 19.0, 16.3, 0.1), (-12.0, 6.0, 0.1, 26.0)):
    box((x, y, (OUT_FLOOR + ROOF) / 2), (sx, sy, ROOF - OUT_FLOOR), FACADE, "Facade")
UAX = Vector((0.906, 0.423, 0.0))                # down the valley -> up the valley (towards the dam)
VAX = Vector((-UAX.y, UAX.x, 0.0))
DAM_D = 2300.0                                   # the dam, far up the valley
VALLEY_Z = -70.0
GRASS = M("grass", (0.36, 0.52, 0.24), 0.9)
FIELD = M("fields", (0.55, 0.6, 0.3), 0.9)
ROCK = M("mountain", (0.46, 0.44, 0.42), 0.9)
SNOW = M("snow", (0.95, 0.96, 0.98), 0.6)


def ground_z(d):
    """height of the land at distance d (m) from the school along the valley"""
    if d < 25:
        return OUT_FLOOR
    if d < 260:
        u = (d - 25) / 235
        return OUT_FLOOR + (VALLEY_Z - OUT_FLOOR) * (u * u * (3 - 2 * u))
    return VALLEY_Z


bm = bmesh.new()
NU, NV = 90, 40
verts = {}
for i in range(NU + 1):
    d = -60 + (3400 + 60) * (i / NU) ** 1.6
    for j in range(NV + 1):
        s = -1400 + 2800 * j / NV
        side = abs(s)
        z = ground_z(max(0.0, d)) + max(0.0, side - 380) * 0.55     # the valley walls rise to the sides
        p = UAX * d + VAX * s
        verts[i, j] = bm.verts.new((p.x, p.y, z))
for i in range(NU):
    for j in range(NV):
        bm.faces.new((verts[i, j], verts[i + 1, j], verts[i + 1, j + 1], verts[i, j + 1]))
me_ = bpy.data.meshes.new("Valley")
bm.to_mesh(me_)
bm.free()
valley = bpy.data.objects.new("Valley", me_)
sc.collection.objects.link(valley)
valley.data.materials.append(GRASS)
# mountains along both sides and behind the dam
for k in range(26):
    d = 300 + 3200 * k / 25 + RND.uniform(-80, 80)
    for side in (-1, 1):
        p = UAX * d + VAX * side * RND.uniform(620, 900)
        h = RND.uniform(380, 720) * (0.6 + 0.4 * min(1.0, d / 1500))
        o = P.sphere((p.x, p.y, VALLEY_Z), 1.0, ROCK, "Mountain", scale=(RND.uniform(380, 520), RND.uniform(380, 520), h))
        if h > 600:
            c = P.sphere((p.x, p.y, VALLEY_Z + h * 0.82), 1.0, SNOW, "Snow cap", scale=(o.scale.x * 0.42, o.scale.y * 0.42, h * 0.22))
DAM_C = UAX * DAM_D
DAM_W, DAM_H = 520.0, 190.0
dam = box((DAM_C.x, DAM_C.y, VALLEY_Z + DAM_H / 2), (40.0, DAM_W, DAM_H), M("dam concrete", (0.72, 0.72, 0.7), 0.7), "Dam",
          rot=(0, 0, math.atan2(UAX.y, UAX.x)))
LAKE = M("reservoir", (0.15, 0.36, 0.5), 0.15)
lake = P.plane(UAX * (DAM_D + 900), (1800, 1400), LAKE, rot=(0, 0, math.atan2(UAX.y, UAX.x)), name="Reservoir")
lake.location.z = VALLEY_Z + DAM_H - 14
# the crack and the jet (on the face of the dam that looks at us)
face_c = DAM_C - UAX * 21.0
crack = box((face_c.x, face_c.y, VALLEY_Z + DAM_H * 0.62), (1.0, 6.0, 70.0), DARK, "Dam crack",
            rot=(0.18, 0, math.atan2(UAX.y, UAX.x)))
FOAM = P.mat("foam", (0.97, 0.98, 1.0), 0.6, emit=(0.9, 0.95, 1.0), strength=0.6)
JET = []
for k in range(14):
    o = P.sphere((0, 0, 0), 1.0, FOAM, f"Jet {k}")
    JET.append(o)
for f in range(1, N + 1, 2):
    t = tof(f)
    cs = seg(t, T_CRACK, T_CRACK + 0.5)
    crack.scale = (1.0, 0.2 + 0.8 * cs + 2.0 * seg(t, T_BREAK, T_BREAK + 6.0), max(0.001, cs + 1.5 * seg(t, T_BREAK, T_BREAK + 8)))
    crack.keyframe_insert("scale", frame=f)
    g = seg(t, T_BREAK, T_BREAK + 2.5)
    for k, o in enumerate(JET):
        u = ((t - T_BREAK) * 0.35 + k / len(JET)) % 1.0
        p = face_c - UAX * (8 + 160 * u * g) + VAX * (RND.uniform(-1, 1) * 0.0 + 12 * math.sin(k * 2.1)) * g
        z = VALLEY_Z + DAM_H * 0.62 - 140 * u * u * g
        o.location = (p.x, p.y, z)
        s = max(0.001, g * (14 + 34 * u))
        o.scale = (s, s, s * 0.8)
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("scale", frame=f)
# the town on the valley floor
HOUSE = [M(f"house {k}", c, 0.8) for k, c in enumerate(((0.92, 0.88, 0.78), (0.85, 0.7, 0.55), (0.95, 0.93, 0.9), (0.8, 0.78, 0.74)))]
ROOFT = [M(f"roof tile {k}", c, 0.7) for k, c in enumerate(((0.62, 0.25, 0.18), (0.35, 0.35, 0.38), (0.55, 0.35, 0.25)))]
HOUSES = []
for k in range(170):
    d = RND.uniform(280, 1900)
    s = RND.gauss(0, 170)
    p = UAX * d + VAX * s
    w, l, h = RND.uniform(8, 18), RND.uniform(8, 20), RND.uniform(5, 14)
    rot = math.atan2(UAX.y, UAX.x) + RND.choice((0, math.pi / 2)) + RND.uniform(-0.1, 0.1)
    b1 = box((p.x, p.y, VALLEY_Z + h / 2), (w, l, h), HOUSE[k % 4], "House", rot=(0, 0, rot))
    b2 = box((p.x, p.y, VALLEY_Z + h + 1.2), (w + 1, l + 1, 2.4), ROOFT[k % 3], "House roof", rot=(0, 0, rot))
    HOUSES.append((d, b1, b2))
# the river, the road
P.plane(UAX * 1700, (3400, 26), M("river", (0.25, 0.5, 0.62), 0.2), rot=(0, 0, math.atan2(UAX.y, UAX.x)), name="River").location.z = VALLEY_Z + 0.3
P.plane(UAX * 1700 + VAX * 70, (3400, 9), M("road", (0.3, 0.3, 0.32), 0.8), rot=(0, 0, math.atan2(UAX.y, UAX.x)), name="Road").location.z = VALLEY_Z + 0.35
# the wave: a wall of brown water with white foam on top, rolling down the valley; flooded land behind it
FLOODM = P.mat("flood water", (0.42, 0.33, 0.22), 0.2, emit=(0.42, 0.33, 0.22), strength=0.25)


def wave_d(t):
    """distance of the wave front from the school (m)"""
    if t < T_BREAK + 3.0:
        return DAM_D + 100
    u = t - (T_BREAK + 3.0)
    return DAM_D - 30 - 1600.0 * (1.0 - math.exp(-u / 30.0))      # fast at first, then spreading out


front = box((0, 0, 0), (90.0, 1500.0, 85.0), FLOODM, "Wave front", rot=(0, 0, math.atan2(UAX.y, UAX.x)), bevel=6.0)
crest = box((0, 0, 0), (60.0, 1500.0, 26.0), FOAM, "Wave crest", rot=(0, 0, math.atan2(UAX.y, UAX.x)), bevel=4.0)
flood = box((0, 0, 0), (1.0, 1500.0, 50.0), FLOODM, "Flood behind", rot=(0, 0, math.atan2(UAX.y, UAX.x)))
for f in range(1, N + 1, 4):
    t = tof(f)
    d = wave_d(t)
    c = UAX * d
    front.location = (c.x, c.y, VALLEY_Z + 38)
    crest.location = (c.x - UAX.x * 14, c.y - UAX.y * 14, VALLEY_Z + 80 + 4 * math.sin(t * 3))
    L_ = max(1.0, DAM_D - d)
    m_ = UAX * (d + L_ / 2)
    flood.location = (m_.x, m_.y, VALLEY_Z + 25)
    flood.scale.x = L_
    for o in (front, crest, flood):
        o.keyframe_insert("location", frame=f)
    flood.keyframe_insert("scale", index=0, frame=f)
# foam and spray along the crest: big white puffs riding on the front (children of the front box)
for k in range(48):
    yl = -720 + 1440 * k / 47 + RND.uniform(-12, 12)
    r = RND.uniform(16, 34)
    o = P.sphere((0, 0, 0), 1.0, FOAM, "Wave foam", scale=(r * 1.3, r, r * 0.9))
    o.parent = front
    o.location = (-40 + RND.uniform(-10, 10), yl, 34 + RND.uniform(-6, 14))
for k in range(30):
    yl = RND.uniform(-700, 700)
    r = RND.uniform(8, 18)
    o = P.sphere((0, 0, 0), 1.0, FOAM, "Wave spray", scale=(r, r, r * 1.6))
    o.parent = front
    o.location = (-55 + RND.uniform(-15, 5), yl, 55 + RND.uniform(0, 30))
for d, b1, b2 in HOUSES:                          # houses vanish under the water as the front passes
    t_gone = None
    for f in range(1, N + 1, 4):
        if wave_d(tof(f)) < d - 15:
            t_gone = tof(f)
            break
    if t_gone is not None:
        for o in (b1, b2):
            visible(o, [(0, True), (t_gone, False)])
# trees on the hillside below the school
TREE = M("tree", (0.2, 0.42, 0.18), 0.9)
for k in range(70):
    d = RND.uniform(20, 240)
    s = RND.uniform(-240, 240)
    p = UAX * d + VAX * s
    if abs(p.x) < 14 and -10 < p.y < 22:
        continue
    if d < 90 and abs(s) < 60:                    # keep the view from the window and the roof clear
        continue
    z = ground_z(d)
    P.sphere((p.x, p.y, z + 4.0), 1.0, TREE, "Tree", scale=(3.0, 3.0, 4.5))

# ------------------------------------------------------------------ characters from the cast file
RIGS = {o["nb_who"]: o for o in bpy.data.objects if o.type == "ARMATURE" and "nb_who" in o}


def objects_of(rig):
    return [o for o in bpy.data.objects if o == rig or o.parent == rig or (o.parent and o.parent.parent == rig)]


def wrap(rig):
    ch = object.__new__(cast.Character)
    ch.key, ch.rig = rig["nb_key"], rig
    ch.body = bpy.data.objects[rig["nb_body"]]
    ch.name, ch.seed = ch.body.name, int(rig["nb_seed"])
    ch.keys = [k.name for k in ch.body.data.shape_keys.key_blocks]
    ch.objects = objects_of(rig)
    ch.d = {}
    return ch


CH = {w: wrap(r) for w, r in RIGS.items()}
for w, ch in CH.items():
    lvl = 1 if w in ("arian", "mahsa", "kazemi", "me") else 0
    for o in ch.objects:
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.levels, m.render_levels = 0, lvl
for o in CH["me"].objects:
    if o.type in ("MESH", "CURVE") and o is not CH["me"].body and not any(
            s_ in o.name.lower() for s_ in ("sweater", "trousers", "sneaker")):
        bpy.data.objects.remove(o, do_unlink=True)
CH["me"].objects = objects_of(CH["me"].rig)
STUD = [w for w in CH if w.startswith("pax") or w.startswith("crowd")]


def cast_fcurves(owner):
    ad = owner.animation_data
    if not ad or not ad.action:
        return []
    a = ad.action
    if hasattr(a, "fcurves") and len(a.fcurves):
        return list(a.fcurves)
    out = []
    for layer in getattr(a, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                out += list(cb.fcurves)
    return out


def ground_sit(ch, a, b, seat_z=0.44):
    rig = ch.rig
    sc.frame_set(a + 1)
    th = min((rig.matrix_world @ rig.pose.bones[n].head).z for n in ("thigh_l", "thigh_r"))
    dz = seat_z + 0.07 - th
    for fc in cast_fcurves(rig):
        if fc.data_path == "location" and fc.array_index == 2:
            for kp_ in fc.keyframe_points:
                if a <= kp_.co.x <= b:
                    kp_.co.y += dz
                    kp_.handle_left.y += dz
                    kp_.handle_right.y += dz


def span(t0, t1):
    a, b = max(1, fr(t0)), min(N, fr(t1))
    return (a, b) if b >= a else None


def sit(ch, t0, t1, pos, facing=180.0, name="sitting_idle", blend=0):
    o = span(t0, t1)
    if not o:
        return
    a, b = o
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, offset=tuple(pos), facing=facing,
                src_from=(ch.seed % 7) * 0.4, loop=True, blend=blend)
    ground_sit(ch, a, b)


STAND = 2.3


def stand_up(ch, t0, pos, facing=180.0, blend=6):
    o = span(t0, t0 + STAND)
    if not o:
        return
    a, b = o
    mocap.apply(ch, clip("sit_to_stand"), start=a, length=b - a + 1, offset=tuple(pos), facing=facing, blend=blend)


def path_len(pts):
    return sum((q - p).length for p, q in zip(pts, pts[1:]))


def walk_path(ch, t0, pts, speed=1.4, name="walking", blend=6, clip_speed=1.25, t_stop=None):
    pts = [Vector(p) for p in pts]
    L = path_len(pts)
    t1 = t0 + L / speed
    o = span(t0, min(t1 + 0.1, t_stop - 1.0 / FPS) if t_stop else t1 + 0.1)
    if not o:
        return t1
    a, b = o
    seglen = [(q - p).length for p, q in zip(pts, pts[1:])]

    def at(dd):
        for (p, q), l in zip(zip(pts, pts[1:]), seglen):
            if dd <= l:
                return p.lerp(q, dd / max(l, 1e-6)), (q - p)
            dd -= l
        return pts[-1], pts[-1] - pts[-2]
    hd = {}

    def place(j):
        t = tof(a + j)
        p, v = at(max(0.0, min(L, (t - t0) * speed)))
        want = math.degrees(math.atan2(-v.x, v.y)) if v.length > 1e-4 else 0.0
        prev = hd.get("f", want)
        hd["f"] = prev + ((want - prev + 180) % 360 - 180) * 0.25
        return (p.x, p.y, p.z), hd["f"]
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=(ch.seed % 5) * 0.2, loop=True, in_place=True,
                place=place, blend=blend, speed=clip_speed)
    return t1


def stand(ch, t0, t1, pos, facing, name="breathing_idle", blend=6, loop=True, speed=1.0, src=0.0):
    o = span(t0, t1)
    if not o:
        return
    a, b = o
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, offset=tuple(pos), facing=facing, src_from=src,
                loop=loop, blend=blend, speed=speed, in_place=True)


HIDE = {}
MESHES = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o.parent is not None and
          any(o.parent == r or (o.parent and o.parent.parent == r) for r in RIGS.values())]
for o in MESHES:
    o["vis"] = int(not o.hide_viewport)
    o.hide_viewport = True
import time
_T0 = time.time()
SLEEP = [o for o in bpy.data.objects if o.type != "ARMATURE" and not o.hide_viewport and o not in (glass, water)]
for o in SLEEP:                                   # only the rigs (and the glass) are evaluated while keying
    o.hide_viewport = True
print("KEYING bodies", len(SLEEP), "objects asleep", flush=True)


def V(x, y, z=0.0):
    return Vector((x, y, z))


# seats
SEAT = {"me": (2.6, 3.6), "arian": (1.8, 3.6), "mahsa": (2.6, 2.3)}
free = [(x, r) for r in ROWY for x in COLX if (x, r) not in SEAT.values()]
RND.shuffle(free)
for w, s in zip(STUD, free):
    SEAT[w] = s


def seat_pos(w):
    x, r = SEAT[w]
    return V(x, r + 0.12)


AISLE = {-2.6: -3.4, -1.8: -1.1, -0.4: -1.1, 0.4: 1.1, 1.8: 1.1, 2.6: 3.3}
DOOR_IN, DOOR_OUT = V(-3.6, 6.55), V(-4.6, 6.55)
CORR_N = V(CX, 14.3)


def exit_path(w):
    x, r = SEAT[w]
    p0 = seat_pos(w)
    ax = AISLE[x]
    if x == 2.6 and w != "me":
        ax = 3.3
    pts = [p0, V(ax, p0.y), V(ax, 7.3), V(-3.0, 7.3) if ax > -3.0 else V(ax, 6.55), DOOR_IN, DOOR_OUT,
           V(CX + RND.uniform(-0.3, 0.3), 9.0), CORR_N]
    return pts


# --- everybody leaves the class: a queue at the door (0.65 s apart)
order = sorted(STUD + ["arian", "mahsa", "me"], key=lambda w: (-SEAT[w][1] if w not in ("me", "arian", "mahsa") else 0) or 0)
queue = sorted([w for w in STUD], key=lambda w: (SEAT[w][0] < 0) * -1 + SEAT[w][1] * 0.1)
WALK = 1.45
LEAVE = {}
t_door = T_STAND + 2.9
for i, w in enumerate(sorted(STUD, key=lambda w: (-(SEAT[w][0]), SEAT[w][1]))[::-1]):
    pts = exit_path(w)
    to_door = path_len(pts[:5])
    t_walk = t_door - to_door / WALK
    t_st = min(T_STAND + 0.2 * (i % 5), t_walk - STAND)
    LEAVE[w] = (t_st, max(t_st + STAND, t_walk), pts)
    t_door += 0.62
for w in ("mahsa", "arian"):
    pts = exit_path(w)
    LEAVE[w] = (T_STAND + 0.1, None, pts)
# Mahsa and Arian go just after the students, I follow Arian
t_last = max(v[1] + path_len(v[2][:5]) / WALK for v in LEAVE.values() if v[1] is not None)
for w, gap in (("mahsa", 0.7), ("arian", 1.4)):
    pts = LEAVE[w][2]
    t_walk = t_last + gap - path_len(pts[:5]) / WALK
    LEAVE[w] = (T_STAND + 0.2, max(T_STAND + 0.2 + STAND, t_walk), pts)
me_pts = [seat_pos("me"), V(2.6, 4.25), V(1.1, 4.25), V(1.1, 7.3), V(-3.0, 7.3), DOOR_IN, DOOR_OUT, V(CX, 9.0), CORR_N]
t_me_walk = max(LEAVE["arian"][1] + 0.9, T_STAND + 0.4 + STAND)
LEAVE["me"] = (T_STAND + 0.4, t_me_walk, me_pts)
print("LEAVE", {w: (round(a, 1), round(b, 1)) for w, (a, b, _) in LEAVE.items()}, flush=True)

for w in STUD:
    ch = CH[w]
    t_st, t_wk, pts = LEAVE[w]
    sit(ch, 0.0, t_st, seat_pos(w))
    stand_up(ch, t_st, seat_pos(w), blend=8)
    stand(ch, t_st + STAND, t_wk, seat_pos(w), 180.0, blend=6)
    t_arr = walk_path(ch, t_wk, pts, speed=WALK, t_stop=CUT)
    HIDE[w] = [(0.0, False), (min(t_arr, CUT), True)]

# --- the landing and the roof: marks
L_ME = V(-5.7, 13.0, ROOF)
L_AR = V(-4.5, 13.55, ROOF)
L_KA = V(-5.1, 12.35, ROOF)
L_MA = V(-6.1, 14.3, ROOF)
R_ME = V(3.45, 12.6, ROOF)
R_AR = V(3.2, 13.7, ROOF)
R_MA = V(3.35, 11.55, ROOF)
R_KA = V(3.0, 10.3, ROOF)
DOOR_EXIT = V(HX1 + 0.6, (DY0 + DY1) / 2, ROOF)
EAST = 270.0 - 360.0                             # facing +X
VALLEY_PT = Vector((UAX.x * 1400, UAX.y * 1400, VALLEY_Z + 60))

print("STAGE # --- me", round(time.time() - _T0), flush=True)
# --- me
me = CH["me"]
sit(me, 0.0, LEAVE["me"][0], seat_pos("me"))
stand_up(me, LEAVE["me"][0], seat_pos("me"), blend=8)
stand(me, LEAVE["me"][0] + STAND, LEAVE["me"][1], seat_pos("me"), 180.0)
walk_path(me, LEAVE["me"][1], me_pts, speed=WALK, t_stop=CUT)
stand(me, CUT, T_OUT, L_ME, heading(L_ME, L_AR), name="breathing_idle", speed=1.6)
t_rf = walk_path(me, T_OUT, [L_ME, V(HX1 - 0.4, 13.45, ROOF), DOOR_EXIT, V(2.0, 12.9, ROOF), R_ME], speed=2.0)
stand(me, t_rf, T_BACK, R_ME, EAST, name="breathing_idle", speed=1.4)
walk_path(me, T_BACK, [R_ME, V(1.0, 13.3, ROOF), DOOR_EXIT, V(HX1 - 0.5, 13.45, ROOF), V(-5.3, 12.4, ROOF)], speed=2.4)

print("STAGE # --- Arian:", round(time.time() - _T0), flush=True)
# --- Arian: beside me; the glass; leaves; bangs the door, the extinguisher; the roof; «ده دقیقه»
ar = CH["arian"]
sit(ar, 0.0, LEAVE["arian"][0], seat_pos("arian"), facing=180 - 12)
stand_up(ar, LEAVE["arian"][0], seat_pos("arian"), blend=8)
stand(ar, LEAVE["arian"][0] + STAND, LEAVE["arian"][1], seat_pos("arian"), 180.0)
walk_path(ar, LEAVE["arian"][1], LEAVE["arian"][2], speed=WALK, t_stop=CUT)
stand(ar, CUT, T("06_arian_locked") - 0.2, L_AR, EAST, name="punching_bag", speed=0.9)
stand(ar, T("06_arian_locked") - 0.2, T_GRAB - 0.4, L_AR, heading(L_AR, L_ME), name="breathing_idle", blend=8, speed=1.5)
stand(ar, T_GRAB - 0.4, T_GRAB + 0.9, L_AR, 0.0, name="picking_up", blend=8, speed=1.6, loop=False, src=1.0)
stand(ar, T_GRAB + 0.9, HITS[0] - 1.0, L_AR, heading(L_AR, L_ME), name="breathing_idle", blend=8, speed=1.5)
for k, th in enumerate(HITS):
    stand(ar, th - 1.0, th + 0.3 if k < 2 else T_DOOR + 0.3, L_AR, EAST, name="cross_punch", blend=6, loop=False, speed=1.4)
t_ar = walk_path(ar, T_DOOR + 0.3, [L_AR, DOOR_EXIT, V(2.0, 13.9, ROOF), R_AR], speed=2.2)
stand(ar, t_ar, T("12_arian_gym") - 0.3, R_AR, EAST, name="breathing_idle", speed=1.3)
stand(ar, T("12_arian_gym") - 0.3, E("12_arian_gym") + 0.3, R_AR, heading(R_AR, R_MA), name="hands_forward_gesture", blend=6)
stand(ar, E("12_arian_gym") + 0.3, T("16_arian_go") - 0.6, R_AR, heading(R_AR, R_ME), name="breathing_idle", blend=8, speed=1.3)
stand(ar, T("16_arian_go") - 0.6, T_BACK - 0.6, R_AR, heading(R_AR, R_ME), name="breathing_idle", blend=6, speed=0.8)
walk_path(ar, T_BACK - 0.6, [R_AR, V(1.0, 13.7, ROOF), DOOR_EXIT, V(HX1 - 0.5, 13.5, ROOF), V(-5.4, 11.8, ROOF)], speed=2.6)

# --- Mahsa: in front of me; turns round to us; leaves; the landing; looks for Kian on the roof
mh = CH["mahsa"]
sit(mh, 0.0, T("04_mahsa_roof") - 0.5, seat_pos("mahsa"))
sit(mh, T("04_mahsa_roof") - 0.5, LEAVE["mahsa"][0], seat_pos("mahsa"), facing=60.0, name="sitting_talking", blend=8)
stand_up(mh, LEAVE["mahsa"][0], seat_pos("mahsa"), blend=8)
stand(mh, LEAVE["mahsa"][0] + STAND, LEAVE["mahsa"][1], seat_pos("mahsa"), 180.0)
walk_path(mh, LEAVE["mahsa"][1], LEAVE["mahsa"][2], speed=WALK, t_stop=CUT)
stand(mh, CUT, T_DOOR + 1.4, L_MA, heading(L_MA, L_AR), name="nervously_look_around")
t_mh = walk_path(mh, T_DOOR + 1.4, [L_MA, V(HX1 - 0.4, 13.6, ROOF), DOOR_EXIT, V(0.5, 12.6, ROOF), R_MA], speed=1.9)
stand(mh, t_mh, T("11_mahsa_kian") - 0.3, R_MA, EAST, name="breathing_idle", speed=1.3)
stand(mh, T("11_mahsa_kian") - 0.3, E("12_arian_gym") + 0.5, R_MA, heading(R_MA, R_ME), name="looking_around", blend=6)
stand(mh, E("12_arian_gym") + 0.5, END + 0.5, R_MA, heading(R_MA, R_ME), name="nervously_look_around", blend=8)

# --- Mr Kazemi: at the board; turns to the window; sends us out; the landing; the roof; «nobody goes down»
ka = CH["kazemi"]
K0 = V(-0.9, 1.6)
stand(ka, 0.0, T_ALARM, K0, 0.0, name="breathing_idle")
stand(ka, T_ALARM, T("03_kazemi_roof") - 0.3, K0, heading(K0, (WX, 4.0)), name="nervously_look_around", blend=8)
stand(ka, T("03_kazemi_roof") - 0.3, E("05_kazemi_run") + 0.3, K0, 0.0, name="hands_forward_gesture", blend=6)
K_DOOR = V(-3.3, 5.6)
t_k = walk_path(ka, E("05_kazemi_run") + 0.3, [K0, V(-3.0, 1.4), K_DOOR], speed=1.6)
stand(ka, t_k, LEAVE["me"][1] + 4.0, K_DOOR, heading(K_DOOR, (1.0, 4.0)), name="hands_forward_gesture", blend=6, src=0.5)
walk_path(ka, LEAVE["me"][1] + 4.0, [K_DOOR, DOOR_IN, DOOR_OUT, V(CX, 9.0), CORR_N], speed=WALK, t_stop=CUT)
stand(ka, CUT, T_DOOR + 2.0, L_KA, heading(L_KA, L_AR), name="breathing_idle", speed=1.8)
t_ka = walk_path(ka, T_DOOR + 2.0, [L_KA, V(HX1 - 0.4, 13.3, ROOF), DOOR_EXIT, V(2.0, 11.8, ROOF), R_KA], speed=1.8)
stand(ka, t_ka, T("15_kazemi_nobody") - 0.3, R_KA, EAST, name="breathing_idle", speed=1.2)
stand(ka, T("15_kazemi_nobody") - 0.3, E("15_kazemi_nobody") + 0.4, R_KA, heading(R_KA, R_AR), name="pointing", blend=6)
stand(ka, E("15_kazemi_nobody") + 0.4, END + 0.5, R_KA, heading(R_KA, R_AR), name="breathing_idle", blend=8, speed=1.3)
HIDE["kazemi"] = [(0.0, False)]

print("STAGE # --- the students on the roof", round(time.time() - _T0), flush=True)
# --- the students on the roof: they come out of the door after us and stand along the east parapet
ROOF_SPOTS = []
for k in range(len(STUD)):
    ROOF_SPOTS.append(V(3.55 - 0.9 * (k % 3) - RND.uniform(0, 0.3), 5.5 + 1.15 * (k // 3) + (0 if k // 3 < 5 else 1.8) - 3.0, ROOF))
for k, w in enumerate(STUD):
    ch = CH[w]
    t_in = T_DOOR + 2.6 + 0.55 * k
    sp = ROOF_SPOTS[k]
    t_a = walk_path(ch, t_in, [DOOR_EXIT - V(0.6, 0, 0), DOOR_EXIT, V(1.5, sp.y + 0.6, ROOF), sp], speed=1.8)
    stand(ch, t_a, END + 0.5, sp, EAST + RND.uniform(-25, 25), name=RND.choice(("breathing_idle", "looking_around", "nervously_look_around")),
          src=RND.uniform(0, 3))
    HIDE[w] = [(0.0, False), (min(LEAVE[w][1] + path_len(LEAVE[w][2]) / WALK, CUT), True), (t_in, False)]

for o in MESHES:
    o.hide_viewport = True

# extinguisher: off the wall into Arian's right hand
ext_hand.parent = ar.rig
ext_hand.parent_type = "BONE"
ext_hand.parent_bone = "hand_r"
ext_hand.location = (0.0, 0.12, 0.05)
ext_hand.rotation_euler = (math.radians(90), 0, 0)
for o in ext_wall_parts:
    visible(o, [(0, True), (T_GRAB + 0.3, False)])
for o in ext_hand_parts:
    visible(o, [(0, False), (T_GRAB + 0.3, True), (T_DOOR + 1.0, False)])

print("STAGE # ----------------------------", round(time.time() - _T0), flush=True)
# ------------------------------------------------------------------ necks: heads turn to what people look at
def neck_rig(ch):
    rig = ch.rig
    tgt = P.empty(f"{ch.name} neck target")
    for bone, infl in (("neck_01", 0.45), ("head", 1.0)):
        pb = rig.pose.bones[bone]
        fwd = pb.bone.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0))
        ax = max((("TRACK_X", fwd.x), ("TRACK_NEGATIVE_X", -fwd.x), ("TRACK_Z", fwd.z), ("TRACK_NEGATIVE_Z", -fwd.z)),
                 key=lambda a_: a_[1])[0]
        c = pb.constraints.new("LOCKED_TRACK")
        c.target, c.lock_axis, c.track_axis, c.influence = tgt, "LOCK_Y", ax, infl
    return tgt


def head_pos(ch):
    r = ch.rig
    return (r.matrix_world @ r.pose.bones["head"].matrix).translation + Vector((0, 0, 0.1))


def body_fwd(ch):
    m = ch.rig.matrix_world.to_3x3()
    v = m @ Vector((0, -1, 0))
    v.z = 0
    return v.normalized() if v.length > 1e-4 else Vector((0, -1, 0))


rig_me = me.rig


def my_eye():
    hm = rig_me.matrix_world @ rig_me.pose.bones["head"].matrix
    return hm.translation + Vector((0, 0, 0.1)) + body_fwd(me) * 0.1


def H_(w):
    return lambda: head_pos(CH[w])


def P_(v):
    return lambda: Vector(v)


WINDOW = V(WX, 4.0, 1.6)
DAM_PT = Vector((face_c.x, face_c.y, VALLEY_Z + DAM_H * 0.55))
WAVE_PT = lambda: Vector((UAX.x * wave_d(t_now[0]) - UAX.x * 20, UAX.y * wave_d(t_now[0]) - UAX.y * 20, VALLEY_Z + 60))  # noqa: E731
t_now = [0.0]
BOARD_PT = V(-0.5, 0.0, 1.5)
LOOK = {
    "arian": [(0, BOARD_PT), (0.8, "glass"), (2.6, "me"), (4.4, "glass"), (T_ALARM + 0.3, "phone"), (T_CRACK - 0.5, WINDOW),
              (T("03_kazemi_roof") - 0.2, H_("kazemi")), (T("04_mahsa_roof"), H_("mahsa")), (T_STAND, None),
              (CUT, P_(V(HX1, 13.5, ROOF + 1.1))), (T("07_kazemi_key") - 0.2, H_("kazemi")), (E("07_kazemi_key"), P_(EXT_P)),
              (T_GRAB + 0.8, P_(V(HX1, 13.1, ROOF + 1.0))), (T_DOOR + 0.3, None), (t_ar, P_(VALLEY_PT)),
              (T("11_mahsa_kian") + 0.5, H_("mahsa")), (E("12_arian_gym") + 0.3, "me"), (T_RING, "phone"),
              (T_EAR + 0.2, "me"), (T("15_kazemi_nobody"), H_("kazemi")), (T("16_arian_go") - 0.4, "me"), (T_BACK - 0.6, None)],
    "mahsa": [(0, BOARD_PT), (T_ALARM + 0.3, "phone"), (T_CRACK - 0.4, WINDOW), (T("03_kazemi_roof"), H_("kazemi")),
              (T("04_mahsa_roof") - 0.3, "me"), (E("04_mahsa_roof") + 0.3, H_("kazemi")), (T_STAND, None),
              (CUT, H_("arian")), (T_DOOR + 1.3, None), (t_mh, P_(VALLEY_PT)), (T("11_mahsa_kian") - 0.3, None),
              (T("12_arian_gym"), H_("arian")), (T_RING + 0.3, "me"), (T("15_kazemi_nobody"), H_("kazemi")),
              (T("16_arian_go"), H_("arian"))],
    "kazemi": [(0, H_("arian")), (T_ALARM, None), (T_CRACK - 0.3, WINDOW), (T("03_kazemi_roof") - 0.2, "me"),
               (T("04_mahsa_roof"), H_("mahsa")), (E("04_mahsa_roof"), "me"), (E("05_kazemi_run") + 0.3, None),
               (CUT, H_("arian")), (T("07_kazemi_key"), "me"), (E("07_kazemi_key") + 0.4, H_("arian")), (T_DOOR + 1.9, None),
               (t_ka, P_(VALLEY_PT)), (T("10_kazemi_closer") - 0.2, "me"), (E("10_kazemi_closer"), P_(VALLEY_PT)),
               (T("11_mahsa_kian"), H_("mahsa")), (T_RING + 0.5, "me"), (T("15_kazemi_nobody") - 0.2, H_("arian")),
               (E("15_kazemi_nobody") + 0.3, "me")],
}
for w in STUD:
    pos = seat_pos(w)
    LOOK[w] = [(0, BOARD_PT), (T_ALARM + RND.uniform(0.1, 0.6), V(pos.x, pos.y - 0.4, 0.5)),
               (T_CRACK - RND.uniform(0.0, 0.6), WINDOW), (T("03_kazemi_roof") + RND.uniform(0, 0.5), H_("kazemi")),
               (LEAVE[w][0], None), (T_DOOR + 3.0, P_(VALLEY_PT))]

# my phone (right hand, IK): the alert (T_ALARM..T_CRACK), Kian's call (T_RING..), at my ear (T_EAR..T_EAR_OFF)
glow = P.emit("Phone glow", (0.75, 0.85, 1.0), 3.0)
phone = P.box((0, 0, 0), (0.075, 0.009, 0.15), P.mat("Phone body", (0.05, 0.05, 0.06), 0.3), "My phone", bevel=0.004)
scr = P.plane((0, -0.0052, 0), (0.066, 0.138), glow, rot=(math.radians(90), 0, 0), name="My phone screen")
scr.parent = phone
phone.rotation_mode = "QUATERNION"
PHONE_ON = [(T_ALARM - 0.1, T_CRACK - 0.2), (T_RING - 0.2, T_EAR_OFF + 0.4)]
tgt_h = P.empty("Phone hand target")
ik = rig_me.pose.bones["lowerarm_r"].constraints.new("IK")
ik.target, ik.chain_count = tgt_h, 2
ik_keys = [(0, 0.0)]
for a, b in PHONE_ON:
    ik_keys += [(a - 0.3, 0.0), (a + 0.3, 1.0), (b - 0.2, 1.0), (b + 0.3, 0.0)]
for t, v in ik_keys:
    ik.influence = v
    ik.keyframe_insert("influence", frame=max(1, fr(t)))
for o in MESHES:
    o.hide_viewport = True
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    hold = my_eye() + body_fwd(me) * 0.3 + Vector((0, 0, -0.24)) + body_fwd(me).cross(Vector((0, 0, 1))) * -0.05
    ear = my_eye() - body_fwd(me).cross(Vector((0, 0, 1))) * 0.13 + Vector((0, 0, -0.03))
    u = seg(t, T_EAR - 0.4, T_EAR + 0.3) * (1 - seg(t, T_EAR_OFF - 0.3, T_EAR_OFF + 0.4))
    tgt_h.location = hold.lerp(ear, u)
    tgt_h.keyframe_insert("location", frame=f)
    if any(a_ - 0.5 <= t <= b_ + 0.5 for a_, b_ in PHONE_ON):
        bpy.context.view_layer.update()
        hb = rig_me.pose.bones["hand_r"]
        h0, h1 = rig_me.matrix_world @ hb.head, rig_me.matrix_world @ hb.tail
        p = h1 + (h1 - h0).normalized() * 0.05 + Vector((0, 0, 0.03))
        phone.location = p
        phone.rotation_quaternion = (my_eye() - p).normalized().to_track_quat("-Y", "Z")
        phone.keyframe_insert("location", frame=f)
        phone.keyframe_insert("rotation_quaternion", frame=f)
print("phone done", flush=True)
ph_vis = [(0, False)]
for a, b in PHONE_ON:
    ph_vis += [(a, True), (b + 0.3, False)]
for o in (phone, scr):
    visible(o, ph_vis)


def resolve(x):
    if x is None:
        return None
    if isinstance(x, str):
        if x == "me":
            return my_eye()
        if x == "phone":
            return phone.matrix_world.translation.copy()
        if x == "glass":
            return glass.matrix_world.translation.copy()
    if callable(x):
        return x()
    return Vector(x)


NECK, D_PREV = {}, {}
for w, ch in CH.items():
    if w != "me" and w in LOOK:
        NECK[w] = neck_rig(ch)
for o in MESHES:
    o.hide_viewport = True
for f in FR:                                       # one pass over the frames for every neck
    t = tof(f)
    t_now[0] = t
    sc.frame_set(f)
    for w, tgt in NECK.items():
        ch = CH[w]
        cur = None
        for a_, x in LOOK[w]:
            if t >= a_:
                cur = x
        hp = head_pos(ch)
        p = resolve(cur)
        bf = body_fwd(ch)
        want = (p - hp) if p is not None else bf.copy()
        flat = Vector((want.x, want.y, 0))
        if flat.length < 1e-4:
            flat = bf.copy()
        ang = bf.xy.angle_signed(flat.xy)
        ang = max(-math.radians(80), min(math.radians(80), ang))
        c_, s_ = math.cos(-ang), math.sin(-ang)
        d = Vector((bf.x * c_ - bf.y * s_, bf.x * s_ + bf.y * c_, 0)).normalized()
        d.z = max(-0.5, min(0.4, want.normalized().z)) if p is not None else 0.0
        dp = D_PREV.get(w)
        d = d if dp is None else dp.lerp(d, 0.3).normalized()
        D_PREV[w] = d
        tgt.location = hp + d * 2.0
        tgt.keyframe_insert("location", frame=f)
    if f % 240 == 0:
        print("necks", f, "/", N, flush=True)
for o in MESHES:
    o.hide_viewport = True

print("STAGE # faces: worry", round(time.time() - _T0), flush=True)
# faces: worry + the lips follow the real voices
LS = lipsync.Voices(fps=FPS)
for a, b, who, text, fn in LINES:
    if who in CH:
        LS.add(who, os.path.join(HERE, "voices", fn + ".mp3"), a)
WORRY = {"arian": [(0, 0.3), (0.8, 1.2), (T_ALARM, 1.7), (T_CRACK, 2.0)],
         "mahsa": [(0, 0.2), (T_ALARM, 1.6), (T_CRACK, 2.0)],
         "kazemi": [(0, 0.1), (T_ALARM, 1.5), (T_CRACK, 1.9)]}
for w, ch in CH.items():
    if w == "me":
        continue
    sk = ch.body.data.shape_keys
    for f in range(1, N + 1, 1 if w in WORRY else 3):
        t = tof(f)
        v = 0.0
        for a_, x in WORRY.get(w, [(0, 0.1), (T_ALARM, 1.3), (T_CRACK, 1.8)]):
            if t >= a_:
                v = x
        lv = LS.level(w, t)
        st = dict(t=t, seed=ch.seed, worry=v, talking=lv if lv > 0.03 else False, zombie=0.0)
        for kname, val in anim.face(st).items():
            if kname in ch.keys:
                ch._put(sk, f'key_blocks["{kname}"].value', 0, f, max(0.0, min(1.0, val)))
    ch.flush()

for w, ev in HIDE.items():
    for t, h in ev:
        for o in CH[w].objects:
            if o.type in ("MESH", "CURVE"):
                o.hide_render = h if o.get("vis", 1) else True
                o.keyframe_insert("hide_render", frame=max(1, fr(t)))

# ------------------------------------------------------------------ light: day, the class lamps, the stair house
w_ = bpy.data.worlds.new("Day")
sc.world = w_
w_.use_nodes = True
bgn = next(n for n in w_.node_tree.nodes if n.type == "BACKGROUND")
sky = w_.node_tree.nodes.new("ShaderNodeTexSky") if False else None
bgn.inputs["Color"].default_value = (0.55, 0.72, 0.95, 1)
bgn.inputs["Strength"].default_value = 1.1
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sc.collection.objects.link(sun)
sun.data.energy, sun.data.color, sun.data.angle = 3.6, (1.0, 0.95, 0.86), math.radians(2)
sun.rotation_euler = (math.radians(42), 0, math.radians(-120))
class_l = [P.area_light((x, y, 2.9), (x, y, 0), 140, 1.2, (1.0, 0.97, 0.9), size_y=0.4, name="Class lamp light")
           for x in (-2.0, 2.0) for y in (2.0, 6.0)]
win_l = P.area_light((WX + 0.3, 4.0, 1.8), (0, 4.0, 1.0), 900, 1.6, (0.9, 0.95, 1.0), size_y=6.0, name="Window light")
corr_l = [P.area_light((CX, y, 2.9), (CX, y, 0), 90, 0.3, (1.0, 0.97, 0.9), size_y=1.4, name="Corridor light")
          for y in (-2.0, 2.5, 7.0, 11.5)]
door_day = P.area_light((HX1 + 0.6, 13.5, ROOF + 1.2), (HX0, 13.5, ROOF + 1.0), 0, 1.0, (1.0, 0.97, 0.9), size_y=2.0, name="Door day")
lamp_e = LAMP.node_tree.nodes["Emission"].inputs["Strength"] if "Emission" in LAMP.node_tree.nodes else None
for f in FR:
    t = tof(f)
    flick = 1.0 if not (T_ALARM <= t <= T_ALARM + 2.0) else (0.3 if int(t * 9) % 3 == 0 else 1.0)
    for l_ in class_l:
        l_.data.energy = 140 * flick
        l_.data.keyframe_insert("energy", frame=f)
    door_day.data.energy = 300 * seg(t, T_DOOR, T_DOOR + 0.6) * (1 - seg(t, T_OUT + 2.0, T_OUT + 3.0))
    door_day.data.keyframe_insert("energy", frame=f)
    if lamp_e is not None:
        lamp_e.default_value = 1.6 * flick
        lamp_e.keyframe_insert("default_value", frame=f)

# ------------------------------------------------------------------ me: no head in my own eyes
for o in me.objects:
    if o.type in ("MESH", "CURVE") and o is not me.body and not any(s in o.name.lower() for s in ("sweater", "trousers", "sneaker")):
        if o.animation_data:
            o.animation_data_clear()
        o.hide_render = True
        o.hide_viewport = True
_md = me.body.modifiers.new("Hide my head", "MASK")
_md.vertex_group, _md.invert_vertex_group, _md.threshold = "head", True, 0.35

print("STAGE # ----------------------------", round(time.time() - _T0), flush=True)
# ------------------------------------------------------------------ POV camera: snaps to a target and holds; lens zooms on the dam / the wave
GLASS_LOOK = lambda: glass.matrix_world.translation + Vector((0, 0, 0.05))  # noqa: E731
CAM = [(0.0, P_(BOARD_PT), 0.2), (0.9, H_("arian"), 0.45), (2.5, GLASS_LOOK, 0.4), (T_ALARM - 0.1, H_("arian"), 0.5),
       (T_ALARM + 0.5, "phone", 0.5), (T_CRACK - 0.9, P_(DAM_PT), 0.35), (T("03_kazemi_roof") - 0.4, H_("kazemi"), 0.45),
       (T("04_mahsa_roof") - 0.2, H_("mahsa"), 0.5), (T("05_kazemi_run") - 0.2, H_("kazemi"), 0.5),
       (LEAVE["me"][0] + 0.3, H_("arian"), 0.4), (LEAVE["me"][1], "walk", 0.25),
       (CUT, H_("arian"), 1.0), (T("06_arian_locked") + 0.8, P_(V(HX1, 13.1, ROOF + 1.0)), 0.4),
       (T("07_kazemi_key") - 0.2, H_("kazemi"), 0.45), (T_GRAB - 0.3, H_("arian"), 0.4),
       (HITS[0] - 0.6, P_(V(HX1, 13.1, ROOF + 1.0)), 0.35), (T_DOOR + 0.1, P_(V(HX1 + 3, 13.5, ROOF + 1.6)), 0.3),
       (T_OUT, "walk", 0.2), (T_WAVE, WAVE_PT, 0.25), (T("10_kazemi_closer") + 0.2, H_("kazemi"), 0.4),
       (E("10_kazemi_closer") + 0.2, WAVE_PT, 0.35), (T("11_mahsa_kian") - 0.2, H_("mahsa"), 0.45),
       (T("12_arian_gym") - 0.2, H_("arian"), 0.45), (T_RING - 0.1, "phone", 0.5), (T_EAR - 0.2, H_("arian"), 0.35),
       (T("13_kian_door") + 1.5, P_(VALLEY_PT), 0.2), (T("14_me_coming") - 0.3, H_("arian"), 0.4),
       (T("15_kazemi_nobody") - 0.2, H_("kazemi"), 0.5), (T("16_arian_go") - 0.4, H_("arian"), 0.5),
       (T_BACK + 0.2, "walk", 0.25)]
LENS = [(0.0, 14.0), (T_CRACK - 0.9, 14.0), (T_CRACK - 0.2, 70.0), (T("03_kazemi_roof") - 0.8, 70.0),
        (T("03_kazemi_roof") - 0.2, 14.0), (T_WAVE, 14.0), (T_WAVE + 0.8, 40.0), (T("10_kazemi_closer"), 40.0),
        (T("10_kazemi_closer") + 0.5, 14.0), (E("10_kazemi_closer") + 0.2, 14.0), (E("10_kazemi_closer") + 0.8, 26.0),
        (T("11_mahsa_kian") - 0.3, 26.0), (T("11_mahsa_kian") + 0.2, 14.0), (END, 14.0)]


def lens_at(t):
    for (a, la), (b, lb) in zip(LENS, LENS[1:]):
        if a <= t <= b:
            return la + (lb - la) * seg(t, a, b)
    return LENS[-1][1]


cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.sensor_width, cam.data.clip_start, cam.data.clip_end = 36, 0.04, 9000.0
d_prev = q_prev = eye_prev = None
LOOKBACK = []
for o in MESHES:
    o.hide_viewport = True
for f in FR:
    t = tof(f)
    t_now[0] = t
    sc.frame_set(f)
    cur, sp = CAM[0][1], CAM[0][2]
    for a_, x, s_ in CAM:
        if t >= a_:
            cur, sp = x, s_
    eye = my_eye()
    eye = eye if eye_prev is None or f == fr(CUT) else eye_prev.lerp(eye, 0.6)
    eye_prev = eye.copy()
    rumble = 0.012 * seg(t, T_GLASS, T_GLASS + 1.0) * (1 - seg(t, T_STAND, T_STAND + 3.0)) * (1 + 1.5 * seg(t, T_CRACK, T_BREAK + 1))
    eye += Vector((rumble * math.sin(t * 37), rumble * math.cos(t * 29), rumble * 0.5 * math.sin(t * 41)))
    if cur == "walk":
        tp = eye + body_fwd(me) * 3.0 + Vector((0, 0, -0.25))
    else:
        tp = resolve(cur)
    want = (tp - eye).normalized()
    d = want if d_prev is None or f == fr(CUT) else d_prev.lerp(want, sp).normalized()
    d_prev = d
    bfm = body_fwd(me)
    LOOKBACK.append((f, Vector((d.x, d.y, 0)).normalized().dot(bfm) < math.cos(math.radians(70)) if Vector((d.x, d.y, 0)).length > 1e-3 else False))
    cam.location = eye
    q = d.to_track_quat("-Z", "Y")
    if q_prev is not None and q_prev.dot(q) < 0:
        q.negate()
    q_prev = q
    cam.rotation_quaternion = q
    cam.data.lens = lens_at(t)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
for o in MESHES:
    o.hide_viewport = True
# looking back over my shoulder the camera would see my own neck from inside: hide my body on those frames
prev_h = None
for f, h in LOOKBACK:
    if h != prev_h:
        for o in me.objects:
            if o.type in ("MESH", "CURVE") and (o is me.body or any(s_ in o.name.lower() for s_ in ("sweater", "trousers", "sneaker"))):
                o.hide_render = h
                o.keyframe_insert("hide_render", frame=f)
        prev_h = h
print("looking back on", sum(h for _, h in LOOKBACK), "frames", flush=True)
for c in CLIP.values():
    bpy.data.objects.remove(c.arm)

# ------------------------------------------------------------------ render settings, stills, save
for o in SLEEP:
    o.hide_viewport = False
for o in MESHES:
    o.hide_viewport = not o["vis"]
for o in me.objects:
    if o.hide_render and o is not me.body and not any(s_ in o.name.lower() for s_ in ("sweater", "trousers", "sneaker")):
        o.hide_viewport = True
print("STAGE wake", round(time.time() - _T0), flush=True)
sc.frame_set(1)
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.render.use_persistent_data = True
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
print("BEATS", dict(T_ALARM=T_ALARM, T_CRACK=T_CRACK, T_BREAK=T_BREAK, T_CLOCK=T_CLOCK, T_STAND=T_STAND, CUT=CUT,
                    T_GRAB=T_GRAB, HITS=HITS, T_LOCK=T_LOCK, T_DOOR=T_DOOR, T_OUT=T_OUT, T_WAVE=T_WAVE, T_RING=T_RING,
                    T_EAR=T_EAR, T_BACK=T_BACK, T_BLACK=T_BLACK, END=END), flush=True)
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for tt in [float(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(fr(tt))
        sc.render.filepath = os.path.join(HERE, "test", f"s_{tt:06.2f}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "t1.blend"))
print("FILM DONE", flush=True)
