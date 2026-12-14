"""«کی پول رو برداشت؟» — POV of «من» at the table in Mr Kazemi's flat. Story / times: captions.py. Set: room.py.
Cast: ../necklace/cast_necklace.blend (same six people). Same machinery as ../necklace/film.py.
    ../cast/bpy.sh film.py --still 2,8,27            test stills (seconds) -> test/s_<t>.png  (540x960)
    ../cast/bpy.sh film.py --save                     -> film.blend (packed; render_range.py renders it)
"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, HERE)
args = sys.argv
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_necklace.blend"))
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
KY, Y1, SEAT, TOP = room.KY, room.Y1, room.SEAT, room.TOP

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
SD_TARGETS = {m.target.name for o in bpy.data.objects for m in getattr(o, "modifiers", [])
              if m.type == "SURFACE_DEFORM" and m.target}      # their mesh must not change (the brows are bound to it)
for w, ch in CH.items():
    for o in ch.objects:
        if o.name in SD_TARGETS:
            continue
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.levels, m.render_levels = 0, 1
# Kazemi's / Arin's / Kian's brows: their surface-deform binding breaks on this body (they float in the room) -> pin them to the
# head bone instead. Their mesh sits where his head was when he was built (rig at the origin, rest pose).
for who_ in ("Kazemi", "Arin", "Kian"):
    o = bpy.data.objects.get(who_ + " brows")
    sd = [m for m in o.modifiers if m.type == "SURFACE_DEFORM"]
    rig = bpy.data.objects[who_ + "_rig"]
    keep = rig.matrix_world.copy()
    rig.matrix_world = rig.matrix_world.__class__.Identity(4)
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    for m in sd:
        o.modifiers.remove(m)
    mw = o.matrix_world.copy()
    o.parent, o.parent_type, o.parent_bone = rig, "BONE", "head"
    bpy.context.view_layer.update()
    o.matrix_world = mw
    rig.matrix_world = keep
    rig.data.pose_position = "POSE"
    bpy.context.view_layer.update()
ME, MH, AR, KI, KZ, MO = CH["me"], CH["mahsa"], CH["arin"], CH["kian"], CH["kazemi"], CH["mom"]
for n_ in {o.name for o in bpy.data.objects if o.name.startswith(("Me ", "Me.")) and o.type != "ARMATURE"} | \
        {o.name for o in ME.objects}:
    o = bpy.data.objects.get(n_)
    if o is None:
        continue
    if o.type in ("MESH", "CURVE", "CURVES") and o is not ME.body and not any(
            s_ in o.name.lower() for s_ in ("sweater", "trousers", "sneaker", "shirt", "jacket", "top")):
        bpy.data.objects.remove(o, do_unlink=True)
ME.objects = objects_of(ME.rig)
rig_me = ME.rig

THIGH_Z = room.SEAT_Z + 0.09     # hip joints this high when sitting on a chair
OFFS = {w: [] for w in CH}       # (t0, t1, z0, z1): extra height of the rig per time span
STAND = 2.3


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


def overl(t0, t1):
    a, b = max(fr(t0), F0 - 48), min(fr(t1), F1)
    return (a, b) if b >= a else None


SITDZ, SITXY = {}, {}


def sit_dz(ch):
    """how far the sitting clip must go up/down so the hips sit on the chair; and where the hips are (local fwd)"""
    if ch.key not in SITDZ:
        mocap.apply(ch, clip("sitting_idle"), start=F1 + 400, length=3, offset=(0, 0, 0), facing=0.0)
        sc.frame_set(F1 + 401)
        hs = [ch.rig.matrix_world @ ch.rig.pose.bones[n].head for n in ("thigh_l", "thigh_r")]
        SITDZ[ch.key] = THIGH_Z - min(h.z for h in hs)
        SITXY[ch.key] = (hs[0].y + hs[1].y) / 2           # facing 0 = +Y: hips this far forward of the origin
        mocap.LAST.pop(ch.rig.name, None)
    return SITDZ[ch.key]


def seat_origin(ch, who):
    """clip origin so that the hips land on the seat point"""
    pos, fc = SEAT[who]
    a = math.radians(fc)
    fw = V(-math.sin(a), math.cos(a))
    sit_dz(ch)
    return pos - fw * SITXY[ch.key], fc


def sit(ch, t0, t1, who, name="sitting_idle", blend=0, src0=None):
    pos, facing = seat_origin(ch, who)
    o = overl(t0, t1)
    if not o:
        return
    a, b = o
    src = (tof(a) - t0) + ((ch.seed % 7) * 0.4 if src0 is None else src0)
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=src, loop=True, in_place=True,
                place=lambda j: (tuple(pos), facing), blend=blend)        # in place: no drift over the loops
    d = sit_dz(ch)
    OFFS[ch.who].append((t0, t1, d, d))


def stand_up(ch, t0, who, blend=6, speed=1.0):
    pos, facing = seat_origin(ch, who)
    t1 = t0 + STAND / speed
    o = overl(t0, t1)
    if o:
        a, b = o
        mocap.apply(ch, clip("sit_to_stand"), start=a, length=b - a + 1, offset=tuple(pos), facing=facing,
                    src_from=(tof(a) - t0) * speed, speed=speed, blend=blend)
    d = sit_dz(ch)
    OFFS[ch.who].append((t0, t1, d, 0.0))
    return t1, pos, facing


def stand_idle(ch, t0, t1, pos, facing, name="breathing_idle", blend=6, loop=True, src0=0.0):
    o = overl(t0, t1)
    if not o:
        return
    a, b = o
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, offset=tuple(pos), facing=facing,
                src_from=src0 + tof(a) - t0, loop=loop, blend=blend)


MESHES = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "CURVES") and o.parent is not None]
for o in MESHES:
    o["vis"] = int(not o.hide_viewport)
    o.hide_viewport = True
print("KEYING bodies", flush=True)
for ch in CH.values():
    sit_dz(ch)
    print("SIT", ch.who, round(SITDZ[ch.key], 3), round(SITXY[ch.key], 3), flush=True)

END = C.FILM_END + 0.5
L = {w: [(a, b) for a, b, who, _ in C.LINES if who == w] for w in CH}


def talk_spans(ch, who, t0, t1, idle="sitting_idle"):
    """sitting: sitting_talking during the character's lines, sitting_idle between (blended)"""
    t = t0
    for a, b in L[who]:
        if b < t0 or a > t1:
            continue
        a_, b_ = max(t0, a - 0.4), min(t1, b + 0.4)
        if a_ > t:
            sit(ch, t, a_, who, idle, blend=0 if t == t0 else 8)
        sit(ch, a_, b_, who, "sitting_talking", blend=0 if a_ == t0 else 8)
        t = b_
    if t < t1:
        sit(ch, t, t1, who, idle, blend=0 if t == t0 else 8)


