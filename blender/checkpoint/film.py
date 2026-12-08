"""«ایست بازرسی» — POV of «من» in the middle of the back seat of a savari taxi (Tehran -> Mashhad), the «اتوبوس شب» look.
Story / times: captions_cp.py. Cast: cast_cp.blend (build_cast.py). Set: taxi_set.py (taxi, desert, checkpoint).
Every part uses the same global timeline (a part only keys its own frames).
    ../cast/bpy.sh film.py --part 3 --still 30.5,36      test stills (seconds) -> test/p3_<t>.png
    ../cast/bpy.sh film.py --part 3 --save               -> parts/part3.blend   (render_part.py renders it)
"""
import bpy, sys, os, math, random
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
args = sys.argv
PART = int(args[args.index("--part") + 1])
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_cp.blend"))
import mocap              # noqa: E402
import props as P         # noqa: E402
import anim               # noqa: E402
import cast               # noqa: E402
import taxi_set as B      # noqa: E402
import captions_cp as C   # noqa: E402

FPS = 24
sc = bpy.context.scene
sc.render.fps = FPS
T0, T1 = C.PARTS[PART]
F0 = int(round(T0 * FPS)) + 1
F1 = int(round(T1 * FPS)) if PART < max(C.PARTS) else int(round(C.FILM_END * FPS)) + 1
sc.frame_start, sc.frame_end = F0, F1
FR = range(F0, F1 + 1)
MOC = os.path.join(HERE, "..", "mocap")
RND = random.Random(11)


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


# ------------------------------------------------------------------ set + how far we have driven
SET = B.build()
REDM, BLUEM = B.police_bar()
V0 = 14.0                                  # m/s on the empty highway
DT = 1.0 / FPS
_DIST = [0.0]
for i in range(int(C.END * FPS) + 4):
    t = i * DT
    v = V0 * (1 - seg(t, C.SLOW, C.STOP))
    _DIST.append(_DIST[-1] + v * DT)
D_STOP = _DIST[int(C.STOP * FPS) + 1]


def dist(t):
    return _DIST[max(0, min(len(_DIST) - 1, int(round(t * FPS))))]


cp = P.empty("Checkpoint")
for o in B.CP:
    o.parent = cp
for f in FR:
    cp.location = (0, -(D_STOP - dist(tof(f))), 0)
    cp.keyframe_insert("location", frame=f)
for o in B.WRAP:
    y0 = o.location.y
    for f in FR:
        o.location.y = -(B.WRAP_L * 0.8) + ((y0 + dist(tof(f))) % B.WRAP_L)
        o.keyframe_insert("location", index=1, frame=f)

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
    for o in ch.objects:
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.levels, m.render_levels = 0, (0 if w == "officer2" else 1)
for o in CH["me"].objects:
    if o.type in ("MESH", "CURVE") and o is not CH["me"].body and not any(
            s_ in o.name.lower() for s_ in ("sweater", "trousers", "sneaker")):
        bpy.data.objects.remove(o, do_unlink=True)
CH["me"].objects = objects_of(CH["me"].rig)

def seat_pos(w, dy=0.1):
    x, y = B.SEATS[w]
    return Vector((x, y + dy, 0))


STAND = 2.3
LIVE = range(F0 - 48, F1 + 1)


def overl(t0, t1):
    a, b = max(fr(t0), F0 - 48), min(fr(t1), F1)
    return (a, b) if b >= a else None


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


def ground_sit(ch, a, b):
    rig = ch.rig
    sc.frame_set(a + 1)
    th = min((rig.matrix_world @ rig.pose.bones[n].head).z for n in ("thigh_l", "thigh_r"))
    dz = 0.44 + 0.07 - th
    for fc in cast_fcurves(rig):
        if fc.data_path == "location" and fc.array_index == 2:
            for kp_ in fc.keyframe_points:
                if a <= kp_.co.x <= b:
                    kp_.co.y += dz
                    kp_.handle_left.y += dz
                    kp_.handle_right.y += dz


