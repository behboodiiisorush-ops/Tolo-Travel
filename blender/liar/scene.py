"""«یکی دروغ می‌گه» — the whole film in one scene (POV of «من», the detective). Story / times: caps.py.
Sets: the dorm roof in the rain (Kian below in the courtyard) and the dorm lobby (x = LX).
    ../cast/bpy.sh scene.py --still 2,8,13,22,27,48     test stills (seconds) -> test/s_<t>.png   (LITE=1: fast)
    ../cast/bpy.sh scene.py --save                      -> film.blend  (render.py renders it)
"""
import bpy, sys, os, math, random
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, os.path.join(HERE, "..", "night_bus"))
args = sys.argv
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_liar.blend"))
import mocap              # noqa: E402
import props as P         # noqa: E402
import anim               # noqa: E402
import cast               # noqa: E402
import caps as C          # noqa: E402

FPS = 24
LITE = os.environ.get("LITE") == "1"
sc = bpy.context.scene
sc.render.fps = FPS
F0, F1 = 1, int(round(C.END * FPS)) + 1
sc.frame_start, sc.frame_end = F0, F1
FR = range(F0, F1 + 1)
# frames that get per-frame work (camera, necks): odd frames (renders are on twos), or short windows before stills
if "--still" in args:
    _st = [float(v) for v in args[args.index("--still") + 1].split(",")]
    WORK = sorted(set().union(*[range(max(1, int(round(x * 24)) + 1 - 48), int(round(x * 24)) + 2) for x in _st]))
    STEP = 1
else:
    WORK = list(range(F0, F1 + 1, 2))
    STEP = 2


def lerp_k(k):
    """per-frame follow speed k, scaled to the step between worked frames"""
    return 1 - (1 - k) ** STEP
MOC = os.path.join(HERE, "..", "mocap")
TEX = os.path.join(HERE, "textures")
RND = random.Random(7)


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


def V(*a):
    return Vector(a)


def img_mat(name, fn, emit=0.0, rough=0.7):
    return P.image(name, os.path.join(TEX, fn), strength=emit, rough=rough)


# ================================================================== the roof (z = 0) and the courtyard (z = GZ)
GZ = -10.2
wet = P.mat("Wet roof", (0.16, 0.16, 0.17), 0.12)
P.grime(wet, scale=3.0, dark=0.55, rough_var=0.35, bump=0.04)
P.box((0, 1, -0.15), (14, 12, 0.3), wet, "Roof slab")
plaster = P.mat("Facade plaster", (0.62, 0.58, 0.52), 0.85)
P.grime(plaster, scale=2.0, dark=0.7)
brick = P.tiles("Facade brick", (0.55, 0.33, 0.22), (0.5, 0.29, 0.2), (0.72, 0.7, 0.66), size=0.25, width=0.12, rough=0.8, wall=True)
for y0, sy in ((6.9, 0.3),):                                          # parapet towards the courtyard
    P.box((0, y0, 0.45), (14, sy, 0.9), plaster, "Parapet")
P.box((-7.05, 1, 0.45), (0.3, 12, 0.9), plaster, "Parapet L")
P.box((7.05, 1, 0.45), (0.3, 12, 0.9), plaster, "Parapet R")
P.box((0, 7.05, GZ / 2), (14.4, 0.2, -GZ), brick, "Our facade")          # our building's wall down to the yard
for i in range(-3, 4):                                                 # our windows (seen when looking down)
    for k in range(3):
        P.box((i * 1.9, 7.17, GZ + 1.6 + k * 3.1), (1.1, 0.05, 1.3),
              P.emit("Our window lit", (1.0, 0.82, 0.55), 1.6) if (i + k) % 3 == 0 else P.mat("Our window", (0.04, 0.05, 0.07), 0.1),
              f"Our window {i} {k}")
# the green railing, painted today (glossy, wet)
green = P.mat("Fresh green paint", (0.06, 0.42, 0.14), 0.08)
for i in range(-14, 15):
    x = i * 0.5
    P.cyl(V(x, 6.95, 0.9), V(x, 6.95, 1.55), 0.022, green, f"Rail post {i}", verts=8)
for z in (1.2, 1.55):
    P.cyl(V(-7.0, 6.95, z), V(7.0, 6.95, z), 0.028, green, f"Rail {z}", verts=10)
# the stair hut with the door and the paper sign; a green hand rail by the door
P.box((-3.2, -2.8, 1.3), (2.4, 2.2, 2.6), plaster, "Stair hut")
door_m = P.mat("Metal door", (0.32, 0.36, 0.38), 0.4, metal=0.5)
door = P.box((-3.2, -1.68, 1.05), (0.95, 0.05, 2.05), door_m, "Roof door")
sign = P.plane((-3.2, -1.645, 1.32), (0.5, 0.35), img_mat("Paint sign", "sign_paint.png", 0.25), rot=(math.radians(90), 0, math.radians(180)), name="Paint sign")
P.box((-3.2, -1.6, 2.38), (0.4, 0.15, 0.12), P.emit("Hut lamp", (1.0, 0.85, 0.6), 6.0), "Hut lamp")
for x in (-2.55, -1.95):
    P.cyl(V(x, -1.55, 0.0), V(x, -1.55, 1.0), 0.02, green, "Door rail post", verts=8)
P.cyl(V(-2.55, -1.55, 1.0), V(-1.95, -1.55, 1.0), 0.026, green, "Door hand rail", verts=10)
# roof clutter: water tanks, a cooler, a dish, pipes, puddles
tank = P.mat("Tank", (0.75, 0.76, 0.72), 0.45, metal=0.3)
for x, y in ((4.5, -2.5), (5.6, -2.5)):
    P.cyl(V(x, y, 0.4), V(x, y, 1.7), 0.5, tank, "Water tank", verts=28)
    P.box((x, y, 0.2), (1.1, 1.1, 0.4), P.mat("Tank stand", (0.2, 0.2, 0.22), 0.6), "Tank stand")
