"""«باران» (Acid Rain) — 66 s story, vertical 1080x1920, POV = Arin's eyes from the first frame to the last.
(The 4 s hook at the start of the film is a copy of story frames 49.5–53.5 s, made in post.)

    blender/cast/bpy.sh blender/acid_rain/film.py test     # 432x768 EEVEE stills every PREV_STEP frames
    blender/cast/bpy.sh blender/acid_rain/film.py final    # 1080x1920 Cycles, frames PREV_START..PREV_END

Cast: Arin = "arian" (the POV body), Lena = "mahsa", shopkeeper = "rezaei", passers-by from spawn_extra.
Rule of the rain (keeps the story consistent): a drop on skin bruises it blue-black and the bruise creeps on;
seconds fully in the rain = the body turns to ash and crumbles. Under the shop's awning it is dry.
Beats (story seconds):
  0–9    walk up the east sidewalk; Lena carries her white rabbit; the sky turns yellow-green
  9–11   they stop; the first drop sizzles on the bonnet of a parked car
  11–16  a man crossing the road is caught: grey ash, crumbles into powder
  16–19  Arin grabs Lena's arm, they run under the awning into the shop with the others
  20–26  the rabbit jumps out, dashes across the rain strip under the parked car; Lena runs after it, kneels at
         the awning's edge, reaches under the car — only her hand is in the rain; she screams, holds the rabbit
  26–31  the shopkeeper presses the red button: the shutter comes down; Arin: «خواهرم بیرونه!», pushed back
  31–38  through the mesh window: Lena runs to the shutter, bangs, presses her bruised hand on the mesh
  38–52  she begs; the bruise creeps up her wrist; the woman: «شاید واگیر داشته باشه!»; Arin's hand to the button;
         the shopkeeper grips his wrist
  52–66  rain on the shutter; «تو قول داده بودی…»; the rabbit peeks out; his finger closes in on the button — freeze
"""
import bpy, sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__))
ZC = os.path.join(HERE, "..", "zombie_center")
sys.path[:0] = [HERE, ZC, os.path.join(ZC, "sets")]
from mathutils import Vector, Matrix, Quaternion
MODE = sys.argv[-1] if sys.argv[-1] in ("test", "final", "build", "probe") else "test"
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
import set_street as S, fx, cast, mocap, motion_qc as Q, perform as A, footlock, pov_cam
FPS = 24
T = lambda s: 1 + int(round(s * FPS))
F0, F1 = 1, T(66.0)
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start, sc.frame_end = F0, F1
MOCAP = os.path.join(HERE, "..", "mocap")
clip = {k: mocap.load(os.path.join(MOCAP, k + ".fbx")) for k in (
    "walking_3", "pistol_walk", "breathing_idle", "looking_around", "jog_in_circle", "terrified", "walking",
    "kneeling_idle", "hands_forward_gesture", "walking_backwards", "nervously_look_around", "punching_bag")}

# ---------------------------------------------------------------- set
R = S.build()
FL = S.FL
S.set_storm(sc, T(7.0), T(10.5), R["sun"])
AW = S.AWN
holes = [(AW["x0"], AW["x1"] + 0.5, AW["y0"], AW["y1"], -1, AW["z_edge"] + 0.3),
         (S.STOP["x0"] - 0.3, S.STOP["x1"] + 0.3, S.STOP["y0"] - 0.25, S.STOP["y1"] + 0.25, -1, S.STOP["h"]),
         (2.5, 4.3, -1.55, 2.95, -1, 1.3)]                        # under the parked car [0]
rain_k = [(T(9.4), 0.0), (T(10.0), 0.02), (T(11.2), 0.35), (T(13.0), 1.0), (T(33.0), 1.0), (T(36.0), 0.55), (T(66.0), 0.6)]
RAIN = fx.rain((-4.5, 9.0, -18, 14), holes, rain_k, n=60000)
SIZZ = fx.sizzle((-4.5, 9.0, -12, 10), holes, rain_k)
HEAVY = []
for o in (RAIN, SIZZ):
    for m in o.modifiers:
        m.show_viewport = False; HEAVY.append(m)


