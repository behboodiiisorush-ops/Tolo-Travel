"""«آخرین صندلی» — POV of «من», in the style of «اتوبوس شب» / «۱۲ دقیقه» (charsys cast from people.py, necks turn to
targets, POV camera snaps and holds, Cycles 540x960). Story and times: lines_ls.py. Cast: cast_ls.blend (build_cast_ls.py).
Sets: home (living room, x around HX) and the night street with the last bus (bus front towards +Y).
    ../cast/bpy.sh film_ls.py --still 3,10,22,38,46,56,62   test stills -> test/s_<t>.png
    ../cast/bpy.sh film_ls.py --save                          -> ls.blend (render_ls.py renders it)
"""
import bpy, sys, os, math, random, time
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
args = sys.argv
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_ls.blend"))
import mocap              # noqa: E402
import props as P         # noqa: E402
import anim               # noqa: E402
import cast               # noqa: E402
import lipsync            # noqa: E402
from lines_ls import (LINES, T, E, END, FPS, CUT, T_ZIP, T_KIAN_UP, T_LEAVE, T_DOOR, T_BLOCK, T_BOARD,  # noqa: E402
                      T_GLASS, T_POCKET, T_NOTE, T_NOTE_OFF, T_MOM, T_BLACK, T_SHUT, T_GO)

sc = bpy.context.scene
sc.render.fps = FPS
N = int(END * FPS) + 1
sc.frame_start, sc.frame_end = 1, N
FR = range(1, N + 1)
MOC = os.path.join(HERE, "..", "mocap")
RND = random.Random(21)
_T0 = time.time()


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


def V(x, y, z=0.0):
    return Vector((x, y, z))


def M(name, rgb, rough=0.6):
    return P.mat(name, rgb, rough)


def box(loc, size, m, name="Set", rot=(0, 0, 0), bevel=0.0):
    return P.box(loc, size, m, name, rot=rot, bevel=bevel)


def visible(o, keys):
    for t, v in keys:
        o.hide_render = not v
        o.keyframe_insert("hide_render", frame=max(1, fr(t)))


# ------------------------------------------------------------------ beats from the take lengths
T_LOOKBUS = E("08_kian_cry") + 0.6   # I follow the bus with my eyes


def bus_y(t):
    """how far the bus has driven (+Y) at time t"""
    if t <= T_GO:
        return 0.0
    u = t - T_GO
    a, vmax = 1.1, 9.0
    tc = vmax / a
    return 0.5 * a * u * u if u < tc else 0.5 * a * tc * tc + vmax * (u - tc)


# ================================================================== HOME (living room around HX, night)
HX = 100.0
WALLC = M("home wall", (0.82, 0.76, 0.66))
FLOORW = P.wood("home floor", (0.45, 0.3, 0.18))
RUG = M("rug", (0.45, 0.12, 0.12), 0.9)
SOFA = M("sofa", (0.25, 0.32, 0.4), 0.8)
TABLEM = P.wood("table", (0.5, 0.34, 0.2), planks=False)
DARK = M("dark", (0.03, 0.03, 0.035), 0.9)
CURT = M("curtain", (0.55, 0.42, 0.3), 0.9)
BAGM = M("travel bag", (0.18, 0.28, 0.2), 0.7)
DOORW = P.wood("front door", (0.38, 0.22, 0.12), planks=False)
box((HX, 2.5, -0.05), (6.2, 5.2, 0.1), FLOORW, "Home floor")
box((HX, 2.5, 2.75), (6.2, 5.2, 0.1), M("home ceiling", (0.9, 0.88, 0.84), 0.9), "Home ceiling")
box((HX, -0.05, 1.35), (6.2, 0.1, 2.7), WALLC, "Home S wall")
box((HX - 3.05, 2.5, 1.35), (0.1, 5.2, 2.7), WALLC, "Home W wall")
box((HX + 3.05, 2.5, 1.35), (0.1, 5.2, 2.7), WALLC, "Home E wall")
DX0, DX1 = HX - 1.85, HX - 0.95                  # the front door in the north wall (y = 5)
box(((HX - 3.0 + DX0) / 2, 5.05, 1.35), (DX0 - HX + 3.0, 0.1, 2.7), WALLC, "Home N wall a")
box(((DX1 + HX + 3.0) / 2, 5.05, 1.35), (HX + 3.0 - DX1, 0.1, 2.7), WALLC, "Home N wall b")
box(((DX0 + DX1) / 2, 5.05, 2.4), (DX1 - DX0, 0.1, 0.6), WALLC, "Home over door")
dhinge = P.empty("Front door hinge", (DX0, 5.02, 0))
dleaf = box(((DX1 - DX0) / 2, 0, 1.05), (DX1 - DX0 - 0.02, 0.05, 2.08), DOORW, "Front door")
dleaf.parent = dhinge
dknob = P.sphere((DX1 - DX0 - 0.1, -0.05, 1.0), 0.03, M("knob", (0.75, 0.6, 0.25), 0.3), "Door knob")
dknob.parent = dhinge
box(((DX0 + DX1) / 2, 6.0, 1.3), (1.6, 1.8, 2.6), DARK, "Hallway dark")
for f in (1, fr(T_DOOR), fr(T_DOOR + 0.8), N):
    dhinge.rotation_euler.z = math.radians(-100) * (1.0 if tof(f) >= T_DOOR + 0.8 else 0.0)
    dhinge.keyframe_insert("rotation_euler", index=2, frame=f)