P.box((3.4, 2.6, 0.45), (1.0, 1.0, 0.9), P.mat("Cooler", (0.7, 0.7, 0.66), 0.5), "Evaporative cooler")
P.box((3.4, 2.6, 1.02), (0.5, 0.5, 0.25), P.mat("Cooler top", (0.4, 0.4, 0.4), 0.5), "Cooler top")
P.sphere((-5.4, 3.2, 1.3), 0.55, P.mat("Dish", (0.85, 0.85, 0.85), 0.4), "Satellite dish", scale=(1, 0.25, 1))
P.cyl(V(-5.4, 3.3, 0), V(-5.4, 3.3, 1.2), 0.03, tank, "Dish pole")
P.cyl(V(-6.6, -4.0, 0.15), V(6.6, -4.0, 0.15), 0.06, P.mat("Pipe", (0.3, 0.3, 0.28), 0.5, metal=0.6), "Pipe")
puddle = P.mat("Puddle", (0.05, 0.06, 0.08), 0.02)
for x, y, sx, sy in ((-1.0, 3.6, 1.6, 0.9), (1.8, 5.2, 1.1, 0.7), (-4.0, 0.8, 1.3, 1.0), (0.5, 0.5, 0.9, 0.6)):
    P.sphere((x, y, 0.004), 1.0, puddle, "Puddle", scale=(sx, sy, 0.004))
# the courtyard below: tiles, trees, lamps, benches, the building across with the dorm name
yard = P.tiles("Yard tiles", (0.42, 0.4, 0.38), (0.36, 0.35, 0.33), (0.25, 0.25, 0.24), size=0.5, rough=0.2)
P.box((0, 15, GZ - 0.1), (40, 18, 0.2), yard, "Courtyard")
for x, y in ((-5.0, 11.0), (5.5, 12.5), (-1.5, 18.0)):
    P.cyl(V(x, y, GZ), V(x, y, GZ + 2.6), 0.14, P.mat("Trunk", (0.25, 0.17, 0.1), 0.9), "Tree trunk")
    P.sphere((x, y, GZ + 3.6), 1.5, P.mat("Leaves", (0.07, 0.17, 0.06), 0.8), "Tree crown", scale=(1, 1, 0.85))
for x in (-8.0, 2.0, 9.0):
    P.cyl(V(x, 11.5, GZ), V(x, 11.5, GZ + 3.2), 0.05, P.mat("Lamp pole", (0.15, 0.15, 0.15), 0.4, metal=0.6), "Lamp pole")
    P.sphere((x, 11.5, GZ + 3.25), 0.17, P.emit("Lamp", (1.0, 0.72, 0.4), 8.0), "Lamp")
    L = bpy.data.objects.new("Yard lamp", bpy.data.lights.new("Yard lamp", "POINT"))
    sc.collection.objects.link(L)
    L.location = (x, 11.5, GZ + 3.0)
    L.data.energy, L.data.color, L.data.shadow_soft_size = 260, (1.0, 0.72, 0.42), 0.3
for x in (-3.0, 4.0):
    P.box((x, 13.5, GZ + 0.42), (1.6, 0.45, 0.06), P.wood("Bench"), "Bench")
P.box((0, 24.5, GZ + 7), (40, 1.0, 14), brick, "Building across")
for i in range(-8, 9):
    for k in range(4):
        lit = RND.random() < 0.35
        P.box((i * 2.2, 23.95, GZ + 2.0 + k * 3.2), (1.2, 0.05, 1.4),
              P.emit("Far window lit", (1.0, 0.8, 0.55), 1.4) if lit else P.mat("Far window", (0.03, 0.04, 0.06), 0.1),
              f"Far window {i} {k}")
P.plane((0, 23.9, GZ + 1.2), (5.0, 0.93), img_mat("Dorm name", "dorm_name.png", 0.6), rot=(math.radians(90), 0, 0), name="Dorm name")
# an ambulance-orange blink in the yard (no police light, no emblem)
blink = bpy.data.objects.new("Yard blink", bpy.data.lights.new("Yard blink", "POINT"))
sc.collection.objects.link(blink)
blink.location = (6.0, 16.0, GZ + 1.2)
blink.data.color = (1.0, 0.55, 0.15)
kl = bpy.data.objects.new("Kian light", bpy.data.lights.new("Kian light", "POINT"))
sc.collection.objects.link(kl)
kl.location = (1.8, 14.0, GZ + 2.4)
kl.data.energy, kl.data.color, kl.data.shadow_soft_size = 160, (1.0, 0.75, 0.5), 0.4
# roof light: cool night fill + the hut lamp
moon = bpy.data.objects.new("Night", bpy.data.lights.new("Night", "SUN"))
sc.collection.objects.link(moon)
moon.rotation_euler = (math.radians(50), 0, math.radians(30))
moon.data.energy, moon.data.color = 0.35, (0.55, 0.65, 1.0)
hut = bpy.data.objects.new("Hut light", bpy.data.lights.new("Hut light", "POINT"))
sc.collection.objects.link(hut)
hut.location = (-3.2, -1.2, 2.3)
hut.data.energy, hut.data.color = 120, (1.0, 0.82, 0.55)

