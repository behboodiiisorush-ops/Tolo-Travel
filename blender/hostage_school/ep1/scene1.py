"""«مدرسه‌ی گروگان‌ها» قسمت ۱ — صحنه ۱ «شروع عادی» (9:41 a.m., a normal school morning). 16:9, colour.
The «در رو باز نکن» look (puppets, ink outlines, hard cinematic light, Cycles) in colour.
    ../../cast/bpy.sh scene1.py --still 40,200,...   -> test/s_XXXX.png
    ../../cast/bpy.sh scene1.py --save               -> s1.blend (render.py renders it, the camera per shot)
School coordinates follow sheets/school_map.png (metres; x east, y north; the first floor is at z = 3.2).
"""
import bpy, sys, os, math, json
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (HERE, ROOT, os.path.join(ROOT, "..", "cast"), os.path.join(ROOT, "..", "studio"), os.path.join(ROOT, "..", "puppets")):
    sys.path.insert(0, p)
bpy.ops.wm.read_factory_settings(use_empty=True)
import hs_cast as HC   # noqa: E402
import mocap, lipsync  # noqa: E402
import props as P      # noqa: E402
import puppets as PP   # noqa: E402
import cast            # noqa: E402
from lines1 import SHOTS, LINES, END, FPS, fr, shot_at  # noqa: E402

cast.STYLE = cast.CARTOON
N = int(END * FPS)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
MOC = os.path.join(ROOT, "..", "mocap")
Z1 = 3.2                                   # first floor level


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


_M = {}


def M(name, rgb, glow=0.12):
    if name not in _M:
        _M[name] = PP.toon_mat("set " + name, rgb, glow)
    return _M[name]


def box(loc, size, mat, name="Set"):
    return P.box(loc, size, mat if not isinstance(mat, tuple) else M(str(mat), mat), name)


def emit(name, rgb, strength):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*rgb, 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


C_WALL = M("facade", (0.93, 0.91, 0.86))
C_TRIM = M("trim", (0.32, 0.34, 0.38))
C_GLASS = M("glass dark", (0.22, 0.32, 0.42), 0.25)
C_IN = M("inner wall", (0.95, 0.93, 0.88))
C_FLOOR = M("floor", (0.62, 0.55, 0.46))
C_CEIL = M("ceiling", (0.96, 0.96, 0.95))
C_WOOD = M("wood", (0.66, 0.48, 0.3))
C_METAL = M("metal", (0.55, 0.57, 0.6))
C_DOOR = M("door", (0.52, 0.36, 0.22))
C_BOARD = M("board", (0.12, 0.3, 0.22), 0.08)
C_LOCK = [M("locker blue", (0.22, 0.45, 0.72)), M("locker teal", (0.2, 0.6, 0.58)), M("locker yellow", (0.95, 0.75, 0.25))]

# ------------------------------------------------------------------ the building shell (47 x 23 m, two floors)
BW, BD, BH = 47.0, 23.0, 6.6
T = 0.25
WIN_X = [1.0 + 3.6 * k for k in range(13)]          # window holes x0 (2.4 m wide)
ROOM_X = (18.0, 30.0)                                # classroom 203 (the only furnished room on the facade)


