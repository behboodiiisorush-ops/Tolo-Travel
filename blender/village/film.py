"""«روستای مه» — the whole film in one script (POV = من), 0–78 s.

    ../cast/bpy.sh village/film.py still 30,400,850        -> test/film_f####.png
    PREV_START=a PREV_END=b ../cast/bpy.sh village/film.py final   -> frames/f_####.png
A  0–14   the car died on the road; we walk up the muddy track into a village in the fog. A bell rings, nobody.
          Arian laughs: «روستای ارواحه؟ این‌ها فقط تو فیلم‌هاست!»
B 14–29   the square: an old man (Kazemi) chops wood with his back to us. «ببخشید آقا… سلام؟ تلفن دارید؟».
          He stops, turns slowly: milky white eyes, dark veins. «تو… مال اینجا نیستی…»
C 29–42   the doors open one by one; villagers with axes, a spade and a pitchfork shuffle out towards us and chant
          «تو مال اینجا نیستی…». Arian: «فرار کن!»
D 42–60   we run down the track to the barn. Arian slams the door and drops the bar. They pound on it from outside;
          grey light through the gaps. Arian, gasping: «گفتم که… فقط تو فیلم‌هاست…»
E 60–66   silence. The bell. Through a gap: they turn and walk back into the fog. «رفتن…؟»
F 66–78   Arian looks at his forearm: the dark veins are spreading. He looks up — milky eyes — tilts his head:
          «تو… مال اینجا نیستی…» and lunges. Black.
"""
import bpy, os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vl as F
import village_set as V
from mathutils import Vector, Euler, Matrix, Quaternion

sc = F.reset()
F0, F1 = 1, F.T(78.0) - 1
sc.frame_start, sc.frame_end = F0, F1
F.world_hdri("misty_pines", strength=0.45, tint=(0.8, 0.86, 0.95))
O = V.build()
FOG = F.fog(color=(0.36, 0.39, 0.42), start=4.0, depth=55.0, amount=0.72)

import cast, mocap, perform as A

T = F.T
LINES = __import__("captions").LINES
BX = V.BARN


def smooth(a, b, u):
    u = max(0.0, min(1.0, u))
    u = u * u * (3 - 2 * u)
    return a + (b - a) * u


def lerp(a, b, u):
    u = max(0.0, min(1.0, u))
    return a + (b - a) * u


def talking(who, t):
    return any(a <= t <= b for a, b, w, _ in LINES if w == who)