box((HX - 0.3, 2.3, 0.005), (2.6, 1.8, 0.01), RUG, "Rug")
# TV on the south wall, its stand, the news on screen
TV_C = V(HX - 1.0, 0.16, 1.25)
box((TV_C.x, 0.25, 0.3), (1.6, 0.4, 0.6), TABLEM, "TV stand")
box((TV_C.x, 0.13, TV_C.z), (1.32, 0.06, 0.78), DARK, "TV body", bevel=0.01)
tvm = P.image("TV screen", os.path.join(HERE, "tex", "tv_news.png"), strength=1.6, rough=0.3)
tvs = P.plane((TV_C.x, 0.172, TV_C.z), (1.24, 0.7), tvm, rot=(math.radians(90), 0, math.radians(180)), name="TV screen")
# the sofa (Kian sits here, facing the TV)
SOFA_P = V(HX - 0.9, 2.35)
box((SOFA_P.x, SOFA_P.y + 0.05, 0.22), (2.0, 0.85, 0.44), SOFA, "Sofa base", bevel=0.04)
box((SOFA_P.x, SOFA_P.y + 0.42, 0.65), (2.0, 0.22, 0.9), SOFA, "Sofa back", bevel=0.05)
for s in (-1, 1):
    box((SOFA_P.x + s * 0.95, SOFA_P.y + 0.05, 0.4), (0.2, 0.85, 0.65), SOFA, "Sofa arm", bevel=0.04)
# the table with the bag (Mom packs here)
TAB = V(HX + 1.6, 2.0)
box((TAB.x, TAB.y, 0.74), (1.3, 0.8, 0.05), TABLEM, "Table top")
for dx in (-0.58, 0.58):
    for dy in (-0.33, 0.33):
        box((TAB.x + dx, TAB.y + dy, 0.36), (0.06, 0.06, 0.72), TABLEM, "Table leg")
BAG_P = V(TAB.x - 0.05, TAB.y, 0.9)


def make_bag(name):
    root = P.empty(name)
    parts = [box((0, 0, 0), (0.55, 0.3, 0.3), BAGM, name + " body", bevel=0.06),
             P.cyl((-0.14, 0, 0.15), (-0.14, 0, 0.3), 0.012, DARK, name + " strap"),
             P.cyl((0.14, 0, 0.15), (0.14, 0, 0.3), 0.012, DARK, name + " strap"),
             P.cyl((-0.14, 0, 0.3), (0.14, 0, 0.3), 0.012, DARK, name + " handle")]
    for o in parts:
        o.parent = root
    return root, parts


bag_t, bag_t_parts = make_bag("Bag on table")
bag_t.location = BAG_P
bag_h, bag_h_parts = make_bag("Bag in hand")
# clothes on the table, a lamp, a window with curtains (orange flashes outside), pictures
for k in range(3):
    box((TAB.x + 0.35 + 0.05 * k, TAB.y - 0.2, 0.78 + 0.04 * k), (0.3, 0.25, 0.04),
        M(f"folded cloth {k}", ((0.7, 0.7, 0.75), (0.3, 0.4, 0.6), (0.6, 0.3, 0.3))[k], 0.9), "Folded clothes")
lamp_shade = P.cyl((HX + 2.5, 0.6, 1.35), (HX + 2.5, 0.6, 1.65), 0.2, P.emit("lamp shade", (1.0, 0.75, 0.45), 4.0), "Lamp shade", verts=24)
P.cyl((HX + 2.5, 0.6, 0.0), (HX + 2.5, 0.6, 1.35), 0.02, DARK, "Lamp pole")
box((HX + 3.0, 2.6, 1.5), (0.04, 1.4, 1.3), P.emit("night window", (0.06, 0.08, 0.16), 0.5), "Home window")
for dy in (-0.85, 0.85):
    box((HX + 2.95, 2.6 + dy, 1.4), (0.06, 0.45, 2.3), CURT, "Curtain")
for k, (y, c) in enumerate(((3.8, (0.5, 0.6, 0.7)), (1.2, (0.7, 0.5, 0.4)))):
    box((HX - 2.98, y, 1.6), (0.03, 0.6, 0.45), M(f"picture {k}", c, 0.5), "Picture", bevel=0.01)

# ================================================================== STREET + THE BUS (night)
ASPH = M("asphalt", (0.07, 0.07, 0.08), 0.85)
WALK_M = M("sidewalk", (0.3, 0.29, 0.28), 0.9)
P.plane((5.0, 30.0, 0.0), (60.0, 140.0), ASPH, name="Road")
P.plane((-2.4, 30.0, 0.004), (4.0, 140.0), WALK_M, name="Sidewalk")
box((0.45, 30.0, 0.06), (0.25, 140.0, 0.12), M("curb", (0.55, 0.55, 0.53), 0.8), "Curb")
LINE_M = P.emit("lane paint", (0.85, 0.85, 0.8), 0.15)
for y in range(-30, 100, 6):
    box((6.2, y, 0.005), (0.15, 3.0, 0.01), LINE_M, "Lane dash")
# buildings on both sides with lit windows
WIN_ON = P.emit("lit window", (1.0, 0.78, 0.45), 2.2)
WIN_OFF = M("dark window", (0.03, 0.04, 0.06), 0.2)
FAC = [M(f"facade {k}", c, 0.85) for k, c in enumerate(((0.5, 0.45, 0.4), (0.42, 0.42, 0.45), (0.55, 0.5, 0.42), (0.38, 0.33, 0.3)))]


def block(x0, side, y0, y1, h, mat):
    box((x0 + side * 4.0, (y0 + y1) / 2, h / 2), (8.0, y1 - y0, h), mat, "Building")
    for fl in range(1, int(h / 3.0)):
        for y in [y0 + 1.5 + 2.6 * k for k in range(int((y1 - y0 - 2) / 2.6))]:
            m = WIN_ON if RND.random() < 0.35 else WIN_OFF
            box((x0 - side * 0.01, y, fl * 3.0 + 0.2), (0.05, 1.2, 1.4), m, "Building window")


y = -40.0
while y < 110:
    L = RND.uniform(10, 18)
    block(-4.5, -1, y, y + L - 0.4, RND.uniform(9, 18), FAC[int(y) % 4])
    block(14.0, 1, y + 3, y + L + 2.6, RND.uniform(9, 20), FAC[(int(y) + 2) % 4])
    y += L