sit(ME, 0.0, END, "me")
talk_spans(MH, "mahsa", 0.0, END)
talk_spans(AR, "arin", 0.0, END)
talk_spans(KI, "kian", 0.0, END)
talk_spans(MO, "mom", 0.0, END)
# Mr Kazemi: jumps up when he finds the vase without the money; looks round the table; cries
KZ_UP = 11.15
talk_spans(KZ, "kazemi", 0.0, KZ_UP)
t_, kpos, kf = stand_up(KZ, KZ_UP, "kazemi", blend=4, speed=1.8)
stand_idle(KZ, t_, 31.0, kpos, kf, "looking_around", blend=8)
stand_idle(KZ, 31.0, END, kpos, kf, "crying", blend=10)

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

# Kazemi's chair: pushed back when he jumps up
ck = R["chairs"]["kazemi"]
for t, dy in ((0, 0.0), (KZ_UP + 0.1, 0.0), (KZ_UP + 0.6, 0.2)):
    ck.location.y = SEAT["kazemi"][0].y + 0.08 + dy
    ck.keyframe_insert("location", index=1, frame=max(1, fr(t)))


# ------------------------------------------------------------------ the hand (Mahsa's left hand, IK) — seen only in the mirror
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


def seat_fwd(who):
    a = math.radians(SEAT[who][1])
    return V(-math.sin(a), math.cos(a))


MONEY = R["money"]
ENVP = room.VASE + V(0.1, -0.07, TOP + 0.02)
ST = C.STEAL
reach = P.empty("Mahsa hand target")
ikc = MH.rig.pose.bones["lowerarm_l"].constraints.new("IK")
ikc.target, ikc.chain_count = reach, 2
for t, v in ((0, 0.0), (ST - 0.6, 0.0), (ST - 0.3, 1.0), (ST + 1.05, 1.0), (ST + 1.45, 0.0)):
    ikc.influence = v
    ikc.keyframe_insert("influence", frame=max(1, fr(t)))