def path_fn(pts, speed):
    segs = [(a, b, (b - a).length) for a, b in zip(pts, pts[1:])]
    total = sum(l for _, _, l in segs)

    def at(j):
        d = min(total, j * speed / FPS)
        for a, b, l in segs:
            if d <= l or (a, b, l) == segs[-1]:
                u = d / l if l else 0.0
                p = a.lerp(b, min(1.0, u)); v = b - a
                return p, math.degrees(math.atan2(-v.x, v.y)), d >= total
            d -= l
    return at, total


def _prev_facing(ch, f0):
    """Facing (deg) the rig had on the frame before f0 (None at the start)."""
    if f0 <= F0 or not ch.rig.animation_data:
        return None
    sc.frame_set(f0 - 1)
    return math.degrees(ch.rig.rotation_euler.z) - 180.0


def _unwrap(a, ref):
    if ref is None:
        return a
    while a - ref > 180: a -= 360
    while a - ref < -180: a += 360
    return a


def _turn_frames(d):
    return int(min(22, max(6, abs(d) / 7.0)))        # ≈ 170°/s: a real person turning on the spot


def along(ch, c, f0, pts, speed, blend=6, spd=1.0, turn=0.0):
    fn, L = path_fn([Vector(p) for p in pts], speed)
    n = int(math.ceil(L / speed * FPS))
    prev = _prev_facing(ch, f0)
    h0 = _unwrap(fn(0)[1] + turn, prev)
    tf = _turn_frames(h0 - prev) if prev is not None else 0

    def place(j):
        p, h, d = fn(j)
        h = _unwrap(h + turn, h0)
        if prev is not None and j < tf:               # turn into the path instead of snapping
            u = (j + 1) / (tf + 1); u = u * u * (3 - 2 * u)
            h = prev + (h - prev) * u
        return (p.x, p.y, 0.0), h
    mocap.apply(ch, clip[c], start=f0, length=n, in_place=True, loop=True, speed=spd, blend=blend, place=place)
    return f0 + n


def stay(ch, c, f0, f1, pos, facing, blend=8, spd=1.0, src_from=0.0):
    prev = _prev_facing(ch, f0)
    facing = _unwrap(facing, prev)
    mocap.apply(ch, clip[c], start=f0, length=f1 - f0 + 1, offset=(pos[0], pos[1], 0.0), facing=facing,
                in_place=True, loop=True, blend=blend, speed=spd, src_from=src_from)
    rig = ch.rig
    if prev is not None and abs(facing - prev) > 1.0:  # turn on the spot over a few frames, not in one
        tf = min(_turn_frames(facing - prev), max(1, f1 - f0))
        rig.rotation_euler.z = math.radians(prev + 180.0); rig.keyframe_insert("rotation_euler", index=2, frame=f0)
        rig.rotation_euler.z = math.radians(facing + 180.0); rig.keyframe_insert("rotation_euler", index=2, frame=f0 + tf)
    rig.rotation_euler.z = math.radians(facing + 180.0); rig.keyframe_insert("rotation_euler", index=2, frame=f1)
    rig.location = (pos[0], pos[1], 0.0)
    for i in range(3):                                # hold the place to the end (no drift into the next segment)
        rig.keyframe_insert("location", index=i, frame=f1)


def bone(ch, name, f=None):
    if f is not None:
        sc.frame_set(f)
    return ch.rig.matrix_world @ ch.rig.pose.bones[name].head


def eyes(ch, f):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); e = ch.parts["Eyes"][0]
    me = e.evaluated_get(dg).to_mesh()
    c = sum((e.matrix_world @ v.co for v in me.vertices), Vector()) / len(me.vertices)
    e.evaluated_get(dg).to_mesh_clear()
    return c


# ---------------------------------------------------------------- cast
arin = cast.spawn("arian")
lena = cast.spawn("mahsa")
keeper = cast.spawn("rezaei")
man = cast.spawn_extra("passerby", 3)                # the man caught in the road
woman = cast.spawn_extra("passerby", 4)              # «شاید واگیر داشته باشه!»
extra_a = cast.spawn_extra("passerby", 6)
extra_b = cast.spawn_extra("passerby", 9)
rabbit = fx.rabbit()
rabbit.scale = (0.85, 0.85, 0.85)

