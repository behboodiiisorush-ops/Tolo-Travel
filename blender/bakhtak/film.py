"""«بختک» — the whole film in one script (POV = Mohammad, in his bed), 0–70 s.

    ../cast/bpy.sh bakhtak/film.py still 30,400,850        -> test/film_f####.png
    PREV_START=a PREV_END=b ../cast/bpy.sh bakhtak/film.py final   -> frames/f_####.png
A  0–16   Mom in the doorway: «رو به در نخواب… بختک میاد». He laughs: «خرافاته!». She switches the light off, goes.
          He lies back, still laughing: «بختک‌خان… شب بخیر!»
B 16–31   eyes open: the clock says 03:00. He can't move (sleep paralysis). In the corner by the wardrobe stands
          something very tall and thin. «خرافاته… خرافاته…». Blink: the corner is empty.
C 31–44   it lies flat on the ceiling, face down, and glides until it is right above his face. In mom's voice:
          «محمد… بیدار شو…»
D 44–58   the light snaps on, he sits up: mom at the door, «داشتی جیغ می‌زدی… بخواب». He laughs it off. She switches
          the light off and backs into the dark hall. He lies back: long scratch marks on the ceiling above his bed.
E 58–70   the real mom, sleepy, from her room down the hall: «با کی حرف می‌زدی؟ من تازه بیدار شدم…». He turns to the
          door: "mom" still stands there in the dark — far too tall, her head at the top of the door frame, smiling.
The creature never walks: it stands, or lies on the ceiling and glides.
"""
import bpy, os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bk as F
import room
from mathutils import Vector, Euler, Matrix

sc = F.reset()
F0, F1 = 1, F.T(70.0) - 1
sc.frame_start, sc.frame_end = F0, F1
F.world_hdri("moonless_golf", strength=0.03, tint=(0.7, 0.8, 1.0))
O = room.build()

import cast, mocap, perform as A

T = F.T
LINES = __import__("captions").LINES


def smooth(a, b, u):
    u = max(0.0, min(1.0, u))
    u = u * u * (3 - 2 * u)
    return a + (b - a) * u


def talking(who, t):
    return any(a <= t <= b for a, b, w, _ in LINES if w == who)


# ---------------------------------------------------------------- the POV path: (t, eye position, yaw, pitch)
HALF = (2.2, 3.6, 1.04)        # propped up against the headboard
LIE = (2.2, 3.72, 0.8)         # head on the pillow
SIT = (2.2, 3.35, 1.12)        # sat bolt upright
CAM = [
    (0.0, HALF, 170, 7), (4.8, HALF, 171, 6), (9.6, HALF, 170, 6), (10.8, HALF, 166, 7), (11.3, HALF, 160, 5),
    (11.8, HALF, 165, 4), (12.4, HALF, 172, 8), (13.4, LIE, 182, 60), (15.5, LIE, 184, 64),
    # B: (eyes shut 15.6–16.8) the clock, then he can't move
    (16.7, LIE, 80, -12), (19.0, LIE, 82, -12), (19.9, LIE, 118, 2), (20.8, LIE, 186, 15), (22.6, LIE, 189, 16),
    (23.8, LIE, 193, 20), (26.0, LIE, 194, 21), (28.4, LIE, 193, 20), (30.5, LIE, 194, 21),
    # C: blink; the corner is empty; up to the ceiling
    (31.2, LIE, 192, 20), (32.3, LIE, 175, 17), (33.3, LIE, 184, 30), (35.8, LIE, 184, 44), (38.6, LIE, 182, 70),
    (40.3, LIE, 181, 82), (43.55, LIE, 181, 84),
    # D: the light, mom at the door
    (43.62, LIE, 181, 84), (44.1, SIT, 171, 6), (48.6, SIT, 170, 7), (52.6, SIT, 168, 6), (53.1, SIT, 160, 5),
    (53.9, SIT, 166, 3), (54.8, LIE, 182, 60), (55.8, LIE, 182, 80), (58.0, LIE, 181, 82),
    # E: the voice from her room; he turns to the door
    (60.5, LIE, 178, 79), (62.0, LIE, 177, 76), (64.6, LIE, 169, 17), (70.0, LIE, 169, 17),
]