for o in MESHES:
    o.hide_viewport = True
for f in range(max(F0, fr(ST - 0.7)), min(F1, fr(ST + 1.5)) + 1):
    t = tof(f)
    sc.frame_set(f)
    sh = MH.rig.matrix_world @ MH.rig.pose.bones["upperarm_l"].head
    lap = sh + seat_fwd("mahsa") * 0.25 + V(0, 0, -0.32)
    chest = sh + seat_fwd("mahsa") * 0.22 + V(0, 0, -0.08)            # the envelope comes up against her chest
    if t < ST:
        p = lap.lerp(ENVP, seg(t, ST - 0.5, ST - 0.02))
    elif t < ST + 1.1:
        p = ENVP.lerp(chest, seg(t, ST + 0.1, ST + 0.45))
    else:
        p = chest.lerp(lap, seg(t, ST + 1.1, ST + 1.4))
    reach.location = p
    reach.keyframe_insert("location", frame=f)
for o in MESHES:
    o.hide_viewport = not o["vis"]
# the envelope leaves the table with her hand, then goes down into her lap (out of sight)
for t, v in ((0, False), (ST + 0.05, True)):
    for o in [MONEY] + list(MONEY.children):
        o.hide_render = v
        o.keyframe_insert("hide_render", frame=max(1, fr(t)))
HMN = R["money_hand"]
HMN.parent, HMN.parent_type, HMN.parent_bone = MH.rig, "BONE", "hand_l"
HMN.location, HMN.rotation_euler = (0.0, 0.06, 0.0), (0.0, 0.0, math.radians(90))
for t, v in ((0, True), (ST + 0.05, False), (ST + 1.25, True)):
    for o in [HMN] + list(HMN.children):
        o.hide_render = v
        o.keyframe_insert("hide_render", frame=max(1, fr(t)))
# Kian: a folded paper sticking out of his shirt pocket (the "bakery receipt")
sc.frame_set(fr(1.0))
sp = KI.rig.pose.bones["spine_03"]
spm = KI.rig.matrix_world @ sp.matrix
print("FWD kian", body_fwd(KI), "seat", seat_fwd("kian"), flush=True)
fwk = seat_fwd("kian")
sidek = Vector((fwk.y, -fwk.x, 0))
rc = P.box((0, 0, 0), (0.07, 0.006, 0.085), P.mat("Receipt", (0.95, 0.93, 0.85), 0.8), "Kian receipt")
bpy.context.view_layer.update()
mw = rc.matrix_world.copy()
mw.translation = spm.translation + fwk * 0.27 + sidek * 0.07 + V(0, 0, 0.13)
rot = Vector((0, 1, 0)).rotation_difference(fwk).to_matrix().to_4x4()
mw = rot.copy(); mw.translation = spm.translation + fwk * 0.27 + sidek * 0.07 + V(0, 0, 0.13)
rc.parent, rc.parent_type, rc.parent_bone = KI.rig, "BONE", "spine_03"
bpy.context.view_layer.update()
rc.matrix_world = mw