def sit(ch, t0, t1, pos, facing=180.0, name="sitting_idle", blend=0, turn=None):
    o = overl(t0, t1)
    if not o:
        return
    a, b = o
    src = (tof(a) - t0) + (ch.seed % 7) * 0.4
    if turn:
        ta, tb, f0_ = turn
        place = lambda j: (tuple(pos), f0_ + (facing - f0_) * seg(tof(a + j), ta, tb))   # noqa: E731
        mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=src, loop=True, in_place=True, place=place,
                    blend=blend)
    else:
        mocap.apply(ch, clip(name), start=a, length=b - a + 1, offset=tuple(pos), facing=facing, src_from=src,
                    loop=True, blend=blend)
    ground_sit(ch, a, b)


def stand_up(ch, t0, pos, facing=180.0, blend=6):
    o = overl(t0, t0 + STAND)
    if not o:
        return
    a, b = o
    mocap.apply(ch, clip("sit_to_stand"), start=a, length=b - a + 1, offset=tuple(pos), facing=facing,
                src_from=tof(a) - t0, blend=blend)


def path_len(pts):
    return sum((b - a).length for a, b in zip(pts, pts[1:]))


def walk_path(ch, t0, pts, speed=1.15, name="walking", blend=6, f_start=None):
    L = path_len(pts)
    t1 = t0 + L / speed
    o = overl(t0, t1 + 0.3)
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
        prev = head.get("f", want if f_start is None else f_start)
        dd = (want - prev + 180) % 360 - 180
        head["f"] = prev + dd * 0.22
        return (p.x, p.y, 0.0), head["f"]
    rate = speed / 1.15
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=(ch.seed % 5) * 0.2, loop=True, in_place=True,
                place=place, blend=blend, **({"speed": rate} if "speed" in mocap.apply.__code__.co_varnames else {}))
    return t1


def stand_idle(ch, t0, t1, pos, facing, name="breathing_idle", blend=6, turn=None):
    o = overl(t0, t1)
    if not o:
        return
    a, b = o
    if turn:
        ta, tb, f0_ = turn
        place = lambda j: (tuple(pos), f0_ + (facing - f0_) * seg(tof(a + j), ta, tb))   # noqa: E731
        mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=tof(a) - t0, loop=True, in_place=True,
                    place=place, blend=blend)
    else:
        mocap.apply(ch, clip(name), start=a, length=b - a + 1, offset=tuple(pos), facing=facing,
                    src_from=tof(a) - t0, loop=True, blend=blend)


HIDE = {}


def hidden_at(w, t):
    v = False
    for a, h in HIDE.get(w, []):
        if t >= a:
            v = h
    return v


MESHES = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o.parent is not None]
for o in MESHES:
    o["vis"] = int(not o.hide_viewport)
    o.hide_viewport = True
print("KEYING bodies", flush=True)

# --- the officer: walks from the checkpoint to the front right window, then Kian's window; opens Kian's door
of = CH["officer"]
GZ = B.GZ
WIN_F = Vector((1.45, 0.15, GZ))
WIN_R = Vector((1.45, 0.6, GZ))
BEHIND = Vector((1.7, 1.85, GZ))
OF_START = 28.2
t_a = walk_path(of, OF_START, [Vector((2.6, -6.5, GZ)), Vector((1.7, -2.0, GZ)), WIN_F])
stand_idle(of, t_a, 37.4, WIN_F, 90.0, turn=(t_a, t_a + 0.6, 170.0))
OF_ARR = walk_path(of, 37.4, [WIN_F + Vector((0.15, 0, 0)), WIN_R], speed=0.9, f_start=90.0)
stand_idle(of, OF_ARR, 59.0, WIN_R, 90.0, turn=(OF_ARR, OF_ARR + 0.5, 0.0))
t_b = walk_path(of, 59.0, [WIN_R + Vector((0.2, 0, 0)), BEHIND], speed=0.9, f_start=90.0)
stand_idle(of, t_b, C.FILM_END + 0.5, BEHIND, 100.0, turn=(t_b, t_b + 0.5, 30.0))
HIDE["officer"] = [(0.0, True), (OF_START - 0.4, False)]
LEAN = [(0.0, 0.0), (t_a + 0.2, 0.0), (t_a + 0.9, 0.36), (37.2, 0.36), (37.6, 0.05), (OF_ARR, 0.05), (OF_ARR + 0.7, 0.36),
        (58.8, 0.36), (59.3, 0.05), (61.2, 0.05), (61.9, 0.22)]


