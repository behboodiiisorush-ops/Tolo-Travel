"""«سکه‌های عروس» — POV of «من» in a Tehran wedding hall at night. Story / times: captions.py. Set: hall.py.
Cast: cast_wedding.blend (build_cast.py). Machinery as in ../money/film.py (mocap clips, look-at heads, POV camera).
Three extra cameras film the same dance from the three phones (Arin / Mahsa selfie / Kian); post shows them on the phone.
    ../cast/bpy.sh film.py --still 2,8,27 [--cam main|arin|mahsa|kian]     test stills (seconds) -> test/<cam>_<t>.png
    ../cast/bpy.sh film.py --save                                           -> film.blend (render_range.py renders it)
"""
import bpy, sys, os, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, HERE)
args = sys.argv
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_wedding.blend"))
import mocap              # noqa: E402
import props as P         # noqa: E402
import anim               # noqa: E402
import cast               # noqa: E402
import hall               # noqa: E402
import lipsync            # noqa: E402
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


def fwd_of(facing):
    a = math.radians(facing)
    return V(-math.sin(a), math.cos(a))


def facing_to(p, q):
    d = Vector((q[0] - p[0], q[1] - p[1]))
    return math.degrees(math.atan2(-d.x, d.y))


CLIP = {}


def clip(name):
    if name not in CLIP:
        CLIP[name] = mocap.load(os.path.join(MOC, name + ".fbx"))
    return CLIP[name]


# ------------------------------------------------------------------ set
H = hall.build("22:06")
SH = hall.STAGE_H
BOXTOP = hall.BOX + V(0, 0, 0.11)

# ------------------------------------------------------------------ characters
for o in [o for o in bpy.data.objects if o.name.startswith("Kazemi")]:     # he is only on the intro card
    bpy.data.objects.remove(o, do_unlink=True)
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
              if m.type == "SURFACE_DEFORM" and m.target}
for w, ch in CH.items():
    for o in ch.objects:
        if o.name in SD_TARGETS:
            continue
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.levels, m.render_levels = 0, 1
# brows: the surface-deform binding breaks on some bodies (they float) -> pin every brow mesh to the head bone
for w, ch in CH.items():
    rig = ch.rig
    for o in [o for o in bpy.data.objects if o.name == rig.name.replace("_rig", "") + " brows"]:
        sd = [m for m in o.modifiers if m.type == "SURFACE_DEFORM"]
        if not sd:
            continue
        keep = rig.matrix_world.copy()
        rig.matrix_world = Matrix.Identity(4)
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
ME, BR, GR, RZ, AR, MH, KI = (CH[k] for k in ("me", "bride", "groom", "rezaei", "arin", "mahsa", "kian"))
GUESTS = {k: CH[k] for k in ("g0", "g1", "g2", "g3", "g4", "g6", "g7")}
DJ = CH["g5"]
for n_ in {o.name for o in ME.objects}:
    o = bpy.data.objects.get(n_)
    if o is None:
        continue
    if o.type in ("MESH", "CURVE", "CURVES") and o is not ME.body and not any(
            s_ in o.name.lower() for s_ in ("shirt", "trousers", "shoe", "oxford")):
        bpy.data.objects.remove(o, do_unlink=True)
ME.objects = objects_of(ME.rig)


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


def idle(ch, t0, t1, pos, facing, name="breathing_idle", blend=6, src0=None):
    o = overl(t0, t1)
    if not o:
        return
    a, b = o
    s0 = (ch.seed % 7) * 0.37 if src0 is None else src0
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, offset=tuple(V(*pos)), facing=facing,
                src_from=s0 + tof(a) - t0, loop=True, blend=blend)


def walk(ch, t0, pts, speed=1.25, name="walking", blend=6):
    """walk along the polyline pts (floor points), starting at t0; returns the arrival time"""
    pts = [V(p[0], p[1]) for p in pts]
    lens = [(b - a).length for a, b in zip(pts, pts[1:])]
    total = sum(lens)
    t1 = t0 + total / speed
    o = overl(t0, t1)
    if o:
        a, b = o

        def place(j):
            d = min(total, max(0.0, (tof(a + j) - t0) * speed))
            for (p, q), L_ in zip(zip(pts, pts[1:]), lens):
                if d <= L_ or (p, q) == (pts[-2], pts[-1]):
                    u = d / L_ if L_ else 0.0
                    return tuple(p.lerp(q, min(1.0, u))), facing_to(p, q)
                d -= L_
        mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=tof(a) - t0, loop=True, in_place=True,
                    place=place, blend=blend)
    return t1


VIS = {w: [(0.0, True)] for w in CH}           # (t, visible) per character


MESHES = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "CURVES") and o.parent is not None]
for o in MESHES:
    o["vis"] = int(not o.hide_viewport)
    o.hide_viewport = True
print("KEYING bodies", flush=True)
END = C.FILM_END + 0.5
L = {w: [(a, b) for a, b, who, _ in C.LINES if who == w] for w in CH}
DANCE0, DANCE1 = C.DANCE
SCR = C.SCREAM

