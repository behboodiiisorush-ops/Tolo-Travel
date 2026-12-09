"""«آرم‌بند سفید» — the film, first-person POV of Arian (the camera is his eyes; his own hands in frame), in parts.
Story / times: captions.py. Cast: cast_armband.blend (build_cast.py). Set: city_set.py.
    ../cast/bpy.sh film.py --part 3 --still 34.5,40      test stills (seconds) -> test/p3_<t>.png
    ../cast/bpy.sh film.py --part 3 --save               -> parts/part3.blend   (render_part.py renders it)
"""
import bpy, sys, os, math, random
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
args = sys.argv
PART = int(args[args.index("--part") + 1])
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_armband.blend"))
import mocap              # noqa: E402
import props as P         # noqa: E402
import anim               # noqa: E402
import cast               # noqa: E402
import mpfb_tools as MT   # noqa: E402
import city_set as S      # noqa: E402
import captions as C      # noqa: E402

FPS = 24
sc = bpy.context.scene
sc.render.fps = FPS
T0, T1 = C.PARTS[PART]
F0 = int(round(T0 * FPS)) + 1
F1 = int(round(T1 * FPS)) if PART < max(C.PARTS) else int(round(C.FILM_END * FPS)) + 1
sc.frame_start, sc.frame_end = F0, F1
FR = range(F0, F1 + 1)
MOC = os.path.join(HERE, "..", "mocap")
RND = random.Random(5)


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


YAW = {}


def yaw_table(name):
    """the clip's own turning (jog_in_circle runs round a circle): hips heading per source second, unwrapped,
    so act() can turn the body back and the run goes straight."""
    if name in YAW:
        return YAW[name]
    cl = clip(name)
    arm = cl.arm
    hips = arm.pose.bones[0]
    out, prev, acc = [], None, 0.0
    for f in range(int(cl.first), int(cl.last) + 1):
        bpy.context.scene.frame_set(f)
        v = (arm.matrix_world @ hips.matrix).to_3x3() @ Vector((0, 0, 1))
        a = math.degrees(math.atan2(v.x, v.y))
        if prev is not None:
            acc += (a - prev + 180) % 360 - 180
        prev = a
        out.append(acc)
    YAW[name] = (out, cl.fps, cl.seconds)
    return YAW[name]


def yaw_comp(name, s):
    out, fps_, secs = yaw_table(name)
    s = s % secs
    i = min(len(out) - 1, int(s * fps_))
    return out[i]


# ------------------------------------------------------------------ set
SET = S.build()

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
CLOSE = ("arian", "lena", "soldier", "pax0")
for w, ch in CH.items():
    lvl = 1 if w in CLOSE else 0
    for o in ch.objects:
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.levels, m.render_levels = 0, lvl
ME = CH["arian"]                  # the camera is Arian's eyes: his head is never seen
for o in list(ME.objects):
    if o.type in ("MESH", "CURVE") and o is not ME.body and not any(s_ in o.name.lower() for s_ in ("sweater", "trousers", "sneaker")):
        bpy.data.objects.remove(o, do_unlink=True)
ME.objects = objects_of(ME.rig)
_md = ME.body.modifiers.new("Hide my head", "MASK")
_md.vertex_group, _md.invert_vertex_group, _md.threshold = "head", True, 0.35
CROWD = [f"pax{i}" for i in range(6)] + [f"crowd{i}" for i in range(8)]
BANDED = ("crowd3", "pax4", "crowd6")          # the few people who have a white armband

# ------------------------------------------------------------------ white armbands (bound to the left forearm)
band_m = P.mat("White armband", (0.95, 0.95, 0.93), 0.6)
band_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 1, 1, 1)
band_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.25


def armband(ch, along=0.62, r=0.047):
    rig = ch.rig
    bpy.context.view_layer.update()
    h, tl = MT.bone_world(rig, "lowerarm_l"), MT.bone_world(rig, "lowerarm_l", tail=True)
    p = h.lerp(tl, along)
    bpy.ops.mesh.primitive_torus_add(location=p, major_radius=r, minor_radius=0.016, major_segments=24, minor_segments=8)
    o = bpy.context.object
    o.name = ch.name + " white armband"
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((tl - h).normalized())
    o.scale = (1.0, 1.0, 1.4)
    o.data.materials.append(band_m)
    MT.attach(o, rig, "lowerarm_l")
    ch.objects.append(o)
    return o


BAND = {w: armband(CH[w]) for w in ("arian", "lena") + BANDED}

# ------------------------------------------------------------------ tracks: (t, (x, y)) waypoints, piecewise linear
A_TRACK = [(0.0, (-1.0, -6.0)), (9.4, (-1.0, 3.4)), (19.0, (-1.0, 3.6)), (33.6, (-1.0, 37.0)), (34.4, (-1.0, 37.9)),
           (35.4, (-0.95, 38.2)), (47.4, (-0.95, 38.2)), (52.6, (-0.6, 44.6)), (56.0, (-0.35, 46.5)),
           (58.6, (-0.35, 46.7)), (60.6, (0.45, 48.5)), (C.FILM_END + 1, (0.45, 48.5))]