def lean_at(t):
    for (a1, v1), (a2, v2) in zip(LEAN, LEAN[1:]):
        if a1 <= t <= a2:
            return v1 + (v2 - v1) * seg(t, a1, a2)
    return LEAN[-1][1]


# --- Kian: on the right of the back seat; at the end he turns towards the open door
k = CH["kian"]
sit(k, 0.0, C.KIAN_UP, seat_pos("kian"))
sit(k, C.KIAN_UP, C.FILM_END + 0.5, seat_pos("kian"), facing=235.0, blend=8, turn=(C.KIAN_UP, C.KIAN_UP + 1.4, 180.0))

# --- the passenger in front: turns round in his seat to talk to us, then sits facing front
px = CH["pax"]
pp = seat_pos("pax")
sit(px, 0.0, 13.6, pp)
sit(px, 13.6, 20.4, pp, facing=145.0, name="sitting_talking", blend=8, turn=(13.6, 14.4, 180.0))
sit(px, 20.4, C.FILM_END + 0.5, pp, facing=180.0, blend=8, turn=(20.4, 21.2, 145.0))

# --- Arian and me
sit(CH["arian"], 0.0, C.FILM_END + 0.5, seat_pos("arian"), facing=180 + 8)
sit(CH["me"], 0.0, C.FILM_END + 0.5, seat_pos("me"))

# --- driver
dv = CH["driver"]
DP = seat_pos("driver", 0.08)
sit(dv, 0.0, C.FILM_END + 0.5, DP, name="driving")

for o in MESHES:
    o.hide_viewport = not o["vis"]

# ------------------------------------------------------------------ outside: the officer standing in the road
o2 = CH["officer2"]
O2P = B.CP_MAN
stand_idle(o2, 0.0, C.FILM_END + 0.5, O2P, 0.0, name="breathing_idle", blend=0)
# he rides with the checkpoint: add its offset to his root keys
_fy = [fc for fc in cast_fcurves(o2.rig) if fc.data_path == "location" and fc.array_index == 1][0]
_base = {f: _fy.evaluate(f) for f in FR}
for f in FR:
    o2.rig.location.y = _base[f] - (D_STOP - dist(tof(f)))
    o2.rig.keyframe_insert("location", index=1, frame=f)
torch2 = bpy.data.objects.new("Torch road", bpy.data.lights.new("Torch road", "SPOT"))
sc.collection.objects.link(torch2)
torch2.data.spot_size, torch2.data.spot_blend, torch2.data.color = math.radians(20), 0.5, (1.0, 0.95, 0.8)
torch2.parent = cp
torch2.location = O2P + Vector((0.3, -0.1, 1.3))
d_ = Vector((0.0, 10.0, 1.6)) - torch2.location
torch2.rotation_mode = "QUATERNION"
torch2.rotation_quaternion = d_.normalized().to_track_quat("-Z", "Y")
for t_, e_ in ((0.0, 0.0), (21.0, 0.0), (22.0, 900.0)):
    torch2.data.energy = e_
    torch2.data.keyframe_insert("energy", frame=fr(t_))

# the officer's torch inside (from his hand)
it = bpy.data.objects.new("Torch inside", bpy.data.lights.new("Torch inside", "SPOT"))
sc.collection.objects.link(it)
it.data.spot_size, it.data.spot_blend, it.data.color = math.radians(26), 0.45, (1.0, 0.95, 0.82)
it.rotation_mode = "QUATERNION"