# --- positions (floor metres); facing 0 = +Y (towards the stage)
P_ME0, P_ME1 = (0.4, 1.0), (0.7, 4.55)
P_BR0, P_BRD, P_BRT = (-0.55, 5.7), (-0.4, 4.6), (1.35, 6.25)
P_GR0, P_GRD, P_GR1 = (0.25, 5.7), (-0.9, 4.0), (0.55, 6.15)
P_RZ0, P_RZT, P_RZ1 = (2.7, 4.4), (1.75, 6.2), (-0.9, 4.3)
P_RZG = (2.2, 6.45)         # where he gives the gift: right of the table, so the box is seen past him
DOOR = (1.5, -5.6)
P_AR0, P_ART, P_ARD, P_AR1 = (2.6, 4.0), (2.3, 5.45), (2.7, 3.4), (2.4, 4.9)
P_MH0, P_MHD, P_MH1 = (-1.6, 3.6), (0.6, 3.6), (-0.35, 5.6)
P_KI0, P_KI1 = (4.4, 3.6), (2.2, 3.9)
P_DJ = (5.85, 4.6)
MH_SELFIE = 143.0                                 # Mahsa faces her phone (south-west): the clock + the table behind her
KI_FILM = 128.0                                   # Kian films the crowd and the door (south-west)
AR_FILM_BOX = facing_to(P_ART, hall.BOX)

# me
idle(ME, 0.0, 27.6, P_ME0, 0.0)
t_ = walk(ME, 27.6, [P_ME0, P_ME1], speed=2.2, name="walking")
idle(ME, t_, END, P_ME1, 0.0)
# the bride: greets on the stage front, dances, walks back to her table and finds the box empty
idle(BR, 0.0, 3.6, P_BR0, 180.0)
idle(BR, 3.6, 6.4, P_BR0, 180.0, "hands_forward_gesture", src0=0.3)
idle(BR, 6.4, 18.0, P_BR0, 180.0, blend=8)
t_ = walk(BR, 18.0, [P_BR0, P_BRD], speed=1.0)
idle(BR, t_, 25.6, P_BRD, 180.0)
t_ = walk(BR, 25.6, [P_BRD, P_BRT], speed=1.45)
BR_T = facing_to(P_BRT, hall.BOX)
idle(BR, t_, 29.0, P_BRT, BR_T, "terrified", blend=4, src0=0.0)
BR_TO_ME = facing_to(P_BRT, P_ME1)
idle(BR, 29.0, END, P_BRT, BR_TO_ME, "crying", blend=12, src0=0.2)
# the groom
idle(GR, 0.0, 18.2, P_GR0, 180.0)
t_ = walk(GR, 18.2, [P_GR0, P_GRD], speed=1.0)
idle(GR, t_, SCR + 0.4, P_GRD, 160.0)
t_ = walk(GR, SCR + 0.4, [P_GRD, P_GR1], speed=1.6)
idle(GR, t_, END, P_GR1, facing_to(P_GR1, P_BRT), "thinking", blend=8)
# Mr Rezaei: brings the coin box, goes out (as he says) ... is at the table in Mahsa's selfie ... comes back later
RZ_IN, RZ_OUT, RZ_BACK = 21.6, 25.6, 34.0
idle(RZ, 0.0, 4.9, P_RZ0, facing_to(P_RZ0, P_RZG))
t_ = walk(RZ, 4.9, [P_RZ0, P_RZG], speed=1.1)
idle(RZ, t_, 9.9, P_RZG, facing_to(P_RZG, (1.75, 6.95)))
t_ = walk(RZ, 9.9, [P_RZG, (2.6, 0.8), DOOR], speed=1.25)
VIS["rezaei"] += [(t_, False), (RZ_IN, True), (RZ_OUT, False), (RZ_BACK, True)]
idle(RZ, RZ_IN - 0.3, RZ_OUT + 0.2, P_RZT, -25.0, blend=0)
idle(RZ, RZ_BACK - 0.2, END, P_RZ1, facing_to(P_RZ1, P_ME1), blend=0)
# Arin: films from the start; close on the box, then the dancers
idle(AR, 0.0, 17.8, P_AR0, 20.0)
t_ = walk(AR, 17.8, [P_AR0, P_ART], speed=1.2)
idle(AR, t_, 21.9, P_ART, AR_FILM_BOX)
t_ = walk(AR, 21.9, [P_ART, P_ARD], speed=1.2)
idle(AR, t_, SCR + 0.5, P_ARD, 170.0)
t_ = walk(AR, SCR + 0.5, [P_ARD, P_AR1], speed=1.5)
idle(AR, t_, END, P_AR1, facing_to(P_AR1, P_ME1), blend=8)
# Mahsa: selfie in the middle of the dance floor
idle(MH, 0.0, 18.8, P_MH0, 30.0)
t_ = walk(MH, 18.8, [P_MH0, P_MHD], speed=1.3)
idle(MH, t_, SCR + 0.3, P_MHD, MH_SELFIE)
t_ = walk(MH, SCR + 0.3, [P_MHD, P_MH1], speed=1.5)
idle(MH, t_, END, P_MH1, facing_to(P_MH1, P_ME1), blend=8)
# Kian: at the DJ booth the whole time, then joins us
KI_DJ = facing_to(P_KI0, (5.4, 4.6))
idle(KI, 0.0, 18.8, P_KI0, KI_DJ)
idle(KI, 18.8, SCR + 0.6, P_KI0, KI_FILM, blend=8)
t_ = walk(KI, SCR + 0.6, [P_KI0, P_KI1], speed=1.4)
idle(KI, t_, END, P_KI1, facing_to(P_KI1, P_ME1), blend=8)
# the DJ
idle(DJ, 0.0, END, P_DJ, 90.0)
# guests: chat by the tables, dance in a ring, then freeze and stare at the stage
G_TAB = {"g0": ((-3.5, -0.4), 60.0), "g1": ((-2.9, 0.3), 230.0), "g2": ((3.4, -0.6), -70.0), "g3": ((3.9, 0.3), 200.0),
         "g4": ((-1.0, -2.9), 10.0), "g6": ((1.2, -3.0), -20.0), "g7": ((-3.6, 2.2), 120.0)}