L_TRACK = [(0.0, (0.0, -5.6)), (9.4, (0.0, 3.8)), (19.0, (-0.05, 4.0)), (20.0, (-0.3, 6.6)), (33.2, (-0.3, 37.4)), (33.6, (-0.35, 37.6)),
           (47.4, (-0.35, 37.6)), (52.6, (0.05, 44.6)), (56.0, (0.3, 46.5)), (61.6, (0.3, 46.6)),
           (62.6, (0.42, 47.5)), (63.8, (0.85, 49.15)), (C.FILM_END + 1, (0.85, 49.15))]
SOLDIER = Vector((-0.25, 47.95, 0))
DOOR_IN = Vector((0.0, S.SHELTER_Y + 1.6, 0))


def track_at(tr, t):
    if t <= tr[0][0]:
        return Vector((*tr[0][1], 0))
    for (a, pa), (b, pb) in zip(tr, tr[1:]):
        if t <= b:
            u = (t - a) / max(b - a, 1e-6)
            return Vector((pa[0] + (pb[0] - pa[0]) * u, pa[1] + (pb[1] - pa[1]) * u, 0))
    return Vector((*tr[-1][1], 0))


def heading(v, default):
    return math.degrees(math.atan2(-v.x, v.y)) if v.length > 1e-3 else default


def face_to(p, q):
    v = q - p
    return math.degrees(math.atan2(-v.x, v.y))


LIVE0 = max(1, F0 - 48)
JOG_SIGN = float(os.environ.get("JOG_SIGN", "1"))


def overl(t0, t1):
    a, b = max(fr(t0), LIVE0), min(fr(t1), F1)
    return (a, b) if b >= a else None


def act(ch, t0, t1, name, posf, facef, loop=True, blend=6, src=None, speed=1.0, smooth=0.25):
    """one motion segment: clip `name` from t0 to t1, body placed by posf(t) / facef(t) (degrees, 0 = +Y)."""
    o = overl(t0, t1)
    if not o:
        return
    a, b = o
    head = {}

    comp = name in ("jog_in_circle",)
    if comp:
        yaw_table(name)

    def place(j):
        t = tof(a + j)
        want = facef(t)
        if comp:
            want += JOG_SIGN * yaw_comp(name, s0 + j / FPS)
        prev = head.get("f", want)
        dd = (want - prev + 180) % 360 - 180
        head["f"] = prev + dd * smooth
        p = posf(t)
        return (p.x, p.y, 0.0), head["f"]
    s0 = (tof(a) - t0) * abs(speed) + (src if src is not None else (ch.seed % 5) * 0.2)
    if speed < 0:
        s0 = (src if src is not None else clip(name).seconds) - (tof(a) - t0)
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=s0, loop=loop, in_place=True, place=place,
                blend=blend, speed=speed)


def along(tr, default=0.0):
    """facing along the track's direction of travel (default when standing)."""
    st = {}

    def f(t):
        v = track_at(tr, t + 0.15) - track_at(tr, t - 0.15)
        if v.length > 0.02:
            st["f"] = heading(v, default)
        return st.get("f", default)
    return f


def const(v):
    return lambda t: v


def at(p):
    return lambda t: Vector(p)


MESHES = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o.parent is not None]
for o in MESHES:
    o["vis"] = int(not o.hide_viewport)
    o.hide_viewport = True
print("KEYING bodies", flush=True)

# --- Arian (me): stroll, stop, run, back to Lena, kneel, help her up, limp, through the gap, turn round
A, L = CH["arian"], CH["lena"]
apos = lambda t: track_at(A_TRACK, t)          # noqa: E731
lpos = lambda t: track_at(L_TRACK, t)          # noqa: E731
af = along(A_TRACK, 0.0)
act(A, 0.0, 9.4, "walking", apos, af)
act(A, 9.4, 19.0, "nervously_look_around", apos, const(0.0), blend=8)
act(A, 19.0, 33.6, "jog_in_circle", apos, af, blend=6)
act(A, 33.6, 35.4, "walking", apos, lambda t: 0.0 + 180.0 * seg(t, 34.2, 35.2), blend=6)
act(A, 35.4, 46.8, "kneeling_idle", apos, lambda t: face_to(apos(t), lpos(t)), blend=10)
act(A, 46.8, 47.4, "breathing_idle", apos, const(10.0), blend=10)
act(A, 47.4, 56.0, "walking", apos, af, blend=6)
act(A, 56.0, 58.6, "breathing_idle", apos, const(0.0), blend=8)
act(A, 58.6, 60.6, "walking", apos, af, blend=6)
act(A, 60.6, C.FILM_END + 0.5, "breathing_idle", apos,
    lambda t: 180.0 + (face_to(apos(t), SOLDIER) - 180.0) * seg(t, 64.4, 65.4), blend=8)