# street lights (warm), poles on the sidewalk
POLE = M("pole", (0.2, 0.21, 0.22), 0.5)
HEAD_M = P.emit("street lamp", (1.0, 0.8, 0.5), 18.0)
for y in (-10.0, 4.0, 18.0, 32.0, 46.0, 60.0, 74.0):
    P.cyl((-3.3, y, 0), (-3.3, y, 6.0), 0.08, POLE, "Lamp pole")
    P.cyl((-3.3, y, 6.0), (-1.6, y, 6.2), 0.05, POLE, "Lamp arm")
    box((-1.5, y, 6.15), (0.5, 0.22, 0.08), HEAD_M, "Lamp head")
    l = bpy.data.objects.new("Street light", bpy.data.lights.new("Street light", "SPOT"))
    sc.collection.objects.link(l)
    l.location = (-1.5, y, 6.05)
    l.data.energy, l.data.color, l.data.spot_size, l.data.shadow_soft_size = 1400, (1.0, 0.8, 0.55), math.radians(110), 0.3
# orange flashing beacons on two road barriers (no emblems), by the bus front and rear
BAR_M = M("barrier", (0.85, 0.85, 0.82), 0.6)
BAR_R = M("barrier red", (0.75, 0.1, 0.08), 0.6)
BEACON = []
for yb in (3.6, 20.6):
    for k in range(4):
        box((0.85, yb - 0.6 + 0.3 * k, 0.75), (0.12, 0.3, 0.22), BAR_M if k % 2 else BAR_R, "Barrier")
    for dy in (-0.6, 0.6):
        box((0.85, yb + dy, 0.35), (0.08, 0.08, 0.7), POLE, "Barrier leg")
    bm_ = P.emit(f"beacon {yb}", (1.0, 0.45, 0.05), 0.0)
    P.sphere((0.85, yb, 0.95), 0.09, bm_, "Beacon")
    bl = bpy.data.objects.new("Beacon light", bpy.data.lights.new("Beacon light", "POINT"))
    sc.collection.objects.link(bl)
    bl.location = (0.85, yb, 1.1)
    bl.data.color, bl.data.shadow_soft_size = (1.0, 0.5, 0.1), 0.1
    BEACON.append((bm_, bl, 0.0 if yb < 10 else 0.33))

# --- the bus: everything hangs on the "Bus" empty (at the origin while it stands)
BUS = P.empty("Bus")
BX0, BX1, BY0, BY1 = 1.45, 3.95, 5.0, 17.7      # door side x = BX0 faces the sidewalk; the front is +Y
FZ, ROOF_Z = 0.9, 3.3
WZ0, WZ1 = 1.3, 2.68                              # window band
DOOR_Y = (16.0, 17.0)
BODY = M("bus body", (0.86, 0.87, 0.88), 0.35)
STRIPE = M("bus stripe", (0.12, 0.16, 0.22), 0.35)
BGLASS = P.glass("bus glass", (0.85, 0.9, 0.95), rough=0.05)
SEATM = M("bus seat", (0.45, 0.08, 0.12), 0.7)
INSIDE = M("bus inside", (0.72, 0.7, 0.66), 0.7)
bus_parts = []


def bb(loc, size, m, name="Bus part", bevel=0.0):
    o = box(loc, size, m, name, bevel=bevel)
    bus_parts.append(o)
    return o


cx = (BX0 + BX1) / 2
bb((cx, (BY0 + BY1) / 2, (0.35 + FZ) / 2), (BX1 - BX0, BY1 - BY0, FZ - 0.35), STRIPE, "Bus underbody")
bb((cx, (BY0 + BY1) / 2, ROOF_Z - 0.1), (BX1 - BX0 + 0.04, BY1 - BY0 + 0.04, 0.2), BODY, "Bus roof", bevel=0.05)
bb((BX1, (BY0 + BY1) / 2, (FZ + ROOF_Z) / 2), (0.06, BY1 - BY0, ROOF_Z - FZ), BODY, "Bus far wall")
bb((cx, BY0, (0.35 + ROOF_Z) / 2), (BX1 - BX0, 0.08, ROOF_Z - 0.35), BODY, "Bus rear")
for s in (BX0 + 0.25, BX1 - 0.25):
    bb((s, BY0 - 0.03, 1.0), (0.22, 0.04, 0.14), P.emit("tail light", (1.0, 0.05, 0.03), 6.0), "Tail light")
# the front: windshield, headlights
bb((cx, BY1, (0.35 + 1.35) / 2), (BX1 - BX0, 0.08, 1.0), BODY, "Bus front low")
bb((cx, BY1 + 0.01, (1.35 + 2.85) / 2), (BX1 - BX0 - 0.1, 0.04, 1.5), M("windshield", (0.04, 0.05, 0.07), 0.1), "Windshield")
bb((cx, BY1, (2.85 + ROOF_Z) / 2), (BX1 - BX0, 0.08, ROOF_Z - 2.85), BODY, "Bus front top")
for s in (BX0 + 0.3, BX1 - 0.3):
    bb((s, BY1 + 0.05, 0.75), (0.32, 0.04, 0.16), P.emit("headlight", (1.0, 0.95, 0.85), 12.0), "Headlight")
# the door side: low panels, pillars between windows, the strip above, glass
bb((BX0, (BY0 + DOOR_Y[0]) / 2, (0.35 + WZ0) / 2), (0.06, DOOR_Y[0] - BY0, WZ0 - 0.35), BODY, "Bus side low")
bb((BX0, (DOOR_Y[1] + BY1) / 2, (0.35 + WZ0) / 2), (0.06, BY1 - DOOR_Y[1], WZ0 - 0.35), BODY, "Bus side low")
bb((BX0 - 0.005, (BY0 + DOOR_Y[0]) / 2, 0.75), (0.06, DOOR_Y[0] - BY0, 0.12), STRIPE, "Bus side stripe")
bb((BX0, (BY0 + BY1) / 2, (WZ1 + ROOF_Z - 0.2) / 2), (0.06, BY1 - BY0, ROOF_Z - 0.2 - WZ1), BODY, "Bus side top")
bb((BX0, (DOOR_Y[1] + BY1) / 2, (WZ0 + WZ1) / 2), (0.06, BY1 - DOOR_Y[1], WZ1 - WZ0), BODY, "Bus side front")
WIN_BAYS = []
yw = BY0
while yw < DOOR_Y[0] - 0.3:
    bb((BX0, yw + 0.06, (WZ0 + WZ1) / 2), (0.08, 0.12, WZ1 - WZ0), STRIPE, "Bus pillar")
    y2 = min(yw + 1.3, DOOR_Y[0])
    WIN_BAYS.append((yw + 0.12, y2))
    yw = y2