G_ANG = {"g0": 200, "g1": 232, "g2": 262, "g3": 298, "g4": 330, "g6": 165, "g7": 20}
G_RAD = {"g0": 2.0, "g1": 2.3, "g2": 1.7, "g3": 2.2, "g4": 2.1, "g6": 2.4, "g7": 2.3}
G_DNC = {k: (0.2 + G_RAD[k] * math.cos(math.radians(a)), 2.2 + G_RAD[k] * math.sin(math.radians(a)))
         for k, a in G_ANG.items()}
G_AFTER = {"g0": "nervously_look_around", "g1": "terrified", "g2": "looking_around", "g3": "breathing_idle",
           "g4": "shaking_head_no", "g6": "terrified", "g7": "nervously_look_around"}
for i, (k, ch) in enumerate(GUESTS.items()):
    p0, f0 = G_TAB[k]
    tw = 17.6 + 0.35 * i
    idle(ch, 0.0, tw, p0, f0, "breathing_idle" if i % 3 else "looking_around")
    t_ = walk(ch, tw, [p0, G_DNC[k]], speed=1.3)
    idle(ch, t_, SCR + 0.2, G_DNC[k], facing_to(G_DNC[k], (0.2, 2.2)))
    idle(ch, SCR + 0.2 + 0.15 * i, END, G_DNC[k], facing_to(G_DNC[k], P_BRT), G_AFTER[k], blend=10)

# ------------------------------------------------------------------ dance: hands (IK), sway and bounce
DANCERS = {  # who: [(t0, t1, style, tempo)]
    "bride": [(19.3, 25.5, "high", 1.0)], "groom": [(20.4, SCR, "snap", 1.0)],
    "arin": [(23.8, SCR, "low", 2.0)], "mahsa": [(20.6, 21.4, "high", 2.0), (25.4, SCR, "high", 2.0)],
    "kian": [(18.9, 24.6, "clap", 2.0)], "me": [(DANCE0, SCR, "none", 2.0)], "g5": [(DANCE0, SCR, "none", 2.0)],
}
for i, (k, ch) in enumerate(GUESTS.items()):
    tw = 17.6 + 0.35 * i + (V(*G_DNC[k]) - V(*G_TAB[k][0])).length / 1.3
    DANCERS[k] = [(tw + 0.3, SCR + 0.1 * i, ("high", "low", "snap", "clap")[i % 4], 2.0)]


def dance_at(who, t):
    for a, b, st, tempo in DANCERS.get(who, ()):
        if a <= t <= b:
            return st, tempo, min(seg(t, a, a + 0.5), 1 - seg(t, b - 0.4, b))
    return None


def body_fwd(ch):
    v = ch.rig.matrix_world.to_3x3() @ Vector((0, -1, 0))
    v.z = 0
    return v.normalized() if v.length > 1e-4 else Vector((0, 1, 0))


def head_pos(ch):
    r = ch.rig
    return (r.matrix_world @ r.pose.bones["head"].matrix).translation + Vector((0, 0, 0.1))


def bone_head(ch, name):
    return ch.rig.matrix_world @ ch.rig.pose.bones[name].head


# rig sway / bounce: added on top of the keyed rig location / rotation
for w, ch in CH.items():
    if w not in DANCERS:
        continue
    fcs = cast_fcurves(ch.rig)
    fz = [fc for fc in fcs if fc.data_path == "location" and fc.array_index == 2][0]
    fr_ = [fc for fc in fcs if fc.data_path == "rotation_euler" and fc.array_index == 2][0]
    vals = []
    for f in FR:
        t = tof(f)
        d = dance_at(w, t)
        if not d:
            continue
        st, tempo, k = d
        ph = 2 * math.pi * tempo * t + ch.seed
        amp = 0.6 if st == "none" else 1.0
        vals.append((f, fz.evaluate(f) + k * amp * 0.035 * abs(math.sin(ph / 2)),
                     fr_.evaluate(f) + k * amp * math.radians(11) * math.sin(ph / 4)))
    for f, z, rz in vals:
        ch.rig.location.z = z
        ch.rig.keyframe_insert("location", index=2, frame=f)
        ch.rig.rotation_euler.z = rz
        ch.rig.keyframe_insert("rotation_euler", index=2, frame=f)