def torch_aim(t):
    if t < 37.4:
        return seat_pos("pax") + Vector((-0.2, 0, 1.15)) if int(t / 1.8) % 2 else seat_pos("driver") + Vector((0, 0, 1.15))
    if t < 43.2:
        return seat_pos("arian") + Vector((0, 0, 1.2)) if int(t / 1.6) % 2 else seat_pos("me") + Vector((0, -0.2, 1.2))
    return seat_pos("kian") + Vector((0, 0, 1.15))


aim_prev = None
for f in FR:
    t = tof(f)
    on = 30.0 <= t
    if on:
        sc.frame_set(f)
        hb = of.rig.pose.bones["hand_r"]
        p = of.rig.matrix_world @ hb.tail
    else:
        p = Vector((2.0, -3.0, 0.8))
    aim = torch_aim(t)
    aim_prev = aim if aim_prev is None else aim_prev.lerp(aim, 0.12)
    it.location = p
    it.rotation_quaternion = (aim_prev - p).normalized().to_track_quat("-Z", "Y")
    it.data.energy = 90.0 * on
    it.keyframe_insert("location", frame=f)
    it.keyframe_insert("rotation_quaternion", frame=f)
    it.data.keyframe_insert("energy", frame=f)

# Kian's door opens (the officer pulls it)
hg = SET["hinge"]
for f in FR:
    hg.rotation_euler.z = -math.radians(68) * seg(tof(f), C.DOOR_OPEN, C.DOOR_OPEN + 1.0)
    hg.keyframe_insert("rotation_euler", index=2, frame=f)
# the officer leans in at the windows
for f in FR:
    of.rig.rotation_euler.x = lean_at(tof(f))
    of.rig.keyframe_insert("rotation_euler", index=0, frame=f)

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


ME = CH["me"]
rig_me = ME.rig


def my_eye():
    hm = rig_me.matrix_world @ rig_me.pose.bones["head"].matrix
    return hm.translation + Vector((0, 0, 0.12)) + Vector((0, -0.1, 0))


FRONT = Vector((0.0, -14.0, 0.7))
ROADMAN = Vector((-0.1, -10.0, 1.1))
OUTR = Vector((6.0, 1.5, 0.6))
OUTL = Vector((-6.0, 1.5, 0.6))
DOOR_PT = Vector((1.4, 1.1, 0.8))

def P_(v):
    return lambda: v


def H_(w):
    return lambda: head_pos(CH[w])


LOOK = {
    "arian": [(0, None), (0.8, OUTL), (2.6, "me"), (5.4, H_("kian")), (9.2, "me"), (13.9, H_("pax")), (20.2, "phone"),
              (23.2, FRONT), (28.2, ROADMAN), (30.0, H_("officer")), (39.4, "me"), (41.0, H_("officer")),
              (45.8, H_("kian")), (49.6, H_("officer")), (51.4, H_("kian")), (53.8, H_("driver")), (57.6, H_("officer")),
              (60.0, DOOR_PT), (61.4, H_("kian")), (64.3, "me"), (67.4, "me"), (69.9, H_("kian"))],
    "kian": [(0, None), (1.0, H_("arian")), (5.4, H_("arian")), (9.2, "me"), (13.9, H_("pax")), (19.8, OUTR),
             (23.2, FRONT), (28.2, ROADMAN), (31.0, H_("officer")), (43.4, H_("officer")), (53.8, H_("driver")),
             (57.6, H_("officer")), (60.2, DOOR_PT), (62.6, "me"), (64.6, H_("officer")), (67.4, "me")],
    "pax": [(0, None), (13.9, "me"), (17.0, H_("arian")), (19.0, "me"), (20.6, FRONT), (31.4, H_("officer")),
            (37.6, None), (46.0, H_("kian")), (50.0, None)],
    "driver": [(0, None), (24.6, FRONT), (28.8, ROADMAN), (31.4, H_("officer")), (37.6, None), (53.8, H_("officer")),
               (58.0, FRONT)],
    "officer": [(0, None), (28.2, "me"), (34.0, H_("driver")), (35.6, H_("pax")), (37.4, None), (38.6, "me"),
                (41.8, H_("arian")), (42.6, "me"), (43.4, H_("kian"))],
}