# ------------------------------------------------------------------ the others' heads: they look at what matters
VASEP = room.VASE + V(0, 0, TOP + 0.12)
PHONEP = room.PHONE + V(0, 0, TOP + 0.02)
DOOR = V(room.X0, (room.ENT_Y[0] + room.ENT_Y[1]) / 2, 1.5)
ME_H = lambda: my_eye()                                         # noqa: E731
H_ = {w: (lambda ch=ch: head_pos(ch)) for w, ch in CH.items()}
D0, D1 = C.LOOK_DOOR
LOOKS = {
    "kazemi": [(0, (lambda: VASEP)), (1.2, ME_H), (4.0, H_["arin"]), (D0 + 0.1, (lambda: DOOR)), (D1, (lambda: VASEP)),
               (KZ_UP, None)],                         # standing: the clips move his head (looking_around / crying)
    "mom": [(0, H_["kazemi"]), (4.0, H_["arin"]), (4.8, (lambda: PHONEP)), (D0 + 0.25, (lambda: DOOR)),
            (D1, (lambda: VASEP)), (11.8, H_["kazemi"]), (14.0, ME_H), (16.6, H_["arin"]), (19.4, H_["mahsa"]),
            (22.2, H_["kian"]), (25.2, ME_H), (28.2, ME_H), (31.2, H_["kazemi"]), (34.6, ME_H)],
    "kian": [(0, H_["kazemi"]), (4.0, H_["arin"]), (4.8, (lambda: PHONEP)), (D0, (lambda: DOOR)),
             (D1, (lambda: VASEP)), (11.8, H_["kazemi"]), (14.0, ME_H), (16.6, H_["arin"]), (19.4, H_["mahsa"]),
             (22.2, ME_H), (25.2, H_["mom"]), (28.2, ME_H), (31.2, H_["kazemi"]), (34.6, ME_H)],
    "arin": [(0, H_["kazemi"]), (3.6, (lambda: PHONEP)), (4.6, ME_H), (5.4, H_["mom"]), (D0 + 0.15, (lambda: DOOR)),
             (D1, (lambda: VASEP)), (11.8, H_["kazemi"]), (14.0, ME_H), (16.6, ME_H), (19.4, H_["mahsa"]),
             (22.2, H_["kian"]), (25.2, H_["mom"]), (28.2, ME_H), (31.2, H_["kazemi"]), (34.6, ME_H)],
    "mahsa": [(0, H_["kazemi"]), (4.0, H_["arin"]), (4.8, (lambda: PHONEP)), (D0 + 0.2, (lambda: DOOR)),
              (D1, (lambda: VASEP)), (11.8, H_["kazemi"]), (14.0, ME_H), (16.6, H_["arin"]), (19.4, ME_H),
              (22.2, H_["kian"]), (25.2, H_["mom"]), (28.2, ME_H), (31.2, H_["kazemi"]), (34.6, ME_H)],
}
LOOK_OFF = {"kazemi": [(0, 1.0), (KZ_UP, 1.0), (KZ_UP + 0.5, 0.0)]}
NECKT = {}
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
        for t, v in LOOK_OFF.get(w, [(0, 1.0)]):
            c.influence = v * infl
            c.keyframe_insert("influence", frame=max(1, fr(t)))
    NECKT[w] = tg
for o in MESHES:
    o.hide_viewport = True
prev = {w: None for w in LOOKS}
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    for w, Ls in LOOKS.items():
        ch = CH[w]
        cur = None
        for a_, x in Ls:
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
        NECKT[w].location = hp + d * 2.0
        NECKT[w].keyframe_insert("location", frame=f)
for o in MESHES:
    o.hide_viewport = not o["vis"]

# faces: worry, smiles, blinks, talking on their lines
WORRY = {"kazemi": [(0, 0.0), (D0, 0.4), (KZ_UP, 2.0), (30.0, 1.7)],
         "mahsa": [(0, 0.0), (D0, 0.3), (D1, 0.6), (19.4, 0.2)],
         "arin": [(0, 0.0), (D0, 0.6), (D1, 1.5), (16.6, 1.9)],
         "kian": [(0, 0.0), (D0, 0.7), (D1, 1.3), (22.2, 1.8)],
         "mom": [(0, 0.0), (D0, 0.8), (D1, 1.5), (25.2, 1.7)]}
SMILE = {"kazemi": [(0, 0.6), (4.0, 0.3), (D0, 0.0)], "mahsa": [(0, 0.4), (D0, 0.0), (19.4, 0.25), (22.0, 0.0)],
         "arin": [(0, 0.3), (4.0, 0.9), (D0, 0.0)], "kian": [(0, 0.4), (D0, 0.0)], "mom": [(0, 0.5), (D0, 0.0)]}


def step(Ls, t):
    v = 0.0
    for a_, x in Ls:
        if t >= a_:
            v = x
    return v


for w in ("mahsa", "arin", "kian", "kazemi", "mom"):
    ch = CH[w]
    sk = ch.body.data.shape_keys
    for f in FR:
        t = tof(f)
        talking = any(a <= t <= b and who == w for a, b, who, _ in C.LINES)
        st = dict(t=t, seed=ch.seed, worry=step(WORRY[w], t), smile=step(SMILE.get(w, []), t), talking=talking,
                  zombie=0.0)
        for kname, val in anim.face(st).items():
            if kname in ch.keys:
                ch._put(sk, f'key_blocks["{kname}"].value', 0, f, max(0.0, min(1.0, val)))
    ch.flush()