# ================================================================== the lobby (x around LX)
LX = 60.0
fl = P.tiles("Lobby floor", (0.68, 0.64, 0.58), (0.6, 0.56, 0.5), (0.4, 0.38, 0.35), size=0.5, rough=0.25)
P.box((LX, 1, -0.1), (16, 16, 0.2), fl, "Lobby floor")
lw = P.mat("Lobby wall", (0.8, 0.78, 0.72), 0.85)
P.grime(lw, scale=2.5, dark=0.8)
low = P.tiles("Wall tiles", (0.55, 0.62, 0.66), (0.5, 0.58, 0.62), (0.8, 0.8, 0.78), size=0.25, rough=0.3, wall=True)
P.box((LX, 9.1, 1.6), (16, 0.2, 3.2), lw, "Lobby wall back")
P.box((LX, -7.1, 1.6), (16, 0.2, 3.2), lw, "Lobby wall front")
P.box((LX - 8.1, 1, 1.6), (0.2, 16, 3.2), lw, "Lobby wall L")
P.box((LX + 8.1, 1, 1.6), (0.2, 16, 3.2), lw, "Lobby wall R")
for x0, side in ((LX - 7.99, 1), (LX + 7.99, -1)):
    P.box((x0, 1, 0.6), (0.02, 16, 1.2), low, "Tile skirt")
P.box((LX, 1, 3.25), (16, 16, 0.1), P.mat("Ceiling", (0.85, 0.85, 0.82), 0.9), "Lobby ceiling")
for x, y in ((LX - 3, -2), (LX + 3, -2), (LX - 3, 4), (LX + 3, 4)):
    P.box((x, y, 3.17), (1.2, 0.25, 0.05), P.emit("Fluorescent", (0.92, 0.97, 1.0), 9.0), "Fluorescent")
    L = bpy.data.objects.new("Lobby light", bpy.data.lights.new("Lobby light", "AREA"))
    sc.collection.objects.link(L)
    L.location = (x, y, 3.1)
    L.data.size, L.data.size_y, L.data.shape = 1.2, 0.3, "RECTANGLE"
    L.data.energy, L.data.color = 140, (0.9, 0.96, 1.0)
# glass entrance in the back wall, rain-dark outside, with the hours sign
P.box((LX + 5.0, 9.0, 1.25), (2.4, 0.08, 2.5), P.glass("Entrance glass", (0.75, 0.82, 0.9), 0.05), "Entrance glass")
P.box((LX + 5.0, 9.5, 1.25), (2.6, 0.1, 2.6), P.mat("Night outside", (0.01, 0.015, 0.03), 0.9), "Outside dark")
for dx in (-1.25, 0.0, 1.25):
    P.box((LX + 5.0 + dx, 8.98, 1.25), (0.06, 0.1, 2.5), P.mat("Door frame", (0.2, 0.2, 0.22), 0.4, metal=0.6), "Door frame")
P.plane((LX + 5.0, 8.95, 2.75), (0.9, 0.3), img_mat("Hours", "hours.png", 0.15), rot=(math.radians(90), 0, 0), name="Hours sign")
P.plane((LX - 0.5, 8.98, 2.75), (2.6, 0.48), img_mat("Dorm name in", "dorm_name.png", 0.3), rot=(math.radians(90), 0, 0), name="Dorm name inside")
P.box((LX + 5.0, 8.0, 0.01), (1.6, 0.9, 0.02), P.mat("Door mat", (0.15, 0.12, 0.1), 0.95), "Door mat")
# the guard's booth: glass front, desk, the small TV, a kettle, the booth sign
BX, BY = LX - 0.2, 6.6
bw = P.mat("Booth wall", (0.55, 0.5, 0.44), 0.7)
P.box((BX, BY + 1.3, 1.3), (3.0, 0.1, 2.6), bw, "Booth back")
P.box((BX - 1.5, BY, 1.3), (0.1, 2.6, 2.6), bw, "Booth side L")
P.box((BX + 1.5, BY, 1.3), (0.1, 2.6, 2.6), bw, "Booth side R")
P.box((BX, BY - 1.3, 0.5), (3.0, 0.1, 1.0), bw, "Booth front low")
P.box((BX, BY - 1.3, 1.65), (3.0, 0.04, 1.3), P.glass("Booth glass", (0.85, 0.9, 0.95), 0.03), "Booth glass")
P.box((BX, BY, 2.62), (3.1, 2.7, 0.06), bw, "Booth roof")
P.plane((BX, BY - 1.33, 2.45), (1.2, 0.34), img_mat("Booth sign", "booth.png", 0.2), rot=(math.radians(90), 0, 0), name="Booth sign")
P.box((BX, BY + 0.7, 0.78), (2.6, 0.7, 0.05), P.wood("Booth desk"), "Booth desk")
P.box((BX + 0.4, BY + 0.85, 1.02), (0.62, 0.32, 0.42), P.mat("TV case", (0.05, 0.05, 0.05), 0.4), "TV")
tv = P.plane((BX + 0.4, BY + 0.685, 1.03), (0.56, 0.35), img_mat("TV screen", "tv.png", 1.4, 0.3), rot=(math.radians(90), 0, 0), name="TV screen")
TVL = bpy.data.objects.new("TV light", bpy.data.lights.new("TV light", "POINT"))
sc.collection.objects.link(TVL)
TVL.location = (BX + 0.4, BY + 0.3, 1.1)
TVL.data.energy, TVL.data.color = 25, (0.6, 0.9, 0.6)
P.cyl(V(BX - 0.6, BY + 0.7, 0.81), V(BX - 0.6, BY + 0.7, 1.0), 0.08, P.mat("Kettle", (0.75, 0.75, 0.78), 0.2, metal=0.8), "Kettle")
P.box((BX - 0.3, BY + 0.6, 0.82), (0.25, 0.2, 0.02), P.mat("Logbook", (0.15, 0.25, 0.45), 0.6), "Logbook")
P.box((BX, BY + 0.2, 0.45), (0.5, 0.5, 0.06), P.mat("Stool", (0.3, 0.2, 0.12), 0.6), "Booth stool")
# notice board on the left wall
nb = P.box((LX - 7.95, 2.0, 1.6), (0.05, 2.4, 1.3), P.mat("Cork", (0.55, 0.38, 0.22), 0.9), "Notice board")
for i, (y, z) in enumerate(((1.35, 1.8), (2.15, 1.75), (2.8, 1.5), (1.4, 1.25))):
    P.plane((LX - 7.92, y, z), (0.42, 0.56), img_mat(f"Note {i}", f"note{i}.png", 0.08), rot=(math.radians(90), 0, math.radians(90)), name=f"Note {i}")
