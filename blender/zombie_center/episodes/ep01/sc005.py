"""EP01 · CH01_SC005 — INT. PHARMACY — NIGHT · 22:52–23:00 · 80 s (scene frames 1–1920, its own timeline)

    blender/cast/bpy.sh blender/zombie_center/episodes/ep01/sc005.py layout | preview | final

 1  0–8    POV 24: shoulder through the broken door, drag a shelf across it
 2  8–14   medium 50: the TV card on the wall; Arin's silhouette passes in front
 3  14–24  medium 35 behind the counter: disinfectant, a hiss of breath, gauze round the LEFT palm
 4  24–27  flash insert, overexposed: a child's hand holding a smaller hand in a white corridor (lullaby hum)
 5  27–34  CU 50: he rubs his eyes, dials Nika — «خاموش است»
 6  34–39  insert: the phone rings — «شماره‌ی ناشناس»
 7  39–77  CU 85, slow push-in over the call (Mark is never seen; his voice is band-passed in the mix)
 8  77–80  medium 35: the call-back fails; two heavy hits on the door; he freezes
Voices (../audio/voice): mark_01 @40.0, arin_06 @43.4, mark_02 @46.4, arin_07 @55.4, mark_03 @58.6.
"""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
ZC = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [ZC, os.path.join(ZC, "sets")]
import pharmacy, phone, zc_cast, mocap, motion_qc as Q, perform as A, lipsync
import props as P
from mathutils import Vector

MODE = sys.argv[-1] if sys.argv[-1] in ("layout", "preview", "final") else "layout"
MOCAP = os.path.join(ZC, "..", "mocap")
VOICE = os.path.join(HERE, "audio", "voice")
TEX = os.path.join(HERE, "tex")
FPS = 24
T = lambda s: 1 + int(round(s * FPS))
F0, F1 = 1, T(80) - 1
SHOT_T = [0, 8, 14, 24, 27, 34, 39, 46, 57, 66, 74, 77, 80]   # QC 29 Nov: the call (39–77) cut by where his face points
SHOTS = [(T(a), T(b) - 1) for a, b in zip(SHOT_T, SHOT_T[1:])]
LINES = [("arin", "sc005_arin_06", 43.4), ("arin", "sc005_arin_07", 55.4),
         ("mark", "sc005_mark_01", 40.0), ("mark", "sc005_mark_02", 46.4), ("mark", "sc005_mark_03", 58.6)]

sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = F0, F1
R = pharmacy.build(TEX)
DOOR = Vector(R["door"]); CB = Vector(R["counter_back"]); TV = Vector(R["tv"])

# ---------------------------------------------------------------- the shelf he drags across the door (0–8 s)
shelf = R["shelf_drag"]
s0 = shelf.location.copy()
shelf.keyframe_insert("location", frame=T(3.0)); shelf.keyframe_insert("rotation_euler", frame=T(3.0))
shelf.location = Vector((DOOR.x + 0.2, DOOR.y + 0.45, 0)); shelf.rotation_euler = (0, 0, 0)
shelf.keyframe_insert("location", frame=T(7.0)); shelf.keyframe_insert("rotation_euler", frame=T(7.0))

# ---------------------------------------------------------------- Arin
arin = zc_cast.spawn("zc_arin")
walk = mocap.load(os.path.join(MOCAP, "walking.fbx"))
kneel = mocap.load(os.path.join(MOCAP, "kneeling_idle.fbx"))
pace = mocap.load(os.path.join(MOCAP, "talking_phone_pacing.fbx"))
# 8–14: walks from the door past the TV to the counter end (left to right in shot 2)
W0 = Vector((DOOR.x + 0.3, DOOR.y + 1.0, 0)); W1 = Vector((-1.6, 0.4, 0)); W2 = Vector((CB.x - 1.2, CB.y, 0))


