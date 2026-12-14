"""«کی گردنبند رو برداشت؟» — POV of «من» at the dinner table (Tehran flat). Story / times: captions.py. Set: room.py.
Cast: cast_necklace.blend (build_cast.py). Same machinery as ../yalda/film.py.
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
talk_spans(KZ, "kazemi", 0.0, END)
# Kian: at the table until the dark; when the light comes back he stands in the hallway doorway
talk_spans(KI, "kian", 0.0, C.DARK[0] + 0.6)
KIAN_AT = V(room.X0 + 0.65, room.ENT_Y[0] - 0.05)
KIAN_F = -118.0
stand_idle(KI, C.DARK[0] + 0.62, 20.6, KIAN_AT, KIAN_F, "breathing_idle", blend=0)
stand_idle(KI, 20.6, 24.4, KIAN_AT, KIAN_F, "hands_forward_gesture", blend=8)
stand_idle(KI, 24.4, END, KIAN_AT, KIAN_F, "nervously_look_around", blend=10)
# Mom: shows the necklace; jumps up when the light is back; looks round the table; cries
talk_spans(MO, "mom", 0.0, C.LIGHTS_ON + 0.2)
t_, mpos, mf = stand_up(MO, C.LIGHTS_ON + 0.2, "mom", blend=4, speed=1.8)
stand_idle(MO, t_, 30.6, mpos, mf, "looking_around", blend=8)
stand_idle(MO, 30.6, END, mpos, mf, "crying", blend=10)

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

# Kian's chair: pushed back a little when he got up in the dark
ck = R["chairs"]["kian"]
for t, dx in ((0, 0.0), (C.DARK[0] + 0.4, 0.0), (C.DARK[0] + 0.9, 0.22)):
    ck.location.x = SEAT["kian"][0].x + 0.08 + dx
    ck.keyframe_insert("location", index=0, frame=max(1, fr(t)))


# ------------------------------------------------------------------ the hand in the dark (Kazemi's left hand, IK)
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


NECK = R["necklace"]
NP = room.NECK + V(0, 0, TOP + 0.06)
FT = C.FLASH[0]
reach = P.empty("Kazemi hand target")
ikc = KZ.rig.pose.bones["lowerarm_l"].constraints.new("IK")
ikc.target, ikc.chain_count = reach, 2
for t, v in ((0, 0.0), (FT - 1.0, 0.0), (FT - 0.55, 1.0), (FT + 0.5, 1.0), (FT + 1.1, 0.0)):
    ikc.influence = v
    ikc.keyframe_insert("influence", frame=max(1, fr(t)))
for o in MESHES:
    o.hide_viewport = True
for f in range(max(F0, fr(FT - 1.2)), min(F1, fr(FT + 1.3)) + 1):
    t = tof(f)
    sc.frame_set(f)
    sh = KZ.rig.matrix_world @ KZ.rig.pose.bones["upperarm_l"].head
    rest = sh + body_fwd(KZ) * 0.3 + V(0, 0, -0.25)
    u = seg(t, FT - 0.9, FT - 0.08) * (1 - seg(t, FT + 0.2, FT + 1.0))
    reach.location = rest.lerp(NP, u)
    reach.keyframe_insert("location", frame=f)
for o in MESHES:
    o.hide_viewport = not o["vis"]
# the necklace is gone after the flash (it went into the dark with the hand)
for t, v in ((0, False), (FT + 2 / FPS + 0.02, True)):
    for o in [NECK] + list(NECK.children):
        o.hide_render = v
        o.keyframe_insert("hide_render", frame=max(1, fr(t)))

# ------------------------------------------------------------------ the others' heads: they look at what matters
TRAY = room.NECK + V(0, 0, TOP + 0.05)
LAMP = V(0, KY, room.H - 0.3)
ME_H = lambda: my_eye()                                         # noqa: E731
H_ = {w: (lambda ch=ch: head_pos(ch)) for w, ch in CH.items()}
LOOKS = {
    "mom": [(0, (lambda: TRAY)), (1.6, ME_H), (3.4, H_["kian"]), (4.9, (lambda: LAMP)), (5.8, None),
            (C.LIGHTS_ON + 0.1, (lambda: TRAY))],     # standing: the clips move her head (looking_around / crying)
    "mahsa": [(0, (lambda: TRAY)), (2.0, H_["mom"]), (3.4, H_["kian"]), (4.9, (lambda: LAMP)), (5.8, None),
              (C.LIGHTS_ON + 0.1, (lambda: TRAY)), (10.4, H_["mom"]), (12.4, ME_H), (15.0, H_["arin"]), (18.0, ME_H),
              (21.0, H_["kian"]), (24.6, H_["kazemi"]), (27.8, ME_H), (31.0, H_["mom"]), (34.4, ME_H)],
    "arin": [(0, (lambda: TRAY)), (2.0, H_["mom"]), (3.4, H_["kian"]), (4.9, (lambda: LAMP)), (5.8, None),
             (C.LIGHTS_ON + 0.1, (lambda: TRAY)), (10.4, H_["mom"]), (12.4, ME_H), (18.0, H_["mahsa"]),
             (21.0, H_["kian"]), (24.6, H_["kazemi"]), (27.8, ME_H), (31.0, H_["mom"]), (34.4, ME_H)],
    "kazemi": [(0, (lambda: TRAY)), (2.0, H_["mom"]), (3.4, H_["kian"]), (4.9, (lambda: LAMP)), (5.8, None),
               (C.LIGHTS_ON + 0.1, H_["mom"]), (12.4, ME_H), (15.0, H_["arin"]), (18.0, H_["mahsa"]),
               (21.0, H_["kian"]), (24.6, ME_H), (27.8, ME_H), (31.0, H_["mom"]), (34.4, ME_H)],
    "kian": [(0, (lambda: TRAY)), (2.0, H_["mom"]), (3.4, ME_H), (4.9, (lambda: LAMP)), (5.8, None),
             (C.LIGHTS_ON + 0.1, H_["mom"]), (12.4, ME_H), (15.0, H_["arin"]), (18.0, H_["mahsa"]), (21.0, ME_H),
             (24.6, H_["kazemi"]), (27.8, ME_H), (31.0, H_["mom"])],
}
LOOK_OFF = {"mom": [(0, 1.0), (C.LIGHTS_ON + 0.1, 1.0), (C.LIGHTS_ON + 0.6, 0.0)],
            "kian": [(0, 1.0), (24.4, 1.0), (25.0, 0.0)]}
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
WORRY = {"mom": [(0, 0.0), (C.LIGHTS_ON, 2.0), (30.0, 1.6)],
         "mahsa": [(0, 0.0), (5.2, 0.8), (C.LIGHTS_ON, 1.6), (18.0, 1.2)],
         "arin": [(0, 0.0), (5.2, 0.7), (C.LIGHTS_ON, 1.5), (15.0, 1.9)],
         "kian": [(0, 0.0), (5.2, 0.6), (C.LIGHTS_ON, 1.3), (21.0, 1.8)],
         "kazemi": [(0, 0.0), (5.2, 0.3), (C.LIGHTS_ON, 0.4)]}
SMILE = {"mom": [(0, 0.6), (3.5, 0.3), (5.0, 0.0)], "mahsa": [(0, 0.5), (5.0, 0.0)], "arin": [(0, 0.3), (5.0, 0.0)],
         "kian": [(0, 0.4), (3.5, 0.8), (5.0, 0.0)], "kazemi": [(0, 0.3), (5.0, 0.0), (C.LIGHTS_ON + 3, 0.12)]}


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

# ------------------------------------------------------------------ lights: lamp flickers out; darkness; the phone flash
lamp_s = R["lamp_mat"].node_tree.nodes["Emission"].inputs["Strength"]
D0, D1 = C.POWER_CUT, C.LIGHTS_ON
for f in FR:
    t = tof(f)
    if t < D0 - 0.5 or t >= D1 + 0.35:
        on = 1.0
    elif t < D0:
        on = 1.0 if int(t * 14) % 3 else 0.12
    elif t < D1:
        on = 0.0
    else:
        on = 1.0 if int(t * 16) % 3 else 0.2              # comes back with a stutter
    R["lamp"].data.energy = 260 * on
    lamp_s.default_value = 4.0 * on
    R["lamp"].data.keyframe_insert("energy", frame=f)
    lamp_s.keyframe_insert("default_value", frame=f)
bg = R["world"].node_tree.nodes["Background"].inputs[1]
for t, moon, fill, bal, wb in ((0, 6, 2, 30, 0.6), (D0 - 0.01, 6, 2, 30, 0.6), (D0 + 0.01, 5, 0.15, 10, 0.12),
                               (D1 - 0.01, 5, 0.15, 10, 0.12), (D1 + 0.01, 6, 2, 30, 0.6)):
    R["moon"].data.energy, R["fill"].data.energy, R["balcony"].data.energy, bg.default_value = moon, fill, bal, wb
    for o in (R["moon"], R["fill"], R["balcony"]):
        o.data.keyframe_insert("energy", frame=max(1, fr(t)))
    bg.keyframe_insert("default_value", frame=max(1, fr(t)))
for o, show in ((R["view_night"], (0, END + 1)), (R["view_morning"], (END + 1, END + 2)), (R["white"], (END + 1, END + 2)),
                (R["snow"], (END + 1, END + 2))):
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=1)
    o.hide_render = False
    o.keyframe_insert("hide_render", frame=max(1, fr(show[0])))
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=fr(show[1]))
R["morning"].data.energy = 0
R["kitchen_light"].data.energy = 0
glow = R["phone_glow"].node_tree.nodes["Emission"].inputs["Strength"]
FF = fr(FT)
for f, on in ((1, 0), (FF - 1, 0), (FF, 1), (FF + C.FLASH[1] - 1, 1), (FF + C.FLASH[1], 0)):
    glow.default_value = 2.5 * on
    R["phone_light"].data.energy = 4.0 * on
    glow.keyframe_insert("default_value", frame=f)
    R["phone_light"].data.keyframe_insert("energy", frame=f)
# ------------------------------------------------------------------ me: no head in my own eyes
_md = ME.body.modifiers.new("Hide my head", "MASK")
_md.vertex_group, _md.invert_vertex_group, _md.threshold = "head", True, 0.35


# ------------------------------------------------------------------ POV camera
def P_(v):
    return lambda: v


H = {w: (lambda ch=ch: head_pos(ch) + Vector((0, 0, -0.07))) for w, ch in CH.items()}
GLASS_MH = R["glasses"]["mahsa"] + V(0, 0, TOP + 0.05)
BAL = V(1.4, Y1 + 0.5, 1.3)
CAM = [(0.0, P_(TRAY), 0.2), (1.3, H["mom"], 0.12), (3.4, H["kian"], 0.22), (4.8, P_(LAMP), 0.18),
       (5.9, P_(BAL), 0.06), (6.8, P_(V(-0.04, KY + 0.16, TOP)), 0.14), (8.2, H["mom"], 0.05),
       (9.0, P_(TRAY), 0.1), (C.LIGHTS_ON, P_(TRAY), 0.45), (10.1, H["mom"], 0.3),
       (12.3, P_(V(0, KY + 0.4, 1.05)), 0.12), (14.8, H["arin"], 0.3), (17.9, H["mahsa"], 0.3),
       (19.4, P_(GLASS_MH), 0.2), (20.3, H["mahsa"], 0.2), (20.8, H["kian"], 0.3), (24.4, H["kazemi"], 0.3),
       (27.6, P_(TRAY), 0.2), (30.8, H["mom"], 0.25), (34.3, P_(TRAY), 0.08)]
LENS = [(0, 26.0), (C.FREEZE[0], 26.0), (C.FREEZE[1], 34.0)]
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.lens, cam.data.sensor_width, cam.data.clip_start = 26, 36, 0.04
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
    lean = seg(t, 20.5, 21.3) * (1 - seg(t, 24.0, 24.8))       # I lean left to see Kian past Mahsa
    eye += Vector((-0.3, 0.08, 0.06)) * lean
    if C.LIGHTS_ON <= t < C.LIGHTS_ON + 0.5:                    # a jolt when the light comes back
        eye += Vector((0, 0, 0.012 * math.sin((t - C.LIGHTS_ON) * 40) * (1 - (t - C.LIGHTS_ON) / 0.5)))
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