# stairs in the front-left corner, a bench, a water cooler, a plant, shoe rack
step_m = P.mat("Stone steps", (0.55, 0.53, 0.5), 0.5)
for k in range(10):
    P.box((LX - 5.6, -5.2 + k * 0.3, 0.09 + k * 0.17), (2.2, 0.3, 0.18 + k * 0.34), step_m, f"Step {k}")
P.box((LX + 6.8, 0.0, 0.45), (0.5, 2.0, 0.08), P.wood("Lobby bench"), "Lobby bench")
for dy in (-0.8, 0.8):
    P.box((LX + 6.8, dy, 0.22), (0.45, 0.06, 0.44), P.mat("Bench leg", (0.2, 0.2, 0.2), 0.4, metal=0.6), "Bench leg")
P.box((LX + 7.6, 4.8, 0.6), (0.4, 0.4, 1.2), P.mat("Water cooler", (0.85, 0.85, 0.85), 0.3), "Water cooler")
P.cyl(V(LX + 7.6, 4.8, 1.2), V(LX + 7.6, 4.8, 1.55), 0.14, P.glass("Bottle", (0.6, 0.8, 1.0)), "Water bottle")
P.cyl(V(LX - 7.4, 7.6, 0), V(LX - 7.4, 7.6, 0.45), 0.22, P.mat("Pot", (0.5, 0.25, 0.15), 0.7), "Plant pot")
P.sphere((LX - 7.4, 7.6, 0.95), 0.5, P.mat("Plant", (0.1, 0.3, 0.1), 0.8), "Plant", scale=(1, 1, 1.2))
P.box((LX + 2.6, 8.7, 0.5), (1.8, 0.4, 1.0), P.wood("Shoe rack"), "Shoe rack")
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
# speed: while motion, camera and necks are built every frame_set would evaluate the heavy body meshes;
# hide every mesh in the viewport depsgraph until the render settings below
_HIDDEN = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and not o.hide_viewport]
for _o in _HIDDEN:
    _o.hide_viewport = True
for o in CH["me"].objects:                      # my own head is never seen
    if o.type in ("MESH", "CURVE") and o is not CH["me"].body and not any(
            s_ in o.name.lower() for s_ in ("sweater", "trousers", "sneaker")):
        bpy.data.objects.remove(o, do_unlink=True)
CH["me"].objects = objects_of(CH["me"].rig)


def overl(t0, t1):
    a, b = max(F0, fr(t0)), min(F1, fr(t1))
    return (a, b) if b >= a else None


def path_len(pts):
    return sum((q - p).length for p, q in zip(pts, pts[1:]))


WALK = 1.15


def walk_path(ch, t0, pts, name="walking", blend=6, speed=WALK):
    pts = [Vector(p) for p in pts]
    L = path_len(pts)
    t1 = t0 + L / speed
    o = overl(t0, t1 + 0.1)
    if not o:
        return t1
    a, b = o
    seglen = [(q - p).length for p, q in zip(pts, pts[1:])]

    def at(d):
        for (p, q), l in zip(zip(pts, pts[1:]), seglen):
            if d <= l:
                return p.lerp(q, d / max(l, 1e-6)), (q - p)
            d -= l
        return pts[-1], pts[-1] - pts[-2]
    head = {}

    def place(j):
        t = tof(a + j)
        d = max(0.0, min(L, (t - t0) * speed))
        p, v = at(d)
        want = math.degrees(math.atan2(-v.x, v.y)) if v.length > 1e-4 else 0.0
        prev = head.get("f", want)
        dd = (want - prev + 180) % 360 - 180
        head["f"] = prev + dd * 0.25
        return (p.x, p.y, p.z), head["f"]
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=(ch.seed % 5) * 0.2, loop=True, in_place=True,
                place=place, blend=blend)
    return t1


def stand(ch, t0, t1, pos, facing, name="breathing_idle", blend=6, turn=None, src=None):
    o = overl(t0, t1)
    if not o:
        return
    a, b = o
    s0 = (tof(a) - t0) + (src if src is not None else (ch.seed % 7) * 0.37)
    if turn:
        ta, tb, f0_ = turn
        place = lambda j: (tuple(pos), f0_ + (facing - f0_) * seg(tof(a + j), ta, tb))   # noqa: E731
        mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=s0, loop=True, in_place=True, place=place,
                    blend=blend)
    else:
        mocap.apply(ch, clip(name), start=a, length=b - a + 1, offset=tuple(pos), facing=facing, src_from=s0,
                    loop=True, blend=blend)


def face_to(p, q):
    v = Vector(q) - Vector(p)
    return math.degrees(math.atan2(-v.x, v.y))


