"""«پنج ثانیه بعد» — POV (the camera is «من»): walking down a street with Arian, he says what will happen five
seconds before it happens — a phone rings, a bucket of water lands on Rezaei, two cars bump — and then he sees
Arian stepping in front of a speeding car and pulls him back. Comic look (EEVEE cel + ink) like «دیوار»,
bodies from Mixamo capture through cast/motion.py (cross-fades + foot_lock + check).

    ../cast/bpy.sh scene.py --check                 -> motion_report.txt (must be CLEAN)
    ../cast/bpy.sh scene.py --still 40,300,...      -> test/s_XXXX.png
    ../cast/bpy.sh scene.py --save                  -> five_sec.blend (render.py renders from it)
Layout (metres): main road along +Y, x -9..0 (northbound lane x=-2.2); our sidewalk x 0..4.5 (top z=0.12),
buildings x>4.5; a side street along X at y 31..39 with a zebra crossing at x 0.5..4.
"""
import bpy, sys, os, math, json
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "studio"))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, HERE)                     # our captions.py must win over studio/captions.py
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.append(os.path.join(HERE, "..", "shelter3"))
import cast, anim                 # noqa: E402
import motion as MO               # noqa: E402
import look as LK                 # noqa: E402
import props as P                 # noqa: E402
import toon_look as T             # noqa: E402
from captions import LINES, END, BEATS, speaking  # noqa: E402

FPS = 24
N = int(END * FPS)
CLIPS = MO.load(["walking", "breathing_idle", "thinking", "dismissing_gesture", "nervously_look_around",
                 "hands_forward_gesture", "terrified", "sitting_idle", "talking_phone_pacing", "reloading",
                 "shaking_head_no", "head_nod_yes", "start_walking"])
cast.STYLE = LK.STYLE
LK.SKIN.update({"arian": (0.76, 0.46, 0.31), "rezaei": (0.58, 0.5, 0.42), "rescuer": (0.74, 0.47, 0.33),
                "me": (0.78, 0.5, 0.35)})
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
sc.frame_step = 2
SW = 0.12                       # sidewalk height


def fr(t):
    return int(round(t * FPS)) + 1


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


# ------------------------------------------------------------------ set
M_ = dict(
    road=P.mat("Asphalt", (0.24, 0.24, 0.26), 0.85), line=P.mat("Road paint", (0.92, 0.9, 0.82), 0.6),
    walk=P.mat("Sidewalk", (0.66, 0.62, 0.56), 0.9), curb=P.mat("Curb", (0.75, 0.74, 0.72), 0.8),
    bld1=P.mat("Building cream", (0.86, 0.78, 0.62), 0.9), bld2=P.mat("Building brick", (0.66, 0.38, 0.28), 0.9),
    bld3=P.mat("Building grey", (0.62, 0.64, 0.66), 0.9), bld4=P.mat("Building teal", (0.42, 0.6, 0.6), 0.9),
    win=P.mat("Window", (0.32, 0.45, 0.56), 0.15), frame=P.mat("Frame", (0.95, 0.95, 0.92), 0.5),
    shop=P.mat("Shop glass", (0.55, 0.7, 0.78), 0.1), awning=P.mat("Awning", (0.75, 0.2, 0.18), 0.8),
    awning2=P.mat("Awning green", (0.2, 0.5, 0.32), 0.8), trunk=P.mat("Trunk", (0.4, 0.28, 0.18), 0.9),
    leaves=P.mat("Leaves", (0.3, 0.55, 0.25), 0.9), pole=P.mat("Pole", (0.2, 0.22, 0.24), 0.5, metal=0.6),
    bench=P.mat("Bench wood", (0.55, 0.36, 0.2), 0.7), rail=P.mat("Railing", (0.15, 0.15, 0.16), 0.5, metal=0.6),
    bucket=P.mat("Bucket", (0.85, 0.6, 0.1), 0.5), red=P.mat("Light red", (0.9, 0.1, 0.08), 0.4),
    green=P.mat("Light green", (0.1, 0.8, 0.3), 0.4), dark=P.mat("Dark", (0.04, 0.04, 0.05), 0.9),
    plant=P.mat("Plant pot", (0.6, 0.32, 0.2), 0.8),
)
SET = []


def box(loc, size, m, name="Set", rot=None):
    o = P.box(loc, size, M_[m] if isinstance(m, str) else m, name)
    o.data.transform(Matrix.Translation(-Vector(loc)))
    o.location = loc
    if rot:
        o.rotation_euler = rot
    SET.append(o)
    return o


def facade(x0, y0, y1, h, m, side=1, seed=0, shop=True, awn="awning"):
    """Building block between y0..y1, front face at x0 (side=+1: building at x>x0, faces -X)."""
    import random
    r = random.Random(seed)
    depth = 9.0
    box((x0 + side * depth / 2, (y0 + y1) / 2, h / 2), (depth, y1 - y0, h), m, "Building")
    fx = x0 - side * 0.02
    y = y0 + 1.2
    while y < y1 - 1.2:
        for z in range(1, int(h / 3.2)):
            box((fx, y, z * 3.2 + 1.1), (0.06, 1.2, 1.5), "frame", "Window frame")
            box((fx - side * 0.02, y, z * 3.2 + 1.1), (0.04, 1.0, 1.3), "win", "Window")
        y += r.uniform(2.6, 3.4)
    if shop:
        yy = y0 + 1.0
        while yy < y1 - 4.0:
            w = r.uniform(3.0, 4.5)
            box((fx - side * 0.02, yy + w / 2, 1.45), (0.05, w, 2.1), "shop", "Shop window")
            box((fx - side * 0.5, yy + w / 2, 2.85), (1.0, w + 0.2, 0.08), awn if r.random() < 0.6 else "awning2",
                "Awning", rot=(0, side * math.radians(-14), 0))
            yy += w + r.uniform(1.5, 3.0)


