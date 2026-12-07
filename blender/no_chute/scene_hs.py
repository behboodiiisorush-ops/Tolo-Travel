"""
«بدون چتر» in the «مدرسه‌ی گروگان‌ها» look: MakeHuman puppets with face rigs (blinks, brows, lids, mouth),
real Mixamo motion (blender/mocap), POV through Arin's head (head hidden, camera in it; fisheye in post).
The jet, the sky and the clouds come from scene.py (build_cabin / build_exterior / build_sky).

    ../cast/bpy.sh scene_hs.py --still 40,200,...   -> test/h_XXXX.png
    ../cast/bpy.sh scene_hs.py --save               -> hs.blend (render_hs.py renders it)
"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (os.path.join(ROOT, "puppets"), os.path.join(ROOT, "studio"), os.path.join(ROOT, "cast"),
          os.path.join(ROOT, "hostage_school"), HERE):
    sys.path.insert(0, p)
import bpy  # noqa: E402
bpy.ops.wm.read_factory_settings(use_empty=True)
from mathutils import Vector, Matrix  # noqa: E402
from captions import LINES, END  # noqa: E402   (this film's captions, before studio/captions.py can shadow them)
import scene as S      # noqa: E402  (the jet + sky builders of the cartoon version)
import hs_cast as HC   # noqa: E402
import puppets as PP   # noqa: E402
import characters as C  # noqa: E402
import mocap, lipsync  # noqa: E402
import cast            # noqa: E402

cast.STYLE = cast.CARTOON
FPS = 24
N = int(round(END * FPS))
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
MOC = os.path.join(ROOT, "mocap")
DOOR_OPEN, PUSH, EXIT = S.DOOR_OPEN, S.PUSH, S.EXIT


def fr(t):
    return int(round(t * FPS)) + 1


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def fcurves(o):
    act = o.animation_data.action
    return act.layers[0].strips[0].channelbags[0].fcurves if hasattr(act, "layers") else act.fcurves


# ------------------------------------------------------------------ the jet, the sky (from the cartoon version)
S.CEIL = 2.45                     # room for the 2-m bodyguard
cab = S.build_cabin()
ext = S.build_exterior()
world = S.empty("World")
S.build_sky(world)
for f in (1, N):
    world.location.y = -S.V * (f - 1) / FPS
    world.keyframe_insert("location", frame=f)
for fc in fcurves(world):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
for t, v in ((0, False), (EXIT + 0.25, True)):
    s = 1.0 if v else 0.001
    ext.scale = (s, s, s)
    ext.keyframe_insert("scale", frame=fr(t))
for fc in fcurves(ext):
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT"
door = cab["door"]
for t in (0, DOOR_OPEN, DOOR_OPEN + 0.4, DOOR_OPEN + 1.3):
    u1, u2 = seg(t, DOOR_OPEN, DOOR_OPEN + 0.4), seg(t, DOOR_OPEN + 0.4, DOOR_OPEN + 1.3)
    door.location = (-1.02 - 0.12 * u1, -2.6 - 1.0 * u2, 0.95)
    door.keyframe_insert("location", frame=fr(t))
# a little more luxury: gold-framed mirror strip, champagne-free juice bar, warm wall lamps
gold = S.toon("Gold trim", (0.95, 0.75, 0.25), 0.35)
for y in (-3.0, -1.2, 0.6, 2.4):
    for sx in (-1, 1):
        S.ball((sx * 0.97, y, 1.62), 0.06, S.glow_mat("Wall lamp", (1.0, 0.82, 0.5), 4.0), "Wall lamp",
               scale=(0.5, 1, 1.4))
S.box((0.75, 2.6, 0.5), (0.45, 1.2, 1.0), S.toon("Bar walnut", (0.38, 0.2, 0.1), 0.1), "Bar")
S.box((0.75, 2.6, 1.02), (0.5, 1.25, 0.05), gold, "Bar top")

# ------------------------------------------------------------------ the cast
NC = {
    "kian": dict(fa="کیان", desc="rich cousin: navy blazer, white shirt, beige chinos, white sneakers, gold watch",
                 gender=1.0, age=0.42, height=0.58, weight=0.48, skin=(0.92, 0.72, 0.58), hair=("short", (0.1, 0.07, 0.05)),
                 clothes={"male_elegantsuit01": (0.1, 0.15, 0.36), "culturalibre_sneakers": (0.96, 0.96, 0.94)}),
    "guard": dict(fa="بادیگارد", desc="huge, buzz cut, black suit, dark sunglasses, earpiece",
                  gender=1.0, age=0.6, height=0.82, weight=0.95, skin=(0.74, 0.54, 0.42), hair=("short", (0.04, 0.035, 0.035)),
                  clothes={"male_elegantsuit01": (0.13, 0.13, 0.15), "culturalibre_male_boots": (0.03, 0.03, 0.03)}),
    "pilot1": dict(fa="خلبان", desc="white shirt and tie, dark trousers", gender=1.0, age=0.6, height=0.6, weight=0.55,
                   skin=(0.88, 0.68, 0.52), hair=("short", (0.2, 0.18, 0.16)),
                   clothes={"elvs_male_shirt_tie_tucked1": (0.95, 0.95, 0.96), "elvs_male_trouser": (0.08, 0.1, 0.18),
                            "mindfront_shoes_oxford_male": (0.05, 0.05, 0.05)}),
    "pilot2": dict(fa="کمک‌خلبان", desc="white shirt and tie, dark trousers", gender=1.0, age=0.5, height=0.62,
                   weight=0.5, skin=(0.8, 0.6, 0.46), hair=("short", (0.06, 0.05, 0.05)),
                   clothes={"elvs_male_shirt_tie_tucked1": (0.95, 0.95, 0.96), "elvs_male_trouser": (0.08, 0.1, 0.18),
                            "mindfront_shoes_oxford_male": (0.05, 0.05, 0.05)}),
}
for k, d in NC.items():
    PP.CAST["nc_" + k] = d
    C.SHEET["pp_nc_" + k] = d
CH = {"arian": HC.spawn("arian")}
for k in NC:
    CH[k] = PP.spawn("nc_" + k, name=k.capitalize())


def bone_obj(o, who, bone, loc, rot=(0, 0, 0)):
    o.parent = CH[who].rig
    o.parent_type = "BONE"
    o.parent_bone = bone
    o.location = loc
    o.rotation_euler = rot


# Kian's gold watch (left wrist) and his parachute on his back
g = CH["kian"]
watch_m = PP.toon_mat("Gold watch", (0.95, 0.75, 0.22), 0.45)
bpy.ops.mesh.primitive_torus_add(major_radius=0.028, minor_radius=0.009, major_segments=24, minor_segments=8)
watch = bpy.context.object
watch.name = "Kian watch"
watch.data.materials.append(watch_m)
bpy.ops.mesh.primitive_cylinder_add(radius=0.02, depth=0.012, vertices=20)
face_ = bpy.context.object
face_.name = "Kian watch face"
face_.data.materials.append(PP.toon_mat("Watch dial", (0.1, 0.12, 0.18), 0.6))
bone_obj(watch, "kian", "lowerarm_l", (0, 0.22, 0), (math.radians(90), 0, 0))
bone_obj(face_, "kian", "lowerarm_l", (0.0, 0.22, 0.035), (0, 0, 0))
# the bodyguard: sunglasses + earpiece on the head bone
gd = CH["guard"]
hc, R = gd.head_center, 0.13
lens = PP.toon_mat("Sunglasses", (0.02, 0.02, 0.03), 0.3)
for s in (1, -1):
    HC._blob(f"Guard sunglass {s}", hc + Vector((s * R * 0.38, -R * 0.9, R * 0.03)), (R * 0.3, R * 0.06, R * 0.2), lens,
             gd.rig)
HC._blob("Guard bridge", hc + Vector((0, -R * 0.97, R * 0.06)), (R * 0.12, R * 0.03, R * 0.03), lens, gd.rig)
HC._blob("Guard earpiece", hc + Vector((R * 0.98, -R * 0.1, -R * 0.1)), (R * 0.08, R * 0.08, R * 0.1),
         PP.toon_mat("Earpiece", (0.08, 0.08, 0.08), 0.1), gd.rig)
# pilot caps
for k in ("pilot1", "pilot2"):
    p = CH[k]
    HC._blob(f"{k} cap", p.head_center + Vector((0, 0.01, 0.1)), (0.14, 0.15, 0.06),
             PP.toon_mat("Pilot cap", (0.06, 0.08, 0.18), 0.1), p.rig)

CLIP = {}


def clip(n):
    if n not in CLIP:
        CLIP[n] = mocap.load(os.path.join(MOC, n + ".fbx"))
    return CLIP[n]


def hold(who, name, t0, t1, pos, facing, **kw):
    mocap.apply(CH[who], clip(name), start=fr(t0), length=fr(t1) - fr(t0), offset=pos, facing=facing, **kw)


def heading(a, b):
    return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))


def go(who, clipname, t0, t1, a, b, z=0.0, speed=1.0, blend=4, face=None):
    a, b = Vector(a), Vector(b)
    head = face if face is not None else heading(a, b)
    dur = t1 - t0

    def place(i):
        u = min(1.0, (i / FPS) / dur)
        u = u * u * (3 - 2 * u)
        p = a.lerp(b, u)
        return (p.x, p.y, z), head
    mocap.apply(CH[who], clip(clipname), start=fr(t0), length=fr(t1) - fr(t0), in_place=True, loop=True,
                place=place, blend=blend, speed=speed)


AR_SEAT = (0.45, -0.72)
AR_STAND = (0.35, -0.95)
AR_DOOR = (-0.55, -2.6)
KI_SEAT = (0.45, 0.78)
KI_DOOR = (-0.45, -2.15)
KI_PUSH = (0.5, -2.45)
KI_HIT = (0.32, -2.5)          # where his hands reach me
GU_SEAT = (0.62, -2.35)
GU_GIVE = (0.05, -1.6)
GU_WAIT = (0.62, -1.45)
GU_LUNGE = (-0.15, -2.0)
SIT_Z = 0.08                      # the club seats are a little higher than the school chairs

# Arin (POV, his own head hidden)
hold("arian", "sitting_idle", 0.0, 19.2, (*AR_SEAT, SIT_Z), 0, loop=True, speed=0.7)
def turn_up(who, t0, t1, pos, f0, f1, z):          # stand up from the seat while turning (to the aisle / the door)
    def place(i):
        return (pos[0], pos[1], z), f0 + (f1 - f0) * seg(t0 + i / FPS, t0, t1)
    mocap.apply(CH[who], clip("sit_to_stand"), start=fr(t0), length=fr(t1) - fr(t0), in_place=True, place=place,
                blend=6, speed=1.3)


turn_up("arian", 19.2, 20.9, AR_SEAT, 0, 130, SIT_Z)                 # after Kian has passed, turning to the door
hold("arian", "breathing_idle", 20.9, 21.3, (*AR_SEAT, 0), 130, loop=True, blend=6)
go("arian", "walking", 21.3, 22.2, AR_SEAT, (-0.05, -2.0))
go("arian", "walking", 22.2, 23.3, (-0.05, -2.0), AR_DOOR, blend=0)
hold("arian", "breathing_idle", 23.3, 28.3, (*AR_DOOR, 0), 90, loop=True, blend=6)
hold("arian", "breathing_idle", 28.3, PUSH, (*AR_DOOR, 0), -80, loop=True, blend=8)     # turns to Kian


def ar_fall(i):
    t = PUSH + i / FPS
    tau = t - EXIT
    p = Vector((*AR_DOOR, 0.0))
    if t > PUSH:
        p.x -= 1.5 * seg(t, PUSH, EXIT + 0.2)                  # thrown out through the door
        p.z += 0.15 * math.sin(math.pi * seg(t, PUSH, EXIT + 0.2))
    if tau > 0:
        p += S.fall(tau * 0.7)
    return (p.x, p.y, p.z), -80


mocap.apply(CH["arian"], clip("getting_smashed"), start=fr(PUSH), length=fr(END + 0.2) - fr(PUSH), in_place=True,
            place=ar_fall, blend=2, speed=1.2)

# Kian
hold("kian", "sitting_talking", 0.0, 15.6, (*KI_SEAT, SIT_Z - 0.07), 180, src_from=float(os.environ.get("KSRC", "20.0")))
turn_up("kian", 15.6, 17.2, KI_SEAT, 180, 95, SIT_Z - 0.07)        # gets up turning to the aisle, not into me
go("kian", "walking", 17.2, 17.9, (0.3, 0.42), (-0.02, 0.0))            # into the aisle, past me
go("kian", "walking", 17.9, 19.6, (-0.02, 0.0), KI_DOOR, blend=0, face=heading((-0.02, 0.0), KI_DOOR))
hold("kian", "pointing", 19.6, 21.6, (*KI_DOOR, 0), heading(KI_DOOR, (-1.2, -2.9)), blend=5)       # «اینو ببین!»
hold("kian", "breathing_idle", 21.6, 24.2, (*KI_DOOR, 0), heading(KI_DOOR, AR_STAND), loop=True, blend=6)
go("kian", "walking", 24.2, 25.4, KI_DOOR, KI_PUSH, blend=4)
hold("kian", "breathing_idle", 25.4, PUSH - 0.45, (*KI_PUSH, 0), heading(KI_PUSH, AR_DOOR), loop=True, blend=6)


def ki_lunge(i):                                   # two quick steps into me, hands first
    t = PUSH - 0.45 + i / FPS
    p = Vector(KI_PUSH).lerp(Vector(KI_HIT), seg(t, PUSH - 0.45, PUSH + 0.05))
    return (p.x, p.y, 0.0), heading(KI_PUSH, AR_DOOR)


mocap.apply(CH["kian"], clip("hands_forward_gesture"), start=fr(PUSH - 0.45), length=fr(PUSH + 1.0) - fr(PUSH - 0.45),
            in_place=True, place=ki_lunge, speed=1.9, blend=2)
hold("kian", "breathing_idle", PUSH + 1.0, END + 0.2, (*KI_HIT, 0), heading(KI_PUSH, AR_DOOR), loop=True, blend=6)
# the bodyguard
hold("guard", "sitting_idle", 0.0, 10.8, (*GU_SEAT, SIT_Z), 90, loop=True, speed=0.6)
hold("guard", "sit_to_stand", 10.8, 12.6, (*GU_SEAT, SIT_Z), 90, blend=6)
go("guard", "walking", 12.6, 13.5, GU_SEAT, GU_GIVE)
hold("guard", "hands_forward_gesture", 13.5, 15.0, (*GU_GIVE, 0), heading(GU_GIVE, AR_SEAT), blend=5)
go("guard", "walking", 15.0, 16.2, GU_GIVE, GU_WAIT)
hold("guard", "breathing_idle", 16.2, PUSH - 0.4, (*GU_WAIT, 0), heading(GU_WAIT, AR_DOOR), loop=True, blend=6)


def gu_lunge(i):                                   # he throws himself at the door, too late
    t = PUSH - 0.4 + i / FPS
    p = Vector(GU_WAIT).lerp(Vector(GU_LUNGE), seg(t, PUSH - 0.2, PUSH + 0.9))
    return (p.x, p.y, 0.0), heading(GU_WAIT, GU_LUNGE)


mocap.apply(CH["guard"], clip("jump"), start=fr(PUSH - 0.4), length=fr(PUSH + 1.6) - fr(PUSH - 0.4), in_place=True,
            place=gu_lunge, blend=2, speed=1.3)
hold("guard", "breathing_idle", PUSH + 1.6, END + 0.2, (*GU_LUNGE, 0), heading(GU_LUNGE, (-1.2, -2.6)), loop=True,
     blend=6)
# the pilots
for k, x in (("pilot1", -0.35), ("pilot2", 0.35)):
    hold(k, "driving", 0.0, END + 0.2, (x, 4.6, SIT_Z), 0, loop=True, speed=0.5, src_from=1.0 if x > 0 else 0.0)

# ------------------------------------------------------------------ parachute packs
my_pack = S.chute_pack("Arin chute")
kian_pack = S.chute_pack("Kian chute")
bone_obj(kian_pack, "kian", "spine_03", (0, 0.02, -0.2), (math.radians(-90), 0, 0))     # on his back
HAND_L = "hand_l"
HAND_R = "hand_r"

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
    return lambda: (rig.matrix_world @ rig.pose.bones["head"].matrix).translation + Vector((0, 0, 0.1))


def bone_pt(who, bone, off=(0, 0, 0)):
    rig = CH[who].rig
    return lambda: (rig.matrix_world @ rig.pose.bones[bone].matrix) @ Vector(off)


PACK_IN_HANDS = lambda: my_pack.matrix_world.translation.copy()  # noqa: E731
CLOUDS_DOWN = lambda: Vector((-7.0, -2.6, -2.6))                 # noqa: E731
COCKPIT = Vector((0.0, 5.4, 1.2))
DOOR_C = Vector((-1.0, -2.6, 1.1))
LOOK = [
    (0.0, head_of("kian"), 0.0),          # «آرین! امروز بالاترین پرش عمرمونه!»
    (6.6, COCKPIT, 0.6),                  # the pilot on the speaker
    (10.4, head_of("guard"), 0.7),        # the bodyguard gets up
    (14.2, PACK_IN_HANDS, 0.5),           # the parachute in my hands
    (16.2, head_of("kian"), 0.5),
    (17.9, DOOR_C, 0.5),                  # the door opens
    (19.6, head_of("kian"), 0.4),         # «بیا لب در، اینو ببین!»
    (21.1, DOOR_C, 0.5),
    (23.4, CLOUDS_DOWN, 0.7),             # «وای... چقدر بلنده!»
    (26.5, PACK_IN_HANDS, 0.4),           # «هنوز چترم رو نبستم!»
    (27.3, head_of("kian"), 0.6),         # «می‌دونم...»
    (PUSH - 0.4, bone_pt("kian", "spine_02"), 0.3),   # the push: his hands come at me
    (PUSH + 0.05, head_of("kian"), 0.25),               # flying out: his smile in the doorway
]

# packs and camera: one pass over the frames
cam = bpy.data.objects.new("Cam POV", bpy.data.cameras.new("Cam POV"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_start = 0.03
cam.data.clip_end = 30000
cam.data.sensor_width = 36
cam.data.lens = 17
cam.rotation_mode = "QUATERNION"
rnd = random.Random(7)
eye_s = d_prev = P_PUSH = None
EYE = {}
for f in range(1, N + 1):
    t = (f - 1) / FPS
    sc.frame_set(f)
    # pack: on the bench, in the guard's hands, in my left hand, then falling with me
    if t < 12.8:
        my_pack.location = (0.75, -2.6, 0.6)
        my_pack.rotation_euler = (0, 0, math.radians(-90))
    elif t < 14.3:
        my_pack.location = bone_pt("guard", HAND_R, (0, 0.12, 0.05))()
        my_pack.rotation_euler = (0, 0, math.radians(90))
    elif t < EXIT:
        my_pack.location = bone_pt("arian", HAND_L, (0, 0.12, 0.05))()
        my_pack.rotation_euler = (0, 0, math.radians(180))
    else:
        tau = t - EXIT
        my_pack.location = Vector((AR_DOOR[0] - 0.6, AR_DOOR[1] - 0.3, 1.1)) + S.fall(tau * 0.7) + \
            Vector((-0.4 * tau, -0.3 * tau, 0.9 * tau))
        my_pack.rotation_euler = (3 * tau, 2 * tau, 2.5 * tau)
    my_pack.keyframe_insert("location", frame=f)
    my_pack.keyframe_insert("rotation_euler", frame=f)
    # camera = my head
    hw = (arig.matrix_world @ hb.matrix).translation
    k = max(i for i, l in enumerate(LOOK) if l[0] <= t)

    def target(i):
        v = LOOK[i][1]
        return v() if callable(v) else v
    eye = hw + Vector((0, 0, 0.1))
    d1 = target(k) - eye
    fwd = Vector((d1.x, d1.y, 0)).normalized()
    eye = eye + fwd * (0.1 + 0.15 * max(0.0, -d1.normalized().z))   # further forward when I look down
    follow = 1.0 if t >= PUSH - 0.1 else 0.4          # the push: the camera stays glued to the head
    eye_s = eye if eye_s is None else eye_s.lerp(eye, follow)
    if t >= PUSH:                                      # thrown out of the door, falling away, eyes on Kian
        if P_PUSH is None:
            P_PUSH = eye_s.copy()
        eye_s = P_PUSH.lerp(Vector((-1.55, -2.6, 1.2)), seg(t, PUSH, EXIT)) + S.fall(max(0.0, t - EXIT) * 0.7)
    d1 = (target(k) - eye_s).normalized()
    if k > 0:
        d0 = (target(k - 1) - eye_s).normalized()
        d = d0.lerp(d1, seg(t, LOOK[k][0], LOOK[k][0] + LOOK[k][2])).normalized()
    else:
        d = d1
    d_prev = d if d_prev is None else d_prev.lerp(d, 0.5).normalized()
    dz = max(d_prev.z, -0.6)
    hz = Vector((d_prev.x, d_prev.y, 0)).normalized() * math.sqrt(1 - dz * dz)
    q = Vector((hz.x, hz.y, dz)).to_track_quat("-Z", "Y")
    wind = 0.0
    if t >= DOOR_OPEN:
        wind = 0.004 + (0.03 if PUSH - 0.1 <= t < EXIT + 0.6 else 0.0)
    q.rotate(Matrix.Rotation(wind * math.sin(47 * t) + 0.002 * rnd.uniform(-1, 1), 4, "X"))
    q.rotate(Matrix.Rotation(wind * 0.7 * math.sin(39 * t + 1.3), 4, "Z"))
    if t >= PUSH:                                      # thrown back: a strong roll as I go out
        q.rotate(Matrix.Rotation(math.radians(30) * seg(t, PUSH, EXIT + 0.8), 4, "Y"))
    cam.location = eye_s
    cam.rotation_quaternion = q
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    EYE[f] = eye_s.copy()
# Kian's head turns to me while he talks to me (the seated clip lets it hang towards the table)
kh = CH["kian"].rig.pose.bones["head"]
con = kh.constraints.new("DAMPED_TRACK")
con.target = cam
con.track_axis = "TRACK_Z"
for t, v in ((0.0, 0.65), (15.4, 0.65), (16.0, 0.0), (25.6, 0.0), (26.4, 0.5), (PUSH - 0.4, 0.5), (PUSH, 0.0)):
    con.influence = v
    con.keyframe_insert("influence", frame=fr(t))
for o in CH["arian"].objects:                      # my own body, once the camera leaves it
    if o.type == "MESH":
        for t, v in ((0.0, False), (PUSH + 0.1, True)):
            o.hide_render = v
            o.keyframe_insert("hide_render", frame=fr(t))
for fc in list(fcurves(cam)) + list(fcurves(my_pack)):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"

# ------------------------------------------------------------------ faces: blinks, brows, lids, mouths, eyes on me
LS = lipsync.Voices(fps=FPS)
VO = os.path.join(HERE, "voice", "lines")
NOVOICE = []
for i, (a, b, who, text, _tag) in enumerate(LINES, 1):
    vp = os.path.join(HERE, "voice", f"l{i:02d}.wav")
    if os.path.exists(vp):
        LS.add(who, vp, a)
    else:
        NOVOICE.append((a, b, who))
SPK = {"Kian": "kian", "Guard": "guard"}


def level(who, t):
    for a, b, w in NOVOICE:
        if SPK.get(w) == who and a <= t <= b:
            return 0.35 + 0.45 * abs(math.sin(t * 8.3)) * abs(math.sin(t * 3.1 + 0.7))
    return LS.level(who, t) if who in LS.__dict__.get("voices", {}) else 0.0


def look_target(who, f, t):
    me = EYE[f]
    if who == "kian":
        return me
    if who == "guard":
        if t < 10.4:
            return DOOR_C
        return me
    return None


for who, ch in CH.items():
    if who == "arian":
        continue
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        lv = level(who, t)
        st = dict(t=t, seed=ch.seed, talking=lv if lv > 0.05 else False, worry=0.2)
        la = look_target(who, f, t)
        if la is not None:
            st["look_at"] = la
        if who == "kian":
            if t >= 28.4:                             # cold: lowered brows, a thin smile, then the push
                st["brows"] = "angry"
                st["suspicious"] = True
                st["smile"] = 0.55 if t < PUSH or t > PUSH + 0.6 else 0.2
            else:
                st["brows"] = "up" if t < 21.6 else "neutral"
                st["smile"] = 0.45
        elif who == "guard":
            st["brows"] = "angry" if t < 30.3 else "surprised"
            if 30.3 <= t < 32.0:
                st["scream"] = 0.8
        else:
            st["brows"] = "neutral"
        ch.face_pose(f, t, st)
    ch.flush()
sc.frame_set(1)
for who, ch in CH.items():
    HC.finish(ch, outline=0.0016 if who == "arian" else 0.004, smile=0 if who == "arian" else 0.12,
              keep_head=(who == "arian"))

# ------------------------------------------------------------------ render
S.setup_render(sc, samples=int(os.environ.get("SAMPLES", "16")), res=(720, 1280), sky=(0.45, 0.68, 0.98),
               sky_strength=1.0)
sc.render.use_freestyle = False             # the puppets carry their own ink outlines
sc.view_settings.exposure = -0.2
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(40), math.radians(15), math.radians(-30)))
sun = bpy.context.object
sun.data.energy = 3.0
sun.data.color = (1.0, 0.96, 0.88)

args = sys.argv
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"h_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "hs.blend"))