# --- places
K_POS = V(0.6, 15.0, GZ)                          # Kian on his back in the yard
PT_POS = V(0.75, 15.75, GZ)                       # my partner kneeling by him
ME_ROOF = [V(-2.7, -1.0, 0), V(-1.2, 2.0, 0), V(0.4, 6.4, 0)]
MA = V(LX - 2.7, 3.3, 0)
RE = V(LX - 0.1, 4.3, 0)
AR = V(LX + 2.7, 3.4, 0)
PT_L = V(LX + 5.6, 6.4, 0)
ME_MA, ME_RE, ME_AR = V(LX - 2.1, 1.65, 0), V(LX - 0.1, 2.55, 0), V(LX + 2.1, 1.75, 0)
ME_MID = V(LX - 0.2, 0.4, 0)
ME_FAR = V(LX, -2.9, 0)
ME_SIGN = V(-2.4, 0.4, 0)

import mpfb_tools as M  # noqa: E402
CLOTHES = {"me": {"sweater": (0.13, 0.13, 0.14)}, "partner": {"sweater": (0.2, 0.24, 0.32)}, "rezaei": {"sweater": (0.36, 0.25, 0.15), "trousers": (0.2, 0.2, 0.22)},
           "mahsa": {"sweater": (0.52, 0.11, 0.17), "trousers": (0.17, 0.24, 0.4)}}
for w_, cols in CLOTHES.items():
    for o in CH[w_].objects:
        for part, col in cols.items():
            if o.type == "MESH" and part in o.name.lower():
                for ms in o.material_slots:          # the build already recoloured it: change that multiply colour
                    if ms.material and ms.material.node_tree:
                        for n in ms.material.node_tree.nodes:
                            if n.bl_idname == "ShaderNodeMix" and n.blend_type == "MULTIPLY":
                                n.inputs[6].default_value = M.lin(col) + (1,)
print('STAGE motion', flush=True)
me, ar, ma, ki, re_, pt = (CH[w] for w in ("me", "arian", "mahsa", "kian", "rezaei", "partner"))

# --- me (POV body; the camera rides my head)
t_ = walk_path(me, 0.0, ME_ROOF, speed=1.9, name="walking")
stand(me, t_, 10.6, ME_ROOF[-1], 0.0)
t_ = walk_path(me, 10.6, [ME_ROOF[-1], V(-1.0, 2.6, 0), ME_SIGN], speed=1.7)      # up to the stair hut
stand(me, t_, 15.0, ME_SIGN, face_to(ME_SIGN, V(-3.2, -1.65, 0)))
stand(me, 15.0, 18.2, ME_MID, 0.0)
t_ = walk_path(me, 18.2, [ME_MID, ME_MA])
stand(me, t_, 34.6, ME_MA, face_to(ME_MA, MA))
t_ = walk_path(me, 34.6, [ME_MA, ME_RE])
stand(me, t_, 52.4, ME_RE, face_to(ME_RE, RE))
t_ = walk_path(me, 52.4, [ME_RE, ME_AR])
stand(me, t_, 68.6, ME_AR, face_to(ME_AR, AR))
t_ = walk_path(me, 68.6, [ME_AR, ME_FAR], speed=1.4)                              # step back: all three in view
stand(me, t_, 75.8, ME_FAR, 0.0)
t_ = walk_path(me, 75.8, [ME_FAR, V(LX - 1.2, 1.9, 0)], speed=1.5)
stand(me, t_, 86.4, V(LX - 1.2, 1.9, 0), face_to(V(LX - 1.2, 1.9, 0), MA))
t_ = walk_path(me, 86.4, [V(LX - 1.2, 1.9, 0), V(LX + 1.75, 2.15, 0)])
stand(me, t_, C.END + 0.2, V(LX + 1.75, 2.15, 0), face_to(V(LX + 1.75, 2.15, 0), AR))

# --- Kian (lying still, breathing) and my partner (kneeling by him, then in the lobby by the door)
stand(ki, 0.0, 15.0, K_POS, 100.0, name="laying_breathless")
stand(ki, 15.0, C.END + 0.2, V(-40, -40, 0), 0.0, name="laying_idle")
stand(pt, 0.0, 15.0, PT_POS, face_to(PT_POS, K_POS), name="kneeling_idle")
stand(pt, 15.0, 104.2, PT_L, face_to(PT_L, V(LX, 2, 0)))
t_ = walk_path(pt, 104.2, [PT_L, V(LX + 4.0, 4.8, 0), AR + V(0.55, 0.85, 0)])
stand(pt, t_, C.END + 0.2, AR + V(0.55, 0.85, 0), face_to(AR + V(0.55, 0.85, 0), AR), name="breathing_idle")

# --- Mahsa: nervous; crying when the truth comes out
ma_f = face_to(MA, ME_MA)
stand(ma, 0.0, 30.0, MA, ma_f, name="breathing_idle")
stand(ma, 30.0, 76.0, MA, ma_f, name="nervously_look_around")
stand(ma, 76.0, 81.0, MA, face_to(MA, V(LX - 1.2, 1.9, 0)), name="breathing_idle")
stand(ma, 81.0, C.END + 0.2, MA, face_to(MA, V(LX - 1.2, 1.9, 0)), name="crying", src=0.0)

# --- Mr Rezaei: calm guard in front of his booth, a hand pointing back at the TV
re_f = face_to(RE, ME_RE)
stand(re_, 0.0, 44.6, RE, re_f, name="breathing_idle")
stand(re_, 44.6, 47.4, RE, re_f + 70, name="pointing", src=0.0)
stand(re_, 47.4, C.END + 0.2, RE, re_f, name="breathing_idle")

# --- Arian: on edge, the right hand goes into the pocket; then the green palm; then broken
ar_f = face_to(AR, ME_AR)
stand(ar, 0.0, 56.0, AR, ar_f, name="breathing_idle")
stand(ar, 56.0, 59.4, AR, ar_f, name="hands_forward_gesture", src=0.0)
stand(ar, 59.4, 92.4, AR, ar_f, name="breathing_idle")
stand(ar, 92.4, 99.2, AR, face_to(AR, V(LX + 1.75, 2.15, 0)), name="breathing_idle")
stand(ar, 99.2, 105.2, AR, face_to(AR, V(LX + 1.75, 2.15, 0)), name="crying", src=0.0)
stand(ar, 105.2, C.END + 0.2, AR, face_to(AR, V(LX + 1.75, 2.15, 0)), name="terrified", src=0.4)