# road, side street, sidewalks
box((-4.5, 60, -0.05), (9.0, 200, 0.1), "road", "Main road")
box((10.0, 35, -0.05), (30.0, 8.0, 0.1), "road", "Side street")
for y in range(-30, 160, 6):                           # centre dashes of the main road
    if not 31 < y < 39:
        box((-4.5, y, 0.003), (0.15, 3.0, 0.006), "line", "Dash")
for k in range(7):                                      # zebra crossing over the side street (bars along X)
    box((2.25, 31.6 + k * 1.1, 0.004), (3.4, 0.55, 0.008), "line", "Zebra")
for k in range(6):                                      # zebra over the main road at the far corner
    box((-1.2 - k * 1.3, 40.4, 0.004), (0.6, 2.6, 0.008), "line", "Zebra 2")
for y0, y1 in ((-30, 31), (39, 160)):
    box((2.25, (y0 + y1) / 2, SW / 2), (4.5, y1 - y0, SW), "walk", "Sidewalk")
    box((0.05, (y0 + y1) / 2, SW / 2 + 0.005), (0.18, y1 - y0, SW + 0.01), "curb", "Curb")
    box((-11.0, (y0 + y1) / 2, SW / 2), (4.0, y1 - y0, SW), "walk", "Far sidewalk")
facade(4.5, -30, 31, 13.0, "bld1", 1, 1)
facade(4.5, 39, 90, 16.0, "bld3", 1, 2, awn="awning2")
facade(4.5, 90, 160, 12.0, "bld2", 1, 3)
facade(-13.0, -30, 20, 14.0, "bld2", -1, 4)
facade(-13.0, 20, 70, 18.0, "bld4", -1, 5)
facade(-13.0, 70, 160, 13.0, "bld1", -1, 6)
for x0 in (14.0, 24.0):                                 # buildings along the side street (right)
    box((x0 + 4, 27.0 - 4.5, 7), (8.0, 9.0, 14.0), "bld4", "Side bld")
    box((x0 + 4, 43.0 + 4.5, 7), (8.0, 9.0, 14.0), "bld2", "Side bld")
# balcony over Rezaei (y 23.8..26.2) with the bucket
box((3.95, 25.0, 3.15), (1.1, 2.4, 0.12), "curb", "Balcony")
box((3.42, 25.0, 3.6), (0.05, 2.4, 0.8), "rail", "Balcony rail")
for s in (-1, 1):
    box((3.95, 25.0 + s * 1.17, 3.6), (1.1, 0.05, 0.8), "rail", "Balcony rail")
box((4.5, 25.0, 3.0), (0.06, 1.0, 2.2), "frame", "Balcony door")
bucket = P.cyl((3.55, 25.0, 3.21), (3.55, 25.0, 3.5), 0.15, M_["bucket"], "Bucket")
SET.append(bucket)
# bench where the woman sits (faces the road, -X)
box((4.05, 17.5, SW + 0.44), (0.5, 1.8, 0.06), "bench", "Bench seat")
box((4.32, 17.5, SW + 0.72), (0.06, 1.8, 0.45), "bench", "Bench back")
for dy in (-0.8, 0.8):
    box((4.05, 17.5 + dy, SW + 0.22), (0.45, 0.06, 0.44), "pole", "Bench leg")
# trees and lamps along the curb, a traffic light at the corner
for y in (-14, -2, 8, 45, 57, 69, 81):
    P.cyl((0.6, y, SW), (0.6, y, SW + 2.6), 0.09, M_["trunk"], "Trunk")
    SET.append(P.sphere((0.6, y, SW + 3.4), 1.25, M_["leaves"], "Leaves"))
for y in (-8, 13, 51, 75):
    P.cyl((0.35, y, SW), (0.35, y, SW + 4.8), 0.06, M_["pole"], "Lamp pole")
    box((0.0, y, SW + 4.8), (0.8, 0.12, 0.08), "pole", "Lamp arm")
P.cyl((0.4, 30.4, SW), (0.4, 30.4, SW + 3.0), 0.07, M_["pole"], "Signal pole")
box((0.4, 30.4, SW + 3.25), (0.3, 0.3, 0.75), "dark", "Signal box")
for z, m in ((3.5, "red"), (3.0, "green")):
    SET.append(P.sphere((0.24, 30.4, SW + z - 0.0), 0.08, M_[m], "Signal lamp"))
box((3.6, 8.0, SW + 0.35), (0.6, 0.6, 0.7), "plant", "Planter")
SET.append(P.sphere((3.6, 8.0, SW + 0.95), 0.45, M_["leaves"], "Planter bush"))

# light: sun + sky
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sc.collection.objects.link(sun)
sun.data.energy = 3.2
sun.rotation_euler = (math.radians(52), 0, math.radians(-125))
w = bpy.data.worlds.new("W")
sc.world = w
w.color = (0.55, 0.72, 0.92)


# ------------------------------------------------------------------ cars
def car(name, col, loc, heading_deg):
    """Simple cartoon car: root empty at road level, local +Y = forward."""
    body = P.mat(name + " paint", col, 0.35, metal=0.3)
    glass = M_["win"]
    tyre = P.mat(name + " tyre", (0.06, 0.06, 0.07), 0.9)
    root = P.empty(name, loc)
    parts = []
    parts.append(box((0, 0, 0.62), (1.8, 4.2, 0.7), body, name + " body"))
    parts.append(box((0, -0.25, 1.22), (1.6, 2.2, 0.55), body, name + " cabin"))
    parts.append(box((0, -0.25, 1.22), (1.64, 2.0, 0.42), glass, name + " glass"))
    parts.append(box((0, 0.88, 1.22), (1.5, 0.08, 0.4), glass, name + " windscreen", rot=(math.radians(-30), 0, 0)))
    for sx in (-0.82, 0.82):
        for sy in (-1.35, 1.35):
            c = P.cyl((sx - 0.1, sy, 0.33), (sx + 0.1, sy, 0.33), 0.33, tyre, name + " wheel")
            parts.append(c)
        parts.append(P.sphere((sx * 0.8, 2.08, 0.72), 0.12, M_["frame"], name + " headlight"))
        parts.append(P.sphere((sx * 0.85, -2.08, 0.74), 0.1, M_["red"], name + " taillight"))
    for p in parts:
        p.parent = root
    root.rotation_euler = (0, 0, math.radians(heading_deg))
    SET.extend(parts)
    return root, parts


