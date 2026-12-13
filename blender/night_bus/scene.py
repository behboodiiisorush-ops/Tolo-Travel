"""«قانون‌ها — اتوبوس شب» — 10 s first-person clip in a VIP night coach (2+1 black leather seats with magenta piping,
seat-back screens, burgundy tied curtains, overhead bins — after the user's photo). The user's sheet characters
(people.py), soft stylized 3D look. Everybody stays seated; necks turn (Locked-Track on neck + head);
the POV camera snaps to a new target and holds.

    QUICK=1 ../cast/bpy.sh scene.py --still 12,45,100,170,225   (QUICK: no passengers, fast camera tests)
    ../cast/bpy.sh scene.py --save                               -> night_bus.blend (render.py renders from it)
Beats (seconds):
  0.0-1.0  the coach rolls through the night; I look down the aisle
  1.0-1.4  hard brake (I'm thrown forward a little)
  1.4-2.8  snap right: Arian turns his head to me, "why did it stop?"
  2.9-5.1  snap front: red / blue lights in the windscreen, heads turn, a megaphone outside
  5.2-8.4  snap down: my phone, an unknown number, rule 8
  8.4-10   snap right: Arian looks at my phone, "the same number again?"
"""
import bpy, sys, os, math, random
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, os.path.join(HERE, "..", "studio"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import mocap              # noqa: E402
import props as P         # noqa: E402
import toon_look as T     # noqa: E402
import stylized_look as S  # noqa: E402
import anim               # noqa: E402
import people             # noqa: E402
from captions import END, speaking  # noqa: E402

QUICK = os.environ.get("QUICK") == "1"
FPS = 24
N = int(END * FPS)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
MOC = os.path.join(HERE, "..", "mocap")
R = random.Random(8)


def fr(t):
    return int(round(t * FPS)) + 1


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def fcurves_of(owner):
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


CLIP = {}


def clip(name):
    if name not in CLIP:
        CLIP[name] = mocap.load(os.path.join(MOC, name + ".fbx"))
    return CLIP[name]


# ------------------------------------------------------------------ the coach (front at y=0, aisle along +Y)
BW, BH, BL = 2.5, 2.2, 13.5
M_ = dict(
    carpet=P.mat("Carpet", (0.16, 0.19, 0.22), 0.9), wood=P.mat("Wood floor", (0.4, 0.24, 0.14), 0.5),
    wall=P.mat("Side wall", (0.78, 0.74, 0.68), 0.7), ceil=P.mat("Ceiling", (0.8, 0.68, 0.6), 0.8),
    bin=P.mat("Overhead bin", (0.82, 0.78, 0.72), 0.5), rail=P.mat("Bin rail", (0.6, 0.6, 0.62), 0.3, metal=0.6),
    leather=P.mat("Leather", (0.05, 0.05, 0.06), 0.45), pipe=P.mat("Piping", (0.5, 0.05, 0.22), 0.5),
    plastic=P.mat("Seat shell", (0.1, 0.1, 0.11), 0.5), curtain=P.mat("Curtain", (0.5, 0.06, 0.16), 0.9),
    tie=P.mat("Curtain tie", (0.75, 0.7, 0.6), 0.6), hatch=P.mat("Hatch", (0.25, 0.26, 0.28), 0.4),
    road=P.mat("Road", (0.06, 0.06, 0.08), 0.9), hills=P.mat("Hills", (0.06, 0.07, 0.14), 0.9),
    hills2=P.mat("Far hills", (0.1, 0.11, 0.22), 0.9), grass=P.mat("Verge", (0.05, 0.09, 0.07), 0.9),
    car=P.mat("Car", (0.85, 0.86, 0.9), 0.4), carw=P.mat("Car window", (0.05, 0.05, 0.08), 0.2),
    dash=P.mat("Dashboard", (0.1, 0.1, 0.12), 0.6),
)
SCREEN = P.emit("Seat screen", (0.25, 0.4, 0.6), 0.9)


def box(loc, size, m, name="Set", bevel=0.0):
    return P.box(loc, size, M_[m] if isinstance(m, str) else m, name, bevel=bevel)


AISLE_X = -0.28
box((0, BL / 2, -0.05), (BW, BL, 0.1), "wood", "Bus floor")
box((AISLE_X, BL / 2, 0.003), (0.62, BL, 0.01), "carpet", "Aisle carpet")
box((0, BL / 2, BH + 0.05), (BW, BL, 0.1), "ceil", "Bus ceiling")
box((0, 3.0, BH - 0.02), (0.7, 0.9, 0.05), "hatch", "Roof hatch", bevel=0.02)
for s in (-1, 1):
    x = s * (BW / 2 + 0.04)
    box((x, BL / 2, 0.42), (0.08, BL, 0.84), "wall", "Side wall low")
    box((x, BL / 2, 1.98), (0.08, BL, 0.44), "wall", "Side wall high")
    for k in range(8):
        y = 0.7 + k * 1.7
        box((x, y, 1.3), (0.09, 0.16, 0.92), "wall", "Window pillar")
        # burgundy curtain, tied in the middle
        box((s * (BW / 2 - 0.03), y, 1.62), (0.05, 0.34, 0.3), "curtain", "Curtain top", bevel=0.02)
        box((s * (BW / 2 - 0.03), y, 1.32), (0.05, 0.14, 0.34), "curtain", "Curtain waist", bevel=0.02)
        box((s * (BW / 2 - 0.03), y, 1.0), (0.05, 0.3, 0.34), "curtain", "Curtain skirt", bevel=0.02)
        box((s * (BW / 2 - 0.035), y, 1.3), (0.06, 0.16, 0.04), "tie", "Curtain tie")
    # overhead bins with a rail and supports
    box((s * (BW / 2 - 0.3), BL / 2, 1.9), (0.6, BL, 0.2), "bin", "Overhead bin", bevel=0.05)
    P.cyl((s * (BW / 2 - 0.6), 0.3, 1.8), (s * (BW / 2 - 0.6), BL - 0.3, 1.8), 0.02, M_["rail"], "Bin rail")
    for k in range(7):
        y = 1.2 + k * 1.8
        P.cyl((s * (BW / 2 - 0.6), y, 1.8), (s * (BW / 2 - 0.45), y, 2.15), 0.03, M_["bin"], "Bin support")
LIGHT = P.emit("Ceiling light", (0.6, 0.7, 1.0), 2.0)
for s in (-1, 1):
    box((s * 0.55, BL / 2, BH - 0.005), (0.06, BL - 1.0, 0.012), LIGHT, "Ceiling light strip")
box((0, BL + 0.04, BH / 2), (BW, 0.08, BH), "wall", "Bus back")
box((0, -0.15, 0.55), (BW, 0.5, 0.25), "dash", "Dashboard")
for s in (-1, 1):
    box((s * (BW / 2 - 0.06), 0.0, 1.35), (0.12, 0.12, 1.9), "wall", "A pillar")
box((0, 0.0, 2.1), (BW, 0.12, 0.2), "wall", "Windscreen top")
box((AISLE_X + 0.2, 0.5, 1.92), (0.42, 0.06, 0.26), "plastic", "Front screen box", bevel=0.02)

SEAT_TOP = 1.12


def seat(x, y):
    """VIP seat: black leather, magenta piping, a screen in the back shell (faces +Y, towards the row behind)."""
    box((x, y, 0.36), (0.5, 0.5, 0.16), "leather", "Seat cushion", bevel=0.04)
    box((x, y + 0.27, 0.74), (0.5, 0.12, 0.76), "leather", "Seat back", bevel=0.05)
    box((x, y + 0.205, SEAT_TOP - 0.03), (0.42, 0.012, 0.012), "pipe", "Seat piping")
    box((x, y + 0.335, 0.72), (0.5, 0.03, 0.72), "plastic", "Seat shell", bevel=0.02)
    box((x, y + 0.355, 0.86), (0.3, 0.012, 0.19), SCREEN, "Seat screen")
    for s in (-1, 1):
        box((x + s * 0.27, y - 0.02, 0.55), (0.05, 0.4, 0.06), "plastic", "Arm rest", bevel=0.02)
        box((x + s * 0.252, y + 0.27, 0.8), (0.012, 0.125, 0.6), "pipe", "Seat side piping")
    box((x, y, 0.14), (0.3, 0.3, 0.28), "plastic", "Seat base")


ROWS = [1.5 + i * 1.1 for i in range(10)]
LEFT_X, R1_X, R2_X = -0.92, 0.36, 0.92          # one seat left of the aisle, two on the right
for y in ROWS:
    for x in (LEFT_X, R1_X, R2_X):
        seat(x, y)
# outside: road, verges, two layers of hills, a police car stopped ahead
OUT = []
OUT.append(box((0, -30, -0.6), (8, 80, 0.1), "road", "Road"))
for s in (-1, 1):
    OUT.append(box((s * 30, -30, -0.62), (52, 80, 0.1), "grass", "Verge"))
for i in range(14):
    OUT.append(P.sphere((-60 + i * 9.5, -55 + R.uniform(-4, 4), -3), R.uniform(5, 11), M_["hills2"], "Far hill",
                        scale=(1.4, 0.5, 0.6)))
for side in (-1, 1):
    for i in range(10):
        OUT.append(P.sphere((side * R.uniform(9, 14), 12 - i * 9, -2.5), R.uniform(3, 5), M_["hills"], "Near hill",
                            scale=(1.0, 1.6, 0.7)))
CAR = Vector((0.9, -7.0, -0.55))
OUT.append(box(tuple(CAR + Vector((0, 0, 0.45))), (1.8, 4.2, 0.6), "car", "Police car body", bevel=0.08))
OUT.append(box(tuple(CAR + Vector((0, 0.3, 0.98))), (1.6, 2.0, 0.5), "carw", "Police car cabin", bevel=0.08))
REDM = P.emit("Bar red", (1.0, 0.1, 0.1), 0.0)
BLUEM = P.emit("Bar blue", (0.1, 0.3, 1.0), 0.0)
OUT.append(box(tuple(CAR + Vector((-0.35, 0.3, 1.3))), (0.6, 0.25, 0.12), REDM, "Light bar red"))
OUT.append(box(tuple(CAR + Vector((0.35, 0.3, 1.3))), (0.6, 0.25, 0.12), BLUEM, "Light bar blue"))
mover = P.empty("Outside")
for o in OUT:
    o.parent = mover
for t, y in ((0.0, -14.0), (1.0, -1.6), (1.4, 0.0), (END, 0.0)):      # the world slides past until the brake
    mover.location = (0, -y, 0)
    mover.keyframe_insert("location", frame=fr(t))

# ------------------------------------------------------------------ people (all seated)
MY_ROW = 5
ME_SEAT = Vector((R1_X, ROWS[MY_ROW] + 0.14, 0))            # aisle seat of the pair: a clear view down the aisle
AR_SEAT = Vector((R2_X, ROWS[MY_ROW] + 0.14, 0))            # Arian by the window, on my right
CH = {"me": people.spawn("hero", name="Me"), "arian": people.spawn("glasses", name="Arian")}
PAX = []
if not QUICK:
    spots = [(LEFT_X, 4), (LEFT_X, 3), (R1_X, 4), (R2_X, 3), (R1_X, 2), (LEFT_X, 1)]
    for i, (x, row) in enumerate(spots):
        PAX.append((people.spawn(f"pax{i}", name=f"Pax{i}"), Vector((x, ROWS[row], 0))))
    PAX.append((people.spawn("red", name="Kian"), Vector((LEFT_X, ROWS[MY_ROW], 0))))     # across the aisle
ALL = list(CH.items()) + [(f"pax{i}", c) for i, (c, _) in enumerate(PAX)]


def sit(ch, pos, facing=180.0, src_from=0.0):
    mocap.apply(ch, clip("sitting_idle"), start=1, length=N + 1, offset=tuple(pos), facing=facing, loop=True,
                src_from=src_from)
    rig = ch.rig
    sc.frame_set(12)
    th = min((rig.matrix_world @ rig.pose.bones[b].head).z for b in ("thigh_l", "thigh_r"))
    dz = 0.44 + 0.07 - th                       # bottom on the cushion
    for fc in fcurves_of(rig):
        if fc.data_path == "location" and fc.array_index == 2:
            for kp in fc.keyframe_points:
                kp.co.y += dz
                kp.handle_left.y += dz
                kp.handle_right.y += dz
    rig.location.z += dz


sit(CH["me"], ME_SEAT, src_from=1.0)
sit(CH["arian"], AR_SEAT, facing=180 - 14, src_from=2.0)        # sits a touch towards me
for ch, pos in PAX:
    sit(ch, pos + Vector((0, 0.14, 0)), src_from=R.uniform(0, 3))


# ------------------------------------------------------------------ necks: the head turns to what the person looks at
def neck_rig(ch):
    """Locked-Track (turn about the bone's own length) on neck and head towards an empty -> natural head turns."""
    rig = ch.rig
    tgt = P.empty(f"{ch.name} neck target")
    for bone, infl in (("neck_01", 0.45), ("head", 1.0)):
        pb = rig.pose.bones[bone]
        fwd = pb.bone.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0))      # the face direction in bone space
        ax = max((("TRACK_X", fwd.x), ("TRACK_NEGATIVE_X", -fwd.x), ("TRACK_Z", fwd.z), ("TRACK_NEGATIVE_Z", -fwd.z)),
                 key=lambda a: a[1])[0]
        c = pb.constraints.new("LOCKED_TRACK")
        c.target, c.lock_axis, c.track_axis, c.influence = tgt, "LOCK_Y", ax, infl
    return tgt