# --- Lena: stroll, look up, run (hand in mine), the fire, falls, lies, gets up, limps, hides behind me, cries
act(L, 0.0, 9.4, "walking", lpos, along(L_TRACK, 0.0))
act(L, 9.4, 19.0, "terrified", lpos, const(5.0), blend=8, src=0.0)
act(L, 19.0, C.HIT, "jog_in_circle", lpos, along(L_TRACK, 0.0), blend=6, src=0.3)
act(L, C.HIT, C.HIT + 2.3, "falling_down", lpos, const(0.0), loop=False, blend=3, src=0.0)
act(L, C.HIT + 2.3, 45.2, "laying_breathless", lpos, const(0.0), blend=4)
act(L, 45.2, 47.4, "falling_down", lpos, const(0.0), loop=False, blend=4, speed=-1.0, src=2.25)
act(L, 47.4, 56.0, "walking_2", lpos, along(L_TRACK, 0.0), blend=8)
act(L, 56.0, 61.6, "nervously_look_around", lpos, const(10.0), blend=8, src=0.0)
act(L, 61.6, 63.8, "sneak_walk", lpos, along(L_TRACK, 20.0), blend=6)
act(L, 63.8, C.FILM_END + 0.5, "crying", lpos, lambda t: face_to(lpos(t), SOLDIER), blend=10, src=0.0)

# --- the soldier in the gap of the barrier
SD = CH["soldier"]
spos = at(SOLDIER)
act(SD, 0.0, 53.0, "breathing_idle", spos, const(180.0))
act(SD, 53.0, 56.0, "hands_forward_gesture", spos, const(180.0), loop=False, blend=8, src=0.0)
act(SD, 56.0, 57.4, "breathing_idle", spos, const(180.0), blend=8)
act(SD, 57.4, 59.2, "head_nod_yes", spos, const(180.0), loop=False, blend=6, src=0.0)
act(SD, 59.2, 64.6, "looking_around", spos, const(180.0), blend=8, src=0.0)
act(SD, 64.6, 67.0, "dismissing_gesture", spos,
    lambda t: 180.0 + ((face_to(SOLDIER, lpos(t)) - 180.0 + 180) % 360 - 180) * seg(t, 64.6, 65.3),
    loop=False, blend=6, src=0.0)
act(SD, 67.0, C.FILM_END + 0.5, "breathing_idle", spos,
    lambda t: face_to(SOLDIER, lpos(t) if t < 77.0 or t > 82.0 else apos(t)), blend=8)

# --- the crowd: an ordinary evening (strolling, standing), then everyone runs for the shelter
SLOTS = [(-6.2, 46.6), (-5.0, 45.9), (-3.8, 46.8), (-2.7, 45.7), (-1.7, 46.9), (1.5, 46.9), (2.5, 45.8), (3.7, 46.7),
         (4.9, 45.9), (6.1, 46.8), (-4.4, 44.9), (3.1, 44.7)]
IDLES = ["terrified", "pointing", "nervously_look_around", "hands_forward_gesture", "looking_around", "breathing_idle"]
CROWD_TR = {}
slot_i = 0
for k, w in enumerate(CROWD):
    ch = CH[w]
    side = -1 if k % 2 == 0 else 1
    x0 = side * RND.uniform(5.6, 7.4)
    y0 = RND.uniform(-14, 22)
    dirn = 1 if RND.random() < 0.5 else -1
    t_run = RND.uniform(10.5, 13.5)
    y_run = y0 + dirn * 1.1 * t_run
    if w == "pax0":                             # the man who shouts: runs past me on the left
        x0, y0, dirn, t_run = -3.0, -16.0, 1, 10.6
        y_run = y0 + 1.1 * t_run
    v = RND.uniform(2.6, 3.3) if w != "pax0" else 2.9
    if w in BANDED:
        goal = (RND.uniform(-2.5, 2.5), 45.6)
    else:
        goal = SLOTS[slot_i % len(SLOTS)]
        slot_i += 1
    p_run = Vector((x0, y_run, 0))
    d = (Vector((*goal, 0)) - p_run).length
    t_arr = t_run + d / v
    tr = [(0.0, (x0, y0)), (t_run, (x0, y_run)), (t_arr, goal)]
    if w in BANDED:                             # through the gap, past the soldier and inside
        tb = {"crowd3": 50.6, "pax4": 53.6, "crowd6": 57.2}[w]
        tr += [(tb, goal), (tb + 1.3, (0.35, 47.5)), (tb + 3.6, (DOOR_IN.x, DOOR_IN.y))]
    if w in ("pax3", "crowd1"):                 # once Lena and I are through, they push into the middle
        tr += [(59.0, goal), (60.8, (-0.7, 46.3) if w == "pax3" else (0.8, 45.9))]
    CROWD_TR[w] = tr
    pf = (lambda tr_: (lambda t: track_at(tr_, t)))(tr)
    stroll = RND.random() < 0.75
    act(ch, 0.0, t_run, "walking_3" if stroll else "breathing_idle", pf, const(0.0 if dirn > 0 else 180.0))
    act(ch, t_run, t_arr, "jog_in_circle", pf, along(tr, 0.0), blend=6, src=RND.uniform(0, 3))
    if w in BANDED:
        act(ch, t_arr, tb, RND.choice(IDLES[:3]), pf, const(0.0), blend=8, src=RND.uniform(0, 2))
        act(ch, tb, tb + 3.6, "walking", pf, along(tr, 0.0), blend=6)
    elif w in ("pax3", "crowd1"):
        act(ch, t_arr, 59.0, IDLES[k % len(IDLES)], pf, const(0.0), blend=8, src=RND.uniform(0, 2))
        act(ch, 59.0, 60.8, "walking", pf, along(tr, 0.0), blend=6)
        act(ch, 60.8, C.FILM_END + 0.5, "terrified", pf, const(face_to(Vector((0, 46, 0)), SOLDIER)), blend=8, src=4.0)
    else:
        act(ch, t_arr, C.FILM_END + 0.5, IDLES[k % len(IDLES)], pf,
            const(RND.uniform(-25, 25) if k % 3 else face_to(Vector((*goal, 0)), SOLDIER)), blend=8, src=RND.uniform(0, 2))
