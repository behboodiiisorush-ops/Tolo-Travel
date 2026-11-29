"""«خونه‌ی مادربزرگ» — the whole film in one script (POV = Mohammad), 0–70 s.

    ../cast/bpy.sh ghost_house/film.py still 30,400,850        -> test/film_f####.png
    PREV_START=a PREV_END=b ../cast/bpy.sh ghost_house/film.py final   -> frames/f_####.png
A  0–12   the front door, rain; Mr Kazemi hands over the key: «شب‌ها در اتاق بالا رو باز نکنید!»; the door slams
B 12–29   kitchen window at night: in the glass a pale woman glides past behind him; he spins round — nothing
C 29–46   power cut; phone torch; at the top of the stairs she stands, head tilted, then drifts down; blink: gone;
          the grandfather clock strikes, the rocking chair rocks by itself
D 46–60   Sara on the sofa, her back to him: «منم دیدمش… پشت سرِ توئه.» he turns: something crosses the dark hall;
          turns back: the sofa is empty
E 60–70   «محمد… بیا بالا…» from upstairs; the door up there opens by itself; he turns to his left: her face.
The ghost never walks: she glides, a little above the floor, her gown hiding her feet.
"""
import bpy, os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gh as F
import house
from mathutils import Vector, Euler, Matrix

sc = F.reset()
F0, F1 = 1, F.T(70.0) - 1
sc.frame_start, sc.frame_end = F0, F1
bgw = F.world_hdri("moonless_golf", strength=0.04, tint=(0.7, 0.8, 1.0))
O = house.build()

import cast, mocap, perform as A

T = F.T


def smooth(a, b, u):
    u = max(0.0, min(1.0, u))
    u = u * u * (3 - 2 * u)
    return a + (b - a) * u


# ---------------------------------------------------------------- the POV path: (t, x, y, yaw, pitch, walking-from-here)
STAND = (5.2, 1.35)
SINK = (1.2, 2.85)
FOOT = (8.25, 0.35)
SOFA_VIEW = (4.0, 6.1)
CAM = [
    # A: the front door
    (0.0, *STAND, 178, -3, 0), (1.0, *STAND, 180, -14, 0), (2.1, *STAND, 180, -13, 0), (2.8, *STAND, 179, -3, 0),
    (6.0, *STAND, 178, -2, 0), (8.4, *STAND, 176, -3, 0), (9.4, *STAND, 214, -6, 0), (10.2, *STAND, 214, -6, 0),
    (10.9, *STAND, 181, -2, 0), (11.99, *STAND, 181, -2, 0),
    # B: the kitchen window
    (12.0, *SINK, 92, -4, 0), (16.0, *SINK, 90, -3, 0), (20.55, *SINK, 90, -3, 0), (21.25, *SINK, -50, -2, 0),
    (21.6, *SINK, -57, -4, 0), (23.2, *SINK, -52, -5, 0), (25.0, *SINK, -24, -10, 0), (26.6, *SINK, -40, -6, 0),
    (27.4, *SINK, -60, -3, 1), (29.0, 2.75, 3.85, -88, -4, 0),
    # C: the dark, the stairs, the clock
    (30.4, 2.75, 3.85, -88, -6, 1), (31.2, 3.9, 3.9, -100, -8, 1), (32.6, 6.4, 1.7, -135, -6, 1), (33.4, *FOOT, -20, 5, 0),
    (34.1, *FOOT, 0, 28, 0), (37.5, *FOOT, -2, 29, 0), (38.4, *FOOT, 2, 29, 0), (39.4, *FOOT, -8, 24, 0),
    (40.6, *FOOT, 8, 22, 0), (41.35, *FOOT, 4, 20, 0), (41.9, *FOOT, 78, -2, 0), (43.0, *FOOT, 76, -3, 0),
    (43.8, *FOOT, 63, -7, 0), (44.7, *FOOT, 62, -6, 1), (45.6, 6.4, 2.9, 40, -6, 1), (46.8, 4.5, 5.6, 50, -9, 1),
    # D: the sofa
    (47.8, *SOFA_VIEW, 52, -12, 0), (50.0, *SOFA_VIEW, 50, -12, 0), (55.7, *SOFA_VIEW, 51, -13, 0),
    (57.3, *SOFA_VIEW, 203, -4, 0), (57.7, *SOFA_VIEW, 205, -4, 0), (58.6, *SOFA_VIEW, 52, -14, 0), (60.4, *SOFA_VIEW, 50, -17, 0),
    # E: the voice upstairs, the door, her face
    (61.3, *SOFA_VIEW, 40, 22, 0), (61.9, *SOFA_VIEW, -140, 0, 1), (62.7, 5.6, 3.6, -145, -4, 1), (63.4, 7.6, 1.0, -130, -2, 1),
    (63.8, *FOOT, -40, 10, 0), (64.4, *FOOT, 0, 27, 0), (65.4, *FOOT, 2, 27, 0), (66.9, *FOOT, 88, 3, 0), (67.6, *FOOT, 90, 4, 0),
    (70.0, *FOOT, 90, 4, 0),
]