def head_pos(ch):
    r = ch.rig
    return (r.matrix_world @ r.pose.bones["head"].matrix).translation + Vector((0, 0, 0.1))


def key_looks(ch, tgt, sched, body_fwd=Vector((0, -1, 0)), limit=75.0, speed=0.3):
    """sched: [(t, fn -> world point or None)] ; None = straight ahead. The target eases to each new point
    (a quick head turn, then it holds), clamped to +-limit degrees from the body's front."""
    d_prev = None
    looks = {}
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        cur = None
        for a, fn in sched:
            if t >= a:
                cur = fn
        sc.frame_set(f)
        hp = head_pos(ch)
        p = cur() if cur else None
        want = (Vector(p) - hp) if p is not None else body_fwd.copy()
        flat = Vector((want.x, want.y, 0))
        if flat.length < 1e-4:
            flat = body_fwd.copy()
        ang = body_fwd.xy.angle_signed(flat.xy)
        ang = max(-math.radians(limit), min(math.radians(limit), ang))
        c, s_ = math.cos(-ang), math.sin(-ang)
        d = Vector((body_fwd.x * c - body_fwd.y * s_, body_fwd.x * s_ + body_fwd.y * c, 0)).normalized()
        d.z = max(-0.5, min(0.4, want.normalized().z))
        d = d if d_prev is None else d_prev.lerp(d, speed).normalized()
        d_prev = d
        tgt.location = hp + d * 2.0
        tgt.keyframe_insert("location", frame=f)
        looks[f] = (hp + d * 2.0) if p is None else Vector(p)
    return looks


