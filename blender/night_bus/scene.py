"""«قانون‌ها — اتوبوس شب» — 10 s first-person clip. 2D-cartoon look (flat cel shading, bold ink outlines,
deep blue / purple / grey night palette, warm orange highlights), fisheye added in post.
Calm, exact motion: everybody stays seated; Arian turns towards me and talks with his hands; I lift my phone.

    ../cast/bpy.sh scene.py --still 12,40,150     -> test/s_XXXX.png
    ../cast/bpy.sh scene.py --save                -> night_bus.blend (render.py renders from it)
Beats (seconds):
  0.0-1.0  the bus rolls through the night; I look down the aisle
  1.0-1.4  hard brake (the camera jolts forward)
  1.4-2.8  Arian turns to me: "why did it stop?"
  2.8-5.0  red / blue lights through the windscreen, a megaphone outside
  5.2-8.4  my phone comes up: an unknown number, rule 8
  8.4-10   Arian leans in to look: "the same number again?"
"""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, os.path.join(HERE, "..", "studio"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import cast, mocap, anim  # noqa: E402
import props as P         # noqa: E402
import toon_look as T     # noqa: E402
import extras             # noqa: E402
from captions import END, speaking  # noqa: E402

cast.STYLE = cast.CARTOON
FPS = 24
N = int(END * FPS)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
MOC = os.path.join(HERE, "..", "mocap")
R = random.Random(8)


def fr(t):
    return int(round(t * FPS)) + 1


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def fcurves_of(owner):
    ad = owner.animation_data
    if not ad or not ad.action:
        return []
    a = ad.action
    if hasattr(a, "fcurves") and len(a.fcurves):
        return list(a.fcurves)
    out = []
    for layer in getattr(a, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                out += list(cb.fcurves)
    return out


CLIP = {}


def clip(name):
    if name not in CLIP:
        CLIP[name] = mocap.load(os.path.join(MOC, name + ".fbx"))
    return CLIP[name]


# ------------------------------------------------------------------ bus (front at y=0, aisle along +Y)
BW, BH, BL = 2.5, 2.25, 12.0
M_ = dict(
    floor=P.mat("Bus floor", (0.2, 0.2, 0.24), 0.8), wall=P.mat("Bus wall", (0.55, 0.56, 0.62), 0.7),
    ceil=P.mat("Bus ceiling", (0.82, 0.83, 0.88), 0.6), panel=P.mat("Bus panel", (0.26, 0.27, 0.33), 0.6),
    seat=P.mat("Seat fabric", (0.12, 0.2, 0.52), 0.95), frame=P.mat("Seat frame", (0.62, 0.63, 0.67), 0.4),
    rack=P.mat("Luggage rack", (0.32, 0.33, 0.4), 0.5), curtain=P.mat("Curtain", (0.12, 0.13, 0.32), 0.95),
    road=P.mat("Road", (0.06, 0.06, 0.08), 0.9), hills=P.mat("Hills", (0.07, 0.07, 0.15), 0.9),
    hills2=P.mat("Far hills", (0.11, 0.11, 0.22), 0.9), grass=P.mat("Verge", (0.05, 0.09, 0.07), 0.9),
    car=P.mat("Car", (0.85, 0.86, 0.9), 0.4), carw=P.mat("Car window", (0.05, 0.05, 0.08), 0.2),
    dash=P.mat("Dashboard", (0.1, 0.1, 0.12), 0.6),
)


def box(loc, size, m, name="Set"):
    return P.box(loc, size, M_[m] if isinstance(m, str) else m, name)


box((0, BL / 2, -0.05), (BW, BL, 0.1), "floor", "Bus floor")
box((0, BL / 2, BH + 0.05), (BW, BL, 0.1), "ceil", "Bus ceiling")
for s in (-1, 1):
    x = s * (BW / 2 + 0.04)
    box((x, BL / 2, 0.45), (0.08, BL, 0.9), "wall", "Bus side low")
    box((x, BL / 2, 2.05), (0.08, BL, 0.4), "wall", "Bus side high")
    for k in range(9):                                   # window pillars
        box((x, 0.6 + k * 1.35, 1.35), (0.09, 0.12, 0.9), "wall", "Window pillar")
    box((s * (BW / 2 - 0.25), BL / 2, 1.88), (0.42, BL, 0.05), "rack", "Luggage rack")
    box((s * (BW / 2 - 0.05), BL / 2, 1.98), (0.06, BL, 0.25), "rack", "Rack wall")
    for k in range(9):
        c = box((s * (BW / 2 - 0.02), 0.6 + k * 1.35 + 0.12, 1.33), (0.03, 0.14, 0.85), "curtain", "Curtain")
# ceiling: light strip + air vents panel (no text)
LIGHT = P.emit("Ceiling light", (0.85, 0.9, 1.0), 3.0)
box((0, BL / 2, BH - 0.01), (0.22, BL - 1.0, 0.02), LIGHT, "Ceiling light strip")
for y in [1.3 + i * 1.8 for i in range(6)]:
    for s in (-1, 1):
        box((s * 0.75, y, 1.84), (0.32, 0.22, 0.04), "panel", "Vent panel")
box((0, BL + 0.04, BH / 2), (BW, 0.08, BH), "wall", "Bus back")
# front: dashboard, windscreen frame (open glass), driver area
box((0, -0.15, 0.55), (BW, 0.5, 0.25), "dash", "Dashboard")
for s in (-1, 1):
    box((s * (BW / 2 - 0.06), 0.0, 1.35), (0.12, 0.12, 1.9), "wall", "A pillar")
box((0, 0.0, 2.15), (BW, 0.12, 0.2), "wall", "Windscreen top")
box((0, 0.6, 1.95), (0.5, 0.06, 0.28), "panel", "Front screen box")


def seat(x, y):
    box((x, y, 0.38), (0.44, 0.46, 0.12), "seat", "Seat cushion")
    box((x, y + 0.26, 0.72), (0.44, 0.1, 0.6), "seat", "Seat back")
    box((x, y + 0.27, 1.07), (0.36, 0.11, 0.1), "frame", "Head rest")
    box((x, y + 0.31, 0.72), (0.44, 0.02, 0.56), "frame", "Seat back shell")
    box((x, y, 0.16), (0.06, 0.06, 0.32), "frame", "Seat leg")


ROWS = [1.6 + i * 0.86 for i in range(12)]
SEATX = (-0.86, -0.42, 0.42, 0.86)
for y in ROWS:
    for x in SEATX:
        seat(x, y)
# outside: road, verges, two layers of hills, a police car stopped ahead
box((0, -30, -0.6), (8, 80, 0.1), "road", "Road")
for s in (-1, 1):
    box((s * 30, -30, -0.62), (52, 80, 0.1), "grass", "Verge")
for i in range(14):
    x = -60 + i * 9.5
    h = R.uniform(5, 11)
    P.sphere((x, -55 + R.uniform(-4, 4), -3), h, M_["hills2"], "Far hill", scale=(1.4, 0.5, 0.6))
for side in (-1, 1):
    for i in range(10):
        y = 12 - i * 9
        P.sphere((side * R.uniform(9, 14), y, -2.5), R.uniform(3, 5), M_["hills"], "Near hill", scale=(1.0, 1.6, 0.7))
CAR = Vector((1.2, -7.5, -0.55))
box(tuple(CAR + Vector((0, 0, 0.45))), (1.8, 4.2, 0.6), "car", "Police car body")
box(tuple(CAR + Vector((0, 0.3, 0.98))), (1.6, 2.0, 0.5), "carw", "Police car cabin")
REDM = P.emit("Bar red", (1.0, 0.1, 0.1), 0.0)
BLUEM = P.emit("Bar blue", (0.1, 0.3, 1.0), 0.0)
bar_r = box(tuple(CAR + Vector((-0.35, 0.3, 1.3))), (0.6, 0.25, 0.12), REDM, "Light bar red")
bar_b = box(tuple(CAR + Vector((0.35, 0.3, 1.3))), (0.6, 0.25, 0.12), BLUEM, "Light bar blue")

# ------------------------------------------------------------------ people: studio cartoon characters
# (MakeHuman body + hand-built round cartoon head, big eyes) like the reference look
import characters as C  # noqa: E402
ME_SEAT = Vector((-0.86, ROWS[5], 0))
AR_SEAT = Vector((-0.42, ROWS[5], 0))
CH = {}
for key, name in (("me_bus", "me"), ("arian_bus", "arian")):
    ch = C.spawn(key, name=name.capitalize())
    T.register(ch, key)
    CH[name] = ch
TOPS = ["elvs_crude_t-shirt_male", "elvs_hooded_sweat_jacket1", "mindfront_knitted_sweater_02", "namuhekam_male_polo_shirt"]
TOPCOL = [(0.85, 0.3, 0.12), (0.15, 0.55, 0.25), (0.9, 0.75, 0.15), (0.55, 0.2, 0.55), (0.2, 0.45, 0.75),
          (0.75, 0.15, 0.15), (0.95, 0.95, 0.95), (0.3, 0.3, 0.35), (0.95, 0.55, 0.15)]
HAIRS = ["short", "messy", "bob", "wavy", "bun"]
HAIRCOL = [(0.06, 0.05, 0.05), (0.75, 0.3, 0.1), (0.3, 0.18, 0.1), (0.55, 0.42, 0.25), (0.08, 0.06, 0.05)]
EXTRA = []
spots = [(-0.86, 0), (0.42, 1), (0.86, 1), (-0.42, 2), (0.86, 3), (-0.86, 3), (0.42, 4), (0.86, 6), (0.42, 7)]
for i, (x, row) in enumerate(spots):
    g = 1.0 if i % 3 else 0.0
    key = f"pax{i}"
    C.SHEET[key] = dict(fa=f"مسافر {i}", desc="passenger", gender=g, age=R.uniform(0.4, 0.6), height=R.uniform(0.4, 0.6),
                        weight=R.uniform(0.4, 0.6), skin=R.choice([(0.86, 0.68, 0.55), (0.8, 0.6, 0.45), (0.6, 0.42, 0.3),
                                                                   (0.88, 0.72, 0.6)]),
                        hair=(R.choice(HAIRS if g < 0.5 else ["short", "messy", "wavy"]), R.choice(HAIRCOL)),
                        clothes={R.choice(TOPS): TOPCOL[i % len(TOPCOL)], "punkduck_male_classic_jeans": (0.15, 0.17, 0.25),
                                 "culturalibre_sneakers": (0.9, 0.9, 0.9)})
    ch = C.spawn(key, name=f"Pax{i}")
    T.register(ch, key)
    EXTRA.append((ch, Vector((x, ROWS[row], 0))))


def sit(ch, t0, t1, pos, facing=180.0, src_from=0.0, name="sitting_idle", **kw):
    mocap.apply(ch, clip(name), start=fr(t0), length=fr(t1) - fr(t0) + 1, offset=tuple(pos), facing=facing,
                loop=True, src_from=src_from, **kw)


# seat height: the clip's hips sit at a chair height; measure once and lift/lower the rig onto the cushion
for ch, pos in EXTRA:
    sit(ch, 0.0, END, pos, src_from=R.uniform(0, 3))
sit(CH["me"], 0.0, END, ME_SEAT, src_from=1.0)
# Arian: still, then turns to me and talks with his hands (sitting_talking), then back to idle leaning in
sit(CH["arian"], 0.0, 1.25, AR_SEAT, src_from=2.0)
sit(CH["arian"], 1.25, 5.2, AR_SEAT, facing=180 - 68, name="sitting_talking", src_from=6.0, blend=8)
sit(CH["arian"], 5.2, END, AR_SEAT, facing=180 - 60, name="sitting_talking", src_from=14.0, blend=8)


def pelvis_z_fix(ch, cushion=0.44):
    """Put the bottom on the cushion: shift the rig so the lowest hip/thigh point sits on the cushion top."""
    rig = ch.rig
    sc.frame_set(fr(0.5))
    th = min((rig.matrix_world @ rig.pose.bones[b].head).z for b in ("thigh_l", "thigh_r"))
    dz = cushion + 0.07 - th
    for fc in fcurves_of(rig):
        if fc.data_path == "location" and fc.array_index == 2:
            for kp in fc.keyframe_points:
                kp.co.y += dz
                kp.handle_left.y += dz
                kp.handle_right.y += dz
    rig.location.z += dz


for ch in [c for c, _ in EXTRA] + [CH["me"], CH["arian"]]:
    pelvis_z_fix(ch)

# ------------------------------------------------------------------ my phone: comes up into the right hand at 5.2 s
glow = P.emit("Phone glow", (0.75, 0.85, 1.0), 5.0)
phone = box((0, 0, 0), (0.07, 0.008, 0.145), P.mat("Phone body", (0.06, 0.06, 0.07), 0.3), "My phone")
scr = P.plane((0, -0.0045, 0), (0.062, 0.13), glow, rot=(math.radians(90), 0, 0), name="My phone screen")
scr.parent = phone
phone.rotation_mode = "QUATERNION"
PH0, PH1 = 5.2, END
rig_me = CH["me"].rig
tgt = P.empty("Phone hand target")
ik = rig_me.pose.bones["lowerarm_r"].constraints.new("IK")
ik.target, ik.chain_count = tgt, 2
for t, v in ((0, 0.0), (PH0, 0.0), (PH0 + 0.6, 1.0), (END, 1.0)):
    ik.influence = v
    ik.keyframe_insert("influence", frame=fr(t))
for f in range(fr(PH0), N + 1):
    sc.frame_set(f)
    mw = rig_me.matrix_world
    head = (mw @ rig_me.pose.bones["head"].matrix).translation
    fwd = Vector((0, -1, 0))
    p = head + fwd * 0.36 + Vector((-0.06, 0, -0.34))
    tgt.location = p
    tgt.keyframe_insert("location", frame=f)
for f in range(fr(PH0), N + 1):
    sc.frame_set(f)
    mw = rig_me.matrix_world
    hb = rig_me.pose.bones["hand_r"]
    h0, h1 = mw @ hb.head, mw @ hb.tail
    head = (mw @ rig_me.pose.bones["head"].matrix).translation + Vector((0, 0, 0.1))
    p = h1 + (h1 - h0).normalized() * 0.05
    phone.location = p
    phone.rotation_quaternion = (head - p).normalized().to_track_quat("-Y", "Z")
    phone.keyframe_insert("location", frame=f)
    phone.keyframe_insert("rotation_quaternion", frame=f)
for o, vis in ((phone, [(0, False), (PH0 + 0.15, True)]), (scr, [(0, False), (PH0 + 0.15, True)])):
    for t, v in vis:
        o.hide_render = not v
        o.keyframe_insert("hide_render", frame=fr(t))
ph_light = bpy.data.objects.new("Phone light", bpy.data.lights.new("Phone light", "POINT"))
sc.collection.objects.link(ph_light)
ph_light.data.color = (0.7, 0.8, 1.0)
ph_light.parent = phone
ph_light.location = (0, -0.12, 0)
for t, e in ((0, 0), (PH0, 0), (PH0 + 0.4, 5), (END, 5)):
    ph_light.data.energy = e
    ph_light.data.keyframe_insert("energy", frame=fr(t))

# ------------------------------------------------------------------ faces (studio face rig: lids, brows, mouth, eyes look)
WORRY = {"me": [(0, 0.3), (1.2, 1.2)], "arian": [(0, 0.3), (1.2, 1.4), (3.0, 1.8), (8.4, 1.6)]}
ME_EYES = lambda: (CH["me"].rig.matrix_world @ CH["me"].rig.pose.bones["head"].matrix).translation + Vector((0, 0, 0.12))
LOOKS_AT = {"arian": [(0.0, lambda: Vector((-0.4, -3.0, 1.2))), (1.3, ME_EYES), (3.0, lambda: Vector((0.4, -2.0, 1.4))),
                      (5.0, ME_EYES), (8.3, lambda: phone.matrix_world.translation)]}
for who, ch in list(CH.items()) + [(f"pax{i}", c) for i, (c, _) in enumerate(EXTRA)]:
    for f in range(1, N + 1, 1):
        t = (f - 1) / FPS
        w = 0.0
        for a, v in WORRY.get(who, [(0, 0.2)]):
            if t >= a:
                w = v
        st = dict(t=t, seed=getattr(ch, "seed", 0), worry=w, talking=speaking(who, t))
        la = None
        for a, fn in LOOKS_AT.get(who, []):
            if t >= a:
                la = fn
        if la is not None:
            sc.frame_set(f)
            st["look_at"] = la()
        elif who.startswith("pax") and t > 3.0:        # everybody looks ahead at the police lights
            st["look_at"] = Vector((0.6, -3.0, 1.4))
        ch.face_pose(f, t, st)
    ch.flush()

# ------------------------------------------------------------------ lights: dim cool cabin, red / blue from ahead from 2.8 s
w = bpy.data.worlds.new("Night")
sc.world = w
w.color = (0.03, 0.03, 0.08)
cabin = P.area_light((0, 5.5, 2.15), (0, 5.5, 0), 120, 1.0, (0.75, 0.8, 1.0), size_y=10.0, name="Cabin light")
moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
sc.collection.objects.link(moon)
moon.data.energy = 0.6
moon.data.color = (0.55, 0.55, 1.0)
moon.rotation_euler = (math.radians(60), 0, math.radians(200))
red = P.area_light((0.6, -2.5, 1.6), (0, 5, 1.2), 0, 1.5, (1.0, 0.12, 0.1), name="Police red")
blue = P.area_light((1.6, -2.5, 1.6), (0, 5, 1.2), 0, 1.5, (0.15, 0.3, 1.0), name="Police blue")
warm = P.area_light((-1.0, 3.0, 1.7), (-0.6, 6.0, 1.0), 25, 0.6, (1.0, 0.6, 0.3), name="Reading lamp (warm)")
for f in range(1, N + 1, 2):
    t = (f - 1) / FPS
    on = int(t / 0.28) % 2
    k = seg(t, 2.8, 3.2)
    red.data.energy = (700 if on else 40) * k
    blue.data.energy = (40 if on else 700) * k
    red.data.keyframe_insert("energy", frame=f)
    blue.data.keyframe_insert("energy", frame=f)
    REDM.node_tree.nodes["Emission"].inputs["Strength"].default_value = (12 if on else 0.5) * k
    BLUEM.node_tree.nodes["Emission"].inputs["Strength"].default_value = (0.5 if on else 12) * k
    REDM.node_tree.nodes["Emission"].inputs["Strength"].keyframe_insert("default_value", frame=f)
    BLUEM.node_tree.nodes["Emission"].inputs["Strength"].keyframe_insert("default_value", frame=f)

# the world outside slides past until the brake (the bus moves, not the camera)
OUTSIDE = [o for o in bpy.data.objects if o.name.startswith(("Road", "Verge", "Far hill", "Near hill", "Police car",
                                                              "Light bar"))]
mover = P.empty("Outside")
for o in OUTSIDE:
    o.parent = mover
for t, y in ((0.0, -14.0), (1.0, -1.6), (1.4, 0.0), (END, 0.0)):
    mover.location = (0, -y, 0)
    mover.keyframe_insert("location", frame=fr(t))

# ------------------------------------------------------------------ POV camera = my eyes
me = CH["me"]
POV_HIDDEN = []
for o in me.objects:
    if o.type == "MESH" and o is not me.body and not any(k in o.name.lower() for k in ("tank", "cargo", "sneaker")):
        if o.animation_data:
            o.animation_data_clear()
        o.hide_render = True
        POV_HIDDEN.append(o)


def head_of(who):
    r = CH[who].rig
    return (r.matrix_world @ r.pose.bones["head"].matrix).translation + Vector((0, 0, 0.08))


def phone_pt():
    return phone.matrix_world.translation + Vector((0, 0, 0.1))


AISLE = Vector((0.0, -1.0, 1.25))
WINDSCREEN = Vector((0.4, -1.5, 1.35))
LOOK = [(0.0, lambda: AISLE), (1.35, lambda: head_of("arian")), (2.9, lambda: WINDSCREEN),
        (5.25, phone_pt), (8.45, lambda: head_of("arian"))]
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.lens = 15                    # wide: the post adds the fisheye bulge
cam.data.sensor_width = 36
cam.data.clip_start = 0.03
rig = me.rig
d_prev, q_prev = None, None
for f in range(1, N + 1):
    t = (f - 1) / FPS
    sc.frame_set(f)
    cur = LOOK[0][1]
    for a, fn in LOOK:
        if t >= a:
            cur = fn
    hm = rig.matrix_world @ rig.pose.bones["head"].matrix
    eye0 = hm.translation + Vector((0, 0.04, 0.13))
    want = (cur() - eye0).normalized()
    d = want if d_prev is None else d_prev.lerp(want, 0.14).normalized()
    d_prev = d
    flat = Vector((d.x, d.y, 0)).normalized()
    eye = eye0 + flat * 0.03
    # the brake throws me forward a little, then back
    jolt = math.sin(math.pi * seg(t, 1.0, 1.45)) * 0.09
    eye += Vector((0, -jolt, -jolt * 0.3))
    # a calm handheld breath (no shaking)
    eye += Vector((0.004 * math.sin(t * 1.3), 0, 0.005 * math.sin(t * 0.9)))
    cam.location = eye
    q = d.to_track_quat("-Z", "Y")
    if q_prev is not None and q_prev.dot(q) < 0:
        q.negate()
    q_prev = q
    cam.rotation_quaternion = q
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)

if "--dbg" in sys.argv:
    for f in (12, 45, 170):
        sc.frame_set(f)
        for who in ("me", "arian"):
            r = CH[who].rig
            hd = (r.matrix_world @ r.pose.bones["head"].matrix).translation
            pv = (r.matrix_world @ r.pose.bones["pelvis"].matrix).translation
            print("DBG", f, who, "head", tuple(round(v, 2) for v in hd), "pelvis", tuple(round(v, 2) for v in pv),
                  "rig", tuple(round(v, 2) for v in r.location), "rz", round(r.rotation_euler[2], 2))
        print("DBG cam", f, tuple(round(v, 2) for v in cam.matrix_world.translation))
    print("DBG rows", ROWS[4], ROWS[5])
    sys.exit(0)

# ------------------------------------------------------------------ look: flat 2D cartoon, bold ink
sc.frame_set(1)
T.SAT = 0.75
T.toonify(sc, samples=int(os.environ.get("SAMPLES", "8")))
glow2 = P.emit("Phone glow 2", (0.75, 0.85, 1.0), 4.0)
scr.data.materials.clear()
scr.data.materials.append(glow2)
for m_, col, s_ in ((LIGHT, (0.85, 0.9, 1.0), 3.0),):
    pass
inked = [o for o in bpy.data.objects if o.type == "MESH" and not any(
    k in o.name.lower() for k in ("high-poly", "lash", "teeth", "tongue", "screen", "light", "road", "verge",
                                  "hill", "floor", "ceiling", "bar ", "pupil", "glint", "lid", "mouth"))]
mine = set(me.objects)
T.ink([o for o in inked if o not in mine], 0.009)
T.ink([o for o in inked if o in mine], 0.0015)
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.view_settings.view_transform = "Standard"

args = sys.argv
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "night_bus.blend"))