def cam_state(t):
    """(position at the eyes, yaw, pitch, walking) at time t."""
    for i in range(len(CAM) - 1):
        a, b = CAM[i], CAM[i + 1]
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            walk = a[5]
            if walk:
                x, y = a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u
            else:
                x, y = smooth(a[1], b[1], u), smooth(a[2], b[2], u)
            return Vector((x, y, EYE_Z)), smooth(a[3], b[3], u), smooth(a[4], b[4], u), walk
    a = CAM[-1]
    return Vector((a[1], a[2], EYE_Z)), a[3], a[4], 0


def rig_matrix(t):
    p, yaw, pitch, walk = cam_state(t)
    p = p + Vector((0, 0, bob(t, walk)))
    return Matrix.Translation(p) @ Euler((math.radians(90 + pitch), 0, math.radians(yaw)), "XYZ").to_matrix().to_4x4()


def bob(t, walk):
    return 0.022 * math.sin(t * 2 * math.pi * 1.8) if walk else 0.004 * math.sin(t * 2 * math.pi * 0.25)


def fwd(yaw):
    return Vector((-math.sin(math.radians(yaw)), math.cos(math.radians(yaw)), 0))


# ---------------------------------------------------------------- people
for m in bpy.data.materials:            # spawning the cast purges unused materials
    m.use_fake_user = True
idle = mocap.load(os.path.join(F.MOCAP, "breathing_idle.fbx"))
walkc = mocap.load(os.path.join(F.MOCAP, "walking.fbx"))
sit = mocap.load(os.path.join(F.MOCAP, "sitting_idle.fbx"))

# Mohammad (the camera): his body follows the eyes so his hands and chest are right when he looks down
me = cast.spawn("me")
mocap.apply(me, idle, start=1, length=3, offset=(0, 0, 0), facing=0, in_place=True)
sc.frame_set(1)
EYE0 = F.eye_of(me, fwd=0.04, up=0.02)
EYE_Z = EYE0.z
D_EYE = Vector((EYE0.x, EYE0.y, 0))
print("EYE0", tuple(round(v, 3) for v in EYE0))


def body_place(t0):
    def fn(j):
        t = t0 + j / 24.0
        p, yaw, pitch, walk = cam_state(t)
        r = Matrix.Rotation(math.radians(yaw), 3, "Z")
        return (tuple(p - r @ D_EYE)[:2] + (0.0,)), yaw
    return fn


SEGS = []                      # (t0, t1, clip)
prev_w, s0 = CAM[0][5], 0.0
for k in CAM[1:]:
    pass
# walking whenever the camera key says so
edges = [0.0]
for i in range(len(CAM) - 1):
    if CAM[i][5] != (CAM[i - 1][5] if i else 0):
        edges.append(CAM[i][0])
edges.append(70.0)
edges = sorted(set(edges))
for a, b in zip(edges[:-1], edges[1:]):
    walking = cam_state((a + b) / 2)[3]
    SEGS.append((a, b, walkc if walking else idle))
for a, b, clip in SEGS:
    f0, f1 = T(a), T(b)
    mocap.apply(me, clip, start=f0, length=f1 - f0 + 1, offset=(0, 0, 0), facing=0, in_place=True, loop=True,
                place=body_place(a - 0.0), blend=6)