# ---- Arin (POV): walk, stop, look, run into the shop, stand at the door / the mesh window
AW0 = Vector((6.55, -15.8, 0)); AW1 = Vector((6.55, -5.2, 0))
a_walk_end = along(arin, "walking_3", F0, [AW0, AW1], 1.18)
stay(arin, "looking_around", a_walk_end, T(10.4) - 1, AW1, 0.0, spd=0.6)
A_AWN = Vector((7.25, -2.3, 0))                                                           # under the awning (dry)
a_awn = along(arin, "jog_in_circle", T(10.4), [AW1, A_AWN], 3.0, spd=1.05)
stay(arin, "nervously_look_around", a_awn, T(16.2) - 1, A_AWN, 85.0, spd=0.5)           # watching the road (-X)
A_DOOR = Vector((10.05, -0.75, 0))
a_run_end = along(arin, "jog_in_circle", T(16.2), [A_AWN, Vector((8.9, -1.0, 0)), A_DOOR], 2.6, spd=0.95)
stay(arin, "breathing_idle", a_run_end, T(26.5) - 1, A_DOOR, 90.0)                     # facing -X: out of the door
A_BACK = Vector((10.12, -0.2, 0))
stay(arin, "breathing_idle", T(26.5), T(27.45), A_DOOR, 178.0, blend=8)                # turns to the shopkeeper (-Y)
a_back = along(arin, "walking_backwards", T(27.45) + 1, [A_DOOR, A_BACK], 0.5, blend=6, turn=180.0)   # pushed back, facing him
stay(arin, "breathing_idle", a_back, T(31.0) - 1, A_BACK, 95.0, blend=8)                # turns to the shutter coming down
A_MESH = Vector((10.02, -1.62, 0))                                                          # mesh window + button in one view, button in reach
a_step = along(arin, "walking", T(31.0), [A_BACK, A_MESH], 0.8, blend=8)
stay(arin, "breathing_idle", a_step, T(43.6) - 1, A_MESH, 90.0, spd=0.8)
stay(arin, "breathing_idle", T(43.6), T(46.1) - 1, A_MESH, -29.0, spd=0.8)              # turns to the woman («واگیر داره!»)
stay(arin, "breathing_idle", T(46.1), T(48.1) - 1, A_MESH, -131.0, spd=0.8)             # to the shopkeeper
stay(arin, "breathing_idle", T(48.1), F1, A_MESH, 90.0, spd=0.8)                        # back to the window and the button

# ---- Lena: walks with the rabbit, stops, runs in, runs after the rabbit, kneels at the awning edge, comes to the shutter
LW0 = Vector((5.75, -15.4, 0)); LW1 = Vector((5.75, -4.8, 0))
l_walk_end = along(lena, "pistol_walk", F0, [LW0, LW1], 1.18, spd=1.0)
stay(lena, "breathing_idle", l_walk_end, T(10.45) - 1, LW1, 0.0)
L_AWN = Vector((6.55, -1.55, 0))
l_awn = along(lena, "jog_in_circle", T(10.45), [LW1, L_AWN], 3.0, spd=1.05)
stay(lena, "breathing_idle", l_awn, T(16.4) - 1, L_AWN, 85.0)
L_IN = Vector((10.0, 0.45, 0))
l_run_end = along(lena, "jog_in_circle", T(16.4), [L_AWN, Vector((8.9, 0.2, 0)), L_IN], 2.6, spd=0.95)
stay(lena, "breathing_idle", l_run_end, T(21.1) - 1, L_IN, 90.0)
L_EDGE = Vector((5.62, 0.75, 0))                                                          # kneels at the awning's edge
l_out_end = along(lena, "jog_in_circle", T(21.1), [L_IN, Vector((7.6, 0.7, 0)), L_EDGE], 3.6, spd=1.15)
stay(lena, "kneeling_idle", l_out_end, T(31.4) + 17, L_EDGE, 90.0, blend=10)
L_SHUT = Vector((8.72, -1.1, 0))                                                         # outside, at the mesh window
l_back_end = along(lena, "walking", T(31.4) + 18, [L_EDGE, Vector((7.4, -0.6, 0)), L_SHUT], 1.25, blend=10)
stay(lena, "punching_bag", l_back_end, T(38.4), L_SHUT, -90.0, blend=6, spd=0.7)          # bangs on the shutter
stay(lena, "breathing_idle", T(38.4) + 1, F1, L_SHUT, -90.0, blend=10, spd=0.7)

