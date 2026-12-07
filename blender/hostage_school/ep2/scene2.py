"""«مدرسه‌ی گروگان‌ها» قسمت ۲ «تماس» — 70 s POV through Arian (lines2.py). Same set as ep1 (scene1b set: the gate
burnt long ago, the SUVs parked, the classroom door kicked open), everyone where ep1 ended. Arian's head is hidden and
the camera sits there (as ep1/scene1c.py); fisheye in post.
    ../../cast/bpy.sh scene2.py --still 40,100,...   -> test/s_XXXX.png
    ../../cast/bpy.sh scene2.py --save               -> s2.blend (render2.py renders it)
"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
EP1 = os.path.join(os.path.dirname(HERE), "ep1")
sys.path.insert(0, HERE)
src = open(os.path.join(EP1, "scene1b.py")).read()
src = src.split("\n# ------------------------------------------------------------------ the cast\n")[0]
src = src.replace('HERE = os.path.dirname(os.path.abspath(__file__))', f'HERE = {EP1!r}', 1)
src = src.replace("from lines1b import SHOTS, LINES, END, FPS, fr, shot_at, BOOM",
                  "from lines2 import SHOTS, LINES, END, FPS, fr, shot_at, BOOM")
src = src.replace("t_go = 6.2 + 0.55 * k", "t_go = -100.0 + 0.55 * k")          # the SUVs are parked
exec(compile(src, "scene1b_set", "exec"))
HERE = os.path.dirname(os.path.abspath(__file__))       # (the set code set HERE to ep1)
import bpy  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402
from lines2 import SHOT_DOWN, RING  # noqa: E402

Z = Z1
SIT = Z1
EAST, WEST, SOUTH, NORTH = -90, 90, 180, 0
AWAY = (200.0, 200.0, -50.0)
# ------------------------------------------------------------------ set changes since ep1
for o in list(bpy.data.objects):
    if o.name.startswith("Canopy") or (o.name.startswith("Mullion") and abs(o.location.x - 23.8) < 0.05
                                       and o.location.z > Z1):
        bpy.data.objects.remove(o, do_unlink=True)
for o in [o for o in bpy.data.objects if o.name.startswith("Corridor south wall")]:
    bpy.data.objects.remove(o, do_unlink=True)
DX0, DX1 = 26.55, 27.65                                   # the doorway (ep1)
box((DX0 / 2, 8.0, Z1 + 1.5), (DX0, 0.15, 3.0), C_IN, "Corridor south wall")
box(((DX1 + BW) / 2, 8.0, Z1 + 1.5), (BW - DX1, 0.15, 3.0), C_IN, "Corridor south wall")
box(((DX0 + DX1) / 2, 8.0, Z1 + 2.6), (DX1 - DX0, 0.15, 0.8), C_IN, "Corridor south wall")
box(((DX0 + DX1) / 2, 7.92, Z1 + 2.17), (DX1 - DX0 + 0.1, 0.02, 0.08), C_TRIM, "Door frame in")
HINGE = Vector((26.6, 8.06, 0.0))
for o in list(bpy.data.objects):                          # the kicked-in door stays open
    if o.type == "MESH" and o.name.split(".")[0] in ("Class door", "Door window", "Door handle"):
        c = o.matrix_world @ (sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices))
        if abs(c.x - 27.1) < 0.6 and abs(c.y - 8.1) < 0.2:
            o.data.transform(Matrix.Translation(o.matrix_world.translation - HINGE))
            o.location = HINGE
            o.rotation_euler = (0, 0, math.radians(-97))
# the lights die after the shot downstairs
for o in [o for o in bpy.data.objects if o.type == "LIGHT" and (o.name.startswith("Class light")
                                                                  or o.name.startswith("Corridor light"))]:
    o.data.animation_data_clear()
    e0 = o.data.energy if not o.name.startswith("Class light") else 55
    for t, e in ((0, e0), (SHOT_DOWN + 0.3, e0), (SHOT_DOWN + 0.35, 0), (SHOT_DOWN + 0.5, e0 * 0.6),
                 (SHOT_DOWN + 0.6, 0), (END, 0)):
        o.data.energy = e
        o.data.keyframe_insert("energy", frame=fr(t))
    interp(o.data, "CONSTANT")
st_in.default_value = 1.2
if cl_m.node_tree.animation_data:
    cl_m.node_tree.animation_data_clear()
for t, e in ((0, 1.2), (SHOT_DOWN + 0.3, 1.2), (SHOT_DOWN + 0.35, 0.0), (SHOT_DOWN + 0.5, 0.7), (SHOT_DOWN + 0.6, 0.0)):
    st_in.default_value = e
    st_in.keyframe_insert("default_value", frame=fr(t))

# ------------------------------------------------------------------ the cast (as ep1 ended)
CH = {}
for k in ("arian", "daniel", "sara", "teacher", "s1", "s2", "s3", "s4", "s5", "leader", "a1", "a2"):
    CH[k] = HC.spawn(k)
CLIP = {}


def clip(n):
    if n not in CLIP:
        CLIP[n] = mocap.load(os.path.join(MOC, n + ".fbx"))
    return CLIP[n]


def hold(who, name, t0, t1, pos, facing, **kw):
    mocap.apply(CH[who], clip(name), start=fr(t0), length=fr(t1) - fr(t0), offset=pos, facing=facing, **kw)


def go(who, clipname, t0, t1, a, b, z=SIT, speed=1.0, blend=4):
    a, b = Vector(a), Vector(b)
    head = math.degrees(math.atan2(-(b - a).x, (b - a).y))
    dur = t1 - t0

    def place(i):
        u = min(1.0, (i / FPS) / dur)
        u = u * u * (3 - 2 * u)
        p = a.lerp(b, u)
        return (p.x, p.y, z), head
    mocap.apply(CH[who], clip(clipname), start=fr(t0), length=fr(t1) - fr(t0), in_place=True, loop=True,
                place=place, blend=blend, speed=speed)


def heading(a, b):
    return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))


ME = (23.65, 2.3)                     # me (ep1 ARIAN_PEEK)
A1_IN, A1_ME = (26.7, 6.6), (24.29, 3.2)
A1_SIDE = (26.0, 6.3)                 # guards by the door (clear of the teacher)
A2_BACK = (25.4, 5.3)
TE_IN, A2_PUSH = (26.1, 4.9), (26.6, 5.5)
TE2 = (25.0, 2.35)                    # the teacher steps up to the leader
DA = (23.0, 3.45)
SA = (22.35, 2.95)
DOOR_IN, DOOR_OUT = (26.95, 7.4), (27.1, 9.8)
LS1 = (24.75, 2.95)                   # the leader in front of me
LS2 = (24.1, 1.35)                    # the leader by my desk
PHONE_AT = Vector((23.6, 1.82, Z1 + 0.775))
LEAN_DOWN = 3.2                       # picking_up: seconds into the clip where the hands are at the floor

# me
hold("arian", "breathing_idle", 0.0, 23.9, (*ME, SIT), heading(ME, A1_IN), loop=True)
hold("arian", "picking_up", 23.9, 25.4, (*ME, SIT), heading(ME, PHONE_AT), src_from=1.0, speed=1.6, blend=6)
hold("arian", "talking_phone_pacing", 25.4, 39.5, (*ME, SIT), heading(ME, LS2), in_place=True, src_from=3.0, blend=8)
hold("arian", "picking_up", 39.5, 41.2, (*ME, SIT), heading(ME, PHONE_AT), src_from=LEAN_DOWN, speed=-1.6, blend=6)
hold("arian", "breathing_idle", 41.2, END + 0.2, (*ME, SIT), heading(ME, LS2), loop=True, blend=8)
# Daniel lies for me, gets shoved onto the desk behind him and stays down
hold("daniel", "terrified", 0.0, 0.5, (*DA, SIT), heading(DA, A1_IN), src_from=4.0, loop=True)
hold("daniel", "breathing_idle", 0.5, 3.25, (*DA, SIT), heading(DA, A1_ME), loop=True, blend=6)
hold("daniel", "falling_down", 3.25, 5.55, (*DA, SIT + 0.1), heading(DA, A1_ME), blend=2, speed=1.0)
hold("daniel", "falling_down", 5.55, END + 0.2, (*DA, SIT + 0.1), heading(DA, A1_ME), src_from=2.2, speed=0.002)
# Sara: cowers, then (40-50 s) holds her phone low and records
hold("sara", "terrified", 0.0, 40.0, (*SA, SIT), heading(SA, A1_IN), src_from=2.0, loop=True)
hold("sara", "terrified", 40.0, 50.0, (*SA, SIT), heading(SA, A1_IN), src_from=2.0, loop=True)   # stays down (standing she stood on Daniel), recording low
hold("sara", "terrified", 50.0, END + 0.2, (*SA, SIT), heading(SA, LS2), src_from=6.0, loop=True, blend=10)
for k, who in enumerate(("s1", "s2", "s3", "s4", "s5")):
    x, y = SEATS[who]
    hold(who, "terrified", 0.0, END + 0.2, (x, y + 0.45, SIT), heading((x, y), A1_IN) + 15 * (k % 2),
         src_from=2.0 + 0.7 * k + 6.0, loop=True)
# the teacher: on the floor where he fell; gets up at 50 s, steps up to the leader
hold("teacher", "falling_down", 0.0, 50.0, (*TE_IN, SIT + 0.1), heading(TE_IN, A2_PUSH), src_from=2.2, speed=0.002)
hold("teacher", "pushing", 50.0, 53.6, (*TE_IN, SIT), heading(TE_IN, LS2), src_from=0.4, blend=12)
go("teacher", "walking", 53.6, 55.0, TE_IN, TE2)
hold("teacher", "hands_forward_gesture", 55.0, 58.6, (*TE2, SIT), heading(TE2, LS2), blend=6)
hold("teacher", "breathing_idle", 58.6, SHOT_DOWN + 0.1, (*TE2, SIT), heading(TE2, LS2), loop=True, blend=6)
hold("teacher", "nervously_look_around", SHOT_DOWN + 0.1, END + 0.2, (*TE2, SIT), heading(TE2, DOOR_IN), blend=4,
     loop=True)
# the big one (a1): in front of me, shoves Daniel, steps aside; leaves at the shot
hold("a1", "breathing_idle", 0.0, 2.9, (*A1_ME, SIT), heading(A1_ME, ME), loop=True)
hold("a1", "hands_forward_gesture", 2.9, 4.3, (*A1_ME, SIT), heading(A1_ME, DA), speed=1.4, blend=3)
go("a1", "walking", 4.3, 6.3, A1_ME, A1_SIDE)
hold("a1", "breathing_idle", 6.3, 64.9, (*A1_SIDE, SIT), heading(A1_SIDE, ME), loop=True, blend=6)
go("a1", "pistol_walk", 64.9, 67.6, A1_SIDE, DOOR_IN, blend=4)
go("a1", "pistol_walk", 67.6, END + 0.2, DOOR_IN, DOOR_OUT, blend=0)
# the thin one (a2)
hold("a2", "breathing_idle", 0.0, 65.3, (*A2_BACK, SIT), heading(A2_BACK, ME), loop=True)
go("a2", "pistol_walk", 65.3, 67.4, A2_BACK, DOOR_IN, blend=4)
go("a2", "pistol_walk", 67.4, END + 0.2, DOOR_IN, DOOR_OUT, blend=0)
# the leader: walks in, «ولش کن», looks at me, puts the phone on my desk, takes it back, turns to the teacher
hold("leader", "breathing_idle", 0.0, 4.6, AWAY, NORTH, loop=True)
go("leader", "walking", 4.6, 6.6, (27.1, 9.6), DOOR_IN, blend=0)
go("leader", "walking", 6.6, 9.0, DOOR_IN, LS1, blend=0)
hold("leader", "breathing_idle", 9.0, 14.8, (*LS1, SIT), heading(LS1, ME), loop=True, blend=6)
go("leader", "walking", 14.8, 16.2, LS1, LS2)
hold("leader", "breathing_idle", 16.2, 17.6, (*LS2, SIT), heading(LS2, ME), loop=True, blend=5)
hold("leader", "picking_up", 17.6, 19.6, (*LS2, SIT), heading(LS2, PHONE_AT), src_from=LEAN_DOWN, speed=-1.6, blend=5)
hold("leader", "breathing_idle", 19.6, 46.9, (*LS2, SIT), heading(LS2, ME), loop=True, blend=6)
hold("leader", "picking_up", 46.9, 48.6, (*LS2, SIT), heading(LS2, PHONE_AT), src_from=1.0, speed=1.6, blend=5)
hold("leader", "breathing_idle", 48.6, 58.6, (*LS2, SIT), heading(LS2, ME), loop=True, blend=6)
hold("leader", "breathing_idle", 58.6, SHOT_DOWN, (*LS2, SIT), heading(LS2, TE2), loop=True, blend=8)
hold("leader", "breathing_idle", SHOT_DOWN, END + 0.2, (*LS2, SIT), heading(LS2, DOOR_IN), loop=True, blend=6)
for ch in CH.values():
    for fc in fcurves(ch.rig):
        if fc.data_path in ("location", "rotation_euler"):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"

# ------------------------------------------------------------------ the phones
ph_body = M("phone body", (0.03, 0.03, 0.035), 0.05)
screen_m = bpy.data.materials.new("Phone screen")
screen_m.use_nodes = True
_nt = screen_m.node_tree
for nd in list(_nt.nodes):
    _nt.nodes.remove(nd)
_em = _nt.nodes.new("ShaderNodeEmission")
_em.inputs["Color"].default_value = (0.55, 0.75, 1.0, 1)
_out = _nt.nodes.new("ShaderNodeOutputMaterial")
_nt.links.new(_em.outputs[0], _out.inputs[0])
rec_m = emit("Rec dot", (1.0, 0.05, 0.05), 6.0)


def phone(name, screen=screen_m, dot=False):
    root = bpy.data.objects.new(name, None)
    sc.collection.objects.link(root)
    b = box((0, 0, 0), (0.075, 0.155, 0.009), ph_body, name + " body")
    s = box((0, 0, 0.0052), (0.066, 0.14, 0.001), screen, name + " screen")
    for o in (b, s):
        o.parent = root
    if dot:
        d = P.sphere((0.0, 0.05, 0.0065), 0.008, rec_m, name + " rec")
        d.parent = root
    return root


def show(o, keys):
    """keys: [(t, visible)] — scale 1 / 0.001, constant."""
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


desk_phone = phone("Phone desk")
desk_phone.location = PHONE_AT
desk_phone.rotation_euler = (0, 0, math.radians(8))
show(desk_phone, [(0, False), (19.45, True), (24.95, False), (40.75, True), (48.0, False)])
for f in range(fr(RING[0]), fr(RING[1]) + 1):               # it buzzes on the desk while it rings
    t = (f - 1) / FPS
    on = (t - RING[0]) % 1.6 < 0.9
    desk_phone.location = PHONE_AT + (Vector((0.004 * math.sin(90 * t), 0.004 * math.cos(77 * t), 0)) if on else Vector())
    desk_phone.keyframe_insert("location", frame=f)
desk_phone.location = PHONE_AT
desk_phone.keyframe_insert("location", frame=fr(RING[1]) + 1)
for t, e in ((0, 0.0), (RING[0], 0.0), (RING[0] + 0.05, 9.0), (RING[1], 9.0), (RING[1] + 0.3, 3.0), (39.6, 3.0),
             (40.2, 0.0)):
    _em.inputs["Strength"].default_value = e
    _em.inputs["Strength"].keyframe_insert("default_value", frame=fr(t))
hand_l = "hand_l" if "hand_l" in CH["arian"].rig.pose.bones else [b.name for b in CH["arian"].rig.pose.bones if "hand" in b.name.lower()][0]
hand_r = hand_l.replace("_l", "_r").replace(".L", ".R")
my_phone = phone("Phone my hand")
to_bone(my_phone, "arian", hand_r, (0.0, 0.06, 0.03), (math.radians(90), 0, 0))
show(my_phone, [(0, False), (24.95, True), (40.75, False)])
lead_phone = phone("Phone leader hand")
to_bone(lead_phone, "leader", hand_r, (0.0, 0.06, 0.03), (math.radians(90), 0, 0))
show(lead_phone, [(0, False), (15.0, True), (19.45, False), (48.0, True)])
sara_scr = emit("Sara screen", (0.7, 0.85, 1.0), 4.0)
sara_phone = phone("Phone Sara", screen=sara_scr, dot=True)
to_bone(sara_phone, "sara", hand_r, (0.0, 0.06, 0.03), (math.radians(90), 0, 0))
show(sara_phone, [(0, False), (40.4, True), (49.6, False)])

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


DOOR_C = Vector((27.1, 8.0, Z + 1.35))
LOOK = [
    (0.0, head_of("a1"), 0.0),                       # «تو... آرینی؟» — he is still in front of me
    (0.7, head_of("daniel"), 0.45),                  # Daniel: «نه... اون آرین نیست!»
    (2.85, head_of("a1"), 0.25),
    (3.35, head_of("daniel"), 0.3),                  # shoved onto the desk
    (5.2, DOOR_C, 0.7),                              # steps in the corridor
    (6.0, head_of("leader"), 0.5),                   # the leader
    (17.7, PHONE_AT, 0.5),                           # he puts a phone on my desk
    (21.2, head_of("leader"), 0.6),
    (22.8, PHONE_AT, 0.45),                          # it keeps ringing... unknown
    (25.5, head_of("leader"), 0.7),                  # the call
    (39.6, PHONE_AT, 0.4),                           # I put it down
    (41.4, head_of("sara"), 0.6),                    # Sara...
    (43.2, obj_at(sara_phone), 0.45),                # ...is recording, low, under her desk
    (46.7, head_of("leader"), 0.35),
    (47.4, PHONE_AT, 0.3),                           # he takes the phone back
    (48.8, head_of("leader"), 0.4),
    (50.2, head_of("teacher"), 0.6),                 # the teacher gets up
    (58.7, head_of("leader"), 0.45),                 # «تو هنوز بهش نگفتی، نه؟»
    (62.05, DOOR_C, 0.3),                            # a shot downstairs
    (64.3, head_of("leader"), 0.4),                  # «برید پایین!»
    (66.0, DOOR_C, 0.6),                             # they run out
]
ZOOM = [(0.0, 17.0), (25.5, 17.0), (38.5, 22.0), (39.8, 17.0)]   # slow push in during the call


def lens_at(t):
    for (a, la), (b, lb) in zip(ZOOM, ZOOM[1:]):
        if a <= t <= b:
            return la + (lb - la) * seg(t, a, b)
    return ZOOM[-1][1]


def shake(t):
    for t0, amp in ((3.3, 0.025), (SHOT_DOWN, 0.02)):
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

# ------------------------------------------------------------------ faces (looking at me = into the lens)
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
    if t >= SHOT_DOWN:
        return DOOR_C if not (who == "leader" and 64.2 <= t < 65.6) else head_of("a1")(f)
    if who == "leader":
        if 58.6 <= t:
            return head_of("teacher")(f)
        return me if t >= 6.0 else None
    if who == "a1":
        if 2.7 <= t < 4.5:
            return head_of("daniel")(f)
        return me if t < 2.7 else head_of("leader")(f)
    if who == "a2":
        return me
    if who == "daniel":
        if 0.4 <= t < 3.0:
            return head_of("a1")(f)
        return me if t >= 6.0 else None
    if who == "sara":
        if 40.0 <= t < 47.0:
            return me
        return head_of("leader")(f) if t >= 5.0 else head_of("a1")(f)
    if who == "teacher":
        if t < 50.0:
            return head_of("leader")(f) if t >= 6.0 else head_of("daniel")(f)
        return head_of("leader")(f)
    return head_of("leader")(f) if t >= 6.0 else head_of("a1")(f)


for who, ch in CH.items():
    if who == "arian":
        continue
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        lv = level(who, t)
        masked = who in ("leader", "a1", "a2")
        st = dict(t=t, seed=ch.seed, talking=lv if lv > 0.05 else False, look_at=look_target(who, f, t),
                  worry=0.0 if masked else 0.85)
        if masked:
            st["brows"] = "angry"
        else:
            st["brows"] = "worried"
        if who == "daniel" and 3.3 <= t < 4.6:
            st["scream"] = 0.8
        if not masked and SHOT_DOWN + 0.1 <= t < SHOT_DOWN + 1.2 and not lv:
            st["scream"] = 0.5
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

args = sys.argv
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "s2.blend"))