def cam_state(t):
    for i in range(len(CAM) - 1):
        a, b = CAM[i], CAM[i + 1]
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            p = Vector(tuple(smooth(a[1][k], b[1][k], u) for k in range(3)))
            return p, smooth(a[2], b[2], u), smooth(a[3], b[3], u)
    a = CAM[-1]
    return Vector(a[1]), a[2], a[3]


LAUGH = [(5.0, 9.4), (12.5, 15.2), (49.2, 52.9)]


def laugh(t):
    """Rhythmic shake of the head while he laughs (z, pitch)."""
    for a, b in LAUGH:
        if a <= t <= b:
            e = min(1.0, (t - a) / 0.3, (b - t) / 0.4)
            s = math.sin((t - a) * 2 * math.pi * 4.2)
            return 0.012 * e * s, 1.6 * e * s
    return 0.0, 0.0


def cam_world(t):
    return cam_state(t)[0]


# ---------------------------------------------------------------- people
for m in bpy.data.materials:            # spawning the cast purges unused materials
    m.use_fake_user = True
idle = mocap.load(os.path.join(F.MOCAP, "breathing_idle.fbx"))
walkc = mocap.load(os.path.join(F.MOCAP, "walking.fbx"))
zidle = mocap.load(os.path.join(F.MOCAP, "zombie_idle.fbx"))
lay = mocap.load(os.path.join(F.MOCAP, "laying_breathless.fbx"))

DOOR = (1.45, 0.3)


def face_cam(p, t=2.0):
    c = cam_world(t)
    return math.degrees(math.atan2(-(c.x - p[0]), c.y - p[1]))


# Mom (the real one at the start; the thing in her shape later — the same look)
mom = cast.spawn("mom")
mocap.apply(mom, idle, start=F0, length=T(11.8) - F0, offset=(*DOOR, 0), facing=face_cam(DOOR), in_place=True, loop=True, src_from=1.0)


def mom_out(j):
    t = 11.8 + j / 24.0
    u = max(0.0, min(1.0, (t - 11.8) / 0.7))
    fac = smooth(face_cam(DOOR), 200.0, u)
    y = DOOR[1] - max(0.0, t - 12.2) * 1.1
    return (DOOR[0] - max(0.0, t - 12.2) * 0.25, y, 0.0), fac


mocap.apply(mom, walkc, start=T(11.8), length=T(14.5) - T(11.8), in_place=True, loop=True, place=mom_out, blend=6)
FD = (1.45, 0.25)
mocap.apply(mom, idle, start=T(43.2), length=T(53.4) - T(43.2), offset=(*FD, 0), facing=face_cam(FD, 46.0), in_place=True,
            loop=True, src_from=0.5, blend=1)


def mom_back(j):                       # she does not turn round: she glides backwards into the dark hall
    t = 53.4 + j / 24.0
    u = max(0.0, min(1.0, (t - 53.6) / 1.8))
    return (FD[0], smooth(FD[1], -1.0, u), 0.0), face_cam(FD, 46.0)


mocap.apply(mom, idle, start=T(53.4), length=T(56.0) - T(53.4), in_place=True, loop=True, place=mom_back, speed=0.6, blend=6)
# her hand on the switch: off at 11.3, on (already) at 43.6, off again at 53.1
SW = O["switch"]
A.hand(mom, "l", [(T(10.5), None), (T(11.05), SW), (T(11.5), SW), (T(11.9), None),
                  (T(43.4), SW), (T(44.3), SW), (T(44.9), None),
                  (T(52.5), None), (T(52.95), SW), (T(53.35), SW), (T(53.8), None)], ease=7)

# the tall one in the doorway at the end: mom's shape, far too tall, black eyes, smiling
tall = cast.spawn("mom")
tall.rig.scale = (1.3, 1.3, 1.3)
TD = (1.45, 0.05)
mocap.apply(tall, idle, start=T(61.0), length=F1 - T(61.0) + 1, offset=(*TD, 0), facing=face_cam(TD, 65.0), in_place=True,
            loop=True, speed=0.5, src_from=0.5)
F.tilt_head(tall, T(64.0), F1, -22, -8, ease=30)
ME_BLACK = F.mat("Black_eyes", (0.005, 0.005, 0.006), rough=0.08)
for o in tall.parts.get("Eyes", []):
    o.data.materials.clear(); o.data.materials.append(ME_BLACK)