def drive(root, pts, axis="y", x=None, y=None):
    """pts: [(t, s)] position along the axis, linear between keys (dense keys = any profile)."""
    for t, s in pts:
        root.location = (s, y, 0) if axis == "x" else (x, s, 0)
        root.keyframe_insert("location", frame=fr(t))


def profile(segs, t0, s0, dt=1 / 12):
    """segs: [(duration, v0, v1)] constant-acceleration pieces -> [(t, s)] keys."""
    out, t, s = [(t0, s0)], t0, s0
    for d, v0, v1 in segs:
        n = max(1, int(round(d / dt)))
        for k in range(1, n + 1):
            u = k / n
            out.append((t + d * u, s + d * u * (v0 + (v1 - v0) * u / 2)))
        s += d * (v0 + v1) / 2
        t += d
    return out


carA, _ = car("Car A", (0.78, 0.12, 0.1), (-2.2, -40, 0), 0)        # red, will stop short
carB, _ = car("Car B", (0.15, 0.32, 0.62), (-2.2, -60, 0), 0)       # blue, bumps into A
carC, _ = car("Car C", (0.92, 0.75, 0.12), (40, 33.0, 0), 90)       # yellow, speeds along the side street
crash = BEATS["crash"]
# A: 7 m/s, brakes 1.2 s to stop at y=48 just before the crash, then pushed 0.35 m by the bump
pa = profile([(crash - 0.2 - 1.2 - 26.0, 7.0, 7.0), (1.2, 7.0, 0.0)], 26.0, 0.0)
off = 42.0 - pa[-1][1]
pa = [(t, s + off) for t, s in pa] + [(crash, 42.0), (crash + 0.35, 42.35), (END, 42.35)]
drive(carA, pa, x=-2.2)
pb = profile([(crash - 0.6 - 26.0, 7.5, 7.5), (0.6, 7.5, 2.0)], 26.0, 0.0)
off = 37.8 - pb[-1][1]
pb = [(t, s + off) for t, s in pb] + [(crash + 0.2, 37.65), (crash + 0.6, 37.6), (END, 37.6)]
drive(carB, pb, x=-2.2)
for root, (t, a) in ((carB, (crash, -4)),):          # B's nose dips on the bump
    for tt, aa in ((crash - 0.05, 0), (crash + 0.1, a), (crash + 0.5, 0)):
        root.rotation_euler = (math.radians(aa), 0, 0)
        root.keyframe_insert("rotation_euler", index=0, frame=fr(tt))
# C: 14 m/s along the side street (y=33), heading -X, passes x=1.6 at car_pass
cp = BEATS["car_pass"]
drive(carC, [(cp - 4.0, 1.6 + 14 * 4.0), (cp + 3.0, 1.6 - 14 * 3.0)], axis="x", y=33.0)
for owner in (carA, carB, carC):
    for fc in (owner.animation_data.action.fcurves if hasattr(owner.animation_data.action, "fcurves") else []):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
# car doors of the drivers open (passenger side, towards us) after the crash
doors = {}
for nm, root, dy in (("A", carA, 0.35), ("B", carB, 0.35)):
    hinge = P.empty(f"Door hinge {nm}", (0.9, dy + 0.55, 0))
    hinge.parent = root
    leaf = box((0.0, 0.0, 0.0), (0.06, 1.1, 0.95), P.mat(f"Door {nm}", (0.78, 0.12, 0.1) if nm == "A" else (0.15, 0.32, 0.62), 0.35),
               f"Car {nm} door")
    leaf.parent = hinge
    leaf.location = (0.03, -0.55, 0.85)
    for t, a in ((0, 0), (BEATS["doors"], 0), (BEATS["doors"] + 0.5, -62), (END, -62)):
        hinge.rotation_euler = (0, 0, math.radians(a))
        hinge.keyframe_insert("rotation_euler", index=2, frame=fr(t))
    doors[nm] = hinge

# ------------------------------------------------------------------ cast
SPEC = {"me": ("me", None), "arian": ("arian", None), "woman": ("passerby", 3), "rezaei": ("rezaei", None),
        "driver1": ("rescuer", None), "driver2": ("passerby", 1), "walker1": ("passerby", 6), "walker2": ("passerby", 9)}
CH = {}
for k, (key, i) in SPEC.items():
    ch = cast.spawn_extra(key, i) if i is not None else cast.spawn(key)
    reg = key if i is None else f"{key}{i}"
    if i is not None:
        cast.CAST[reg] = cast.extra_def(key, i)          # so the toon look knows the extra's skin and clothes
    T.register(ch, reg, realistic=True)
    LK.before(ch, reg)
    CH[k] = ch

WALK_V = 1.73                                  # natural stance-foot speed of walking.fbx at speed=1


class Path:
    """Piecewise path [(t, (x, y, z), facing)] -> place(j) for a segment starting at frame f0."""
    def __init__(self, pts):
        self.pts = pts

    def at(self, t):
        p = self.pts
        if t <= p[0][0]:
            return Vector(p[0][1]), p[0][2]
        for (t0, a, fa), (t1, b, fb) in zip(p, p[1:]):
            if t0 <= t <= t1:
                u = (t - t0) / max(1e-6, t1 - t0)
                return Vector(a).lerp(Vector(b), u), fa + (fb - fa) * u
        return Vector(p[-1][1]), p[-1][2]

    def place(self, f0):
        return lambda j: (tuple(self.at((f0 + j - 1) / FPS)[0]), self.at((f0 + j - 1) / FPS)[1])


def walk_speed(path, t0, t1):
    a, _ = path.at(t0)
    b, _ = path.at(t1)
    v = (b - a).length / (t1 - t0)
    return max(0.55, min(1.15, v / WALK_V))


TL = {k: MO.Timeline(CH[k], FPS) for k in CH}


