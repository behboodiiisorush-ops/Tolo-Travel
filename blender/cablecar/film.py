"""«آخرین تله‌کابین» — the last gondola of the day over a Swiss gorge, at dusk in the snow. POV: «من» (my eyes).
Story / times: captions.py. World: alps.py (SET-ALPS-01). Cabin: cabin.py (PROP-GONDOLA-07). Cast: cast_cable.blend.
All four people are parented to the cabin and placed in cabin-local metres (x: door side +, y: travel direction).
    ../cast/bpy.sh film.py --still 4,20.5,49.5 [--range a,b]   test stills (seconds) -> test/still_<t>.png
    ../cast/bpy.sh film.py --save                              -> film.blend (render with chain.sh)
"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, HERE)
args = sys.argv
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_cable.blend"))
import mocap              # noqa: E402
import props as P         # noqa: E402
import anim               # noqa: E402
import cast               # noqa: E402
import lipsync            # noqa: E402
import alps               # noqa: E402
import cabin as CB        # noqa: E402
import captions as C      # noqa: E402

FPS = 24
sc = bpy.context.scene
sc.render.fps = FPS
F0, F1 = 1, int(round(C.FILM_END * FPS)) + 1
FEND = F1
if "--range" in args:
    a_, b_ = args[args.index("--range") + 1].split(",")
    F0, F1 = max(1, int(round(float(a_) * FPS)) + 1 - 30), min(F1, int(round(float(b_) * FPS)) + 1)
sc.frame_start, sc.frame_end = F0, F1
FR = range(F0, F1 + 1)
MOC = os.path.join(HERE, "..", "mocap")
END = C.FILM_END + 0.5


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


def facing_to(p, q):
    d = Vector((q[0] - p[0], q[1] - p[1]))
    return math.degrees(math.atan2(-d.x, d.y))


CLIP = {}


def clip(name):
    if name not in CLIP:
        CLIP[name] = mocap.load(os.path.join(MOC, name + ".fbx"))
    return CLIP[name]


# ------------------------------------------------------------------ world + cabin
W = alps.build()
GON = CB.build()
ROOT = GON["root"]
Y_STOP = 236.0                     # where our cabin stands in the valley station

# ------------------------------------------------------------------ characters (parented to the cabin)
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
for w, ch in CH.items():                          # brows pinned to the head bone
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
for ch in CH.values():
    ch.rig.parent = ROOT
    ch.rig.matrix_parent_inverse = Matrix.Identity(4)
ME, AR, MH, KI = (CH[k] for k in ("me", "arin", "mahsa", "kian"))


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


def idle(ch, t0, t1, pos, facing, name="breathing_idle", blend=6, src0=None, turn_from=None, turn=0.55, move=None):
    """clip `name` in place at pos; move=(t_a, t_b, pos_b) slides the root to pos_b; turn_from turns the body"""
    o = overl(t0, t1)
    if not o:
        return
    a, b = o
    s0 = (ch.seed % 7) * 0.37 if src0 is None else src0
    if turn_from is None:
        turn_from = facing
    d = (facing - turn_from + 180) % 360 - 180

    def place(j):
        t = tof(a + j)
        p = V(*pos)
        if move:
            p = p.lerp(V(*move[2]), seg(t, move[0], move[1]))
        return tuple(p), turn_from + d * seg(t, t0, t0 + turn)
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=s0 + tof(a) - t0, loop=True, in_place=True,
                place=place, blend=blend)


def walk(ch, t0, pts, speed=1.1, name="walking", blend=6):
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


def ground_sit(ch, a, b, seat=CB.SEAT_Z):
    """shift the root so the thighs rest on the cushion (keys of frames a..b only; the cabin root is at the origin)"""
    rig = ch.rig
    sc.frame_set(a + 1)
    th = min((rig.matrix_world @ rig.pose.bones[n].head).z for n in ("thigh_l", "thigh_r"))
    dz = seat + 0.07 - th
    for fc in cast_fcurves(rig):
        if fc.data_path == "location" and fc.array_index == 2:
            for kp_ in fc.keyframe_points:
                if a <= kp_.co.x <= b:
                    kp_.co.y += dz
                    kp_.handle_left.y += dz
                    kp_.handle_right.y += dz


def sit(ch, t0, t1, pos, facing, name="sitting_idle", blend=0, src0=None):
    o = overl(t0, t1)
    if not o:
        return
    a, b = o
    idle(ch, t0, t1, pos, facing, name, blend=blend, src0=src0)
    ground_sit(ch, a, b)


def stand_up(ch, t0, pos, facing, speed=1.3, blend=6):
    dur = 2.3 / speed
    o = overl(t0, t0 + dur)
    if o:
        a, b = o
        mocap.apply(ch, clip("sit_to_stand"), start=a, length=b - a + 1, offset=(pos[0], pos[1], 0.0), facing=facing,
                    src_from=(tof(a) - t0) * speed, speed=speed, blend=blend)
    return t0 + dur


def sit_down(ch, t0, pos, facing, speed=1.2, blend=6):
    """sit_to_stand played backwards (stand -> sit)"""
    dur = 2.25 / speed
    o = overl(t0, t0 + dur)
    if o:
        a, b = o
        mocap.apply(ch, clip("sit_to_stand"), start=a, length=b - a + 1, offset=(pos[0], pos[1], 0.0), facing=facing,
                    src_from=2.25 - (tof(a) - t0) * speed, speed=-speed, blend=blend)
    return t0 + dur


VIS = {w: [(0.0, True)] for w in CH}
MESHES = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "CURVES") and o.parent is not None
          and any(o in ch.objects for ch in CH.values())]
for o in MESHES:
    o["vis"] = int(not o.hide_viewport)
    o.hide_viewport = True
print("KEYING bodies", flush=True)

# --- seats (cabin-local floor metres). Bench A (y<0) faces +Y (facing 0), bench B (y>0) faces -Y (facing 180).
SY = CB.BENCH_Y + 0.17
P_ME, P_MH, P_AR, P_KI = (-0.35, -SY), (0.35, -SY), (-0.35, SY), (0.35, SY)
BOOTH_L = V(W["tal"]["booth"]["c"].x, W["tal"]["booth"]["c"].y - Y_STOP)        # the booth in cabin-local coords
OUT = {"me": (2.2, -3.1), "mahsa": (1.3, -2.9), "arin": (3.15, -2.55), "kian": (1.7, -1.05)}

# Me (POV): seat A left; lunge to my knees to hold Kian; back; out onto the platform at the end
sit(ME, 0.0, 46.95, P_ME, 0.0)
K_ME = (-0.42, -0.12)
idle(ME, 46.95, 56.3, K_ME, facing_to(K_ME, (0.5, 0.1)), "kneeling_idle", blend=10, src0=0.4)
sit(ME, 56.3, 88.0, P_ME, 0.0, blend=22)
t_ = stand_up(ME, 88.0, P_ME, 0.0)
t_ = walk(ME, t_, [(P_ME[0], P_ME[1] + 0.3), (0.55, -0.05), (1.45, -0.05), (2.3, -1.2), OUT["me"]], speed=1.05)
_f_ki = facing_to(OUT["me"], OUT["kian"])                   # I turn to Kian when he asks, then back to the booth
idle(ME, t_, 94.9, OUT["me"], facing_to(OUT["me"], BOOTH_L), turn_from=facing_to((2.3, -1.2), OUT["me"]))
idle(ME, 94.9, 96.7, OUT["me"], _f_ki, turn_from=facing_to(OUT["me"], BOOTH_L), turn=0.6)
idle(ME, 96.7, END, OUT["me"], facing_to(OUT["me"], BOOTH_L), turn_from=_f_ki, turn=0.7)
# Mahsa: seat A right (by the door); films with her phone; covers her face; out
sit(MH, 0.0, 87.2, P_MH, 0.0)
t_ = stand_up(MH, 87.2, P_MH, 0.0, speed=1.4)
t_ = walk(MH, t_, [(P_MH[0], P_MH[1] + 0.3), (0.7, 0.0), (1.4, 0.0), OUT["mahsa"]], speed=1.0)
idle(MH, t_, END, OUT["mahsa"], facing_to(OUT["mahsa"], BOOTH_L), turn_from=facing_to((1.4, 0.0), OUT["mahsa"]))
# Arin: seat B left (by the intercom on the -X wall); stands to shut the door; sits; out
for a, b_, nm in ((0.0, 0.9, "sitting_idle"), (0.9, 4.2, "sitting_talking"), (4.2, 12.4, "sitting_idle"),
                  (12.4, 16.6, "sitting_talking"), (16.6, 50.4, "sitting_idle")):
    sit(AR, a, b_, P_AR, 180.0, nm, blend=8 if a else 0)
t_ = stand_up(AR, 50.4, P_AR, 180.0, speed=1.7)
P_ARD = (0.6, 0.3)
t_ = walk(AR, t_, [(P_AR[0], P_AR[1] - 0.15), (0.1, 0.36), P_ARD], speed=0.9)
ARIN_PUSH = t_
idle(AR, t_, 55.9, P_ARD, -90.0, turn_from=facing_to((0.1, 0.36), P_ARD), turn=0.4)
t_ = walk(AR, 55.9, [P_ARD, (0.0, 0.36), (P_AR[0], P_AR[1] - 0.12)], speed=0.9)
t_ = sit_down(AR, t_, P_AR, 180.0)
sit(AR, t_, 90.4, P_AR, 180.0, blend=10)
t_ = stand_up(AR, 90.4, P_AR, 180.0, speed=1.4)
t_ = walk(AR, t_, [(P_AR[0], P_AR[1] - 0.35), (0.6, -0.05), (1.5, -0.05), OUT["arin"]], speed=1.05)
idle(AR, t_, END, OUT["arin"], facing_to(OUT["arin"], BOOTH_L), turn_from=facing_to((1.5, -0.05), OUT["arin"]))
# Kian: seat B right (next to the door): slips to his knees at the door gap, is pulled in, back to his seat
sit(KI, 0.0, 46.8, P_KI, 180.0)
K_KI0, K_KI1, K_KI2 = (0.66, 0.12), (0.8, 0.13), (0.2, 0.06)
idle(KI, 46.8, 56.6, K_KI0, 90.0, "kneeling_idle", blend=8, src0=0.1, turn_from=150.0, turn=0.4,
     move=(47.2, 49.5, K_KI1))
_kp = [(56.6, None)]
o_ = overl(49.5, 56.6)
if o_:                                    # the pull: slide the kneeling root from K_KI1 to K_KI2 (49.6 - 51.3)
    for fc in cast_fcurves(KI.rig):
        if fc.data_path == "location" and fc.array_index in (0, 1):
            for kp_ in fc.keyframe_points:
                t = tof(kp_.co.x)
                if 49.5 <= t <= 56.6:
                    u = seg(t, 49.6, 51.3)
                    v0 = K_KI1[fc.array_index]
                    v1 = K_KI2[fc.array_index]
                    kp_.co.y = v0 + (v1 - v0) * u
                    kp_.handle_left.y = kp_.handle_right.y = kp_.co.y
sit(KI, 56.6, 89.8, P_KI, 180.0, blend=24)
t_ = stand_up(KI, 89.8, P_KI, 180.0, speed=1.2)
t_ = walk(KI, t_, [(P_KI[0], P_KI[1] - 0.35), (0.7, 0.05), OUT["kian"]], speed=0.8)
idle(KI, t_, END, OUT["kian"], facing_to(OUT["kian"], (0.0, 0.0)) + 160.0, turn_from=facing_to((0.7, 0.05), OUT["kian"]))

# ------------------------------------------------------------------ the cabin's motion along the rope
S_START = 14.0
S_STOP_GOAL = 126.0
S_ARR = alps.S_TAL + (Y_STOP - alps.Y_TAL0)
SLIP = 0.9                                        # the clamp slips down the rope at the CRACK
DT = 1.0 / 240


def v_phase(t, vc, vc2):
    if t < C.LEAVE:
        return 0.0
    if t < C.LEAVE + 3.0:
        return vc * seg(t, C.LEAVE, C.LEAVE + 3.0)
    if t < C.STOP:
        return vc
    if t < C.STOP + 0.7:
        return vc * (1 - (t - C.STOP) / 0.7)
    if t < C.MOVE2:
        return 0.0
    if t < C.MOVE2 + 2.2:
        return vc2 * seg(t, C.MOVE2, C.MOVE2 + 2.2)
    if t < 82.5:
        return vc2
    if t < C.ARRIVE:
        return vc2 + (0.8 - vc2) * seg(t, 82.5, C.ARRIVE)
    if t < C.ARRIVE + 1.6:
        return 0.8 * (1 - seg(t, C.ARRIVE, C.ARRIVE + 1.6))
    return 0.0


def integrate(vc, vc2):
    n = int((END + 1) / DT) + 2
    ts = np.arange(n) * DT
    vs = np.array([v_phase(t, vc, vc2) for t in ts])
    ss = S_START + np.concatenate([[0], np.cumsum((vs[1:] + vs[:-1]) / 2 * DT)])
    return ts, vs, ss


# solve the two cruise speeds so that we stop over the gorge and arrive in the valley station
vc = 7.3
for _ in range(3):
    ts, vs, ss = integrate(vc, 10.0)
    vc *= (S_STOP_GOAL - S_START) / (ss[int(C.MOVE2 / DT)] - S_START)
vc2 = 10.0
for _ in range(4):
    ts, vs, ss = integrate(vc, vc2)
    gone = ss[-1] - ss[int(C.MOVE2 / DT)]
    vc2 *= (S_ARR - SLIP - ss[int(C.MOVE2 / DT)]) / gone
ts, vs, ss = integrate(vc, vc2)
ss = ss + SLIP * np.array([seg(t, C.CRACK, C.CRACK + 0.22) for t in ts])
acc = np.gradient(np.gradient(ss, DT), DT)
print(f"SPEEDS vc={vc:.2f} vc2={vc2:.2f} stop s={ss[int(30 / DT)]:.1f} end s={ss[-1]:.1f} (goal {S_ARR:.1f})")


def pend(force, damp, eq_fn, k=0.16, L=CB.HANG):
    """damped pendulum angle driven by the clamp acceleration (scaled by k: the rope and the hanger absorb a lot)"""
    th, om = 0.0, 0.0
    out = np.zeros(len(ts))
    w2 = 9.81 / L
    for i, t in enumerate(ts):
        eq = eq_fn(t)
        al = -w2 * math.sin(th - eq) - k * force[i] / L * math.cos(th) - damp(t) * om
        om += al * DT
        th += om * DT
        out[i] = th
    return out


def kick(t, t0, amp, dur=0.25):
    return amp * math.exp(-((t - t0) / dur) ** 2) if abs(t - t0) < 4 * dur else 0.0


force_p = acc.copy()
force_p += np.array([kick(t, C.PYLON - 0.1, 3.0, 0.15) - kick(t, C.CRACK, 9.0, 0.08) for t in ts])
pitch = pend(force_p, lambda t: 0.32 if t < 80 else 1.2, lambda t: 0.0)
ROLL_EQ = [(0.0, 0.0), (C.CRACK, math.radians(9)), (46.55, math.radians(12.5)), (C.MOVE2, math.radians(10)),
           (78.0, math.radians(4)), (83.6, 0.0)]


def roll_eq(t):
    v = 0.0
    for i, (a, x) in enumerate(ROLL_EQ):
        if t >= a:
            nxt = ROLL_EQ[i + 1] if i + 1 < len(ROLL_EQ) else None
            if nxt and a >= C.MOVE2:
                v = x + (nxt[1] - x) * seg(t, a, nxt[0])
            else:
                v = x
    return v


force_r = np.array([kick(t, C.GUST, 6.0, 0.5) + kick(t, C.GUST + 1.4, -3.0, 0.5) + kick(t, 46.55, 4.0, 0.12)
                    + kick(t, 30.0, 1.2, 0.8) + kick(t, 58.0, -1.0, 0.8) for t in ts])
roll = pend(-force_r, lambda t: 0.5 if t < 83 else 2.5, roll_eq, k=1.0)
drop = np.array([-0.28 * seg(t, C.CRACK, C.CRACK + 0.12) + 0.28 * seg(t, 78.0, 83.6) * (t > 60) for t in ts])
# tiny high-frequency rumble while moving (rope over the sheaves)
rng = np.random.RandomState(3)
rumble = np.convolve(rng.randn(len(ts)), np.ones(30) / 30, "same") * 0.004


def cabin_state(t):
    i = min(len(ts) - 1, max(0, int(round(t / DT))))
    clamp, _ = alps.rope(ss[i])
    return clamp, pitch[i], roll[i], drop[i] + rumble[i] * min(1.0, vs[i] / 3.0)


def cabin_matrix(t):
    clamp, pi_, ro, dz = cabin_state(t)
    R = Euler((pi_, ro, 0.0), "XYZ").to_matrix().to_4x4()
    return Matrix.Translation(clamp + V(0, 0, dz)) @ R @ Matrix.Translation(V(0, 0, -CB.HANG))


ROOT.rotation_mode = "XYZ"
for f in range(1, FEND + 1):
    t = tof(f)
    clamp, pi_, ro, dz = cabin_state(t)
    m = cabin_matrix(t)
    ROOT.location = m.translation
    ROOT.rotation_euler = (pi_, ro, 0.0)
    ROOT.keyframe_insert("location", frame=f)
    ROOT.keyframe_insert("rotation_euler", frame=f)

# the other cabins on both lines (dark, empty), 60 m apart; they all stop and start with us
OTHERS = []
for k, (line_x, off) in enumerate([(0.0, 60.0), (0.0, 120.0), (0.0, -60.0), (alps.RET_X, 30.0), (alps.RET_X, 90.0),
                                   (alps.RET_X, 150.0), (alps.RET_X, -30.0)]):
    o = CB.build(interior=False, name=f"Cabin {k + 1:02d}")
    OTHERS.append((o["root"], line_x, off, o))
for f in range(1, FEND + 1):
    t = tof(f)
    i = min(len(ts) - 1, int(round(t / DT)))
    for r, x_, off, o in OTHERS:
        s = ss[i] + off if x_ == 0.0 else alps.S_END - (ss[i] + off)
        hide = not (alps.S_TOP + 4 < s < alps.S_TAL - 2)
        p, _ = alps.rope(s, x_)
        sw = 0.04 * math.sin(t * 1.6 + off) + (pitch[i] * 0.6 if x_ == 0.0 else -pitch[i] * 0.6)
        r.location = p + V(0, 0, -CB.HANG) + V(0, CB.HANG * math.sin(sw), 0)
        r.rotation_euler = (sw, 0.02 * math.sin(t + off), 0 if x_ == 0.0 else math.pi)
        r.keyframe_insert("location", frame=f)
        r.keyframe_insert("rotation_euler", frame=f)
        if r.get("hid") != int(hide):
            r["hid"] = int(hide)
            for c_ in r.children_recursive:
                c_.hide_render = hide
                c_.keyframe_insert("hide_render", frame=f)
for r, x_, off, o in OTHERS:
    CB.slide_doors(o, 1, 0, 0)

# ------------------------------------------------------------------ doors, display, lights
la, lb = GON["doors"]
for t, a_, b_ in ((0.0, 0.38, 0.38), (C.DOORS_SHUT[0], 0.38, 0.38), (C.DOORS_SHUT[1], 0.0, 0.0),
                  (C.DOOR_GAP[0], 0.0, 0.0), (C.DOOR_GAP[1], 0.0, 0.32), (ARIN_PUSH + 0.3, 0.0, 0.32),
                  (C.DOOR_SHUT2, 0.0, 0.0), (C.DOORS_OPEN, 0.0, 0.0), (C.DOORS_OPEN + 1.1, 0.38, 0.38),
                  (96.6, 0.38, 0.38), (97.9, 0.0, 0.0)):
    CB.slide_doors(GON, max(1, fr(t)), a_, b_)


def gap_of(t):
    return lb.location.y


CB.show_display(GON, 0, 1)
CB.show_display(GON, 1, fr(C.STOP + 0.4))
CB.show_display(GON, 2, fr(C.MOVE2 - 0.2))
led, red = GON["led"], GON["red"]
led_em = GON["led_mat"].node_tree.nodes["Emission"].inputs["Strength"]
red_em = GON["red_mat"].node_tree.nodes["Emission"].inputs["Strength"]
LED_E, LED_S = led.data.energy, led_em.default_value
for f in range(1, FEND + 1):
    t = tof(f)
    on = 1.0
    if C.LIGHTS_OFF <= t < C.LIGHTS_ON:
        on = 0.0
        if t < C.LIGHTS_OFF + 0.7:                                       # it flickers before it dies
            on = 1.0 if int(t * 13) % 3 == 0 else 0.15
    elif C.LIGHTS_ON <= t < C.LIGHTS_ON + 0.5:
        on = 1.0 if int(t * 17) % 2 == 0 else 0.3
    rv = 0.0
    if C.RED_ON <= t < C.LIGHTS_ON + 0.4:
        rv = 0.75 + 0.25 * math.sin((t - C.RED_ON) * 2.2)
    led.data.energy = LED_E * on
    led_em.default_value = LED_S * on
    red.data.energy = 85.0 * rv
    red_em.default_value = 40.0 * rv
    led.data.keyframe_insert("energy", frame=f)
    led_em.keyframe_insert("default_value", frame=f)
    red.data.keyframe_insert("energy", frame=f)
    red_em.keyframe_insert("default_value", frame=f)

# the snow must not fall inside the cabin: flakes inside the cabin box (in the cabin's own space) turn transparent
snm = W["snow"].data.materials[0]
nt = snm.node_tree
outn = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
emn = outn.inputs["Surface"].links[0].from_node
tc = nt.nodes.new("ShaderNodeTexCoord")
tc.object = ROOT
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(tc.outputs["Object"], sep.inputs[0])
fac = None
for comp, lo, hi in (("X", -1.1, 1.15), ("Y", -0.95, 0.95), ("Z", -0.3, 2.5)):
    g1 = nt.nodes.new("ShaderNodeMath")
    g1.operation = "GREATER_THAN"
    nt.links.new(sep.outputs[comp], g1.inputs[0])
    g1.inputs[1].default_value = lo
    l1 = nt.nodes.new("ShaderNodeMath")
    l1.operation = "LESS_THAN"
    nt.links.new(sep.outputs[comp], l1.inputs[0])
    l1.inputs[1].default_value = hi
    mm = nt.nodes.new("ShaderNodeMath")
    mm.operation = "MULTIPLY"
    nt.links.new(g1.outputs[0], mm.inputs[0])
    nt.links.new(l1.outputs[0], mm.inputs[1])
    if fac is None:
        fac = mm
    else:
        m2 = nt.nodes.new("ShaderNodeMath")
        m2.operation = "MULTIPLY"
        nt.links.new(fac.outputs[0], m2.inputs[0])
        nt.links.new(mm.outputs[0], m2.inputs[1])
        fac = m2
tr = nt.nodes.new("ShaderNodeBsdfTransparent")
mx = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(fac.outputs[0], mx.inputs[0])
nt.links.new(emn.outputs[0], mx.inputs[1])
nt.links.new(tr.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], outn.inputs["Surface"])

# ------------------------------------------------------------------ props: the phones
SCR_CAM = P.image("Phone cam screen", os.path.join(HERE, "tex", "phone_cam.png"), 1.6, 0.2)
SCR_NONET = P.image("Phone nonet screen", os.path.join(HERE, "tex", "phone_nonet.png"), 1.6, 0.2)
PH_BODY = P.mat("Phone body", (0.05, 0.05, 0.06), 0.3, 0.6)


def phone(name, scr, case=(0.05, 0.05, 0.06)):
    body = P.box((0, 0, 0), (0.072, 0.152, 0.008), P.mat(name + " case", case, 0.35, 0.3), name, bevel=0.003)
    s = P.plane((0, 0, 0.0042), (0.066, 0.144), scr, name=name + " screen")
    s.parent = body
    body.rotation_mode = "QUATERNION"
    return body


PH_MH = phone("Mahsa phone", SCR_CAM, (0.75, 0.55, 0.6))
PH_MH.parent = ROOT
PH_FALL = phone("Mahsa phone falling", SCR_CAM, (0.75, 0.55, 0.6))
PH_ME = phone("My phone", SCR_NONET)
PH_ME.parent = ROOT
for o, ranges in ((PH_FALL, [(0, True), (C.PHONE_OUT, False), (C.PHONE_OUT + 3.0, True)]),
                  (PH_ME, [(0, True), (C.PHONE_UP - 0.5, False), (C.PHONE_DOWN + 0.6, True)]),
                  (PH_MH, [(0, True), (4.45, False), (C.PHONE_OUT, True)])):
    for t, h in ranges:
        for oo in [o] + list(o.children):
            oo.hide_render = h
            oo.keyframe_insert("hide_render", frame=max(1, fr(t)))
ph_light = P.area_light((0, 0, 0), (0, 0, 1), 0.0, size=0.08, color=(0.85, 0.9, 1.0), name="My phone glow")
ph_light.parent = PH_ME

# ------------------------------------------------------------------ IK hands + look targets (cabin-local, keyed per frame)
IKT = {}


def ik(ch, side):
    key = (ch.who, side)
    if key not in IKT:
        tg = P.empty(f"{ch.who} hand {side}")
        tg.parent = ROOT
        c = ch.rig.pose.bones[f"lowerarm_{side}"].constraints.new("IK")
        c.target, c.chain_count, c.influence = tg, 2, 0.0
        c.keyframe_insert("influence", frame=1)
        IKT[key] = (tg, c, {})
    return IKT[key]


NECKT = {}
for w, ch in CH.items():
    if w == "me":
        continue
    tg = P.empty(f"{w} look target")
    tg.parent = ROOT
    for bone, infl in (("neck_01", 0.45), ("head", 1.0)):
        pb = ch.rig.pose.bones[bone]
        fwd = pb.bone.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0))
        ax = max((("TRACK_X", fwd.x), ("TRACK_NEGATIVE_X", -fwd.x), ("TRACK_Z", fwd.z), ("TRACK_NEGATIVE_Z", -fwd.z)),
                 key=lambda a_: a_[1])[0]
        c = pb.constraints.new("LOCKED_TRACK")
        c.target, c.lock_axis, c.track_axis, c.influence = tg, "LOCK_Y", ax, infl
    NECKT[w] = tg


def bone_local(ch, name, head=True):
    """a bone's head (or tail) in cabin-local coordinates (the rig is parented to the cabin root)"""
    pb = ch.rig.pose.bones[name]
    return ch.rig.matrix_local @ (pb.head if head else pb.tail)