def head_pos(ch):
    r = ch.rig
    return (r.matrix_world @ r.pose.bones["head"].matrix).translation + Vector((0, 0, 0.1))


def bone_w(ch, name, tail=False):
    r = ch.rig
    b = r.pose.bones[name]
    return r.matrix_world @ (b.tail if tail else b.head)


def my_eye():
    hm = me.rig.matrix_world @ me.rig.pose.bones["head"].matrix
    return hm.translation + Vector((0, 0, 0.12))


# --- Arian's right hand: pocket (59.6-92.6), then held up open to me (92.6-99)
ik_t = P.empty("Arian hand target")
ik = ar.rig.pose.bones["lowerarm_r"].constraints.new("IK")
ik.target, ik.chain_count = ik_t, 2
for t, v in ((0, 0.0), (C.POCKET[0], 0.0), (C.POCKET[0] + 0.8, 1.0), (99.0, 1.0), (99.8, 0.0)):
    ik.influence = v
    ik.keyframe_insert("influence", frame=fr(t))
for f in range(max(F0, fr(C.POCKET[0] - 0.2)), min(F1, fr(100.2)) + 1):
    t = tof(f)
    sc.frame_set(f)
    hip = bone_w(ar, "thigh_r")
    side = (bone_w(ar, "thigh_r") - bone_w(ar, "thigh_l")).normalized()
    fwd = (my_eye() - head_pos(ar))
    fwd.z = 0
    fwd.normalize()
    pocket = hip + side * 0.09 + fwd * 0.04 + V(0, 0, -0.1)
    shown = head_pos(ar) + fwd * 0.42 + V(0, 0, -0.42) + side * 0.06
    ik_t.location = pocket.lerp(shown, seg(t, C.PALM[0], C.PALM[0] + 0.9))
    ik_t.keyframe_insert("location", frame=f)
# green paint on his right hand and fingers: painted into his skin (vertex weights of the hand bones),
# switched on when the hand goes into the pocket (before that it is clean)
_body = ar.body
_vg = {g.index: g.name for g in _body.vertex_groups if g.name.endswith("_r") and (
    g.name.startswith("hand") or any(g.name.startswith(fn) for fn in ("thumb", "index", "middle", "ring", "pinky")))}
_attr = _body.data.color_attributes.new("paint", "FLOAT_COLOR", "POINT")
for v in _body.data.vertices:
    w_ = sum(g.weight for g in v.groups if g.group in _vg)
    w_ = max(0.0, min(1.0, (w_ - 0.35) / 0.4))
    _attr.data[v.index].color = (w_, w_, w_, 1.0)
for ms in _body.material_slots:
    m = ms.material
    if not m or not m.node_tree or not any(k_ in m.name for k_ in ("body", "fingernails")):
        continue
    nt = m.node_tree
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if out is None or not out.inputs["Surface"].is_linked:
        continue
    skin_sh = out.inputs["Surface"].links[0].from_socket
    gp = nt.nodes.new("ShaderNodeBsdfPrincipled")
    gp.inputs["Base Color"].default_value = M.lin((0.06, 0.42, 0.14)) + (1,)
    gp.inputs["Roughness"].default_value = 0.25
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "paint"
    pv = nt.nodes.new("ShaderNodeValue")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(at.outputs["Fac"], mul.inputs[0])
    nt.links.new(pv.outputs[0], mul.inputs[1])
    ms_ = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul.outputs[0], ms_.inputs[0])
    nt.links.new(skin_sh, ms_.inputs[1])
    nt.links.new(gp.outputs[0], ms_.inputs[2])
    nt.links.new(ms_.outputs[0], out.inputs["Surface"])
    for t, v in ((0, 0.0), (C.POCKET[0] + 0.6, 0.0), (C.POCKET[0] + 0.7, 1.0)):
        pv.outputs[0].default_value = v
        pv.outputs[0].keyframe_insert("default_value", frame=fr(t))
paint = None

# a rig's place/facing keys must not glide from one set to another between segments
for c_ in CH.values():
    act_ = c_.rig.animation_data.action
    for dp_, n_ in (("location", 3), ("rotation_euler", 3)):
        for i_ in range(n_):
            fc_ = act_.fcurve_ensure_for_datablock(c_.rig, dp_, index=i_)
            for kp_ in fc_.keyframe_points:
                kp_.interpolation = "CONSTANT"
print('STAGE camera', flush=True)
# me: no head (hair, brows, eyes, glasses...) in my own eyes
for o in me.objects:
    if o.type in ("MESH", "CURVE") and o is not me.body and not any(
            s_ in o.name.lower() for s_ in ("sweater", "trousers", "sneaker", "shirt", "jacket", "pants", "shoe", "coat")):
        if o.animation_data:
            o.animation_data_clear()
        o.hide_render = True
        if o in _HIDDEN:
            _HIDDEN.remove(o)
for o in me.objects:
    if o.type in ("MESH", "CURVE") and not o.hide_render:
        for t_, h_ in ((0.0, True),):            # a clean camera at my eyes: my own body never in the frame
            o.hide_render = h_
            o.keyframe_insert("hide_render", frame=max(1, fr(t_)))