def act(who, clip, t0, t1, pos=None, facing=0.0, path=None, blend=12, **kw):
    """A clip from t0 to t1. Clips shorter than the span are chained (no loop seams): each new piece starts
    from a different point of the clip and cross-fades over 20 frames."""
    c = CLIPS[clip]
    sp = kw.get("speed", 1.0)
    src0 = kw.pop("src_from", 0.0)
    walking = kw.get("in_place") and kw.get("loop")
    avail = (c.seconds - src0) / sp
    pieces = [(t0, t1, src0)]
    if not walking and t1 - t0 > avail - 0.3:
        kw.pop("loop", None)
        piece = max(1.5, min(7.0, (c.seconds - 0.6) / sp))
        pieces, t, k = [], t0, 0
        while t < t1 - 0.05:
            s0 = src0 if k == 0 else (0.3 + 0.37 * k) % max(0.31, c.seconds - piece * sp - 0.1)
            pieces.append((t, min(t1, t + piece), s0))
            t += piece - 20 / FPS
            k += 1
    for k, (a, b, s0) in enumerate(pieces):
        f0, f1 = fr(a), fr(b) + (20 if k < len(pieces) - 1 else 0)
        kk = dict(kw)
        if path is not None:
            kk["place"] = path.place(f0)
        else:
            kk["offset"] = pos
            kk["facing"] = facing
        bl = (blend if k == 0 else 20) if TL[who].segs else 0
        TL[who].add(c, f0, f1 - f0, blend=bl, match=0.5 if bl else 0, src_from=s0, **kk)


# --- me (the camera) and Arian walk together; Arian on the road side (left)
ME = Path([(0, (2.7, 0, SW), 0), (9.6, (2.7, 12.0, SW), 0), (11.0, (2.7, 13.0, SW), 0), (17.0, (2.7, 13.0, SW), 0),
           (22.0, (2.7, 21.3, SW), 0), (31.0, (2.7, 21.3, SW), 0), (36.0, (2.6, 29.6, SW), 10),
           (58.6, (2.6, 29.6, SW), 10), (59.4, (2.3, 30.1, SW), 25), (END, (2.3, 30.1, SW), 25)])
AR = Path([(0, (1.6, 0.2, SW), 0), (9.6, (1.6, 12.2, SW), 0), (11.0, (1.6, 13.3, SW), 0), (12.0, (1.6, 13.3, SW), -20),
           (17.0, (1.6, 13.3, SW), -20), (17.5, (1.6, 13.6, SW), 0), (22.0, (1.6, 21.6, SW), 0),
           (22.6, (1.6, 21.6, SW), -15), (31.0, (1.6, 21.6, SW), -15), (31.4, (1.6, 22.0, SW), 0),
           (36.0, (1.5, 29.8, SW), 20), (50.4, (1.5, 29.8, SW), 20), (51.0, (1.5, 29.8, SW), -95),
           (57.3, (1.5, 29.8, SW), -95), (57.9, (1.5, 30.2, SW), 10), (58.6, (1.55, 30.9, 0.06), 15),
           (59.4, (1.6, 31.7, 0.0), 15), (60.0, (1.75, 30.5, SW), 15), (61.6, (1.75, 30.5, SW), 15),
           (62.0, (1.68, 30.35, SW), 120), (62.8, (1.32, 29.78, SW), 150), (63.4, (1.3, 29.75, SW), 297),
           (END, (1.3, 29.75, SW), 297)])
act("me", "walking", 0.0, 10.4, path=ME, in_place=True, loop=True, speed=walk_speed(ME, 0, 9.6))
act("me", "breathing_idle", 10.4, 17.0, path=ME, blend=16)
act("me", "walking", 17.0, 22.4, path=ME, in_place=True, loop=True, speed=walk_speed(ME, 17, 22), blend=12)
act("me", "breathing_idle", 22.4, 31.0, path=ME, blend=16)
act("me", "walking", 31.0, 36.4, path=ME, in_place=True, loop=True, speed=walk_speed(ME, 31, 36), blend=12)
act("me", "breathing_idle", 36.4, 58.6, path=ME, blend=16)
act("me", "hands_forward_gesture", 58.6, 61.0, path=ME, blend=6, speed=1.3)
act("me", "breathing_idle", 61.0, BEATS["ring2"] + 0.2, path=ME, blend=16, src_from=2.0)
act("me", "breathing_idle", BEATS["ring2"] + 0.2, END, path=ME, blend=12, src_from=5.0)

act("arian", "walking", 0.0, 2.0, path=AR, in_place=True, loop=True, speed=walk_speed(AR, 0, 9.6))
act("arian", "walking", 2.0, 10.4, path=AR, in_place=True, loop=True, speed=walk_speed(AR, 0, 9.6), src_from=0.5, blend=4)
act("arian", "dismissing_gesture", 10.4, 12.6, path=AR, blend=14, speed=0.5)
act("arian", "breathing_idle", 12.6, 14.4, path=AR, blend=14)
act("arian", "shaking_head_no", 14.4, 17.2, path=AR, blend=12)
act("arian", "walking", 17.2, 22.6, path=AR, in_place=True, loop=True, speed=walk_speed(AR, 17.5, 22), blend=12)
act("arian", "breathing_idle", 22.6, BEATS["water"] + 0.1, path=AR, blend=16)
act("arian", "nervously_look_around", BEATS["water"] + 0.1, 31.2, path=AR, blend=12)
act("arian", "walking", 31.2, 36.4, path=AR, in_place=True, loop=True, speed=walk_speed(AR, 31.4, 36), blend=14)
act("arian", "breathing_idle", 36.4, 50.4, path=AR, blend=16, speed=0.7)
act("arian", "hands_forward_gesture", 50.4, 53.0, path=AR, blend=14)
act("arian", "thinking", 53.0, 57.3, path=AR, blend=32, src_from=0.3, speed=0.85)
act("arian", "walking", 57.3, 59.4, path=AR, in_place=True, loop=True, speed=0.75, blend=10)
act("arian", "terrified", 59.4, 61.6, path=AR, blend=6, src_from=0.0)
act("arian", "walking", 61.6, 63.0, path=AR, in_place=True, loop=True, speed=0.6, blend=10)
act("arian", "breathing_idle", 63.0, END, path=AR, blend=14, speed=0.58)