def head_l(ch):
    pb = ch.rig.pose.bones["head"]
    return (ch.rig.matrix_local @ pb.matrix).translation + Vector((0, 0, 0.1))


def fwd_l(ch):
    v = ch.rig.matrix_local.to_3x3() @ Vector((0, -1, 0))
    v.z = 0
    return v.normalized() if v.length > 1e-4 else Vector((0, 1, 0))


def to_local(p_world, t):
    return cabin_matrix(t).inverted() @ p_world


CLAMP_L = V(0, 0, 3.2)
GAP_L = V(1.0, 0.16, 0.55)
DISP_L = V(0.99, 0.0, 1.97)
INTERCOM_L = V(-0.95, 0.75, 1.3)
FRONT_L = V(0.0, 4.0, 0.4)
PYLON_W = V(-3.0, alps.Y_PYL, alps.Z_PYL + 1.0)
GORGE_W = V(0.0, 150.0, 112.0)
TAL_W = V(0.0, 238.0, 213.0)
BOOTH_W = W["tal"]["booth"]["c"] + V(0, 0, 1.2)
CLOCK_W = V(W["tal"]["xa"] + 0.5, (W["tal"]["ya"] + W["tal"]["yb"]) / 2 + 6, alps.Z_TAL + 5.2)


def gaze(w, t):
    """what w looks at (a cabin-local point or None)"""
    if t >= 88.0:
        if w == "kian" and t < 95.0:
            return to_local(BOOTH_W, t)
        if t >= 95.0 and w != "kian":
            return head_l(KI)
        if w == "kian":
            return head_l(ME) if t < 97.6 else to_local(BOOTH_W, t)
        return to_local(BOOTH_W, t) if t > 90.0 else None
    if 38.4 <= t < 42.5:
        return CLAMP_L
    if 42.5 <= t < 44.6:
        return GAP_L if w != "mahsa" or t > 43.1 else PH_MH.location.copy()
    if 46.8 <= t < 55.6 and w != "kian":
        return head_l(KI) if not (w == "arin" and t >= ARIN_PUSH) else GAP_L + V(0, 0.1, 0.5)
    if 46.8 <= t < 55.6 and w == "kian":
        return head_l(ME)
    if w == "mahsa" and 4.6 <= t < 19.6 and not (6.0 <= t < 9.6):
        return FRONT_L + V(0.8, 0, -1.5)
    if w == "mahsa" and 45.2 <= t < 61.0:
        return V(0.35, 0.3, 0.3)                                          # head down, hands at her face
    if w == "kian" and 9.6 <= t < 19.6:
        return V(0.3, 0.1, 0.05)                                          # won't look down... looks at his shoes
    if w == "arin" and 28.2 <= t < 33.9:
        return INTERCOM_L
    if 25.8 <= t < 28.0:
        return DISP_L
    if 68.4 <= t < 69.4:
        return DISP_L
    if 69.4 <= t < 85.0 and w != "arin":
        return FRONT_L if t > 72 else DISP_L
    cur = None
    for a, b, who, _ in C.LINES:
        if a - 0.2 <= t <= b + 0.5:
            cur = who
    if cur is None:
        return None
    if cur == w:
        return head_l({"arin": KI if t < 17 else MH, "mahsa": AR, "kian": AR}.get(w, ME))
    return head_l(CH[cur]) if cur != "me" else head_l(ME)


