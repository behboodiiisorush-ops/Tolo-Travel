"""«شبی که صبح نشد» — Short, first-person POV of «من» sitting at the korsi on Yalda night (Tehran flat).
Story / times: captions.py. Set: room.py. Cast: cast_yalda.blend (build_cast.py). Night-bus-2 style (film.py there).
    ../cast/bpy.sh film.py --still 2,8,27            test stills (seconds) -> test/s_<t>.png  (540x960)
    ../cast/bpy.sh film.py --save                     -> film.blend (packed; render_range.py renders it)
"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, HERE)
args = sys.argv
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_yalda.blend"))
import mocap              # noqa: E402
import props as P         # noqa: E402
import anim               # noqa: E402
import cast               # noqa: E402
import room               # noqa: E402
import captions as C      # noqa: E402

FPS = 24
sc = bpy.context.scene
sc.render.fps = FPS
F0, F1 = 1, int(round(C.FILM_END * FPS)) + 1
if "--range" in args:
    a_, b_ = args[args.index("--range") + 1].split(",")
    F0, F1 = max(1, int(round(float(a_) * FPS)) + 1 - 30), int(round(float(b_) * FPS)) + 1
sc.frame_start, sc.frame_end = F0, F1
FR = range(F0, F1 + 1)
MOC = os.path.join(HERE, "..", "mocap")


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


def V(x, y, z=0.0):
    return Vector((x, y, z))


CLIP = {}


def clip(name):
    if name not in CLIP:
        CLIP[name] = mocap.load(os.path.join(MOC, name + ".fbx"))
    return CLIP[name]


# ------------------------------------------------------------------ set
R = room.build()
KY = room.KY
Y1 = room.Y1

# ------------------------------------------------------------------ characters
RIGS = {o["nb_who"]: o for o in bpy.data.objects if o.type == "ARMATURE" and "nb_who" in o}


def objects_of(rig):
    return [o for o in bpy.data.objects if o == rig or o.parent == rig or (o.parent and o.parent.parent == rig)]


def wrap(rig):
    ch = object.__new__(cast.Character)
    ch.key, ch.rig = rig["nb_key"], rig
    ch.who = rig["nb_who"]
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
                m.levels, m.render_levels = 0, 1
ME, MH, AR, KI, MO = CH["me"], CH["mahsa"], CH["arin"], CH["kian"], CH["mom"]
for o in list(ME.objects):                     # my own head / hair / brows are never seen
    if o.type in ("MESH", "CURVE", "CURVES") and o is not ME.body and not any(
            s_ in o.name.lower() for s_ in ("sweater", "trousers", "sneaker", "shirt", "jacket", "top")):
        bpy.data.objects.remove(o, do_unlink=True)
ME.objects = objects_of(ME.rig)
rig_me = ME.rig

# seats round the korsi (facing: 0 = +Y, 90 = -X, -90 = +X, 180 = -Y)
SEAT = {"me": (V(0.0, KY - 1.42), 0.0), "mahsa": (V(-1.42, KY + 0.2), -90.0), "arin": (V(-0.1, KY + 1.42), 180.0),
        "kian": (V(1.42, KY + 0.6), 90.0), "mom": (V(1.42, KY - 0.6), 90.0)}
WALK = 1.15
STAND = 2.3
THIGH_Z = 0.13            # hip joints this high when sitting on the floor (legs under the quilt, below the floor)
OFFS = {w: [] for w in CH}  # (t0, t1, z0, z1): extra height of the rig (floor sitting) per time span


def path_len(pts):
    return sum((b - a).length for a, b in zip(pts, pts[1:]))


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


SITDZ = {}


def sit_dz(ch):
    """how far the sitting clip must go down so the hips sit on the floor (measured once per character)"""
    if ch.key not in SITDZ:
        mocap.apply(ch, clip("sitting_idle"), start=F1 + 400, length=3, offset=(0, 0, 0), facing=0.0)
        sc.frame_set(F1 + 401)
        th = min((ch.rig.matrix_world @ ch.rig.pose.bones[n].head).z for n in ("thigh_l", "thigh_r"))
        SITDZ[ch.key] = THIGH_Z - th
        mocap.LAST.pop(ch.rig.name, None)
    return SITDZ[ch.key]


def sit(ch, t0, t1, who, name="sitting_idle", blend=0, turn=None, facing=None):
    pos, f_ = SEAT[who]
    facing = f_ if facing is None else facing
    o = overl(t0, t1)
    if not o:
        return
    a, b = o
    src = (tof(a) - t0) + (ch.seed % 7) * 0.4
    if turn:
        ta, tb, fa = turn
        place = lambda j: (tuple(pos), fa + (facing - fa) * seg(tof(a + j), ta, tb))   # noqa: E731
        mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=src, loop=True, in_place=True, place=place,
                    blend=blend)
    else:
        mocap.apply(ch, clip(name), start=a, length=b - a + 1, offset=tuple(pos), facing=facing, src_from=src,
                    loop=True, blend=blend)
    d = sit_dz(ch)
    OFFS[ch.who].append((t0, t1, d, d))


def stand_up(ch, t0, who, blend=6, speed=1.0, upto=None):
    """from sitting on the floor to standing (sit_to_stand, the hips rise from the floor)"""
    pos, facing = SEAT[who]
    dur = STAND / speed
    t1 = t0 + (dur if upto is None else upto / speed)
    o = overl(t0, t1)
    if o:
        a, b = o
        mocap.apply(ch, clip("sit_to_stand"), start=a, length=b - a + 1, offset=tuple(pos), facing=facing,
                    src_from=(tof(a) - t0) * speed, speed=speed, blend=blend)
    d = sit_dz(ch)
    OFFS[ch.who].append((t0, t1, d, d * (1 - (1.0 if upto is None else upto / STAND))))
    return t1


def sit_down(ch, t0, who, blend=6, speed=1.0, frm=STAND):
    pos, facing = SEAT[who]
    t1 = t0 + frm / speed
    o = overl(t0, t1)
    if o:
        a, b = o
        mocap.apply(ch, clip("sit_to_stand"), start=a, length=b - a + 1, offset=tuple(pos), facing=facing,
                    src_from=frm - (tof(a) - t0) * speed, speed=-speed, blend=blend)
    d = sit_dz(ch)
    OFFS[ch.who].append((t0, t1, d * (1 - frm / STAND), d))
    return t1


def walk_path(ch, t0, pts, name="walking", blend=6, speed=WALK):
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
        prev = head.get("f", want)
        dd = (want - prev + 180) % 360 - 180
        head["f"] = prev + dd * 0.22
        return (p.x, p.y, 0.0), head["f"]
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=(ch.seed % 5) * 0.2, loop=True, in_place=True,
                place=place, blend=blend)
    return t1


def stand_idle(ch, t0, t1, pos, facing, name="breathing_idle", blend=6, turn=None, loop=True, src0=0.0):
    o = overl(t0, t1)
    if not o:
        return
    a, b = o
    if turn:
        ta, tb, fa = turn
        place = lambda j: (tuple(pos), fa + (facing - fa) * seg(tof(a + j), ta, tb))   # noqa: E731
        mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=src0 + tof(a) - t0, loop=loop, in_place=True,
                    place=place, blend=blend)
    else:
        mocap.apply(ch, clip(name), start=a, length=b - a + 1, offset=tuple(pos), facing=facing,
                    src_from=src0 + tof(a) - t0, loop=loop, blend=blend)


LIE_DZ = -0.9                 # the laying clip lies 1 m above its origin


def lie(ch, t0, t1, pos, facing):
    """lying on the floor, feet towards the korsi (facing = towards the korsi)"""
    stand_idle(ch, t0, t1, pos, facing, name="laying_idle", blend=0, src0=(ch.seed % 5) * 0.7)
    OFFS[ch.who].append((t0, t1, LIE_DZ, LIE_DZ))
    LIES.append((pos, facing))


LIES = []


MESHES = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "CURVES") and o.parent is not None]
for o in MESHES:
    o["vis"] = int(not o.hide_viewport)
    o.hide_viewport = True
print("KEYING bodies", flush=True)
for ch in CH.values():
    sit_dz(ch)

END = C.FILM_END + 0.5

# --- me: at the korsi all night; asleep at dawn (the camera lies on the floor), sitting up again
sit(ME, 0.0, END, "me")

# --- Mahsa: west side, turned to us for the fal, reads Hafez at 66; asleep in the morning
sit(MH, 0.0, C.MORNING - 0.1, "mahsa", name="sitting_talking", facing=-70.0)
lie(MH, C.MORNING - 0.1, END, V(-1.85, KY + 0.25), -90.0)

# --- Arin: north side; at 57.4 jumps up and holds the front door shut
sit(AR, 0.0, C.ARIN_DOOR, "arin")
t_ = stand_up(AR, C.ARIN_DOOR, "arin", blend=4, speed=1.7)
DOOR_AT = V(room.X0 + 0.42, sum(room.ENT_Y) / 2)
ar_path = [SEAT["arin"][0] + V(0, 0.32), V(-0.6, KY + 1.85), V(-1.7, 1.72), DOOR_AT]
t_ = walk_path(AR, t_, ar_path, speed=1.75)
ARIN_PUSH = t_
stand_idle(AR, t_, 64.0, DOOR_AT, 90.0, name="pushing", blend=4)
stand_idle(AR, 64.0, C.MORNING - 0.1, DOOR_AT, 60.0, name="nervously_look_around", blend=10)
lie(AR, C.MORNING - 0.1, END, V(-0.15, KY + 1.85), 180.0)

# --- Kian: east side (north seat); goes out to the balcony 15.5, comes back changed
KS = SEAT["kian"][0]
sit(KI, 0.0, C.KIAN_UP, "kian", name="sitting_talking")
t_ = stand_up(KI, C.KIAN_UP, "kian", blend=8)
BAL_IN, BAL_OUT = V(1.8, Y1 - 0.45), V(1.85, Y1 + 0.55)
ki_path = [KS + V(0.3, 0.0), V(1.85, KS.y + 0.4), BAL_IN, BAL_OUT]
t_ = walk_path(KI, t_, ki_path)
KIAN_AT_DOOR = t_ - (BAL_OUT - BAL_IN).length / WALK
stand_idle(KI, t_, C.KIAN_TAP - 0.4, BAL_OUT, 0.0, name="breathing_idle", blend=8)
stand_idle(KI, C.KIAN_TAP - 0.4, C.KIAN_IN, BAL_OUT, 180.0, name="hands_forward_gesture", blend=8,
           turn=(C.KIAN_TAP - 0.4, C.KIAN_TAP + 0.1, 0.0))
t_ = walk_path(KI, C.KIAN_IN, list(reversed(ki_path)), speed=1.05)
stand_idle(KI, t_, 30.2, ki_path[0], 120.0, name="terrified", blend=8)
sit_down(KI, 30.2, "kian", blend=8)
sit(KI, 32.5, C.MORNING - 0.1, "kian", blend=8)
lie(KI, C.MORNING - 0.1, END, V(1.85, KY + 0.55), 90.0)

# --- Mom: east side (south seat); half stands for the door at 41.3; walks out to the morning at 83.4;
#     comes back from the kitchen with tea at 96.6
sit(MO, 0.0, C.MOM_UP, "mom")
t_ = stand_up(MO, C.MOM_UP, "mom", blend=6, upto=1.1)
sit_down(MO, t_, "mom", blend=6, frm=1.1)
sit(MO, t_ + 1.1, C.MOM_GO, "mom", blend=6)
t_ = stand_up(MO, C.MOM_GO, "mom", blend=6, speed=1.6)
MS = SEAT["mom"][0]
mo_path = [MS + V(0.3, 0.0), V(1.88, MS.y + 0.4), V(1.88, Y1 - 0.75), V(1.15, Y1 - 0.35), V(1.1, Y1 + 0.6)]
MOM_WALK = t_
t_ = walk_path(MO, t_, mo_path, speed=1.4)
stand_idle(MO, t_, 89.0, mo_path[-1], 0.0, blend=6)
KIT = [V(room.X0 - 1.4, sum(room.KIT_Y) / 2), V(room.X0 + 0.2, sum(room.KIT_Y) / 2 + 0.1), V(-1.05, -1.05)]
stand_idle(MO, 89.0, C.MOM_TRAY, KIT[0], -90.0, blend=0)
t_ = walk_path(MO, C.MOM_TRAY, KIT, speed=1.0, blend=4)
stand_idle(MO, t_, END, KIT[-1], -120.0, blend=8, turn=(t_, t_ + 0.6, -70.0))
MOM_STOP = t_

# floor sitting: lower each rig while sitting / rising (keys already on every frame from mocap.apply)
for w, ch in CH.items():
    fcz = [fc for fc in cast_fcurves(ch.rig) if fc.data_path == "location" and fc.array_index == 2][0]
    vals = []
    for f in FR:
        t = tof(f)
        dz = 0.0
        for a, b, z0, z1 in OFFS[w]:
            if a - 1e-6 <= t <= b + 1e-6:
                dz = z0 + (z1 - z0) * seg(t, a, b)
        vals.append((f, fcz.evaluate(f) + dz))
    for f, z in vals:
        ch.rig.location.z = z
        ch.rig.keyframe_insert("location", index=2, frame=f)

for o in MESHES:
    o.hide_viewport = not o["vis"]


# ------------------------------------------------------------------ the quilt pulled over each lap (hides the legs)
QM = bpy.data.materials["Quilt"]


def lap(who, spans):
    pos, facing = SEAT[who]
    a = math.radians(facing)
    fw = V(-math.sin(a), math.cos(a))
    o = P.sphere(tuple(pos + fw * 0.36 + V(0, 0, 0.05)), 1.0, QM, f"Lap quilt {who}", (0.34, 0.46, 0.19))
    o.rotation_euler = (0, 0, a)
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=1)
    for t0, t1 in spans:
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=max(1, fr(t0)))
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=fr(t1))
    return o


lap("me", [(0, END)])
lap("mahsa", [(0, C.MORNING)])
lap("arin", [(0, C.ARIN_DOOR + 0.5)])
lap("kian", [(0, C.KIAN_UP + 0.6), (31.6, C.MORNING)])
lap("mom", [(0, C.MOM_UP + 0.5), (C.MOM_UP + 1.8, C.MOM_GO + 0.5)])
# morning: the sleepers under a blanket
BLK = P.mat("Blanket", (0.55, 0.45, 0.35), 0.95)
for k_, (p, fc) in enumerate(LIES):
    a_ = math.radians(fc)
    fw_ = V(-math.sin(a_), math.cos(a_))
    o = P.sphere(tuple(p + fw_ * 0.3 + V(0, 0, 0.1)), 1.0, BLK, f"Blanket {k_}", (0.36, 0.62, 0.17))
    o.rotation_euler = (0, 0, a_)
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=1)
    o.hide_render = False
    o.keyframe_insert("hide_render", frame=fr(C.MORNING - 0.05))

# Mom is gone between the white light and the kitchen
for o in MO.objects:
    if o.type in ("MESH", "CURVE", "CURVES"):
        for t, v in ((0, False), (88.6, True), (C.MOM_TRAY - 0.2, False)):
            o.hide_render = v
            o.keyframe_insert("hide_render", frame=max(1, fr(t)))

# ------------------------------------------------------------------ my phone in my right hand
glow = P.emit("Phone glow", (0.5, 0.6, 0.85), 0.6)
phone = P.box((0, 0, 0), (0.075, 0.009, 0.15), P.mat("Phone body", (0.05, 0.05, 0.06), 0.3), "My phone", bevel=0.004)
scr = P.plane((0, -0.0052, 0), (0.066, 0.138), glow, rot=(math.radians(90), 0, 0), name="My phone screen")
scr.parent = phone
phone.rotation_mode = "QUATERNION"


def body_fwd(ch):
    v = ch.rig.matrix_world.to_3x3() @ Vector((0, -1, 0))
    v.z = 0
    return v.normalized() if v.length > 1e-4 else Vector((0, 1, 0))


def head_pos(ch):
    r = ch.rig
    return (r.matrix_world @ r.pose.bones["head"].matrix).translation + Vector((0, 0, 0.1))


def my_eye():
    hm = rig_me.matrix_world @ rig_me.pose.bones["head"].matrix
    return hm.translation + Vector((0, 0, 0.1)) + body_fwd(ME) * 0.14


def msg_k(t):
    u = 0.0
    for a, b, _, _ in C.MSGS:
        u = max(u, seg(t, a - 0.7, a - 0.1) * (1 - seg(t, b + 0.1, b + 0.7)))
    return u


def ear_k(t):
    a, b = C.CALL
    return seg(t, a - 0.6, a) * (1 - seg(t, b, b + 0.6))


tgt_h = P.empty("Phone hand target")
ik = rig_me.pose.bones["lowerarm_r"].constraints.new("IK")
ik.target, ik.chain_count = tgt_h, 2
for o in MESHES:
    o.hide_viewport = True
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    e = my_eye()
    fw = body_fwd(ME)
    side = Vector((fw.y, -fw.x, 0))             # to my right
    low = e + fw * 0.34 + side * 0.13 + Vector((0, 0, -0.5))
    read = e + fw * 0.27 + side * 0.03 + Vector((0, 0, -0.2))
    ear = e + side * 0.12 + fw * 0.0 + Vector((0, 0, -0.04))
    p = low.lerp(read, msg_k(t)).lerp(ear, ear_k(t))
    tgt_h.location = p
    tgt_h.keyframe_insert("location", frame=f)
for f in FR:
    sc.frame_set(f)
    hb = rig_me.pose.bones["hand_r"]
    h0, h1 = rig_me.matrix_world @ hb.head, rig_me.matrix_world @ hb.tail
    p = h1 + (h1 - h0).normalized() * 0.075 + Vector((0, 0, 0.035))
    q = (my_eye() - p).normalized().to_track_quat("-Y", "Z")
    phone.location, phone.rotation_quaternion = p, q
    phone.keyframe_insert("location", frame=f)
    phone.keyframe_insert("rotation_quaternion", frame=f)
for o in MESHES:
    o.hide_viewport = not o["vis"]
# the screen wakes with each message / the call
n_ = glow.node_tree.nodes["Emission"].inputs["Strength"]
for f in FR:
    t = tof(f)
    lit = max(msg_k(t), seg(t, C.CALL[0] - 0.8, C.CALL[0] - 0.3) * (1 - seg(t, C.CALL[0], C.CALL[0] + 0.4)))
    n_.default_value = 0.08 + 1.6 * lit
    n_.keyframe_insert("default_value", frame=f)
ph_light = bpy.data.objects.new("Phone light", bpy.data.lights.new("Phone light", "POINT"))
sc.collection.objects.link(ph_light)
ph_light.data.color, ph_light.data.shadow_soft_size = (0.7, 0.8, 1.0), 0.05
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    pl = phone.matrix_world.translation
    ph_light.location = pl + (my_eye() - pl).normalized() * 0.1
    ph_light.data.energy = 3.0 * msg_k(t)
    ph_light.keyframe_insert("location", frame=f)
    ph_light.data.keyframe_insert("energy", frame=f)

# Mom's tray in the morning: tea glasses, both hands on it
tray = P.empty("Tray")
TRM = P.mat("Tray metal", (0.75, 0.6, 0.3), 0.25, metal=0.9)
P.cyl((0, 0, 0), (0, 0, 0.015), 0.2, TRM, "Tray plate", 32).parent = tray
GL = P.glass("Tray glass")
TEA = P.mat("Tray tea", (0.55, 0.18, 0.04), 0.05, trans=0.6)
for k in range(5):
    a = k / 5 * 6.283
    x, y = 0.11 * math.cos(a), 0.11 * math.sin(a)
    P.cyl((x, y, 0.015), (x, y, 0.09), 0.022, GL, "Tray glass", 16).parent = tray
    P.cyl((x, y, 0.018), (x, y, 0.075), 0.019, TEA, "Tray tea", 16).parent = tray
tray.hide_render = True
for o in tray.children:
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=1)
    o.hide_render = False
    o.keyframe_insert("hide_render", frame=fr(C.MOM_TRAY - 0.2))
hl_t, hr_t = P.empty("Mom hand L"), P.empty("Mom hand R")
for side_, tg in (("l", hl_t), ("r", hr_t)):
    c = MO.rig.pose.bones[f"lowerarm_{side_}"].constraints.new("IK")
    c.target, c.chain_count = tg, 2
    for t, v in ((0, 0.0), (C.MOM_TRAY - 0.3, 0.0), (C.MOM_TRAY - 0.2, 1.0)):
        c.influence = v
        c.keyframe_insert("influence", frame=max(1, fr(t)))
for o in MESHES:
    o.hide_viewport = True
for f in range(max(F0, fr(C.MOM_TRAY - 0.4)), F1 + 1):
    sc.frame_set(f)
    hp = (MO.rig.matrix_world @ MO.rig.pose.bones["spine_03"].matrix).translation
    ul = MO.rig.matrix_world @ MO.rig.pose.bones["upperarm_l"].head
    ur = MO.rig.matrix_world @ MO.rig.pose.bones["upperarm_r"].head
    sd = Vector((ur.x - ul.x, ur.y - ul.y, 0)).normalized()
    fw = Vector((0, 0, 1)).cross(sd).normalized()
    if fw.dot(body_fwd(MO)) < -0.5:
        fw = -fw
    sd = Vector((fw.y, -fw.x, 0))
    c_ = hp + fw * 0.34 + Vector((0, 0, -0.22))
    tray.location = c_
    tray.rotation_euler = (0, 0, math.atan2(fw.y, fw.x))
    tray.keyframe_insert("location", frame=f)
    tray.keyframe_insert("rotation_euler", frame=f)
    hl_t.location, hr_t.location = c_ - sd * 0.2 + Vector((0, 0, 0.0)), c_ + sd * 0.2
    hl_t.keyframe_insert("location", frame=f)
    hr_t.keyframe_insert("location", frame=f)
for o in MESHES:
    o.hide_viewport = not o["vis"]

# Hafez: the book moves from the korsi into Mahsa's lap side while she reads (64 -> 74)
book = R["book"]
b0 = book.location.copy()
book_read = SEAT["mahsa"][0] + V(0.62, -0.05, room.KTOP + 0.02)
for t, p in ((0, b0), (63.6, b0), (64.6, book_read), (74.5, book_read)):
    book.location = p
    book.keyframe_insert("location", frame=fr(t))

# ------------------------------------------------------------------ the others' heads: they look at what matters
ME_H = lambda: my_eye()                                         # noqa: E731
DOOR = V(room.X0 + 0.05, sum(room.ENT_Y) / 2, 1.2)
BALC = V(1.4, Y1 + 0.5, 1.3)
CLK = room.CLOCK.copy()
KIAN_H = lambda: head_pos(KI)                                   # noqa: E731
MOM_H = lambda: head_pos(MO)                                    # noqa: E731
MH_H = lambda: head_pos(MH)                                     # noqa: E731
KORSI = V(0, KY, 0.5)
BOOK = lambda: book.matrix_world.translation.copy()             # noqa: E731
LOOKS = {
    "mahsa": [(0, ME_H), (3.4, (lambda: KORSI)), (5.1, (lambda: CLK)), (6.0, ME_H), (15.6, KIAN_H),
              (24.0, (lambda: BALC)), (28.0, KIAN_H), (33.0, (lambda: CLK)), (36.0, (lambda: DOOR)), (41.5, MOM_H),
              (43.0, ME_H), (47.0, (lambda: DOOR)), (57.8, (lambda: DOOR)), (62.4, ME_H), (64.8, BOOK), (73.3, KIAN_H),
              (77.8, MOM_H), (85.0, MOM_H), (89.0, None)],
    "arin": [(0, MH_H), (3.6, ME_H), (5.1, (lambda: CLK)), (6.5, ME_H), (15.6, KIAN_H), (24.0, (lambda: BALC)),
             (28.0, KIAN_H), (31.6, (lambda: CLK)), (36.0, (lambda: DOOR)), (41.5, MOM_H), (43.5, (lambda: DOOR)),
             (57.5, (lambda: DOOR)), (64.5, ME_H), (66.5, MH_H), (73.3, KIAN_H), (77.8, MOM_H), (85.0, MOM_H), (89.0, None)],
    "kian": [(0, MH_H), (3.6, ME_H), (5.1, (lambda: CLK)), (6.5, ME_H), (14.5, ME_H), (15.6, None), (27.0, ME_H),
             (31.6, (lambda: CLK)), (36.0, (lambda: DOOR)), (43.0, ME_H), (57.5, (lambda: DOOR)), (62.5, (lambda: BALC)),
             (66.5, MH_H), (73.3, (lambda: BALC)), (75.5, ME_H), (77.8, MOM_H), (89.0, None)],
    "mom": [(0, MH_H), (3.6, (lambda: KORSI)), (5.1, (lambda: CLK)), (6.5, ME_H), (14.6, KIAN_H), (28.0, KIAN_H),
            (31.6, (lambda: CLK)), (36.0, (lambda: DOOR)), (42.6, ME_H), (47.0, (lambda: DOOR)), (57.5, (lambda: DOOR)),
            (62.5, ME_H), (66.5, MH_H), (73.3, KIAN_H), (77.8, KIAN_H), (79.5, ME_H), (83.6, None),
            (C.MOM_TRAY, None), (MOM_STOP - 0.4, ME_H)],
}
NECK = {}
for w in LOOKS:
    ch = CH[w]
    tg = P.empty(f"{w} look target")
    for bone, infl in (("neck_01", 0.45), ("head", 1.0)):
        pb = ch.rig.pose.bones[bone]
        fwd = pb.bone.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0))
        ax = max((("TRACK_X", fwd.x), ("TRACK_NEGATIVE_X", -fwd.x), ("TRACK_Z", fwd.z), ("TRACK_NEGATIVE_Z", -fwd.z)),
                 key=lambda a_: a_[1])[0]
        c = pb.constraints.new("LOCKED_TRACK")
        c.target, c.lock_axis, c.track_axis, c.influence = tg, "LOCK_Y", ax, infl
        for t, v in ((0, 1.0), (C.MORNING - 0.3, 1.0), (C.MORNING - 0.1, 0.0)):
            if w == "mom":
                continue
            c.influence = v * infl
            c.keyframe_insert("influence", frame=max(1, fr(t)))
    NECK[w] = tg
for o in MESHES:
    o.hide_viewport = True
prev = {w: None for w in LOOKS}
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    for w, L in LOOKS.items():
        ch = CH[w]
        cur = None
        for a_, x in L:
            if t >= a_:
                cur = x
        hp = head_pos(ch)
        bf = body_fwd(ch)
        p = cur() if cur else None
        want = (p - hp) if p is not None else bf.copy()
        flat = Vector((want.x, want.y, 0))
        if flat.length < 1e-4:
            flat = bf.copy()
        ang = bf.xy.angle_signed(flat.xy)
        ang = max(-math.radians(75), min(math.radians(75), ang))
        c_, s_ = math.cos(-ang), math.sin(-ang)
        d = Vector((bf.x * c_ - bf.y * s_, bf.x * s_ + bf.y * c_, 0)).normalized()
        d.z = max(-0.5, min(0.5, want.normalized().z)) if p is not None else -0.05
        d = d if prev[w] is None else prev[w].lerp(d, 0.28).normalized()
        prev[w] = d
        NECK[w].location = hp + d * 2.0
        NECK[w].keyframe_insert("location", frame=f)
for o in MESHES:
    o.hide_viewport = not o["vis"]

# faces: worry, blinks, talking on their lines (placeholder until the user's recordings arrive)
WORRY = {"mahsa": [(0, 0.2), (5.0, 1.0), (24.0, 1.5), (36.0, 1.9), (64.0, 1.4), (78.0, 2.0), (90.0, 0.0)],
         "arin": [(0, 0.1), (5.0, 0.9), (31.6, 1.8), (57.0, 2.0), (66.0, 1.6), (78.0, 2.0), (90.0, 0.0)],
         "kian": [(0, 0.0), (5.0, 0.6), (22.0, 1.9), (32.0, 1.2), (73.0, 0.3), (90.0, 0.0)],
         "mom": [(0, 0.0), (5.0, 0.7), (36.0, 1.6), (62.0, 1.2), (78.0, 0.4), (96.0, 0.0)]}
SMILE = {"mom": [(0, 0.5), (5.0, 0.0), (78.0, 0.35), (83.0, 0.0), (98.0, 0.55)], "mahsa": [(0, 0.6), (4.5, 0.0)],
         "kian": [(0, 0.5), (5.0, 0.0), (14.5, 0.4), (16.0, 0.0), (73.4, 0.25)], "arin": [(0, 0.4), (5.0, 0.0)]}


def step(L, t):
    v = 0.0
    for a_, x in L:
        if t >= a_:
            v = x
    return v


for w in ("mahsa", "arin", "kian", "mom"):
    ch = CH[w]
    sk = ch.body.data.shape_keys
    for f in FR:
        t = tof(f)
        talking = any(a <= t <= b and who == w for a, b, who, _ in C.LINES)
        st = dict(t=t, seed=ch.seed, worry=step(WORRY[w], t), smile=step(SMILE.get(w, []), t), talking=talking,
                  zombie=0.0)
        if t >= C.MORNING and w != "mom":
            st["blink"] = 1.0
        for kname, val in anim.face(st).items():
            if kname in ch.keys:
                if t >= C.MORNING and w != "mom" and "blink" in kname.lower():
                    val = 1.0
                ch._put(sk, f'key_blocks["{kname}"].value', 0, f, max(0.0, min(1.0, val)))
    ch.flush()

# ------------------------------------------------------------------ the clock: 23:58 -> 23:59, stops; runs backwards to 23:40
def clock_min(t):
    m = 23 * 60 + 58 + seg(t, 0.0, 4.4)
    m -= 19 * seg(t, *C.CLOCK_BACK)
    if t >= C.MORNING:
        m = 7 * 60 + 10 + (t - C.MORNING) / 60
    return m


for f in FR:
    m = clock_min(tof(f))
    R["minute"].rotation_euler = (0, math.radians((m % 60) * 6), 0)
    R["hour"].rotation_euler = (0, math.radians(((m / 60) % 12) * 30), 0)
    R["minute"].keyframe_insert("rotation_euler", index=1, frame=f)
    R["hour"].keyframe_insert("rotation_euler", index=1, frame=f)

# ------------------------------------------------------------------ doors
pv0, pv1 = R["bal_panels"]
BW_ = (room.BAL[1] - room.BAL[0]) / 2
x1 = pv1.location.x
x0 = pv0.location.x


def k_slide(o, x_base, pts):
    for t, u in pts:
        o.location.x = x_base + u
        o.keyframe_insert("location", index=0, frame=max(1, fr(t)))


# Kian slides the outer panel open, it closes behind him by itself, he opens it to come back
k_slide(pv1, x1, [(0, 0), (KIAN_AT_DOOR - 0.6, 0), (KIAN_AT_DOOR, -0.8 * BW_), (C.KIAN_OUT + 0.6, -0.8 * BW_),
                  (C.KIAN_OUT + 1.6, 0), (C.KIAN_IN - 0.3, 0), (C.KIAN_IN + 0.3, -0.8 * BW_), (C.KIAN_IN + 2.0, -0.8 * BW_),
                  (C.KIAN_IN + 2.8, 0)])
# Mom slides the inner panel open: white light
k_slide(pv0, x0, [(0, 0), (C.WHITE[0] - 0.7, 0), (C.WHITE[0], 0.75 * BW_)])
# front door: handle turns, the door cracks open, Arin slams it shut
door, hnd = R["door"], R["handle"]
for t, a in ((0, 0), (C.HANDLE[0], 0), (C.HANDLE[0] + 0.35, -38), (C.HANDLE[0] + 0.8, -5), (C.HANDLE[0] + 1.2, -40),
             (C.HANDLE[1], -40), (C.HANDLE[1] + 0.25, 0)):
    hnd.rotation_euler.x = math.radians(a)
    hnd.keyframe_insert("rotation_euler", index=0, frame=max(1, fr(t)))
for t, a in ((0, 0), (C.HANDLE[1] - 0.3, 0), (C.HANDLE[1] + 0.4, 9), (ARIN_PUSH - 0.4, 12), (ARIN_PUSH + 0.15, 0)):
    door.rotation_euler.z = math.radians(a)
    door.keyframe_insert("rotation_euler", index=2, frame=max(1, fr(t)))

# ------------------------------------------------------------------ lights
lamp_s = R["lamp_mat"].node_tree.nodes["Emission"].inputs["Strength"]
for f in FR:
    t = tof(f)
    on = 1.0 if t < C.POWER_CUT - 0.5 else (0.0 if t >= C.POWER_CUT else (1.0 if int(t * 14) % 3 else 0.15))
    R["lamp"].data.energy = 260 * on
    lamp_s.default_value = 4.0 * on
    R["lamp"].data.keyframe_insert("energy", frame=f)
    lamp_s.keyframe_insert("default_value", frame=f)
# candles: flicker; go out one by one 59-62; nothing at dawn
CAND_OUT = [C.CANDLES_OUT[0] + k * (C.CANDLES_OUT[1] - C.CANDLES_OUT[0]) / 4 for k in range(5)]
for k, (fl, L, base) in enumerate(R["candles"]):
    e0 = L.data.energy
    for f in FR:
        t = tof(f)
        u = 1.0 - seg(t, CAND_OUT[k], CAND_OUT[k] + 0.25)
        fl_ = 0.82 + 0.1 * math.sin(t * 13.1 + k * 2.1) + 0.08 * math.sin(t * 31.7 + k * 5.3)
        if CAND_OUT[k] - 1.2 < t < CAND_OUT[k]:
            fl_ *= 0.55 + 0.45 * abs(math.sin(t * 40 + k))           # the flame fights before it dies
        L.data.energy = e0 * fl_ * u
        L.data.keyframe_insert("energy", frame=f)
        fl.scale = (1.0, 1.0, max(0.001, (0.8 + 0.25 * fl_) * u))
        fl.keyframe_insert("scale", frame=f)
# moonlight and a cold fill after the cut; morning: white wall of light, then a grey winter morning
white_s = R["white"].active_material.node_tree.nodes["Emission"].inputs["Strength"]
bg = R["world"].node_tree.nodes["Background"].inputs[1]
for t, moon, fill, white, morn, wb in ((0, 6, 2, 0, 0, 0.6), (C.POWER_CUT, 25, 6, 0, 0, 1.0),
                                        (C.CANDLES_OUT[1], 45, 22, 0, 0, 1.4), (C.WHITE[0], 45, 22, 0, 0, 1.4),
                                        (C.WHITE[0] + 0.8, 0, 0, 60, 0, 1.0), (C.WHITE[1] - 0.4, 0, 0, 60, 0, 1.0),
                                        (C.MORNING, 0, 4, 1.5, 350, 6.0), (END, 0, 4, 1.5, 350, 6.0)):
    R["moon"].data.energy, R["fill"].data.energy, white_s.default_value = moon, fill, white
    R["morning"].data.energy, bg.default_value = morn, wb
    for o in (R["moon"], R["fill"], R["morning"]):
        o.data.keyframe_insert("energy", frame=max(1, fr(t)))
    white_s.keyframe_insert("default_value", frame=max(1, fr(t)))
    bg.keyframe_insert("default_value", frame=max(1, fr(t)))
R["kitchen_light"].data.energy = 0
R["kitchen_light"].data.keyframe_insert("energy", frame=1)
R["kitchen_light"].data.energy = 80
R["kitchen_light"].data.keyframe_insert("energy", frame=fr(C.MORNING))
for o, show in ((R["view_night"], (0, C.WHITE[0] + 0.5)), (R["view_morning"], (C.WHITE[0] + 0.5, END + 1)),
                (R["white"], (C.WHITE[0], C.MORNING))):      # the white wall only while it glows (else it is a black sheet)
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=1)
    o.hide_render = False
    o.keyframe_insert("hide_render", frame=max(1, fr(show[0])))
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=fr(show[1]))

# ------------------------------------------------------------------ me: no head in my own eyes; hidden while I lie asleep
_md = ME.body.modifiers.new("Hide my head", "MASK")
_md.vertex_group, _md.invert_vertex_group, _md.threshold = "head", True, 0.35
ASLEEP = (C.MORNING, C.MORNING + 1.9)
for o in ME.objects:
    if o.type in ("MESH", "CURVE", "CURVES"):
        for t, v in ((0, False), (C.WHITE[1] - 0.3, True), (ASLEEP[1] + 0.2, False)):
            o.hide_render = v
            o.keyframe_insert("hide_render", frame=max(1, fr(t)))
for o in (phone, scr):
    for t, v in ((0, False), (C.WHITE[1] - 0.3, True), (ASLEEP[1] + 0.2, False)):
        o.hide_render = v
        o.keyframe_insert("hide_render", frame=max(1, fr(t)))

# ------------------------------------------------------------------ POV camera
def P_(v):
    return lambda: v


PH = lambda: phone.matrix_world.translation.copy()              # noqa: E731
H = {w: (lambda ch=ch: head_pos(ch) + Vector((0, 0, -0.06))) for w, ch in CH.items()}
DOOR_H = V(room.X0 + 0.07, room.ENT_Y[0] + 0.12, 1.0)
CANDLES = V(0.0, KY, 0.55)
CAM = [(0.0, P_(V(0, KY + 0.2, 0.62)), 0.12), (0.9, H["mahsa"], 0.3), (3.3, P_(CANDLES), 0.2), (4.0, P_(CLK), 0.3),
       (5.6, P_(V(0, KY + 0.6, 0.9)), 0.15), (6.0, PH, 0.35), (10.7, H["arin"], 0.3), (12.4, H["mahsa"], 0.25),
       (14.4, H["kian"], 0.35), (17.1, H["mom"], 0.4), (18.3, H["kian"], 0.3), (21.0, P_(BALC + V(0.4, 0.4, -0.1)), 0.2),
       (24.2, H["kian"], 0.4), (30.8, PH, 0.35), (33.4, P_(CLK), 0.35), (35.8, P_(DOOR), 0.25),
       (40.9, H["mom"], 0.35), (41.8, PH, 0.35), (46.4, P_(DOOR), 0.15), (49.5, H["mom"], 0.2), (51.0, H["arin"], 0.2),
       (52.6, P_(DOOR), 0.2), (55.4, P_(DOOR_H), 0.25), (57.5, H["arin"], 0.4), (59.2, P_(CANDLES), 0.3),
       (61.2, P_(DOOR), 0.2), (61.8, PH, 0.35), (65.9, H["mahsa"], 0.3), (69.0, BOOK, 0.15), (70.5, H["mahsa"], 0.2),
       (73.3, H["kian"], 0.35), (75.6, P_(BALC), 0.2), (77.7, H["mom"], 0.35), (83.6, H["mom"], 0.3),
       (87.4, P_(BALC + V(-0.3, 0, -0.2)), 0.3), (C.MORNING, P_(V(0.6, Y1, 2.4)), 0.5),
       (C.MORNING + 1.2, P_(BALC), 0.08), (ASLEEP[1] - 0.2, P_(V(-0.6, KY + 1.5, 0.3)), 0.12), (91.6, PH, 0.3),
       (96.3, P_(V(room.X0, sum(room.KIT_Y) / 2, 1.3)), 0.3), (97.4, H["mom"], 0.35)]
LENS = [(0, 28.0), (55.2, 28.0), (56.0, 35.0), (57.4, 28.0)]
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.lens, cam.data.sensor_width, cam.data.clip_start = 28, 36, 0.04
for t, l_ in LENS:
    cam.data.lens = l_
    cam.data.keyframe_insert("lens", frame=max(1, fr(t)))
LIE_EYE = V(-0.35, KY - 1.6, 0.22)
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
    if t >= C.WHITE[1] - 0.3:                  # waking on the floor, then sitting up
        eye = LIE_EYE.lerp(eye, seg(t, ASLEEP[0] + 0.6, ASLEEP[1]))
    eye = eye + Vector((0.004 * math.sin(t * 1.7), 0.003 * math.sin(t * 2.3 + 1), 0.004 * math.sin(t * 1.3 + 2)))
    want = (cur() - eye).normalized()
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

sc.render.resolution_x, sc.render.resolution_y = 540, 960
# ------------------------------------------------------------------ the phone screen in the picture (for post: the UI is drawn on it)
from bpy_extras.object_utils import world_to_camera_view   # noqa: E402
import json   # noqa: E402
SCR = [Vector((-0.033, -0.0053, 0.069)), Vector((0.033, -0.0053, 0.069)), Vector((0.033, -0.0053, -0.069)),
       Vector((-0.033, -0.0053, -0.069))]                      # top-left, top-right, bottom-right, bottom-left
corners = {}
for o in MESHES:
    o.hide_viewport = True
for f in FR:
    sc.frame_set(f)
    if phone.hide_render:
        continue
    M = phone.matrix_world
    pts = [world_to_camera_view(sc, cam, M @ v) for v in SCR]
    n = (M.to_3x3() @ Vector((0, -1, 0))).normalized()
    facing = n.dot((cam.matrix_world.translation - M.translation).normalized())
    if facing > 0.2 and all(p.z > 0 for p in pts) and any(0 < p.x < 1 and 0 < p.y < 1 for p in pts):
        corners[f] = [(round(p.x, 5), round(1 - p.y, 5)) for p in pts]
for o in MESHES:
    o.hide_viewport = not o["vis"]
if F0 == 1:
    with open(os.path.join(HERE, "screen_corners.json"), "w") as fh:
        json.dump(corners, fh)

# ------------------------------------------------------------------ render settings, stills, save
sc.frame_set(F0)
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.use_persistent_data = True
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for tt in [float(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(fr(tt))
        sc.render.filepath = os.path.join(HERE, "test", f"s_{tt:06.2f}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "film.blend"), compress=True)
print("FILM DONE", F0, F1, flush=True)