# --- the woman on the bench: sits, phone rings, stands and paces while talking
WPOS = (4.0, 17.5, SW + 0.02)
act("woman", "sitting_idle", 0.0, BEATS["answer1"], pos=(3.82, 17.5, SW), facing=90)
act("woman", "talking_phone_pacing", BEATS["answer1"], END, pos=(3.4, 17.8, SW), facing=90, blend=24,
    src_from=2.0)
# --- Rezaei under the balcony
RZ = (3.55, 25.0, SW)
act("rezaei", "breathing_idle", 0.0, 25.0, pos=RZ, facing=95)
act("rezaei", "dismissing_gesture", 25.0, 27.8, pos=RZ, facing=160, blend=20, speed=0.5)
act("rezaei", "breathing_idle", 27.8, BEATS["water"] + 0.4, pos=RZ, facing=125, blend=28)
act("rezaei", "nervously_look_around", BEATS["water"] + 0.4, 34.0, pos=RZ, facing=125, blend=10, src_from=1.0)
act("rezaei", "breathing_idle", 34.0, END, pos=RZ, facing=125, blend=16, speed=0.6)
# --- the drivers: out of their cars after the bump, shouting at each other on the kerb side
D1 = Path([(0, (-0.55, 42.6, 0), 180), (BEATS["doors"] + 0.4, (-0.55, 42.6, 0), 180), (BEATS["doors"] + 1.6, (-0.55, 40.7, 0), 180),
           (END, (-0.55, 40.7, 0), 180)])
D2 = Path([(0, (-0.55, 37.0, 0), 0), (BEATS["doors"] + 0.4, (-0.55, 37.0, 0), 0), (BEATS["doors"] + 1.6, (-0.55, 38.9, 0), 0),
           (END, (-0.55, 38.9, 0), 0)])
for who, pth in (("driver1", D1), ("driver2", D2)):
    act(who, "breathing_idle", 0.0, BEATS["doors"] + 0.4, path=pth)
    act(who, "walking", BEATS["doors"] + 0.4, BEATS["doors"] + 1.7, path=pth, in_place=True, loop=True, speed=0.9, blend=8)
    act(who, "hands_forward_gesture" if who == "driver1" else "dismissing_gesture", BEATS["doors"] + 1.7, 50.5, path=pth,
        blend=10, speed=0.5)
    act(who, "breathing_idle", 50.5, END, path=pth, blend=26, speed=0.33)
# --- two passers-by on the far sidewalk
W1 = Path([(0, (-11.2, 60, SW), 180), (END, (-11.2, 60 - 1.25 * END, SW), 180)])
W2 = Path([(0, (-10.6, -10, SW), 0), (END, (-10.6, -10 + 1.2 * END, SW), 0)])
act("walker1", "walking", 0.0, END, path=W1, in_place=True, loop=True, speed=1.25 / WALK_V)
act("walker2", "walking", 0.0, END, path=W2, in_place=True, loop=True, speed=1.2 / WALK_V)

for k, tl in TL.items():
    tl.build()
STAND = {"arian": [(11.1, 16.6), (23.35, 28.8), (38.0, 50.2), (51.6, 56.6), (63.8, END)], "woman": [(0, BEATS["answer1"] - 0.2)], "rezaei": [(0, END)],
         "driver1": [(BEATS["doors"] + 2.3, END)],
         "driver2": [(BEATS["doors"] + 2.3, END)]}
LOCKS = {}
for k, spans in STAND.items():
    for a, b in spans:
        fa, fb = fr(a), min(N, fr(b))
        MO.foot_lock(CH[k], fa, fb, free=[(x, y) for x, y in TL[k].transitions if fa <= x and y <= fb])
        rg = CH[k].rig
        LOCKS.setdefault(k, []).append(dict(
            fa=fa, fb=fb, ra=0 if fa <= 1 else 16, rb=0 if fb >= N else 16,
            tg={}, pole={}, angle={}))
        # keep only its targets: the next window must be sampled from the pure capture (even a muted IK
        # constraint still disturbs the legacy solver), so the constraints themselves go away now
        for s_ in "lr":
            ikc = rg.pose.bones[f"calf_{s_}"].constraints[-1]
            LOCKS[k][-1]["tg"][s_], LOCKS[k][-1]["pole"][s_] = ikc.target, ikc.pole_target
            LOCKS[k][-1]["angle"][s_] = ikc.pole_angle
            rg.pose.bones[f"calf_{s_}"].constraints.remove(ikc)
            rg.pose.bones[f"foot_{s_}"].constraints.remove(rg.pose.bones[f"foot_{s_}"].constraints[-1])

# Several IK constraints on one bone are solved together (even muted ones still disturb the legacy solver), so
# every character gets ONE IK + rotation per foot: its targets follow the window that is active, and its influence
# eases in and out (16 frames) at the window edges.
def lock_weight(wn, f):
    if not (wn["fa"] <= f <= wn["fb"]):
        return 0.0
    u = 1.0
    if wn["ra"]:
        u = min(u, (f - wn["fa"]) / wn["ra"])
    if wn["rb"]:
        u = min(u, (wn["fb"] - f) / wn["rb"])
    return MO.smooth(u)


REC = {(k, s_): {"loc": [], "rot": [], "pole": []} for k in LOCKS for s_ in "lr"}
for f in range(1, N + 1):
    sc.frame_set(f)
    for k, wins in LOCKS.items():
        wn = next((wn for wn in wins if wn["fa"] <= f <= wn["fb"]), None)
        if wn is None:
            continue
        for s_ in "lr":
            tg, pl = wn["tg"][s_], wn["pole"][s_]
            mw = tg.matrix_world
            REC[(k, s_)]["loc"].append((f, mw.translation.copy()))
            REC[(k, s_)]["rot"].append((f, mw.to_quaternion()))
            REC[(k, s_)]["pole"].append((f, pl.matrix_world.translation.copy()))