# ------------------------------------------------------------------ hand IK targets: dance, phones, the coin box
IKT = {}


def ik(ch, side):
    key = (ch.who, side)
    if key not in IKT:
        tg = P.empty(f"{ch.who} hand {side}")
        c = ch.rig.pose.bones[f"lowerarm_{side}"].constraints.new("IK")
        c.target, c.chain_count, c.influence = tg, 2, 0.0
        c.keyframe_insert("influence", frame=1)
        IKT[key] = (tg, c, {})
    return IKT[key]


def phone_obj(name):
    body = P.box((0, 0, 0), (0.075, 0.009, 0.155), P.mat(name + " case", (0.04, 0.04, 0.05), 0.3), name, bevel=0.006)
    scr = P.plane((0, -0.0047, 0), (0.068, 0.145), P.emit(name + " screen", (0.35, 0.5, 0.75), 2.5),
                  rot=(math.pi / 2, 0, 0), name=name + " screen")
    lens = P.cyl((0.022, 0.0047, 0.06), (0.022, 0.007, 0.06), 0.006, P.mat(name + " lens", (0.01, 0.01, 0.01), 0.1),
                 name + " lens", 12)
    hold = P.empty(name + " holder")
    for o in (body, scr, lens):
        o.parent = hold
    return hold


# phone use windows: who -> [(t0, t1, mode)]  mode: film (along the body front) / selfie (arm out, screen to face)
PHONE_USE = {"arin": [(0.0, 13.6, "film"), (17.8, 22.4, "film")], "mahsa": [(21.4, 25.6, "selfie")],
             "kian": [(24.6, 27.4, "film")]}
PHONES = {w: phone_obj(f"{w} phone") for w in PHONE_USE}
# Mr Rezaei's closed gift box (carried in both hands until he puts it down at C.BOX_ON_TABLE)
km = H["M"]["khatam"]
gift = P.empty("Gift box holder")
for o in (P.box((0, 0, 0), (0.26, 0.18, 0.11), km, "Gift box", bevel=0.008),
          P.box((0, 0, 0.065), (0.27, 0.19, 0.02), km, "Gift lid", bevel=0.006)):
    o.parent = gift