prev = {w: None for w in NECKT}
G_HOLD = {}
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    # --- Mahsa's phone: filming out of the window (right hand), then it drops and slides out of the gap
    tg, c, _ = ik(MH, "r")
    hm = head_l(MH)
    if 4.4 <= t < C.PHONE_DROP:
        p = hm + V(0.05, 0.32, -0.2) + V(0.02 * math.sin(t * 0.9), 0.0, 0.015 * math.sin(t * 1.3))
        tg.location = p
        c.influence = seg(t, 4.4, 5.0)
        PH_MH.location = p + V(-0.02, 0.03, 0.06)
        PH_MH.rotation_quaternion = Euler((math.radians(80), 0, 0), "XYZ").to_quaternion()
    elif C.PHONE_DROP <= t < C.PHONE_OUT:
        u = seg(t, C.PHONE_DROP, C.PHONE_DROP + 0.3)
        p0 = hm + V(0.07, 0.35, -0.14)
        p1 = V(0.5, -0.12, 0.006)
        if t < C.PHONE_DROP + 0.3:
            p = p0.lerp(p1, u)
            p.z = p0.z + (p1.z - p0.z) * ((t - C.PHONE_DROP) / 0.3) ** 2
        else:
            u2 = seg(t, C.PHONE_DROP + 0.3, C.PHONE_OUT)
            p = p1.lerp(V(1.17, 0.17, 0.0), u2)
        PH_MH.location = p
        PH_MH.rotation_quaternion = Euler((0, 0, 0.6 + 4.0 * seg(t, C.PHONE_DROP, C.PHONE_OUT)), "XYZ").to_quaternion()
        tg.location = hm + V(0.05, 0.32, -0.2)
        c.influence = 1 - seg(t, C.PHONE_DROP, C.PHONE_DROP + 0.3)
    else:
        c.influence = 0.0
    tg.keyframe_insert("location", frame=f)
    c.keyframe_insert("influence", frame=f)
    PH_MH.keyframe_insert("location", frame=f)
    PH_MH.keyframe_insert("rotation_quaternion", frame=f)
    # --- Mahsa covers her face (both hands), 45.2 - 61
    for side, sx in (("l", -0.06), ("r", 0.06)):
        if side == "r" and t < C.PHONE_OUT:
            continue
        tg, c, _ = ik(MH, side)
        fw = fwd_l(MH)
        rt = Vector((fw.y, -fw.x, 0))
        tg.location = hm + fw * 0.12 + rt * sx + V(0, 0, -0.12)
        c.influence = seg(t, 45.2, 45.8) * (1 - seg(t, 60.6, 61.4))
        tg.keyframe_insert("location", frame=f)
        c.keyframe_insert("influence", frame=f)
    # --- Arin: the intercom (right hand), then both hands on the sliding door
    tg, c, _ = ik(AR, "r")
    if t < 40.0:
        tg.location = INTERCOM_L + V(0.06, 0, 0) + (V(0.07, 0, 0) if 28.6 <= t < 28.9 else V(0, 0, 0))
        c.influence = seg(t, 28.2, 28.6) * (1 - seg(t, 33.5, 34.1))
    else:
        tg.location = V(1.04, gap_of(t) + 0.04, 1.08)
        c.influence = seg(t, ARIN_PUSH - 0.2, ARIN_PUSH + 0.3) * (1 - seg(t, 55.5, 55.9))
    tg.keyframe_insert("location", frame=f)
    c.keyframe_insert("influence", frame=f)
    tg, c, _ = ik(AR, "l")
    tg.location = V(1.04, gap_of(t) + 0.04, 1.32)
    c.influence = seg(t, ARIN_PUSH - 0.2, ARIN_PUSH + 0.3) * (1 - seg(t, 55.5, 55.9))
    tg.keyframe_insert("location", frame=f)
    c.keyframe_insert("influence", frame=f)
    # --- me and Kian: hands meet (49.3 - 53.6)
    hk = head_l(KI)
    hme = bone_local(ME, "neck_01")
    G = hme.lerp(hk, 0.5) + V(0, 0, -0.32)
    for side, sy in (("l", 0.05), ("r", -0.05)):
        for ch_, k_ in ((ME, 1), (KI, -1)):
            tg, c, _ = ik(ch_, side)
            tg.location = G + V(0, sy * k_, 0) + (hk - hme).normalized() * 0.03 * k_
            c.influence = seg(t, C.GRAB - 0.35, C.GRAB) * (1 - seg(t, 53.4, 54.2))
            tg.keyframe_insert("location", frame=f)
            c.keyframe_insert("influence", frame=f)
    # --- my phone (right hand): «Kein Netz»
    # --- the heads
    for w, tgn in NECKT.items():
        ch = CH[w]
        cur = gaze(w, t)
        hp = head_l(ch)
        bf = fwd_l(ch)
        want = (cur - hp) if cur is not None else bf.copy()
        flat = Vector((want.x, want.y, 0))
        if flat.length < 1e-4:
            flat = bf.copy()
        ang = bf.xy.angle_signed(flat.xy)
        ang = max(-math.radians(78), min(math.radians(78), ang))
        c_, s_ = math.cos(-ang), math.sin(-ang)
        d = Vector((bf.x * c_ - bf.y * s_, bf.x * s_ + bf.y * c_, 0)).normalized()
        d.z = max(-0.7, min(0.65, want.normalized().z)) if cur is not None else -0.05
        d = d if prev[w] is None else prev[w].lerp(d, 0.22).normalized()
        prev[w] = d
        tgn.location = hp + d * 2.0
        tgn.keyframe_insert("location", frame=f)