NECK = {who: neck_rig(ch) for who, ch in ALL if who != "me"}

# ------------------------------------------------------------------ my phone in my right hand (IK), from 5.2 s
glow = P.emit("Phone glow", (0.75, 0.85, 1.0), 4.0)
phone = P.box((0, 0, 0), (0.075, 0.009, 0.15), P.mat("Phone body", (0.05, 0.05, 0.06), 0.3), "My phone", bevel=0.004)
scr = P.plane((0, -0.0052, 0), (0.066, 0.138), glow, rot=(math.radians(90), 0, 0), name="My phone screen")
scr.parent = phone
phone.rotation_mode = "QUATERNION"
PH0 = 5.2
rig_me = CH["me"].rig
MY_FWD = Vector((0, -1, 0))


def my_eye():
    hm = rig_me.matrix_world @ rig_me.pose.bones["head"].matrix
    return hm.translation + Vector((0, 0, 0.12)) + MY_FWD * 0.1


tgt_h = P.empty("Phone hand target")
ik = rig_me.pose.bones["lowerarm_r"].constraints.new("IK")
ik.target, ik.chain_count = tgt_h, 2
for t, v in ((0, 0.0), (PH0 - 0.3, 0.0), (PH0 + 0.35, 1.0), (END, 1.0)):
    ik.influence = v
    ik.keyframe_insert("influence", frame=fr(t))
