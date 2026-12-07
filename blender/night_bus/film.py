"""«قانون‌ها — اتوبوس شب» — the full ~2 min film, first-person POV of «من», built and rendered in parts.
Story / times: captions_full.py. Cast: cast_bus.blend (build_cast.py). Set: bus_set.py.
Every part uses the same global timeline, so cuts between parts line up (a part only keys its own frames).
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
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_bus.blend"))
import mocap              # noqa: E402
import props as P         # noqa: E402
import anim               # noqa: E402
import cast               # noqa: E402
import bus_set as B       # noqa: E402
import captions_full as C  # noqa: E402

FPS = 24
sc = bpy.context.scene
sc.render.fps = FPS
T0, T1 = (0.0, 10.0) if PART == 1 else C.PARTS[PART]
F0 = int(round(T0 * FPS)) + 1
F1 = int(round(T1 * FPS)) if PART < 7 else int(round(C.FILM_END * FPS)) + 1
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


# ------------------------------------------------------------------ set
SET = B.build()
REDM, BLUEM = B.police_bar()
mover = P.empty("Outside")
for o in B.OUT:
    o.parent = mover


def world_slide(t):
    """How far the outside world has slid back (+Y) past the bus: rolling in, brake, stop, then we drive off."""
    if t < C.BRAKE:
        return -14.0 + 12.4 * t / C.BRAKE
    if t < 1.4:
        return -1.6 + 1.6 * seg(t, C.BRAKE, 1.4)
    if t < C.DRIVE_OFF:
        return 0.0
    u = t - C.DRIVE_OFF
    return 1.6 * u * u if u < 3.0 else 14.4 + 9.6 * (u - 3.0)


for f in range(F0, F1 + 1, 2):
    mover.location = (0, world_slide(tof(f)), 0)
    mover.keyframe_insert("location", frame=f)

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
# memory: 25 people do not fit at full smoothing -> close people 1 level, everybody else none
for w, ch in CH.items():
    lvl = 1 if w in ("arian", "mahsa", "kian", "me", "driver", "officer") else 0
    for o in ch.objects:
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.levels, m.render_levels = 0, lvl
# my own head / hair / brows are never seen: off before any evaluation (no surface-deform noise)
for o in CH["me"].objects:
    if o.type in ("MESH", "CURVE") and o is not CH["me"].body and not any(
            s_ in o.name.lower() for s_ in ("sweater", "trousers", "sneaker")):
        bpy.data.objects.remove(o, do_unlink=True)
CH["me"].objects = objects_of(CH["me"].rig)
COPIES = {w for w in CH if w.startswith("crowd")}
CROWD = [f"pax{i}" for i in range(6)] + sorted(COPIES, key=lambda w: int(w[5:]))

# seats: (x, row)
SEAT = {"me": (B.R1_X, 5), "arian": (B.R2_X, 5), "kian": (B.LEFT_X, 5), "mahsa": (B.R1_X, 4)}
front_free = [(x, r) for r in range(5) for x in (B.LEFT_X, B.R1_X, B.R2_X) if (x, r) != (B.R1_X, 4)]
back_free = [(x, r) for r in (6, 7, 8, 9) for x in (B.LEFT_X, B.R1_X, B.R2_X) if not (r == B.MID_ROW and x > 0)]
RND.shuffle(front_free)
front = sorted(front_free[:12], key=lambda s: (s[1], s[0]))
back = [s for s in back_free if s != (B.R1_X, 9)][:8]
for w, s in zip(CROWD, front + back):
    SEAT[w] = s


def seat_pos(w, dy=0.14):
    x, r = SEAT[w]
    return Vector((x, B.ROWS[r] + dy, 0))


# ------------------------------------------------------------------ who gets off, and when (two queues)
WALK = 1.15                      # m/s in the aisle
STAND = 2.3                      # sit_to_stand clip length
DOOR_F = Vector((1.35, 0.62, 0))
DOOR_M = Vector((1.35, B.ROWS[B.MID_ROW], 0))


def exit_path(w, start_xy):
    x, r = SEAT[w]
    y0 = start_xy.y
    if r <= 5:                   # front door
        pts = [start_xy, Vector((B.AISLE_X, y0, 0)), Vector((B.AISLE_X, 1.05, 0)), Vector((0.55, 0.62, 0)), DOOR_F]
    else:                        # middle door
        ym = B.ROWS[B.MID_ROW]
        pts = [start_xy, Vector((B.AISLE_X, y0, 0)), Vector((B.AISLE_X, ym, 0)), DOOR_M]
        if x < 0 and r == B.MID_ROW:
            pts = [start_xy, Vector((B.AISLE_X, y0, 0)), DOOR_M]
    if abs(x - B.R2_X) < 0.01:   # window seat: shuffle past the aisle seat first
        pts.insert(1, Vector((B.R1_X, y0, 0)))
    clean = [pts[0]]
    for p in pts[1:]:
        if (p - clean[-1]).length > 0.05:
            clean.append(p)
    return clean


def path_len(pts):
    return sum((b - a).length for a, b in zip(pts, pts[1:]))


EXIT = {}                        # who -> (stand time, walk start, path, arrival time)


def plan_queue(names, t_first, door_gap=0.72):
    last = -1.0
    t = t_first
    for w in names:
        sp = seat_pos(w, 0.14) + Vector((0, -0.32, 0))
        pts = exit_path(w, sp)
        while True:
            arr = t + STAND + path_len(pts) / WALK
            if arr - last >= door_gap:
                break
            t += 0.1
        EXIT[w] = (t, t + STAND, pts, arr)
        last = arr
        t += 0.35


fq = sorted([w for w in CROWD if SEAT[w][1] <= 4], key=lambda w: (SEAT[w][1], -abs(SEAT[w][0] - B.AISLE_X)))
bq = sorted([w for w in CROWD if SEAT[w][1] >= 6], key=lambda w: abs(B.ROWS[SEAT[w][1]] - B.ROWS[B.MID_ROW]) + (0.5 if SEAT[w][0] > 0.5 else 0))
plan_queue(fq, 41.5)
plan_queue(bq, 42.4)
KIAN_STAND, KIAN_WALK = 45.6, 50.7
kp = seat_pos("kian") + Vector((0, -0.32, 0))
EXIT["kian"] = (KIAN_STAND, KIAN_WALK, exit_path("kian", kp), KIAN_WALK + path_len(exit_path("kian", kp)) / WALK)
print("EXIT last arrivals", round(max(v[3] for v in EXIT.values()), 1), flush=True)

# ------------------------------------------------------------------ body motion (segments in global seconds)
LIVE = range(F0 - 48, F1 + 1)


def overl(t0, t1):
    a, b = max(fr(t0), F0 - 48), min(fr(t1), F1)
    return (a, b) if b >= a else None


def ground_sit(ch, a, b):
    """Shift the hips so the seat bone rests on the cushion (keys of this segment only)."""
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


def sit(ch, t0, t1, pos, facing=180.0, name="sitting_idle", blend=0, turn=None):
    """Seated loop. turn=(t_a, t_b, from_facing) swings the body round on the seat."""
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


def walk_path(ch, t0, pts, name="walking", blend=6):
    L = path_len(pts)
    t1 = t0 + L / WALK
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
        d = max(0.0, min(L, (t - t0) * WALK))
        p, v = at(d)
        want = math.degrees(math.atan2(-v.x, v.y)) if v.length > 1e-4 else 0.0   # facing 0 = +Y
        prev = head.get("f", want)
        dd = (want - prev + 180) % 360 - 180
        head["f"] = prev + dd * 0.22
        return (p.x, p.y, 0.0), head["f"]
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=(ch.seed % 5) * 0.2, loop=True, in_place=True,
                place=place, blend=blend)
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


HIDE = {}                         # who -> [(t, hidden)]


def hidden_at(w, t):
    v = False
    for a, h in HIDE.get(w, []):
        if t >= a:
            v = h
    return v


# fast keying: meshes off in the viewport while we key (only the rigs are evaluated)
MESHES = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o.parent is not None]
for o in MESHES:
    o["vis"] = int(not o.hide_viewport)
    o.hide_viewport = True
print("KEYING bodies", flush=True)

# --- the crowd
for w in CROWD:
    ch = CH[w]
    t_st, t_wk, pts, arr = EXIT[w]
    sp = seat_pos(w)
    sit(ch, 0.0, t_st, sp)
    stand_up(ch, t_st, sp + Vector((0, 0.0, 0)), blend=8)
    walk_path(ch, t_wk, pts)
    HIDE[w] = [(0.0, False), (arr - 0.05, True)]

# --- Kian: sits across the aisle, stands, turns to us, goes
k = CH["kian"]
sit(k, 0.0, KIAN_STAND, seat_pos("kian"))
stand_up(k, KIAN_STAND, seat_pos("kian"), blend=8)
stand_idle(k, KIAN_STAND + STAND, KIAN_WALK, kp, -80.0, name="dismissing_gesture", turn=(KIAN_STAND + STAND, KIAN_STAND + STAND + 0.5, 180.0))
walk_path(k, KIAN_WALK, EXIT["kian"][2])
HIDE["kian"] = [(0.0, False), (EXIT["kian"][3] - 0.05, True)]

# --- Mahsa: in front of me; turns sideways in her seat to talk to us, ducks, turns again
mh = CH["mahsa"]
mp = seat_pos("mahsa")
sit(mh, 0.0, 29.8, mp)
sit(mh, 29.8, 40.6, mp, facing=100.0, name="sitting_talking", blend=8, turn=(29.8, 30.6, 180.0))
sit(mh, 40.6, 88.4, mp, facing=180.0, blend=8, turn=(40.6, 41.4, 100.0))
sit(mh, 88.4, C.FILM_END + 0.5, mp, facing=100.0, name="sitting_talking", blend=8, turn=(88.4, 89.2, 180.0))

# --- Arian and me
sit(CH["arian"], 0.0, C.FILM_END + 0.5, seat_pos("arian"), facing=180 - 14)
sit(CH["me"], 0.0, C.FILM_END + 0.5, seat_pos("me"))

# --- driver: drives, stands up and turns to us, sits back, drives off
dv = CH["driver"]
DP = SET["driver_seat"] + Vector((0, 0.1, 0))
sit(dv, 0.0, 14.8, DP, name="driving")
stand_up(dv, 14.8, DP, blend=8)
stand_idle(dv, 17.1, 19.8, DP + Vector((0, -0.3, 0)), -10.0, name="hands_forward_gesture", turn=(17.1, 17.7, 180.0))
sit(dv, 19.8, C.FILM_END + 0.5, DP, name="driving", blend=10)

# --- the "officer" at the front door
of = CH["officer"]
OP = Vector((0.98, 1.05, 0))
stand_idle(of, 40.2, 58.2, OP, 50.0, name="breathing_idle")
HIDE["officer"] = [(0.0, True), (40.6, False), (58.1, True)]

for o in MESHES:
    o.hide_viewport = not o["vis"]

# ducking: Arian and I bend down behind the seats (71.5 - 80.5)


def duck_k(t):
    return seg(t, C.DUCK, C.DUCK + 0.6) * (1 - seg(t, C.UNDUCK - 0.3, C.UNDUCK + 0.4))


for w, lean in (("arian", 0.55), ("me", 0.5), ("mahsa", 0.6)):
    rig = CH[w].rig
    if fr(C.UNDUCK + 0.4) < F0 or fr(C.DUCK) > F1:
        continue
    base = {}
    for fc in cast_fcurves(rig):
        if fc.data_path == "location" and fc.array_index == 2:
            base["z"] = fc
    frs = list(range(max(F0, fr(C.DUCK) - 2), min(F1, fr(C.UNDUCK + 0.5)) + 1))
    z0s = {f: (base["z"].evaluate(f) if "z" in base else rig.location.z) for f in frs}     # before any new key
    for f in frs:
        kd = duck_k(tof(f))
        rig.rotation_euler.x = lean * kd
        rig.keyframe_insert("rotation_euler", index=0, frame=f)
        rig.location.z = z0s[f] - 0.12 * kd
        rig.keyframe_insert("location", index=2, frame=f)

# ------------------------------------------------------------------ outside: the line by the tree, the officers
order = sorted(EXIT.items(), key=lambda kv: kv[1][3])
LINE = {}
for i, (w, (_, _, _, arr)) in enumerate(order):
    LINE[w] = (Vector((B.LINE_X + (i % 2) * 0.35, -3.6 + 0.62 * i, -0.6)), arr)
COLS = [(0.3, 0.12, 0.1), (0.1, 0.2, 0.3), (0.25, 0.25, 0.27), (0.35, 0.28, 0.12), (0.15, 0.25, 0.15)]
for i, (w, (spot, arr)) in enumerate(LINE.items()):
    root, parts = B.figure(f"Line {w}", COLS[i % len(COLS)])
    root.parent = mover
    door = DOOR_F if SEAT[w][1] <= 5 else DOOR_M
    d0 = Vector((door.x + 0.6, door.y, -0.6))
    for f in FR:
        t = tof(f)
        u = seg(t, arr, arr + 4.0)
        p = d0.lerp(spot, u)
        p.z += abs(math.sin((t - arr) * 7.0)) * 0.03 * (0 < u < 1)
        root.location = p
        root.rotation_euler.z = math.radians(90) if u >= 1 else math.atan2(spot.y - d0.y, spot.x - d0.x) - math.pi / 2
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", index=2, frame=f)
    for p_ in parts:
        p_.hide_render = True
        p_.keyframe_insert("hide_render", frame=1)
        p_.hide_render = False
        p_.keyframe_insert("hide_render", frame=fr(arr))
        p_.hide_render = True
        p_.keyframe_insert("hide_render", frame=fr(105.0))       # at the end: nobody is there any more

# officers outside with flashlights: two from the start, a third one appears at 69.6
TORCH = []
for i, (pos, t_in) in enumerate(((Vector((2.9, -1.2, -0.6)), 40.0), (Vector((3.2, 4.8, -0.6)), 40.0),
                                 (Vector((2.2, 2.2, -0.6)), 69.6))):
    root, parts = B.figure(f"Officer out {i}", (0.03, 0.035, 0.06), h=1.85)
    root.parent = mover
    root.location = pos
    lt = bpy.data.objects.new(f"Torch {i}", bpy.data.lights.new(f"Torch {i}", "SPOT"))
    sc.collection.objects.link(lt)
    lt.data.spot_size, lt.data.spot_blend, lt.data.color = math.radians(24), 0.5, (1.0, 0.95, 0.8)
    lt.parent = root
    lt.location = (0.25, 0, 1.25)
    lt.rotation_mode = "XYZ"
    bulb = P.sphere((0.25, -0.05, 1.25), 0.045, P.emit(f"Torch bulb {i}", (1.0, 0.95, 0.8), 30.0), f"Torch bulb {i}")
    bulb.parent = root
    for f in FR:
        t = tof(f)
        on = t >= t_in and t < 81.0
        lt.data.energy = 600.0 * on
        lt.data.keyframe_insert("energy", frame=f)
        for o in parts + [bulb]:
            o.hide_render = not (t >= t_in - 1.0 and t < 106.0)
            o.keyframe_insert("hide_render", frame=f)
        # beam sweeps across the bus windows (and over the ceiling while we duck)
        sw = math.sin(t * 0.9 + i * 2.0)
        aim = Vector((0.6 + sw * 0.9, 4.5 + sw * 3.0, 1.6 + 0.4 * duck_k(t)))
        d = aim - (pos + Vector((0.25, 0, 1.25)))
        root.rotation_euler.z = math.atan2(d.y, d.x) - math.pi / 2 if t >= t_in else 0.0
        root.keyframe_insert("rotation_euler", index=2, frame=f)
        lt.rotation_euler = (math.radians(90) - math.atan2(d.z, math.hypot(d.x, d.y)) , 0, 0)
        lt.keyframe_insert("rotation_euler", frame=f)
    TORCH.append(lt)

# the officer's torch inside (front door), 40.6 - 58
it = bpy.data.objects.new("Torch inside", bpy.data.lights.new("Torch inside", "SPOT"))
sc.collection.objects.link(it)
it.data.spot_size, it.data.spot_blend, it.data.color = math.radians(26), 0.45, (1.0, 0.95, 0.82)
it.rotation_mode = "QUATERNION"
for f in FR:
    t = tof(f)
    sc.frame_set(f) if F0 <= f <= F1 and (40.4 <= t <= 58.3) else None
    on = 40.6 <= t <= 58.0
    if on:
        hb = of.rig.pose.bones["hand_r"]
        p = of.rig.matrix_world @ hb.tail
    else:
        p = OP + Vector((0, 0, 1.2))
    it.location = p
    sw = math.sin(t * 1.3)
    aim = Vector((B.AISLE_X + 0.4 * sw, 6.0 + 2.5 * math.sin(t * 0.7), 1.1))
    it.rotation_quaternion = (aim - p).normalized().to_track_quat("-Z", "Y")
    it.data.energy = 250.0 * on
    it.keyframe_insert("location", frame=f)
    it.keyframe_insert("rotation_quaternion", frame=f)
    it.data.keyframe_insert("energy", frame=f)

# doors: the leaves fold aside
for nm, (t_open, t_close) in (("front", (C.DOOR_OPEN, C.DOOR_CLOSE)), ("mid", (C.DOOR_OPEN + 1.0, C.DOOR_CLOSE - 1.0))):
    for k_, o in enumerate(SET["doors"][nm]):
        y0 = o.location.y
        for f in FR:
            u = seg(tof(f), t_open, t_open + 0.8) * (1 - seg(tof(f), t_close, t_close + 0.8))
            o.location = (B.BW / 2 + 0.03 + 0.12 * u, y0 + (-1 if k_ == 0 else 1) * 0.0, 1.0)
            o.scale = (1.0, 1.0 - 0.75 * u, 1.0)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("scale", frame=f)

# the wet jacket on the back seat: there only at the end
for o in SET["jacket"]:
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=1)
    o.hide_render = False
    o.keyframe_insert("hide_render", frame=fr(104.0))
jl = bpy.data.objects.new("Jacket light", bpy.data.lights.new("Jacket light", "POINT"))
sc.collection.objects.link(jl)
jl.location = (B.JACKET[0][0] - 0.3, B.JACKET[0][1] - 0.9, 1.75)
jl.data.color, jl.data.shadow_soft_size = (0.7, 0.8, 1.0), 0.3
for t_, e_ in ((0.0, 0.0), (104.0, 0.0), (105.5, 30.0)):
    jl.data.energy = e_
    jl.data.keyframe_insert("energy", frame=fr(t_))

# ------------------------------------------------------------------ necks: heads turn to what people look at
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


FRONT = Vector((0.5, -4.0, 1.3))
OUTR = Vector((4.3, 1.5, 0.6))          # out of the right windows: the line by the tree
REAR = Vector((0.0, 16.0, 1.2))
DOOR_PT = Vector((1.1, 0.8, 1.4))


def P_(v):
    return lambda: v


def H_(w):
    return lambda: head_pos(CH[w])


ph_pt = {}
LOOK = {
    "arian": [(0, None), (1.3, "me"), (3.0, FRONT), (5.3, "me"), (6.2, "phone"), (10.6, "me"), (15.0, H_("driver")),
              (19.6, FRONT), (23.8, "me"), (26.8, "phone"), (30.4, H_("mahsa")), (40.4, DOOR_PT), (44.5, H_("officer")),
              (46.0, H_("kian")), (50.6, H_("kian")), (53.5, OUTR), (58.9, "phone"), (63.3, OUTR), (66.8, "me"),
              (69.6, OUTR), (71.6, None), (80.3, FRONT), (84.0, REAR), (88.2, "phone"), (92.0, H_("mahsa")),
              (97.6, "phone"), (99.0, "me"), (105.6, REAR), (110.5, "phone")],
    "mahsa": [(0, None), (3.0, FRONT), (15.0, H_("driver")), (19.6, FRONT), (30.4, "me"), (32.4, H_("arian")),
              (34.8, "me"), (40.6, DOOR_PT), (44.0, None), (88.6, "me"), (93.5, H_("arian")), (95.5, "me"),
              (97.6, "phone"), (105.6, REAR)],
    "kian": [(0, None), (1.3, FRONT), (10.6, "me"), (15.0, H_("driver")), (19.6, FRONT), (30.4, H_("mahsa")),
             (41.0, DOOR_PT), (46.3, "me"), (48.0, H_("arian")), (50.0, H_("arian")), (50.8, None)],
    "driver": [(0, None), (15.2, "me"), (17.5, H_("arian")), (19.4, FRONT), (41.0, DOOR_PT), (58.5, FRONT)],
    "officer": [(0, None), (40.8, "me"), (42.5, H_("arian")), (44.5, H_("kian")), (50.5, H_("pax0")), (53.0, "me")],
}
for w in CROWD:
    pos = seat_pos(w)
    side = Vector((-6.0 if pos.x < 0 else 6.0, pos.y - 2.0, 1.2))
    back = Vector((B.AISLE_X, pos.y + 4.0, 1.2))
    t_st = EXIT[w][0]
    LOOK[w] = [(0, None), (1.2 + RND.uniform(0, 0.5), side), (3.0 + RND.uniform(0, 0.6), FRONT),
               (15.0 + RND.uniform(0, 0.8), H_("driver")), (19.6 + RND.uniform(0, 0.5), FRONT),
               (24.0 + RND.uniform(0, 3), RND.choice([side, back])), (29.0 + RND.uniform(0, 3), FRONT),
               (40.6 + RND.uniform(0, 0.4), DOOR_PT), (t_st, None)]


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


# my phone (right hand, IK) from 5.2 s; at my ear 101 - 105.4
glow = P.emit("Phone glow", (0.75, 0.85, 1.0), 3.0)
phone = P.box((0, 0, 0), (0.075, 0.009, 0.15), P.mat("Phone body", (0.05, 0.05, 0.06), 0.3), "My phone", bevel=0.004)
scr = P.plane((0, -0.0052, 0), (0.066, 0.138), glow, rot=(math.radians(90), 0, 0), name="My phone screen")
scr.parent = phone
phone.rotation_mode = "QUATERNION"
PH0 = 5.2
EAR = (100.9, 101.6, 105.0, 105.7)
tgt_h = P.empty("Phone hand target")
ik = rig_me.pose.bones["lowerarm_r"].constraints.new("IK")
ik.target, ik.chain_count = tgt_h, 2
for t, v in ((0, 0.0), (PH0 - 0.3, 0.0), (PH0 + 0.35, 1.0)):
    ik.influence = v
    ik.keyframe_insert("influence", frame=fr(t))
MY_FWD = Vector((0, -1, 0))
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    hold = my_eye() + MY_FWD * 0.3 + Vector((-0.06, 0, -0.24))
    ear = my_eye() + Vector((0.13, 0.08, -0.03))
    u = seg(t, EAR[0], EAR[1]) * (1 - seg(t, EAR[2], EAR[3]))
    tgt_h.location = hold.lerp(ear, u)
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
    for t, v in ((0, False), (PH0 - 0.25, True)):
        o.hide_render = not v
        o.keyframe_insert("hide_render", frame=fr(t))
ph_light = bpy.data.objects.new("Phone light", bpy.data.lights.new("Phone light", "POINT"))
sc.collection.objects.link(ph_light)
ph_light.data.color = (0.7, 0.8, 1.0)
ph_light.parent = phone
ph_light.location = (0, -0.12, 0)
for f in FR:
    t = tof(f)
    lit = any(a - 0.2 <= t <= b + 0.6 for a, b, _, _ in C.PHONE) or (C.CALL[0] <= t <= C.CALL[1] + 4.0)
    ph_light.data.energy = (5.0 if lit else 1.2) * seg(t, PH0, PH0 + 0.4)
    ph_light.data.keyframe_insert("energy", frame=f)

# keys for the necks (meshes off again while evaluating)
for o in MESHES:
    o.hide_viewport = True
NECK = {}
for w, ch in CH.items():
    if w == "me" or w not in LOOK:
        continue
    if w in COPIES and not any(F0 <= fr(t) <= F1 for t, _ in LOOK[w]) and EXIT[w][0] < T0:
        continue
    NECK[w] = neck_rig(ch)
    tgt = NECK[w]
    d_prev = None
    limit = 82 if w in ("arian", "mahsa") else 70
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
        d.z = max(-0.5, min(0.4, want.normalized().z)) if p is not None else (-0.35 * duck_k(t))
        d = d if d_prev is None else d_prev.lerp(d, 0.3).normalized()
        d_prev = d
        tgt.location = hp + d * 2.0
        tgt.keyframe_insert("location", frame=f)
for o in MESHES:
    o.hide_viewport = not o["vis"]

# faces: worry + lip movement on their lines (copies share the face of their original)
WORRY = {"arian": [(0, 0.2), (1.2, 1.3), (3.0, 1.8), (8.4, 1.5), (23.5, 1.9), (44.0, 2.0), (80.5, 1.6), (97.6, 2.0)],
         "mahsa": [(0, 0.3), (3.0, 1.2), (30.0, 1.6), (41.0, 1.9), (88.0, 1.7)],
         "driver": [(0, 0.2), (3.0, 1.4), (41.0, 1.8)], "officer": [(0, 0.0)], "kian": [(0, 0.3), (3.0, 1.2), (45.6, 0.6)]}
for w, ch in CH.items():
    if w == "me" or w in COPIES:
        continue
    sk = ch.body.data.shape_keys
    for f in FR:
        t = tof(f)
        v = 0.0
        for a_, x in WORRY.get(w, [(0, 0.1), (1.2, 0.9), (3.0, 1.4), (40.6, 1.8)]):
            if t >= a_:
                v = x
        st = dict(t=t, seed=ch.seed, worry=v, talking=C.speaking(w, t), zombie=0.0)
        for kname, val in anim.face(st).items():
            if kname in ch.keys:
                ch._put(sk, f'key_blocks["{kname}"].value', 0, f, max(0.0, min(1.0, val)))
    ch.flush()

# hide / show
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
w_.color = (0.02, 0.025, 0.06)
cab = P.area_light((0, 6.5, 2.1), (0, 6.5, 0), 260, 1.2, (0.6, 0.7, 1.0), size_y=11.0, name="Cabin light")
lamp = P.area_light((0.9, B.ROWS[5] - 0.3, 1.75), (0.7, B.ROWS[5], 0.9), 40, 0.25, (1.0, 0.62, 0.3), name="Reading lamp")
fill = P.area_light((B.AISLE_X, B.ROWS[5] - 2.5, 1.9), (0.6, B.ROWS[5], 1.0), 60, 1.0, (0.7, 0.75, 1.0), name="Face fill")
moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
sc.collection.objects.link(moon)
moon.data.energy, moon.data.color = 0.5, (0.55, 0.6, 1.0)
moon.rotation_euler = (math.radians(60), 0, math.radians(200))
red = P.area_light((0.3, -2.5, 1.6), (0, 5, 1.2), 0, 1.5, (1.0, 0.12, 0.1), name="Police red")
blue = P.area_light((1.4, -2.5, 1.6), (0, 5, 1.2), 0, 1.5, (0.15, 0.3, 1.0), name="Police blue")
red2 = P.area_light((2.6, 3.0, 1.4), (0, 6, 1.2), 0, 2.0, (1.0, 0.12, 0.1), name="Police red side")
blue2 = P.area_light((2.6, 8.0, 1.4), (0, 7, 1.2), 0, 2.0, (0.15, 0.3, 1.0), name="Police blue side")
light_mat = SET["light"].node_tree.nodes["Emission"].inputs["Strength"]
scr_mat = SET["screen"].node_tree.nodes["Emission"].inputs["Strength"]
for f in FR:
    t = tof(f)
    on = int(t / 0.28) % 2
    k_ = seg(t, 2.8, 3.1) * (1 - seg(t, C.DRIVE_OFF + 0.5, C.DRIVE_OFF + 4.0))
    dark = seg(t, C.LIGHTS_OFF, C.LIGHTS_OFF + 0.15)
    red.data.energy = (900 if on else 60) * k_
    blue.data.energy = (60 if on else 900) * k_
    red2.data.energy = (500 if on else 40) * k_ * dark
    blue2.data.energy = (40 if on else 500) * k_ * dark
    cab.data.energy = 260 * (1 - dark)
    lamp.data.energy = 40 * (1 - dark)
    fill.data.energy = 60 * (1 - dark) + 14 * dark
    for l_ in (red, blue, red2, blue2, cab, lamp, fill):
        l_.data.keyframe_insert("energy", frame=f)
    light_mat.default_value = 2.0 * (1 - dark)
    light_mat.keyframe_insert("default_value", frame=f)
    scr_mat.default_value = 0.9 * (1 - 0.8 * dark)
    scr_mat.keyframe_insert("default_value", frame=f)
    for m_, a_ in ((REDM, on), (BLUEM, 1 - on)):
        st_ = m_.node_tree.nodes["Emission"].inputs["Strength"]
        st_.default_value = (14 if a_ else 0.5) * seg(t, 2.8, 3.1)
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
# looking back over my shoulder (84-88 s) the camera sees my own neck from inside: hide my body for that look
LOOK_BACK = [(84.05, 88.3), (105.75, 110.45)]        # rear window, then the back seat with the wet jacket
for o in ME.objects:
    if o.type in ("MESH", "CURVE") and not o.hide_render:
        for t_, h_ in [(0.0, False)] + [(t, h) for a, b in LOOK_BACK for t, h in ((a, True), (b, False))]:
            o.hide_render = h_
            o.keyframe_insert("hide_render", frame=max(1, fr(t_)))

# ------------------------------------------------------------------ POV camera: snaps to a target, then holds
CAM = [(0.0, P_(Vector((B.AISLE_X - 0.1, 0.0, 1.2))), 0.2), (1.35, H_("arian"), 0.5), (2.95, P_(Vector((0.2, -1.0, 1.3))), 0.5),
       (5.25, "phone", 0.5), (8.45, H_("arian"), 0.5),
       (10.5, "phone", 0.35), (12.8, H_("arian"), 0.4), (14.9, H_("driver"), 0.5), (19.4, P_(Vector((0.9, -6.0, 0.8))), 0.4),
       (23.6, H_("arian"), 0.5), (26.6, "phone", 0.5), (30.2, H_("mahsa"), 0.5), (40.3, P_(DOOR_PT), 0.5),
       (41.5, H_("officer"), 0.4), (44.0, P_(Vector((B.AISLE_X, 3.0, 1.3))), 0.25), (45.8, H_("kian"), 0.5),
       (50.0, H_("arian"), 0.6), (50.8, H_("kian"), 0.3), (53.5, P_(OUTR), 0.35), (57.5, P_(DOOR_PT), 0.4),
       (58.9, "phone", 0.5), (63.2, P_(Vector((3.0, 0.5, 1.0))), 0.4), (66.7, H_("arian"), 0.6),
       (69.5, P_(Vector((2.4, 2.4, 1.1))), 0.6), (71.6, H_("arian"), 0.5), (74.2, P_(Vector((0.36, 4.6, 1.95))), 0.3),
       (77.0, H_("arian"), 0.4), (80.2, H_("driver"), 0.5), (84.0, P_(REAR), 0.4), (88.1, "phone", 0.5),
       (91.8, H_("mahsa"), 0.5), (97.5, "phone", 0.5), (98.9, H_("arian"), 0.6), (100.6, "phone", 0.5),
       (101.2, P_(Vector((1.0, 5.0, 1.25))), 0.3), (105.6, P_(Vector((0.36, 12.4, 0.75))), 0.6),
       (108.0, P_(Vector((0.36, 15.0, 1.1))), 0.15), (110.3, "phone", 0.5)]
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
    jolt = math.sin(math.pi * seg(t, C.BRAKE, 1.4)) * 0.1
    eye += Vector((0, -jolt, -jolt * 0.25))
    j2 = math.sin(math.pi * seg(t, C.DRIVE_OFF, C.DRIVE_OFF + 0.6)) * 0.09        # thrown back when we drive off
    eye += Vector((0, j2, 0))
    eye.z -= 0.38 * duck_k(t)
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
sc.render.engine = "CYCLES"            # on this CPU-only machine: ~4x faster than EEVEE and cleaner (denoised)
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