for a, b in WIN_BAYS:
    g = P.plane((BX0 - 0.02, (a + b) / 2, (WZ0 + WZ1) / 2), (b - a, WZ1 - WZ0), BGLASS, rot=(0, math.radians(90), 0),
                name="Bus window")
    bus_parts.append(g)
# wheels
TYRE = M("tyre", (0.03, 0.03, 0.03), 0.8)
for yw in (7.2, 15.2):
    for xw in (BX0 + 0.02, BX1 - 0.02):
        o = P.cyl((xw - 0.15, yw, 0.5), (xw + 0.15, yw, 0.5), 0.5, TYRE, "Wheel", verts=24)
        bus_parts.append(o)
# inside: floor, steps, seats, ceiling light strip
bb((cx, (BY0 + BY1) / 2, FZ - 0.03), (BX1 - BX0 - 0.1, BY1 - BY0 - 0.1, 0.06), INSIDE, "Bus floor")
bb((cx, (BY0 + BY1) / 2, ROOF_Z - 0.22), (BX1 - BX0 - 0.1, BY1 - BY0 - 0.1, 0.03), INSIDE, "Bus ceiling")
bb((cx, (BY0 + BY1) / 2, ROOF_Z - 0.25), (0.25, BY1 - BY0 - 1.0, 0.02), P.emit("bus ceiling light", (1.0, 0.9, 0.72), 5.0), "Bus light strip")
bb((BX0 + 0.35, sum(DOOR_Y) / 2, 0.22), (0.6, 0.95, 0.44), STRIPE, "Bus step 1")
bb((BX0 + 0.75, sum(DOOR_Y) / 2, 0.45), (0.5, 0.95, 0.9), STRIPE, "Bus step 2")
KIAN_SPOT = V(1.92, 13.5, FZ)                     # the bay where Kian stands at the window (no seat there)
for ys in [6.0 + 1.0 * k for k in range(10)]:
    for xs in (1.85, 2.3, 3.1, 3.55):
        if abs(ys - KIAN_SPOT.y) < 0.7 and xs < 2.5:
            continue
        bb((xs, ys, FZ + 0.42), (0.42, 0.45, 0.12), SEATM, "Bus seat")
        bb((xs, ys + 0.24, FZ + 0.8), (0.42, 0.08, 0.7), SEATM, "Bus seat back")
# the door leaf: slides forward to close at T_SHUT
door_leaf = bb((BX0 - 0.03, DOOR_Y[1] + 0.5, (0.35 + WZ1) / 2), (0.05, 1.0, WZ1 - 0.35), BGLASS, "Bus door glass")
door_frame = bb((BX0 - 0.05, DOOR_Y[1] + 0.5, (0.35 + WZ1) / 2), (0.04, 1.02, 0.08), STRIPE, "Bus door rail")
for o in bus_parts:
    o.parent = BUS
for t, dy in ((0.0, 0.0), (T_SHUT - 0.3, 0.0), (T_SHUT + 0.3, -1.0)):
    for o in (door_leaf, door_frame):
        o.location.y = DOOR_Y[1] + 0.5 + dy
        o.keyframe_insert("location", index=1, frame=fr(t))
bus_in = P.area_light((cx, 11.0, ROOF_Z - 0.4), (cx, 11.0, 0), 260, 0.4, (1.0, 0.88, 0.7), size_y=10.0, name="Bus inside light")
bus_in.parent = BUS
door_lamp = P.area_light((BX0 - 0.3, sum(DOOR_Y) / 2 - 0.4, 2.9), (0.3, 15.0, 1.4), 180, 0.6, (1.0, 0.9, 0.75), name="Bus door lamp")
door_lamp.parent = BUS
for f in range(1, N + 1):
    BUS.location.y = bus_y(tof(f))
    BUS.keyframe_insert("location", index=1, frame=f)
print("sets done", round(time.time() - _T0), flush=True)

# ================================================================== characters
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
MAINS = ("me", "mom", "kian", "soldier")
for w, ch in CH.items():
    lvl = 1 if w in MAINS else 0
    for o in ch.objects:
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.levels, m.render_levels = 0, lvl
for o in CH["me"].objects:
    if o.type in ("MESH", "CURVE") and o is not CH["me"].body and not any(
            s_ in o.name.lower() for s_ in ("sweater", "trousers", "sneaker")):
        bpy.data.objects.remove(o, do_unlink=True)
CH["me"].objects = objects_of(CH["me"].rig)
STUD = sorted(w for w in CH if w.startswith("pax") or w.startswith("crowd"))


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


def sit(ch, t0, t1, pos, facing=180.0, name="sitting_idle", blend=0, seat_z=0.44):
    o = span(t0, t1)
    if not o:
        return
    a, b = o
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, offset=tuple(pos), facing=facing,
                src_from=(ch.seed % 7) * 0.4, loop=True, blend=blend)
    ground_sit(ch, a, b, seat_z)


STAND = 2.0


def stand_up(ch, t0, pos, facing=180.0, blend=6):
    o = span(t0, t0 + STAND)
    if not o:
        return
    a, b = o
    mocap.apply(ch, clip("sit_to_stand"), start=a, length=b - a + 1, offset=tuple(pos), facing=facing, blend=blend,
                speed=1.15)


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
        v = Vector((v.x, v.y, 0))
        want = math.degrees(math.atan2(-v.x, v.y)) if v.length > 1e-4 else hd.get("f", 0.0)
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


def ride(ch, t0, t1, local, facing, name="breathing_idle", blend=6, speed=1.0, src=0.0):
    """stand inside the bus: the position follows the bus"""
    o = span(t0, t1)
    if not o:
        return
    a, b = o
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=src, loop=True, in_place=True, blend=blend,
                speed=speed, place=lambda j: ((local.x, local.y + bus_y(tof(a + j)), local.z), facing))


MESHES = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o.parent is not None and
          any(o.parent == r or (o.parent and o.parent.parent == r) for r in RIGS.values())]
for o in MESHES:
    o["vis"] = int(not o.hide_viewport)