print("ME SEGS", [(a, b, c is walkc) for a, b, c in SEGS])

# Sara: on the sofa in D (keyed first: seat_on shifts the whole location curve), standing by the door in A
import zc_cast
sara = zc_cast.spawn("zc_sara")
SOFA_SEAT = (2.6, 7.05)
F.seat_on(sara, sit, SOFA_SEAT[0], SOFA_SEAT[1], 0.44, T(44.0), F1, facing=0)
mocap.apply(sara, idle, start=F0, length=T(12.0) - F0, offset=(6.05, 0.8, 0), facing=143, in_place=True, loop=True, src_from=2.0)

# Mr Kazemi, the old neighbour, in the doorway under the porch light; turns and goes into the rain
kaz = cast.spawn("kazemi")
KAZ = (5.1, -0.45)
mocap.apply(kaz, idle, start=F0, length=T(9.6) - F0, offset=(*KAZ, 0), facing=0, in_place=True, loop=True, src_from=1.0)


def kaz_out(j):
    t = 9.6 + j / 24.0
    u = max(0.0, min(1.0, (t - 9.6) / 0.7))
    fac = smooth(0, 180, u)
    y = KAZ[1] - max(0.0, t - 9.9) * 1.2
    return (KAZ[0], y, 0.0), fac


mocap.apply(kaz, walkc, start=T(9.6), length=T(12.0) - T(9.6), in_place=True, loop=True, place=kaz_out, blend=6)

# the ghost
ghost = F.spawn_ghost()
HOVER = 0.09
GPATH = []                     # (t0, t1, fn(t)->(pos, facing))


def g_kitchen(t):
    u = (t - 16.4) / 4.2
    return Vector((2.55, smooth(4.75, 0.55, u) if False else 4.75 + (0.55 - 4.75) * max(0, min(1, u)), HOVER)), 180


def g_landing(t):
    u = max(0.0, min(1.0, (t - 35.9) / 1.6))
    y = smooth(6.25, 4.75, u)
    k = max(0, min(15, int((y - 0.6) / 0.275)))
    z = 3.2 if y >= 5.0 else (k + 1) * 0.2
    return Vector((8.05, y, z + HOVER)), 180


def g_glimpse(t):
    u = max(0.0, min(1.0, (t - 56.5) / 1.0))
    return Vector((6.3 + (3.8 - 6.3) * u, 2.4, HOVER)), 90


def g_face(t):
    u = max(0.0, min(1.0, (t - 67.3) / 0.3))
    return Vector((7.3 + 0.25 * u * u, FOOT[1] + 0.06, -0.16)), -90


GSEG = [(16.3, 20.8, g_kitchen), (33.6, 38.0, g_landing), (56.3, 57.6, g_glimpse), (65.0, 70.0, g_face)]
for a, b, fn in GSEG:
    f0, f1 = T(a), T(b)

    def place(j, a=a, fn=fn):
        p, fac = fn(a + j / 24.0)
        return tuple(p), fac
    mocap.apply(ghost, idle, start=f0, length=f1 - f0 + 1, in_place=True, loop=True, place=place, speed=0.5, src_from=1.0)
F.tilt_head(ghost, T(33.6), T(38.0), 24, -6)
F.tilt_head(ghost, T(65.0), T(70.0), -28, -10)
F.tilt_head(ghost, T(16.3), T(20.8), 12, 0)


def body_meshes(ch, extra=()):
    out = [o for o in bpy.data.objects if o.type == "MESH" and (o.parent == ch.rig or o.find_armature() == ch.rig)]
    return out + list(extra)


def visible(objs, ranges):
    for o in objs:
        o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
        for a, b in ranges:
            o.hide_render = False; o.keyframe_insert("hide_render", frame=T(a))
            o.hide_render = True; o.keyframe_insert("hide_render", frame=T(b))
        for fc in F.fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


visible(body_meshes(ghost, [ghost.gown]), [(a, b) for a, b, _ in GSEG[:2]] + [(56.3, 57.6), (65.0, 70.5)])
# landing: she is gone when he opens his eyes (38.0); the glimpse and the face as keyed
visible(body_meshes(kaz), [(0.0, 12.5)])
visible(body_meshes(sara), [(0.0, 12.5), (44.0, 57.5)])
for o in body_meshes(me):          # no headless Mohammad in the dark window
    o.visible_glossy = False