def walk_place(j, n=T(14) - T(8)):
    u = j / n
    p = W0.lerp(W1, min(1, u * 2)) if u < 0.5 else W1.lerp(W2, (u - 0.5) * 2)
    v = (W1 - W0) if u < 0.5 else (W2 - W1)
    return ((p.x, p.y, 0.0), math.degrees(math.atan2(-v.x, v.y)))


# POV (30 Nov): 0–8 s, natural: walks in through the half-open door, goes behind the shelf and pushes it (hands on its
# side, slow push-walk) until it blocks the door, then stands and looks back at the door
pwalk = mocap.load(os.path.join(MOCAP, "pistol_walk.fbx"))
idle = mocap.load(os.path.join(MOCAP, "breathing_idle.fbx"))
S_END = Vector((DOOR.x + 0.2, DOOR.y + 0.45, 0))
PUSH_OFF = Vector((1.02, 0.0, 0))                                       # behind the shelf's east end (shelf is 1.2 m long in X)
IN0, IN1 = Vector((DOOR.x + 0.05, DOOR.y - 0.6, 0)), Vector((DOOR.x + 0.35, DOOR.y + 0.9, 0))
B0 = s0 + PUSH_OFF                                                      # behind the shelf at its start


def in_place(j, n=T(3.0) - F0):
    u = j / n
    if u < 0.55:
        p = IN0.lerp(IN1, u / 0.55); v = IN1 - IN0
    else:
        p = IN1.lerp(B0, (u - 0.55) / 0.45); v = B0 - IN1
    return ((p.x, p.y, 0.0), math.degrees(math.atan2(-v.x, v.y)))


def push_place(j, n=T(7.0) - T(3.0)):
    u = j / n; u = u * u * (3 - 2 * u)
    p = s0.lerp(S_END, u) + PUSH_OFF
    return ((p.x, p.y, 0.0), 90.0)                                     # facing -X: pushing toward the door wall


mocap.apply(arin, walk, start=F0, length=T(3.0) - F0, in_place=True, loop=True, speed=0.85, place=in_place)
mocap.apply(arin, pwalk, start=T(3.0), length=T(7.0) - T(3.0), in_place=True, loop=True, speed=0.55, place=push_place, blend=8)
END_P = S_END + PUSH_OFF
mocap.apply(arin, idle, start=T(7.0), length=T(8) - T(7.0), offset=(END_P.x, END_P.y, 0), facing=90.0, in_place=True, blend=8)
W0 = END_P
# hands on the shelf's end post (x + 0.6) at the 1.1 m board while he pushes; elbows down
_he = lambda f_, sy: (s0.lerp(S_END, 0 if f_ <= T(3.0) else 1) + Vector((0.6, sy, 1.12)))
A.hand(arin, "l", [(T(2.6), None), (T(3.0), s0 + Vector((0.62, -0.16, 1.12))), (T(7.0), S_END + Vector((0.62, -0.16, 1.12))), (T(7.4), None)], ease=8)
A.hand(arin, "r", [(T(2.6), None), (T(3.0), s0 + Vector((0.62, 0.16, 1.12))), (T(7.0), S_END + Vector((0.62, 0.16, 1.12))), (T(7.4), None)], ease=8)
mocap.apply(arin, walk, start=T(8), length=T(14) - T(8), in_place=True, loop=True, speed=0.9, place=walk_place, blend=8)
# 14–43.4: kneels in the narrow aisle behind the counter, side-on to it (facing +X, along the aisle)
mocap.apply(arin, kneel, start=T(14), length=T(43.4) - T(14), offset=(CB.x, CB.y, 0), facing=-90.0, in_place=True,
            loop=True, blend=14)
# 43.4–80: stands on «تو کی هستی؟», paces two steps with the phone at his ear
# POV (30 Nov): the pacing clip swung his free arm across his eyes -> stands, scared, looking round (hands low)
nerv = mocap.load(os.path.join(MOCAP, "nervously_look_around.fbx"))
mocap.apply(arin, nerv, start=T(43.4), length=F1 - T(43.4) + 1, offset=(CB.x, CB.y, 0), facing=-90.0,
            in_place=True, loop=True, speed=0.8, blend=24)