SLEEP = [o for o in bpy.data.objects if o.type != "ARMATURE" and not o.hide_viewport]
for o in SLEEP:
    o.hide_viewport = True
print("KEYING", len(SLEEP), "objects asleep", flush=True)

me, mom, kian, sol = CH["me"], CH["mom"], CH["kian"], CH["soldier"]
# ------------------------------------------------------------------ home marks
ME_H = V(HX + 0.75, 3.65)
MOM_H = V(TAB.x, TAB.y - 0.75)
KIAN_H = V(SOFA_P.x - 0.35, SOFA_P.y)
DOOR_IN, DOOR_OUT = V((DX0 + DX1) / 2, 4.55), V((DX0 + DX1) / 2, 6.2)
# ------------------------------------------------------------------ street marks
ME_S = V(0.12, 14.85)
MOM_S = V(-0.45, 15.05)
KIAN_S = V(0.8, 14.7)
SOL_S = V(0.98, 16.3)
SOL_ASIDE = V(0.45, 16.95)
MOM_LEAN = V(-0.36, 15.0)
DOOR_PT = V(BX0, sum(DOOR_Y) / 2, 1.5)

# --- me
t_me_door = walk_path(me, T_LEAVE + 0.5, [ME_H, V(HX - 0.3, 4.2), DOOR_IN, DOOR_OUT], speed=1.35, t_stop=CUT)
stand(me, 0.0, T_LEAVE + 0.5, ME_H, heading(ME_H, TV_C), name="breathing_idle")
t_me = walk_path(me, CUT, [V(0.05, 6.2), V(0.1, 11.0), ME_S], speed=1.3, blend=0)
stand(me, t_me, T_BOARD + 1.0, ME_S, heading(ME_S, SOL_S), name="breathing_idle", speed=1.3)
stand(me, T_BOARD + 1.0, END + 0.5, ME_S, 0.0, name="breathing_idle", speed=0.8, blend=10)

# --- Mom: packs, zips, takes the bag, leads us out; the street; gives Kian to me; leans on my shoulder
stand(mom, 0.0, T_ZIP - 0.3, MOM_H, 0.0, name="opening_a_filing_cabinet", speed=0.7)
stand(mom, T("02_mom_hurry") - 0.2, E("02_mom_hurry") + 0.2, MOM_H, heading(MOM_H, ME_H), name="hands_forward_gesture", blend=6)
stand(mom, E("02_mom_hurry") + 0.2, T_ZIP + 0.9, MOM_H, 0.0, name="opening_a_filing_cabinet", blend=6, speed=1.2, src=1.0)
T_MOM_GO = T_LEAVE - 0.3
stand(mom, T_ZIP + 0.9, T_MOM_GO, MOM_H, 0.0, name="picking_up", loop=False, speed=1.6, src=0.3, blend=6)
walk_path(mom, T_MOM_GO, [MOM_H, V(TAB.x - 0.9, 3.2), V(HX - 0.6, 4.2), DOOR_IN, DOOR_OUT], speed=1.5, t_stop=CUT)
t_mom = walk_path(mom, CUT, [V(-0.55, 6.6), V(-0.5, 11.0), MOM_S], speed=1.3, blend=0)
stand(mom, t_mom, T("05_mom_take") - 0.3, MOM_S, heading(MOM_S, SOL_S), name="nervously_look_around", speed=0.9)
stand(mom, T("05_mom_take") - 0.3, E("05_mom_take") + 0.3, MOM_S, heading(MOM_S, ME_S), name="hands_forward_gesture", blend=8)
stand(mom, E("05_mom_take") + 0.3, T_MOM, MOM_S, heading(MOM_S, V(1.5, 17.0)), name="breathing_idle", blend=8, speed=0.9)
t_ml = walk_path(mom, T_MOM, [MOM_S, MOM_LEAN], speed=0.5, name="walking", clip_speed=0.7)
stand(mom, t_ml, END + 0.5, MOM_LEAN, -12.0, name="breathing_idle", speed=0.7, blend=10)

# --- Kian: the sofa; gets up; the street; asks about Mom; boards; at the window
sit(kian, 0.0, T_KIAN_UP, KIAN_H, facing=180.0, seat_z=0.42)
stand_up(kian, T_KIAN_UP, KIAN_H, facing=180.0)
stand(kian, T_KIAN_UP + STAND, T_LEAVE + 1.4, KIAN_H, heading(KIAN_H, DOOR_IN), name="breathing_idle", blend=6)
walk_path(kian, T_LEAVE + 1.4, [KIAN_H, V(HX - 1.2, 3.6), DOOR_IN, DOOR_OUT], speed=1.5, t_stop=CUT)
t_k = walk_path(kian, CUT, [V(0.75, 6.5), V(0.8, 11.0), KIAN_S], speed=1.32, blend=0)
stand(kian, t_k, T("04_kian_mom") - 0.3, KIAN_S, heading(KIAN_S, SOL_S), name="nervously_look_around")
stand(kian, T("04_kian_mom") - 0.3, E("04_kian_mom") + 0.4, KIAN_S, heading(KIAN_S, ME_S), name="terrified", blend=8, speed=0.8)
stand(kian, E("04_kian_mom") + 0.4, T_BOARD, KIAN_S, heading(KIAN_S, MOM_S), name="breathing_idle", blend=8)
BOARD_PTS = [KIAN_S, V(1.15, 15.8), V(1.2, 16.45), V(1.75, 16.5, 0.45), V(2.35, 16.3, FZ), V(2.3, 14.1, FZ), KIAN_SPOT]
t_in = walk_path(kian, T_BOARD, BOARD_PTS, speed=1.6)
ride(kian, t_in, END + 0.5, KIAN_SPOT, 90.0, name="breathing_idle", blend=6)