# ---- the shopkeeper: by the button inside; presses it, pushes Arin back, later grips Arin's wrist
K_POS = Vector((9.85, -2.05, 0))
stay(keeper, "nervously_look_around", F0, T(25.4), Vector((11.3, -1.6, 0)), 135.0)
k_end = along(keeper, "walking", T(25.4) + 1, [Vector((11.3, -1.6, 0)), K_POS], 1.6, blend=8)
stay(keeper, "breathing_idle", k_end, T(26.9) - 1, K_POS, 70.0)                       # presses the button (26.25 s)
K_PUSH = Vector((10.1, -1.32, 0)); K_WAIT = Vector((10.45, -2.1, 0)); K_GRIP = Vector((9.85, -2.2, 0))
k1 = along(keeper, "walking", T(26.9), [K_POS, Vector((10.1, -1.55, 0)), K_PUSH], 0.8, blend=6)   # keeps ~0.6 m from Arin as he backs off
stay(keeper, "hands_forward_gesture", k1, T(29.2), K_PUSH, 0.0, spd=1.3)                 # pushes Arin back
k2 = along(keeper, "walking", T(29.2) + 1, [K_PUSH, K_WAIT], 1.0, blend=8)
stay(keeper, "breathing_idle", k2, T(49.6) - 1, K_WAIT, 45.0, spd=0.8)
k3 = along(keeper, "walking", T(49.6), [K_WAIT, K_GRIP], 0.8, blend=8)                  # steps in to stop his hand
stay(keeper, "breathing_idle", k3, F1, K_GRIP, 90.0, spd=0.8)

# ---- the woman and a man run in from the north and stay inside; another man runs past
# (both were standing under the awning when it started: dry) — they run in first
stay(woman, "terrified", F0, T(13.8) - 1, Vector((7.3, 2.3, 0)), -110.0, spd=0.6)
w_end = along(woman, "jog_in_circle", T(13.8), [Vector((7.3, 2.3, 0)), Vector((11.3, 0.9, 0))], 2.8, spd=1.0)
stay(woman, "terrified", w_end, F1, Vector((11.3, 0.9, 0)), 110.0, spd=0.8)
stay(extra_a, "nervously_look_around", F0, T(14.6) - 1, Vector((7.6, -2.7, 0)), -100.0, spd=0.6)
x_end = along(extra_a, "jog_in_circle", T(14.6), [Vector((7.6, -2.7, 0)), Vector((11.9, -0.6, 0))], 2.8, spd=1.0)
stay(extra_a, "nervously_look_around", x_end, F1, Vector((11.9, -0.6, 0)), 95.0, spd=0.8)
stay(extra_b, "nervously_look_around", F0, F1, Vector((12.6, 1.3, 0)), 100.0, spd=0.7)     # a customer inside

# ---- the man in the road: walks across, stops, terror, frozen while he turns to ash and crumbles
M0 = Vector((-3.6, -2.4, 0)); M1 = Vector((0.2, -2.0, 0))
m_end = along(man, "walking", T(7.6), [M0, M1], 1.05)
stay(man, "breathing_idle", F0, T(7.6) - 1, M0, -80.0)
stay(man, "terrified", m_end, T(13.0), M1, -60.0, blend=6, spd=1.2)
stay(man, "terrified", T(13.0) + 1, F1, M1, -60.0, blend=0, spd=0.0001, src_from=2.0)    # frozen
man_top, pile = fx.dissolve(man, T(12.0), T(13.2), T(16.0), ground=0.0)
for o in [man.body] + list(man.parts.get("Clothes", [])):
    m = o.modifiers.get("dust")
    if m:
        m.show_viewport = False; HEAVY.append(m)
pile.location = (M1.x, M1.y, 0.0); pile.scale = (0.001, 0.001, 0.001); pile.keyframe_insert("scale", frame=T(13.4))
pile.scale = (1.0, 1.0, 1.0); pile.keyframe_insert("scale", frame=T(16.2))