_md = me.body.modifiers.new("Hide my head", "MASK")
_md.vertex_group, _md.invert_vertex_group, _md.threshold = "head", True, 0.35
# ================================================================== my flashlight (right hand) and the POV camera
tgt_h = P.empty("My hand target")
ikm = me.rig.pose.bones["lowerarm_r"].constraints.new("IK")
ikm.target, ikm.chain_count = tgt_h, 2
torch_m = P.mat("Torch", (0.04, 0.04, 0.045), 0.35, metal=0.6)
torch = P.cyl(V(0, 0, 0), V(0, 0.2, 0), 0.022, torch_m, "Flashlight", verts=16)
lens_ = P.cyl(V(0, 0.2, 0), V(0, 0.21, 0), 0.03, P.emit("Torch lens", (1.0, 0.96, 0.85), 12.0), "Flashlight lens", verts=16)
lens_.parent = torch
torch.rotation_mode = "QUATERNION"
spot = bpy.data.objects.new("Torch beam", bpy.data.lights.new("Torch beam", "SPOT"))
sc.collection.objects.link(spot)
spot.data.energy, spot.data.spot_size, spot.data.spot_blend, spot.data.color = 900, math.radians(28), 0.45, (1.0, 0.95, 0.85)
spot.data.shadow_soft_size = 0.02
spot.rotation_mode = "QUATERNION"

# where I look: (t, target, follow speed)
H = lambda w: (lambda: head_pos(CH[w]))           # noqa: E731
Pt = lambda v: (lambda: Vector(v))                 # noqa: E731
CAM = [(0.0, Pt((-1.0, 3.0, 1.2)), 0.12), (1.6, Pt((0.4, 8.0, 0.2)), 0.12), (3.0, Pt(K_POS + V(0, 0, 0.3)), 0.1),
       (6.2, Pt(K_POS + V(0.05, 0.35, 0.3)), 0.1), (8.0, Pt(K_POS + V(0, 0, 0.2)), 0.1), (10.4, Pt((-1.4, 4.0, 1.1)), 0.1),
       (11.2, Pt((-3.2, -1.65, 1.3)), 0.12), (13.2, Pt((-2.2, -1.55, 0.95)), 0.1),
       (15.0, Pt((LX, 3.6, 1.45)), 0.3), (17.8, H("mahsa"), 0.12), (25.6, lambda: (bone_w(ma, 'foot_l') + bone_w(ma, 'foot_r')) / 2 + V(0, 0, 0.05), 0.14),
       (29.2, H("mahsa"), 0.12), (34.8, H("rezaei"), 0.12), (46.4, Pt((BX + 0.4, BY + 0.7, 1.05)), 0.12),
       (50.4, H("rezaei"), 0.12), (52.6, H("arian"), 0.12), (59.8, Pt(AR + V(0, 0, 0.95)), 0.1), (62.4, H("arian"), 0.12),
       (68.6, Pt((LX, 3.6, 1.3)), 0.08), (75.8, H("mahsa"), 0.1), (86.6, H("arian"), 0.1),
       (92.8, Pt(AR + V(0, 0, 1.15)), 0.12), (99.2, H("arian"), 0.12), (104.6, H("partner"), 0.1),
       (106.6, Pt(AR + V(0, 0, 1.05)), 0.1)]
# my right hand: torch held forward-low; on the roof it points where I look
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.lens, cam.data.sensor_width, cam.data.clip_start = 26, 36, 0.04
for t_, ln_ in ((0.0, 26), (3.0, 26), (3.8, 35), (9.9, 35), (10.5, 26), (25.6, 26), (26.3, 33), (29.0, 33), (29.6, 26), (46.6, 26), (47.3, 35), (50.0, 35),
                 (50.6, 26), (70.0, 26), (71.5, 24), (75.8, 24), (76.6, 26)):
    cam.data.lens = ln_
    cam.data.keyframe_insert("lens", frame=fr(t_))
d_prev = q_prev = None
torch.hide_render = lens_.hide_render = True              # only its light is seen (held below the frame)
for t_, v in ((0, 0.0),):
    ikm.influence = v
    ikm.keyframe_insert("influence", frame=fr(t_))
f_prev = None
for f in WORK:
    t = tof(f)
    if f_prev is None or f - f_prev > STEP:
        d_prev = q_prev = None
    f_prev = f
    sc.frame_set(f)
    cur, sp = CAM[0][1], CAM[0][2]
    for a_, x, s_ in CAM:
        if t >= a_:
            cur, sp = x, s_
    eye = my_eye()
    tp = cur()
    lean = seg(t, 2.8, 3.6) * (1 - seg(t, 9.8, 10.5))      # leaning over the parapet to look down
    if lean > 0:
        hz = Vector((tp.x - eye.x, tp.y - eye.y, 0))
        if hz.length > 1e-3:
            eye = eye + hz.normalized() * 0.28 * lean + Vector((0, 0, -0.05)) * lean
    want = (tp - eye).normalized()
    d = want if (d_prev is None or f == fr(15.0)) else d_prev.lerp(want, lerp_k(sp)).normalized()
    d_prev = d
    cam.location = eye
    q = d.to_track_quat("-Z", "Y")
    if q_prev is not None and q_prev.dot(q) < 0:
        q.negate()
    q_prev = q
    cam.rotation_quaternion = q
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    right = d.cross(V(0, 0, 1)).normalized()
    hand = eye + d * 0.25 + right * 0.24 + V(0, 0, -0.38)     # torch held low, just out of the frame
    aim = (tp - hand).normalized()
    torch.location = hand + aim * 0.02
    torch.rotation_quaternion = aim.to_track_quat("Y", "Z")
    torch.keyframe_insert("location", frame=f)
    torch.keyframe_insert("rotation_quaternion", frame=f)
    spot.location = hand + aim * 0.23
    spot.rotation_quaternion = aim.to_track_quat("-Z", "Y")
    spot.keyframe_insert("location", frame=f)
    spot.keyframe_insert("rotation_quaternion", frame=f)
    spot.data.energy = 700 if t < 15.0 else 0.0
    spot.data.keyframe_insert("energy", frame=f)
    blink.data.energy = 400 * (0.5 + 0.5 * math.sin(t * 7.0)) ** 4
    blink.data.keyframe_insert("energy", frame=f)