# --- the soldier: blocks the door, waves us to decide, steps aside for Kian
stand(sol, 0.0, T_BLOCK, SOL_S, heading(SOL_S, V(0.3, 18.0)), name="breathing_idle")
stand(sol, T_BLOCK, E("03_soldier_one") + 0.3, SOL_S, heading(SOL_S, ME_S), name="dismissing_gesture", blend=6)
stand(sol, E("03_soldier_one") + 0.3, T("06_soldier_decide") - 0.3, SOL_S, heading(SOL_S, ME_S), name="breathing_idle", blend=8)
stand(sol, T("06_soldier_decide") - 0.3, E("06_soldier_decide") + 0.3, SOL_S, heading(SOL_S, ME_S), name="pointing", blend=6)
stand(sol, E("06_soldier_decide") + 0.3, T_BOARD - 0.2, SOL_S, heading(SOL_S, ME_S), name="breathing_idle", blend=8)
t_s = walk_path(sol, T_BOARD - 0.2, [SOL_S, SOL_ASIDE], speed=1.0)
stand(sol, t_s, END + 0.5, SOL_ASIDE, heading(SOL_ASIDE, V(2.0, 25.0)), name="breathing_idle", blend=6)

# --- the crowd: a knot at the door, people along the sidewalk, two inside the bus
DOOR_KNOT = [V(0.25, 17.35), V(0.75, 17.7), V(-0.35, 16.95), V(1.0, 18.3), V(-0.7, 17.9), V(0.3, 18.65)]
WALKERS = [V(-1.9, 12.2), V(-2.3, 19.5), V(-1.1, 21.2), V(0.4, 22.6), V(-2.4, 9.4), V(-1.5, 24.5)]
INSIDE_SPOTS = [V(2.7, 10.4, FZ), V(2.75, 8.2, FZ)]
for k, w in enumerate(STUD):
    ch = CH[w]
    if k < len(INSIDE_SPOTS):
        ride(ch, 0.0, END + 0.5, INSIDE_SPOTS[k], 90.0 + RND.uniform(-20, 20), name="breathing_idle", src=RND.uniform(0, 3))
    elif k < len(INSIDE_SPOTS) + len(DOOR_KNOT):
        p = DOOR_KNOT[k - len(INSIDE_SPOTS)]
        stand(ch, 0.0, END + 0.5, p, heading(p, DOOR_PT) + RND.uniform(-15, 15),
              name=RND.choice(("nervously_look_around", "looking_around", "breathing_idle")), src=RND.uniform(0, 3))
    else:
        p = WALKERS[(k - len(INSIDE_SPOTS) - len(DOOR_KNOT)) % len(WALKERS)]
        stand(ch, 0.0, END + 0.5, p, heading(p, V(1.5, 16.5)) + RND.uniform(-30, 30),
              name=RND.choice(("looking_around", "nervously_look_around", "talking_phone_pacing")), src=RND.uniform(0, 3))
print("bodies keyed", round(time.time() - _T0), flush=True)

# the bag: on the table, then in Mom's right hand
T_GRAB = T_ZIP + 1.6
bag_h.parent = mom.rig
bag_h.parent_type = "BONE"
bag_h.parent_bone = "hand_r"
bag_h.location = (0.0, 0.18, 0.02)
bag_h.rotation_euler = (math.radians(90), 0, 0)
for o in bag_t_parts:
    visible(o, [(0, True), (T_GRAB, False)])
for o in bag_h_parts:
    visible(o, [(0, False), (T_GRAB, True)])

# ------------------------------------------------------------------ necks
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


def BUSP(v):
    return lambda: Vector((v[0], v[1] + bus_y(t_now[0]), v[2]))


t_now = [0.0]
TVP = Vector(TV_C)
BAGP = lambda: (bag_h if t_now[0] >= T_GRAB else bag_t).matrix_world.translation.copy()  # noqa: E731
SHOULDER = lambda: my_eye() + Vector((0, 0, -0.3)) - body_fwd(me).cross(Vector((0, 0, 1))) * -0.12  # noqa: E731
BUS_BACK = BUSP((2.7, BY0, 1.8))
LOOK = {
    "mom": [(0, BAGP), (T("02_mom_hurry") - 0.3, "me"), (E("02_mom_hurry") + 0.2, BAGP), (T_MOM_GO, P_(DOOR_OUT)),
            (CUT, P_(DOOR_PT)), (T_BLOCK, H_("soldier")), (T("04_kian_mom") + 0.2, H_("kian")),
            (T("05_mom_take") - 0.2, "me"), (T("05_mom_take") + 1.3, H_("kian")), (E("05_mom_take") + 0.2, "me"),
            (T("06_soldier_decide"), H_("soldier")), (T("07_me_go") + 0.3, H_("kian")), (T_GO + 0.5, BUS_BACK),
            (T_MOM - 0.2, "me"), (T_MOM + 2.0, SHOULDER)],
    "kian": [(0, P_(TVP)), (T("02_mom_hurry"), H_("mom")), (T_KIAN_UP + 0.5, H_("mom")), (T_LEAVE + 1.4, None),
             (CUT, P_(DOOR_PT)), (T_BLOCK, H_("soldier")), (T("04_kian_mom") - 0.3, "me"), (T("05_mom_take"), H_("mom")),
             (T("07_me_go") - 0.2, "me"), (T_BOARD, None), (t_in - 0.3, "me")],
    "soldier": [(0, P_(V(0.3, 18.0, 1.5))), (T_BLOCK - 0.3, "me"), (T("04_kian_mom"), H_("kian")),
                (E("04_kian_mom") + 0.5, H_("mom")), (T("06_soldier_decide") - 0.3, "me"), (T_BOARD - 0.2, H_("kian")),
                (T_SHUT, BUS_BACK)],
}
for k, w in enumerate(STUD):
    if k < len(INSIDE_SPOTS):
        LOOK[w] = [(0, P_(V(0.0, 15.0, 1.6)))]
    else:
        LOOK[w] = [(0, P_(DOOR_PT)), (T_BLOCK + RND.uniform(0, 1.5), H_("soldier")), (T_GO + RND.uniform(0.3, 2.0), BUS_BACK)]

# ------------------------------------------------------------------ Kian's hand on the glass (IK), my hand with the note (IK)
tgt_k = P.empty("Kian glass target")
ikk = kian.rig.pose.bones["lowerarm_r"].constraints.new("IK")
ikk.target, ikk.chain_count = tgt_k, 2
for t, v in ((0, 0.0), (T_GLASS - 0.4, 0.0), (T_GLASS + 0.2, 1.0), (END, 1.0)):
    ikk.influence = v
    ikk.keyframe_insert("influence", frame=max(1, fr(t)))
