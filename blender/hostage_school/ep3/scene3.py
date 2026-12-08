"""«مدرسه‌ی گروگان‌ها» قسمت ۳ «پدر» — 70 s POV through Arian (lines3.py). Same set as ep2 (the kicked-in door open),
seconds after ep2: the lights are out, the men ran down. Arian sneaks to the open window; in the yard his father (no
mask, a gun lowered) faces the leader, a1 and a2. He sees Arian: «از پنجره دور شو!»; the men look up; the teacher
pulls Arian down and gives him a flash drive; a torch beam comes through the door.
    ../../cast/bpy.sh scene3.py --still 40,100,...   -> test/s_XXXX.png
    ../../cast/bpy.sh scene3.py --save               -> s3.blend (render3.py renders it)
"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
EP2 = os.path.join(os.path.dirname(HERE), "ep2")
sys.path.insert(0, HERE)
src = open(os.path.join(EP2, "scene2.py")).read()
src = src.split("# the lights die after the shot downstairs")[0]          # the set + the set changes since ep1
src = src.replace("lines2", "lines3").replace("from lines3 import SHOT_DOWN, RING", "from lines3 import STEPS")
exec(compile(src, "scene2_set", "exec"))
HERE = os.path.dirname(os.path.abspath(__file__))
import bpy  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

# ------------------------------------------------------------------ the power is out; the SUVs stand at the sides
for o in [o for o in bpy.data.objects if o.type == "LIGHT" and (o.name.startswith("Class light")
                                                                  or o.name.startswith("Corridor light"))]:
    o.data.animation_data_clear()
    o.data.energy = 0.0
if cl_m.node_tree.animation_data:
    cl_m.node_tree.animation_data_clear()
st_in.default_value = 0.0
for o in list(bpy.data.objects):                          # the blast of ep1 is long over
    if o.name.split(".")[0] in ("Fireball", "Smoke"):
        bpy.data.objects.remove(o, do_unlink=True)
    elif o.name.startswith("Blast light"):
        o.data.animation_data_clear()
        o.data.energy = 0.0
for car, (x, y, rz) in zip(CARS, ((15.5, -5.2, 0.35), (31.5, -5.6, 2.7), (33.5, -10.0, 2.95))):
    car.animation_data_clear()
    car.location = (x, y, 0.0)
    car.rotation_euler = (0, 0, rz)

# ------------------------------------------------------------------ the cast
CH = {}
for k in ("arian", "daniel", "sara", "teacher", "s1", "s2", "s3", "s4", "s5", "leader", "a1", "a2", "father"):
    CH[k] = HC.spawn(k)
CLIP = {}


def clip(n):
    if n not in CLIP:
        CLIP[n] = mocap.load(os.path.join(MOC, n + ".fbx"))
    return CLIP[n]


def hold(who, name, t0, t1, pos, facing, **kw):
    mocap.apply(CH[who], clip(name), start=fr(t0), length=fr(t1) - fr(t0), offset=pos, facing=facing, **kw)


def heading(a, b):
    return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))


def move(who, clipname, t0, t1, a, b, z, f0=None, f1=None, speed=1.0, blend=4):
    """Walk / slide from a to b; facing = the direction of travel, or turning from f0 to f1 (degrees)."""
    a, b = Vector(a), Vector(b)
    hd = math.degrees(math.atan2(-(b - a).x, (b - a).y)) if (b - a).length > 1e-4 else 0.0
    dur = t1 - t0
    if f0 is not None:
        f1 = f0 + ((f1 - f0 + 180) % 360 - 180)

    def place(i):
        u = min(1.0, (i / FPS) / dur)
        u = u * u * (3 - 2 * u)
        p = a.lerp(b, u)
        return (p.x, p.y, z), (hd if f0 is None else f0 + (f1 - f0) * u)
    mocap.apply(CH[who], clip(clipname), start=fr(t0), length=fr(t1) - fr(t0), in_place=True, loop=True,
                place=place, blend=blend, speed=speed)


ME = (23.65, 2.3)                     # where ep2 ended
P1 = (24.25, 1.55)                    # round my desk
WIN = (24.2, 0.62)                    # kneeling at the open window
BACK = (24.12, 0.98)                  # pulled down, turned to the teacher
TE3 = (25.3, 2.95)                    # the teacher (ep2: by the leader)
TK = (25.3, 0.85)                     # the teacher kneeling by me at the wall
DA, SA = (23.0, 3.45), (22.5, 2.5)          # Sara clear of Daniel's legs (as the ep2 patch)
FA = (24.0, -10.6)                    # my father in the yard
LD = (22.9, -6.9)                     # the leader, his back to the school
A1Y, A2Y = (20.9, -8.7), (26.5, -8.5)
SOUTH = 180.0
WINV = Vector((24.2, 0.0, Z1 + 1.45))
DOOR_C = Vector((27.1, 8.0, Z1 + 1.35))
F_WIN = heading(FA, WIN)

# me: stand frozen, sneak to the window, kneel there; pulled down at 44 s
hold("arian", "breathing_idle", 0.0, 7.0, (*ME, SIT), heading(ME, DOOR_C), loop=True)
move("arian", "sneak_walk", 7.0, 10.2, ME, P1, SIT, blend=8)
move("arian", "sneak_walk", 10.2, 13.4, P1, WIN, SIT, blend=0)
hold("arian", "kneeling_idle", 13.4, 44.0, (*WIN, SIT), SOUTH, loop=True, blend=10)
move("arian", "kneeling_idle", 44.0, 45.3, WIN, BACK, SIT, f0=SOUTH, f1=heading(BACK, TK), blend=0)
hold("arian", "kneeling_idle", 45.3, END + 0.2, (*BACK, SIT), heading(BACK, TK), loop=True, blend=0)
# Daniel on the floor where he fell; Sara and the class cowering
hold("daniel", "falling_down", 0.0, END + 0.2, (*DA, SIT + 0.1), heading(DA, (24.29, 3.2)), src_from=2.2, speed=0.002)
hold("sara", "terrified", 0.0, END + 0.2, (*SA, SIT), heading(SA, ME), src_from=6.0, loop=True)
for k, who in enumerate(("s1", "s2", "s3", "s4", "s5")):
    x, y = SEATS[who]
    hold(who, "terrified", 0.0, END + 0.2, (x, y + 0.45, SIT), heading((x, y), DOOR_C) + 15 * (k % 2),
         src_from=2.0 + 0.7 * k + 6.0, loop=True)
# the teacher: listens at the door side, then sneaks to me and pulls me down; gives me the flash drive
hold("teacher", "nervously_look_around", 0.0, 40.4, (*TE3, SIT), heading(TE3, DOOR_C), loop=True)
move("teacher", "sneak_walk", 40.4, 42.4, TE3, (24.8, 1.6), SIT, blend=8)
move("teacher", "sneak_walk", 42.4, 43.7, (24.8, 1.6), TK, SIT, blend=0)
hold("teacher", "kneeling_idle", 43.7, END + 0.2, (*TK, SIT), heading(TK, BACK), loop=True, blend=8)
# the yard: the leader and his two men around my father
hold("leader", "breathing_idle", 0.0, 38.4, (*LD, 0.0), heading(LD, FA), loop=True)
move("leader", "breathing_idle", 38.4, 40.2, LD, LD, 0.0, f0=heading(LD, FA), f1=heading(LD, WIN), blend=0)
hold("leader", "breathing_idle", 40.2, END + 0.2, (*LD, 0.0), heading(LD, WIN), loop=True, blend=0)
for who, pos, t_turn in (("a1", A1Y, 36.2), ("a2", A2Y, 37.0)):
    hold(who, "pistol_walk", 0.0, t_turn, (*pos, 0.0), heading(pos, FA), src_from=0.2, speed=0.002)
    move(who, "breathing_idle", t_turn, t_turn + 1.0, pos, pos, 0.0, f0=heading(pos, FA), f1=heading(pos, WIN), blend=8)
    hold(who, "breathing_idle", t_turn + 1.0, END + 0.2, (*pos, 0.0), heading(pos, WIN), loop=True, blend=0)
hold("father", "breathing_idle", 0.0, 25.0, (*FA, 0.0), heading(FA, LD), loop=True)
hold("father", "hands_forward_gesture", 25.0, 28.1, (*FA, 0.0), heading(FA, LD), blend=6)
hold("father", "breathing_idle", 28.1, 33.2, (*FA, 0.0), heading(FA, LD), loop=True, blend=6)
hold("father", "dismissing_gesture", 33.2, 35.4, (*FA, 0.0), F_WIN, blend=5)
hold("father", "breathing_idle", 35.4, END + 0.2, (*FA, 0.0), F_WIN, loop=True, blend=6)
for ch in CH.values():
    for fc in fcurves(ch.rig):
        if fc.data_path in ("location", "rotation_euler"):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"

# ------------------------------------------------------------------ props: my father's pistol, the flash drive
hand_r, hand_l = "hand_r", "hand_l"


def show(o, keys):
    for t, v in keys:
        s = 1.0 if v else 0.001
        o.scale = (s, s, s)
        o.keyframe_insert("scale", frame=max(1, fr(t)))
    interp(o, "CONSTANT")


def to_bone(o, who, bone, loc, rot):
    o.parent = CH[who].rig
    o.parent_type = "BONE"
    o.parent_bone = bone
    o.location = loc
    o.rotation_euler = rot


gun_m = M("gun", (0.05, 0.05, 0.06), 0.04)
gun = bpy.data.objects.new("Father gun", None)
sc.collection.objects.link(gun)
for o in (box((0, 0.07, 0), (0.03, 0.17, 0.035), gun_m, "Gun slide"), box((0, 0.0, -0.05), (0.028, 0.04, 0.09), gun_m, "Gun grip")):
    o.parent = gun
to_bone(gun, "father", hand_l, (0.0, 0.08, 0.02), (0, 0, 0))
flash_red = emit("Flash drive", (0.95, 0.12, 0.1), 1.6)
flash_metal = M("flash metal", (0.75, 0.76, 0.78), 0.3)


def flash(name):
    root = bpy.data.objects.new(name, None)
    sc.collection.objects.link(root)
    for o in (box((0, 0, 0), (0.026, 0.06, 0.012), flash_red, name + " body"),
              box((0, 0.04, 0), (0.018, 0.022, 0.007), flash_metal, name + " plug")):
        o.parent = root
    return root


flash_t = flash("Flash teacher")
to_bone(flash_t, "teacher", hand_r, (0.0, 0.09, 0.03), (math.radians(90), 0, 0))
show(flash_t, [(0, False), (51.2, True), (54.2, False)])
flash_me = flash("Flash me")
to_bone(flash_me, "arian", hand_r, (0.0, 0.09, 0.03), (math.radians(90), 0, 0))
show(flash_me, [(0, False), (54.2, True)])
# the hand-over: the teacher holds the flash drive out, I take it (arms aimed on top of the mocap)
from reach import reach  # noqa: E402
_te, _ar = CH["teacher"].rig, CH["arian"].rig


def _mid(f):
    a = (_ar.matrix_world @ _ar.pose.bones["spine_03"].matrix).translation
    b = (_te.matrix_world @ _te.pose.bones["spine_03"].matrix).translation
    return a.lerp(b, 0.48) + Vector((0, 0, 0.26))


def _w(t0, t1, t2, t3):
    return lambda f: seg((f - 1) / FPS, t0, t1) * (1 - seg((f - 1) / FPS, t2, t3))


reach(_te, "r", fr(51.2), fr(55.2), _mid, _w(51.2, 51.9, 54.4, 55.1))
reach(_ar, "r", fr(53.4), fr(58.4), _mid, _w(53.4, 54.1, 57.3, 58.2))
# the torch of the men coming up: a beam through the doorway at the end
torch = bpy.data.objects.new("Torch", bpy.data.lights.new("Torch", "SPOT"))
sc.collection.objects.link(torch)
torch.data.spot_size = math.radians(28)
torch.data.spot_blend = 0.4
torch.data.color = (1.0, 0.96, 0.85)
torch.data.shadow_soft_size = 0.03
for f in range(fr(64.0), N + 1):
    t = (f - 1) / FPS
    u = seg(t, 64.6, 67.4)
    torch.location = (27.1 + 0.1 * math.sin(3.1 * t), 10.4 - 1.6 * u, Z1 + 1.35 + 0.04 * math.sin(5.3 * t))
    tgt = Vector((27.6 - 3.4 * u + 0.35 * math.sin(2.3 * t), 6.0 - 4.6 * u, Z1 + 1.2 + 0.2 * math.sin(3.7 * t)))
    torch.rotation_euler = (tgt - Vector(torch.location)).to_track_quat("-Z", "Y").to_euler()
    torch.data.energy = 5200 * seg(t, 64.2, 64.9)
    torch.keyframe_insert("location", frame=f)
    torch.keyframe_insert("rotation_euler", frame=f)
    torch.data.keyframe_insert("energy", frame=f)
torch.data.energy = 0.0
torch.data.keyframe_insert("energy", frame=1)

# ------------------------------------------------------------------ hide my head: the camera sits there
ar = CH["arian"]
arig = ar.rig
hb = arig.pose.bones["head"]
hb.scale = (0.001, 0.001, 0.001)
hb.keyframe_insert("scale", frame=1)
nb = arig.pose.bones["neck_01"]
nb.scale = (0.2, 0.2, 0.2)
nb.keyframe_insert("scale", frame=1)


def head_of(who):
    rig = CH[who].rig

    def f_(f):
        return (rig.matrix_world @ rig.pose.bones["head"].matrix).translation + Vector((0, 0, 0.1))
    return f_


def obj_at(o):
    return lambda f: o.matrix_world.translation.copy()


YARD = Vector((24.0, -8.6, 1.0))
LOOK = [
    (0.0, DOOR_C, 0.0),                              # they ran out of that door
    (1.7, head_of("daniel"), 0.6),                   # Daniel: «آخ... پام...»
    (5.4, WINV, 0.8),                                # voices outside... the window
    (13.6, YARD, 1.2),                               # over the sill: the yard
    (18.5, head_of("father"), 0.9),                  # a man without a mask
    (22.3, head_of("leader"), 0.5),                  # «دیر اومدی.»
    (24.7, head_of("father"), 0.5),                  # «پسرم رو ول کنید...» — that voice
    (36.4, head_of("a1"), 0.4),                      # they look up at me
    (37.7, head_of("father"), 0.4),
    (39.3, head_of("leader"), 0.6),                  # the leader turns round, slowly
    (43.9, head_of("teacher"), 0.35),                # pulled down
    (51.6, obj_at(flash_t), 0.5),                    # the flash drive
    (54.3, obj_at(flash_me), 0.3),                   # ...in my hand
    (57.0, head_of("teacher"), 0.4),
    (59.9, DOOR_C, 0.4),                             # footsteps on the stairs
    (60.9, head_of("sara"), 0.35),                   # «دارن میان بالا!»
    (63.2, DOOR_C, 0.45),                            # the torch
]
ZOOM = [(0.0, 17.0), (14.0, 17.0), (20.0, 38.0), (30.0, 44.0), (40.5, 54.0), (43.7, 54.0), (44.3, 17.0), (END, 17.0)]


def lens_at(t):
    for (a, la), (b, lb) in zip(ZOOM, ZOOM[1:]):
        if a <= t <= b:
            return la + (lb - la) * seg(t, a, b)
    return ZOOM[-1][1]


def shake(t):
    for t0, amp in ((44.0, 0.03),):
        u = t - t0
        if 0 <= u <= 1.5:
            a = amp * math.exp(-u / 0.4)
            return a * math.sin(53 * t), a * 0.7 * math.sin(41 * t + 1.3)
    return 0.0, 0.0


cam = bpy.data.objects.new("Cam POV", bpy.data.cameras.new("Cam POV"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_start = 0.03
cam.data.sensor_width = 36
cam.rotation_mode = "QUATERNION"
_rnd = random.Random(7)
eye_s = d_prev = None
EYE = {}
for f in range(1, N + 1):
    t = (f - 1) / FPS
    sc.frame_set(f)
    hw = (arig.matrix_world @ hb.matrix).translation
    k = max(i for i, l in enumerate(LOOK) if l[0] <= t)

    def target(i):
        v = LOOK[i][1]
        return v(f) if callable(v) else v
    d1 = target(k) - hw
    fwd = Vector((d1.x, d1.y, 0)).normalized()
    eye = hw + Vector((0, 0, 0.1)) + fwd * 0.1
    if 13.4 <= t < 44.0:                              # at the window: lean out over the sill a little
        eye = Vector((eye.x, min(eye.y, 0.36), max(eye.z, Z1 + 1.22)))
    eye_s = eye if eye_s is None else eye_s.lerp(eye, 0.4)
    d1 = (target(k) - eye_s).normalized()
    if k > 0:
        d0 = (target(k - 1) - eye_s).normalized()
        d = d0.lerp(d1, seg(t, LOOK[k][0], LOOK[k][0] + LOOK[k][2])).normalized()
    else:
        d = d1
    d_prev = d if d_prev is None else d_prev.lerp(d, 0.5).normalized()
    dz = max(d_prev.z, -0.72)
    hz = Vector((d_prev.x, d_prev.y, 0)).normalized() * math.sqrt(1 - dz * dz)
    q = Vector((hz.x, hz.y, dz)).to_track_quat("-Z", "Y")
    sx, sy = shake(t)
    q.rotate(Matrix.Rotation(sx + 0.003 * _rnd.uniform(-1, 1), 4, "X"))
    q.rotate(Matrix.Rotation(sy, 4, "Z"))
    cam.location = eye_s
    cam.rotation_quaternion = q
    cam.data.lens = lens_at(t)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
    EYE[f] = eye_s.copy()
for fc in list(fcurves(cam)) + list(fcurves(cam.data)):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"

# ------------------------------------------------------------------ faces (lips follow the real voices)
LS = lipsync.Voices(fps=FPS)
NOVOICE = []
for a, b, who, text, fn in LINES:
    vp = os.path.join(HERE, "voices", fn + ".mp3")
    if os.path.exists(vp):
        LS.add(who, vp, a)
    else:
        NOVOICE.append((a, b, who))


def level(who, t):
    for a, b, w in NOVOICE:
        if w == who and a <= t <= b:
            return 0.35 + 0.45 * abs(math.sin(t * 8.3)) * abs(math.sin(t * 3.1 + 0.7))
    return LS.level(who, t)


def look_target(who, f, t):
    me = EYE[f]
    if who == "father":
        return me if t >= 33.0 else head_of("leader")(f)
    if who == "leader":
        return me if t >= 39.0 else head_of("father")(f)
    if who == "a1":
        return me if t >= 36.3 else head_of("father")(f)
    if who == "a2":
        return me if t >= 37.1 else head_of("father")(f)
    if who == "daniel":
        return me
    if t >= STEPS and not (who == "sara" and 60.3 <= t < 63.4) and who != "teacher":
        return DOOR_C
    if who == "teacher":
        if t >= 62.0:
            return DOOR_C
        return me if t >= 12.0 else DOOR_C
    return me if t >= 8.0 else DOOR_C


for who, ch in CH.items():
    if who == "arian":
        continue
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        lv = level(who, t)
        masked = who in ("leader", "a1", "a2")
        st = dict(t=t, seed=ch.seed, talking=lv if lv > 0.05 else False, look_at=look_target(who, f, t),
                  worry=0.0 if masked else (0.3 if who == "father" else 0.85))
        st["brows"] = "angry" if masked or who == "father" else "worried"
        ch.face_pose(f, t, st)
    ch.flush()
sc.frame_set(1)
for who, ch in CH.items():
    HC.finish(ch, outline=0.0016 if who == "arian" else 0.004, smile=0 if who == "arian" else 0.15,
              keep_head=(who == "arian"))
sc.render.engine = "CYCLES"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = -0.35
sc.render.resolution_x, sc.render.resolution_y = 1280, 720

args = sys.argv
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "s3.blend"))