POUT = {}                                         # who -> phone pose per frame (for the phone cameras)
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    for w, ch in CH.items():
        fw = body_fwd(ch)
        rt = Vector((fw.y, -fw.x, 0))
        up = V(0, 0, 1)
        shl, shr = bone_head(ch, "upperarm_l"), bone_head(ch, "upperarm_r")
        tl = tr_ = None
        wl = wr = 0.0
        d = dance_at(w, t)
        if d and d[0] != "none":
            st, tempo, k = d
            ph = 2 * math.pi * tempo * t + ch.seed
            if st == "high":            # Persian dance: hands up by the head, wrists turning
                tr_ = shr + rt * 0.28 + fw * 0.16 + up * (0.24 + 0.07 * math.sin(ph)) + \
                    (rt * math.cos(ph * 2) + up * math.sin(ph * 2)) * 0.05
                tl = shl - rt * 0.28 + fw * 0.16 + up * (0.24 + 0.07 * math.sin(ph + math.pi)) + \
                    (-rt * math.cos(ph * 2) + up * math.sin(ph * 2)) * 0.05
            elif st == "snap":          # snapping fingers at shoulder height, swinging
                tr_ = shr + rt * 0.2 + fw * 0.3 + up * (0.05 + 0.08 * max(0, math.sin(ph)))
                tl = shl - rt * 0.2 + fw * 0.3 + up * (0.05 + 0.08 * max(0, math.sin(ph + math.pi)))
            elif st == "low":           # arms swinging at the chest
                tr_ = shr + fw * 0.3 + rt * (0.05 + 0.1 * math.sin(ph)) - up * 0.12
                tl = shl + fw * 0.3 - rt * (0.05 - 0.1 * math.sin(ph)) - up * 0.12
            else:                       # clap on the beat, hands in front of the chest
                g = 0.12 * abs(math.cos(ph / 2)) + 0.01
                mid = (shl + shr) / 2 + fw * 0.33 - up * 0.02
                tr_, tl = mid + rt * g, mid - rt * g
            wl = wr = k
        for a_, b_, mode in PHONE_USE.get(w, ()):
            if a_ - 0.5 <= t <= b_ + 0.5:
                k = min(seg(t, a_ - 0.5, a_), 1 - seg(t, b_, b_ + 0.5))
                if mode == "film":
                    look = fw.copy()
                    if w == "arin" and 17.8 <= t <= 22.4:          # close on the box, then swing to the dancers
                        tbox = (BOXTOP - shr).normalized()
                        look = tbox.lerp(V(-0.4, -1, 0.05).normalized(), seg(t, 20.6, 21.6)).normalized()
                    if w == "kian":
                        look = (fw + V(0, 0, 0.05)).normalized()
                    pos = shr + fw * 0.34 - rt * 0.1 + up * 0.1
                else:
                    # selfie: arm out to her right; the lens frames her face AND the bride's table behind her
                    pos = shr + fw * 0.5 + rt * 0.3 + up * 0.22
                    face = (ch.rig.matrix_world @ ch.rig.pose.bones["head"].matrix).translation + up * 0.08
                    look = ((face - pos).normalized() + (BOXTOP - pos).normalized()).normalized()
                tr_ = pos if tr_ is None or k > 0.5 else tr_.lerp(pos, k)
                wr = max(wr, k)
                POUT[(w, f)] = (pos, look)
                ph_ = PHONES[w]
                yv = look.normalized() if mode == "film" else -look.normalized()
                xv = yv.cross(up).normalized()
                zv = xv.cross(yv).normalized()
                ph_.matrix_world = Matrix((xv, yv, zv)).transposed().to_4x4()
                ph_.location = pos
                ph_.keyframe_insert("location", frame=f)
                ph_.keyframe_insert("rotation_euler", frame=f)
        if w == "rezaei":
            # carry the gift box in both hands, put it down at BOX_ON_TABLE; at the table in the selfie: hand at the coins
            if t <= C.BOX_ON_TABLE + 0.6:
                carry = (shl + shr) / 2 + fw * 0.36 - up * 0.12
                bp = carry.lerp(hall.BOX + V(0, 0, 0.055), seg(t, C.BOX_ON_TABLE - 0.9, C.BOX_ON_TABLE))
                gift.location = bp
                gift.rotation_euler = (0, 0, math.atan2(fw.y, fw.x) - math.pi / 2)
                gift.keyframe_insert("location", frame=f)
                gift.keyframe_insert("rotation_euler", frame=f)
                k = 1 - seg(t, C.BOX_ON_TABLE, C.BOX_ON_TABLE + 0.6)
                tl, tr_ = bp - rt * 0.15, bp + rt * 0.15
                wl = wr = k
            if RZ_IN <= t <= RZ_OUT:
                reach = BOXTOP + V(0.02, -0.06, 0.02)
                pocket = bone_head(ch, "thigh_r") + rt * 0.12 + up * 0.08
                k = seg(t, 22.9, 23.4) * (1 - seg(t, 24.4, 24.9))
                tr_ = pocket.lerp(reach, k) if k > 0 else pocket
                wr = seg(t, 22.6, 22.9) * (1 - seg(t, 25.1, 25.5))
        if w == "me" and (42.0 <= t <= 43.6 or 54.0 <= t <= 55.4):
            k = min(seg(t, 42.0, 42.5), 1 - seg(t, 43.2, 43.6)) if t < 50 else min(seg(t, 54.0, 54.3), 1 - seg(t, 54.9, 55.4))
            eye = head_pos(ch)
            pp = eye + fw * 0.33 - up * 0.2
            tl, tr_ = pp - rt * 0.04, pp + rt * 0.04
            wl = wr = k
            POUT[("me", f)] = (pp, fw)
        for side, tg_, wv in (("l", tl, wl), ("r", tr_, wr)):
            if tg_ is None and wv == 0.0:
                if (w, side) in IKT:
                    IKT[(w, side)][2][f] = (None, 0.0)
                continue
            e, c, keys = ik(ch, side)
            keys[f] = (tg_, wv)
for (w, side), (e, c, keys) in IKT.items():
    last = None
    for f in sorted(keys):
        tg_, wv = keys[f]
        if tg_ is not None:
            e.location = tg_
            e.keyframe_insert("location", frame=f)
        c.influence = wv
        c.keyframe_insert("influence", frame=f)
for w, ph_ in PHONES.items():                     # phones only while used
    on = [(fr(a) - 12, fr(b) + 12) for a, b, _ in PHONE_USE[w]]
    for o in [ph_] + list(ph_.children):
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=1)
        for a_, b_ in on:
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=max(1, a_))
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=b_)
# my own phone (Arin's, handed to me) in my hands before / after the three clips
myph = phone_obj("my phone")
for f in FR:
    if ("me", f) in POUT:
        pp, fw = POUT[("me", f)]
        yv = (fw - V(0, 0, 0.6)).normalized()          # back of the phone forward-down: the screen faces my eyes
        xv = yv.cross(V(0, 0, 1)).normalized()
        zv = xv.cross(yv).normalized()
        myph.matrix_world = Matrix((xv, yv, zv)).transposed().to_4x4()
        myph.location = pp
        myph.keyframe_insert("location", frame=f)
        myph.keyframe_insert("rotation_euler", frame=f)
for o in [myph] + list(myph.children):
    for t, v in ((0, True),):
        o.hide_render = v
        o.keyframe_insert("hide_render", frame=max(1, fr(t)))
# the box: the gift (closed) until he puts it down, then the open box on the table; the coins vanish in the selfie
table_box = [H["box"], H["velvet"], H["lid"], H["coins"]]
for o in table_box:
    for t, v in ((0, True), (C.BOX_ON_TABLE, False)):
        o.hide_render = v
        o.keyframe_insert("hide_render", frame=max(1, fr(t)))
for o in [gift] + list(gift.children):
    for t, v in ((0, False), (C.BOX_ON_TABLE, True)):
        o.hide_render = v
        o.keyframe_insert("hide_render", frame=max(1, fr(t)))
