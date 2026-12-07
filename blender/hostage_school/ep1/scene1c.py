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
# 70 s (the user): the timeline of lines1c; the 36 s holds stop where the new blocking (below) takes over
src = src.replace("from lines1b import SHOTS, LINES, END, FPS, fr, shot_at, BOOM",
                  "from lines1c import SHOTS, LINES, END, FPS, fr, shot_at, BOOM")
src = src.replace('hold(who, "kneeling_idle", 24.0, END + 0.2,', 'hold(who, "kneeling_idle", 24.0, T_UP,')
src = src.replace('hold(who, "male_action_pose", 24.0, END + 0.2,', 'hold(who, "male_action_pose", 24.0, T_UP,')
src = src.replace('hold("teacher", "nervously_look_around", 25.3, END + 0.2,', 'hold("teacher", "nervously_look_around", 25.3, T_TE,')
src = src.replace("n = fr(END + 0.2) - fr(14.0)", "n = fr(36.2) - fr(14.0)")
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
ARIAN_PEEK = (23.65, 2.3)
T_UP = 43.0                        # «همه بلند شید!» everyone stands up
T_TE = 45.4                        # the teacher steps in front of us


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
    hold("arian", "kneeling_idle", T_DOWN1, 36.0, (*ARIAN_KNEEL, SIT), 23, loop=True, speed=0.6, blend=10)
    a, b = Vector(ARIAN_KNEEL), Vector(ARIAN_PEEK)       # footsteps: I shuffle forward to peek at the door past Daniel

    def peek(i):
        u = min(1.0, (i / FPS) / 1.4)
        u = u * u * (3 - 2 * u)
        p = a.lerp(b, u)
        return (p.x, p.y, SIT), 23 + (-31 - 23) * u
    mocap.apply(CH["arian"], clip("kneeling_idle"), start=fr(36.0), length=fr(T_UP) - fr(36.0), in_place=True,
                loop=True, speed=0.6, place=peek, blend=6)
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

# ------------------------------------------------------------------ 36-70 s: the door is kicked in (lines1c)
from lines1c import KICK  # noqa: E402
# a doorway into classroom 203: the corridor wall was solid behind the door
for o in [o for o in bpy.data.objects if o.name.startswith("Corridor south wall")]:
    bpy.data.objects.remove(o, do_unlink=True)
DX0, DX1 = 26.55, 27.65
box((DX0 / 2, 8.0, Z1 + 1.5), (DX0, 0.15, 3.0), C_IN, "Corridor south wall")
box(((DX1 + BW) / 2, 8.0, Z1 + 1.5), (BW - DX1, 0.15, 3.0), C_IN, "Corridor south wall")
box(((DX0 + DX1) / 2, 8.0, Z1 + 2.6), (DX1 - DX0, 0.15, 0.8), C_IN, "Corridor south wall")
box(((DX0 + DX1) / 2, 7.92, Z1 + 2.17), (DX1 - DX0 + 0.1, 0.02, 0.08), C_TRIM, "Door frame in")
HINGE = Vector((26.6, 8.06, 0.0))
DOOR = []
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.split(".")[0] in ("Class door", "Door window", "Door handle"):
        c = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
        c = o.matrix_world @ c
        if abs(c.x - 27.1) < 0.6 and abs(c.y - 8.1) < 0.2:
            o.data.transform(Matrix.Translation(o.matrix_world.translation - HINGE))
            o.location = HINGE
            DOOR.append(o)
print("door parts", [o.name for o in DOOR])
for o in DOOR:                                   # rattles (someone tries the handle), then flies open inwards
    o.rotation_mode = "XYZ"
    for t, a in ((0.0, 0), (38.6, 0), (38.75, -1.6), (38.9, 0.4), (39.05, -1.4), (39.2, 0.3), (39.4, 0), (KICK, 0),
                 (KICK + 0.22, -104), (KICK + 0.42, -92), (KICK + 0.6, -97), (END, -97)):
        o.rotation_euler = (0, 0, math.radians(a))
        o.keyframe_insert("rotation_euler", index=2, frame=fr(t))