def path(keys, t):
    """keys [(t, (x, y))] -> (x, y), smooth inside each segment."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, pa), (tb, pb) in zip(keys, keys[1:]):
        if ta <= t <= tb:
            u = (t - ta) / max(1e-6, tb - ta)
            return (lerp(pa[0], pb[0], u), lerp(pa[1], pb[1], u))
    return keys[-1][1]


def heading(keys, t, dt=0.25):
    a, b = path(keys, t - dt), path(keys, t + dt)
    if abs(b[0] - a[0]) + abs(b[1] - a[1]) < 1e-4:
        return None
    return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))


# ---------------------------------------------------------------- the POV path: (t, (x, y), yaw, pitch)
EYE = 1.62
DX, DY = BX["x1"], (BX["door"][0] + BX["door"][1]) / 2          # barn door centre (x on the east wall)
CAM = [
    (0.0, (0.6, -22.0), 7, 3), (6.0, (0.6, -15.0), 9, 4), (11.0, (0.6, -9.0), 8, 4), (14.0, (0.6, -5.5), 6, 2),
    (17.0, (0.65, -1.2), -3, 1), (20.0, (0.75, 2.6), -6, -2), (24.0, (0.9, 4.3), -13, -2), (27.5, (0.9, 4.5), -13, -2),
    (29.0, (0.75, 3.2), -5, 0), (30.6, (0.7, 3.0), 55, 0), (31.8, (0.7, 2.9), 58, 1), (33.2, (0.7, 2.8), -52, 0),
    (34.6, (0.7, 2.7), -48, 1), (36.4, (0.7, 2.5), 0, 0), (38.6, (0.7, 2.1), 20, 0), (40.2, (0.7, 1.8), -15, 0),
    (41.2, (0.7, 1.6), 25, -2), (42.0, (0.7, 1.5), 40, -3),
    # D: run (yaw 90 = west, 180 = south)
    (42.8, (0.6, 0.4), 175, -6), (45.0, (0.4, -5.0), 180, -6), (47.0, (0.2, -9.6), 150, -6), (49.4, (-4.2, -13.2), 118, -5),
    (50.6, (DX + 0.6, DY - 0.1), 100, -4), (51.4, (DX - 2.6, DY - 0.5), 92, -4), (52.3, (DX - 3.0, DY - 0.5), 268, 0),
    (52.9, (DX - 3.0, DY - 0.4), 272, 0), (54.0, (DX - 3.1, DY - 0.4), 270, -1), (56.0, (DX - 3.2, DY - 0.3), 310, -4),
    (59.5, (DX - 3.2, DY - 0.3), 315, -5),
    # E: the bell; to a gap in the wall south of the door
    (60.4, (DX - 3.2, DY - 0.3), 275, 0), (62.0, (DX - 0.3, DY - 1.78), 268, 1), (64.6, (DX - 0.22, DY - 1.78), 266, 1),
    (65.4, (DX - 0.7, DY - 1.6), 330, 0), (66.4, (DX - 1.15, DY - 1.4), 360, -2),
    # F: Arian
    (68.5, (DX - 1.15, DY - 1.4), 360, -5), (70.0, (DX - 1.15, DY - 1.4), 360, 1), (74.6, (DX - 1.15, DY - 1.45), 360, 2),
    (75.5, (DX - 1.2, DY - 1.6), 362, 8), (78.0, (DX - 1.2, DY - 1.6), 362, 8),
]
RUN = (42.4, 51.4)


def cam_state(t):
    for i in range(len(CAM) - 1):
        a, b = CAM[i], CAM[i + 1]
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            uu = u if RUN[0] <= a[0] < RUN[1] else u * u * (3 - 2 * u)
            p = Vector((lerp(a[1][0], b[1][0], uu), lerp(a[1][1], b[1][1], uu), EYE))
            return p, smooth(a[2], b[2], u), smooth(a[3], b[3], u)
    a = CAM[-1]
    return Vector((a[1][0], a[1][1], EYE)), a[2], a[3]


def bob(t):
    """head bob: walking 0–20 (1.9 steps/s), slow steps 27–42, running 42.4–51.4 (2.8 steps/s)."""
    if 0.0 <= t <= 20.5:
        e = min(1.0, (20.5 - t) / 1.0, t / 0.5)
        return 0.022 * e * abs(math.sin(t * math.pi * 1.9)), 0.6 * e * math.sin(t * math.pi * 1.9)
    if RUN[0] <= t <= RUN[1]:
        e = min(1.0, (t - RUN[0]) / 0.4, (RUN[1] - t) / 0.5)
        return 0.05 * e * abs(math.sin(t * math.pi * 2.8)), 2.2 * e * math.sin(t * math.pi * 2.8)
    return 0.0, 0.0


def cam_world(t):
    return cam_state(t)[0]


def face_to(p, q):
    return math.degrees(math.atan2(-(q[0] - p[0]), q[1] - p[1]))


def face_cam(p, t):
    return face_to(p, cam_world(t))


# ---------------------------------------------------------------- props
M = O["M"]


def pitchfork():
    parts = [F.cyl((0, 0, 0.35), 0.017, 1.55, M["beam"], name="PF_handle", verts=10),
             F.box((0, 0, 1.12), (0.3, 0.025, 0.03), M["iron"], name="PF_bar")]
    for x in (-0.13, 0.0, 0.13):
        parts.append(F.cyl((x, 0, 1.3), 0.007, 0.36, M["iron"], name="PF_tine", verts=6))
    for p in parts[1:]:
        p.parent = parts[0]; p.location -= Vector((0, 0, 0.35))
    return parts[0]


def hatchet_obj(name, length=0.62):
    h = F.cyl((0, 0, 0), 0.018, length, M["beam"], name=name + "_handle", verts=10)
    hd = F.box((0.06, 0, length / 2 - 0.05), (0.16, 0.02, 0.11), M["iron"], name=name + "_head")
    hd.parent = h; hd.location = (0.06, 0, length / 2 - 0.05)
    return h


def spade():
    h = F.cyl((0, 0, 0), 0.018, 1.25, M["beam"], name="Spade_handle", verts=10)
    b = F.box((0, 0, -0.72), (0.2, 0.012, 0.28), M["iron"], name="Spade_blade")
    b.parent = h; b.location = (0, 0, -0.72)
    return h


# grip: tool axis (local Z) across the fist (hand-local X), a little along the fingers
GRIP = Matrix.Translation((0.0, 0.085, -0.02)) @ Matrix.Rotation(math.radians(90), 4, "Y")


def hold(obj, ch, f0, f1, side="r", grip=None, along=0.0):
    g = (grip or GRIP) @ Matrix.Translation((0, 0, along))
    A.carry(obj, ch, side, f0, f1, grip=g)


# ---------------------------------------------------------------- people
for m in bpy.data.materials:            # spawning the cast purges unused materials
    m.use_fake_user = True
CL = {k: mocap.load(os.path.join(F.MOCAP, k + ".fbx")) for k in (
    "breathing_idle", "walking", "walking_2", "double_dagger_stab", "nervously_look_around", "goofy_running", "terrified",
    "zombie_attack", "zombie_idle", "looking_around", "punching_bag")}
DEAD_EYES = F.mat("Dead_eyes", (0.74, 0.74, 0.7), rough=0.22)
DEAD_EYES.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.6
DEAD_EYES.use_fake_user = True


def dead_eyes(ch):
    for o in ch.parts.get("Eyes", []):
        o.data.materials.clear(); o.data.materials.append(DEAD_EYES)


def body_meshes(ch):
    return [o for o in bpy.data.objects if o.type == "MESH" and (o.parent == ch.rig or o.find_armature() == ch.rig)]


def visible(objs, ranges):
    for o in objs:
        o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
        for a, b in ranges:
            o.hide_render = False; o.keyframe_insert("hide_render", frame=T(a))
            o.hide_render = True; o.keyframe_insert("hide_render", frame=T(b))
        for fc in F.fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def visible_parts(ch, ranges, extra=()):
    keep_hidden = {o for o in body_meshes(ch) if o.hide_render}
    visible([o for o in body_meshes(ch) if o not in keep_hidden] + list(extra), ranges)


def seg(ch, clip, t0, t1, **kw):
    mocap.apply(ch, CL[clip], start=T(t0), length=T(t1) - T(t0), **kw)


# --- Arian (the real one, 0–65.2)
ari = cast.spawn("arian")
AR_WALK = [(0.0, (-0.15, -19.4)), (6.0, (-0.2, -12.5)), (11.0, (-0.3, -6.5)), (14.0, (-0.35, -3.0)), (17.0, (-0.4, 1.0)),
           (19.6, (-0.4, 4.0))]


def ari_walk(j):
    t = j / 24.0
    p = path(AR_WALK, t)
    h = heading(AR_WALK, t) or 0.0
    if 6.0 <= t <= 10.4:                                         # he turns to me while he jokes
        d = (face_cam(p, t) - h + 540) % 360 - 180
        h = h + 0.55 * d * smooth(0.0, 1.0, min(1.0, (t - 6.0) / 0.8, (10.4 - t) / 0.8))
    return (p[0], p[1], 0.0), h


seg(ari, "walking", 0.0, 19.6, in_place=True, loop=True, place=ari_walk)
AR_STAND = (-0.4, 4.0)
seg(ari, "breathing_idle", 19.6, 29.6, offset=(*AR_STAND, 0), facing=face_to(AR_STAND, V.CHOP), in_place=True, loop=True, blend=8)
seg(ari, "nervously_look_around", 29.6, 42.2, offset=(AR_STAND[0], AR_STAND[1] - 0.3, 0), facing=face_to(AR_STAND, V.CHOP) + 20,
    in_place=True, loop=True, blend=8)
AR_RUN = [(42.2, (-0.4, 3.7)), (42.9, (0.2, -1.6)), (45.0, (0.3, -7.8)), (47.0, (-1.8, -11.6)), (48.6, (-4.8, -13.6)),
          (49.5, (DX + 0.4, DY + 0.2)), (50.6, (DX - 2.2, DY + 0.4)), (51.6, (DX - 0.9, DY + 0.6))]


def ari_run(j):
    t = 42.2 + j / 24.0
    p = path(AR_RUN, t)
    h = heading(AR_RUN, t)
    return (p[0], p[1], 0.0), (h if h is not None else -90.0)


seg(ari, "goofy_running", 42.2, 51.6, in_place=True, loop=True, place=ari_run, blend=4)
# closing the door + dropping the bar (hands on the door edge / the bar)
AD = (DX - 0.55, DY + 0.55)
seg(ari, "breathing_idle", 51.6, 54.2, offset=(*AD, 0), facing=-100, in_place=True, loop=True, blend=4)
AW = (DX - 1.1, DY + 1.6)
seg(ari, "nervously_look_around", 54.2, 60.6, offset=(*AW, 0), facing=face_cam(AW, 56.0) - 25, in_place=True, loop=True, blend=8)
seg(ari, "breathing_idle", 60.6, 66.0, offset=(*AW, 0), facing=-80, in_place=True, loop=True, blend=8)

# --- Arian, turning (66–78): the same boy, dark veins, milky eyes
ariz = cast.spawn("arian", zombie=0.32, name="ArianZ")
dead_eyes(ariz)
AZ = (DX - 1.15, DY + 1.0)


def ariz_place(j):
    t = 65.0 + j / 24.0
    u = smooth(0.0, 1.0, (t - 74.7) / 0.6)
    c = cam_world(74.6)
    p = (lerp(AZ[0], c.x - 0.35 * (c.x - AZ[0]) / max(0.1, (c - Vector((*AZ, EYE))).length), u),
         lerp(AZ[1], c.y - 0.35 * (c.y - AZ[1]) / max(0.1, (c - Vector((*AZ, EYE))).length), u))
    return (p[0], p[1], 0.0), face_to(AZ, cam_world(70.0)) - 8


seg(ariz, "breathing_idle", 65.0, 78.0, in_place=True, loop=True, place=ariz_place, speed=0.7)

# --- Kazemi
kaz = cast.spawn("kazemi", zombie=0.75)
dead_eyes(kaz)
KC = (V.CHOP[0], V.CHOP[1] - 0.1)
seg(kaz, "double_dagger_stab", 0.0, 19.4, offset=(*KC, 0), facing=0.0, in_place=True, loop=True, speed=0.75)


def kaz_turn(j):
    t = 19.4 + j / 24.0
    u = smooth(0.0, 1.0, (t - 20.4) / 2.8)
    return (KC[0], KC[1], 0.0), lerp(0.0, face_cam(KC, 24.0) - 360 if face_cam(KC, 24.0) > 180 else face_cam(KC, 24.0), u)


seg(kaz, "breathing_idle", 19.4, 28.6, in_place=True, loop=True, place=kaz_turn, blend=10, speed=0.6)
KW = [(28.6, KC), (42.0, (1.0, 3.9)), (47.0, (0.8, -0.5))]


def kaz_walk(j):
    t = 28.6 + j / 24.0
    p = path(KW, t)
    return (p[0], p[1], 0.0), face_cam(p, min(t, 42.0))


seg(kaz, "walking_2", 28.6, 47.0, in_place=True, loop=True, place=kaz_walk, blend=10, speed=0.8)
axe_k = hatchet_obj("KazAxe")
hold(axe_k, kaz, T(0.0) + 1, T(47.0), along=-0.12)

# --- villagers: out of their doors, shuffling towards us; then after us to the barn
VILL = [("H_W", (-5.6, 4.5), "pitchfork"), ("H_E", (5.6, 6.0), "axe"), ("H_N1", (-3.4, 11.4), "spade"),
        ("H_N2", (4.6, 12.0), "hatchet"), ("H_E2", (5.6, -2.5), "axe")]
OPEN_AT = {"H_W": 29.2, "H_E": 30.4, "H_N1": 31.6, "H_N2": 32.4, "H_E2": 33.4}
TOOLS = {"pitchfork": pitchfork, "axe": lambda: hatchet_obj("Axe", 0.8), "spade": spade, "hatchet": lambda: hatchet_obj("Hatchet")}
vill = []
for i, (h, door, tool) in enumerate(VILL):
    v = cast.spawn_extra("passerby", i + 2, zombie=0.34)
    dead_eyes(v)
    t0 = OPEN_AT[h] + 0.6
    inside = Vector(door) + (Vector(door) - Vector((0.7, 3.0))).normalized() * -0.0
    goal = Vector((0.7, 3.0)) + (Vector(door) - Vector((0.7, 3.0))).normalized() * (3.2 + 0.4 * i)
    keys = [(t0, tuple(door)), (42.5, (goal.x, goal.y)), (49.0, (goal.x * 0.4 - 0.5, goal.y - 7.0))]

    def vp(j, keys=keys, t0=t0):
        t = t0 + j / 24.0
        p = path(keys, t)
        return (p[0], p[1], 0.0), face_cam(p, min(t, 42.5))
    seg(v, "walking_2", t0, 49.0, in_place=True, loop=True, place=vp, speed=0.75 + 0.05 * i, src_from=0.3 * i)
    tl = TOOLS[tool]()
    hold(tl, v, T(t0), T(49.0), along=(-0.35 if tool in ("pitchfork", "spade") else -0.15))
    vill.append((v, tl, t0))

# two of them at the barn door (seen as dark shapes through the gaps), pounding; then they walk away into the fog
POUND = [(DX + 0.75, DY - 0.5), (DX + 0.8, DY + 0.7)]
pounders = []
for i, p in enumerate(POUND):
    v, tl, _ = vill[i]
    seg(v, "punching_bag", 53.2, 60.6, offset=(*p, 0), facing=90.0, in_place=True, loop=True, speed=0.8, blend=4)

    def away(j, p=p, i=i):
        t = 60.6 + j / 24.0
        u = max(0.0, t - 61.6)
        q = (p[0] + 0.8 * u, p[1] - (0.55 if i else 0.35) * u)
        return (q[0], q[1], 0.0), (90.0 if t < 61.4 else -90.0 - (32 if i else 24))
    seg(v, "walking_2", 60.6, 66.0, in_place=True, loop=True, place=away, blend=12, speed=0.75)
    pounders.append(v)

# ---------------------------------------------------------------- doors, the bar, the bell
for h, t in OPEN_AT.items():
    hg = O["doors"][h]
    hg.rotation_euler = (0, 0, 0); hg.keyframe_insert("rotation_euler", index=2, frame=T(t - 0.1))
    hg.rotation_euler = (0, 0, math.radians(-14)); hg.keyframe_insert("rotation_euler", index=2, frame=T(t + 0.5))
    hg.rotation_euler = (0, 0, math.radians(-95)); hg.keyframe_insert("rotation_euler", index=2, frame=T(t + 2.2))
bd = O["barn_door"]
for t, a in ((0.0, 100), (52.3, 100), (52.95, 0)):
    bd.rotation_euler = (0, 0, math.radians(a)); bd.keyframe_insert("rotation_euler", index=2, frame=T(t))
rr = random.Random(3)
t = 54.2
while t < 60.3:                                      # the pounding: the door jumps against the bar
    bd.rotation_euler = (0, 0, math.radians(rr.uniform(1.0, 2.6))); bd.keyframe_insert("rotation_euler", index=2, frame=T(t))
    bd.rotation_euler = (0, 0, 0); bd.keyframe_insert("rotation_euler", index=2, frame=T(t) + 3)
    t += rr.uniform(0.32, 0.55)
bar = O["barn_bar"]
bar.rotation_mode = "XYZ"
BAR_UP = (DX - 0.75, DY + 1.25, 0.9)
for t, loc, rot in ((0.0, (DX - 0.35, DY + 2.2, 0.75), (0, 0, 0)), (52.95, (DX - 0.35, DY + 2.2, 0.75), (0, 0, 0)),
                    (53.35, (DX - 0.5, DY + 0.6, 1.45), (0, 0, 0)), (53.75, (DX - 0.12, DY, 1.22), (0, 0, 0))):
    bar.location = loc; bar.rotation_euler = rot
    bar.keyframe_insert("location", frame=T(t)); bar.keyframe_insert("rotation_euler", frame=T(t))
bar.location = (DX - 0.35, DY + 2.2, 0.75)
bar.rotation_euler = (math.radians(80), 0, 0)
bar.keyframe_insert("location", frame=T(0.0)); bar.keyframe_insert("rotation_euler", frame=T(0.0))
bar.keyframe_insert("location", frame=T(52.95)); bar.keyframe_insert("rotation_euler", frame=T(52.95))
A.hand(ari, "r", [(T(51.9), None), (T(52.35), Vector((DX + 0.9, DY - 0.4, 1.15))), (T(52.95), Vector((DX - 0.05, DY - 0.6, 1.15))),
                  (T(53.2), Vector((DX - 0.4, DY + 0.75, 1.4))), (T(53.75), Vector((DX - 0.18, DY + 0.5, 1.25))),
                  (T(54.1), None)], ease=4)
A.hand(ari, "l", [(T(52.6), None), (T(53.2), Vector((DX - 0.4, DY + 1.3, 1.4))), (T(53.75), Vector((DX - 0.18, DY + 1.1, 1.25))),
                  (T(54.1), None)], ease=4)
# Arian, turned: his left forearm up in front of his face, he stares at it
A.hand(ariz, "l", [(T(65.4), None), (T(66.2), Vector((AZ[0] + 0.08, AZ[1] - 0.42, 1.12))), (T(69.2), Vector((AZ[0] + 0.1, AZ[1] - 0.45, 1.16))),
                   (T(69.9), None)], ease=10)
bp = O["bell"]
for t0 in (1.5, 7.0, 60.8):
    for k, a in enumerate((0, 22, -18, 14, -10, 6, -3, 0)):
        bp.rotation_euler = (math.radians(a), 0, 0); bp.keyframe_insert("rotation_euler", index=0, frame=T(t0) + k * 9)

# ---------------------------------------------------------------- visibility, faces, looks
visible_parts(ari, [(0.0, 65.2)])
visible_parts(ariz, [(65.2, 78.5)])
visible_parts(kaz, [(0.0, 47.5)], extra=[axe_k] + list(axe_k.children))
for i, (v, tl, t0) in enumerate(vill):
    rng = [(t0 - 0.6, 49.5)] + ([(53.0, 66.0)] if i < 2 else [])
    visible_parts(v, rng)
    visible([tl] + list(tl.children), [(t0 - 0.6, 49.5)])
A.face(ari, F0, T(66.0), lambda f, t: dict(worry=(0.0 if t < 20 else 1.4 if t < 52 else 1.9), talking=talking("arian", t),
                                           smile=(0.8 if 5.0 < t < 11.5 else 0.0)))
A.face(ariz, T(65.0), F1, lambda f, t: dict(worry=(1.2 if t < 69.5 else 0.0), zombie=0.001, talking=talking("arian_z", t),
                                             smile=smooth(0.0, 0.7, (t - 70.0) / 1.5)))
A.face(kaz, F0, T(47.5), lambda f, t: dict(worry=0.0, zombie=0.001, talking=talking("kazemi", t) or (talking("villagers", t)),
                                           scream=(0.15 if t > 22 else 0.0)))
for v, tl, t0 in vill:
    A.face(v, T(t0 - 0.6), T(66.0), lambda f, t: dict(worry=0.0, zombie=0.001, talking=talking("villagers", t), scream=0.12))
A.look(ari, T(5.6), T(10.4), lambda f: cam_world((f - 1) / 24.0), weight=0.8)
A.look(ari, T(20.0), T(29.0), lambda f: Vector((*KC, 1.6)), weight=0.6)
A.look(ari, T(56.0), T(65.0), lambda f: cam_world((f - 1) / 24.0), weight=0.6)
A.look(ariz, T(65.8), T(69.4), lambda f: Vector((AZ[0] + 0.1, AZ[1] - 0.45, 1.16)), weight=0.9)
A.look(ariz, T(69.6), F1 - 10, lambda f: cam_world((f - 1) / 24.0), weight=0.9)
F.tilt_head(ariz, T(70.4), T(74.6), -18, -4, ease=24)
A.look(kaz, T(22.0), T(46.0), lambda f: cam_world((f - 1) / 24.0), weight=0.8)
for v, tl, t0 in vill:
    A.look(v, T(t0 + 0.5), T(48.0), lambda f: cam_world((f - 1) / 24.0), weight=0.6)

# ---------------------------------------------------------------- the camera
cam = F.POV("POV", lens=24)
cam.cam.data.clip_start = 0.03
for f in range(F0, F1 + 1):
    t = (f - 1) / 24.0
    p, yaw, pitch = cam_state(t)
    bz, br = bob(t)
    breath = 0.004 * math.sin(t * 2 * math.pi * (0.25 if t < 42 else 0.6))
    cam.key(f, p + Vector((0, 0, bz + breath)), yaw, pitch, roll=br)
F.linear(cam.rig)
cam.shake(F0, F1, amp_deg=0.35, freq=0.8, seed=4, pos=0.2)
cam.shake(T(22.0), T(42.0), amp_deg=0.25, freq=2.0, seed=7, pos=0.1)
cam.shake(T(42.2), T(51.6), amp_deg=1.6, freq=2.5, seed=9, pos=0.8)        # running
cam.shake(T(54.2), T(60.3), amp_deg=0.6, freq=3.0, seed=11, pos=0.3)       # the pounding
cam.shake(T(74.7), T(75.6), amp_deg=2.6, freq=3.0, seed=13, pos=0.8)       # he lunges
for t, ln in ((0.0, 24), (21.5, 24), (26.0, 34), (28.5, 24), (66.4, 24), (68.5, 30), (70.0, 30), (74.0, 36), (74.6, 30)):
    cam.cam.data.lens = ln; cam.cam.data.keyframe_insert("lens", frame=T(t))

# a cold slice of daylight from the broken plank onto Arian at the end
sl = F.light("SPOT", (DX + 0.4, DY - 0.2, 1.9), 0.0, (0.75, 0.8, 0.9), size=0.15, name="L_slice")
sl.data.spot_size = math.radians(30); sl.data.spot_blend = 0.6
dd = Vector((AZ[0], AZ[1], 1.4)) - sl.location
sl.rotation_euler = dd.to_track_quat("-Z", "Y").to_euler()
for t, e in ((0.0, 0.0), (65.2, 0.0), (65.3, 60.0)):
    sl.data.energy = e; sl.data.keyframe_insert("energy", frame=T(t))
for fc in F.fcurves(sl.data):
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT"

# ---------------------------------------------------------------- light + exposure (the barn is darker; black at the end)
vs = sc.view_settings
for t, e in ((0.0, -0.6), (0.6, 0.0), (50.4, 0.0), (51.6, 0.7), (75.5, 0.7), (75.6, -12.0), (78.0, -12.0)):
    vs.exposure = e; vs.keyframe_insert("exposure", frame=T(t))

STILLS = [T(3.0), T(9.0), T(16.0), T(25.0), T(33.0), T(38.0), T(44.0), T(48.0), T(52.6), T(57.0), T(63.0), T(67.5), T(72.5)]
F.run(sc, "film", STILLS)