H["coins"].hide_render = True
H["coins"].keyframe_insert("hide_render", frame=fr(24.0))
# who is in the hall
for w, vs in VIS.items():
    for o in CH[w].objects:
        if o.type not in ("MESH", "CURVE", "CURVES"):
            continue
        for t, v in vs:
            o.hide_render = not v
            o.keyframe_insert("hide_render", frame=max(1, fr(t)))
for o in MESHES:
    o.hide_viewport = not o["vis"]

# Kian: a napkin-wrapped piece of cake in his trouser pocket (the bulge, red herring): a lump in the dark cloth with a
# corner of the white napkin sticking out
sc.frame_set(fr(1.0))
bpy.context.view_layer.update()
th = KI.rig.matrix_world @ KI.rig.pose.bones["thigh_r"].matrix
fwk, rtk = body_fwd(KI), Vector((body_fwd(KI).y, -body_fwd(KI).x, 0))
pk = th.translation + fwk * 0.085 + rtk * 0.05 - V(0, 0, 0.1)
bump = P.sphere((0, 0, 0), 0.068, P.mat("Kian pocket", (0.05, 0.05, 0.06), 0.8), "Kian pocket", scale=(1.1, 0.55, 1.4))
nap = P.sphere((0, 0, 0), 0.026, P.mat("Napkin", (0.95, 0.95, 0.93), 0.9), "Kian napkin", scale=(1.3, 0.6, 1.0))
for o, p_ in ((bump, pk), (nap, pk + fwk * 0.02 + V(0, 0, 0.09))):
    o.parent, o.parent_type, o.parent_bone = KI.rig, "BONE", "thigh_r"
    bpy.context.view_layer.update()
    s_ = tuple(o.scale)
    o.matrix_world = Matrix.Translation(p_) @ Matrix.Rotation(math.atan2(fwk.y, fwk.x) - math.pi / 2, 4, "Z") @ \
        Matrix.Diagonal((s_[0], s_[1], s_[2], 1.0))

# ------------------------------------------------------------------ heads look at what matters
for o in MESHES:
    o.hide_viewport = True
HP = {w: (lambda ch=ch: head_pos(ch)) for w, ch in CH.items()}
ME_H = HP["me"]
BOXP = lambda: BOXTOP                                         # noqa: E731
STAGE = lambda: V(0, 7.6, 1.6)                                # noqa: E731
DOORP = lambda: V(*DOOR, 1.6)                                 # noqa: E731
DJP = lambda: V(5.4, 4.6, 1.4)                                # noqa: E731
LOOKS = {
    "bride": [(0, ME_H), (3.0, None), (6.6, HP["rezaei"]), (10.0, HP["arin"]), (12.8, HP["mahsa"]), (16.6, HP["kian"]),
              (18.0, None), (27.0, BOXP), (29.0, ME_H), (35.3, ME_H), (55.3, HP["arin"]), (58.8, HP["mahsa"]),
              (62.4, HP["kian"]), (65.6, HP["rezaei"]), (75.7, ME_H)],
    "groom": [(0, HP["bride"]), (6.6, HP["rezaei"]), (10.0, HP["arin"]), (16.6, HP["kian"]), (18.0, None),
              (SCR + 0.2, HP["bride"]), (32.7, ME_H), (38.5, HP["bride"]), (55.3, HP["arin"]), (58.8, HP["mahsa"]),
              (62.4, HP["kian"]), (65.6, HP["rezaei"]), (75.7, ME_H)],
    "rezaei": [(0, HP["bride"]), (6.6, HP["bride"]), (7.6, BOXP), (8.8, HP["bride"]), (9.9, None), (RZ_IN, BOXP),
               (RZ_BACK, ME_H), (55.3, HP["arin"]), (58.8, HP["mahsa"]), (62.4, HP["kian"]), (65.6, ME_H)],
    "arin": [(0, STAGE), (6.6, HP["rezaei"]), (10.0, ME_H), (12.8, HP["mahsa"]), (16.6, HP["kian"]), (17.8, None),
             (SCR + 0.1, HP["bride"]), (31.0, ME_H), (38.5, ME_H), (58.8, HP["mahsa"]), (62.4, HP["kian"]),
             (65.6, HP["rezaei"]), (75.7, ME_H)],
    "mahsa": [(0, HP["bride"]), (6.6, HP["rezaei"]), (10.0, HP["arin"]), (12.8, ME_H), (16.6, HP["kian"]), (18.8, None),
              (SCR + 0.1, HP["bride"]), (31.0, ME_H), (55.3, HP["arin"]), (58.8, ME_H), (62.4, HP["kian"]),
              (65.6, HP["rezaei"]), (75.7, ME_H)],
    "kian": [(0, DJP), (3.7, HP["bride"]), (6.6, HP["rezaei"]), (10.0, HP["arin"]), (12.8, HP["mahsa"]), (16.6, DJP),
             (18.8, None), (SCR + 0.1, HP["bride"]), (31.0, ME_H), (55.3, HP["arin"]), (58.8, HP["mahsa"]),
             (62.4, ME_H), (65.6, HP["rezaei"]), (75.7, ME_H)],
}
for k in GUESTS:
    LOOKS[k] = [(0, None), (3.7, HP["bride"]), (6.6, HP["rezaei"]), (9.9, None), (SCR + 0.3, HP["bride"]),
                (40.0, None)]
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
    NECKT[w] = tg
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
        if w in PHONE_USE and any(a_ <= t <= b_ for a_, b_, _ in PHONE_USE[w]):      # eyes on the phone screen
            pos, look = POUT.get((w, f), (None, None))
            cur = (lambda pos=pos: pos) if pos is not None else cur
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