# ------------------------------------------------------------------ faces: lips on the generated voices
LS = lipsync.Voices(fps=FPS)
VOICES = os.path.join(HERE, "voices")
HAVE = []
for n, (a, b, who, _) in enumerate(C.LINES, 1):
    pth = os.path.join(VOICES, f"L{n:02d}.wav")
    if os.path.exists(pth):
        LS.add(who, pth, start=a)
        HAVE.append(n)
print("VOICES", HAVE, flush=True)
LN = {w: [(a, b, n) for n, (a, b, who, _) in enumerate(C.LINES, 1) if who == w] for w in CH}


def talking(w, t):
    for a, b, n in LN[w]:
        if a <= t <= b + 1.5:
            if n in HAVE:
                return LS.level(w, t)
            return a <= t <= b
    return False


WORRY = {"arin": [(0, 0.0), (C.STOP, 0.9), (C.CRACK, 1.8), (61.0, 1.2), (C.MOVE2, 0.5), (C.ARRIVE, 0.6), (92.0, 1.4)],
         "mahsa": [(0, 0.0), (C.STOP, 1.2), (C.CRACK, 2.0), (C.MOVE2, 1.0), (89.0, 0.6), (92.0, 1.5)],
         "kian": [(0, 0.8), (C.STOP, 1.6), (C.CRACK, 2.0), (C.MOVE2, 1.3), (89.0, 0.8), (93.0, 1.9)],
         "me": [(0, 0.0)]}
