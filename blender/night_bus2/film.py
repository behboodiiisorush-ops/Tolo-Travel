"""«قانون‌ها — اتوبوس شب ۲» — ~112 s, first-person POV of «من». Same coach as part 1 (../night_bus/bus_set.py),
now parked in the dark with only Mahsa and me. Story / times: captions_full.py. Cast: cast_bus2.blend (build_cast.py).
    ../cast/bpy.sh film.py --still 3,16.5,40          test stills (seconds) -> test/s_<t>.png  (540x960)
    ../cast/bpy.sh film.py --save                     -> film.blend (packed; render_range.py renders it)
"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
NB = os.path.join(HERE, "..", "night_bus")
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, NB)
sys.path.insert(0, HERE)
args = sys.argv
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_bus2.blend"))
import mocap              # noqa: E402
import props as P         # noqa: E402
import anim               # noqa: E402
import cast               # noqa: E402
import lipsync            # noqa: E402
import bus_set as B       # noqa: E402
import captions_full as C  # noqa: E402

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


CLIP = {}


def clip(name):
    if name not in CLIP:
        CLIP[name] = mocap.load(os.path.join(MOC, name + ".fbx"))
    return CLIP[name]


# ------------------------------------------------------------------ set: the same coach, parked, nobody else
SET = B.build()
for o in list(B.OUT):
    if o.name.startswith(("Police car", "Tree")):          # the fake checkpoint is far behind us now
        B.OUT.remove(o)
        bpy.data.objects.remove(o, do_unlink=True)

# ------------------------------------------------------------------ characters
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
                m.levels, m.render_levels = 0, 1
ME, MH = CH["me"], CH["mahsa"]
for o in list(ME.objects):                     # my own head / hair / brows are never seen
    if o.type in ("MESH", "CURVE") and o is not ME.body and not any(
            s_ in o.name.lower() for s_ in ("sweater", "trousers", "sneaker")):
        bpy.data.objects.remove(o, do_unlink=True)
ME.objects = objects_of(ME.rig)
rig_me = ME.rig


def seat_pos(x, row, dy=0.14):
    return Vector((x, B.ROWS[row] + dy, 0))


WALK = 1.15
STAND = 2.3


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
    if o:
        a, b = o
        mocap.apply(ch, clip("sit_to_stand"), start=a, length=b - a + 1, offset=tuple(pos), facing=facing,
                    src_from=tof(a) - t0, blend=blend)


def sit_down(ch, t0, pos, facing=180.0, blend=6):
    """sit_to_stand played backwards: from standing in front of the seat down onto it."""
    o = overl(t0, t0 + STAND)
    if o:
        a, b = o
        mocap.apply(ch, clip("sit_to_stand"), start=a, length=b - a + 1, offset=tuple(pos), facing=facing,
                    src_from=2.3 - (tof(a) - t0), speed=-1.0, blend=blend)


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


def stand_idle(ch, t0, t1, pos, facing, name="breathing_idle", blend=6, turn=None, loop=True):
    o = overl(t0, t1)
    if not o:
        return
    a, b = o
    if turn:
        ta, tb, f0_ = turn
        place = lambda j: (tuple(pos), f0_ + (facing - f0_) * seg(tof(a + j), ta, tb))   # noqa: E731
        mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=tof(a) - t0, loop=loop, in_place=True,
                    place=place, blend=blend)
    else:
        mocap.apply(ch, clip(name), start=a, length=b - a + 1, offset=tuple(pos), facing=facing,
                    src_from=tof(a) - t0, loop=loop, blend=blend)


MESHES = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o.parent is not None]
for o in MESHES:
    o["vis"] = int(not o.hide_viewport)
    o.hide_viewport = True
print("KEYING bodies", flush=True)

# --- me: row 5 -> walk to the back -> bend down by the back seat (the taped phone) -> sit on the back seat -> get off
ME_SEAT = seat_pos(B.R1_X, 5)
BACK_R1, BACK_L = seat_pos(B.R1_X, 9), seat_pos(B.LEFT_X, 9)
PICK_AT = Vector((-0.12, B.ROWS[9], 0))          # facing +X: the hand reaches the side of the back seat's base
T_LOW = C.PICK + 2.25                             # the hand is lowest: the phone comes off
sit(ME, 0.0, C.ME_STAND, ME_SEAT)
stand_up(ME, C.ME_STAND, ME_SEAT, blend=8)
me_path = [ME_SEAT + Vector((0, -0.32, 0)), Vector((B.AISLE_X, ME_SEAT.y - 0.32, 0)),
           Vector((B.AISLE_X, PICK_AT.y - 0.05, 0)), PICK_AT]
walk_path(ME, C.ME_WALK, me_path, speed=1.25)
stand_idle(ME, C.PICK, 20.2, PICK_AT, -90.0, name="picking_up", loop=False, blend=8)
stand_idle(ME, 20.2, C.SIT_DOWN[0], PICK_AT, 180.0, name="nervously_look_around", blend=10,
           turn=(20.2, 21.0, -90.0))
walk_path(ME, C.SIT_DOWN[0], [PICK_AT, Vector((PICK_AT.x, 10.95, 0)), Vector((B.R1_X, 10.98, 0)),
                              BACK_R1 + Vector((0, -0.3, 0))], speed=1.2)
sit_down(ME, C.SIT_DOWN[1], BACK_R1, blend=8)
sit(ME, C.SIT_DOWN[1] + STAND, C.ME_UP, BACK_R1, blend=8)
stand_up(ME, C.ME_UP, BACK_R1, blend=8)
OUT_ME = Vector((2.0, B.ROWS[B.MID_ROW] - 0.1, 0))
ME_EXIT = [BACK_R1 + Vector((0, -0.32, 0)), Vector((B.AISLE_X, 10.98, 0)), Vector((B.AISLE_X, B.ROWS[B.MID_ROW], 0)),
           Vector((1.25, B.ROWS[B.MID_ROW], 0)), OUT_ME]
me_out = walk_path(ME, C.ME_UP + STAND, ME_EXIT)
stand_idle(ME, me_out, C.FILM_END + 0.5, OUT_ME, -80.0, blend=8)

# --- Mahsa: row 4 turned to me -> follows me to the back -> stands in the aisle -> sits across the aisle -> goes first
MH_SEAT = seat_pos(B.LEFT_X, 5)                   # across the aisle from me
MH_STANDS = Vector((B.AISLE_X, 10.15, 0))
sit(MH, 0.0, 7.8, MH_SEAT, facing=-125.0, name="sitting_talking")
sit(MH, 7.8, C.MAHSA_STAND, MH_SEAT, facing=180.0, blend=8, turn=(7.8, 8.5, -125.0))
stand_up(MH, C.MAHSA_STAND, MH_SEAT, facing=180.0, blend=10)  # turns back first (blend)
mh_path = [MH_SEAT + Vector((0, -0.32, 0)), Vector((B.AISLE_X, MH_SEAT.y - 0.32, 0)), MH_STANDS]
mh_arr = walk_path(MH, C.MAHSA_WALK, mh_path)
stand_idle(MH, mh_arr, C.MAHSA_SIT[0], MH_STANDS, 0.0, name="nervously_look_around", blend=8)
walk_path(MH, C.MAHSA_SIT[0], [MH_STANDS, Vector((B.AISLE_X, 10.98, 0)), BACK_L + Vector((0, -0.3, 0))])
sit_down(MH, C.MAHSA_SIT[1], BACK_L, blend=8)
TALK_F = -125.0                                    # turned on her seat towards me (I am to her right)
t_ = C.MAHSA_SIT[1] + STAND
sit(MH, t_, C.MAHSA_UP, BACK_L, facing=TALK_F, name="sitting_talking", blend=8, turn=(t_, t_ + 0.8, 180.0))
stand_up(MH, C.MAHSA_UP, BACK_L, blend=8)
OUT_MH = Vector((2.9, B.ROWS[B.MID_ROW] - 0.7, 0))
mh_out = walk_path(MH, C.MAHSA_UP + STAND, [BACK_L + Vector((0, -0.32, 0)), Vector((B.AISLE_X, 10.98, 0)),
                                             Vector((B.AISLE_X, B.ROWS[B.MID_ROW], 0)),
                                             Vector((1.25, B.ROWS[B.MID_ROW], 0)), OUT_MH])
stand_idle(MH, mh_out, C.FILM_END + 0.5, OUT_MH, -100.0, name="nervously_look_around", blend=8)

# stepping down off the bus onto the road (0.55 m lower) once past the door
for ch in (ME, MH):
    fcs = {fc.array_index: fc for fc in cast_fcurves(ch.rig) if fc.data_path == "location"}
    for f in range(max(F0, fr(C.MAHSA_UP)), F1 + 1):
        x, z = fcs[0].evaluate(f), fcs[2].evaluate(f)
        ch.rig.location.z = z - 0.55 * seg(x, 1.2, 1.75)
        ch.rig.keyframe_insert("location", index=2, frame=f)

for o in MESHES:
    o.hide_viewport = not o["vis"]

# ------------------------------------------------------------------ props: Kian's taped phone, my phone
sc.frame_set(fr(T_LOW))
hb = rig_me.pose.bones["hand_r"]
LOW = rig_me.matrix_world @ hb.tail
print("hand lowest at", tuple(round(v, 2) for v in LOW), flush=True)
TAPED = Vector((B.R1_X - 0.155, LOW.y, max(0.1, min(0.24, LOW.z))))     # side face of the back seat's base
glow_k = P.emit("Kian screen", (0.35, 0.45, 0.75), 0.0)
kphone = P.box((0, 0, 0), (0.075, 0.009, 0.15), P.mat("Kian phone body", (0.12, 0.03, 0.04), 0.3), "Kian phone",
               bevel=0.004)
kscr = P.plane((0, -0.0052, 0), (0.066, 0.138), glow_k, rot=(math.radians(90), 0, 0), name="Kian phone screen")
kscr.parent = kphone
tape_m = P.mat("Tape", (0.55, 0.52, 0.45), 0.6)
tapes = []
for k_, zz in enumerate((-0.045, 0.045)):
    tp = P.box((0, 0.006, zz), (0.11, 0.004, 0.03), tape_m, f"Tape {k_}")
    tp.rotation_euler = (0, math.radians(8 if k_ else -6), 0)
    tp.parent = kphone
    tapes.append(tp)
kphone.rotation_mode = "QUATERNION"

glow = P.emit("Phone glow", (0.5, 0.6, 0.85), 0.8)
phone = P.box((0, 0, 0), (0.075, 0.009, 0.15), P.mat("Phone body", (0.05, 0.05, 0.06), 0.3), "My phone", bevel=0.004)
scr = P.plane((0, -0.0052, 0), (0.066, 0.138), glow, rot=(math.radians(90), 0, 0), name="My phone screen")
scr.parent = phone
phone.rotation_mode = "QUATERNION"


def my_eye():
    hm = rig_me.matrix_world @ rig_me.pose.bones["head"].matrix
    return hm.translation + Vector((0, 0, 0.1)) + body_fwd(ME) * 0.16      # in front of my face: never inside my neck


def body_fwd(ch):
    v = ch.rig.matrix_world.to_3x3() @ Vector((0, -1, 0))
    v.z = 0
    return v.normalized() if v.length > 1e-4 else Vector((0, -1, 0))


def head_pos(ch):
    r = ch.rig
    return (r.matrix_world @ r.pose.bones["head"].matrix).translation + Vector((0, 0, 0.1))


def which(t):
    cur = None
    for a_, w in C.SWAP:
        if t >= a_:
            cur = w
    return cur


# right hand: the clip until the phone is off the seat, then IK holds a phone in front of my eyes / at my ear
tgt_h = P.empty("Phone hand target")
ik = rig_me.pose.bones["lowerarm_r"].constraints.new("IK")
ik.target, ik.chain_count = tgt_h, 2
IKK = [(0, 0.0), (T_LOW + 0.9, 0.0), (T_LOW + 1.8, 1.0), (C.ME_UP - 0.3, 1.0), (C.ME_UP + 0.4, 0.6)]
for t, v in IKK:
    ik.influence = v
    ik.keyframe_insert("influence", frame=fr(t))


def ear_k(t):
    u = 0.0
    for a, b, c, d in C.EAR:
        u = max(u, seg(t, a, b) * (1 - seg(t, c, d)))
    return u


for o in MESHES:
    o.hide_viewport = True
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    e = my_eye()
    fw = body_fwd(ME)
    side = Vector((-fw.y, fw.x, 0))             # to my right
    hold = e + fw * 0.32 + side * 0.05 + Vector((0, 0, -0.26))
    if t > C.ME_UP:                             # walking out: the phone torch held lower, pointing ahead
        hold = e + fw * 0.36 + side * 0.12 + Vector((0, 0, -0.4))
    ear = e + side * 0.13 + fw * 0.02 + Vector((0, 0, -0.03))
    tgt_h.location = hold.lerp(ear, ear_k(t))
    tgt_h.keyframe_insert("location", frame=f)
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    hb = rig_me.pose.bones["hand_r"]
    h0, h1 = rig_me.matrix_world @ hb.head, rig_me.matrix_world @ hb.tail
    p = h1 + (h1 - h0).normalized() * 0.05 + Vector((0, 0, 0.03))
    q = (my_eye() - p).normalized().to_track_quat("-Y", "Z")
    w = which(t)
    in_hand = t >= T_LOW
    if t > C.ME_UP + 0.5:                       # torch: the back of the phone faces the road
        q = (body_fwd(ME) * -1).to_track_quat("-Y", "Z")
    # Kian's phone: taped to the seat until my hand pulls it off, in my hand until I swap phones
    if not in_hand:
        kphone.location = TAPED
        kphone.rotation_quaternion = Vector((-1, 0, 0)).to_track_quat("-Y", "Z")
    else:
        kphone.location, kphone.rotation_quaternion = p, q
    phone.location, phone.rotation_quaternion = p, q
    kphone.keyframe_insert("location", frame=f)
    kphone.keyframe_insert("rotation_quaternion", frame=f)
    phone.keyframe_insert("location", frame=f)
    phone.keyframe_insert("rotation_quaternion", frame=f)
    kv = (not in_hand) or w in (None, "kian")
    mv = in_hand and w == "mine"
    for o in [kphone, kscr]:
        o.hide_render = not kv
        o.keyframe_insert("hide_render", frame=f)
    for o in tapes:                               # the tape stays on the seat once the phone is pulled off
        o.hide_render = in_hand
        o.keyframe_insert("hide_render", frame=f)
    for o in (phone, scr):
        o.hide_render = not mv
        o.keyframe_insert("hide_render", frame=f)
# Kian's screen wakes up when I pick it up; dark again in the pocket
for t, v in ((0, 0.0), (14.8, 0.0), (15.1, 0.9), (T_LOW, 0.9), (T_LOW + 0.8, 0.7), (C.SWAP[0][0], 0.7), (83.9, 0.7)):
    n_ = glow_k.node_tree.nodes["Emission"].inputs["Strength"]
    n_.default_value = v
    n_.keyframe_insert("default_value", frame=fr(t))
# the tape stays where it was: a copy left on the seat base
tape_left = []
for k_, tp in enumerate(tapes):
    c = P.box(tuple(TAPED + Vector((0.006, 0, (-0.045, 0.045)[k_]))), (0.004, 0.11, 0.03), tape_m, f"Tape left {k_}")
    c.rotation_euler = (math.radians(-8 if k_ else 6), 0, 0)
    c.hide_render = True
    c.keyframe_insert("hide_render", frame=1)
    c.hide_render = False
    c.keyframe_insert("hide_render", frame=fr(T_LOW))

# the taped phone lights up the floor while Kian's recording plays from it
tl = bpy.data.objects.new("Taped light", bpy.data.lights.new("Taped light", "POINT"))
sc.collection.objects.link(tl)
tl.data.color, tl.data.shadow_soft_size = (0.5, 0.6, 1.0), 0.03
tl.location = TAPED + Vector((-0.08, 0, 0.02))
for t, v in ((0, 0.0), (14.8, 0.0), (15.1, 2.5), (T_LOW, 2.5), (T_LOW + 0.3, 0.0)):
    tl.data.energy = v
    tl.data.keyframe_insert("energy", frame=fr(t))

# phone light on my face / the phones; a torch at the end
ph_light = bpy.data.objects.new("Phone light", bpy.data.lights.new("Phone light", "POINT"))
sc.collection.objects.link(ph_light)
ph_light.data.color, ph_light.data.shadow_soft_size = (0.7, 0.8, 1.0), 0.05
torch = bpy.data.objects.new("Phone torch", bpy.data.lights.new("Phone torch", "SPOT"))
sc.collection.objects.link(torch)
torch.data.spot_size, torch.data.spot_blend, torch.data.color = math.radians(60), 0.6, (1.0, 0.96, 0.88)
torch.data.shadow_soft_size = 0.02
torch.rotation_mode = "QUATERNION"
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    src = phone if which(t) == "mine" and t >= T_LOW else kphone
    pl = src.matrix_world.translation
    ph_light.location = pl + (my_eye() - pl).normalized() * 0.1
    lit = any(a - 0.2 <= t <= b + 0.6 for a, b, _, _ in C.PHONE) or (C.CALL[0] <= t <= C.CALL[0] + 3) or \
        (C.CALL_BACK[0] <= t <= C.CALL_BACK[1] + 0.5) or (C.PHOTO[0] - 0.5 <= t <= C.PHOTO[1] + 0.3)
    base = 0.0 if t < T_LOW + 0.7 else (4.0 if lit else 1.6)
    ph_light.data.energy = base * (1 - 0.85 * ear_k(t))
    ph_light.keyframe_insert("location", frame=f)
    ph_light.data.keyframe_insert("energy", frame=f)
    fw = body_fwd(ME)
    torch.location = phone.matrix_world.translation + fw * 0.02
    aim = head_pos(MH) + Vector((0, 0, -0.9)) if t > C.DOOR_OPEN + 1.0 else my_eye() + fw * 4.0 + Vector((0, 0, -1.6))
    torch.rotation_quaternion = (aim - torch.location).normalized().to_track_quat("-Z", "Y")
    torch.data.energy = 450.0 * seg(t, C.DOOR_OPEN + 1.5, C.DOOR_OPEN + 2.0)
    torch.keyframe_insert("location", frame=f)
    torch.keyframe_insert("rotation_quaternion", frame=f)
    torch.data.keyframe_insert("energy", frame=f)

# ------------------------------------------------------------------ the real patrol car: far right, lights flashing
pc = P.empty("Patrol")
pcar_m = P.mat("Patrol body", (0.8, 0.82, 0.86), 0.4)
P.box((0, 0, 0.45), (1.8, 4.2, 0.6), pcar_m, "Patrol body", bevel=0.08).parent = pc
P.box((0, -0.2, 0.98), (1.6, 2.0, 0.5), P.mat("Patrol glass", (0.03, 0.03, 0.05), 0.2), "Patrol cabin", bevel=0.08).parent = pc
redm, bluem = P.emit("Patrol red", (1.0, 0.1, 0.1), 0.0), P.emit("Patrol blue", (0.1, 0.3, 1.0), 0.0)
P.box((-0.35, -0.2, 1.3), (0.6, 0.25, 0.12), redm, "Patrol bar red").parent = pc
P.box((0.35, -0.2, 1.3), (0.6, 0.25, 0.12), bluem, "Patrol bar blue").parent = pc
hl = P.emit("Patrol headlight", (1.0, 0.95, 0.85), 12.0)
for s in (-1, 1):
    P.box((s * 0.6, 2.1, 0.55), (0.3, 0.04, 0.12), hl, "Patrol headlamp").parent = pc
lr = bpy.data.objects.new("Patrol light red", bpy.data.lights.new("Patrol light red", "POINT"))
lb = bpy.data.objects.new("Patrol light blue", bpy.data.lights.new("Patrol light blue", "POINT"))
for l_, col in ((lr, (1.0, 0.1, 0.08)), (lb, (0.12, 0.3, 1.0))):
    sc.collection.objects.link(l_)
    l_.data.color, l_.data.shadow_soft_size = col, 0.2
    l_.parent = pc
lr.location, lb.location = (-0.35, -0.2, 1.6), (0.35, -0.2, 1.6)
beam = bpy.data.objects.new("Patrol beams", bpy.data.lights.new("Patrol beams", "SPOT"))
sc.collection.objects.link(beam)
beam.data.spot_size, beam.data.spot_blend, beam.data.color = math.radians(40), 0.5, (1.0, 0.95, 0.85)
beam.parent = pc
beam.location = (0, 2.3, 0.6)
beam.rotation_euler = (math.radians(-90), 0, 0)
# in the coach: red / blue washes through the right windows while the car is near
red_in = P.area_light((1.6, 8.0, 1.4), (-1.0, 8.0, 1.0), 0, 3.0, (1.0, 0.12, 0.1), name="Wash red")
blue_in = P.area_light((1.6, 10.0, 1.4), (-1.0, 10.0, 1.0), 0, 3.0, (0.15, 0.3, 1.0), name="Wash blue")
PX = 9.0
for f in FR:
    t = tof(f)
    u = (t - C.PATROL[0]) / (C.PATROL[1] - C.PATROL[0])
    y = -12.0 + 88.0 * u
    pc.location = (PX, y, -0.55)
    pc.keyframe_insert("location", frame=f)
    vis = -0.05 <= u <= 1.05
    for o in pc.children:
        if o.type == "MESH":
            o.hide_render = not vis
            o.keyframe_insert("hide_render", frame=f)
    on = int(t / 0.3) % 2
    near = max(0.0, 1.0 - abs(y - 9.0) / 30.0) if vis else 0.0
    lr.data.energy = (6000 if on else 200) * vis
    lb.data.energy = (200 if on else 6000) * vis
    beam.data.energy = 4000 * vis
    red_in.data.energy = (220 if on else 15) * near ** 1.5
    blue_in.data.energy = (15 if on else 220) * near ** 1.5
    for l_ in (lr, lb, beam, red_in, blue_in):
        l_.data.keyframe_insert("energy", frame=f)
    for m_, a_ in ((redm, on), (bluem, 1 - on)):
        st_ = m_.node_tree.nodes["Emission"].inputs["Strength"]
        st_.default_value = (16 if a_ else 0.4) * vis
        st_.keyframe_insert("default_value", frame=f)

# middle door folds open before we get off
for k_, o in enumerate(SET["doors"]["mid"]):
    for f in FR:
        u = seg(tof(f), C.DOOR_OPEN, C.DOOR_OPEN + 0.8)
        o.location = (B.BW / 2 + 0.03 + 0.12 * u, o.location.y, 1.0)
        o.scale = (1.0, 1.0 - 0.75 * u, 1.0)
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("scale", frame=f)

# ------------------------------------------------------------------ Mahsa's neck: she looks at what she looks at
tgt_n = P.empty("Mahsa neck target")
for bone, infl in (("neck_01", 0.45), ("head", 1.0)):
    pb = MH.rig.pose.bones[bone]
    fwd = pb.bone.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0))
    ax = max((("TRACK_X", fwd.x), ("TRACK_NEGATIVE_X", -fwd.x), ("TRACK_Z", fwd.z), ("TRACK_NEGATIVE_Z", -fwd.z)),
             key=lambda a_: a_[1])[0]
    c = pb.constraints.new("LOCKED_TRACK")
    c.target, c.lock_axis, c.track_axis, c.influence = tgt_n, "LOCK_Y", ax, infl


REAR = Vector((0.0, 13.6, 0.9))
UNDER = Vector((TAPED.x, TAPED.y, 0.12))
OUT_R = Vector((6.0, 9.0, 0.8))
ROAD = Vector((5.0, 6.5, -0.3))
FRONT = Vector((-0.3, -1.0, 1.2))


def P_(v):
    return lambda: v


ME_H = lambda: my_eye()               # noqa: E731
KPH = lambda: kphone.matrix_world.translation.copy()    # noqa: E731
LOOK_MH = [(0, ME_H), (5.2, P_(REAR)), (7.6, ME_H), (8.6, None), (15.2, P_(UNDER)), (18.4, ME_H), (20.0, KPH),
           (25.2, ME_H), (28.7, None), (31.0, ME_H), (35.0, P_(FRONT)), (38.0, ME_H), (48.6, P_(OUT_R)),
           (52.0, ME_H), (55.6, P_(OUT_R)), (59.0, ME_H), (66.0, P_(FRONT)), (69.6, ME_H), (75.8, lambda: phone.matrix_world.translation.copy()),
           (79.6, ME_H), (85.0, KPH), (91.2, ME_H), (100.0, ME_H), (102.6, None), (107.5, P_(ROAD))]
for o in MESHES:
    o.hide_viewport = True
d_prev = None
for f in FR:
    t = tof(f)
    cur = None
    for a_, x in LOOK_MH:
        if t >= a_:
            cur = x
    sc.frame_set(f)
    hp = head_pos(MH)
    bf = body_fwd(MH)
    p = cur() if cur else None
    want = (p - hp) if p is not None else bf.copy()
    flat = Vector((want.x, want.y, 0))
    if flat.length < 1e-4:
        flat = bf.copy()
    ang = bf.xy.angle_signed(flat.xy)
    ang = max(-math.radians(80), min(math.radians(80), ang))
    c_, s_ = math.cos(-ang), math.sin(-ang)
    d = Vector((bf.x * c_ - bf.y * s_, bf.x * s_ + bf.y * c_, 0)).normalized()
    d.z = max(-0.5, min(0.4, want.normalized().z)) if p is not None else -0.05
    d = d if d_prev is None else d_prev.lerp(d, 0.3).normalized()
    d_prev = d
    tgt_n.location = hp + d * 2.0
    tgt_n.keyframe_insert("location", frame=f)
for o in MESHES:
    o.hide_viewport = not o["vis"]

# Mahsa's face: worry, blinks, lips from her real voice lines
LS = lipsync.Voices(fps=FPS)
for a, b, w, _, fn in C.LINES:
    if w == "mahsa":
        LS.add("mahsa", os.path.join(HERE, "voices", fn), start=a)
WORRY = [(0, 1.5), (15.0, 2.0), (31.0, 1.6), (61.0, 2.0), (80.0, 2.0), (91.5, 1.8), (100.5, 1.3), (103.0, 1.7)]
sk = MH.body.data.shape_keys
for f in FR:
    t = tof(f)
    v = 0.0
    for a_, x in WORRY:
        if t >= a_:
            v = x
    st = dict(t=t, seed=MH.seed, worry=v, talking=LS.level("mahsa", t), zombie=0.0)
    for kname, val in anim.face(st).items():
        if kname in MH.keys:
            MH._put(sk, f'key_blocks["{kname}"].value', 0, f, max(0.0, min(1.0, val)))
MH.flush()

# ------------------------------------------------------------------ lights: the coach is dark, the engine is off
w_ = bpy.data.worlds.new("Night")
sc.world = w_
w_.color = (0.004, 0.005, 0.013)
w_.use_nodes = True
w_.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.005, 0.013, 1.0)
moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
sc.collection.objects.link(moon)
moon.data.energy, moon.data.color = 0.35, (0.5, 0.58, 1.0)
moon.rotation_euler = (math.radians(62), 0, math.radians(235))
night = P.area_light((B.AISLE_X, 9.5, 2.05), (B.AISLE_X, 9.5, 0), 22, 1.0, (0.45, 0.55, 1.0), size_y=6.0,
                     name="Night light")
front_glow = P.area_light((0.0, 0.4, 1.9), (0.0, 6.0, 1.0), 10, 1.0, (0.4, 0.5, 0.9), name="Front glow")
SET["light"].node_tree.nodes["Emission"].inputs["Strength"].default_value = 0.08
SET["screen"].node_tree.nodes["Emission"].inputs["Strength"].default_value = 0.05

# ------------------------------------------------------------------ me: no head in my own eyes
_md = ME.body.modifiers.new("Hide my head", "MASK")
_md.vertex_group, _md.invert_vertex_group, _md.threshold = "head", True, 0.35
CROUCH = (C.PICK + 0.2, C.PICK + 0.8, T_LOW + 1.3, T_LOW + 1.9)     # the camera goes down by the seat


def crouch_k(t):
    return seg(t, CROUCH[0], CROUCH[1]) * (1 - seg(t, CROUCH[2], CROUCH[3]))


ARM = ("lowerarm_r", "hand_r", "index", "middle", "ring", "pinky", "thumb", "lowerarm_twist")
for o in ME.objects:
    if o.type != "MESH" or not o.vertex_groups:
        continue
    names = [g.name for g in o.vertex_groups if g.name.lower().startswith(ARM) and
             (g.name.lower().endswith("_r") or g.name.lower() in ("lowerarm_r", "hand_r"))]
    ids = {o.vertex_groups[n].index for n in names}
    vg = o.vertex_groups.new(name="pov_arm")
    for v in o.data.vertices:
        w = max([g.weight for g in v.groups if g.group in ids] or [0.0])
        if w > 0.0:
            vg.add([v.index], w, "REPLACE")
    m = o.modifiers.new("Only my arm", "MASK")
    m.vertex_group, m.threshold = "pov_arm", 0.3
    for t, on in ((0.0, False), (CROUCH[0] + 0.3, True), (CROUCH[3] - 0.3, False)):
        m.show_render = m.show_viewport = on
        m.keyframe_insert("show_render", frame=fr(t))
        m.keyframe_insert("show_viewport", frame=fr(t))

# ------------------------------------------------------------------ POV camera
H_MH = lambda: head_pos(MH)          # noqa: E731
PH = lambda: (phone if which(sc.frame_current / FPS) == "mine" and sc.frame_current / FPS >= T_LOW else kphone).matrix_world.translation.copy()  # noqa: E731
CAM = [(0.0, P_(Vector((B.AISLE_X, 1.0, 1.0))), 0.12), (1.2, H_MH, 0.4), (5.0, P_(REAR), 0.35), (7.4, H_MH, 0.5),
       (8.6, P_(Vector((B.AISLE_X, 13.0, 0.9))), 0.25), (14.4, P_(UNDER), 0.2), (17.6, PH, 0.35),
       (18.8, H_MH, 0.4), (21.8, PH, 0.4), (25.3, H_MH, 0.45), (28.2, P_(Vector((B.R1_X, 6.0, 0.9))), 0.25),
       (30.2, PH, 0.4), (32.4, H_MH, 0.3), (36.5, P_(FRONT), 0.15), (41.5, H_MH, 0.3), (44.6, P_(Vector((-3.0, 8.0, 1.0))), 0.2),
       (48.6, P_(OUT_R), 0.2), (51.9, H_MH, 0.4), (55.6, P_(Vector((6.0, 13.0, 0.6))), 0.25), (58.6, PH, 0.4),
       (60.8, P_(FRONT), 0.15), (64.5, H_MH, 0.3), (69.4, P_(Vector((B.AISLE_X, 1.0, 0.6))), 0.5), (71.4, H_MH, 0.3),
       (74.2, PH, 0.4), (79.8, H_MH, 0.5), (83.8, PH, 0.4), (91.4, H_MH, 0.45), (95.6, P_(OUT_R), 0.2),
       (98.8, H_MH, 0.4), (102.4, H_MH, 0.2), (105.2, P_(Vector((1.3, 9.2, 0.9))), 0.25), (107.6, H_MH, 0.2), (109.6, lambda: head_pos(MH) + Vector((0.6, -0.8, -0.7)), 0.12)]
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
    eye = my_eye().lerp(Vector((TAPED.x - 0.62, TAPED.y - 0.12, 0.62)), crouch_k(t))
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

# ------------------------------------------------------------------ render settings, stills, save
sc.frame_set(F0)
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.render.use_persistent_data = True
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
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