# ---------------------------------------------------------------- the camera
cam = F.POV("POV", lens=24)
cam.cam.data.clip_start = 0.02
for f in range(F0, F1 + 1):
    t = (f - 1) / 24.0
    p, yaw, pitch, walk = cam_state(t)
    if f % 2 and f not in (T(12.0), T(12.0) - 1) and abs(t - 11.99) > 0.05:
        pass
    cam.key(f, p + Vector((0, 0, bob(t, walk))), yaw, pitch)
F.linear(cam.rig)
cam.shake(F0, F1, amp_deg=0.45, freq=0.9, seed=4, pos=0.25)
cam.shake(T(20.5), T(21.8), amp_deg=1.6, freq=2.2, seed=9, pos=0.6)
cam.shake(T(41.3), T(42.2), amp_deg=1.4, freq=2.2, seed=11, pos=0.6)
cam.shake(T(66.8), T(67.7), amp_deg=2.2, freq=3.0, seed=13, pos=0.8)
for t, ln in ((0.0, 24), (65.0, 24), (66.9, 28), (67.6, 30)):
    cam.cam.data.lens = ln; cam.cam.data.keyframe_insert("lens", frame=T(t))
# his head (masked) and the parts at the lens
sc.frame_set(T(5.0))
EYE_A = cam_state(5.0)[0]
F.hide_own_head(me, EYE_A)


def cam_world(t):
    return rig_matrix(t).translation


# ---------------------------------------------------------------- the key (A)
M_KEY = F.mat("Old_key", (0.55, 0.42, 0.2), rough=0.35, metal=1.0)
key = F.box((0, 0, 0), (0.012, 0.075, 0.004), M_KEY, name="Key")
F.cyl((0, 0.045, 0), 0.016, 0.005, M_KEY, name="KeyBow", verts=16).parent = key
HAND_PT = Vector((5.15, 0.32, 1.12))
A.hand(kaz, "r", [(T(0.2), HAND_PT + Vector((0, -0.03, 0))), (T(1.8), HAND_PT), (T(2.1), None)], ease=8)
A.hand(me, "r", [(T(1.05), HAND_PT + Vector((0.02, 0.06, 0.0))), (T(1.75), HAND_PT + Vector((0.02, 0.05, 0.0))),
                 (T(2.4), None)], ease=8)
sc.frame_set(T(0.6))
hb = kaz.rig.matrix_world @ kaz.rig.pose.bones["hand_r"].matrix
key.matrix_world = hb @ Matrix.Translation((0.0, 0.09, 0.03))
A.carry(key, kaz, "r", T(0.2), T(1.75))
A.carry(key, me, "r", T(1.76), T(4.0))
visible([key] + list(key.children), [(0.0, 4.0)])

# ---------------------------------------------------------------- the phone + its torch (C, D, E)
phone = F.box((0, 0, 0), (0.072, 0.155, 0.009), F.mat("Phone", (0.04, 0.04, 0.05), rough=0.3, metal=0.4), name="Phone", bevel=0.006)
scr = F.plane((0, 0, 0.0048), (0.066, 0.146), F.mat("Phone_screen", (0.02, 0.02, 0.03), emit=(0.25, 0.3, 0.4), strength=0.6), name="PhoneScreen")
scr.parent = phone
PH_LOCAL = Matrix.Translation((0.08, -0.15, -0.33)) @ Euler((math.radians(-40), math.radians(-12), math.radians(8)), "XYZ").to_matrix().to_4x4()
phone.parent = cam.rig
phone.matrix_parent_inverse = Matrix()
phone.matrix_basis = PH_LOCAL
torch = F.light("SPOT", (0, 0, 0), 0.0, (0.95, 0.97, 1.0), size=0.01, name="L_torch")
torch.data.spot_size = math.radians(62); torch.data.spot_blend = 0.55
torch.parent = cam.rig
torch.matrix_parent_inverse = Matrix()
torch.matrix_basis = Matrix.Translation((0.12, -0.24, -0.3)) @ Euler((math.radians(4), 0, 0), "XYZ").to_matrix().to_4x4()
for t, e in ((0.0, 0.0), (30.15, 0.0), (30.25, 160.0), (70.0, 160.0)):
    torch.data.energy = e; torch.data.keyframe_insert("energy", frame=T(t))