# ---------------------------------------------------------------- feet on the ground
for ch in (arin, lena, keeper, woman, extra_a, extra_b):
    Q.ground(ch, F0, F1, floor=FL)
Q.ground(man, F0, T(13.0), floor=0.0)

# ---------------------------------------------------------------- the rabbit + Lena's hands
CHEST = lambda f: bone(lena, "spine_03", f)


def lena_fwd(f):
    sc.frame_set(f)
    m = lena.rig.matrix_world @ lena.rig.pose.bones["spine_03"].matrix
    v = m.to_3x3() @ Vector((0, 0, 1)); v.z = 0
    return v.normalized() if v.length > 1e-4 else Vector((0, 1, 0))


# in her arms (0 – 20.4 s): in front of her chest, nose forward
hold = {}
for f in range(F0, T(20.45) + 1, 2):
    c = CHEST(f); fw = lena_fwd(f)
    hold[f] = c + fw * 0.2 + Vector((0, 0, -0.08))
rabbit.rotation_mode = "XYZ"
for f, p in hold.items():
    fw = lena_fwd(f)
    rabbit.location = p - Vector((0, 0, 0.08)); rabbit.rotation_euler = (0, 0, math.atan2(-fw.x, fw.y))
    rabbit.keyframe_insert("location", frame=f); rabbit.keyframe_insert("rotation_euler", frame=f)
for side, sx in (("l", -1), ("r", 1)):
    keys = []
    for f, p in hold.items():
        fw = lena_fwd(f); rt = fw.cross(Vector((0, 0, 1))).normalized()
        keys.append((f, p + rt * (0.09 * sx) + Vector((0, 0, -0.02))))
    A.hand(lena, side, keys + [(T(20.9), None)], ease=6)

# the jump and the dash (20.45 – 22.3 s): hops out under the awning, across the rain strip, under the parked car
hops = [(T(20.45), hold[max(k for k in hold)]), (T(20.75), Vector((9.55, 0.65, FL))), (T(21.05), Vector((8.5, 0.75, FL))),
        (T(21.35), Vector((7.4, 0.8, FL))), (T(21.65), Vector((6.3, 0.75, FL))), (T(21.95), Vector((5.15, 0.72, FL))),
        (T(22.15), Vector((4.25, 0.7, 0.0))), (T(22.35), Vector((3.65, 0.7, 0.0)))]
for (fa, pa), (fb, pb) in zip(hops, hops[1:]):
    for f in range(fa, fb + 1):
        u = (f - fa) / max(1, fb - fa)
        p = pa.lerp(pb, u); p.z += math.sin(math.pi * u) * 0.22
        rabbit.location = p; rabbit.rotation_euler = (0, 0, math.radians(90))
        rabbit.keyframe_insert("location", frame=f); rabbit.keyframe_insert("rotation_euler", frame=f)
RB = Vector((3.65, 0.7, 0.0))
for f in (T(22.4), T(24.9)):
    rabbit.location = RB; rabbit.keyframe_insert("location", frame=f)
# Lena's right hand reaches under the car (out from under the awning: in the rain), grabs it, pulls it in
sc.frame_set(T(23.5))
REACH = Vector((4.25, 0.72, 0.25))
A.hand(lena, "r", [(T(23.3), None), (T(24.0), REACH + Vector((0.35, 0, 0.1))), (T(24.6), REACH), (T(25.0), REACH + Vector((0.05, 0, 0.02))),
                   (T(25.7), Vector((5.35, 0.75, 0.75))), (T(26.2), None)], ease=6)
fx.veins(lena, "r", [(T(24.55), -1.0), (T(24.75), -0.12), (T(25.3), 0.0), (T(31.0), 0.035), (T(40.0), 0.07),
                     (T(46.0), 0.11), (T(56.0), 0.15), (T(66.0), 0.18)])
# from 25.0 s the rabbit is in her hands, then held against her chest (left arm) for the rest
for f in range(T(25.0), T(25.9) + 1):                 # in her right hand while she pulls it in
    rabbit.location = bone(lena, "hand_r", f) + Vector((0, 0, -0.08)); rabbit.keyframe_insert("location", frame=f)