HIDE = {w: [(0.0, False), (dict(crowd3=50.6, pax4=53.6, crowd6=57.2)[w] + 3.5, True)] for w in BANDED}

# ------------------------------------------------------------------ the war: fire falling from the sky
fire_m = P.emit("Fire", (1.0, 0.38, 0.06), 7.0)
core_m = P.emit("Fire core", (1.0, 0.62, 0.2), 12.0)
streak_m = P.emit("Streak", (1.0, 0.7, 0.35), 60.0)
smoke_m = P.mat("Smoke", (0.05, 0.045, 0.045), 1.0, alpha=0.82)
IMPACTS = [(C.FIRE, (16.0, 70.0), 0), (12.0, (-24.0, 40.0), 0), (13.6, (6.6, 24.0), 1), (15.2, (-30.0, 85.0), 0),
           (17.1, (-6.6, 31.0), 1), (19.8, (22.0, 55.0), 0), (21.6, (6.4, 41.0), 1), (23.4, (-35.0, 20.0), 0),
           (25.2, (-6.6, 48.0), 1), (27.0, (30.0, 90.0), 0), (28.7, (6.6, 12.0), 1), (30.6, (-18.0, 64.0), 0),
           (32.1, (12.0, 50.0), 0), (C.HIT, (1.6, 38.4), 2), (36.2, (-6.6, 26.0), 1), (38.4, (25.0, 70.0), 0),
           (40.1, (6.6, 33.0), 1), (42.2, (-28.0, 52.0), 0), (44.0, (14.0, 85.0), 0), (46.3, (-6.6, 42.0), 1),
           (48.4, (30.0, 60.0), 0), (50.2, (6.6, 28.0), 1), (52.4, (-22.0, 80.0), 0), (54.6, (18.0, 64.0), 0),
           (56.9, (-6.6, 18.0), 1), (59.0, (-30.0, 66.0), 0), (61.4, (22.0, 34.0), 0), (63.9, (6.6, 38.0), 1),
           (66.6, (-16.0, 88.0), 0), (69.4, (26.0, 76.0), 0), (72.3, (-6.6, 35.0), 1), (75.0, (16.0, 92.0), 0),
           (77.6, (-24.0, 58.0), 0), (80.4, (6.6, 22.0), 1), (83.1, (-14.0, 74.0), 0), (86.0, (20.0, 48.0), 0),
           (88.6, (-6.6, 40.0), 1)]


def key_vis(o, t_on, t_off):
    for t, v in ((0.0, False), (t_on, True), (t_off, False)):
        o.hide_render = not v
        o.keyframe_insert("hide_render", frame=max(1, fr(t)))


def noise(owner, path, index, strength, scale=2.0, phase=0.0):
    ad = owner.animation_data
    for fc in mocap_fcurves(owner):
        if fc.data_path == path and fc.array_index == index:
            m = fc.modifiers.new("NOISE")
            m.strength, m.scale, m.phase = strength, scale, phase


def mocap_fcurves(owner):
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