def facade(y):
    """South facade at y with window holes (ground floor 0.9-2.5, first floor 4.0-5.8) and the entrance."""
    for z0, z1, top in ((0.0, 0.9, None), (2.5, 4.0, None), (5.8, BH, None)):
        box((BW / 2, y, (z0 + z1) / 2), (BW, T, z1 - z0), C_WALL, "Facade band")
    for zr in ((0.9, 2.5), (4.0, 5.8)):
        z0, z1 = zr
        edges = [0.0]
        for x0 in WIN_X:
            if zr[0] < 3 and 20.6 <= x0 <= 26.0:     # the entrance gap on the ground floor (x 21-27)
                continue
            edges += [x0, x0 + 2.4]
        edges.append(BW)
        if zr[0] < 3:
            edges = sorted(set(edges + [21.0, 27.0]))
        for a, b in zip(edges[0::2], edges[1::2]):
            if b > a:
                box(((a + b) / 2, y, (z0 + z1) / 2), (b - a, T, z1 - z0), C_WALL, "Facade pier")
        for x0 in WIN_X:
            inside_room = zr[0] > 3 and ROOM_X[0] <= x0 and x0 + 2.4 <= ROOM_X[1]
            if zr[0] < 3 and 20.6 <= x0 <= 26.0:
                continue
            box((x0 + 1.2, y - 0.02, z0 + 0.04), (2.5, T + 0.06, 0.08), C_TRIM, "Sill")
            box((x0 + 1.2, y, z1 - 0.04), (2.5, T + 0.06, 0.08), C_TRIM, "Lintel")
            box((x0 + 1.2, y, (z0 + z1) / 2), (0.06, T + 0.04, z1 - z0), C_TRIM, "Mullion")
            if not inside_room:                      # unfurnished rooms: dark glass
                box((x0 + 1.2, y + 0.08, (z0 + z1) / 2), (2.4, 0.04, z1 - z0), C_GLASS, "Window glass")
    # the entrance: glass doors under a canopy
    box((24.0, y + 0.1, 1.25), (5.8, 0.06, 2.5), C_GLASS, "Entrance glass")
    box((24.0, y - 0.9, 3.1), (7.0, 1.8, 0.18), C_TRIM, "Canopy")
    for x in (21.2, 26.8):
        box((x, y - 1.6, 1.55), (0.15, 0.15, 3.1), C_TRIM, "Canopy post")


facade(0.0)
box((BW / 2, BD, BH / 2), (BW, T, BH), C_WALL, "Back wall")
for x in (0.0, BW):
    box((x, BD / 2, BH / 2), (T, BD, BH), C_WALL, "Side wall")
box((BW / 2, BD / 2, BH + 0.15), (BW + 0.4, BD + 0.4, 0.3), C_TRIM, "Roof")
box((BW / 2, BD / 2, Z1 - 0.1), (BW, BD, 0.2), C_FLOOR, "First floor slab")
box((BW / 2, BD / 2, 0.05), (BW, BD, 0.1), C_FLOOR, "Ground floor slab")
box((BW / 2, BD / 2, Z1 + 3.0 + 0.05), (BW, BD, 0.1), C_CEIL, "First floor ceiling")
# ------------------------------------------------------------------ the yard, the fence, the gate, the street
box((24, -30, -0.05), (160, 60, 0.1), M("asphalt", (0.45, 0.46, 0.47), 0.1), "Yard")
box((24, -17.5, 0.0), (160, 5.0, 0.04), M("street", (0.2, 0.21, 0.22), 0.06), "Street")
for x in range(-56, 104, 6):
    box((x, -17.5, 0.03), (2.5, 0.15, 0.01), M("road line", (0.95, 0.95, 0.9)), "Road line")
box((24, -14.4, 0.06), (160, 1.2, 0.12), M("sidewalk", (0.7, 0.7, 0.68)), "Sidewalk")
for x0, x1 in ((-56.0, 20.0), (28.0, 104.0)):
    box(((x0 + x1) / 2, -13.6, 0.9), (x1 - x0, 0.06, 1.8), M("fence", (0.18, 0.2, 0.22)), "Fence")
for x in (20.0, 28.0):
    box((x, -13.6, 1.1), (0.4, 0.4, 2.2), C_TRIM, "Gate post")
import random
_r = random.Random(4)
for k in range(9):
    x = [-14, -8, 4, 10, 34, 40, 52, 60, -20][k]
    y = _r.uniform(-11, -6)
    P.cyl((x, y, 0), (x, y, 1.8), 0.15, M("trunk", (0.4, 0.28, 0.18)), "Tree trunk")
    s = P.sphere((x, y, 3.0), 1.6, M("leaves", (0.35, 0.62, 0.3)), "Tree")
for x in range(2, 46, 4):                             # bike stands and planters along the facade
    box((x + 0.5, -1.2, 0.3), (1.6, 0.6, 0.6), M("planter", (0.58, 0.56, 0.52)), "Planter")
    P.sphere((x + 0.5, -1.2, 0.75), 0.5, M("bush", (0.3, 0.55, 0.28)), "Bush")