def resolve(x):
    if x is None:
        return None
    if isinstance(x, str):
        if x == "me":
            return my_eye()
        if x == "phone":
            return phone.matrix_world.translation.copy()
    if callable(x):
        return x()
    return Vector(x)


# my phone (right hand, IK) 20.0 - 23.8
glow = P.emit("Phone glow", (0.75, 0.85, 1.0), 3.0)
phone = P.box((0, 0, 0), (0.075, 0.009, 0.15), P.mat("Phone body", (0.05, 0.05, 0.06), 0.3), "My phone", bevel=0.004)
scr = P.plane((0, -0.0052, 0), (0.066, 0.138), glow, rot=(math.radians(90), 0, 0), name="My phone screen")
scr.parent = phone
phone.rotation_mode = "QUATERNION"
PH = (19.8, 20.4, 23.6, 24.3)
tgt_h = P.empty("Phone hand target")
ik = rig_me.pose.bones["lowerarm_r"].constraints.new("IK")
ik.target, ik.chain_count = tgt_h, 2
for t, v in ((0, 0.0), (PH[0], 0.0), (PH[1], 1.0), (PH[2], 1.0), (PH[3], 0.0)):
    ik.influence = v
    ik.keyframe_insert("influence", frame=fr(t))
MY_FWD = Vector((0, -1, 0))
for f in FR:
    sc.frame_set(f)
    tgt_h.location = my_eye() + MY_FWD * 0.3 + Vector((-0.06, 0, -0.24))
    tgt_h.keyframe_insert("location", frame=f)
for f in FR:
    sc.frame_set(f)
    hb = rig_me.pose.bones["hand_r"]
    h0, h1 = rig_me.matrix_world @ hb.head, rig_me.matrix_world @ hb.tail
    p = h1 + (h1 - h0).normalized() * 0.05 + Vector((0, 0, 0.03))
    phone.location = p
    phone.rotation_quaternion = (my_eye() - p).normalized().to_track_quat("-Y", "Z")
    phone.keyframe_insert("location", frame=f)
    phone.keyframe_insert("rotation_quaternion", frame=f)
for o in (phone, scr):
    for t, v in ((0, False), (PH[0] + 0.2, True), (PH[3] - 0.2, False)):
        o.hide_render = not v
        o.keyframe_insert("hide_render", frame=fr(t))

for o in MESHES:
    o.hide_viewport = True
NECK = {}
for w, ch in CH.items():
    if w not in LOOK:
        continue
    NECK[w] = tgt = neck_rig(ch)
    d_prev = None
    limit = 82 if w in ("arian", "kian", "officer") else 70
    for f in FR:
        t = tof(f)
        if hidden_at(w, t):
            continue
        cur = None
        for a_, x in LOOK[w]:
            if t >= a_:
                cur = x
        sc.frame_set(f)
        hp = head_pos(ch)
        p = resolve(cur)
        bf = body_fwd(ch)
        want = (p - hp) if p is not None else bf.copy()
        flat = Vector((want.x, want.y, 0))
        if flat.length < 1e-4:
            flat = bf.copy()
        ang = bf.xy.angle_signed(flat.xy)
        ang = max(-math.radians(limit), min(math.radians(limit), ang))
        c_, s_ = math.cos(-ang), math.sin(-ang)
        d = Vector((bf.x * c_ - bf.y * s_, bf.x * s_ + bf.y * c_, 0)).normalized()
        d.z = max(-0.5, min(0.4, want.normalized().z)) if p is not None else 0.0
        d = d if d_prev is None else d_prev.lerp(d, 0.3).normalized()
        d_prev = d
        tgt.location = hp + d * 2.0
        tgt.keyframe_insert("location", frame=f)