# ------------------------------------------------------------------ lights: a bright afternoon
R["lamp"].data.energy = 150
R["lamp_mat"].node_tree.nodes["Emission"].inputs["Strength"].default_value = 3.0
R["moon"].data.energy = 0
R["balcony"].data.energy, R["balcony"].data.color = 70, (1.0, 0.86, 0.68)
R["morning"].data.energy, R["morning"].data.color = 55, (1.0, 0.9, 0.75)
R["fill"].data.energy, R["fill"].data.color = 10, (1.0, 0.95, 0.88)
R["world"].node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.65, 0.8, 1)
R["world"].node_tree.nodes["Background"].inputs[1].default_value = 0.6
for o, on in ((R["view_night"], False), (R["view_morning"], True), (R["white"], False), (R["snow"], False)):
    o.hide_render = not on
R["kitchen_light"].data.energy = 40
# ------------------------------------------------------------------ me: no head in my own eyes
_md = ME.body.modifiers.new("Hide my head", "MASK")
_md.vertex_group, _md.invert_vertex_group, _md.threshold = "head", True, 0.35
for o in ME.objects:                       # my own body is not seen in the mirror (the POV has no head)
    o.visible_glossy = False


# ------------------------------------------------------------------ POV camera
def P_(v):
    return lambda: v


H = {w: (lambda ch=ch: head_pos(ch) + Vector((0, 0, -0.07))) for w, ch in CH.items()}
DOOR_AIM = V(room.X0 + 0.05, 0.55, 1.18)          # between the front door and the mirror
MIRROR_AIM = V(room.X0, -0.2, 1.08)               # where the table shows in the mirror
TABLE = V(0, KY + 0.3, TOP + 0.1)
BAGP = room.BAG + V(0, 0, TOP + 0.15)
POCKET = lambda: head_pos(KI) + Vector((0, 0, -0.3))      # noqa: E731
CAM = [(0.0, P_(VASEP), 0.2), (0.8, H["kazemi"], 0.12), (3.9, H["arin"], 0.2), (5.0, P_(PHONEP), 0.2),
       (D0 + 0.05, P_(DOOR_AIM), 0.16), (7.2, P_(MIRROR_AIM), 0.07), (9.3, P_(DOOR_AIM), 0.08), (D1, P_(VASEP), 0.3), (11.6, H["kazemi"], 0.25), (14.0, P_(TABLE), 0.15),
       (16.4, H["arin"], 0.3), (19.2, H["mahsa"], 0.3), (22.0, H["kian"], 0.3), (23.4, POCKET, 0.15),
       (24.3, H["kian"], 0.15), (25.0, H["mom"], 0.3), (26.4, P_(BAGP), 0.15), (27.3, H["mom"], 0.15),
       (28.0, P_(VASEP), 0.2), (31.0, H["kazemi"], 0.25), (34.5, P_(TABLE), 0.08)]
LENS = [(0, 24.0), (7.2, 24.0), (7.9, 33.0), (9.2, 33.0), (9.9, 24.0), (C.FREEZE[0], 24.0), (C.FREEZE[1], 32.0)]
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.lens, cam.data.sensor_width, cam.data.clip_start = 24, 36, 0.04
for t, l_ in LENS:
    cam.data.lens = l_
    cam.data.keyframe_insert("lens", frame=max(1, fr(t)))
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
    eye = my_eye() + Vector((0.004 * math.sin(t * 1.7), 0.003 * math.sin(t * 2.3 + 1), 0.004 * math.sin(t * 1.3 + 2)))
    for tb in C.BELL:                                          # a jolt at each ring of the bell
        if tb <= t < tb + 0.4:
            eye += Vector((0, 0, 0.01 * math.sin((t - tb) * 40) * (1 - (t - tb) / 0.4)))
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
sc.render.resolution_x, sc.render.resolution_y = 540, 960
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
if "--dbg" in args:
    for tt in (1.0, 23.6):
        sc.frame_set(fr(tt))
        rcx = bpy.data.objects["Kian receipt"]
        print("DBG", tt, "receipt", rcx.matrix_world.translation, "head", head_pos(KI), "hide", rcx.hide_render, rcx.visible_camera, flush=True)