for f in range(fr(T_GLASS - 0.5), N + 1):
    tgt_k.location = (BX0 + 0.02, KIAN_SPOT.y - 0.18 + bus_y(tof(f)), 2.02)
    tgt_k.keyframe_insert("location", frame=f)

note_m = P.image("Note paper", os.path.join(HERE, "tex", "note.png"), strength=0.25, rough=0.9)
note = P.plane((0, 0, 0), (0.27, 0.19), note_m, rot=(math.radians(90), 0, 0), name="Kian's note")
bpy.context.view_layer.objects.active = note
bpy.ops.object.transform_apply(rotation=True)
note.rotation_mode = "QUATERNION"
tgt_h = P.empty("Note hand target")
ik = rig_me.pose.bones["lowerarm_r"].constraints.new("IK")
ik.target, ik.chain_count = tgt_h, 2
for t, v in ((0, 0.0), (T_POCKET - 0.3, 0.0), (T_POCKET + 0.3, 1.0), (T_NOTE_OFF, 1.0), (T_NOTE_OFF + 0.6, 0.0)):
    ik.influence = v
    ik.keyframe_insert("influence", frame=max(1, fr(t)))
for o in MESHES:
    o.hide_viewport = True
for f in range(fr(T_POCKET - 0.5), min(N, fr(T_NOTE_OFF + 0.8)) + 1):
    t = tof(f)
    sc.frame_set(f)
    side = body_fwd(me).cross(Vector((0, 0, 1)))
    hip = my_eye() + Vector((0, 0, -0.85)) - side * 0.2 + body_fwd(me) * 0.05
    hold = my_eye() + body_fwd(me) * 0.3 + Vector((0, 0, -0.2)) - side * 0.03
    u = seg(t, T_POCKET + 0.2, T_NOTE) * (1 - seg(t, T_NOTE_OFF - 0.2, T_NOTE_OFF + 0.5))
    tgt_h.location = hip.lerp(hold, u)
    tgt_h.keyframe_insert("location", frame=f)
    bpy.context.view_layer.update()
    hb = rig_me.pose.bones["hand_r"]
    h0, h1 = rig_me.matrix_world @ hb.head, rig_me.matrix_world @ hb.tail
    p = h1 + (h1 - h0).normalized() * 0.04 + Vector((0, 0, 0.05))
    note.location = p
    note.rotation_quaternion = (my_eye() - p).normalized().to_track_quat("-Y", "Z")
    unf = 0.35 + 0.65 * seg(t, T_NOTE - 0.4, T_NOTE + 0.4)
    note.scale = (unf, 1, 1)
    note.keyframe_insert("location", frame=f)
    note.keyframe_insert("rotation_quaternion", frame=f)
    note.keyframe_insert("scale", frame=f)
visible(note, [(0, False), (T_POCKET + 0.5, True), (T_NOTE_OFF + 0.4, False)])
print("hands done", round(time.time() - _T0), flush=True)


def resolve(x):
    if x is None:
        return None
    if isinstance(x, str):
        if x == "me":
            return my_eye()
        if x == "note":
            return note.matrix_world.translation.copy()
    if callable(x):
        return x()
    return Vector(x)


NECK, D_PREV = {}, {}
for w, ch in CH.items():
    if w != "me" and w in LOOK:
        NECK[w] = neck_rig(ch)
for f in FR:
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
        d.z = max(-0.55, min(0.45, want.normalized().z)) if p is not None else 0.0
        dp = D_PREV.get(w)
        d = d if (dp is None or f == fr(CUT)) else dp.lerp(d, 0.3).normalized()
        D_PREV[w] = d
        tgt.location = hp + d * 2.0
        tgt.keyframe_insert("location", frame=f)
    if f % 240 == 0:
        print("necks", f, "/", N, round(time.time() - _T0), flush=True)

# faces: worry + the lips follow the real voices
LS = lipsync.Voices(fps=FPS)
for a, b, who, text, fn in LINES:
    if who in CH:
        LS.add(who, os.path.join(HERE, "voices", fn + ".mp3"), a)
WORRY = {"mom": [(0, 1.2), (CUT, 1.6), (T_BLOCK, 2.0), (T_GO, 2.2)],
         "kian": [(0, 0.8), (CUT, 1.4), (T_BLOCK, 2.0)],
         "soldier": [(0, 0.6), (T_BLOCK, 1.0)]}
for w, ch in CH.items():
    if w == "me":
        continue
    sk = ch.body.data.shape_keys
    for f in range(1, N + 1, 1 if w in WORRY else 3):
        t = tof(f)
        v = 0.0
        for a_, x in WORRY.get(w, [(0, 1.0), (T_BLOCK, 1.5)]):
            if t >= a_:
                v = x
        lv = LS.level(w, t)
        st = dict(t=t, seed=ch.seed, worry=v, talking=lv if lv > 0.03 else False, zombie=0.0)
        for kname, val in anim.face(st).items():
            if kname in ch.keys:
                ch._put(sk, f'key_blocks["{kname}"].value', 0, f, max(0.0, min(1.0, val)))
    ch.flush()
print("faces done", round(time.time() - _T0), flush=True)