F._stretch(tall, {"neck_01": (0.9, 1.6, 0.9), "upperarm_l": (0.9, 1.2, 0.9), "upperarm_r": (0.9, 1.2, 0.9),
                  "lowerarm_l": (0.9, 1.25, 0.9), "lowerarm_r": (0.9, 1.25, 0.9)})
for ms in tall.body.material_slots:                  # her skin drained grey
    if ms.material and ms.material.use_nodes:
        for n in ms.material.node_tree.nodes:
            if n.type == "GROUP" and "colorMixIn" in n.inputs:
                n.inputs["colorMixIn"].default_value = (0.3, 0.31, 0.33, 1.0)
                n.inputs["colorMixInStrength"].default_value = 0.6

# the creature: in the corner by the wardrobe (B), then flat on the ceiling, face down (C)
c1 = F.spawn_bakhtak()
c1.rig.scale = (1.12, 1.12, 1.12)
CORNER = (2.75, 1.45)
mocap.apply(c1, zidle, start=T(22.0), length=T(31.0) - T(22.0), offset=(*CORNER, 0), facing=face_cam(CORNER, 26.0) + 10,
            in_place=True, loop=True, speed=0.45)
c2 = F.spawn_bakhtak()
flip = bpy.data.objects.new("CeilingFlip", None); sc.collection.objects.link(flip)
flip.location = (0, 0, room.CEIL); flip.rotation_euler = (0, math.radians(180), 0)
C0, C1_ = 31.0, 44.0


def on_ceiling(j):
    """local coords under the flip: world x = -local x. Pelvis glides from the foot end to above his face."""
    t = C0 + j / 24.0
    u = max(0.0, min(1.0, (t - 32.0) / 8.2))
    y = smooth(0.95, 2.86, u) + 0.02 * math.sin(t * 1.3)
    x = 2.2 + 0.05 * math.sin(t * 0.9)
    return (-x, y, 0.0), 180.0 + 6 * math.sin(t * 0.5)


mocap.apply(c2, lay, start=T(C0), length=T(C1_) - T(C0) + 1, in_place=True, loop=True, place=on_ceiling, speed=0.35)
c2.rig.parent = flip
sc.frame_set(T(36.0))
pz = (c2.rig.matrix_world @ c2.rig.pose.bones["pelvis"].head).z
flip.location.z += (room.CEIL - 0.17) - pz
print("CEILING FLIP z", round(flip.location.z, 3))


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


def visible_parts(ch, ranges):
    keep_hidden = {o for o in body_meshes(ch) if o.hide_render}
    visible([o for o in body_meshes(ch) if o not in keep_hidden], ranges)


visible_parts(mom, [(0.0, 14.5), (43.2, 56.0)])
visible_parts(tall, [(61.0, 70.5)])
visible_parts(c1, [(23.0, 30.8)])            # there when his eyes drift left; gone after the blink
visible_parts(c2, [(31.2, 43.6)])
visible(room_scr := O["scratches"], [(53.6, 70.5)])

# ---------------------------------------------------------------- faces and looks
A.face(mom, F0, T(56.0), lambda f, t: dict(worry=(1.2 if t < 20 else 0.2), talking=talking("mom", t),
                                           smile=(0.25 if t > 43 else 0.0)))
A.face(tall, T(61.0), F1, lambda f, t: dict(worry=0.0, zombie=0.001, smile=smooth(0.3, 1.0, (t - 64.0) / 3.0),
                                            scream=smooth(0.0, 0.35, (t - 65.5) / 2.0)))
A.face(c1, T(22.0), T(31.0), lambda f, t: dict(worry=0.0, zombie=0.001, scream=0.35))
A.face(c2, T(C0), T(C1_), lambda f, t: dict(worry=0.0, zombie=0.001,
                                            scream=(0.7 if talking("bakhtak", t) and int(t * 6) % 2 else 0.45)))
A.look(mom, T(0.3), T(11.2), lambda f: cam_world((f - 1) / 24.0), weight=0.8)
A.look(mom, T(44.0), T(52.6), lambda f: cam_world((f - 1) / 24.0), weight=0.8)
A.look(tall, T(62.0), F1 - 20, lambda f: cam_world((f - 1) / 24.0), weight=0.7)
A.look(c1, T(23.5), T(30.5), lambda f: cam_world((f - 1) / 24.0), weight=0.85)
A.look(c2, T(36.0), T(43.4), lambda f: cam_world((f - 1) / 24.0), weight=0.75)