hold2 = {}
for f in range(T(25.9), F1 + 1, 2):
    c = CHEST(f); fw = lena_fwd(f)
    hold2[f] = c + fw * 0.15 + Vector((0, 0, -0.12))
for f, p in hold2.items():
    fw = lena_fwd(f)
    peek = 0.0
    if f >= T(60.0):
        peek = min(1.0, (f - T(60.0)) / 30.0) * 0.07             # the rabbit lifts its head to the mesh
    p = p.copy(); p.x = min(p.x, S.SHOP["x"] - 0.16)                 # never through the closed shutter
    rabbit.location = p + Vector((0, 0, peek)); rabbit.rotation_euler = (math.radians(-60 + 25 * peek / 0.07), 0, math.atan2(-fw.x, fw.y))
    rabbit.keyframe_insert("location", frame=f); rabbit.keyframe_insert("rotation_euler", frame=f)
A.hand(lena, "l", [(T(25.8), None)] + [(f, p + lena_fwd(f).cross(Vector((0, 0, 1))).normalized() * -0.06 + Vector((0, 0, -0.03)))
                                       for f, p in hold2.items()], ease=8)
# at the shutter: her bruised right hand pressed flat on the mesh window (from 38.6 s)
MESH = Vector((S.SHOP["x"] + 0.12, S.WIN["y"] - 0.02, S.WIN["z"]))
A.hand(lena, "r", [(T(38.4), None), (T(38.9), MESH + Vector((-0.06, -0.12, -0.07))), (T(56.0), MESH + Vector((-0.06, -0.13, -0.08))),
                   (T(66.0), MESH + Vector((-0.06, -0.125, -0.075)))], ease=8)
A.look(lena, T(37.0), F1, lambda f: eyes(arin, f) if False else Vector((S.SHOP["x"] + 0.8, S.WIN["y"], S.WIN["z"] + 0.15)), weight=0.6)
A.look(lena, T(23.2), T(25.6), lambda f: REACH, weight=0.7)

# ---------------------------------------------------------------- the shutter, the button, the hands on it
sh = R["shutter"]
S.shutter_keys(sh, [(F0, 1.0), (T(26.3), 1.0), (T(30.4), 0.0)])
BTN = Vector(S.BUTTON) + Vector((0.03, 0.0, 0.04))                # face of the red button
A.hand(keeper, "r", [(T(25.8), None), (T(26.25), BTN + Vector((0.02, 0, 0))), (T(26.6), BTN + Vector((0.06, 0, 0))), (T(27.0), None)], ease=6)
# Arin: reaches after Lena (misses her sleeve), later his right hand to the red button, the keeper grips his wrist
sc.frame_set(T(21.3))
A.hand(arin, "l", [(T(21.05), None), (T(21.45), bone(lena, "upperarm_r", T(21.45)) + Vector((0, 0, -0.05))),
                   (T(21.9), Vector((8.9, -0.3, 1.25))), (T(22.4), None)], ease=4)
A.hand(arin, "l", [(T(48.4), None), (T(49.6), BTN + Vector((0.09, 0.0, 0.0))), (T(56.0), BTN + Vector((0.08, 0.0, 0.01))),
                   (T(62.0), BTN + Vector((0.075, 0.0, 0.0))), (T(65.4), BTN + Vector((0.035, 0.0, 0.0))),
                   (F1, BTN + Vector((0.033, 0.0, 0.0)))], ease=10)
# the keeper's hand on Arin's wrist (follows it)
grip_keys = [(T(50.4), None)]
for f in range(T(50.9), F1 + 1, 3):
    grip_keys.append((f, bone(arin, "hand_l", f) + Vector((0.11, -0.03, 0.035))))   # on top of his forearm, in view
A.hand(keeper, "r", grip_keys, ease=8)
A.curl(keeper, "r", T(50.9), F1, amt=0.6, thumb=0.35, ease=10)        # his fingers close round Arin's forearm
A.curl(arin, "l", T(49.4), F1, amt=0.35, thumb=0.2, ease=10)           # a relaxed hand on the button, not the clip's splayed fingers
# the keeper pushes Arin back (27.6–28.6 s): his right hand to Arin's chest
A.hand(keeper, "r", [(T(27.4), None), (T(28.0), bone(arin, "spine_03", T(28.0)) + Vector((0.0, -0.13, 0.05))), (T(28.6), None)], ease=4)