Q.ground(arin, F0, F1)
sc.frame_set(T(18))
eyes = arin.parts["Eyes"][0]


def eyes_at(f):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = eyes.evaluated_get(dg).to_mesh()
    c = sum((eyes.matrix_world @ v.co for v in me.vertices), Vector()) / len(me.vertices)
    eyes.evaluated_get(dg).to_mesh_clear()
    return c


ek = eyes_at(T(18))
fwd = Vector((1, 0, 0)); up = Vector((0, 0, 1)); right = fwd.cross(up)
# bandaging (14–24): left hand held out palm-up, right hand works over it; disinfectant bottle, then gauze
work = ek + fwd * 0.20 - up * 0.47                    # POV: hands near his body at belly height (arms bent, not stretched)
_elb = lambda sd, s_: (arin.rig.matrix_world @ arin.rig.pose.bones[f"upperarm_{sd}"].head) - up * 0.55 + right * (0.18 * s_)   # elbows down
A.hand(arin, "l", [(T(14.5), None), (T(15.5), work - right * 0.04), (T(23.5), work - right * 0.04), (T(24.5), None)], ease=10, pole_at=_elb("l", -1))
A.hand(arin, "r", [(T(14.5), None), (T(15.5), work + right * 0.07 + up * 0.08),     # right hand works right over the palm
                   (T(17.0), work + right * 0.01 + up * 0.06), (T(18.5), work + right * 0.04 + up * 0.04),
                   (T(20.0), work - right * 0.01 + up * 0.03), (T(21.5), work + right * 0.03 + up * 0.05),
                   (T(23.5), work + right * 0.02), (T(24.5), None)], ease=10, pole_at=_elb("r", 1))
# rubs his eyes (27–29.5) then dials (29.5–34): right hand to the eyes, then phone held low in both hands
A.hand(arin, "r", [(T(26.8), None), (T(27.4), ek + fwd * 0.05 - up * 0.01), (T(29.2), ek + fwd * 0.05), (T(29.8), None)], ease=8)
dis_m = P.mat("MAT_Disinfectant", (0.85, 0.9, 0.95), rough=0.2, alpha=0.8)
bottle = P.cyl((0, 0, 0), (0, 0, 0.16), 0.03, dis_m, "PROP_DISINFECTANT_BOTTLE", 16)
bottle.location = work + right * 0.25 - up * 0.3
sc.frame_set(T(15.5))
A.carry(bottle, arin, "r", T(15.5), T(18.5))
gauze_m = P.mat("MAT_Gauze", (0.95, 0.95, 0.93), rough=0.95)
bandage = P.box((0, 0, 0), (0.085, 0.06, 0.03), gauze_m, "PROP_GAUZE_ON_PALM")
bandage.parent = arin.rig; bandage.parent_type = "BONE"; bandage.parent_bone = "hand_l"; bandage.location = (0, 0.05, 0)
bandage.scale = (0.01, 0.01, 0.01); bandage.keyframe_insert("scale", frame=T(19.5))
bandage.scale = (1, 1, 1); bandage.keyframe_insert("scale", frame=T(23.0))

# ---------------------------------------------------------------- the phone: screens per state, in his right hand
st = {k: os.path.join(TEX, f"sc005_{k}.png") for k in ("dial", "off", "ring", "call", "fail")}
phone.screen_call(st["dial"], label="نیکا", sub="در حال شماره‌گیری…")
phone.screen_call(st["off"], label="نیکا", sub="خاموش است")
phone.screen_call(st["ring"], label="شماره‌ی ناشناس", sub="تماس ورودی…")
phone.screen_call(st["call"], label="شماره‌ی ناشناس", sub="در حال مکالمه")
phone.screen_call(st["fail"], label="شماره‌ی ناشناس", sub="تماس برقرار نشد")
ph = phone.build(st["dial"], strength=0.6)
img = bpy.data.materials[ph["screen_mat"]].node_tree.nodes[ph["screen_tex"]].image
PHASES = [(T(29.5), "dial"), (T(32.0), "off"), (T(34.0), "ring"), (T(39.6), "call"), (T(62.0), "fail")]