SMILE = {"arin": [(0, 0.8), (C.STOP, 0.0)], "mahsa": [(0, 0.9), (C.STOP, 0.0), (89.0, 0.3), (92.0, 0.0)],
         "kian": [(0, 0.0)], "me": [(0, 0.0)]}


def step(Ls, t):
    v = 0.0
    for a_, x in Ls:
        if t >= a_:
            v = x
    return v


for w, ch in CH.items():
    sk = ch.body.data.shape_keys
    for f in FR:
        t = tof(f)
        st = dict(t=t, seed=ch.seed, worry=step(WORRY.get(w, []), t), smile=step(SMILE.get(w, []), t),
                  talking=talking(w, t), zombie=0.0, scream=0.0)
        fc_ = anim.face(st)
        if w == "kian" and 9.6 <= t < 16.5:                               # eyes squeezed shut
            fc_["eye-left-closure"] = fc_["eye-right-closure"] = 0.95
        for kname, val in fc_.items():
            if kname in ch.keys:
                ch._put(sk, f'key_blocks["{kname}"].value', 0, f, max(0.0, min(1.0, val)))
    ch.flush()

# ------------------------------------------------------------------ me: no head in my own eyes
_mine = list(ME.objects) + [o for o in bpy.data.objects if (o.name.startswith("Me ") or o.name.startswith("Me."))
                           and o not in ME.objects]          # (scalp, hair cards, brows are loose objects)