for f in range(fr(PH0 - 0.3), N + 1):
    sc.frame_set(f)
    tgt_h.location = my_eye() + MY_FWD * 0.3 + Vector((-0.06, 0, -0.24))
    tgt_h.keyframe_insert("location", frame=f)
for f in range(fr(PH0 - 0.3), N + 1):
    sc.frame_set(f)
    hb = rig_me.pose.bones["hand_r"]
    h0, h1 = rig_me.matrix_world @ hb.head, rig_me.matrix_world @ hb.tail
    p = h1 + (h1 - h0).normalized() * 0.05 + Vector((0, 0, 0.03))
    phone.location = p
    phone.rotation_quaternion = (my_eye() - p).normalized().to_track_quat("-Y", "Z")
    phone.keyframe_insert("location", frame=f)
    phone.keyframe_insert("rotation_quaternion", frame=f)
for o in (phone, scr):
    for t, v in ((0, False), (PH0 - 0.25, True)):
        o.hide_render = not v
        o.keyframe_insert("hide_render", frame=fr(t))
ph_light = bpy.data.objects.new("Phone light", bpy.data.lights.new("Phone light", "POINT"))
sc.collection.objects.link(ph_light)
ph_light.data.color = (0.7, 0.8, 1.0)
ph_light.parent = phone
ph_light.location = (0, -0.12, 0)
for t, e in ((0, 0), (PH0, 0), (PH0 + 0.4, 4), (END, 4)):
    ph_light.data.energy = e
    ph_light.data.keyframe_insert("energy", frame=fr(t))