for k, wins in LOCKS.items():
    rg = CH[k].rig
    for s_ in "lr":
        R_ = REC[(k, s_)]
        e_ = P.empty(f"{rg.name}_lock_foot_{s_}")
        e_.rotation_mode = "QUATERNION"
        pe_ = P.empty(f"{rg.name}_lock_knee_{s_}")
        for ob, chans in ((e_, (("location", 3, [(f, v) for f, v in R_["loc"]]),
                                ("rotation_quaternion", 4, [(f, q) for f, q in R_["rot"]]))),
                          (pe_, (("location", 3, R_["pole"]),))):
            ob.animation_data_create()
            act_ = bpy.data.actions.new(ob.name + "Action")
            ob.animation_data.action = act_
            for path_, nc, pts in chans:
                for c in range(nc):
                    MO._fc(ob, act_, path_, c, [(f, v[c]) for f, v in pts])
        ik = rg.pose.bones[f"calf_{s_}"].constraints.new("IK")
        ik.target, ik.chain_count, ik.use_tail, ik.use_rotation = e_, 2, True, False
        ik.pole_target, ik.pole_angle = pe_, wins[0]["angle"][s_]
        cr = rg.pose.bones[f"foot_{s_}"].constraints.new("COPY_ROTATION")
        cr.target = e_
        keys = sorted({f for wn in wins for f in (wn["fa"] - 1, wn["fa"], wn["fa"] + wn["ra"], wn["fb"] - wn["rb"], wn["fb"],
                                                 wn["fb"] + 1) if 1 <= f <= N} |
                      {f for wn in wins for f in range(wn["fa"], wn["fa"] + wn["ra"])} |
                      {f for wn in wins for f in range(wn["fb"] - wn["rb"], wn["fb"] + 1)})
        for c_ in (ik, cr):
            for f in keys:
                c_.influence = max(lock_weight(wn, f) for wn in wins)
                c_.keyframe_insert("influence", frame=f)

# who is visible when
PRESENT = {"me": [(0, END)], "arian": [(0, END)], "woman": [(0, 40)], "rezaei": [(0, 50)],
           "driver1": [(BEATS["doors"] + 0.3, END)], "driver2": [(BEATS["doors"] + 0.3, END)],
           "walker1": [(0, END)], "walker2": [(0, END)]}


def present(who, t):
    return any(a <= t < b for a, b in PRESENT[who])


# ------------------------------------------------------------------ faces, heads
WORRY = {"me": [(0, 0.3)], "arian": [(0, 0.0), (21.5, 0.5), (29.0, 1.6), (33, 0.9), (40, 1.6), (50, 2.0), (60, 2.0), (63, 1.4)],
         "woman": [(0, 0.0)], "rezaei": [(0, 0.0), (BEATS["water"] + 0.4, 1.8), (35, 1.0)],
         "driver1": [(0, 1.5)], "driver2": [(0, 1.5)], "walker1": [(0, 0.0)], "walker2": [(0, 0.0)]}
SMILE = {"arian": [(0, 0.6), (8.0, 1.0), (10.4, 0.4), (14.4, 0.7), (17, 0.4), (21.5, 0.0)],
         "rezaei": [(0, 0.2), (25.0, 1.0), (27.6, 0.6), (BEATS["water"] + 0.4, 0.0)], "woman": [(BEATS["answer1"], 0.6)]}


def curve(pts, t):
    v = pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:] + [(999, pts[-1][1])]):
        if a <= t < b:
            v = va + (vb - va) * ease((t - a) / 0.8)
    return v


sc.frame_set(1)
LOOKE = {}
for who, ch in CH.items():
    if who == "me":
        continue
    e_ = P.empty(f"Look {who}")
    LOOKE[who] = e_
    for bn, inf in (("head", 0.7), ("neck_01", 0.3)):
        c_ = ch.rig.pose.bones[bn].constraints.new("DAMPED_TRACK")
        c_.target, c_.track_axis, c_.influence = e_, "TRACK_Z", inf
        if who == "arian":      # while he cowers the clip owns his head: a look target would twist his neck
            for t_, k_ in ((0, 1), (59.3, 1), (59.7, 0), (61.5, 0), (62.3, 1)):
                c_.influence = inf * k_
                c_.keyframe_insert("influence", frame=max(1, fr(t_)))
HEAD = {}
for f in range(1, N + 1):
    sc.frame_set(f)
    HEAD[f] = {w_: (c.rig.matrix_world @ c.rig.pose.bones["head"].head).copy() for w_, c in CH.items()}
# my own head would fill the POV lens: collapse it (face, hair, eyes, teeth) into the neck joint
_ls = CH["me"].rig.pose.bones["head"].constraints.new("LIMIT_SCALE")
_ls.use_max_x = _ls.use_max_y = _ls.use_max_z = True
_ls.max_x = _ls.max_y = _ls.max_z = 0.001
_ls.owner_space = "LOCAL"


def head(who, t):
    return HEAD[max(1, min(N, fr(t)))][who]


PREV_T = {}
for f in range(1, N + 1):
    t = (f - 1) / FPS
    for who, e_ in LOOKE.items():
        h = HEAD[f][who]
        fz = CH[who].rig.rotation_euler.z
        tgt = None
        if who == "arian":
            if 57.3 <= t < 59.4:
                tgt = h + Vector((0.2, 3.0, -0.3))                  # looks ahead, not at the road
            elif 59.6 <= t < 61.0:
                tgt = Vector((1.6 - 14 * (t - BEATS["car_pass"]), 33.0, 1.0))   # the car that just missed him
            elif 36.4 <= t < 50.4 and not speaking("me", t):
                tgt = Vector((-1.6, 40.0, 1.3))                     # the cars
            else:
                tgt = HEAD[f]["me"]
        elif who == "woman":
            tgt = h + Vector((-2.0, -0.6 if t > 20 else 0.4, -0.1))
        elif who == "rezaei":
            tgt = HEAD[f]["me"] if 22.0 <= t < BEATS["water"] else h + Vector((-2, 0, -0.2))
        elif who in ("driver1", "driver2"):
            tgt = HEAD[f]["driver2" if who == "driver1" else "driver1"]
        if tgt is None:
            tgt = h + Vector((-math.sin(fz - math.pi) * 2, math.cos(fz - math.pi) * 2, 0))
        # heads turn, they don't snap: ease the look target towards its new point (about a third of a second)
        # ease the look DIRECTION (a target moved in a straight line can pass through the head and flip it)
        d_ = (tgt - h).normalized()
        if who in PREV_T:
            d_ = PREV_T[who].lerp(d_, 0.14).normalized()
        PREV_T[who] = d_.copy()
        tgt = h + d_ * 2.0
        e_.location = tgt
        e_.keyframe_insert("location", frame=f)