def go(who, clipname, t0, t1, a, b, z=SIT, speed=1.0):
    a, b = Vector(a), Vector(b)
    head = math.degrees(math.atan2(-(b - a).x, (b - a).y))
    dur = t1 - t0

    def place(i):
        u = min(1.0, (i / FPS) / dur)
        u = u * u * (3 - 2 * u)
        p = a.lerp(b, u)
        return (p.x, p.y, z), head
    mocap.apply(CH[who], clip(clipname), start=fr(t0), length=fr(t1) - fr(t0), in_place=True, loop=True,
                place=place, blend=4, speed=speed)


def heading(a, b):
    return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))


A1_IN, A2_IN = (26.7, 6.6), (27.75, 6.0)
TE_IN = (26.1, 4.9)
A2_PUSH = (26.6, 5.5)
A1_ME = (24.29, 3.2)                        # 1.1 m in front of me
A2_ME = (24.36, 3.07)                       # 1.05 m, facing me
A2_BACK = (25.4, 5.3)
KIDS = (23.5, 3.5)
ME_H = heading(ARIAN_PEEK, A1_IN)           # I stand facing the door side
hold("arian", "breathing_idle", T_UP, END + 0.2, (*ARIAN_PEEK, SIT), ME_H, loop=True, blend=14)
for k, who in enumerate(("daniel", "sara")):
    (x, y), _ = AISLE[who]
    if who == "daniel":                              # he turns to me to whisper (face visible), then cowers again
        hold(who, "terrified", T_UP, 51.8, (x, y, SIT), heading((x, y), A1_IN), src_from=1.0, loop=True, blend=12)
        hold(who, "breathing_idle", 51.8, 54.6, (x, y, SIT), heading((x, y), ARIAN_PEEK), loop=True, blend=8)
        hold(who, "terrified", 54.6, END + 0.2, (x, y, SIT), heading((x, y), A1_IN), src_from=4.0, loop=True, blend=8)
        continue
    hold(who, "terrified", T_UP, END + 0.2, (x, y, SIT), heading((x, y), A1_IN), src_from=1.0 + k, loop=True, blend=12)
for k, who in enumerate(("s1", "s2", "s3", "s4", "s5")):
    x, y = SEATS[who]
    hold(who, "terrified", T_UP, END + 0.2, (x, y + 0.45, SIT), heading((x, y), A1_IN) + 15 * (k % 2),
         src_from=2.0 + 0.7 * k, loop=True, blend=12)
go("teacher", "walking", T_TE, T_TE + 1.0, (27.0, 3.4), TE_IN)
hold("teacher", "hands_forward_gesture", T_TE + 1.0, 49.9, (*TE_IN, SIT), heading(TE_IN, A1_IN), blend=6)
hold("teacher", "falling_down", 49.9, 52.2, (*TE_IN, SIT + 0.1), heading(TE_IN, A2_PUSH), blend=3)
hold("teacher", "falling_down", 52.2, END + 0.2, (*TE_IN, SIT + 0.1), heading(TE_IN, A2_PUSH), src_from=2.2,
     speed=0.002)                                   # he stays down where he fell (propped on an elbow)
# the big one (a1) and the thin one (a2) come in through the door
hold("a1", "breathing_idle", 36.2, KICK + 0.05, AWAY, NORTH, loop=True)
go("a1", "pistol_walk", KICK + 0.05, 42.5, (27.1, 9.4), A1_IN)
hold("a1", "pointing", 42.5, 45.0, (*A1_IN, SIT), heading(A1_IN, KIDS) - 70, blend=5)
hold("a1", "breathing_idle", 45.0, 58.5, (*A1_IN, SIT), heading(A1_IN, KIDS), loop=True, blend=6)
hold("a1", "talking_phone_pacing", 58.5, 62.2, (*A1_IN, SIT), heading(A1_IN, KIDS), in_place=True, src_from=2.0, blend=6)
go("a1", "walking", 62.2, 65.6, A1_IN, A1_ME, speed=0.8)
hold("a1", "breathing_idle", 65.6, END + 0.2, (*A1_ME, SIT), heading(A1_ME, ARIAN_PEEK), loop=True, blend=8)
hold("a2", "breathing_idle", 36.2, KICK + 0.4, AWAY, NORTH, loop=True)
go("a2", "pistol_walk", KICK + 0.4, 43.2, (27.1, 9.7), A2_IN)
hold("a2", "breathing_idle", 43.2, 48.6, (*A2_IN, SIT), heading(A2_IN, KIDS), loop=True, blend=6)
go("a2", "walking", 48.6, 49.4, A2_IN, A2_PUSH)
hold("a2", "hands_forward_gesture", 49.4, 51.0, (*A2_PUSH, SIT), heading(A2_PUSH, TE_IN), speed=1.4, blend=3)
hold("a2", "breathing_idle", 51.0, 54.9, (*A2_PUSH, SIT), heading(A2_PUSH, KIDS), loop=True, blend=6)
go("a2", "walking", 54.9, 56.3, A2_PUSH, A2_ME, speed=1.3)
hold("a2", "hands_forward_gesture", 56.3, 58.5, (*A2_ME, SIT), heading(A2_ME, ARIAN_PEEK), blend=4)
go("a2", "walking", 58.5, 60.3, A2_ME, A2_BACK)
hold("a2", "breathing_idle", 60.3, END + 0.2, (*A2_BACK, SIT), heading(A2_BACK, ARIAN_PEEK), loop=True, blend=6)
for ch in CH.values():
    for fc in fcurves(ch.rig):
        if fc.data_path in ("location", "rotation_euler"):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"