for o in _mine:
    nm = o.name.lower()
    if o.type in ("MESH", "CURVE") and o is not ME.body and not any(s in nm for s in ("hooded", "jeans", "trousers",
                                                                                      "boots", "jacket")):
        if o.animation_data:
            o.animation_data_clear()
        o.hide_render = True
        o.hide_viewport = True
_hv = ME.body.vertex_groups.new(name="pov_hide")             # head + neck: no neck stump when I look over my shoulder
_gi = {ME.body.vertex_groups[n].index for n in ("head", "neck") if n in ME.body.vertex_groups}
_hv.add([v.index for v in ME.body.data.vertices if any(g.group in _gi and g.weight > 0.35 for g in v.groups)], 1.0,
        "REPLACE")
_md = ME.body.modifiers.new("Hide my head", "MASK")
_md.vertex_group, _md.invert_vertex_group, _md.threshold = "pov_hide", True, 0.5
for o in ME.objects:
    if "hooded" in o.name.lower() or "jacket" in o.name.lower():           # the hood would hang in front of my eyes
        vg = o.vertex_groups.get("head") or o.vertex_groups.get("neck")
        if vg:
            mk = o.modifiers.new("Hide hood", "MASK")
            mk.vertex_group, mk.invert_vertex_group, mk.threshold = vg.name, True, 0.35