for who, ch in CH.items():
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        st = dict(t=t, seed=ch.seed, worry=curve(WORRY[who], t), talking=speaking(who, t), zombie=0.0)
        if who in SMILE:
            st["smile"] = curve(SMILE[who], t)
        sk = ch.body.data.shape_keys
        for k, v in anim.face(st).items():
            if k in ch.keys:
                ch._put(sk, f'key_blocks["{k}"].value', 0, f, max(0.0, min(1.0, v)))
        if f == 1 or present(who, t) != present(who, t - 1 / FPS):
            ch.hide(f, not present(who, t))
    ch.flush()

# ------------------------------------------------------------------ props: phones, the water
M_["phone"] = P.mat("Phone body", (0.08, 0.08, 0.1), 0.3)


def in_hand(name, who, t_ref, size, local=(0, 0.09, -0.02), hand="hand_r"):
    rig = CH[who].rig
    sc.frame_set(fr(t_ref))
    hm = rig.matrix_world @ rig.pose.bones[hand].matrix
    o = box(tuple(hm.translation + hm.to_3x3() @ Vector(local)), size, M_["phone"], name)
    o.rotation_euler = hm.to_euler()
    c = o.constraints.new("CHILD_OF")
    c.target, c.subtarget = rig, hand
    c.inverse_matrix = hm.inverted()
    return o


def show(o, spans):
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=1)
    for a, b in spans:
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=fr(a))
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=fr(b))


woman_phone = in_hand("Woman phone", "woman", BEATS["answer1"] + 1.5, (0.075, 0.15, 0.012))
show(woman_phone, [(BEATS["answer1"], END)])
lap_phone = box((3.78, 17.25, SW + 0.5), (0.08, 0.15, 0.012), M_["phone"], "Lap phone")
show(lap_phone, [(0, BEATS["answer1"])])
# my phone: its screen shows the unknown caller
scr_img = os.path.join(HERE, "textures", "unknown_call.png")
my_phone = in_hand("My phone", "me", BEATS["ring2"] + 2.0, (0.075, 0.155, 0.012), local=(0.0, 0.1, 0.03))
show(my_phone, [(BEATS["ring2"] + 0.1, END)])
if os.path.exists(scr_img):
    sm = bpy.data.materials.new("Phone screen")
    sm.use_nodes = True
    nt = sm.node_tree
    nt.nodes.clear()
    o_ = nt.nodes.new("ShaderNodeOutputMaterial")
    e_ = nt.nodes.new("ShaderNodeEmission")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(scr_img)
    nt.links.new(tx.outputs[0], e_.inputs[0])
    e_.inputs["Strength"].default_value = 1.4
    nt.links.new(e_.outputs[0], o_.inputs[0])
    scr = P.plane((0, 0, 0), (0.068, 0.145), sm, name="My phone screen")
    scr.parent = my_phone
    scr.location = (0, 0, 0.0065)
    SET.append(scr)
# bucket tips at water-0.4, a column of water drops onto Rezaei and splashes
wt = BEATS["water"]
for tt, a in ((0, 0), (wt - 0.45, 0), (wt - 0.15, 115), (END, 115)):
    bucket.rotation_euler = (math.radians(a), 0, 0) if False else (0, math.radians(-a), 0)
    bucket.keyframe_insert("rotation_euler", index=1, frame=fr(tt))
wm = P.mat("Water", (0.55, 0.78, 0.95), 0.05)
water = P.sphere((3.5, 25.0, 3.1), 0.25, wm, "Water")
SET.append(water)
for tt, z, s in ((wt - 0.3, 3.15, (0.5, 0.5, 0.6)), (wt - 0.05, 2.5, (0.8, 0.8, 1.9)), (wt + 0.1, 1.8, (1.2, 1.2, 1.6)),
                 (wt + 0.3, 1.0, (1.5, 1.5, 1.0)), (wt + 0.5, 0.3, (2.2, 2.2, 0.15))):
    water.location = (3.5, 25.0, z)
    water.scale = s
    water.keyframe_insert("location", frame=fr(tt))
    water.keyframe_insert("scale", frame=fr(tt))
show(water, [(wt - 0.3, wt + 0.65)])
puddle = P.plane((3.45, 25.0, SW + 0.004), (1.6, 1.3), wm, name="Puddle")
SET.append(puddle)
show(puddle, [(wt + 0.45, END)])