# ---------------------------------------------------------------- the camera
cam = F.POV("POV", lens=24)
cam.cam.data.clip_start = 0.02
for f in range(F0, F1 + 1):
    t = (f - 1) / 24.0
    p, yaw, pitch = cam_state(t)
    lz, lp = laugh(t)
    cam.key(f, p + Vector((0, 0, lz + 0.003 * math.sin(t * 2 * math.pi * 0.25))), yaw, pitch + lp)
F.linear(cam.rig)
cam.shake(F0, F1, amp_deg=0.35, freq=0.8, seed=4, pos=0.2)
cam.shake(T(20.8), T(43.5), amp_deg=0.3, freq=3.5, seed=7, pos=0.1)          # the tremble of trying to move
cam.shake(T(43.6), T(44.4), amp_deg=2.4, freq=3.0, seed=9, pos=0.8)          # the jolt awake
cam.shake(T(66.6), T(67.6), amp_deg=1.8, freq=3.0, seed=13, pos=0.6)
for t, ln in ((0.0, 24), (38.8, 24), (43.5, 33), (43.62, 24), (64.8, 24), (67.55, 40)):
    cam.cam.data.lens = ln; cam.cam.data.keyframe_insert("lens", frame=T(t))

# ---------------------------------------------------------------- lights
def key_energy(light, keys, interp="CONSTANT"):
    for t, e in keys:
        light.data.energy = e; light.data.keyframe_insert("energy", frame=T(t))
    for fc in F.fcurves(light.data):
        for kp in fc.keyframe_points:
            kp.interpolation = interp


ON1, OFF1, ON2, OFF2 = 11.35, 11.35, 43.6, 53.2
key_energy(O["ceiling_light"], [(0.0, 120.0), (OFF1, 0.0), (ON2, 120.0), (OFF2, 0.0)])
key_energy(O["bedside"], [(0.0, 10.0), (OFF1, 0.0), (ON2, 6.0), (OFF2, 0.0)])
ems = O["ceiling_mat"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for t, e in ((0.0, 6.0), (OFF1, 0.0), (ON2, 6.0), (OFF2, 0.0)):
    ems.default_value = e; ems.keyframe_insert("default_value", frame=T(t))
for fc in F.fcurves(O["ceiling_mat"].node_tree):
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT"
# a cold slant of night light on the ceiling + the creature's face (through the curtains)
moon = F.light("SPOT", (0.25, 2.8, 1.5), 0.0, (0.6, 0.7, 1.0), size=0.3, name="L_moon")
moon.data.spot_size = math.radians(95); moon.data.spot_blend = 1.0
d = Vector((2.2, 3.0, room.CEIL)) - moon.location
moon.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
key_energy(moon, [(0.0, 0.0), (OFF1, 22.0), (ON2, 0.0), (OFF2, 22.0)])
# a dim cold fill for the face in the door at the end
ef = F.light("SPOT", (2.0, 2.4, 1.3), 0.0, (0.55, 0.62, 0.9), size=0.2, name="L_endface")
ef.data.spot_size = math.radians(25); ef.data.spot_blend = 0.9
d = Vector((TD[0], TD[1], 2.0)) - ef.location
ef.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
key_energy(ef, [(0.0, 0.0), (61.0, 32.0)])

# ---------------------------------------------------------------- exposure: eyes shut, blink, black at the end
vs = sc.view_settings
for t, e in ((0.0, 0.2), (15.3, 0.2), (15.7, -10.0), (16.55, -10.0), (16.9, 0.9), (30.55, 0.9), (30.65, -10.0), (31.0, -10.0),
             (31.15, 0.9), (43.58, 0.9), (43.62, 0.2), (53.15, 0.2), (53.25, 0.9), (67.55, 0.9), (67.62, -12.0), (70.0, -12.0)):
    vs.exposure = e; vs.keyframe_insert("exposure", frame=T(t))

STILLS = [T(2.0), T(7.0), T(14.0), T(17.5), T(25.0), T(34.5), T(39.5), T(42.0), T(46.0), T(56.5), T(60.0), T(66.5)]
F.run(sc, "film", STILLS)