# ------------------------------------------------------------------ faces: lips on the real voices, worry, smiles, blinks
LS = lipsync.Voices(fps=FPS)
for (a, b, who, _), n in zip(C.LINES, C.VOICE_FILE):
    LS.add(who, os.path.join(HERE, "voices", f"L{n:02d}.wav"), start=a)
WORRY = {"bride": [(0, 0.0), (SCR, 2.0), (33.0, 1.7)], "groom": [(0, 0.0), (SCR + 0.3, 1.2)],
         "rezaei": [(0, 0.0), (RZ_IN, 0.4), (RZ_BACK, 0.8), (65.6, 1.3)],
         "arin": [(0, 0.0), (SCR + 0.2, 1.2), (55.3, 1.6)], "mahsa": [(0, 0.0), (SCR + 0.2, 1.2), (58.8, 1.5)],
         "kian": [(0, 0.0), (SCR + 0.2, 1.1), (62.4, 1.6)]}
SMILE = {"bride": [(0, 0.9), (SCR - 0.3, 0.0)], "groom": [(0, 0.8), (SCR, 0.0)], "rezaei": [(0, 0.7), (9.9, 0.2)],
         "arin": [(0, 0.6), (SCR, 0.0)], "mahsa": [(0, 0.8), (SCR, 0.0)], "kian": [(0, 0.8), (SCR, 0.0)]}


def step(Ls, t):
    v = 0.0
    for a_, x in Ls:
        if t >= a_:
            v = x
    return v


for w, ch in CH.items():
    if w == "me":
        continue
    sk = ch.body.data.shape_keys
    g = w.startswith("g")
    for f in FR:
        t = tof(f)
        st = dict(t=t, seed=ch.seed, worry=(1.0 if g and t > SCR + 0.3 else 0.0) if g else step(WORRY.get(w, []), t),
                  smile=(0.6 if t < SCR else 0.0) if g else step(SMILE.get(w, []), t),
                  talking=LS.level(w, t), zombie=0.0, scream=0.9 * seg(t, SCR - 0.05, SCR + 0.1) *
                  (1 - seg(t, SCR + 1.4, SCR + 2.0)) if w == "bride" else 0.0)
        for kname, val in anim.face(st).items():
            if kname in ch.keys:
                ch._put(sk, f'key_blocks["{kname}"].value', 0, f, max(0.0, min(1.0, val)))
    ch.flush()

# ------------------------------------------------------------------ the clock runs (22:06 -> 22:15 at the scream -> on)
for t in [x * 0.5 for x in range(int(END * 2) + 2)]:
    m = 6.0 + 9.0 * t / SCR if t <= SCR else 15.0 + (t - SCR) * 0.2
    hall.set_clock(H["hands"], f"22:{m:.3f}", frame=fr(t))

# ------------------------------------------------------------------ lights: warm hall -> the dance (dark + colour) -> lights up
DIM0, DIM1 = DANCE0 - 0.6, DANCE0 + 0.4
UP0, UP1 = SCR + 0.25, SCR + 0.9
fill = bpy.data.objects["Hall fill"]
wash = bpy.data.objects["Stage wash"]
chand_l = [L_ for _, L_ in H["chandeliers"]]
for t, kf in ((0, 1.0), (DIM0, 1.0), (DIM1, 0.18), (UP0, 0.18), (UP1, 1.15)):
    fill.data.energy = 110 * kf
    fill.data.keyframe_insert("energy", frame=max(1, fr(t)))
    wash.data.energy = 420 * max(kf, 0.35)
    wash.data.keyframe_insert("energy", frame=max(1, fr(t)))
    for L_ in chand_l:
        L_.data.energy = 140 * kf
        L_.data.keyframe_insert("energy", frame=max(1, fr(t)))
for i, s in enumerate(H["disco"]):
    for f in FR:
        t = tof(f)
        on = seg(t, DIM0, DIM1) * (1 - seg(t, UP0, UP0 + 0.2))
        s.data.energy = 650 * on * (0.75 + 0.25 * math.sin(t * 6.0 + i))
        s.data.keyframe_insert("energy", frame=f)
        a = t * (0.9 + 0.17 * i) + i * 1.3
        s.rotation_euler = (0.55 * math.sin(a), 0.55 * math.cos(a * 0.8 + i), 0)
        s.keyframe_insert("rotation_euler", frame=f)