GROUND_FIRE = {}
for i, (t, (x, y), kind) in enumerate(IMPACTS):
    p = Vector((x, y, 0.2 if kind else RND.uniform(6, 18)))
    src = p + Vector((RND.uniform(-12, 12), RND.uniform(-20, -8), 55))
    st = P.sphere((0, 0, 0), 0.22, streak_m, f"Streak {i}", scale=(1, 1, 9))
    st.rotation_mode = "QUATERNION"
    st.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((p - src).normalized())
    for tt, q in ((t - 1.1, src), (t, p)):
        st.location = q
        st.keyframe_insert("location", frame=max(1, fr(tt)))
    key_vis(st, t - 1.1, t + 0.05)
    big = 0.45 if kind == 2 else (0.7 if kind == 1 else 2.6)
    fb = P.sphere(p, 1.0, core_m if kind == 0 else fire_m, f"Fireball {i}")
    for tt, s_ in ((t - 0.01, 0.01), (t + 0.08, 1.6 * big), (t + 0.5, 2.6 * big), (t + 1.6, 0.01)):
        fb.scale = (s_, s_, s_ * 0.8)
        fb.keyframe_insert("scale", frame=max(1, fr(tt)))
    key_vis(fb, t - 0.02, t + 1.7)
    li = bpy.data.objects.new(f"Blast {i}", bpy.data.lights.new(f"Blast {i}", "POINT"))
    sc.collection.objects.link(li)
    li.location = p + Vector((0, 0, 1.5))
    li.data.color, li.data.shadow_soft_size = (1.0, 0.55, 0.2), 1.5
    peak = {0: 3.0e5, 1: 2.0e4, 2: 6.0e3}[kind]
    for tt, e in ((t - 0.02, 0.0), (t + 0.06, peak), (t + 0.5, peak * 0.3), (t + 1.6, 0.0)):
        li.data.energy = e
        li.data.keyframe_insert("energy", frame=max(1, fr(tt)))
    if kind == 1:                                # a fire that keeps burning on the street, and its smoke
        cones = []
        for j in range(4):
            off = Vector((RND.uniform(-0.8, 0.8), RND.uniform(-0.8, 0.8), 0)) * (0.5 if kind == 2 else 1.0)
            h = RND.uniform(0.7, 1.8) * (0.6 if kind == 2 else 1.0)
            bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=h * 0.45, depth=h, location=p + off + Vector((0, 0, h / 2 - 0.2)))
            cn = bpy.context.object
            cn.name = f"Fire {i}.{j}"
            cn.data.materials.append(fire_m if j else core_m)
            for tt, s_ in ((t, 0.01), (t + 0.7, 1.0)):
                cn.scale = (s_, s_, s_)
                cn.keyframe_insert("scale", frame=max(1, fr(tt)))
            noise(cn, "scale", 2, 0.35, 0.6 + j * 0.15, RND.uniform(0, 50))
            noise(cn, "scale", 0, 0.12, 0.8, RND.uniform(0, 50))
            cones.append(cn)
        fl = bpy.data.objects.new(f"Fire light {i}", bpy.data.lights.new(f"Fire light {i}", "POINT"))
        sc.collection.objects.link(fl)
        fl.location = p + Vector((0, 0, 1.2))
        fl.data.color, fl.data.shadow_soft_size = (1.0, 0.45, 0.12), 0.6
        for tt, e in ((t, 0.0), (t + 0.6, 2500.0 if kind == 1 else 900.0)):
            fl.data.energy = e
            fl.data.keyframe_insert("energy", frame=max(1, fr(tt)))
        noise(fl.data, "energy", 0, 900.0 if kind == 1 else 400.0, 0.5, RND.uniform(0, 50))
        if kind == 1:
            bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=1.2, radius2=4.5, depth=26, location=p + Vector((0, 0, 13)))
            sm_ = bpy.context.object
            sm_.name = f"Smoke {i}"
            sm_.data.materials.append(smoke_m)
            for tt, s_ in ((t + 0.3, 0.02), (t + 8.0, 1.0)):
                sm_.scale = (max(s_, 0.3), max(s_, 0.3), s_)
                sm_.location = p + Vector((0, 0, 13 * s_))
                sm_.keyframe_insert("scale", frame=max(1, fr(tt)))
                sm_.keyframe_insert("location", frame=max(1, fr(tt)))
            key_vis(sm_, t + 0.3, C.FILM_END + 2)
        GROUND_FIRE[i] = cones

# Lena's armband: gone in the fall; it lies burning on the ground
lp_hit = track_at(L_TRACK, C.HIT)
GROUND_BAND = lp_hit + Vector((0.45, -0.35, 0.03))
key_vis(BAND["lena"], -1.0, C.HIT + 0.15)
burn_m = P.emit("Burning armband", (1.0, 0.35, 0.05), 8.0)
bpy.ops.mesh.primitive_torus_add(location=GROUND_BAND, major_radius=0.06, minor_radius=0.018)
gb = bpy.context.object
gb.name = "Lena's armband on the ground"
gb.data.materials.append(band_m)
gb.data.materials.append(burn_m)
gb.scale = (1.0, 1.0, 2.0)
gb.rotation_euler = (math.radians(80), 0, 0.4)
key_vis(gb, C.HIT + 0.15, 47.4)
for tt, s_ in ((36.5, 1.0), (43.0, 0.45)):
    gb.scale = (s_, s_, 2.0 * s_)
    gb.keyframe_insert("scale", frame=fr(tt))
gfl = P.sphere(GROUND_BAND + Vector((0, 0, 0.12)), 0.11, fire_m, "Armband flame", scale=(1, 1, 2.2))
key_vis(gfl, 35.6, 46.0)
noise(gfl, "scale", 2, 0.4, 0.4)
for poly in gb.data.polygons:
    poly.material_index = 1 if poly.center.z > 0 else 0

# the ice cream in my right hand (dropped when the fire comes)
cone_m = P.mat("Cone", (0.82, 0.58, 0.3), 0.7)
scoop_m = P.mat("Ice cream", (0.98, 0.72, 0.8), 0.4)
bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.035, radius2=0.002, depth=0.13, location=(0, 0, 0))
icone = bpy.context.object
icone.name = "Ice cream cone"
icone.rotation_euler = (math.pi, 0, 0)
bpy.ops.object.transform_apply(rotation=True)
icone.data.materials.append(cone_m)
scoop = P.sphere((0, 0, 0.075), 0.042, scoop_m, "Ice cream scoop")
scoop.parent = icone
ICE = icone
DROP = C.FIRE + 0.5

# ------------------------------------------------------------------ necks and look targets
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
    v = ch.rig.matrix_world.to_3x3() @ Vector((0, -1, 0))
    v.z = 0
    return v.normalized() if v.length > 1e-4 else Vector((0, -1, 0))


def bone_pt(ch, bone, tail=False):
    r = ch.rig
    b = r.pose.bones[bone]
    return r.matrix_world @ (b.tail if tail else b.head)


def my_eye():
    hm = ME.rig.matrix_world @ ME.rig.pose.bones["head"].matrix
    return hm.translation + Vector((0, 0, 0.11)) + body_fwd(ME) * 0.09