grab = [(T(10.2), None)] + [(f, bone(lena, "upperarm_r", f) + Vector((0.04, 0, -0.08))) for f in range(T(10.45), T(11.3), 2)] + [(T(11.6), None)]
A.hand(arin, "l", grab, ease=5)

# ---------------------------------------------------------------- faces (no voices in the film; the user records them)
A.face(lena, F0, F1, lambda f, t: dict(smile=(0.6 if t < 7.5 else 0.0), worry=(0.0 if t < 8.5 else (1.2 if t < 24.6 else 2.0)),
                                       scream=(0.9 if 24.8 <= t < 25.6 else 0.0)))
A.face(keeper, F0, F1, lambda f, t: dict(worry=(0.6 if t < 25 else 1.4)))
A.face(woman, F0, F1, lambda f, t: dict(worry=2.0, scream=(0.5 if 43.8 <= t < 45.5 else 0.0)))
A.face(man, F0, F1, lambda f, t: dict(worry=(0.0 if t < 11 else 2.0), scream=(0.8 if 11.6 <= t < 13 else 0.0)))
for ch in (extra_a, extra_b):
    A.face(ch, F0, F1, lambda f, t: dict(worry=(0.3 if t < 9 else 1.6)))

# ---------------------------------------------------------------- the first drop on the bonnet (9.9 s)
car1 = R["cars"][1]
spot_m = P_m = bpy.data.materials.new("MAT_AcidSpot"); spot_m.use_nodes = True
bs = spot_m.node_tree.nodes["Principled BSDF"]; bs.inputs["Base Color"].default_value = (0.02, 0.02, 0.015, 1)
bs.inputs["Emission Color"].default_value = (0.6, 0.9, 0.2, 1); bs.inputs["Emission Strength"].default_value = 0.4
bpy.ops.mesh.primitive_circle_add(vertices=24, radius=0.06, fill_type="NGON", location=(car1.location.x + 0.15, car1.location.y + 1.65, 0.875))
spot = bpy.context.object; spot.name = "FX_BonnetSpot"; spot.data.materials.append(spot_m)
spot.scale = (0.01, 0.01, 1); spot.keyframe_insert("scale", frame=T(9.85))
spot.scale = (1.0, 1.3, 1); spot.keyframe_insert("scale", frame=T(10.6))
BONNET = spot.location.copy()

# ---------------------------------------------------------------- POV gaze (Arin's eyes)
_b = lambda ch, b, dz=0.0: (lambda f: (ch.rig.matrix_world @ ch.rig.pose.bones[b].head) + Vector((0, 0, dz)))
lena_face = _b(lena, "head", 0.06)
GAZE = [(F0, "ahead"), (T(2.4), lena_face, 14), (T(3.3), lambda f: rabbit.matrix_world.translation + Vector((0, 0, 0.12)), 12),
        (T(5.6), "ahead", 16), (T(7.6), Vector((2.0, 4.0, 16.0)), 24),                 # looks up at the sky turning green
        (T(9.7), BONNET, 8), (T(10.35), "ahead", 6), (T(11.3), _b(man, "head", 0.05), 12), (T(13.6), lambda f: Vector((M1.x, M1.y, 0.6)), 16),
        (T(15.8), lena_face, 8), (T(16.6), "ahead", 6), (T(19.2), Vector((4.0, 0.0, 1.0)), 14),     # out of the door
        (T(20.5), lambda f: rabbit.matrix_world.translation + Vector((0, 0, 0.1)), 6),
        (T(21.4), lena_face, 8), (T(23.2), _b(lena, "hand_r"), 10), (T(25.4), lena_face, 10),
        (T(26.6), _b(keeper, "head", 0.05), 8), (T(28.8), Vector((7.0, 0.5, 1.0)), 12),        # the shutter coming down
        (T(31.2), lambda f: Vector((S.SHOP["x"] - 2.0, S.WIN["y"] + 0.3, S.WIN["z"] - 0.2)), 16),  # through the mesh: Lena outside
        (T(37.6), _b(lena, "head", 0.06), 14), (T(41.4), lambda f: MESH + Vector((-0.1, 0.0, -0.02)), 14),
        (T(43.8), _b(woman, "head", 0.05), 10), (T(46.3), _b(keeper, "head", 0.05), 10),
        (T(48.3), BTN + Vector((0.02, 0.12, 0.08)), 16),                                       # his hand going to the red button
        (T(52.0), _b(lena, "head", 0.06), 18), (T(60.0), lambda f: rabbit.matrix_world.translation + Vector((0, 0, 0.1)), 16),
        (T(62.0), BTN + Vector((0.07, 0.07, 0.0)), 20)]                                        # back to the button