def _screen(scene, *_):
    f = scene.frame_current
    k = "dial"
    for f0, name in PHASES:
        if f >= f0:
            k = name
    if img.filepath != st[k]:
        img.filepath = st[k]; img.reload()


bpy.app.handlers.frame_change_pre.append(_screen)
sc.frame_set(T(29.6))
hold = ek + fwd * 0.26 - up * 0.36 + right * 0.04          # POV: low in front of him, elbow down: his arm out of the view
ph.location = hold; ph.rotation_mode = "QUATERNION"; ph.rotation_quaternion = (ek - hold).normalized().to_track_quat("Z", "Y")
A.hand(arin, "r", [(T(29.6), None), (T(30.2), hold + right * 0.03), (T(39.4), hold + right * 0.03), (T(76.6), hold + right * 0.03 - up * 0.04),   # POV: call on speaker, phone low
                   (T(77.2), None)], ease=6, pole_at=_elb("r", 1))
A.carry(ph, arin, "r", T(30.2), F1)
ph.location = hold - up * 5.0; ph.keyframe_insert("location", frame=F0); ph.keyframe_insert("location", frame=T(29.5))   # in his pocket
ph.location = hold; ph.keyframe_insert("location", frame=T(29.6))

# a soft cold fill on his face for the call (the street light through the window would reach the aisle)
P.area_light(CB + Vector((1.4, -0.9, 1.9)), CB + Vector((0, 0, 1.3)), 25, size=1.2, color=(0.75, 0.82, 1.0), name="PH_FaceFill")

# ---------------------------------------------------------------- face, lips, look
LS = lipsync.Voices(fps=FPS)
for who, name, t0 in LINES:
    if who == "arin":
        LS.add("arin", os.path.join(VOICE, name + ".wav"), start=t0)
A.face(arin, F0, F1, lambda f, t: dict(worry=(1.2 if f < T(40) else (1.7 if f > T(55) else 1.4)),
                                         talking=LS.level("arin", t)))
A.look(arin, T(8.5), T(13.5), lambda f: TV + Vector((0, 0, -0.2)), weight=0.5)          # a glance at the TV
A.look(arin, T(77.2), F1 - 2, lambda f: DOOR + Vector((0, 0, 1.2)), weight=0.75)       # the hits on the door

# ---------------------------------------------------------------- memory flash: a white corridor far from the set
FL = Vector((200.0, 0.0, 0.0))
white = P.mat("MAT_FlashWhite", (0.95, 0.96, 0.97), rough=0.8, emit=(1, 1, 1), strength=1.5)
P.plane(FL, (3, 30), white, name="FL_Floor")
for sx in (-1.5, 1.5):
    P.box(FL + Vector((sx, 0, 1.5)), (0.1, 30, 3), white, "FL_Wall")
import cast as C
kid = C.spawn("kian")
kid.rig.location = FL + Vector((0.15, 0, 0)); kid.rig.rotation_euler = (0, 0, math.radians(180))
small = C.spawn("kian")
small.rig.location = FL + Vector((-0.35, 0.1, 0)); small.rig.rotation_euler = (0, 0, math.radians(180)); small.rig.scale = (0.8, 0.8, 0.8)
idle = mocap.load(os.path.join(MOCAP, "breathing_idle.fbx"))
for ch in (kid, small):
    mocap.apply(ch, idle, start=T(23), length=T(28) - T(23), offset=tuple(ch.rig.location), facing=180.0, in_place=True, loop=True)