# the far side of the street: a row of simple houses (no signs)
for k, x in enumerate(range(-50, 100, 14)):
    hc = [(0.85, 0.78, 0.66), (0.72, 0.8, 0.86), (0.88, 0.72, 0.62), (0.78, 0.84, 0.72)][k % 4]
    box((x, -27, 4.0), (11, 8, 8.0), M(f"house {k % 4}", hc), "House")
    box((x, -27, 8.4), (11.4, 8.4, 0.5), C_TRIM, "House roof")
    for wx in (-3, 0, 3):
        for wz in (2.0, 5.2):
            box((x + wx, -22.95, wz), (1.4, 0.06, 1.6), C_GLASS, "House window")

# ------------------------------------------------------------------ the upstairs corridor (y 8-11) and classroom 203
box((BW / 2, 8.0, Z1 + 1.5), (BW, 0.15, 3.0), C_IN, "Corridor south wall")      # (door holes are covered below)
box((BW / 2, 11.0, Z1 + 1.5), (BW, 0.15, 3.0), C_IN, "Corridor north wall")
DOORS_X = [7.0, 16.0, 27.1, 36.0, 45.0]
for k, dx in enumerate(DOORS_X):
    box((dx, 8.09, Z1 + 1.05), (1.0, 0.06, 2.1), C_DOOR, "Class door")
    box((dx, 8.1, Z1 + 2.15), (1.2, 0.08, 0.1), C_TRIM, "Door frame")
    for s in (-1, 1):
        box((dx + s * 0.55, 8.1, Z1 + 1.05), (0.1, 0.08, 2.1), C_TRIM, "Door frame")
    box((dx + 0.35, 8.14, Z1 + 1.0), (0.12, 0.04, 0.03), C_METAL, "Door handle")
    box((dx, 8.12, Z1 + 1.55), (0.3, 0.02, 0.5), C_GLASS, "Door window")
    box((dx - 1.6, 8.09, Z1 + 1.6), (1.0, 0.03, 0.7), M("notice board", (0.72, 0.55, 0.36)), "Notice board")
    for j in range(3):
        box((dx - 1.85 + j * 0.25, 8.07, Z1 + 1.6 + (j % 2) * 0.12), (0.18, 0.02, 0.24), M(f"paper {j}", [(0.98, 0.95, 0.7), (0.9, 0.95, 1.0), (1.0, 0.85, 0.85)][j]), "Notice")