def phone_pt():
    return phone.matrix_world.translation.copy()


# ------------------------------------------------------------------ who looks where (necks + eyes) and faces
FRONT = Vector((0.5, -4.0, 1.3))
me_eyes = lambda: my_eye()                                       # noqa: E731
SCHED = {"arian": [(0.0, None), (1.3, me_eyes), (3.0, lambda: FRONT), (5.3, me_eyes), (6.2, phone_pt)]}
for i, (ch, pos) in enumerate(PAX):
    who = f"pax{i}"
    side = Vector((-6.0 if pos.x < 0 else 6.0, pos.y - 2.0, 1.2))                 # out of their own window
    other = Vector((-pos.x * 0.6, pos.y + 0.2, 1.2))                              # the neighbour across the aisle
    back = Vector((AISLE_X, pos.y + 4.0, 1.2))                                    # over the shoulder, down the aisle
    t1, t2, t3 = 1.2 + R.uniform(0, 0.5), 3.0 + R.uniform(0, 0.6), 5.4 + R.uniform(0, 1.2)
    opts = [side, other, back]
    SCHED[who] = [(0.0, None), (t1, (lambda p=R.choice(opts): p)), (t2, lambda: FRONT),
                  (t3, (lambda p=R.choice(opts): p)), (t3 + 1.6, lambda: FRONT)]
LOOKS = {}
for who, ch in ALL:
    if who == "me":
        continue
    fwd = Vector((math.sin(math.radians(14)), -math.cos(math.radians(14)), 0)) if who == "arian" else Vector((0, -1, 0))
    LOOKS[who] = key_looks(ch, NECK[who], SCHED[who], body_fwd=fwd, limit=80 if who == "arian" else 70)
WORRY = {"arian": [(0, 0.2), (1.2, 1.3), (3.0, 1.8), (8.4, 1.5)]}
for who, ch in ALL:
    if who == "me":
        continue
    sk = ch.body.data.shape_keys
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        w = 0.0
        for a, v in WORRY.get(who, [(0, 0.1), (1.2, 0.9), (3.0, 1.4)]):
            if t >= a:
                w = v
        st = dict(t=t, seed=ch.seed, worry=w, talking=speaking(who, t), zombie=0.0)
        for k, v in anim.face(st).items():
            if k in ch.keys:
                ch._put(sk, f'key_blocks["{k}"].value', 0, f, max(0.0, min(1.0, v)))
    ch.flush()

# ------------------------------------------------------------------ lights: night coach, red / blue from 2.8 s
w = bpy.data.worlds.new("Night")
sc.world = w
w.color = (0.02, 0.025, 0.06)
P.area_light((0, 6.5, 2.1), (0, 6.5, 0), 260, 1.2, (0.6, 0.7, 1.0), size_y=11.0, name="Cabin light")
P.area_light((0.9, ROWS[MY_ROW] - 0.3, 1.75), (0.7, ROWS[MY_ROW], 0.9), 40, 0.25, (1.0, 0.62, 0.3), name="Reading lamp")
P.area_light((AISLE_X, ROWS[MY_ROW] - 2.5, 1.9), (0.6, ROWS[MY_ROW], 1.0), 60, 1.0, (0.7, 0.75, 1.0), name="Face fill")
moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
sc.collection.objects.link(moon)
moon.data.energy = 0.5
moon.data.color = (0.55, 0.6, 1.0)
moon.rotation_euler = (math.radians(60), 0, math.radians(200))
red = P.area_light((0.3, -2.5, 1.6), (0, 5, 1.2), 0, 1.5, (1.0, 0.12, 0.1), name="Police red")
blue = P.area_light((1.4, -2.5, 1.6), (0, 5, 1.2), 0, 1.5, (0.15, 0.3, 1.0), name="Police blue")
for f in range(1, N + 1, 2):
    t = (f - 1) / FPS
    on = int(t / 0.28) % 2
    k = seg(t, 2.8, 3.1)
    red.data.energy = (900 if on else 60) * k
    blue.data.energy = (60 if on else 900) * k
    red.data.keyframe_insert("energy", frame=f)
    blue.data.keyframe_insert("energy", frame=f)
    for m_, a in ((REDM, on), (BLUEM, 1 - on)):
        st_ = m_.node_tree.nodes["Emission"].inputs["Strength"]
        st_.default_value = (14 if a else 0.5) * k
        st_.keyframe_insert("default_value", frame=f)