# ------------------------------------------------------------------ POV camera on my head
# gaze: smoothed yaw/pitch towards what «من» is looking at; position = my head (with the walk's bob)
def gaze(t):
    if t < 2.0:
        return Vector((2.5, 14.0, 1.2))
    if speaking("arian", t) or 4.6 <= t < 8.0:
        return head("arian", t) + Vector((0, 0, -0.05))
    if 9.8 <= t < 17.5:
        return Vector((3.7, 17.5, 0.9 if t < 15 else 1.4))                 # the woman on the bench
    if 17.5 <= t < 22.0:
        return Vector((2.6, 26.0, 1.4))
    if 22.0 <= t < 27.6:
        return head("rezaei", t)
    if 27.6 <= t < wt + 0.1:
        return Vector((3.6, 25.0, 3.3))                                    # the bucket up on the balcony
    if wt + 0.1 <= t < 31.0:
        return head("rezaei", t) + Vector((0, 0, -0.3))
    if 31.0 <= t < 36.0:
        return Vector((1.5, 40.0, 1.3))
    if 36.0 <= t < 50.4:
        if BEATS["doors"] + 0.3 <= t:
            return (head("driver1", t) + head("driver2", t)) / 2
        ya, yb = interp(pa, t), interp(pb, t)
        me_y = HEAD[fr(t)]["me"].y
        tgt = max(me_y + 6.0, min(39.5, (ya + yb) / 2))                     # the two cars, once ahead of us
        return Vector((-1.9, tgt, 0.9))
    if 57.3 <= t < 59.4:
        return head("arian", t) + Vector((0, 0.6, -0.3))
    if 59.4 <= t < 60.8:
        return Vector((1.6 - 14 * (t - BEATS["car_pass"]) * 0.6, 33.0, 0.9))
    if t >= BEATS["ring2"] + 0.4:
        return head("arian", t) + Vector((0, 0, -0.45))
    return head("arian", t)


def interp(pts, t):
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, s0), (t1, s1) in zip(pts, pts[1:]):
        if t0 <= t <= t1:
            return s0 + (s1 - s0) * ((t - t0) / max(1e-6, t1 - t0))
    return pts[-1][1]


def HAND(t):
    rig = CH["me"].rig
    sc.frame_set(fr(t))
    return (rig.matrix_world @ rig.pose.bones["hand_r"].head).copy()


cam = bpy.data.objects.new("POV", bpy.data.cameras.new("POV"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 24
cam.data.clip_start = 0.06
yaw = pitch = None
prev_h = None
for f in range(1, N + 1):
    t = (f - 1) / FPS
    h = HEAD[f]["me"]
    h = h if prev_h is None else prev_h.lerp(h, 0.45)                # damp mocap jitter of the head
    prev_h = h.copy()
    g = gaze(t) - h
    ty = math.atan2(-g.x, g.y)
    tp = math.atan2(g.z, Vector((g.x, g.y)).length)
    if yaw is None:
        yaw, pitch = ty, tp
    k = 0.16 if not (57.4 <= t < 61) else 0.32                       # quicker head turns in the panic
    dyaw = (ty - yaw + math.pi) % (2 * math.pi) - math.pi
    yaw += dyaw * k
    pitch += (tp - pitch) * k
    fwd = Vector((-math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
    cam.location = h + Vector((0, 0, 0.04)) + Vector((fwd.x, fwd.y, 0)).normalized() * 0.1
    cam.rotation_euler = (math.pi / 2 + pitch, 0, yaw)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)

# my phone comes up from below the frame into my view (classic POV hold): it rides on a grip under the camera,
# and my right forearm reaches it by IK, so the hand really holds it
r2 = BEATS["ring2"]
grip = P.empty("Phone grip")
grip.parent = cam
for t_, loc_ in ((r2 + 0.1, (0.07, -0.40, -0.32)), (r2 + 0.75, (0.03, -0.095, -0.30)), (r2 + 2.5, (0.028, -0.09, -0.295)),
                 (END, (0.03, -0.10, -0.30))):
    grip.location = loc_
    grip.keyframe_insert("location", frame=fr(t_))
my_phone.constraints.clear()
my_phone.parent = grip
my_phone.matrix_parent_inverse.identity()
my_phone.location = (0, 0, 0)
my_phone.rotation_euler = (math.radians(14), 0, math.radians(-4))
wrist = P.empty("My wrist target")
wrist.parent = grip
wrist.location = (0.035, -0.095, -0.02)
elbow = P.empty("My elbow pole")
elbow.parent = cam
elbow.location = (0.45, -0.35, 0.05)
ik_ = CH["me"].rig.pose.bones["lowerarm_r"].constraints.new("IK")
ik_.target, ik_.chain_count, ik_.use_tail = wrist, 2, True
ik_.pole_target = elbow
ik_.pole_angle = math.radians(-90)
for t_, v_ in ((0, 0.0), (r2 - 0.05, 0.0), (r2 + 0.6, 1.0), (END, 1.0)):
    ik_.influence = v_
    ik_.keyframe_insert("influence", frame=max(1, fr(t_)))

# ------------------------------------------------------------------ look
sc.frame_set(1)
T.toonify(sc, samples=int(os.environ.get("SAMPLES", "8")))
LK.after()
sc.world = w
w.use_nodes = True                     # Blender 5 always renders the world's node tree
_bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
_bg.inputs["Color"].default_value = (0.55, 0.72, 0.92, 1)
_bg.inputs["Strength"].default_value = 1.0
for attr, v in (("use_raytracing", False), ("shadow_ray_count", 1), ("shadow_step_count", 2)):
    if hasattr(sc.eevee, attr):
        setattr(sc.eevee, attr, v)
sc.render.dither_intensity = 0.0
inked = [o for o in bpy.data.objects if o.type == "MESH" and not any(
    k in o.name.lower() for k in ("high-poly", "lash", "brow", "teeth", "tongue", "dash", "zebra", "screen", "water",
                                  "puddle", "glass", "window", "road", "sidewalk", "street", "line", "lamp"))]
T.ink(inked, 0.005)
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.film_transparent = False

args = sys.argv
if "--check" in args:
    rep = []
    for k, spans in STAND.items():
        r_ = []
        for a, b in spans:
            r_ += MO.check(CH[k], fr(a), min(N, fr(b)))
        rep.append(f"== {k}: {len(r_)} findings")
        rep += [str(x) for x in r_[:40]]
    open(os.path.join(HERE, "motion_report.txt"), "w").write("\n".join(rep) + "\n")
    print("\n".join(rep[:60]))
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "five_sec.blend"))
if "--preview" in args:            # every `step`-th frame at quarter size, for the frame-by-frame review
    i = args.index("--preview")
    a, b, st = int(args[i + 1]), int(args[i + 2]), int(args[i + 3])
    sc.render.resolution_percentage = 50
    os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
    for f in range(a, b + 1, st):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "preview", f"p_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