bpy.context.view_layer.update()
sc.frame_set(T(25))
grip = (kid.rig.matrix_world @ kid.rig.pose.bones["hand_r"].head + small.rig.matrix_world @ small.rig.pose.bones["hand_l"].head) / 2
A.hand(kid, "r", [(T(23), grip), (T(28), grip)], ease=1)
A.hand(small, "l", [(T(23), grip + Vector((0, 0.03, 0))), (T(28), grip + Vector((0, 0.03, 0)))], ease=1)

# ---------------------------------------------------------------- cameras
def cam(name, loc, tgt, lens, f0, dof=None, keys=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c)
    c.location = loc
    c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if dof:
        cd.dof.use_dof = True; cd.dof.focus_distance = dof[0]; cd.dof.aperture_fstop = dof[1]
    if keys:
        for f, l, tg in keys:
            c.location = l; c.rotation_euler = (Vector(tg) - Vector(l)).to_track_quat("-Z", "Y").to_euler()
            c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
    m = sc.timeline_markers.new(name, frame=f0); m.camera = c
    return c


outside = Vector((DOOR.x, DOOR.y - 1.6, 1.6))
cam("CAM5_S1_POV", outside, DOOR + Vector((0.4, 2.0, 1.2)), 24, SHOTS[0][0],
    keys=[(T(0), outside, DOOR + Vector((0.6, 3.0, 1.4))), (T(2.5), DOOR + Vector((0, 0.35, 1.62)), DOOR + Vector((1.4, 3.2, 1.3))),
          (T(4.0), DOOR + Vector((0.3, 1.0, 1.6)), DOOR + Vector((1.6, 0.6, 0.9))),
          (T(7.5), DOOR + Vector((0.5, 1.4, 1.6)), DOOR + Vector((0.4, 0.3, 0.9)))])
cam("CAM5_S2_TV", Vector((0.8, -1.0, 1.55)), TV + Vector((0, 0, -0.15)), 50, SHOTS[1][0], (3.8, 2.8))
cam("CAM5_S3_counter", CB + Vector((2.3, 0.15, 1.15)), Vector((ek.x + 0.2, ek.y, ek.z - 0.35)), 35, SHOTS[2][0], (2.2, 2.8))
cam("CAM5_S4_flash", grip + Vector((0.12, -0.42, 0.06)), grip, 50, SHOTS[3][0], (0.44, 1.6))     # the two hands only
cam("CAM5_S5_CU", ek + fwd * 0.6 + right * 0.15 - up * 0.02, ek - up * 0.04, 50, SHOTS[4][0], (0.62, 2.0))
cam("CAM5_S6_phone", ek + up * 0.04 - right * 0.1 - fwd * 0.04, hold, 50, SHOTS[5][0], ((hold - ek).length, 2.8))   # over his shoulder onto the screen
# the call: he kneels facing +X (39–43.4), then paces in the aisle turning between +X and −X (probe 29 Nov).
# Cameras stay inside the aisle (y 1.45–1.6) on the side his face points; the old single 38 s dolly started inside
# the drawer cabinet (black frames) and then showed the back of his head.
AISLE_Y = 1.52
CAM_X = {"A": 1.35, "B": -1.4}                      # +X side / −X side of the aisle
_hb = lambda f: (sc.frame_set(f), arin.rig.matrix_world @ arin.rig.pose.bones["head"].head)[1]
CALL0, CALL1 = SHOTS[6][0], SHOTS[10][1]
_smp = []
for _f in range(CALL0, CALL1 + 1, 6):              # which way his face points, every 1/4 s
    _e = eyes_at(_f); _smp.append((_f, (_e - _hb(_f)).x, _e))
_segs = []
for _f, _dx, _e in _smp:
    _side = "A" if _dx >= 0 else "B"
    if not _segs or _segs[-1][1] != _side:
        _segs.append([_f, _side])
_merged = []                                        # no shot under 2 s: a short turn stays in the running shot
for _i, (_f, _side) in enumerate(_segs):
    _end = _segs[_i + 1][0] if _i + 1 < len(_segs) else CALL1 + 1
    if _merged and (_end - _f < 48 or _merged[-1][1] == _side):
        continue
    _merged.append([_f, _side])