# ------------------------------------------------------------------ POV camera: snaps to a target, then holds
me = CH["me"]
for o in me.objects:                           # my own head / hair / face are never seen
    if o.type in ("MESH", "CURVE") and o is not me.body and not any(k in o.name.lower() for k in ("sweater", "trousers", "sneaker")):
        if o.animation_data:
            o.animation_data_clear()
        o.hide_render = True
_md = me.body.modifiers.new("Hide my head", "MASK")       # the camera sits where my head is
_md.vertex_group, _md.invert_vertex_group, _md.threshold = "head", True, 0.35
AISLE_PT = Vector((AISLE_X - 0.1, 0.0, 1.2))
CAMLOOK = [(0.0, lambda: AISLE_PT, 0.2),
           (1.35, lambda: head_pos(CH["arian"]) + Vector((0, 0, -0.05)), 0.5),
           (2.95, lambda: Vector((0.2, -1.0, 1.3)), 0.5),
           (5.25, lambda: phone_pt() + Vector((0, 0, 0.06)), 0.5),
           (8.45, lambda: head_pos(CH["arian"]) + Vector((0, 0, -0.1)), 0.5)]
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.lens = 14
cam.data.sensor_width = 36
cam.data.clip_start = 0.04
d_prev, q_prev = None, None
for f in range(1, N + 1):
    t = (f - 1) / FPS
    sc.frame_set(f)
    cur, sp = CAMLOOK[0][1], CAMLOOK[0][2]
    for a, fn, s_ in CAMLOOK:
        if t >= a:
            cur, sp = fn, s_
    eye = my_eye()
    jolt = math.sin(math.pi * seg(t, 1.0, 1.4)) * 0.1          # the brake throws me forward
    eye += Vector((0, -jolt, -jolt * 0.25))
    want = (cur() - eye).normalized()
    d = want if d_prev is None else d_prev.lerp(want, sp).normalized()     # fast move, then it settles and holds
    d_prev = d
    cam.location = eye
    q = d.to_track_quat("-Z", "Y")
    if q_prev is not None and q_prev.dot(q) < 0:
        q.negate()
    q_prev = q
    cam.rotation_quaternion = q
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)

if "--dbg" in sys.argv:
    for f in (170,):
        sc.frame_set(f)
        hb = rig_me.pose.bones["hand_r"]
        print("DBG eye", tuple(round(v, 2) for v in my_eye()), "cam", tuple(round(v, 2) for v in cam.matrix_world.translation))
        print("DBG hand", tuple(round(v, 2) for v in (rig_me.matrix_world @ hb.head)), "tgt", tuple(round(v, 2) for v in tgt_h.location),
              "phone", tuple(round(v, 2) for v in phone_pt()), "hidden", phone.hide_render, "ik", round(ik.influence, 2))
        print("DBG phone dims", tuple(round(v, 3) for v in phone.dimensions), "scale", tuple(phone.scale))
        ar = CH["arian"]
        print("DBG glasses", [(o.name, o.hide_render, tuple(round(v, 2) for v in o.matrix_world.translation)) for o in ar.objects if "glasses" in o.name][:3])
        print("DBG cols", [(c.name, c.hide_render) for c in phone.users_collection], [c.name for c in sc.collection.children],
              "phone mods", [m.type for m in phone.modifiers], "verts", len(phone.data.vertices), "mats", [m.name for m in phone.data.materials],
              "viewport", phone.hide_viewport, phone.hide_get())
        print("DBG arian head", tuple(round(v, 2) for v in head_pos(ar)))
    sys.exit(0)

# ------------------------------------------------------------------ look: soft stylized 3D (like the sheet)
sc.frame_set(1)
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = int(os.environ.get("SAMPLES", "16"))
sc.view_settings.view_transform = "Standard"
for o_, m2 in ((scr, P.emit("Phone glow 2", (0.75, 0.85, 1.0), 3.0)),):
    o_.data.materials.clear()
    o_.data.materials.append(m2)
sc.render.resolution_x, sc.render.resolution_y = 540, 960

args = sys.argv
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "night_bus.blend"))
