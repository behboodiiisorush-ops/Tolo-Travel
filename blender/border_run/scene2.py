"""
«شبِ مرز» with the permanent cast (real hands with five fingers, comic faces): me behind the wheel of the Saina
(Mixamo `driving`, hands held on the rim with IK), Raha beside me (`sitting_idle` + look-at + IK for pointing /
covering her head), two guards at the checkpoint (`pistol_walk` frozen as an aim, rifles in their hands), and in
the forest Raha running ahead of me (`walking_3` sped up along the path).  Sets, dashboard, cracks, world and
helicopter come from scene.py.  EEVEE.

    ../cast/bpy.sh scene2.py --save | --still 49,361
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.append(os.path.join(HERE, "..", "shelter3"))
import scene as S  # noqa: E402  (sets + beats; its build() is not run)
from common import D, empty, place_rod, rod, show, toon, glow_mat, ball, box  # noqa: E402,F401
import cast  # noqa: E402
import anim  # noqa: E402
import mocap2 as MC  # noqa: E402
import mpfb_tools as MT  # noqa: E402
from captions import CAPTIONS, END, KEY_OF  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
FPS = 24
N = int(END * FPS)
at = S.at


def T(t):
    return int(round(t * FPS)) + 1


def span(t0, t1):
    return T(t1) - T(t0) + 1


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N

# ------------------------------------------------------------------ sets from scene.py
car = S.build_car()
holes, long_crack = S.build_cracks(car["glass"])
hw, arm = S.build_highway()
forest, sil = S.build_forest()
heli, rotor = S.build_helicopter()
heli.scale = (1.6, 1.6, 1.6)
spot = [o for o in heli.children if o.type == "LIGHT"][0]
lamp_on = [o for o in heli.children if o.name.startswith("Searchlight")]
target = empty("Search target", (0, 0, 1.0))
con = spot.constraints.new("TRACK_TO")
con.target, con.track_axis, con.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"
# the toy hands of scene.py are not used: the cast's own hands hold the wheel
for side, h, th, fa, cf in car["hands"]:
    for o in (h, th, fa, cf):
        bpy.data.objects.remove(o, do_unlink=True)

# ------------------------------------------------------------------ cast
CL = {k: MC.load(os.path.join(HERE, "..", "mocap", k + ".fbx")) for k in (
    "driving", "sitting_idle", "walking_3", "pistol_walk", "nervously_look_around")}
me = cast.spawn("me")
raha = cast.spawn("raha")
cast.cartoon_face(raha)
guards = [cast.spawn("soldier", name=f"Guard{i}", quality="extra") for i in range(2)]


def play(ch, clip, start, length, **kw):
    MC.apply(ch, clip, start=start, length=length, step=1, **kw)


# me: driving in the driver's seat until I get out
DRV = Vector((-0.37, -0.42, 0.0))
play(me, CL["driving"], 1, span(0, S.EXIT0 + 0.2), offset=DRV, facing=0, in_place=True, loop=True)
MC.flush(me)
sc.frame_set(1)
bpy.context.view_layer.update()
pelvis = me.bone("pelvis")
lift = 0.56 - pelvis.z                           # hips onto the seat cushion
hl, hr = me.bone("hand_l"), me.bone("hand_r")
for o in [me.rig]:
    pass
# move the whole driver so his hands meet the rim of the wheel
mid = (hl + hr) / 2
shift = Vector((S.WHEEL_C.x - mid.x, S.WHEEL_C.y - 0.05 - mid.y, 0))
fc_loc = me.rig.animation_data.action
me.rig.delta_location = (shift.x, shift.y, lift)
bpy.context.view_layer.update()
EYE = me.bone("head") + Vector((0, 0.11, 0.07))
S.EYE = EYE
# hands on the rim with IK (targets ride on the spinning wheel)
for side, ang in (("l", 145), ("r", 35)):
    tgt = empty(f"Grip {side}")
    MT_parent = car["spin"]
    tgt.parent = MT_parent
    tgt.location = (0.185 * math.cos(D(ang)), 0.185 * math.sin(D(ang)), 0.03)
    ik = me.rig.pose.bones[f"hand_{side}"].constraints.new("IK")
    ik.target, ik.chain_count, ik.use_tail = tgt, 2, True
    for t_, v_ in ((0, 1.0), (S.EXIT0 - 0.1, 1.0), (S.EXIT0 + 0.2, 0.0)):
        ik.influence = v_
        ik.keyframe_insert("influence", frame=T(t_))
# hide my own head, hair and eyes from my camera: mask the body above the neck, drop hair/brows/eyes
neck_z = me.rig.matrix_world.inverted() @ (me.bone("neck_01") + Vector((0, 0, 0.03)))
for o in me.objects:
    if o.type != "MESH":
        continue
    if o == me.body or "clothes" in o.name.lower() or "jacket" in o.name.lower() or "jeans" in o.name.lower() or "shoes" in o.name.lower():
        vg = o.vertex_groups.new(name="pov_visible")
        mw = o.matrix_world
        inv = me.rig.matrix_world.inverted()
        keep = []
        for v in o.data.vertices:
            p_ = inv @ (mw @ v.co)
            if p_.z < neck_z.z - 0.2 or abs(p_.x) > 0.25:      # lap and arms; no shoulders/collar near the lens
                keep.append(v.index)
        vg.add(keep, 1.0, "REPLACE")
        mk = o.modifiers.new("POV mask", "MASK")
        mk.vertex_group = "pov_visible"
    else:
        o.hide_render = True
me.objects = [o for o in me.objects if not o.hide_render]     # hair, brows, eyes stay hidden for good
for f, v in ((1, False), (T(S.EXIT0 + 0.15), True)):
    me.hide(f, v)
me.flush()

# Raha: in the passenger seat, then (after the cut to the forest stop) running ahead of me
RSEAT = Vector((0.4, -0.42, 0.0))
play(raha, CL["sitting_idle"], 1, span(0, S.EXIT0 + 0.3), offset=RSEAT, facing=0, in_place=True, loop=True)
SPEED = 3.4


def raha_place(j):
    t = S.EXIT0 + 0.3 + j / FPS
    return S.raha_out_pos(t), -math.degrees(math.atan2(-0.06, 1))


play(raha, CL["walking_3"], T(S.EXIT0 + 0.3), span(S.EXIT0 + 0.3, S.RUN1 - 0.6), in_place=True, loop=True, speed=1.75,
     place=raha_place)
play(raha, CL["nervously_look_around"], T(S.RUN1 - 0.6), span(S.RUN1 - 0.6, END), in_place=True,
     offset=S.raha_out_pos(S.RUN1 - 0.6), facing=-15)
MC.flush(raha)
sc.frame_set(1)
bpy.context.view_layer.update()
rp = raha.bone("pelvis")
raha_lift = 0.56 - rp.z
# seated lift only while in the car
for t_, z_ in ((0, raha_lift), (S.EXIT0 + 0.25, raha_lift), (S.EXIT0 + 0.3, 0.0)):
    raha.rig.delta_location = (0, 0, z_)
    raha.rig.keyframe_insert("delta_location", index=2, frame=T(t_))

# guards: aiming (a frame of pistol_walk, both hands together in front), then diving aside
for i, g in enumerate(guards):
    gx = (-4.8, 5.2)[i]
    play(g, CL["pistol_walk"], 1, span(0, S.CUT_T), in_place=True, speed=0.05,
         place=lambda j, gx=gx: (Vector((gx + math.copysign(2.5, gx) * smooth(((j / FPS) - (S.BREAK_T - 0.8)) / 0.6),
                                         S.CP - 7.5 - S.travelled(j / FPS), 0)), 180 + (-12 if gx < 0 else 12)))
    MC.flush(g)
    for f, v in ((1, False), (T(S.CUT_T), True)):
        g.hide(f, v)
    g.flush()
RIFLES, FLASHES = [], []
for i, g in enumerate(guards):
    r = rod((0, 0, 0), (0, 0.8, 0), 0.03, toon("Rifle", (0.05, 0.05, 0.05), 0.02), "Rifle")
    r.location = g.bone("hand_r")
    MT.attach(r, g.rig, "hand_r")
    fl = ball((0, 0, 0), 0.14, glow_mat("Muzzle flash", (1.0, 0.85, 0.4), 40.0), "Muzzle flash")
    RIFLES.append(r)
    FLASHES.append(fl)

# heads look at things
def look_rig(ch, name):
    e = empty("Look " + name)
    for bn, inf in (("head", 0.7), ("neck_01", 0.35)):
        c = ch.rig.pose.bones[bn].constraints.new("DAMPED_TRACK")
        c.target, c.track_axis, c.influence = e, "TRACK_Z", inf
    return e


LR = look_rig(raha, "raha")
PT = empty("Raha point")
ikr = raha.rig.pose.bones["hand_r"].constraints.new("IK")
ikr.target, ikr.chain_count, ikr.use_tail = PT, 3, True
ikl = raha.rig.pose.bones["hand_l"].constraints.new("IK")
PL = empty("Raha left hand")
ikl.target, ikl.chain_count, ikl.use_tail = PL, 3, True

# ------------------------------------------------------------------ faces (talking from the caption windows until
# the recorded voices are cut; then lipsync.py takes over)
try:
    import lipsync  # noqa: E402
    LS = lipsync.Voices(fps=FPS)
    for k, who, _ in [(k, w, x) for k, w, x in __import__("captions").LINES]:
        p = os.path.join(HERE, "voices", "clips", k + ".wav")
        if os.path.exists(p):
            LS.add(who, p, KEY_OF[k][0])
except Exception:  # noqa: BLE001
    LS = None


def talk(who, t):
    if LS is not None and getattr(LS, "clips", None):
        try:
            return LS.level(who, t)
        except Exception:  # noqa: BLE001
            pass
    for a, b, w, _ in CAPTIONS:
        if w == who and a <= t <= b:
            return 0.55 + 0.45 * abs(math.sin(t * 11.0))
    return 0.0


rs = random.Random(8)
shake = [(rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1)) for _ in range(N + 3)]
cam_data = bpy.data.cameras.new("POV")
cam_data.lens = 14
cam_data.sensor_fit = "VERTICAL"
cam_data.sensor_height = 36
cam_data.clip_start = 0.02
cam = bpy.data.objects.new("POV camera", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "XYZ"


def raha_head(t):
    if t < S.EXIT0 + 0.3:
        return RSEAT + Vector((0, 0.05, 1.22))
    return S.raha_out_pos(t) + Vector((0, 0, 1.55))


# odometer
last = [None] * 6
for f in range(1, N + 1):
    t = (f - 1) / FPS
    val = int((S.ODO0 + S.travelled(t) / 1000.0) * 10)
    for pos, ch in enumerate(f"{val:06d}"[-6:]):
        if ch != last[pos]:
            for d, o in enumerate(car["odo"][pos]):
                o.scale = (1, 1, 1) if str(d) == ch else (0.001, 0.001, 0.001)
                o.keyframe_insert("scale", frame=f)
                if f > 1:
                    o.scale = (1, 1, 1) if str(d) == last[pos] else (0.001, 0.001, 0.001)
                    o.keyframe_insert("scale", frame=f - 1)
            last[pos] = ch

for f in range(1, N + 1):
    t = (f - 1) / FPS
    s = S.travelled(t)
    forest_phase = t >= S.CUT_T
    hw.location = (0, -s, 0) if not forest_phase else (0, -s, -500)
    hw.keyframe_insert("location", frame=f)
    forest.location = (0, -(S.travelled(t) - S.travelled(S.STOP_T)), 0) if forest_phase else (0, 0, -500)
    forest.keyframe_insert("location", frame=f)
    for k, piece in enumerate(arm):
        if t < S.BREAK_T:
            piece.rotation_euler = (0, 0, 0)
            piece.delta_location = (0, 0, 0)
        else:
            dt = t - S.BREAK_T
            dirx = (-1, 0.3, 1)[k]
            z = max(-0.9, 3.5 * dt - 4.9 * dt * dt)
            piece.delta_location = (dirx * 4 * dt, 9 * dt + 2 * k * dt, z)
            piece.rotation_euler = (D(200 * dt * (1 + k)), D(-90 * dt), D(140 * dt * dirx))
        piece.keyframe_insert("delta_location", frame=f)
        piece.keyframe_insert("rotation_euler", frame=f)
    for k, h in enumerate(holes):
        show([h], f, t >= S.SHOTS[k])
    show([long_crack], f, t >= S.BREAK_T)
    # helicopter
    hp = S.heli_pos(t) if not forest_phase else S.heli_forest(t)
    if t < S.HELI_IN and not forest_phase:
        hp = Vector((-40, -60, 30))
    heli.location = hp
    heli.rotation_euler = (D(-8), D(4 * math.sin(t * 0.6)), D(-20 + 10 * math.sin(t * 0.3)))
    heli.keyframe_insert("location", frame=f)
    heli.keyframe_insert("rotation_euler", frame=f)
    rotor.rotation_euler = (0, 0, t * 25.0)
    rotor.keyframe_insert("rotation_euler", frame=f)
    if forest_phase:
        tgt = Vector((-3 + 6 * math.sin(t * 0.9), 18 + 10 * math.sin(t * 0.55), 0))
        lit = t >= S.STOP_T + 1.0
    else:
        tgt = Vector((0, 0.3, 1.0)) + Vector((0.6 * math.sin(t * 1.7), 0.8 * math.sin(t * 1.1), 0))
        lit = S.SEARCH_T <= t < S.LIGHTS_OFF + 1.5
    target.location = tgt
    target.keyframe_insert("location", frame=f)
    spot.data.energy = 90000 if lit else 0.0
    spot.data.keyframe_insert("energy", frame=f)
    show(lamp_on, f, lit)
    # dashboard
    v = S.kmh(t)
    for (root, piv, vmax), val in ((car["spd"], v), (car["tac"], S.rpm(t))):
        piv.rotation_euler = (0, 0, D(225 - 270 * min(1.0, val / vmax)))
        piv.keyframe_insert("rotation_euler", frame=f)
    blink = S.BLINK0 <= t < S.CUT_T + 0.8 and int((t - S.BLINK0) * 2.6) % 2 == 0
    for sx, a in car["arrows"]:
        show([a], f, blink and sx > 0)
    show([car["beam_lamp"]], f, t < S.LIGHTS_OFF)
    show([car["red_lamp"]], f, t >= S.STOP_T - 0.2)
    for l_ in car["heads"]:
        l_.data.energy = 25000 if t < S.LIGHTS_OFF else 0.0
        l_.data.keyframe_insert("energy", frame=f)
    car["spin"].rotation_euler = (0, 0, D(-S.steer(t)))
    car["spin"].keyframe_insert("rotation_euler", frame=f)
    car["door"].rotation_euler = (0, 0, D(-65 * S.seg(t, S.EXIT0, S.EXIT0 + 0.6)))
    car["door"].keyframe_insert("rotation_euler", frame=f)
    # guards: flashes on the shots
    for i, fl in enumerate(FLASHES):
        fire = any(st - 0.06 <= t < st + 0.05 for st in S.SHOTS) and (i == 0 or t > S.SHOTS[1] - 0.1)
        gx = (-4.8, 5.2)[i]
        fl.location = Vector((gx + 0.15 * (1 if gx < 0 else -1), S.CP - 7.5 - s - 1.0, 1.35))
        fl.keyframe_insert("location", frame=f)
        show([fl], f, fire and not forest_phase)
    # camera
    pos, yaw, pitch = S.cam_state(t, raha_head)
    amp = 0.18 + 0.25 * min(1.0, v / 150)
    for st in S.SHOTS:
        if st <= t < st + 0.35:
            amp += 2.0 * (1 - (t - st) / 0.35)
    if S.BREAK_T <= t < S.BREAK_T + 0.6:
        amp += 4.0 * (1 - (t - S.BREAK_T) / 0.6)
    if S.STOP_T - 0.6 <= t < S.STOP_T + 0.3:
        amp += 1.5
    if t >= S.EXIT1:
        amp += 0.8 * (1 - S.seg(t, S.RUN1 - 1, S.RUN1))
    sx_, sy_, sz_ = shake[f]
    cam.location = pos
    cam.rotation_euler = (D(90 + pitch + sx_ * amp), D(sy_ * amp * 0.5), D(yaw + sz_ * amp))
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    # Raha's look, pointing, covering her head
    in_car = t < S.EXIT0 + 0.3
    if in_car:
        hd = RSEAT + Vector((0, 0.05, 1.22))
        back = max(S.seg(t, at("r1") - 0.3, at("r1")) * (1 - S.seg(t, at("n1"), at("n1") + 0.6)),
                   S.seg(t, at("r6") - 0.3, at("r6")) * (1 - S.seg(t, at("r6", 1), at("r6", 1) + 0.5)))
        up = S.seg(t, at("r2") - 0.2, at("r2")) * (1 - S.seg(t, at("r3") - 0.3, at("r3")))
        point = S.seg(t, at("r3") - 0.2, at("r3")) * (1 - S.seg(t, at("n3", 1), at("n3", 1) + 0.3))
        cower = S.seg(t, S.SHOTS[0] - 0.1, S.SHOTS[0] + 0.25) * (1 - S.seg(t, at("n4"), at("n4") + 0.6))
        right = S.seg(t, at("r7") - 0.2, at("r7")) * (1 - S.seg(t, S.CUT_T, S.CUT_T + 0.5))
        to_me = S.seg(t, at("r8") - 0.3, at("r8"))
        lk = hd + Vector((0, 3, 0))
        lk = lk.lerp(hd + Vector((0.6, -3, 0.2)), back)
        lk = lk.lerp(hd + Vector((-0.5, 2, 3)), up)
        lk = lk.lerp(hd + Vector((0, 3, -2.5)), cower)
        lk = lk.lerp(hd + Vector((2.5, 2, 0)), right)
        lk = lk.lerp(EYE, max(to_me, S.seg(t, at("r5"), at("r5") + 0.3) * (1 - S.seg(t, at("r5", 1), at("r5", 1) + 0.3))))
        LR.location = lk
        PT.location = hd + Vector((0.05, 0.75, -0.15)) if point > 0.3 else (hd + Vector((0.55, 0.5, -0.2)) if right > 0.3 else hd + Vector((0.15, -0.05, 0.05)))
        PL.location = hd + Vector((-0.12, 0.05, 0.08))
        ikr.influence = max(point, right, cower)
        ikl.influence = cower
    else:
        LR.location = raha_head(t) + Vector((0, 4, -0.2)) if t < at("r9") - 0.2 else EYE * 0 + S.cam_state(t, raha_head)[0]
        ikr.influence = 0.0
        ikl.influence = 0.0
    for o, path in ((LR, "location"), (PT, "location"), (PL, "location")):
        o.keyframe_insert(path, frame=f)
    ikr.keyframe_insert("influence", frame=f)
    ikl.keyframe_insert("influence", frame=f)
    # faces
    worry = 1.6 if t < S.SHOTS[0] else (2.4 if t < S.CUT_T else 1.8)
    st = dict(t=t, seed=raha.seed, talking=talk("Raha", t), worry=worry)
    for k, val in anim.face(st).items():
        if k in raha.keys:
            raha._put(raha.body.data.shape_keys, f'key_blocks["{k}"].value', 0, f, max(0.0, min(1.0, val)))
    # the shadow behind the cabin window
    sil.location.x = -6.5 - 1.4 + 0.35 * math.sin(t * 0.9)
    sil.keyframe_insert("location", frame=f)
    show([sil], f, t >= S.RUN1 - 0.5)
raha.flush()

# text -> mesh
bpy.ops.object.select_all(action="DESELECT")
fonts = [o for o in bpy.data.objects if o.type == "FONT"]
for o in fonts:
    o.select_set(True)
bpy.context.view_layer.objects.active = fonts[0]
bpy.ops.object.convert(target="MESH")

# street lamps light the road; a soft blue glow from the dashboard on my hands
for o in list(hw.children):
    if o.name.startswith("Lamp head"):
        l = bpy.data.lights.new("Street light", "POINT")
        l.energy, l.color, l.shadow_soft_size = 2500, (1.0, 0.72, 0.4), 0.4
        lo = bpy.data.objects.new("Street light", l)
        sc.collection.objects.link(lo)
        lo.parent = hw
        lo.location = o.location + Vector((0, 0, -0.4))
l = bpy.data.lights.new("Dash fill", "POINT")
l.energy, l.color, l.shadow_soft_size = 12, (0.55, 0.75, 1.0), 0.2
lo = bpy.data.objects.new("Dash fill", l)
sc.collection.objects.link(lo)
lo.location = (-0.37, 0.25, 1.05)
# night, EEVEE
bpy.ops.object.light_add(type="SUN", rotation=(D(55), D(-15), D(30)))
moon = bpy.context.object
moon.data.energy = 0.35
moon.data.color = (0.55, 0.65, 0.9)
world = bpy.data.worlds.new("Night")
sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.03, 0.04, 0.08, 1)
sc.render.engine = "BLENDER_EEVEE"
ee = sc.eevee
ee.taa_render_samples = int(os.environ.get("SAMPLES", "24"))
for prop, v in (("use_raytracing", False), ("use_shadows", True), ("use_fast_gi", False)):
    if hasattr(ee, prop):
        setattr(ee, prop, v)
sc.view_settings.view_transform = "AgX"
for tt, ev in ((0.0, 1.2), (S.BLACK_T - 0.05, 1.2), (S.BLACK_T + 0.6, -10.0)):
    sc.view_settings.exposure = ev
    sc.view_settings.keyframe_insert("exposure", frame=int(tt * FPS) + 1)
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.image_settings.file_format = "PNG"
sc.frame_set(1)

if "--still" in argv:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in argv[argv.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s2_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "border_run2.blend"))