SKY = Vector((4.0, 60.0, 32.0))
FIRST = Vector((16.0, 70.0, 10.0))
AHEAD = Vector((-0.6, 45.0, 1.5))
GAP_PT = Vector((0.0, 47.5, 1.3))


def P_(v):
    return lambda: v


def H_(w):
    return lambda: head_pos(CH[w])


def B_(w, bone="pelvis"):
    return lambda: bone_pt(CH[w], bone)


LOOK = {
    "lena": [(0, "me"), (2.0, "me"), (5.0, "ice"), (6.5, "me"), (9.6, SKY), (12.0, FIRST), (14.6, H_("pax0")),
             (17.0, "me"), (19.0, AHEAD), (24.6, "me"), (27.0, AHEAD), (33.6, None), (36.0, "me"), (38.0, B_("lena", "calf_r")),
             (40.0, P_(GROUND_BAND)), (43.0, "me"), (47.4, AHEAD), (52.0, H_("soldier")), (57.0, "me"),
             (61.6, H_("soldier")), (63.0, "me"), (65.0, H_("soldier")), (69.0, "me"), (71.0, H_("soldier")),
             (78.5, "me"), (84.0, H_("soldier")), (85.4, "me")],
    "soldier": [(0, Vector((0.0, 30.0, 1.4))), (50.5, H_("arian")), (52.0, Vector((-2.0, 44.0, 1.5))), (55.4, H_("arian")),
                (56.5, B_("arian", "lowerarm_l")), (58.0, H_("arian")), (60.6, Vector((-3.0, 44.0, 1.4))),
                (64.6, H_("lena")), (70.0, H_("arian")), (73.5, H_("lena")), (76.0, H_("arian"))],
}
for k, w in enumerate(CROWD):
    tr = CROWD_TR[w]
    t_run = tr[1][0]
    LOOK[w] = [(0, None), (C.FIRE + RND.uniform(0.1, 0.6), FIRST), (t_run, None),
               (tr[2][0] + 0.5, RND.choice([H_("soldier"), Vector((0.0, 52.0, 2.0)), SKY]))]
LOOK["pax0"] = [(0, None), (C.FIRE + 0.3, FIRST), (14.2, "me"), (17.4, None), (CROWD_TR["pax0"][2][0], H_("soldier"))]

# ------------------------------------------------------------------ the camera (my eyes) + my hands
CAM = [(0.0, AHEAD, 0.2), (1.6, H_("lena"), 0.3), (8.3, AHEAD, 0.25),
       (C.WHISTLE, SKY, 0.35), (C.FIRE - 0.1, FIRST, 0.5), (11.0, H_("lena"), 0.45), (12.8, FIRST, 0.3),
       (14.6, H_("pax0"), 0.45), (18.1, H_("lena"), 0.4), (19.6, AHEAD, 0.35), (24.6, H_("lena"), 0.45),
       (26.6, AHEAD, 0.35), (30.0, H_("lena"), 0.4), (31.4, AHEAD, 0.35),
       (C.HIT - 0.15, Vector((1.5, 39.0, 1.0)), 0.6), (34.1, B_("lena"), 0.45), (35.8, H_("lena"), 0.35),
       (38.2, B_("lena", "calf_r"), 0.3), (40.2, P_(GROUND_BAND), 0.35), (42.4, H_("lena"), 0.3),
       (44.9, H_("lena"), 0.3), (47.5, AHEAD, 0.3), (50.0, Vector((0.0, 54.0, 1.8)), 0.25),
       (52.4, H_("soldier"), 0.35), (55.4, "show", 0.35), (57.6, H_("soldier"), 0.35), (58.4, H_("lena"), 0.4),
       (61.4, H_("lena"), 0.3), (64.4, H_("soldier"), 0.55), (67.7, H_("lena"), 0.45), (71.0, H_("soldier"), 0.4),
       (75.6, H_("lena"), 0.35), (77.8, "band", 0.3), (80.2, H_("lena"), 0.4), (82.6, "band", 0.35),
       (84.0, H_("soldier"), 0.5), (85.4, "band", 0.4), (87.0, H_("soldier"), 0.5), (88.4, "band", 0.45)]


def resolve(x):
    if x is None:
        return None
    if isinstance(x, str):
        if x == "me":
            return my_eye()
        if x == "ice":
            return ICE.matrix_world.translation.copy()
        if x == "show":                       # my raised left wrist, held out in front of me (a fixed point:
            return my_eye() + body_fwd(ME) * 0.5 + Vector((0, 0, -0.3))   # following the hand made the view spin)
        if x == "band":
            return BAND["arian"].matrix_world.translation.copy()
    if callable(x):
        return x()
    return Vector(x)


cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.lens, cam.data.sensor_width, cam.data.clip_start = 14, 36, 0.04
fill = P.area_light((0, 0, 0), (0, 1, 0), 30, 1.2, (1.0, 0.85, 0.7), name="Face fill")
fill.parent = cam
fill.location = (0, 0.25, 0.1)
fill.rotation_euler = (0, 0, 0)

