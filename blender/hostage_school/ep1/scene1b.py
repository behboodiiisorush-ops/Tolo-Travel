"""«مدرسه‌ی گروگان‌ها» قسمت ۱ — صحنه ۱ نسخه‌ی ۲ «حمله»: the event starts at second 3 (the user's wish).
Re-uses the school set of scene1.py (everything above its «the cast» block), then: the gate blast (fireball, smoke,
flying gate leaves, a flash through the class windows, flickering lights, camera shake), three SUVs racing in,
six masked men and the leader, the students jumping up and hiding.
    ../../cast/bpy.sh scene1b.py --still 40,200,...   -> test/b_XXXX.png
    ../../cast/bpy.sh scene1b.py --save               -> s1b.blend (render1b.py renders it)
"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "scene1.py")).read()
src = src.split("# ------------------------------------------------------------------ the cast")[0]
src = src.replace("from lines1 import SHOTS, LINES, END, FPS, fr, shot_at", "from lines1b import SHOTS, LINES, END, FPS, fr, shot_at, BOOM")
src = src.replace('os.path.dirname(os.path.abspath(__file__))', repr(HERE), 1)
exec(compile(src, "scene1_set", "exec"))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402

R = random.Random(7)


def fcurves(o):
    act = o.animation_data.action
    return act.layers[0].strips[0].channelbags[0].fcurves if hasattr(act, "layers") else act.fcurves


def interp(o, kind):
    for fc in fcurves(o):
        for kp in fc.keyframe_points:
            kp.interpolation = kind


# ------------------------------------------------------------------ the clock stays at 9:41
minute.animation_data_clear()
minute.rotation_euler = (math.radians(41 * 6), 0, 0)

# ------------------------------------------------------------------ the gate (two steel leaves) and the blast
GATE = Vector((24.0, -13.6, 0.0))
gate_m = M("gate", (0.2, 0.22, 0.24))
leaves = []
for s in (-1, 1):
    g = P.empty(f"Gate leaf {s}")
    for k in range(9):
        b = box((s * (0.2 + 0.42 * k), 0, 0.95), (0.05, 0.05, 1.8), gate_m, "Gate bar")
        b.parent = g
    for z in (0.15, 1.75):
        b = box((s * 1.9, 0, z), (3.8, 0.06, 0.08), gate_m, "Gate rail")
        b.parent = g
    leaves.append(g)
for g, s, land, spin in ((leaves[0], -1, Vector((19.0, -8.5, 0.05)), (math.radians(-88), 0.4, 1.9)),
                         (leaves[1], 1, Vector((29.5, -10.0, 0.05)), (math.radians(88), -0.3, -1.4))):
    g.location = GATE
    g.rotation_euler = (0, 0, 0)
    g.keyframe_insert("location", frame=1)
    g.keyframe_insert("rotation_euler", frame=1)
    g.keyframe_insert("location", frame=fr(BOOM))
    g.keyframe_insert("rotation_euler", frame=fr(BOOM))
    for f in range(fr(BOOM) + 1, fr(BOOM + 0.8) + 1):           # thrown into the yard on an arc
        u = (f - fr(BOOM)) / (fr(BOOM + 0.8) - fr(BOOM))
        p = GATE.lerp(land, u) + Vector((0, 0, 4.5 * u * (1 - u)))
        g.location = p
        g.rotation_euler = (spin[0] * u, spin[1] * u * 3, spin[2] * u)
        g.keyframe_insert("location", frame=f)
        g.keyframe_insert("rotation_euler", frame=f)
scorch = P.cyl(GATE + Vector((0, 0, 0.005)), GATE + Vector((0, 0, 0.015)), 4.0, M("scorch", (0.07, 0.065, 0.06), 0.02), "Scorch")
scorch.scale = (0.001, 0.001, 1)
scorch.keyframe_insert("scale", frame=fr(BOOM) - 1)
scorch.scale = (1, 1, 1)
scorch.keyframe_insert("scale", frame=fr(BOOM) + 2)

fire_m = [emit("Fire core", (1.0, 0.7, 0.25), 3.2), emit("Fire", (1.0, 0.38, 0.06), 2.6), emit("Fire deep", (0.8, 0.16, 0.03), 2.0)]
FIRE = []
for k in range(14):
    off = Vector((R.uniform(-2.2, 2.2), R.uniform(-1.2, 1.2), R.uniform(0.4, 2.6)))
    s_ = P.sphere(GATE + off, 1.0, fire_m[k % 3], "Fireball")
    FIRE.append((s_, off, R.uniform(0.6, 1.4), R.random() * 6))
for s_, off, big, ph in FIRE:
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        if t < BOOM:
            sc_ = 0.001
        else:
            u = t - BOOM
            burst = big * 2.6 * min(1.0, u / 0.35) * math.exp(-max(0.0, u - 0.35) / 0.9)
            flame = big * (0.55 if u < 4.0 else max(0.28, 0.55 - 0.05 * (u - 4.0))) * min(1.0, u / 0.5) * (0.8 + 0.2 * math.sin(9 * t + ph))
            sc_ = max(0.001, burst + flame)
        s_.scale = (sc_, sc_, sc_ * (1.0 if t < BOOM + 1.5 else 1.5))
        lift = 0.0 if t < BOOM else min(2.0, (t - BOOM) * 2.5) * 0.4
        s_.location = GATE + off * (1.0 if t < BOOM + 1 else 0.5) + Vector((0, 0, lift))
        s_.keyframe_insert("scale", frame=f)
        s_.keyframe_insert("location", frame=f)
smoke_m = [PP.toon_mat("smoke dark", (0.36, 0.35, 0.34), 0.25), PP.toon_mat("smoke grey", (0.55, 0.54, 0.52), 0.3)]
for k in range(16):
    t0 = BOOM + 0.15 + k * 0.35
    base = GATE + Vector((R.uniform(-2.5, 1.5), R.uniform(-2.5, 0.0), 1.5))
    s_ = P.sphere(base, 1.0, smoke_m[k % 2], "Smoke")
    drift = Vector((R.uniform(-0.6, -0.2), R.uniform(-0.3, 0.2), R.uniform(0.9, 1.4)))
    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS
        u = t - t0
        if u < 0:
            r = 0.001
            p = base
        else:
            r = min(4.0, 0.8 + 0.55 * u)
            p = base + drift * u
        s_.scale = (r, r, r * 0.85)
        s_.location = p
        s_.keyframe_insert("scale", frame=f)
        s_.keyframe_insert("location", frame=f)
blast = bpy.data.objects.new("Blast light", bpy.data.lights.new("Blast light", "POINT"))
sc.collection.objects.link(blast)
blast.location = GATE + Vector((0, 0, 2.5))
blast.data.color = (1.0, 0.55, 0.2)
blast.data.shadow_soft_size = 1.5
flash = P.area_light((24.0, -3.0, Z1 + 1.4), (24.0, 6.0, Z1 + 0.6), 0.0, 6.0, (1.0, 0.6, 0.3), size_y=2.5, name="Window flash")
for f in range(1, N + 1):
    t = (f - 1) / FPS
    u = t - BOOM
    if u < 0:
        e, w = 0.0, 0.0
    else:
        e = 3.0e6 * math.exp(-u / 0.35) + 6.0e4 * (0.85 + 0.15 * math.sin(11 * t))
        w = 2.4e4 * math.exp(-u / 0.25) + 600 * (0.8 + 0.2 * math.sin(13 * t))
    blast.data.energy = e
    blast.data.keyframe_insert("energy", frame=f)
    flash.data.energy = w
    flash.data.keyframe_insert("energy", frame=f)
# class lights flicker at the blast and stay dim (power hit)
for o in [o for o in bpy.data.objects if o.name.startswith("Class light") and o.type == "LIGHT"]:
    for t, e in ((0, 110), (BOOM, 110), (BOOM + 0.05, 0), (BOOM + 0.15, 90), (BOOM + 0.3, 0), (BOOM + 0.45, 60),
                 (BOOM + 0.6, 10), (BOOM + 0.8, 55), (END, 55)):
        o.data.energy = e
        o.data.keyframe_insert("energy", frame=fr(t))
    interp(o.data, "CONSTANT")
st_in = cl_m.node_tree.nodes["Emission"].inputs["Strength"]
for t, e in ((0, 2.5), (BOOM, 2.5), (BOOM + 0.05, 0.0), (BOOM + 0.15, 2.0), (BOOM + 0.3, 0.0), (BOOM + 0.8, 1.2)):
    st_in.default_value = e
    st_in.keyframe_insert("default_value", frame=fr(t))

# ------------------------------------------------------------------ the SUVs: along the street, in through the gate
_cm = CAR_M.node_tree.nodes
for m_, col in ((CAR_M, (0.022, 0.023, 0.027)), (WIN_M, (0.06, 0.075, 0.09))):
    for nd in m_.node_tree.nodes:
        for nm in ("Base Color", "Color"):
            if nm in nd.inputs and nd.type not in ("OUTPUT_MATERIAL",):
                try:
                    nd.inputs[nm].default_value = (*col, 1)
                except Exception:
                    pass
from mathutils import geometry  # noqa: E402,F401


def catmull(pts, n=40):
    out = []
    P_ = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        for j in range(n):
            s = j / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * s ** 3))
    out.append(pts[-1])
    return out


FINAL = [Vector((18.5, -6.5)), Vector((23.8, -5.5)), Vector((28.6, -7.6))]
for k, car in enumerate(CARS):
    car.animation_data_clear()
    pts = [Vector((-40.0 - 12 * k, -16.9)), Vector((14.0, -16.9)), Vector((22.5, -15.4)), Vector((24.0, -12.0)),
           Vector((24.0 + (FINAL[k].x - 24.0) * 0.5, -9.5)), FINAL[k]]
    path = catmull(pts)
    L = [0.0]
    for a, b in zip(path, path[1:]):
        L.append(L[-1] + (b - a).length)
    tot, v, brake = L[-1], 17.0, 9.0
    t_go = 6.2 + 0.55 * k - (tot - brake) / v + 1.6      # arrive at the gate about 7.4 + 0.55 k s
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        u = t - t_go
        if u <= 0:
            d = 0.0
        elif u * v < tot - brake:
            d = u * v
        else:
            ub = u - (tot - brake) / v
            tb = 2 * brake / v
            d = tot - brake + (v * min(ub, tb) - 0.5 * v / tb * min(ub, tb) ** 2)
        d = min(d, tot)
        i = max(1, next((j for j, x in enumerate(L) if x >= d), len(L) - 1))
        a, b = path[i - 1], path[i]
        w_ = 0 if L[i] == L[i - 1] else (d - L[i - 1]) / (L[i] - L[i - 1])
        p = a.lerp(b, w_)
        h = math.atan2((b - a).y, (b - a).x)
        dip = 0.0
        if 0 < u and d >= tot - brake and d < tot:                    # nose dips while braking
            dip = math.radians(2.5)
        car.location = (p.x, p.y, 0.0)
        car.rotation_euler = (0, dip, h)
        car.keyframe_insert("location", frame=f)
        car.keyframe_insert("rotation_euler", frame=f)
for o in [o for o in bpy.data.objects if o.name.startswith("SUV body") or o.name.startswith("SUV cabin")]:
    pass

# ------------------------------------------------------------------ the cast
CH = {}
for k in ("arian", "daniel", "sara", "teacher", "s1", "s2", "s3", "s4", "s5", "leader", "a1", "a2", "a3", "a4", "a5", "a6"):
    CH[k] = HC.spawn(k)
CLIP = {}


def clip(n):
    if n not in CLIP:
        CLIP[n] = mocap.load(os.path.join(MOC, n + ".fbx"))
    return CLIP[n]


def hold(who, name, t0, t1, pos, facing, **kw):
    mocap.apply(CH[who], clip(name), start=fr(t0), length=fr(t1) - fr(t0), offset=pos, facing=facing, **kw)


SIT = Z1
EAST, WEST, SOUTH, NORTH = -90, 90, 180, 0
UP = BOOM + 0.12
STAND_END = UP + 2.3 / 1.6
AISLE = {"arian": ((23.0, 2.45), EAST + 25), "daniel": ((23.0, 3.45), EAST - 25), "sara": ((22.35, 2.95), EAST)}
WINDOW = {"arian": (23.2, 0.55), "daniel": (24.4, 0.6)}
for k, (who, (x, y)) in enumerate(SEATS.items()):
    face0 = EAST - 45 if who == "daniel" else EAST
    hold(who, "sitting_idle", 0.0, UP, (x, y, SIT), face0, src_from=(k * 0.6) % 3.5, loop=True, speed=0.7)
    hold(who, "sit_to_stand", UP, STAND_END, (x, y, SIT), face0, speed=1.6, blend=3)
    if who in ("arian", "daniel"):
        hold(who, "terrified", STAND_END, 6.0, (x, y, SIT), face0, src_from=3.0, blend=5)
        wx, wy = WINDOW[who]
        hold(who, "nervously_look_around" if who == "arian" else "breathing_idle", 6.0, 14.0, (wx, wy, SIT), SOUTH,
             src_from=0.5 * k)
    else:
        hold(who, "terrified", STAND_END, 14.0 if who == "sara" else 24.0, (x, y, SIT), EAST, src_from=3.0 + 0.4 * k,
             loop=True, blend=5)
    if who in AISLE:
        (ax, ay), fa = AISLE[who]
        hold(who, "terrified", 14.0, 24.0, (ax, ay, SIT), fa, src_from=6.0 + k * 0.5, loop=True)
        hold(who, "kneeling_idle", 24.0, END + 0.2, (ax, ay, SIT), fa, loop=True, speed=0.6, src_from=k * 0.4, blend=10)
    else:
        hold(who, "male_action_pose", 24.0, END + 0.2, (x, y + 0.45, SIT), EAST + 20 * ((k % 3) - 1), blend=10)
TX = BOARD_X - 0.7
hold("teacher", "reloading", 0.0, UP, (TX, 3.6, SIT), EAST, in_place=True, loop=True, speed=0.55)
hold("teacher", "terrified", UP, 14.0, (TX, 3.6, SIT), WEST + 40, src_from=2.0, blend=5)
hold("teacher", "nervously_look_around", 14.0, 22.2, (27.0, 3.4, SIT), WEST, loop=True)
hold("teacher", "hands_forward_gesture", 22.2, 25.3, (27.0, 3.4, SIT), WEST, blend=6)
hold("teacher", "nervously_look_around", 25.3, END + 0.2, (27.0, 3.4, SIT), WEST, loop=True, blend=6)
AWAY = (200.0, 200.0, -50.0)
LEADER = Vector((24.0, -11.0, 0.0))
hold("leader", "breathing_idle", 0.0, 14.0, AWAY, NORTH, loop=True)
hold("leader", "breathing_idle", 14.0, END + 0.2, tuple(LEADER), NORTH, loop=True)
MEN = {"a1": ((16.6, -6.0), (21.6, -1.6)), "a2": ((20.6, -5.2), (22.6, -1.4)), "a3": ((22.4, -3.6), (23.6, -1.3)),
       "a4": ((25.6, -3.6), (24.6, -1.3)), "a5": ((27.6, -5.2), (25.6, -1.4)), "a6": ((31.4, -6.0), (26.6, -1.6))}
for j, (who, (a, b)) in enumerate(MEN.items()):
    a, b = Vector(a), Vector(b)
    hold(who, "breathing_idle", 0.0, 14.0, AWAY, NORTH, loop=True)
    head = math.degrees(math.atan2(-(b - a).x, (b - a).y))          # facing: 0 = +y, direction (-sin, cos)
    n = fr(END + 0.2) - fr(14.0)
    t_walk = 4.6 + 0.12 * j

    def place(i, a=a, b=b, head=head, t_walk=t_walk):
        u = min(1.0, (i / FPS) / t_walk)
        p = a.lerp(b, u)
        return (p.x, p.y, 0.0), head
    mocap.apply(CH[who], clip("pistol_walk"), start=fr(14.0), length=n, in_place=True, loop=True, place=place,
                src_from=0.1 * j)
for ch in CH.values():
    for fc in fcurves(ch.rig):
        if fc.data_path in ("location", "rotation_euler"):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"

# ------------------------------------------------------------------ cameras
CAMS = {}


def shake(t):
    u = t - BOOM
    if u < 0 or u > 2.0:
        return Vector((0, 0, 0))
    a = 0.07 * math.exp(-u / 0.45)
    return Vector((a * math.sin(53 * t), a * 0.6 * math.sin(41 * t + 1.3), a * 0.8 * math.sin(67 * t + 0.4)))


def camera(name, keys, lens=35, shaky=False):
    cam = bpy.data.objects.new("Cam " + name, bpy.data.cameras.new("Cam " + name))
    sc.collection.objects.link(cam)
    cam.data.lens = lens
    cam.data.sensor_width = 36
    cam.data.clip_start = 0.05
    cam.rotation_mode = "QUATERNION"
    t0, t1 = keys[0][0], keys[-1][0]
    for f in range(fr(t0), fr(t1) + 1):
        t = (f - 1) / FPS
        for (a, la, ta), (b, lb, tb) in zip(keys, keys[1:]):
            if a <= t <= b:
                u = seg(t, a, b)
                loc = Vector(la).lerp(Vector(lb), u)
                tgt = Vector(ta).lerp(Vector(tb), u)
                break
        if shaky:
            loc = loc + shake(t)
            tgt = tgt + shake(t + 0.07) * 4
        cam.location = loc
        cam.rotation_quaternion = (tgt - loc).to_track_quat("-Z", "Y")
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
    CAMS[name] = cam
    return cam


Z = Z1
camera("A", [(0.0, (24.35, 2.95, Z + 1.4), (22.8, 2.95, Z + 0.98)), (3.0, (24.3, 2.95, Z + 1.37), (22.8, 2.95, Z + 0.98))], lens=22)
camera("B", [(3.0, (18.6, 7.4, Z + 2.1), (27.0, 2.6, Z + 1.0)), (6.0, (19.0, 7.1, Z + 2.0), (27.0, 2.9, Z + 1.1))], lens=22, shaky=True)
camera("C", [(6.0, (36.5, -3.4, 5.0), (23.0, -12.5, 1.0)), (11.0, (35.8, -3.8, 4.4), (23.5, -9.0, 0.8))], lens=24)
camera("D", [(11.0, (23.8, -1.9, Z + 1.25), (23.8, 0.6, Z + 1.45)), (14.0, (23.8, -1.6, Z + 1.3), (23.8, 0.6, Z + 1.45))], lens=30)
camera("E", [(14.0, (26.0, -14.6, 1.7), (23.5, -1.0, 3.0)), (19.0, (25.7, -14.0, 1.75), (23.5, -1.0, 3.2))], lens=26)
camera("F", [(19.0, (24.25, -9.5, 1.5), (24.0, -11.0, 1.78)), (22.0, (24.2, -9.65, 1.5), (24.0, -11.0, 1.8))], lens=36)
camera("G", [(22.0, (19.0, 7.3, Z + 1.9), (27.5, 3.4, Z + 1.2)), (27.0, (19.4, 7.0, Z + 1.75), (27.5, 3.2, Z + 1.0))], lens=22)
camera("H", [(27.0, (24.5, 2.95, Z + 0.95), (22.8, 2.95, Z + 0.95)), (36.0, (24.4, 2.97, Z + 0.92), (22.8, 2.95, Z + 0.95))], lens=24)

# ------------------------------------------------------------------ faces
LS = lipsync.Voices(fps=FPS)
for a, b, who, text, fn in LINES:
    LS.add(who, os.path.join(HERE, "voices", fn + ".mp3"), a)
WIN_OUT = Vector((24.0, -6.0, 1.0))
TE = Vector((27.0, 3.4, Z + 1.72))
AR_H, DA_H, SA_H = Vector((23.0, 2.45, Z + 1.15)), Vector((23.0, 3.45, Z + 1.15)), Vector((22.35, 2.95, Z + 1.15))


def look_target(who, t):
    if who == "leader":
        return Vector((23.8, 0.0, Z + 1.6))
    if who in MEN:
        return None
    if t < BOOM:
        if who == "arian":
            return Vector((22.8, 4.0, Z + 1.15))
        if who == "daniel":
            return Vector((22.8, 1.9, Z + 1.15))
        return Vector((BOARD_X, 3.6, Z + 1.6))
    if t < 14.0:
        return WIN_OUT if who in ("arian", "daniel") or t < 6.0 else Vector((24.0, -3.0, Z + 1.0))
    if t < 27.0:
        return TE if t >= 22.0 or who == "teacher" else Vector((24.0, -2.0, Z + 1.2))
    if who in ("arian", "daniel", "sara"):                      # in H: to each other, sideways (pupils stay visible)
        cam = Vector((24.5, 2.95, Z + 0.95))
        other = {"arian": DA_H, "daniel": AR_H, "sara": AR_H}[who]
        return other.lerp(cam, 0.45)
    return TE


for who, ch in CH.items():
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        lv = LS.level(who, t) if who in ("arian", "daniel", "sara", "teacher") else 0.0
        hit = t >= BOOM and who != "leader" and who not in MEN
        st = dict(t=t, seed=ch.seed, talking=lv if lv > 0.05 else False, look_at=look_target(who, t),
                  worry=0.85 if hit else 0.0)
        if hit and BOOM + 0.1 <= t < BOOM + 1.6 and not lv:
            st["scream"] = 0.7
        if who == "daniel" and t < BOOM:
            st["smile"] = 0.7
            st["worry"] = 0.0
        if hit:
            st["brows"] = "worried"
        if st["look_at"] is None:
            del st["look_at"]
        ch.face_pose(f, t, st)
    ch.flush()
sc.frame_set(1)
for ch in CH.values():
    HC.finish(ch, outline=0.004, smile=0.15)
sc.render.engine = "CYCLES"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = -0.35
sc.render.resolution_x, sc.render.resolution_y = 1280, 720


def cam_for(f):
    return CAMS[shot_at((f - 1) / FPS)]


args = sys.argv
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.camera = cam_for(f)
        shot = shot_at((f - 1) / FPS)
        out_ = set(MEN) | {"leader"}
        hide = out_ if shot in ("A", "B", "G", "H") else (set(CH) - out_ if shot in ("E", "F") else set())
        for who, ch in CH.items():
            for o in [ch.rig] + list(ch.rig.children_recursive):
                o.hide_render = who in hide
        sc.render.filepath = os.path.join(HERE, "test", f"b_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    sc.camera = CAMS["A"]
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "s1b.blend"))