for o in MESHES:
    o.hide_viewport = not o["vis"]

# faces: worry + lips on their lines; the officers never blink
WORRY = {"arian": [(0, 0.6), (13.9, 1.0), (23.2, 1.5), (31.0, 1.9), (43.4, 2.0)],
         "kian": [(0, 0.1), (23.2, 0.9), (31.0, 1.2), (43.4, 2.0)],
         "pax": [(0, 0.7), (23.2, 1.4), (31.0, 1.7)],
         "driver": [(0, 0.4), (23.2, 1.6), (53.8, 1.9)], "officer": [(0, 0.0)], "officer2": [(0, 0.0)]}
for w, ch in CH.items():
    if w == "me":
        continue
    sk = ch.body.data.shape_keys
    for f in FR:
        t = tof(f)
        v = 0.0
        for a_, x in WORRY.get(w, [(0, 0.2)]):
            if t >= a_:
                v = x
        st = dict(t=t, seed=ch.seed, worry=v, talking=C.speaking(w, t), zombie=0.0)
        vals = anim.face(st)
        if w.startswith("officer"):
            vals = {kk: (0.0 if "blink" in kk.lower() else vv) for kk, vv in vals.items()}
        for kname, val in vals.items():
            if kname in ch.keys:
                ch._put(sk, f'key_blocks["{kname}"].value', 0, f, max(0.0, min(1.0, val)))
    ch.flush()

for w, ev in HIDE.items():
    ch = CH[w]
    for t, h in ev:
        for o in ch.objects:
            if o.type in ("MESH", "CURVE"):
                o.hide_render = h if o.get("vis", 1) else True
                o.keyframe_insert("hide_render", frame=max(1, fr(t)))

# ------------------------------------------------------------------ lights
w_ = bpy.data.worlds.new("Night")
sc.world = w_
w_.color = (0.015, 0.018, 0.045)
fill = P.area_light((0.0, -0.3, 1.3), (0.0, 1.0, 1.0), 12, 0.6, (0.5, 0.75, 0.9), name="Dash fill")
moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
sc.collection.objects.link(moon)
moon.data.energy, moon.data.color = 0.7, (0.55, 0.62, 1.0)
moon.rotation_euler = (math.radians(62), 0, math.radians(210))
for s_ in (-1, 1):                                       # headlights
    hl = bpy.data.objects.new("Headlight", bpy.data.lights.new("Headlight", "SPOT"))
    sc.collection.objects.link(hl)
    hl.data.energy, hl.data.spot_size, hl.data.spot_blend, hl.data.color = 1800, math.radians(55), 0.6, (1.0, 0.92, 0.75)
    hl.location = (s_ * 0.62, -2.4, 0.15)
    hl.rotation_mode = "QUATERNION"
    hl.rotation_quaternion = Vector((s_ * 0.3, -12.0, -1.0)).normalized().to_track_quat("-Z", "Y")
red = P.area_light((2.0, -2.5, 1.2), (0, 1, 1.0), 0, 1.2, (1.0, 0.12, 0.1), name="Police red")
blue = P.area_light((2.8, -2.0, 1.2), (0, 1, 1.0), 0, 1.2, (0.15, 0.3, 1.0), name="Police blue")
red2 = P.area_light((2.2, 0.4, 1.3), (0, 1, 1.0), 0, 1.0, (1.0, 0.12, 0.1), name="Police red side")
blue2 = P.area_light((2.2, 1.6, 1.3), (0, 1, 1.0), 0, 1.0, (0.15, 0.3, 1.0), name="Police blue side")
for f in FR:
    t = tof(f)
    on = int(t / 0.32) % 2
    near = seg(t, C.SLOW - 1.0, C.STOP)
    red.data.energy = (260 if on else 20) * near
    blue.data.energy = (20 if on else 260) * near
    red2.data.energy = (90 if on else 8) * near
    blue2.data.energy = (8 if on else 90) * near
    for l_ in (red, blue, red2, blue2):
        l_.data.keyframe_insert("energy", frame=f)
    for m_, a_ in ((REDM, on), (BLUEM, 1 - on)):
        st_ = m_.node_tree.nodes["Emission"].inputs["Strength"]
        st_.default_value = (16 if a_ else 0.5) * seg(t, 20.0, 21.0)
        st_.keyframe_insert("default_value", frame=f)