print('STAGE necks', flush=True)
# ================================================================== necks and faces
LOOK = {
    "partner": [(0, K_POS + V(0, 0, 0.3)), (3.4, "me"), (6.0, K_POS + V(0, 0, 0.3)), (8.0, "me"), (10.2, K_POS + V(0, 0, 0.3)),
                (15.0, V(LX, 2.5, 1.5)), (104.0, "ar")],
    "mahsa": [(0, "me"), (25.6, V(LX - 2.7, 1.5, 0.0)), (28.0, "me"), (33.0, V(LX + 3, 7, 1.0)), (36.0, "re"),
              (46.0, "me"), (54.0, "ar"), (60.0, "me"), (78.0, "me"), (88.0, "ar")],
    "rezaei": [(0, "me"), (44.8, V(BX + 0.4, BY + 0.7, 1.05)), (47.2, "me"), (56.0, "ar"), (68.0, "me"), (88.0, "ar")],
    "arian": [(0, "me"), (20.0, "ma"), (36.0, "re"), (52.6, "me"), (60.5, V(LX + 3.5, 0.0, 0.0)), (62.6, "me"),
              (76.0, "ma"), (86.6, "me"), (92.8, V(LX + 2.6, 2.5, 0.6)), (95.0, "me"), (99.2, V(LX + 2.4, 2.0, 0.0)),
              (105.0, "pt")],
    "kian": [(0, V(0.6, 9.6 + 3, GZ + 6))],
}
ALIAS = {"ar": "arian", "ma": "mahsa", "re": "rezaei", "pt": "partner"}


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


def body_fwd(ch):
    m = ch.rig.matrix_world.to_3x3()
    v = m @ Vector((0, -1, 0))
    v.z = 0
    return v.normalized() if v.length > 1e-4 else Vector((0, -1, 0))


for w, plan in LOOK.items():
    ch = CH[w]
    tgt = neck_rig(ch)
    d_prev = None
    f_prev = None
    for f in WORK:
        t = tof(f)
        if f_prev is None or f - f_prev > STEP:
            d_prev = None
        f_prev = f
        cur = None
        for a_, x in plan:
            if t >= a_:
                cur = x
        sc.frame_set(f)
        hp = head_pos(ch)
        if cur == "me":
            p = my_eye()
        elif isinstance(cur, str):
            p = head_pos(CH[ALIAS[cur]])
        else:
            p = Vector(cur)
        bf = body_fwd(ch)
        want = p - hp
        flat = Vector((want.x, want.y, 0))
        if flat.length < 1e-4:
            flat = bf.copy()
        ang = bf.xy.angle_signed(flat.xy)
        ang = max(-math.radians(75), min(math.radians(75), ang))
        c_, s_ = math.cos(-ang), math.sin(-ang)
        d = Vector((bf.x * c_ - bf.y * s_, bf.x * s_ + bf.y * c_, 0)).normalized()
        d.z = max(-0.6, min(0.6, want.normalized().z))
        d = d if d_prev is None else d_prev.lerp(d, lerp_k(0.25)).normalized()
        d_prev = d
        tgt.location = hp + d * 2.0
        tgt.keyframe_insert("location", frame=f)

WORRY = {"arian": [(0, 1.2), (56.0, 1.6), (86.6, 2.0)], "mahsa": [(0, 1.4), (29.4, 1.9), (81.0, 2.0)],
         "rezaei": [(0, 0.4), (88.0, 1.4)], "partner": [(0, 1.2), (15.0, 0.3)], "kian": [(0, 1.0)]}
for w, ch in CH.items():
    if w == "me":
        continue
    sk = ch.body.data.shape_keys
    for f in FR:
        t = tof(f)
        v = 0.0
        for a_, x in WORRY.get(w, [(0, 0.3)]):
            if t >= a_:
                v = x
        st = dict(t=t, seed=ch.seed, worry=v, talking=C.speaking(w, t), zombie=0.0)
        fc = anim.face(st)
        if w == "kian":
            fc = {k: (1.0 if "blink" in k.lower() or "close" in k.lower() else val) for k, val in fc.items()}
        for kname, val in fc.items():
            if kname in ch.keys:
                ch._put(sk, f'key_blocks["{kname}"].value', 0, f, max(0.0, min(1.0, val)))
    ch.flush()

print('STAGE world', flush=True)
for _o in bpy.data.objects:
    if _o.type in ("MESH", "CURVE") and _o.hide_viewport and _o in _HIDDEN:
        _o.hide_viewport = False
# ================================================================== world, render, stills / save
w = bpy.data.worlds.new("Night") if not sc.world else sc.world
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.012, 0.016, 0.03, 1)
bg.inputs[1].default_value = 1.0
sc.frame_set(F0)
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 6 if LITE else int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.render.use_persistent_data = True
sc.view_settings.view_transform = "AgX"
sc.view_settings.exposure = 0.3
sc.render.resolution_x, sc.render.resolution_y = 540, 960
if LITE:
    sc.render.resolution_percentage = 50
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for tt in [float(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(fr(tt))
        for w_, c_ in CH.items():
            print("POS", tt, w_, tuple(round(v, 2) for v in head_pos(c_)), c_.body.hide_render, flush=True)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{tt:06.2f}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "film.blend"))
print("SCENE DONE", flush=True)