for k, x in enumerate([i * 0.5 + 2.0 for i in range(84)]):                       # lockers on the north wall
    box((x, 10.72, Z1 + 0.95), (0.48, 0.5, 1.9), C_LOCK[(k // 6) % 3], "Locker")
    box((x + 0.15, 10.46, Z1 + 1.05), (0.03, 0.02, 0.15), C_METAL, "Locker handle")
cl_m = emit("Ceiling light", (1.0, 0.98, 0.94), 2.5)
for x in range(3, 46, 5):
    box((x, 9.5, Z1 + 2.97), (1.2, 0.4, 0.04), cl_m, "Corridor light panel")
for x in (8, 20, 32, 44):
    P.area_light((x, 9.5, Z1 + 2.9), (x, 9.5, Z1), 80, 2.0, (1.0, 0.97, 0.92), size_y=1.0, name="Corridor light")
# classroom 203: x 18-30, y 0-8, walls west/east; the facade (south) has its three windows
for x in ROOM_X:
    box((x, 4.0, Z1 + 1.5), (0.15, 8.0, 3.0), C_IN, "Class side wall")
box((24.0, 4.0, Z1 - 0.005), (12.0, 8.0, 0.02), M("class floor", (0.74, 0.62, 0.48)), "Class floor")
BOARD_X = ROOM_X[1] - 0.09
box((BOARD_X, 4.0, Z1 + 1.55), (0.04, 4.4, 1.3), C_BOARD, "Board")
box((BOARD_X + 0.01, 4.0, Z1 + 0.85), (0.1, 4.5, 0.06), C_WOOD, "Board ledge")
for k, (y0, z0, w) in enumerate([(3.0, 1.95, 1.3), (3.2, 1.7, 0.9), (4.6, 1.85, 1.1), (4.8, 1.5, 0.7), (3.4, 1.4, 1.2)]):
    box((BOARD_X - 0.025, y0, Z1 + z0), (0.01, w, 0.04), M("chalk", (0.95, 0.95, 0.9), 0.4), "Chalk writing")
# the wall clock above the board: 9:41
CLOCK = Vector((BOARD_X - 0.02, 4.0, Z1 + 2.55))
P.cyl(CLOCK + Vector((0.02, 0, 0)), CLOCK + Vector((-0.04, 0, 0)), 0.26, M("clock rim", (0.15, 0.15, 0.17)), "Clock rim")
P.cyl(CLOCK + Vector((-0.04, 0, 0)), CLOCK + Vector((-0.045, 0, 0)), 0.23, M("clock face", (0.98, 0.98, 0.96), 0.3), "Clock face")
for k in range(12):
    a = math.radians(k * 30)
    box(CLOCK + Vector((-0.05, 0.19 * math.sin(a), 0.19 * math.cos(a))), (0.01, 0.015, 0.04), C_TRIM, "Clock tick")


def hand(name, length, width, angle_deg):
    from mathutils import Matrix
    o = box(CLOCK + Vector((-0.06, 0, 0)), (0.01, width, length), C_TRIM, name)   # (P.box bakes the location)
    o.data.transform(Matrix.Translation(-(CLOCK + Vector((-0.06, 0, 0))) + Vector((0, 0, length / 2))))
    o.location = CLOCK + Vector((-0.06, 0, 0))
    o.rotation_euler = (math.radians(angle_deg), 0, 0)     # clockwise as seen from the room (looking +x)
    return o


hour = hand("Clock hour", 0.12, 0.025, 9 * 30 + 41 * 0.5)
minute = hand("Clock minute", 0.18, 0.018, 41 * 6 - 6)
second = hand("Clock second", 0.2, 0.006, 0)
for f in range(1, N + 1):                                     # the second hand ticks; at 59 s it moves the minute
    t = (f - 1) / FPS
    s_ = int(t) % 60
    second.rotation_euler = (math.radians(s_ * 6), 0, 0)
    second.keyframe_insert("rotation_euler", index=0, frame=f)
mt = 58.0                                                     # the minute hand clicks to 9:41 in shot 1.8
minute.keyframe_insert("rotation_euler", index=0, frame=1)
minute.keyframe_insert("rotation_euler", index=0, frame=fr(mt))
minute.rotation_euler = (math.radians(41 * 6), 0, 0)
minute.keyframe_insert("rotation_euler", index=0, frame=fr(mt) + 1)
for o in (second, minute):
    for fc in (o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(o.animation_data.action, "layers") else o.animation_data.action.fcurves):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
# room lights
for x in (21, 27):
    for y in (2.5, 5.5):
        box((x, y, Z1 + 2.97), (1.6, 0.5, 0.04), cl_m, "Class light panel")
    P.area_light((x, 4.0, Z1 + 2.9), (x, 4.0, Z1), 110, 2.5, (1.0, 0.97, 0.92), size_y=4.0, name="Class light")
# desks and chairs: students face the board (+x)
FWD = Vector((1, 0, 0))
SEATS = {"arian": (22.8, 1.9), "daniel": (22.8, 4.0), "sara": (25.0, 4.0), "s1": (25.0, 1.9), "s2": (25.0, 6.1),
         "s3": (22.8, 6.1), "s4": (20.6, 1.9), "s5": (20.6, 4.0)}
for who, (x, y) in SEATS.items():
    p = Vector((x, y, Z1))
    box(p + FWD * 0.05 + Vector((0, 0, 0.4)), (0.42, 0.42, 0.04), C_WOOD, "Chair seat")
    box(p - FWD * 0.18 + Vector((0, 0, 0.66)), (0.04, 0.42, 0.42), C_WOOD, "Chair back")
    for dx in (-0.17, 0.2):
        for dy in (-0.18, 0.18):
            box(p + Vector((dx, dy, 0.2)), (0.03, 0.03, 0.4), C_METAL, "Chair leg")
    box(p + FWD * 0.66 + Vector((0, 0, 0.74)), (0.55, 0.75, 0.04), C_WOOD, "Desk")
    for dx in (0.42, 0.9):
        for dy in (-0.33, 0.33):
            box(p + Vector((dx, dy, 0.37)), (0.03, 0.03, 0.74), C_METAL, "Desk leg")
    box(p + FWD * 0.6 + Vector((0, -0.12, 0.765)), (0.24, 0.17, 0.01), M("notebook", (0.95, 0.95, 0.92), 0.25), "Notebook")
box((28.3, 6.2, Z1 + 0.76), (0.8, 1.5, 0.05), C_WOOD, "Teacher desk")
box((28.3, 6.2, Z1 + 0.38), (0.7, 1.4, 0.74), C_WOOD, "Teacher desk body")

# ------------------------------------------------------------------ three black SUVs on the street (shot 1.9)
CAR_M, WIN_M, TYRE_M = M("car", (0.05, 0.05, 0.06), 0.05), M("car glass", (0.12, 0.14, 0.17), 0.1), M("tyre", (0.03, 0.03, 0.03))
CARS = []
for k in range(3):
    root = P.empty(f"SUV {k}")
    parts = [box((0, 0, 0.75), (4.8, 1.95, 0.9), CAR_M, "SUV body"), box((-0.3, 0, 1.55), (3.0, 1.85, 0.72), CAR_M, "SUV cabin"),
             box((0.95, 0, 1.55), (0.05, 1.7, 0.6), WIN_M, "SUV windscreen")]
    for wx in (-1.5, 1.5):
        for wy in (-0.95, 0.95):
            parts.append(P.cyl((wx, wy - 0.12, 0.38), (wx, wy + 0.12, 0.38), 0.38, TYRE_M, "SUV wheel"))
    for s in (-1, 1):
        parts.append(box((-0.3, s * 0.93, 1.55), (2.8, 0.03, 0.5), WIN_M, "SUV side window"))
    for o in parts:
        o.parent = root
    CARS.append(root)
for k, car in enumerate(CARS):                       # they drive from the west along the street, one behind the other
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        u = max(0.0, t - 58.0)
        x = -60.0 + 10.5 * u - k * 9.0
        car.location = (x, -16.9, 0.0)
        car.keyframe_insert("location", frame=f) if f in (1, fr(58.0), N) else None
    for fc in (car.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(car.animation_data.action, "layers") else car.animation_data.action.fcurves):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"

# ------------------------------------------------------------------ light: morning sun from the south-east, sky
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sc.collection.objects.link(sun)
sun.data.energy = 3.4
sun.data.color = (1.0, 0.93, 0.82)
sun.data.angle = math.radians(2.5)
sun.rotation_euler = (Vector((0.45, -0.75, 0.55))).to_track_quat("Z", "Y").to_euler()
w = bpy.data.worlds.new("Sky")
sc.world = w
w.color = (0.55, 0.68, 0.85)


def sky(w):
    """Blender 5: the world colour only counts through the Background node."""
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.42, 0.62, 0.92, 1)
    bg.inputs["Strength"].default_value = 1.0


sky(w)

# ------------------------------------------------------------------ the cast
CH = {}
for k in ("arian", "daniel", "sara", "teacher", "s1", "s2", "s3", "s4", "s5"):
    CH[k] = HC.spawn(k)
CLIP = {}


def clip(n):
    if n not in CLIP:
        CLIP[n] = mocap.load(os.path.join(MOC, n + ".fbx"))
    return CLIP[n]


def hold(who, name, t0, t1, pos, facing, **kw):
    mocap.apply(CH[who], clip(name), start=fr(t0), length=fr(t1) - fr(t0), offset=pos, facing=facing, **kw)


SIT_Z = {"sitting_idle": Z1 + 0.0, "sitting_talking": Z1 - 0.07}
EAST = -90                                            # facing +x (the board)
for k, (who, (x, y)) in enumerate(SEATS.items()):
    if who in ("daniel", "sara"):
        continue
    hold(who, "sitting_idle", 0.0, END + 0.2, (x, y, SIT_Z["sitting_idle"]), EAST, src_from=(k * 0.6) % 3.5, loop=True,
         speed=0.6 + 0.1 * (k % 3))
dx, dy = SEATS["daniel"]
hold("daniel", "sitting_idle", 0.0, 29.0, (dx, dy, SIT_Z["sitting_idle"]), EAST, loop=True, speed=0.7)
hold("daniel", "sitting_idle", 29.0, 41.0, (dx, dy, SIT_Z["sitting_idle"]), EAST - 45, src_from=2.0, blend=8)   # turned to Arian
hold("daniel", "sitting_idle", 41.0, END + 0.2, (dx, dy, SIT_Z["sitting_idle"]), EAST, loop=True, speed=0.7, blend=8)
sx, sy = SEATS["sara"]
hold("sara", "sitting_idle", 0.0, 41.0, (sx, sy, SIT_Z["sitting_idle"]), EAST, loop=True, speed=0.65, src_from=1.0)
hold("sara", "sitting_idle", 41.0, 47.0, (sx + 0.05, sy, SIT_Z["sitting_idle"]), 160, src_from=2.0)   # turned sideways (not into her chair back), head to Daniel
hold("sara", "sitting_idle", 47.0, END + 0.2, (sx, sy, SIT_Z["sitting_idle"]), EAST, loop=True, speed=0.65, src_from=3.0)
hold("teacher", "reloading", 0.0, 41.0, (BOARD_X - 0.7, 3.6, Z1), EAST, in_place=True, loop=True, speed=0.55)  # writing
hold("teacher", "breathing_idle", 41.0, END + 0.2, (BOARD_X - 1.0, 3.4, Z1), 90 + 10, blend=10)              # to the class
for ch in CH.values():
    act = ch.rig.animation_data.action
    fcs = act.layers[0].strips[0].channelbags[0].fcurves if hasattr(act, "layers") else act.fcurves
    for fc in fcs:
        if fc.data_path in ("location", "rotation_euler"):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"

# ------------------------------------------------------------------ cameras: one per shot
CAMS = {}


def camera(name, keys, lens=35):
    """keys: [(t, location, target)] — linear moves between them (eased)."""
    cam = bpy.data.objects.new("Cam " + name, bpy.data.cameras.new("Cam " + name))
    sc.collection.objects.link(cam)
    cam.data.lens = lens
    cam.data.sensor_width = 36
    cam.data.clip_start = 0.05
    cam.rotation_mode = "QUATERNION"
    t0, t1 = keys[0][0], keys[-1][0]
    for f in range(fr(t0), fr(t1) + 1):
        t = (f - 1) / FPS
        for (a, la, ta), (b, lb, tb) in zip(keys, keys[1:]):
            if a <= t <= b:
                u = seg(t, a, b)
                loc = Vector(la).lerp(Vector(lb), u)
                tgt = Vector(ta).lerp(Vector(tb), u)
                break
        cam.location = loc
        cam.rotation_quaternion = (tgt - loc).to_track_quat("-Z", "Y")
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
    CAMS[name] = cam
    return cam


H = 1.05                                                       # seated head height above the floor
AR = Vector((22.8, 1.9, Z1 + H + 0.05))
DA = Vector((22.8, 4.0, Z1 + H + 0.05))
SA = Vector((25.0, 4.0, Z1 + H))
TE = Vector((BOARD_X - 1.0, 3.4, Z1 + 1.72))
CAM11 = [(0.0, (31, -21.5, 13.5), (24, 0, 2.5)), (8.0, (25, -11.5, 3.0), (24, 0, 4.2))]   # in front of the houses (y<-23)
camera("1.1", CAM11, lens=28)
camera("1.2", [(8.0, (1.5, 9.6, Z1 + 1.55), (30, 9.4, Z1 + 1.3)), (15.0, (9.0, 9.5, Z1 + 1.55), (36, 9.4, Z1 + 1.3))], lens=28)
camera("1.3", [(15.0, (18.5, 7.5, Z1 + 2.2), (29.5, 3.2, Z1 + 1.1)), (23.0, (19.3, 6.9, Z1 + 1.95), (29.5, 3.6, Z1 + 1.2))], lens=24)
camera("1.4", [(23.0, (24.1, 0.75, Z1 + 1.35), AR + Vector((0, 0, -0.1))), (29.0, (23.9, 0.8, Z1 + 1.3), AR + Vector((0, 0, -0.08)))], lens=40)
camera("1.5", [(29.0, (24.35, 2.95, Z1 + 1.4), (22.8, 2.95, Z1 + 0.98)), (41.0, (24.25, 2.95, Z1 + 1.35), (22.8, 2.95, Z1 + 0.98))], lens=22)
camera("1.6", [(41.0, (23.55, 2.85, Z1 + 1.22), SA), (47.0, (23.7, 2.95, Z1 + 1.2), SA + Vector((0, 0, 0.02)))], lens=38)   # south-west: her face, over the chair back
camera("1.7a", [(47.0, (24.4, 2.2, Z1 + 1.5), TE + Vector((0, 0, 0.1))), (53.0, (25.0, 2.4, Z1 + 1.55), TE + Vector((0, 0, 0.12)))], lens=35)
camera("1.7b", [(53.0, (26.8, 2.5, Z1 + 1.75), AR + Vector((0, 0, -0.1))), (57.0, (26.4, 2.45, Z1 + 1.7), AR + Vector((0, 0, -0.08)))], lens=42)
camera("1.8", [(57.0, (28.0, 3.9, Z1 + 2.45), CLOCK), (61.0, (28.6, 3.95, Z1 + 2.5), CLOCK)], lens=50)
camera("1.9", [(61.0, (23.6, 1.9, Z1 + 1.45), (14.0, -15.0, 0.0)), (67.0, (23.7, 1.7, Z1 + 1.4), (20.0, -15.0, 0.0))], lens=26)
sc["shots"] = json.dumps([(a, b, s) for a, b, s, _ in SHOTS])

# ------------------------------------------------------------------ faces: lips from the voices, eyes
LS = lipsync.Voices(fps=FPS)
for a, b, who, text, fn in LINES:
    LS.add(who, os.path.join(HERE, "voices", fn + ".mp3"), a)


def look_target(who, t):
    if who == "arian":
        if 31.0 <= t < 41.0:
            return DA
        if 47.0 <= t < 57.0:
            return TE
        return Vector((22.0, -6.0, Z1 + 1.0))                 # out of the window
    if who == "daniel":
        return AR if 29.0 <= t < 41.0 else (SA if 41.0 <= t < 47.0 else TE + Vector((0, 0, -0.4)))
    if who == "sara":
        return DA if 41.0 <= t < 47.0 else TE + Vector((0, 0, -0.3))
    if who == "teacher":
        return AR if 47.0 <= t else Vector((BOARD_X, 3.6, Z1 + 1.6))
    return TE + Vector((0, 0, -0.3))


for who, ch in CH.items():
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        lv = LS.level(who, t) if who in ("arian", "daniel", "sara", "teacher") else 0.0
        st = dict(t=t, seed=ch.seed, worry=0.3 if who == "arian" and t > 57 else 0.0,
                  talking=lv if lv > 0.05 else False, look_at=look_target(who, t))
        if who == "daniel" and 29.0 <= t < 41.0:
            st["smile"] = 0.7
        if who == "teacher" and t >= 47.0:
            st["brows"] = "worried"
        ch.face_pose(f, t, st)
    ch.flush()
sc.frame_set(1)
for ch in CH.values():
    HC.finish(ch, outline=0.004, smile=0.15)
sc.render.engine = "CYCLES"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = -0.35
sc.render.resolution_x, sc.render.resolution_y = 1280, 720


def cam_for(f):
    return CAMS[shot_at((f - 1) / FPS)]


args = sys.argv
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.camera = cam_for(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    sc.camera = CAMS["1.1"]
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "s1.blend"))