# ------------------------------------------------------------------ the booth chair: turns a little by itself at the end
chair = W["tal"]["booth"]["chair"]
chair.rotation_euler = (0, 0, math.radians(200))
chair.keyframe_insert("rotation_euler", frame=1)
chair.keyframe_insert("rotation_euler", frame=fr(97.6))
chair.rotation_euler = (0, 0, math.radians(232))
chair.keyframe_insert("rotation_euler", frame=fr(99.0))

# ------------------------------------------------------------------ POV camera (my eyes), keyed per frame in the world
def eye_l():
    pb = ME.rig.pose.bones["head"]
    m = ME.rig.matrix_local @ pb.matrix
    return m.translation + fwd_l(ME) * 0.09 + Vector((0, 0, 0.09))


def Lc(p):
    return ("L", p)


def Wc(p):
    return ("W", p)


def Hc(w):
    return ("H", w)


CAM = [
    (0.0, Lc(V(1.0, 0.0, 1.2)), 0.3),          # the doors slide shut
    (0.9, Hc("arin"), 0.35),
    (3.6, Lc(V(-0.1, 4.0, 0.9)), 0.12),        # out of the front: the platform runs out, the gorge opens
    (5.9, Hc("mahsa"), 0.35),
    (7.6, Lc(V(1.0, 0.7, 1.2)), 0.08),         # down into the gorge, out of the side window
    (9.5, Hc("kian"), 0.35),
    (12.5, Hc("arin"), 0.35),
    (14.4, Wc(PYLON_W), 0.12),                 # the pylon comes at us, the sheaves pass overhead
    (15.2, Hc("kian"), 0.3),                   # it passes above the roof: Kian shuts his eyes
    (16.6, Wc(GORGE_W + V(30, 0, 0)), 0.1),
    (19.6, Lc(V(0.2, 2.5, 1.6)), 0.4),         # STOP: thrown forward
    (20.4, Hc("mahsa"), 0.45),
    (22.4, Hc("arin"), 0.4),
    (25.8, Lc(DISP_L), 0.3),                   # STÖRUNG
    (28.0, Lc(INTERCOM_L), 0.3),
    (29.6, Hc("arin"), 0.35),
    (33.3, ("PH", None), 0.4),                 # my phone: Kein Netz
    (37.9, Hc("kian"), 0.4),
    (39.1, Lc(V(0.0, 0.15, 2.0)), 0.15),  # the creak above us
    (C.CRACK, Lc(GAP_L), 0.55),                # CRACK: the door slides open
    (43.0, ("PHM", None), 0.5),                # Mahsa's phone slides out
    (C.PHONE_OUT, ("PHF", None), 0.4),         # ... and falls into the dark
    (45.0, Hc("mahsa"), 0.45),
    (46.7, Hc("kian"), 0.5),
    (C.GRAB - 0.3, ("G", None), 0.4),          # our hands
    (50.7, Hc("kian"), 0.35),
    (52.0, Hc("arin"), 0.35),                  # Arin shoves the door shut
    (53.4, Lc(V(0.97, 0.12, 1.2)), 0.35),
    (55.5, Hc("mahsa"), 0.3),
    (60.9, Hc("arin"), 0.3),
    (65.0, Hc("kian"), 0.35),
    (68.0, Lc(V(0.0, 0.0, 2.05)), 0.35),       # the light comes back
    (68.6, Lc(DISP_L), 0.4),
    (69.4, Hc("arin"), 0.35),
    (72.2, Wc(TAL_W), 0.1),                    # out of the front: the valley station
    (76.0, Hc("mahsa"), 0.25),
    (78.2, Wc(TAL_W), 0.15),
    (83.4, Wc(BOOTH_W), 0.12),                 # rolling in: the dark booth
    (86.6, Lc(V(1.1, 0.0, 1.2)), 0.3),         # the doors open
    (88.4, ("WALK", None), 0.12),
    (88.9, Hc("mahsa"), 0.25),
    (90.6, Wc(BOOTH_W), 0.15),                 # nobody inside, the chair
    (91.9, Hc("arin"), 0.3),
    (93.6, Wc(CLOCK_W), 0.2),                  # 18:47
    (94.8, Hc("kian"), 0.35),
    (96.9, Wc(BOOTH_W + V(0.1, 0.4, -0.35)), 0.22),  # the chair turns
]


def resolve(tgt, t, eye_w):
    kind, x = tgt
    M_ = cabin_matrix(t)
    if kind == "L":
        return M_ @ x
    if kind == "W":
        return x
    if kind == "H":
        return M_ @ (head_l(CH[x]) + V(0, 0, -0.06))
    if kind == "PH":
        return PH_ME.matrix_world.translation
    if kind == "PHM":
        return PH_MH.matrix_world.translation
    if kind == "PHF":
        return PH_FALL.matrix_world.translation
    if kind == "G":
        return M_ @ IKT[("me", "r")][0].location
    if kind == "WALK":
        return M_ @ (head_l(ME) + fwd_l(ME) * 3.0 + V(0, 0, -0.4))