DANIEL_SEAT = Vector((22.8, 4.0, Z + 1.2))
TEACH = Vector((TX, 3.6, Z + 1.6))
TE2 = Vector((27.0, 3.4, Z + 1.65))
DA_K, SA_K = Vector((23.0, 3.45, Z + 1.0)), Vector((22.35, 2.95, Z + 1.0))
car_mid = CARS[1]
DOOR_C = Vector((27.1, 8.0, Z + 1.35))


def head_of(who):
    rig = CH[who].rig

    def f_(f):
        return (rig.matrix_world @ rig.pose.bones["head"].matrix).translation + Vector((0, 0, 0.1))
    return f_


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
    (36.4, DOOR_C, 1.1),                             # footsteps in the corridor... the handle
    (KICK + 0.3, head_of("a1"), 0.3),                # the door flies open: the big one
    (43.6, head_of("daniel"), 0.45),                 # Daniel stands up beside me
    (44.6, head_of("a1"), 0.4),
    (45.6, head_of("teacher"), 0.5),                 # the teacher steps in front of us
    (49.3, head_of("a2"), 0.25),                     # the thin one shoves him
    (50.0, head_of("teacher"), 0.3),                 # he falls
    (52.0, head_of("daniel"), 0.4),                  # Daniel whispers
    (54.9, head_of("a2"), 0.2),                      # «ساکت!» right in my face
    (58.6, head_of("a1"), 0.6),                      # the radio... he walks up to me
]
ZOOM = [(0.0, 17.0), (17.6, 17.0), (20.6, 42.0), (21.45, 42.0), (21.8, 17.0), (64.0, 17.0), (67.2, 22.0)]   # push in on the leader, on a1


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
NOVOICE = []                                   # lines the user has not recorded yet: generic mouth moves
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


WIN_OUT = Vector((24.0, -6.0, 1.0))


def look_target(who, f, t):
    me = EYE[f]
    if t >= 36.0:
        return look_late(who, f, t, me)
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


def look_late(who, f, t, me):
    a1, a2, te = head_of("a1")(f), head_of("a2")(f), head_of("teacher")(f)
    if who == "a1":
        return me if t >= 60.6 else Vector((23.5, 3.2, Z + 1.3))
    if who == "a2":
        if 49.0 <= t < 51.0:
            return te
        return me if 54.8 <= t < 58.6 else Vector((23.5, 3.2, Z + 1.3))
    if who in MEN or who == "leader":
        return None
    if t < KICK:
        return DOOR_C
    if who == "teacher":
        return a1 if t < 49.4 else a2
    if who == "daniel" and 52.0 <= t < 54.7:
        return me
    if 54.8 <= t < 58.6 or 49.2 <= t < 51.0:
        return a2
    return a1


for who, ch in CH.items():
    if who == "arian":
        continue
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        lv = level(who, t) if who in ("daniel", "sara", "teacher", "a1", "a2") else 0.0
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
        if who in ("a1", "a2") and t >= 36.0:
            st["brows"] = "angry"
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
    if t >= 36.0:                              # the two men in the class
        return OUTSIDE - {"a1", "a2"}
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