# ------------------------------------------------------------------ me: no head in my own eyes
_md = ME.body.modifiers.new("Hide my head", "MASK")
_md.vertex_group, _md.invert_vertex_group, _md.threshold = "head", True, 0.35
for o in ME.objects:
    o.visible_glossy = False
    if o.type in ("MESH", "CURVE", "CURVES"):          # my body only while my hands hold the phone
        for t, v in ((0, True),):
            o.hide_render = v
            o.keyframe_insert("hide_render", frame=max(1, fr(t)))


def my_eye():
    hm = ME.rig.matrix_world @ ME.rig.pose.bones["head"].matrix
    return hm.translation + Vector((0, 0, 0.1)) + body_fwd(ME) * 0.14


# ------------------------------------------------------------------ cameras
def P_(v):
    return lambda: v


HC = {w: (lambda ch=ch: head_pos(ch) + Vector((0, 0, -0.07))) for w, ch in CH.items()}
CROWD_S = P_(V(0.0, -1.5, 1.4))
CROWD_W = P_(V(-2.4, 1.6, 1.5))
CROWD_E = P_(V(2.6, 1.4, 1.5))
LIGHTS = P_(V(0.4, 2.4, 3.7))
TABLEV = P_(BOXTOP + V(0, 0, 0.02))
CAM = [(0.0, CROWD_W, 0.08), (1.4, STAGE, 0.06), (3.5, HC["bride"], 0.12), (6.4, HC["rezaei"], 0.14),
       (7.5, TABLEV, 0.22), (9.3, HC["rezaei"], 0.12), (9.9, HC["arin"], 0.12), (12.6, HC["mahsa"], 0.12),
       (16.4, HC["kian"], 0.12), (18.3, LIGHTS, 0.06), (19.6, HC["bride"], 0.1), (20.6, HC["mahsa"], 0.12),
       (21.3, CROWD_W, 0.08), (22.6, HC["g0"], 0.1), (23.6, CROWD_S, 0.07), (24.6, HC["kian"], 0.1),
       (25.6, CROWD_E, 0.08), (26.6, LIGHTS, 0.06), (SCR, HC["bride"], 0.35), (30.4, TABLEV, 0.25),
       (32.7, DOORP, 0.12), (35.2, HC["bride"], 0.2), (38.5, HC["arin"], 0.2), (39.8, HC["mahsa"], 0.2),
       (41.0, HC["kian"], 0.2), (55.3, HC["arin"], 0.2), (58.8, HC["mahsa"], 0.2),
       (62.4, HC["kian"], 0.2), (63.4, lambda: KI.rig.matrix_world @ KI.rig.pose.bones["spine_01"].head
                                      + body_fwd(KI) * 0.15, 0.15), (64.3, HC["kian"], 0.15),
       (65.6, HC["rezaei"], 0.2), (75.7, TABLEV, 0.12)]
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.lens, cam.data.sensor_width, cam.data.clip_start = 26, 36, 0.04
PCAM = {}
for w in ("arin", "mahsa", "kian"):
    c_ = bpy.data.objects.new(f"Cam {w}", bpy.data.cameras.new(f"Cam {w}"))
    sc.collection.objects.link(c_)
    c_.rotation_mode = "QUATERNION"
    c_.data.lens, c_.data.sensor_width, c_.data.clip_start = (22 if w == "mahsa" else 27), 36, (0.012 if w == "mahsa" else 0.07)
    PCAM[w] = c_
d_prev = q_prev = None
pq = {w: None for w in PCAM}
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
    if DANCE0 <= t <= SCR:
        k = seg(t, DANCE0, DANCE0 + 0.6)
        eye += Vector((0.012 * math.sin(t * math.pi), 0, 0.02 * abs(math.sin(t * 2 * math.pi)))) * k
    if SCR <= t < SCR + 0.5:                                 # the scream: I flinch
        eye += Vector((0, -0.02, 0.012)) * math.sin((t - SCR) / 0.5 * math.pi)
    tgt = cur()
    if tgt is None:                                          # looking down at the phone in my hands
        tgt = myph.matrix_world.translation if ("me", f) in POUT else eye + body_fwd(ME) + V(0, 0, -0.6)
    want = (tgt - eye).normalized()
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
    for w, c_ in PCAM.items():                               # the phone cameras: where the phone is, as it points
        if (w, f) not in POUT:
            continue
        pos, look = POUT[(w, f)]
        q = look.to_track_quat("-Z", "Y")
        if pq[w] is not None and pq[w].dot(q) < 0:
            q.negate()
        pq[w] = q
        c_.location = pos + look * (0.07 if w == "mahsa" else 0.01)   # selfie lens just past her hand
        c_.rotation_quaternion = q
        c_.keyframe_insert("location", frame=f)
        c_.keyframe_insert("rotation_quaternion", frame=f)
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
    for item in args[args.index("--still") + 1].split(","):
        which, tt = item.split("@") if "@" in item else ("main", item)
        tt = float(tt)
        sc.camera = cam if which == "main" else PCAM[which]
        sc.frame_set(fr(tt))
        sc.render.filepath = os.path.join(HERE, "test", f"{which}_{tt:06.2f}.png")
        bpy.ops.render.render(write_still=True)
    sc.camera = cam
if "--save" in args:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "film.blend"), compress=True)
print("FILM DONE", F0, F1, flush=True)