_merged[0][0] = CALL0
CALL_CUTS = []
for _i, (_f0, _side) in enumerate(_merged):
    _f1 = (_merged[_i + 1][0] if _i + 1 < len(_merged) else CALL1 + 1) - 1
    _pts = [(f, e) for f, dx, e in _smp if _f0 <= f <= _f1 + 6] or [(_f0, eyes_at(_f0))]
    _keys = []
    for _k, (f, e) in enumerate(_pts):              # camera height and aim follow his eyes (smoothed)
        _win = [p[1] for p in _pts[max(0, _k - 2): _k + 3]]
        _em = sum(_win, Vector()) / len(_win)
        _loc = Vector((CAM_X[_side], AISLE_Y, _em.z + 0.04))
        _keys.append((max(f, _f0), _loc, Vector((_em.x, (_em.y + 1.66) / 2, _em.z - 0.05))))
    _d = (_keys[0][1] - _keys[0][2]).length
    cam(f"CAM5_S7_{_i:02d}{_side}", _keys[0][1], _keys[0][2], 40 if _side == "A" else 45, _f0, (_d, 2.8), keys=_keys)
    CALL_CUTS.append((_f0, _f1, _side))
print("CALL_CUTS", CALL_CUTS)
cam("CAM5_S8_med", Vector((-1.2, -0.6, 1.45)), Vector((CB.x + 0.3, CB.y, 1.3)), 35, SHOTS[11][0], (2.6, 4.0))

if os.environ.get("ZC_HANDPROBE") == "1":                   # where his hands really are vs. their targets
    for t in (16.0, 18.0, 21.0, 31.0, 36.0):
        sc.frame_set(T(t)); P_ = lambda b: arin.rig.matrix_world @ arin.rig.pose.bones[b].head
        print("HANDPROBE", t, "eyes", tuple(round(v, 2) for v in eyes_at(T(t))), "work", tuple(round(v, 2) for v in work),
              "hold", tuple(round(v, 2) for v in hold), "hand_l", tuple(round(v, 2) for v in P_("hand_l")),
              "hand_r", tuple(round(v, 2) for v in P_("hand_r")), "elbow_r", tuple(round(v, 2) for v in P_("lowerarm_r")),
              "sh_l", tuple(round(v, 2) for v in P_("upperarm_l")))
    sys.exit(0)
if os.environ.get("ZC_PROBE") == "1":                      # where Arin's face points during the call (camera planning)
    import math as _m
    for _t in range(37, 78):
        _e = eyes_at(T(_t)); _h = arin.rig.matrix_world @ arin.rig.pose.bones["head"].head
        _d = _e - _h; _ang = _m.degrees(_m.atan2(_d.y, _d.x))
        print("PROBE t", _t, "eyes", tuple(round(v, 2) for v in _e), "face_deg", round(_ang))
    print("PROBE CB", tuple(CB), "TV", tuple(TV), "DOOR", tuple(DOOR))
    sys.exit(0)
# ---------------------------------------------------------------- render (the flash shot gets a blown-out exposure)
sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
ex = sc.view_settings
ex.exposure = 1.6; ex.keyframe_insert("exposure", frame=SHOTS[3][0] - 1)
ex.exposure = 2.5; ex.keyframe_insert("exposure", frame=SHOTS[3][0])   # QC: 3.2 was pure white
ex.keyframe_insert("exposure", frame=SHOTS[3][1])
ex.exposure = 1.6; ex.keyframe_insert("exposure", frame=SHOTS[3][1] + 1)
try:
    sc.eevee.use_raytracing = True
except Exception:
    pass