visible([phone, scr], [])          # held low, out of frame: only its torch beam
hand_keys = [(T(29.4), None)]
for f in range(T(29.8), F1 + 1, 2):
    m = rig_matrix((f - 1) / 24.0) @ PH_LOCAL
    hand_keys.append((f, m @ Vector((0.035, -0.1, -0.03))))
pass

# ---------------------------------------------------------------- doors, curtain, chair
fd = O["front_door"]
for t, r in ((0.0, -96), (11.0, -96), (11.35, -6), (11.42, 0), (70.0, 0)):
    fd.rotation_euler = (0, 0, math.radians(r)); fd.keyframe_insert("rotation_euler", frame=T(t))
rd = O["room_door"]
for t, r in ((0.0, 0), (63.6, 0), (64.0, 6), (65.2, 62), (70.0, 70)):
    rd.rotation_euler = (0, 0, math.radians(r)); rd.keyframe_insert("rotation_euler", frame=T(t))
rl = O["room_light"]
for t, e in ((0.0, 0.0), (63.7, 0.0), (65.0, 60.0), (70.0, 60.0)):
    rl.data.energy = e; rl.data.keyframe_insert("energy", frame=T(t))
wv = O["curtain_wave"]
for t, h in ((0.0, 0.0), (19.8, 0.0), (20.6, 0.09), (24.0, 0.05), (27.0, 0.0)):
    wv.height = h; wv.keyframe_insert("height", frame=T(t))
chair = [o for o in bpy.data.objects if o.name.startswith("I_Rockingchair_01") and o.location.y < 5][0]
rz = chair.rotation_euler.z
for f in range(T(41.3), F1 + 1, 2):
    t = (f - 1) / 24.0
    a = 9.0 * math.sin((t - 41.3) * 2 * math.pi * 0.62) * min(1.0, (t - 41.3) / 0.6)
    chair.rotation_euler = (math.radians(a), 0, rz); chair.keyframe_insert("rotation_euler", frame=f)

# ---------------------------------------------------------------- lights: on, flicker, power cut; lightning; candle
CUT = 29.0
lamps = O["hall_lights"] + [O["kitchen_light"], O["living_lamp"], O["porch_light"]]
for o in lamps:
    e0 = o.data.energy
    for t, k in ((0.0, 1.0), (28.55, 1.0), (28.62, 0.2), (28.7, 1.0), (28.85, 0.05), (28.92, 0.8), (CUT, 0.0), (70.0, 0.0)):
        o.data.energy = e0 * k; o.data.keyframe_insert("energy", frame=T(t))
bulbs = [m for m in bpy.data.materials if m.name.startswith(("Bulb_k", "Porch_bulb"))]
for m in bulbs:
    s = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    e0 = s.default_value
    for t, k in ((0.0, 1.0), (28.55, 1.0), (28.62, 0.2), (28.7, 1.0), (28.85, 0.05), (28.92, 0.8), (CUT, 0.0)):
        s.default_value = e0 * k; s.keyframe_insert("default_value", frame=T(t))
for o in lamps:
    for fc in F.fcurves(o.data):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
FLASH = [29.05, 33.1, 44.6, 52.4, 66.3]
OUT = [((5.1, -5.5, 4.0), (60, 0, 0)), ((-3.0, 2.6, 3.0), (0, -70, 0)), ((-3.0, 7.6, 3.0), (0, -70, 0)), ((5.1, 13.0, 3.0), (-70, 0, 0))]
for k, (p, r) in enumerate(OUT):
    L = F.light("AREA", p, 0.0, (0.7, 0.8, 1.0), size=3.0, rot=r, name=f"L_lightning{k}")
    keys = [(0.0, 25.0)]
    for t0 in FLASH:
        keys += [(t0 - 0.02, 25.0), (t0, 9000.0), (t0 + 0.06, 400.0), (t0 + 0.13, 6000.0), (t0 + 0.3, 900.0), (t0 + 0.55, 25.0)]
    for t, e in keys:
        L.data.energy = e; L.data.keyframe_insert("energy", frame=T(t))