# the falling phone (world): starts where the sliding one left the gap
sc.frame_set(fr(C.PHONE_OUT))
p_out = PH_MH.matrix_world.translation.copy()
v_out = (cabin_matrix(C.PHONE_OUT).to_3x3() @ V(1.0, 0.1, 0.0)) * 0.9
for f in range(fr(C.PHONE_OUT), min(FEND, fr(C.PHONE_OUT + 3.0)) + 1):
    t = tof(f) - C.PHONE_OUT
    PH_FALL.location = p_out + v_out * t + V(0, 0, -4.905 * t * t)
    PH_FALL.rotation_quaternion = Euler((t * 7.0, t * 4.0, t * 2.0), "XYZ").to_quaternion()
    PH_FALL.keyframe_insert("location", frame=f)
    PH_FALL.keyframe_insert("rotation_quaternion", frame=f)

cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.lens, cam.data.sensor_width, cam.data.clip_start = 26, 36, 0.04
SHAKE = [(C.LEAVE, 0.012, 0.5), (C.PYLON - 0.1, 0.03, 0.6), (C.STOP, 0.05, 0.8), (C.CRACK, 0.09, 0.9),
         (46.55, 0.05, 0.6), (C.GRAB, 0.03, 0.8), (C.DOOR_SHUT2, 0.02, 0.4), (C.MOVE2, 0.04, 0.8)]
d_prev = q_prev = None
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    cur, sp = CAM[0][1], CAM[0][2]
    for a_, x, s_ in CAM:
        if t >= a_:
            cur, sp = x, s_
    M_ = cabin_matrix(t)
    el = eye_l()
    # my phone in my right hand, in front of my eyes (33.4 - 37.8)
    up_ = seg(t, C.PHONE_UP - 0.4, C.PHONE_UP + 0.2) * (1 - seg(t, C.PHONE_DOWN, C.PHONE_DOWN + 0.5))
    fw = fwd_l(ME)
    ph_l = el + fw * 0.3 + V(0.06, 0, -0.17) + V(0, 0, -0.35) * (1 - up_)
    PH_ME.location = ph_l
    PH_ME.rotation_quaternion = (fw.to_track_quat("Y", "Z") @ Euler((math.radians(55), 0, 0)).to_quaternion())
    PH_ME.keyframe_insert("location", frame=f)
    PH_ME.keyframe_insert("rotation_quaternion", frame=f)
    ph_light.data.energy = 0.6 * up_
    ph_light.data.keyframe_insert("energy", frame=f)
    tg, c, _ = ik(ME, "r")
    if t < 45.0:
        tg.location = ph_l + V(0.05, -0.03, -0.15)
        c.influence = up_
        tg.keyframe_insert("location", frame=f)
        c.keyframe_insert("influence", frame=f)
    sc.frame_set(f)
    eye = M_ @ el
    for t0, amp, dur in SHAKE:
        if t0 <= t < t0 + dur:
            k_ = amp * (1 - (t - t0) / dur)
            eye += V(k_ * math.sin(t * 61), k_ * math.sin(t * 47 + 1), k_ * math.sin(t * 53 + 2))
    eye += V(0.004 * math.sin(t * 1.3), 0.003 * math.sin(t * 1.7 + 1), 0.004 * math.sin(t * 1.1 + 2))
    tp = resolve(cur, t, eye)
    want = (tp - eye).normalized()
    d = want if d_prev is None else d_prev.lerp(want, sp).normalized()
    d_prev = d
    # the horizon tilts with the cabin (my head rolls with it, a bit less)
    _, _, ro, _ = cabin_state(t)
    up = (Euler((0, ro * 0.7, 0)).to_matrix() @ V(0, 0, 1))
    q = d.to_track_quat("-Z", "Y")
    side = d.cross(up)
    if side.length > 1e-4:
        up2 = side.cross(d).normalized()
        cam_up = q @ V(0, 1, 0)
        ang = cam_up.angle(up2)
        if cam_up.cross(up2).dot(d) < 0:
            ang = -ang
        q = q @ Euler((0, 0, -ang)).to_quaternion()
    if q_prev is not None and q_prev.dot(q) < 0:
        q.negate()
    q_prev = q
    cam.location = eye
    cam.rotation_quaternion = q
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    alps.snow_at(W["snow"], eye, t)
    W["snow"].keyframe_insert("location", frame=f)
for fc in cast_fcurves(W["snow"]):
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT"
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
if "--probe" in args:
    for tt in args[args.index("--probe") + 1].split(","):
        sc.frame_set(fr(float(tt)))
        for w, ch in CH.items():
            print("PROBE", tt, w, tuple(round(v, 2) for v in head_l(ch)), flush=True)
if "--rays" in args:                      # which objects fill the POV frame (a 5x7 grid of rays from the camera)
    dg = bpy.context.evaluated_depsgraph_get()
    for tt in args[args.index("--rays") + 1].split(","):
        sc.frame_set(fr(float(tt)))
        dg = bpy.context.evaluated_depsgraph_get()
        mw = cam.matrix_world
        hits = {}
        for iy in range(7):
            for ix in range(5):
                v_ = V(((ix + 0.5) / 5 - 0.5) * 36 * 9 / 16, ((iy + 0.5) / 7 - 0.5) * 36, -cam.data.lens)
                d_ = (mw.to_3x3() @ v_).normalized()
                ok, loc, nrm, idx, ob_, _ = sc.ray_cast(dg, mw.translation, d_)
                k_ = ob_.name if ok else "-"
                hits[k_] = hits.get(k_, 0) + 1
        print("RAYS", tt, sorted(hits.items(), key=lambda x: -x[1]), flush=True)
if "--dbgcam" in args:                    # a fixed camera in cabin-local coordinates, for checking the staging
    v_ = [float(x) for x in args[args.index("--dbgcam") + 1].split(",")]
    cam.animation_data_clear()
    cam.parent = ROOT
    cam.location = V(*v_[:3])
    cam.rotation_quaternion = (V(*v_[3:6]) - V(*v_[:3])).to_track_quat("-Z", "Y")
    cam.data.lens = 16
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for item in args[args.index("--still") + 1].split(","):
        tt = float(item)
        sc.frame_set(fr(tt))
        sc.render.filepath = os.path.join(HERE, "test", f"still_{tt:06.2f}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "film.blend"), compress=True)
print("FILM DONE", F0, F1, flush=True)