ik_r = ME.rig.pose.bones["lowerarm_r"].constraints.new("IK")
ik_l = ME.rig.pose.bones["lowerarm_l"].constraints.new("IK")
tg_r, tg_l = P.empty("My right hand target"), P.empty("My left hand target")
ik_r.target, ik_r.chain_count = tg_r, 2
ik_l.target, ik_l.chain_count = tg_l, 2
R_ON = [(0.0, 1.0), (DROP + 0.3, 1.0), (DROP + 0.9, 0.0), (19.3, 0.0), (19.9, 1.0), (C.HIT - 0.1, 1.0), (C.HIT + 0.3, 0.0),
        (47.2, 0.0), (47.8, 1.0), (55.6, 1.0), (56.2, 0.0), (78.6, 0.0), (79.4, 1.0)]
L_ON = [(0.0, 0.0), (55.0, 0.0), (55.6, 1.0), (58.2, 1.0), (58.8, 0.0), (77.6, 0.0), (78.4, 1.0)]
for lst, c in ((R_ON, ik_r), (L_ON, ik_l)):
    for t, v in lst:
        c.influence = v
        c.keyframe_insert("influence", frame=max(1, fr(t)))

# keys: camera first (it needs the body pose), then the hands relative to where I look
if os.environ.get("POSCHK"):
    for f in (F0, (F0 + F1) // 2, F1):
        sc.frame_set(f)
        print("POS", round(tof(f), 1), *[f"{w}:({CH[w].rig.location.x:.1f},{CH[w].rig.location.y:.1f})" for w in CROWD + ["arian", "lena", "soldier"]], flush=True)
if os.environ.get("HEADCHK"):
    for f in range(F0, F1 + 1, 12):
        sc.frame_set(f)
        print("HEAD", round(tof(f), 1), *[f"{w}:{heading(body_fwd(CH[w]), 0):.0f}" for w in ("arian", "lena", "pax1", "crowd2")],
              flush=True)
NECK = {w: neck_rig(CH[w]) for w in LOOK}
d_prev = q_prev = None
CAMDIR = {}
print("KEYING camera, hands, necks", flush=True)
for f in range(LIVE0, F1 + 1):
    t = tof(f)
    sc.frame_set(max(f, 1))
    cur, sp = CAM[0][1], CAM[0][2]
    for a_, x, s_ in CAM:
        if t >= a_:
            cur, sp = x, s_
    eye = my_eye()
    run = seg(t, 19.0, 19.6) * (1 - seg(t, C.HIT, C.HIT + 0.4)) + 0.4 * seg(t, 47.4, 47.8) * (1 - seg(t, 52.6, 53.0))
    eye += Vector((0.025 * math.sin(t * 9.0), 0, 0.03 * abs(math.sin(t * 9.0)))) * run
    jolt = math.sin(math.pi * seg(t, C.HIT, C.HIT + 0.45)) * 0.12
    eye += Vector((0.0, -jolt, -jolt * 0.4))
    tp = resolve(cur)
    want = (tp - eye).normalized()
    low = -0.88 if (33.8 <= t <= 47.4 or (cur == "band")) else -0.42     # don't stare at my feet
    if want.z < low:
        hz = Vector((want.x, want.y, 0))
        hz = hz.normalized() if hz.length > 1e-4 else Vector((0, 1, 0))
        want = (hz * math.sqrt(1 - low * low) + Vector((0, 0, low))).normalized()
    d = want if d_prev is None else d_prev.lerp(want, sp).normalized()
    d_prev = d
    if f >= F0 - 1:
        cam.location = eye
        q = d.to_track_quat("-Z", "Y")
        if q_prev is not None and q_prev.dot(q) < 0:
            q.negate()
        q_prev = q
        cam.rotation_quaternion = q
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
    CAMDIR[f] = (eye.copy(), d.copy())
    # my hands
    side = Vector((d.y, -d.x, 0)).normalized() if Vector((d.x, d.y, 0)).length > 1e-3 else Vector((1, 0, 0))
    flat = Vector((d.x, d.y, 0)).normalized() if Vector((d.x, d.y, 0)).length > 1e-3 else Vector((0, 1, 0))
    hold = eye + flat * 0.32 + side * 0.12 + Vector((0, 0, -0.3))
    offer = hold.lerp(head_pos(L) + Vector((0, 0, -0.35)), 0.55)
    if t < 19.0:
        r = hold.lerp(offer, seg(t, 5.5, 6.3) * (1 - seg(t, 7.6, 8.4)))
    elif t < 34.0:
        r = bone_pt(L, "hand_l", tail=True)                     # her hand in mine
    elif t < 56.0:
        r = bone_pt(L, "upperarm_l") + Vector((0, 0, 0.04))      # my hand on her shoulder, helping her walk
    else:
        band = BAND["arian"].matrix_world.translation
        wrist = bone_pt(ME, "hand_l")
        r = band.lerp(wrist, seg(t, 81.0, 89.4) * 0.8) + Vector((0, 0, 0.03))
    tg_r.location = r
    tg_r.keyframe_insert("location", frame=max(f, 1))
    showl = eye + flat * 0.4 - side * 0.04 + Vector((0, 0, -0.27))
    tg_l.location = showl
    tg_l.keyframe_insert("location", frame=max(f, 1))
    # the ice cream: in my right hand, then dropped
    if t < DROP:
        hb0, hb1 = bone_pt(ME, "hand_r"), bone_pt(ME, "hand_r", tail=True)
        mh = ME.rig.matrix_world @ ME.rig.pose.bones["hand_r"].matrix
        palm = mh.to_3x3() @ Vector((0, 0, 1))                    # the palm side of the hand bone
        ICE.location = hb0.lerp(hb1, 0.75) + palm.normalized() * 0.025 + Vector((0, 0, 0.035))
        ICE.keyframe_insert("location", frame=max(f, 1))
        drop_from = ICE.location.copy()
    # necks
    for w, tgt in NECK.items():
        cur_l = None
        for a_, x in LOOK[w]:
            if t >= a_:
                cur_l = x
        hp = head_pos(CH[w])
        p_ = resolve(cur_l)
        bf = body_fwd(CH[w])
        wv = (p_ - hp) if p_ is not None else bf.copy()
        fl_ = Vector((wv.x, wv.y, 0))
        if fl_.length < 1e-4:
            fl_ = bf.copy()
        ang = max(-math.radians(75), min(math.radians(75), bf.xy.angle_signed(fl_.xy)))
        c_, s2 = math.cos(-ang), math.sin(-ang)
        dd = Vector((bf.x * c_ - bf.y * s2, bf.x * s2 + bf.y * c_, 0)).normalized()
        dd.z = max(-0.6, min(0.6, wv.normalized().z)) if p_ is not None else 0.0
        tgt.location = hp + dd * 2.0
        tgt.keyframe_insert("location", frame=max(f, 1))
try:
    for tt, z in ((DROP, drop_from.z), (DROP + 0.45, 0.05)):
        ICE.location = (drop_from.x, drop_from.y + 0.15, z)
        ICE.keyframe_insert("location", frame=fr(tt))
except NameError:
    pass
key_vis(ICE, -1.0, 20.0)
key_vis(scoop, -1.0, 20.0)

# band slides down my forearm as I pull it off (bone-local Y)
bnd = BAND["arian"]
loc0 = bnd.location.copy()
for tt, u in ((80.8, 0.0), (89.6, 1.0)):
    bnd.location = loc0 + Vector((0, 0.11 * u, 0))
    bnd.keyframe_insert("location", frame=fr(tt))

for o in MESHES:
    o.hide_viewport = not o["vis"]

# faces: fear + lips on their lines (copies share the face of their original)
WORRY = {"lena": [(0, 0.0), (9.6, 1.5), (19.0, 1.8), (C.HIT, 2.0), (47.4, 1.8), (61.6, 1.6), (64.6, 2.0)],
         "soldier": [(0, 0.0)], "pax0": [(0, 0.1), (C.FIRE, 1.9)]}
SPEAK = {"pax0": "man", "lena": "lena", "soldier": "soldier"}
for w in ("lena", "soldier") + tuple(f"pax{i}" for i in range(6)):
    ch = CH[w]
    sk = ch.body.data.shape_keys
    for f in FR:
        t = tof(f)
        v = 0.0
        for a_, x in WORRY.get(w, [(0, 0.1), (C.FIRE + 0.3, 1.7)]):
            if t >= a_:
                v = x
        st = dict(t=t, seed=ch.seed, worry=v, talking=C.speaking(SPEAK.get(w, "-"), t), zombie=0.0)
        for kname, val in anim.face(st).items():
            if kname in ch.keys:
                ch._put(sk, f'key_blocks["{kname}"].value', 0, f, max(0.0, min(1.0, val)))
    ch.flush()

for w, ev in HIDE.items():
    for t, h in ev:
        for o in CH[w].objects:
            if o.type in ("MESH", "CURVE"):
                o.hide_render = h
                o.keyframe_insert("hide_render", frame=max(1, fr(t)))

# ------------------------------------------------------------------ light: dusk, then the city burns
w_ = bpy.data.worlds.new("Dusk")
sc.world = w_
w_.use_nodes = True
bg = w_.node_tree.nodes["Background"]
for tt, col, k_ in ((0.0, (0.2, 0.26, 0.5), 1.0), (C.FIRE, (0.2, 0.26, 0.5), 1.0), (C.FIRE + 6.0, (0.55, 0.16, 0.05), 1.2),
                    (C.FILM_END + 1, (0.45, 0.12, 0.05), 1.1)):
    bg.inputs["Color"].default_value = (*col, 1.0)
    bg.inputs["Strength"].default_value = k_
    bg.inputs["Color"].keyframe_insert("default_value", frame=max(1, fr(tt)))
    bg.inputs["Strength"].keyframe_insert("default_value", frame=max(1, fr(tt)))
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(78), 0, math.radians(160))
sun.data.color = (1.0, 0.62, 0.38)
for tt, e in ((0.0, 2.4), (C.FIRE, 2.4), (C.FIRE + 5.0, 0.7)):
    sun.data.energy = e
    sun.data.keyframe_insert("energy", frame=max(1, fr(tt)))
glow = P.area_light((0, 80, 30), (0, 30, 0), 0, 40.0, (1.0, 0.35, 0.1), name="Burning sky")
for tt, e in ((C.FIRE, 0.0), (C.FIRE + 4.0, 9000.0)):
    glow.data.energy = e
    glow.data.keyframe_insert("energy", frame=fr(tt))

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
        sc.render.filepath = os.path.join(HERE, "test", f"p{PART}_{tt:06.2f}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    os.makedirs(os.path.join(HERE, "parts"), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "parts", f"part{PART}.blend"))
print("FILM PART DONE", PART, F0, F1, flush=True)