# ------------------------------------------------------------------ me: no head in my own eyes
for o in ME.objects:
    if o.type in ("MESH", "CURVE") and o is not ME.body and not any(s in o.name.lower() for s in ("sweater", "trousers", "sneaker")):
        if o.animation_data:
            o.animation_data_clear()
        o.hide_render = True
        o.hide_viewport = True
_md = ME.body.modifiers.new("Hide my head", "MASK")
_md.vertex_group, _md.invert_vertex_group, _md.threshold = "head", True, 0.35

# ------------------------------------------------------------------ POV camera
CAM = [(0.0, P_(FRONT), 0.2), (1.0, H_("arian"), 0.4), (5.2, H_("kian"), 0.4), (9.0, P_(OUTL), 0.25),
       (13.8, H_("pax"), 0.35), (20.0, "phone", 0.45), (23.3, P_(FRONT), 0.4), (24.9, H_("driver"), 0.4),
       (27.6, P_(ROADMAN), 0.35), (30.4, H_("officer"), 0.2), (39.3, H_("arian"), 0.45),
       (41.4, H_("officer"), 0.35), (45.9, H_("kian"), 0.5), (49.7, H_("officer"), 0.5), (51.4, H_("kian"), 0.5),
       (53.9, H_("driver"), 0.4), (57.7, H_("officer"), 0.4), (60.1, P_(DOOR_PT), 0.35), (61.5, H_("kian"), 0.4),
       (64.2, H_("arian"), 0.5), (68.0, H_("officer"), 0.3), (69.8, H_("kian"), 0.3)]
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.lens, cam.data.sensor_width, cam.data.clip_start = 14, 36, 0.04
d_prev = q_prev = None
for o in MESHES:
    o.hide_viewport = True
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    cur, sp = CAM[0][1], CAM[0][2]
    for a_, x, s_ in CAM:
        if t >= a_:
            cur, sp = x, s_
    eye = my_eye()
    rumble = 0.006 * (1 - seg(t, C.SLOW, C.STOP)) * math.sin(t * 37.0) + 0.004 * math.sin(t * 23.0) * (t < C.STOP)
    eye.z += rumble
    eye.y -= 0.08 * math.sin(math.pi * seg(t, C.STOP - 1.0, C.STOP + 0.6))     # lean forward as we stop
    tp = resolve(cur)
    want = (tp - eye).normalized()
    d = want if d_prev is None else d_prev.lerp(want, sp).normalized()
    d_prev = d
    cam.location = eye
    q = d.to_track_quat("-Z", "Y")
    if q_prev is not None and q_prev.dot(q) < 0:
        q.negate()
    q_prev = q
    cam.rotation_quaternion = q
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
for o in MESHES:
    o.hide_viewport = not o["vis"]
for o in ME.objects:
    if o.hide_render and o is not ME.body and not any(s in o.name.lower() for s in ("sweater", "trousers", "sneaker")):
        o.hide_viewport = True

# ------------------------------------------------------------------ render settings, stills, save
sc.frame_set(F0)
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.render.use_persistent_data = True
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = 0.45
sc.render.resolution_x, sc.render.resolution_y = 540, 960
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for tt in [float(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(fr(tt))
        sc.render.filepath = os.path.join(HERE, "test", f"p{PART}_{tt:06.2f}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    os.makedirs(os.path.join(HERE, "parts"), exist_ok=True)
    try:
        bpy.ops.file.pack_all()
    except Exception as e:
        print("pack failed", e)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "parts", f"part{PART}.blend"), compress=True)
print("FILM PART DONE", PART, F0, F1, flush=True)