# candle on the coffee table (Sara lit it), flickering
flame = F.sphere((2.6, 8.45, 0.78), 0.012, F.mat("Candle_flame", (1, 0.7, 0.3), emit=(1.0, 0.55, 0.18), strength=40.0), name="CandleFlame",
                 scale=(1, 1, 2.4))
F.cyl((2.6, 8.45, 0.71), 0.02, 0.12, F.mat("Wax", (0.92, 0.88, 0.8), rough=0.5), name="Candle", verts=16)
cl = F.light("POINT", (2.6, 8.45, 0.83), 0.0, (1.0, 0.6, 0.25), size=0.02, name="L_candle")
rnd = random.Random(5)
for f in range(1, F1 + 1, 3):
    t = (f - 1) / 24.0
    on = t >= 44.0
    cl.data.energy = (7.0 + rnd.uniform(-1.5, 1.5)) if on else 0.0
    cl.data.keyframe_insert("energy", frame=f)
visible([flame, bpy.data.objects["Candle"]], [(44.0, 70.5)])

# ---------------------------------------------------------------- faces and looks
LINES = __import__("captions").LINES


def talking(who, t):
    return any(a <= t <= b for a, b, w, _ in LINES if w == who)


A.face(kaz, F0, T(12.0), lambda f, t: dict(worry=0.9, talking=talking("kazemi", t)))
A.face(sara, F0, F1, lambda f, t: dict(worry=1.0, talking=talking("sara", t)))
A.face(me, F0, F1, lambda f, t: dict(worry=1.6))
A.face(ghost, F0, F1, lambda f, t: dict(worry=0.0, zombie=0.001, scream=(0.95 if t > 67.25 else 0.3)))   # never blinks
A.look(kaz, T(0.4), T(9.4), lambda f: cam_world((f - 1) / 24.0), weight=0.8)
A.look(sara, T(0.2), T(11.8), lambda f: Vector((5.1, -0.45, 1.65)) if f < T(8.0) else cam_world((f - 1) / 24.0), weight=0.6)
for a, b, _ in GSEG:
    if a > 56 and b < 58:
        continue
    A.look(ghost, T(a) + 2, T(b) - 2, lambda f: cam_world((f - 1) / 24.0), weight=0.85)

# ---------------------------------------------------------------- exposure: blink on the stairs, black at the end
vs = sc.view_settings
for t, e in ((0.0, 0.3), (12.0, 0.3), (29.0, 0.3), (30.0, 0.3), (37.55, 0.3), (37.75, -10.0), (38.2, -10.0), (38.45, 0.3),
             (67.55, 0.3), (67.62, -12.0), (70.0, -12.0)):
    vs.exposure = e; vs.keyframe_insert("exposure", frame=T(t))
for fc in F.fcurves(sc):
    pass

STILLS = [T(1.5), T(6.0), T(18.4), T(22.5), T(35.0), T(42.5), T(53.0), T(57.0), T(59.5), T(64.8), T(67.2)]
for nm in filter(None, os.environ.get("HIDE", "").split(",")):
    for o in bpy.data.objects:
        if o.name.startswith(nm):
            o.hide_render = True
if os.environ.get("DBG_HAND"):
    for f in (900, 1300):
        sc.frame_set(f)
        hb = me.rig.matrix_world @ me.rig.pose.bones["hand_r"].head
        tg = bpy.data.objects[f"ZC_HAND_{me.rig.name}_r"].matrix_world.translation
        c = me.rig.pose.bones["lowerarm_r"].constraints["ZC_HandIK"]
        print("DBGHAND", f, tuple(round(v, 2) for v in hb), tuple(round(v, 2) for v in tg), round(c.influence, 2),
              tuple(round(v, 2) for v in phone.matrix_world.translation), tuple(round(v, 2) for v in me.rig.location))
    sys.exit(0)
F.run(sc, "film", STILLS)