# ------------------------------------------------------------------ light
w_ = bpy.data.worlds.new("Night")
sc.world = w_
w_.use_nodes = True
bgn = next(n for n in w_.node_tree.nodes if n.type == "BACKGROUND")
bgn.inputs["Color"].default_value = (0.012, 0.018, 0.04, 1)
bgn.inputs["Strength"].default_value = 1.0
moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
sc.collection.objects.link(moon)
moon.data.energy, moon.data.color, moon.data.angle = 0.12, (0.6, 0.7, 1.0), math.radians(1)
moon.rotation_euler = (math.radians(55), 0, math.radians(40))
home_lamp = P.area_light((HX + 2.3, 0.9, 2.2), (HX, 2.5, 0.8), 160, 1.0, (1.0, 0.78, 0.5), name="Home lamp light")
home_fill = P.area_light((HX + 0.5, 3.0, 2.65), (HX + 0.5, 3.0, 0), 70, 2.0, (1.0, 0.85, 0.65), name="Home ceiling fill")
tv_l = P.area_light((TV_C.x, 0.4, TV_C.z), (TV_C.x, 4.0, 1.0), 60, 1.2, (0.55, 0.65, 1.0), size_y=0.7, name="TV glow")
win_flash = P.area_light((HX + 3.2, 2.6, 1.6), (HX, 2.6, 1.2), 0, 1.0, (1.0, 0.5, 0.15), size_y=1.4, name="Window flash")
street_fill = P.area_light((-1.0, 12.0, 3.5), (0.5, 15.5, 1.5), 120, 3.0, (0.7, 0.75, 1.0), name="Street fill")
for f in FR:
    t = tof(f)
    tv_l.data.energy = 60 * (0.8 + 0.2 * math.sin(t * 7.3) * math.sin(t * 2.1))
    tv_l.data.keyframe_insert("energy", frame=f)
    ph = (t * 1.2) % 1.0
    win_flash.data.energy = 220 * max(0.0, math.sin(ph * math.pi * 2)) ** 4
    win_flash.data.keyframe_insert("energy", frame=f)
    for bm_, bl, off in BEACON:
        on = max(0.0, math.sin(((t * 1.3 + off) % 1.0) * math.pi * 2)) ** 3
        bl.data.energy = 90 * on
        bl.data.keyframe_insert("energy", frame=f)
        e = bm_.node_tree.nodes.get("Emission")
        node = e.inputs["Strength"] if e else next(n for n in bm_.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
        node.default_value = 25 * on
        node.keyframe_insert("default_value", frame=f)

# ------------------------------------------------------------------ me: no head in my own eyes
for o in me.objects:
    if o.type in ("MESH", "CURVE") and o is not me.body and not any(s in o.name.lower() for s in ("sweater", "trousers", "sneaker")):
        if o.animation_data:
            o.animation_data_clear()
        o.hide_render = True
        o.hide_viewport = True
_md = me.body.modifiers.new("Hide my head", "MASK")
_md.vertex_group, _md.invert_vertex_group, _md.threshold = "head", True, 0.35

# ------------------------------------------------------------------ POV camera
DOWN_HAND = lambda: my_eye() + body_fwd(me) * 0.35 + Vector((0, 0, -0.75))  # noqa: E731
CAM = [(0.0, P_(TVP + Vector((0, 0, -0.05)))), (T("02_mom_hurry") - 0.5, H_("mom")), (T_ZIP - 0.3, BAGP),
       (T_KIAN_UP - 0.1, H_("kian")), (T_LEAVE + 0.4, H_("mom")), (T_LEAVE + 1.4, "walk"),
       (CUT, P_(V(1.3, 17.0, 1.7))), (T_BLOCK - 0.4, H_("soldier")), (T("04_kian_mom") - 0.3, H_("kian")),
       (T("05_mom_take") - 0.3, H_("mom")), (T("06_soldier_decide") - 0.2, H_("soldier")),
       (T("07_me_go") - 0.3, H_("kian")), (T_BOARD + 0.3, H_("kian")), (T_SHUT - 0.3, BUSP((BX0, DOOR_Y[1], 1.6))),
       (T_GO - 1.0, H_("kian")), (T_LOOKBUS, BUSP((2.7, BY0, 2.0))), (T_POCKET, DOWN_HAND), (T_NOTE - 0.4, "note"),
       (T_MOM, lambda: head_pos(mom) + Vector((0, 0, -0.14))), (T_BLACK - 0.5, P_(V(1.0, 60.0, 2.0)))]
SPEED = {"walk": 0.25}
LENS = [(0.0, 16.0), (T_BLOCK - 0.5, 16.0), (T_BLOCK + 0.3, 20.0), (E("03_soldier_one"), 20.0), (E("03_soldier_one") + 0.6, 16.0),
        (T_GO - 1.0, 16.0), (T_GLASS, 19.0), (T_LOOKBUS + 1.0, 19.0), (T_LOOKBUS + 2.5, 18.0), (T_POCKET, 16.0), (END, 16.0)]


def lens_at(t):
    for (a, la), (b, lb) in zip(LENS, LENS[1:]):
        if a <= t <= b:
            return la + (lb - la) * seg(t, a, b)
    return LENS[-1][1]


cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.sensor_width, cam.data.clip_start, cam.data.clip_end = 36, 0.04, 600.0
d_prev = q_prev = eye_prev = None
LOOKBACK = []
for f in FR:
    t = tof(f)
    t_now[0] = t
    sc.frame_set(f)
    cur, sp = CAM[0][1], 0.4
    for a_, x in CAM:
        if t >= a_:
            cur = x
            sp = SPEED.get(x, 0.35) if isinstance(x, str) else 0.35
    eye = my_eye()
    cut = f == fr(CUT)
    eye = eye if eye_prev is None or cut else eye_prev.lerp(eye, 0.6)
    eye_prev = eye.copy()
    tp = eye + body_fwd(me) * 3.0 + Vector((0, 0, -0.25)) if cur == "walk" else resolve(cur)
    want = (tp - eye).normalized()
    d = want if d_prev is None or cut else d_prev.lerp(want, sp).normalized()
    d_prev = d
    bfm = body_fwd(me)
    fl = Vector((d.x, d.y, 0))
    LOOKBACK.append((f, fl.normalized().dot(bfm) < math.cos(math.radians(70)) if fl.length > 1e-3 else False))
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
sc.frame_set(1)
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", "20"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
print("BEATS", dict(CUT=CUT, T_BLOCK=T_BLOCK, T_BOARD=T_BOARD, T_SHUT=T_SHUT, T_GO=T_GO, t_in=t_in, T_GLASS=T_GLASS,
                    T_POCKET=T_POCKET, T_NOTE=T_NOTE, T_MOM=T_MOM, T_BLACK=T_BLACK, END=END), flush=True)
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for tt in [float(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(fr(tt))
        sc.render.filepath = os.path.join(HERE, "test", f"s_{tt:06.2f}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "ls.blend"))
print("FILM DONE", round(time.time() - _T0), flush=True)