for m in HEAVY:                                   # effects back on for the render
    m.show_viewport = True
OUT = os.path.join(HERE, "out", "film"); os.makedirs(OUT, exist_ok=True)
os.environ["ZC_POV"] = "1"
OUT = pov_cam.hook(sc, arin, OUT, f0=F0, f1=F1, gaze=GAZE, max_turn=55, lens=18)
sc.camera.data.sensor_fit = "VERTICAL"; sc.camera.data.sensor_height = 30

# ---------------------------------------------------------------- render
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"; sc.view_settings.exposure = 0.3
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
json.dump(dict(F0=F0, F1=F1, FPS=FPS), open(os.path.join(HERE, "out", "events.json"), "w"))
if MODE == "probe":
    import mathutils
    for x in os.environ.get("PROBE_LIST", "").split(","):
        if not x: continue
        f = T(float(x)); sc.frame_set(f); cam = sc.camera
        fw = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        dg = bpy.context.evaluated_depsgraph_get()
        o = cam.matrix_world.translation
        hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, o + fw * 0.08, fw, distance=60)
        print("PROBE", x, "cam", tuple(round(v, 2) for v in o), "fwd", tuple(round(v, 2) for v in fw),
              "hit", ob.name if hit else None, round((loc - o).length, 2) if hit else None,
              "arin_rz", round(math.degrees(arin.rig.rotation_euler.z) - 180, 1),
              "keeper", tuple(round(v, 2) for v in bone(keeper, "head")), "shutter_z", round(sh.location.z, 2))
        from bpy_extras.object_utils import world_to_camera_view as w2c
        for nm, pt in (("BTN", BTN), ("handL", bone(arin, "hand_l")), ("MESH", MESH), ("kHandR", bone(keeper, "hand_r")),
                       ("lenaHead", bone(lena, "head")), ("rabbit", rabbit.matrix_world.translation)):
            v = w2c(sc, cam, pt); print("   ", nm, tuple(round(c, 2) for c in pt), "view", tuple(round(c, 2) for c in v))
        print("    arin_head", tuple(round(v, 2) for v in bone(arin, "head")))
    sys.exit(0)
if MODE == "test":
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 6
    sc.render.resolution_x, sc.render.resolution_y = 432, 768
    step = int(os.environ.get("PREV_STEP", 48))
    a = int(os.environ.get("PREV_START", F0)); b = int(os.environ.get("PREV_END", F1))
    frs = [T(float(x)) for x in os.environ["PREV_LIST"].split(",")] if os.environ.get("PREV_LIST") else range(a, b + 1, step)
    for f in frs:
        sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f"t_{f:04d}.png"); bpy.ops.render.render(write_still=True)
if MODE == "final":
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("FINAL_SAMPLES", 32)); sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6; sc.render.use_motion_blur = False
    sc.frame_start = int(os.environ.get("PREV_START", F0)); sc.frame_end = int(os.environ.get("PREV_END", F1))
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = os.path.join(OUT, "f_")
    bpy.ops.render.render(animation=True)
if MODE == "build":                                # save once; render.py renders frame ranges from it (chain.sh)
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("FINAL_SAMPLES", 32)); sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6; sc.render.use_motion_blur = False
    sc.frame_start, sc.frame_end = F0, F1
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "acid.blend"))
    print("BUILD_SAVED")