OUT = os.path.join(HERE, "out", "sc005"); os.makedirs(OUT, exist_ok=True)
sc.render.image_settings.file_format = "PNG"
# POV gaze: the door he shoves -> the shelf he drags -> ahead -> the TV -> ahead -> his left palm (gauze) -> the phone
# (memory flash keeps its own shot) -> on the call his head moves freely -> the door when it is hit
_b = lambda ch, b, dz=0.0: (lambda f: (ch.rig.matrix_world @ ch.rig.pose.bones[b].head) + Vector((0, 0, dz)))
_phone = lambda f: ph.matrix_world.translation.copy()
def _call_look(f):
    from mathutils import Matrix
    base = DOOR.lerp(TV, 0.42 + 0.3 * math.sin(f * 0.017)) + Vector((0, 0, 1.0 + 0.1 * math.sin(f * 0.033)))
    e = arin.rig.matrix_world @ arin.rig.pose.bones["head"].head + Vector((0, 0, 0.08))
    h = arin.rig.matrix_world @ arin.rig.pose.bones["hand_r"].head
    d = base - e; dh = h - e
    d2, dh2 = Vector((d.x, d.y, 0)).normalized(), Vector((dh.x, dh.y, 0)).normalized()
    ang = d2.angle(dh2) if dh2.length > 0 else math.pi
    lim = math.radians(40)
    if ang < lim:                                   # turn the look away from the phone hand
        sgn = 1 if dh2.cross(d2).z >= 0 else -1
        d2 = Matrix.Rotation(sgn * (lim - ang), 3, "Z") @ d2
    return e + d2 * 3.0 + Vector((0, 0, d.z / max(0.01, d.length) * 3.0))


GAZE = [(1, "ahead"), (T(1.4), lambda f: shelf.matrix_world.translation + Vector((0, 0, 0.9)), 14),
        (T(3.2), DOOR + Vector((0.2, 0, 1.3)), 16), (T(7.9), "ahead", 12), (T(8.6), TV + Vector((0, 0, -0.2)), 16), (T(12.6), "ahead", 16),
        (T(14.8), _b(arin, "hand_l"), 18), (T(27.2), None, 10), (T(29.0), _phone, 12), (T(39.5), lambda f: DOOR.lerp(TV, 0.42 + 0.3 * math.sin(f * 0.017)) + Vector((0, 0, 1.0 + 0.1 * math.sin(f * 0.033))), 24),   # door <-> lit TV, never toward the hand at his ear
        (T(77.2), DOOR + Vector((0, 0, 1.2)), 6)]
import pov_cam; OUT = pov_cam.hook(sc, arin, OUT, gaze=GAZE, max_turn=50,
                                   keep=[(SHOTS[3][0], SHOTS[4][0] - 1, "CAM5_S4_flash")])      # style law: POV only
if MODE == "layout":
    sc.eevee.taa_render_samples = 8
    sc.render.resolution_x, sc.render.resolution_y = 640, 360
    frames = os.environ.get("LAYOUT_FRAMES")
    picks = [int(x) for x in frames.split(",")] if frames else [(a + b) // 2 for a, b in SHOTS]
    for f in picks:
        sc.frame_set(f)
        mk = max((m for m in sc.timeline_markers if m.frame <= f and m.camera), key=lambda m: m.frame, default=None)
        if mk:
            sc.camera = mk.camera
        sc.render.filepath = os.path.join(OUT, f"layout_f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if MODE in ("preview", "final"):
    sc.frame_start = int(os.environ.get("PREV_START", F0)); sc.frame_end = int(os.environ.get("PREV_END", F1))
    if MODE == "preview":
        sc.eevee.use_raytracing = False
        sc.eevee.taa_render_samples = 6; sc.frame_step = 2
        sc.render.resolution_x, sc.render.resolution_y = 480, 270
        sc.render.filepath = os.path.join(OUT, "prev_")
    else:
        sc.eevee.taa_render_samples = int(os.environ.get("FINAL_SAMPLES", 32))
        sc.render.resolution_x, sc.render.resolution_y = 1280, 720
        import finalize; finalize.apply(sc, -0.0)
        sc.render.filepath = os.path.join(OUT, "f_")
    bpy.ops.render.render(animation=True)
