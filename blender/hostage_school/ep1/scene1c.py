"""«مدرسه‌ی گروگان‌ها» قسمت ۱ — صحنه ۱ نسخه‌ی ۳: POV through Arian's eyes (the user: «باید pov باشه»).
Same set, blast, cars and men as scene1b.py; Arian's head is hidden and the camera sits there. Arian sits beside
Daniel, the gate blows at 3 s, he walks to the window and watches the cars race in and the men get out; the leader
looks up straight at us (lens pushes in); the teacher shouts, Arian goes down into the aisle and kneels facing
Daniel and Sara, who look at us. Fisheye is added in post.
    ../../cast/bpy.sh scene1c.py --still 40,100,...   -> test/c_XXXX.png
    ../../cast/bpy.sh scene1c.py --save               -> s1c.blend (render1c.py renders it)
"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "scene1b.py")).read()
src = src.split("# ------------------------------------------------------------------ cameras")[0]
src = src.replace('HERE = os.path.dirname(os.path.abspath(__file__))', f'HERE = {HERE!r}', 1)
# Daniel and Sara kneel facing Arian (who kneels in the aisle at (23.0, 2.45))
src = src.replace('AISLE = {"arian": ((23.0, 2.45), EAST + 25), "daniel": ((23.0, 3.45), EAST - 25), "sara": ((22.35, 2.95), EAST)}',
                  'AISLE = {"daniel": ((23.0, 3.45), 180), "sara": ((22.35, 2.95), -128)}')
# at the window: Arian in the middle of it, Daniel beside him half turned to him
src = src.replace('WINDOW = {"arian": (23.2, 0.55), "daniel": (24.4, 0.6)}', 'WINDOW = {"arian": (23.4, 0.5), "daniel": (24.5, 0.6)}')
src = src.replace("6.0, 14.0, (wx, wy, SIT), SOUTH,", "6.0, 14.0, (wx, wy, SIT), 150,")
# the leader stands between the middle and the right car (from the window the middle car hid him)
src = src.replace("LEADER = Vector((24.0, -11.0, 0.0))", "LEADER = Vector((26.3, -10.0, 0.0))")
# Arian: his own blocking (POV body), handled before the generic seat code
src = src.replace("for k, (who, (x, y)) in enumerate(SEATS.items()):\n",
                  "for k, (who, (x, y)) in enumerate(SEATS.items()):\n"
                  "    if who == 'arian':\n"
                  "        arian_blocking(x, y)\n"
                  "        continue\n", 1)
PRE = '''
ARIAN_WIN = (23.4, 0.5)
ARIAN_KNEEL = (23.0, 2.45)
T_WIN0, T_WIN1 = 5.0, 6.2          # seat -> window
T_DOWN0, T_DOWN1 = 21.6, 23.0      # window -> aisle, then kneel


def walk(who, t0, t1, a, b, z):
    a, b = Vector(a), Vector(b)
    head = math.degrees(math.atan2(-(b - a).x, (b - a).y))
    dur = t1 - t0

    def place(i):
        u = min(1.0, (i / FPS) / dur)
        u = u * u * (3 - 2 * u)
        p = a.lerp(b, u)
        return (p.x, p.y, z), head
    mocap.apply(CH[who], clip("walking"), start=fr(t0), length=fr(t1) - fr(t0), in_place=True, loop=True,
                place=place, blend=4)


def arian_blocking(x, y):
    hold("arian", "sitting_idle", 0.0, UP, (x, y, SIT), EAST, loop=True, speed=0.7)
    hold("arian", "sit_to_stand", UP, STAND_END, (x, y, SIT), EAST, speed=1.6, blend=3)
    hold("arian", "terrified", STAND_END, T_WIN0, (x, y, SIT), EAST, src_from=3.0, blend=5)
    walk("arian", T_WIN0, T_WIN1, (x, y), ARIAN_WIN, SIT)
    hold("arian", "breathing_idle", T_WIN1, T_DOWN0, (*ARIAN_WIN, SIT), SOUTH, loop=True, blend=5)
    walk("arian", T_DOWN0, T_DOWN1, ARIAN_WIN, ARIAN_KNEEL, SIT)
    hold("arian", "kneeling_idle", T_DOWN1, END + 0.2, (*ARIAN_KNEEL, SIT), 23, loop=True, speed=0.6, blend=10)
'''
src = src.replace("for k, (who, (x, y)) in enumerate(SEATS.items()):\n", PRE + "\n\nfor k, (who, (x, y)) in enumerate(SEATS.items()):\n", 1)
exec(compile(src, "scene1b_set", "exec"))
import bpy  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

Z = Z1
# POV from the first-floor window: the entrance canopy below and the middle mullion of this window block the yard
for o in list(bpy.data.objects):
    if o.name.startswith("Canopy") or (o.name.startswith("Mullion") and abs(o.location.x - 23.8) < 0.05
                                       and o.location.z > Z1):
        bpy.data.objects.remove(o, do_unlink=True)
ar = CH["arian"]
arig = ar.rig
hb = arig.pose.bones["head"]                 # my head is hidden: the camera sits there
hb.scale = (0.001, 0.001, 0.001)
hb.keyframe_insert("scale", frame=1)
nb = arig.pose.bones["neck_01"]
nb.scale = (0.2, 0.2, 0.2)
nb.keyframe_insert("scale", frame=1)

DANIEL_SEAT = Vector((22.8, 4.0, Z + 1.2))
TEACH = Vector((TX, 3.6, Z + 1.6))
TE2 = Vector((27.0, 3.4, Z + 1.65))
DA_K, SA_K = Vector((23.0, 3.45, Z + 1.0)), Vector((22.35, 2.95, Z + 1.0))
car_mid = CARS[1]


def car_target(f):
    return car_mid.matrix_world.translation + Vector((0, 0, 0.9))


# (t, where I look (vector or function of frame), seconds to turn there)
LOOK = [
    (0.0, DANIEL_SEAT, 0.0),                         # Daniel whispers beside me
    (2.2, TEACH, 0.5),                               # the teacher at the board
    (2.75, DANIEL_SEAT, 0.3),
    (3.05, Vector((23.0, 0.0, Z + 1.4)), 0.22),      # BOOM: the windows flash
    (4.0, Vector((27.5, 5.0, Z + 1.1)), 0.5),        # the class screams
    (4.9, Vector((23.3, -3.0, Z + 0.6)), 0.6),       # to the window
    (6.2, Vector((24.0, -13.0, 1.2)), 0.6),          # the burning gate
    (8.0, car_target, 0.6),                          # the cars race in
    (11.4, Vector((24.5, 0.6, Z + 1.5)), 0.35),      # Daniel beside me at the window
    (13.3, car_target, 0.45),
    (14.4, Vector((24.0, -2.5, 1.1)), 0.9),          # the men walk to the entrance
    (16.6, Vector((26.3, -10.0, 1.65)), 0.9),        # the leader... looks up at me
    (21.6, TE2, 0.35),                               # the teacher shouts
    (25.2, DA_K, 0.6),                               # Daniel under the desk
    (29.8, SA_K, 0.5),                               # Sara
    (32.6, DA_K.lerp(SA_K, 0.35), 0.6),              # I talk
]
ZOOM = [(0.0, 17.0), (17.6, 17.0), (20.6, 42.0), (21.45, 42.0), (21.8, 17.0)]   # push in on the leader


def lens_at(t):
    for (a, la), (b, lb) in zip(ZOOM, ZOOM[1:]):
        if a <= t <= b:
            return la + (lb - la) * seg(t, a, b)
    return ZOOM[-1][1]


def shake(t):
    u = t - BOOM
    if u < 0 or u > 2.0:
        return 0.0, 0.0
    a = 0.045 * math.exp(-u / 0.5)
    return a * math.sin(53 * t), a * 0.7 * math.sin(41 * t + 1.3)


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
    hw = (arig.matrix_world @ hb.matrix).translation          # head base (bone head stays where it is)
    k = max(i for i, l in enumerate(LOOK) if l[0] <= t)

    def target(i):
        v = LOOK[i][1]
        return v(f) if callable(v) else v
    d1 = target(k) - hw
    fwd = Vector((d1.x, d1.y, 0)).normalized()
    eye = hw + Vector((0, 0, 0.1)) + fwd * 0.1
    eye_s = eye if eye_s is None else eye_s.lerp(eye, 0.4)
    d1 = (target(k) - eye_s).normalized()
    if k > 0:
        d0 = (target(k - 1) - eye_s).normalized()
        d = d0.lerp(d1, seg(t, LOOK[k][0], LOOK[k][0] + LOOK[k][2])).normalized()
    else:
        d = d1
    d_prev = d if d_prev is None else d_prev.lerp(d, 0.5).normalized()
    dz = max(d_prev.z, -0.72)                # never steeper than ~46 degrees down (the shrunk neck would show)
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

# ------------------------------------------------------------------ faces (everyone who looks at Arian looks into the lens)
LS = lipsync.Voices(fps=FPS)
for a, b, who, text, fn in LINES:
    LS.add(who, os.path.join(HERE, "voices", fn + ".mp3"), a)
WIN_OUT = Vector((24.0, -6.0, 1.0))


def look_target(who, f, t):
    me = EYE[f]
    if who == "leader":
        return me
    if who in MEN:
        return None
    if who == "daniel":
        if t < BOOM or 11.4 <= t < 13.6 or t >= 26.0:
            return me
        if t < 14.0:
            return WIN_OUT
        return TE2 if t >= 22.0 else Vector((24.0, -2.0, Z + 1.2))
    if who == "sara":
        if t >= 26.0:
            return me
        if t < BOOM:
            return Vector((BOARD_X, 3.6, Z + 1.6))
        return TE2 if t >= 22.0 else Vector((24.0, -3.0, Z + 1.0))
    if who == "teacher":
        if t < BOOM:
            return Vector((BOARD_X + 0.5, 3.6, Z + 1.6))
        return me if 22.0 <= t < 25.6 else Vector((24.0, -2.0, Z + 1.2))
    if t < BOOM:
        return Vector((BOARD_X, 3.6, Z + 1.6))
    return Vector((24.0, -3.0, Z + 1.0)) if t < 22.0 else TE2


for who, ch in CH.items():
    if who == "arian":
        continue
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        lv = LS.level(who, t) if who in ("daniel", "sara", "teacher") else 0.0
        hit = t >= BOOM and who != "leader" and who not in MEN
        st = dict(t=t, seed=ch.seed, talking=lv if lv > 0.05 else False, look_at=look_target(who, f, t),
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

OUTSIDE = set(MEN) | {"leader"}
CLASS = {"daniel", "sara", "teacher", "s1", "s2", "s3", "s4", "s5"}


def hidden(t):
    """Who is never in view at time t (saves memory: 16 people at once kill Cycles)."""
    if T_WIN1 <= t < T_DOWN0:                  # at the window, looking out
        return CLASS - ({"daniel"} if t < 14.0 else set())
    return OUTSIDE


args = sys.argv
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        hide = hidden((f - 1) / FPS)
        for who, ch in CH.items():
            for o in [ch.rig] + list(ch.rig.children_recursive):
                o.hide_render = who in hide
        sc.render.filepath = os.path.join(HERE, "test", f"c_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "s1c.blend"))
