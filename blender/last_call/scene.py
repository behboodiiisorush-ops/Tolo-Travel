"""
«آخرین تماس» — the whole film in one timeline (POV = me, 32).  Sets from sets.py, the cast from cast/,
body motion from Mixamo clips (shelter3/mocap2), hands with IK where they must hit something (phone, hands up,
the watch, the door), faces with blinks + lip sync from voices/clips when they exist.  EEVEE, 16:9.

    ../cast/bpy.sh scene.py --still 300,1500        (test/s_XXXX.png)
    ../cast/bpy.sh scene.py --save                  (last_call.blend for render.py)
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
import cast  # noqa: E402
import anim  # noqa: E402
import mocap2 as MC  # noqa: E402
import mpfb_tools as MT  # noqa: E402
import props as P  # noqa: E402
import sets as SET  # noqa: E402
from beats import *  # noqa: E402,F401,F403
import beats as B  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
FPS = 24
N = int(B.END * FPS) + 1
FEED_MODE = os.environ.get("FEED")
D = math.radians


def T(t):
    return int(round(t * FPS)) + 1


def odd(f):
    return f if f % 2 else f + 1


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def seg(t, a, b):
    return smooth((t - a) / max(1e-6, b - a))


KEYS = {}            # (owner, path, idx) -> [(frame, value)]


def put(owner, path, idx, f, v):
    KEYS.setdefault((owner, path, idx), []).append((f, v))


def cput(c, f, v):
    """keyframe a constraint's influence (constraints are not ID blocks: key on the object)."""
    put(c.id_data, c.path_from_id("influence"), 0, f, v)


def put_vec(owner, path, f, v):
    for i in range(len(v)):
        put(owner, path, i, f, v[i])


def show(objs, f, visible):
    for o in objs:
        put(o, "hide_render", 0, f, float(not visible))
        put(o, "hide_viewport", 0, f, float(not visible))


def flush_keys():
    for (owner, path, idx), pts in KEYS.items():
        cast.write_fcurve(owner, path, idx, pts, constant=path.startswith("hide"))
    KEYS.clear()


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N

# ------------------------------------------------------------------ clips (before the heavy scene)
CL = {k: MC.load(os.path.join(HERE, "..", "mocap", k + ".fbx")) for k in (
    "walking_3", "breathing_idle", "sitting_idle", "pushing", "kneeling_idle", "pistol_walk", "zombie_death",
    "sit_to_stand", "nervously_look_around", "looking_around", "walking")}


def play(ch, clip, t0, t1, **kw):
    """Clip from t0 to t1 (seconds) on odd frames (the film is rendered on twos)."""
    f0, f1 = odd(T(t0)), T(t1)
    if f1 <= f0:
        return
    MC.apply(ch, CL[clip], start=f0, length=f1 - f0 + 1, step=2, **kw)


# ------------------------------------------------------------------ sets
tr, pf, outside = SET.build_all()
TR = tr["root"]

# ------------------------------------------------------------------ props
def pistol(name):
    m = SET.m("dark")
    parts = [P.box((0, 0.09, 0.02), (0.03, 0.2, 0.035), m, "slide"),
             P.box((0, 0.0, -0.04), (0.028, 0.045, 0.1), m, "grip", rot=(D(-15), 0, 0))]
    o = SET.join(parts, name)
    return o


def phone(name, screen_imgs, seq_start=1):
    """A phone lying in its own XY plane (screen faces +Z).  One screen plane per image, shown one at a time."""
    body = P.box((0, 0, 0), (0.075, 0.155, 0.009), SET.m("dark"), name, bevel=0.006)
    screens = {}
    for key, path in screen_imgs.items():
        if path.endswith("#"):          # image sequence (a folder of PNGs)
            mt = P.mat(f"{name} {key}", (0, 0, 0))
            nt = mt.node_tree
            tex = nt.nodes.new("ShaderNodeTexImage")
            files = sorted(os.listdir(path[:-1]))
            img = bpy.data.images.load(os.path.join(path[:-1], files[0]))
            img.source = "SEQUENCE"
            tex.image = img
            tex.image_user.frame_duration = len(files)
            tex.image_user.use_auto_refresh = True
            tex.image_user.frame_start = seq_start
            p_ = nt.nodes["Principled BSDF"]
            nt.links.new(tex.outputs["Color"], p_.inputs["Emission Color"])
            p_.inputs["Emission Strength"].default_value = 1.3
            p_.inputs["Base Color"].default_value = (0, 0, 0, 1)
            screens[key] = (None, tex)
        else:
            mt = P.image(f"{name} {key}", path, strength=1.3, rough=0.2)
            screens[key] = (None, None)
        s = P.plane((0, 0, 0.0051), (0.069, 0.149), mt, name=f"{name} screen {key}")
        P.parent_keep(s, body)
        screens[key] = (s, screens[key][1])
    return body, screens


UI = os.path.join(HERE, "ui")
FEED = os.path.join(HERE, "feeds")


def seq_or_black(folder):
    p = os.path.join(FEED, folder)
    return p + "#" if os.path.isdir(p) and os.listdir(p) else os.path.join(UI, "black.png")


if not os.path.exists(os.path.join(UI, "black.png")):
    from PIL import Image
    os.makedirs(UI, exist_ok=True)
    Image.new("RGB", (64, 64)).save(os.path.join(UI, "black.png"))

my_phone, my_screens = phone("My phone", {"msg": os.path.join(UI, "lock_msg.png"), "lock": os.path.join(UI, "lock_0213.png"),
                                          "ring": os.path.join(UI, "call_ring.png"),
                                          "talk": os.path.join(UI, "call_talk_04.png")})
his_phone, his_screens = phone("His phone", {"video": seq_or_black("parking"), "off": os.path.join(UI, "black.png")},
                                seq_start=T(B.VIDEO0))

watch_m = P.mat("Watch steel", (0.85, 0.86, 0.88), rough=0.15, metal=1.0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.034, minor_radius=0.007)
watch_band = bpy.context.object
watch_band.data.materials.append(watch_m)
bpy.ops.mesh.primitive_cylinder_add(radius=0.019, depth=0.01)
watch_face = bpy.context.object
watch_face.data.materials.append(P.mat("Watch face", (0.05, 0.06, 0.07), rough=0.1))

# ------------------------------------------------------------------ cast
me = cast.spawn("me_adult", name="Me")
masked = cast.spawn("me_adult", name="Masked")
mirror = cast.spawn("me_adult", name="Reflection")
boy = cast.spawn("commuter_boy")
woman = cast.spawn("commuter_woman", quality="extra")
oldman = cast.spawn("oldman", quality="extra")
off1 = cast.spawn("officer", name="Officer1")
off2 = cast.spawn("officer", name="Officer2", quality="extra")
PEOPLE = [me, masked, mirror, boy, woman, oldman, off1, off2]


def lift_to_seat(ch, f, seat_z=0.51):
    """delta z that puts the pelvis (posed at frame f) on a seat cushion."""
    sc.frame_set(f)
    bpy.context.view_layer.update()
    return seat_z + 0.06 - ch.bone("pelvis").z


def key_lift(ch, pts):
    for t_, z_ in pts:
        put(ch.rig, "delta_location", 2, T(t_), z_)


# ============================================================ my camera path (waypoints) ===
# (t, (x, y, z), yaw, pitch);  yaw 0 = looking along +Y (forward), +90 = left (-X), 180 = back
CAM = B.camera_keys()


def _interp(t, idx):
    ks = CAM
    if t <= ks[0][0]:
        return ks[0][idx]
    if t >= ks[-1][0]:
        return ks[-1][idx]
    i = max(j for j in range(len(ks)) if ks[j][0] <= t)
    t0, t1 = ks[i][0], ks[i + 1][0]
    p0, p1 = ks[i][idx], ks[i + 1][idx]
    is_vec = hasattr(p0, "__len__")

    def tangent(k):
        if k <= 0 or k >= len(ks) - 1 or ks[k][-1] == "stop":
            return (Vector((0, 0, 0)) if is_vec else 0.0)
        a, b = ks[k - 1], ks[k + 1]
        va = Vector(a[idx]) if is_vec else a[idx]
        vb = Vector(b[idx]) if is_vec else b[idx]
        return (vb - va) / (b[0] - a[0])

    m0, m1 = tangent(i), tangent(i + 1)
    h = t1 - t0
    u = (t - t0) / h
    h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    if is_vec:
        return Vector(p0) * h00 + m0 * h * h10 + Vector(p1) * h01 + m1 * h * h11
    return p0 * h00 + m0 * h * h10 + p1 * h01 + m1 * h * h11


def cam_base(t):
    return _interp(t, 1), _interp(t, 2), _interp(t, 3)


def cam_speed(t):
    a, b = cam_base(t - 0.1)[0], cam_base(t + 0.1)[0]
    return Vector((b.x - a.x, b.y - a.y, 0)).length / 0.2


def fwd(yaw, pitch=0.0):
    return Vector((-math.sin(D(yaw)) * math.cos(D(pitch)), math.cos(D(yaw)) * math.cos(D(pitch)), math.sin(D(pitch))))


def right_of(yaw):
    return Vector((math.cos(D(yaw)), math.sin(D(yaw)), 0))


# ============================================================ my body ===
def my_body_place(t):
    pos, yaw, _ = cam_base(t)
    fac = B.body_yaw(t, cam_base)
    root = Vector((pos.x, pos.y, 0)) - fwd(fac) * 0.1
    return root, fac


for seg_ in B.my_modes():
    t0, t1, clip, kw = seg_
    if kw.pop("moving", False):
        play(me, clip, t0, t1, in_place=True, loop=True, place=lambda j, t0=t0: my_body_place(t0 + j / FPS), **kw)
    else:
        fixed = kw.pop("at", None)
        if fixed is not None:
            play(me, clip, t0, t1, in_place=True, offset=Vector(fixed[0]), facing=fixed[1], **kw)
        else:
            play(me, clip, t0, t1, in_place=True, place=lambda j, t0=t0: my_body_place(t0 + j / FPS), **kw)
MC.flush(me)
SEAT_LIFT = lift_to_seat(me, odd(T(B.SIT1 + 0.5)))
key_lift(me, [(0, 0), (B.SIT0 - 0.05, 0), (B.SIT0 + 0.6, SEAT_LIFT), (B.DROP - 0.1, SEAT_LIFT), (B.DROP + 0.4, 0),
              (B.END, 0)])

# hide my own head (mask modifier keeps legs, torso below the collar, arms)
sc.frame_set(1)
bpy.context.view_layer.update()
inv = me.rig.matrix_world.inverted()
neck_z = (inv @ me.bone("neck_01")).z
for o in me.objects:
    if o.type != "MESH":
        continue
    nm = o.name.lower()
    if o == me.body or any(k in nm for k in ("jacket", "jeans", "boots", "clothes", "sweat")):
        vg = o.vertex_groups.new(name="pov_visible")
        mw = o.matrix_world
        keep = [v.index for v in o.data.vertices if (inv @ (mw @ v.co)).z < neck_z - 0.16 or abs((inv @ (mw @ v.co)).x) > 0.24]
        vg.add(keep, 1.0, "REPLACE")
        mk = o.modifiers.new("POV mask", "MASK")
        mk.vertex_group = "pov_visible"
    else:
        o.hide_render = True
me.objects = [o for o in me.objects if not o.hide_render]

# my watch on the left wrist
sc.frame_set(1)
bpy.context.view_layer.update()
for o, k in ((watch_band, 0), (watch_face, 1)):
    w0 = me.bone("lowerarm_l", tail=True)
    d = (w0 - me.bone("lowerarm_l")).normalized()
    o.location = w0 - d * 0.045
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    MT.attach(o, me.rig, "lowerarm_l")
watch_face.location.y += 0.0

# my hands: IK targets relative to the camera
IKT = {}
for side in ("l", "r"):
    e = P.empty(f"My hand {side}")
    c = me.rig.pose.bones[f"hand_{side}"].constraints.new("IK")
    c.target, c.chain_count, c.use_tail = e, 2, True
    c.influence = 0.0
    IKT[side] = (e, c)
# my phone lives in my right hand (parented to the IK target, so it is exactly where I want it)
my_phone.parent = IKT["r"][0]
my_phone.location = (0, 0, 0)

# ============================================================ the masked man / double ===
for seg_ in B.masked_modes():
    t0, t1, clip, kw = seg_
    play(masked, clip, t0, t1, **kw)
MC.flush(masked)
mask_obj = None


def make_mask(ch):
    """Black knitted mask: a copy of the head skin pushed out a few mm, with eye holes; deforms with the rig."""
    sc.frame_set(1)
    bpy.context.view_layer.update()
    src = ch.body
    o = src.copy()
    o.data = src.data.copy()
    o.name = ch.name + " mask"
    sc.collection.objects.link(o)
    for md in list(o.modifiers):
        if md.type not in ("ARMATURE", "MASK"):      # MASK hides the MPFB helper geometry (hair/skirt helpers)
            o.modifiers.remove(md)
    if o.data.shape_keys:
        # bake the character's proportions (MPFB macro keys) first: clearing them dropped the mask 20 cm onto the neck
        kb = o.shape_key_add(name="rest", from_mix=True)
        co = [d.co.copy() for d in kb.data]
        o.shape_key_clear()
        for v, c_ in zip(o.data.vertices, co):
            v.co = c_
    inv_ = ch.rig.matrix_world.inverted()
    nz = (inv_ @ ch.bone("neck_01")).z
    eyes = [inv_ @ ch.rig.matrix_world @ b.head_local for b in ch.rig.data.bones if "eye" in b.name.lower()]
    vg = o.vertex_groups.new(name="mask")
    keep = []
    for v in o.data.vertices:
        p_ = inv_ @ (o.matrix_world @ v.co)
        if p_.z < nz - 0.02:
            continue
        if eyes and min((p_ - e).length for e in eyes) < 0.03:
            continue
        keep.append(v.index)
    vg.add(keep, 1.0, "REPLACE")
    mk = o.modifiers.new("Mask", "MASK")
    mk.vertex_group = "mask"
    sub = o.modifiers.new("Smooth", "SUBSURF")
    sub.levels, sub.render_levels = 1, 2
    sol = o.modifiers.new("Thick", "SOLIDIFY")
    sol.thickness, sol.offset = 0.007, 1.0
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.clear()
    knit = P.mat("Black knit", (0.03, 0.03, 0.035), rough=0.95)
    P.grime(knit, scale=220.0, dark=0.6, bump=0.15)
    o.data.materials.append(knit)
    for p in o.data.polygons:
        p.material_index = 0
    return o


FACE_POLE = bpy.data.objects["Car3 face pole"]
P.parent_keep(FACE_POLE, bpy.data.objects["TRAIN"])
mask_obj = make_mask(masked)
masked_hair = [o for o in masked.objects if o.type == "MESH" and ("hair" in o.name.lower() or "short" in o.name.lower())
               and o != masked.body]
masked.objects = [o for o in masked.objects if o not in masked_hair]
GUN = {}
for ch in (masked, off1, off2):
    g = pistol(ch.name + " pistol")
    sc.frame_set(1)
    bpy.context.view_layer.update()
    g.location = ch.bone("hand_r") + Vector((0, 0, -0.02))
    MT.attach(g, ch.rig, "hand_r")
    if ch is not masked:
        ch.objects.append(g)
    GUN[ch.name] = g
# his phone held in his LEFT hand (IK target carries it)
H_L = P.empty("Masked left hand")
ikm = masked.rig.pose.bones["hand_l"].constraints.new("IK")
ikm.target, ikm.chain_count, ikm.use_tail = H_L, 2, True
H_R = P.empty("Masked right hand")
ikr = masked.rig.pose.bones["hand_r"].constraints.new("IK")
ikr.target, ikr.chain_count, ikr.use_tail = H_R, 2, True
his_phone.parent = H_L

# ============================================================ the reflection in the window (scene 2) ===
for seg_ in B.mirror_modes():
    t0, t1, clip, kw = seg_
    play(mirror, clip, t0, t1, **kw)
MC.flush(mirror)
ml = lift_to_seat(mirror, odd(T(B.SIT1 + 2)))
key_lift(mirror, [(0, ml), (B.END, ml)])

# ============================================================ passengers ===
for ch, fn in ((boy, B.boy_modes), (woman, B.woman_modes), (oldman, B.old_modes), (off1, B.off1_modes),
               (off2, B.off2_modes)):
    for t0, t1, clip, kw in fn():
        play(ch, clip, t0, t1, **kw)
    MC.flush(ch)
for ch, seat_until in ((boy, B.BOY_UP), (woman, B.WOMAN_DOWN), (oldman, B.OLD_DOWN)):
    z = lift_to_seat(ch, 1)
    key_lift(ch, [(0, z), (seat_until, z), (seat_until + 0.3, 0.0), (B.END, 0.0)])

# headphones on the boy, newspaper in the old man's hands
hp_m = P.mat("Headphones", (0.9, 0.9, 0.9), rough=0.35)
bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.012)
hp_head = bpy.context.object
hp_head.data.materials.append(hp_m)
hp_head.rotation_euler = (0, D(90), 0)
sc.frame_set(1)
bpy.context.view_layer.update()
hp_head.location = boy.bone("head") + Vector((0, 0, 0.12))
MT.attach(hp_head, boy.rig, "head")
hp_floor = hp_head.copy()
hp_floor.parent = None
sc.collection.objects.link(hp_floor)
paper = P.plane((0, 0, 0), (0.42, 0.3), P.mat("Newspaper", (0.82, 0.8, 0.74), rough=0.9), name="Newspaper")
paper.rotation_euler = (D(70), 0, 0)
paper.location = oldman.bone("hand_r").lerp(oldman.bone("hand_l"), 0.5) + Vector((0, 0.12, 0.08))

# torches
TORCH = {}
for ch in (off1, off2):
    tc = P.cyl((0, 0, 0), (0, 0.2, 0), 0.022, SET.m("dark"), ch.name + " torch")
    sc.frame_set(1)
    bpy.context.view_layer.update()
    tc.location = ch.bone("hand_l")
    MT.attach(tc, ch.rig, "hand_l")
    l = bpy.data.lights.new(ch.name + " beam", "SPOT")
    l.energy, l.spot_size, l.spot_blend, l.color = 900, D(28), 0.35, (1, 0.97, 0.9)
    lo = bpy.data.objects.new(ch.name + " beam", l)
    sc.collection.objects.link(lo)
    lo.location = tc.matrix_world.translation
    MT.attach(lo, ch.rig, "hand_l")
    tgt = P.empty(ch.name + " beam target")
    con = lo.constraints.new("TRACK_TO")
    con.target, con.track_axis, con.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    ch.objects += [tc, lo]
    TORCH[ch.name] = (lo, tgt)

# looks: heads turn towards things
def look_rig(ch):
    e = P.empty("Look " + ch.name)
    for bn, inf in (("head", 0.75), ("neck_01", 0.35)):
        c = ch.rig.pose.bones[bn].constraints.new("DAMPED_TRACK")
        c.target, c.track_axis, c.influence = e, "TRACK_Z", inf
    return e


LOOK = {ch.name: look_rig(ch) for ch in (masked, mirror, boy, woman, oldman, off1, off2)}

# ============================================================ camera ===
cam_d = bpy.data.cameras.new("POV")
cam_d.lens = 22
cam_d.sensor_width = 36
cam_d.clip_start = 0.03
cam_d.dof.use_dof = True
cam = bpy.data.objects.new("POV camera", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "XYZ"

# ============================================================ lip sync ===
try:
    import lipsync  # noqa: E402
    LS = lipsync.Voices(fps=FPS)
    import times as TM  # noqa: E402
    for k, (a, b, who) in TM.T.items():
        p = os.path.join(HERE, "voices", "clips", k + ".wav")
        if os.path.exists(p):
            LS.add(who, p, a)
except Exception as ex:  # noqa: BLE001
    print("no lipsync", ex)
    LS = None


def talk(who, t):
    if LS is not None and LS.lines.get(who):
        return LS.level(who, t)
    for a, b, w, _ in B.CAPTIONS:
        if w == who and a <= t <= b:
            return 0.55 + 0.45 * abs(math.sin(t * 11.0))
    return 0.0


def face(ch, f, t, **st):
    st.setdefault("seed", ch.seed)
    st["t"] = t
    for k, val in anim.face(st).items():
        if k in ch.keys:
            put(ch.body.data.shape_keys, f'key_blocks["{k}"].value', 0, f, max(0.0, min(1.0, val)))


# ============================================================ per-frame keys ===
rs = random.Random(13)
noise = [(rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1)) for _ in range(N + 400)]


def smooth_noise(t, k, rate=1.3):
    x = t * rate
    i = int(x)
    u = smooth(x - i)
    a, b = noise[i % len(noise)][k], noise[(i + 1) % len(noise)][k]
    return a * (1 - u) + b * u


lights3 = [l for l in tr["lights"] if l.name.startswith("Car3")]
lights_other = [l for l in tr["lights"] if not l.name.startswith("Car3")]
lamp_mat = SET.m("lamp")
lamp_node = [n.name for n in lamp_mat.node_tree.nodes if n.type == "EMISSION"][0]
ceil_tree = SET.m("ceil").node_tree
staff = tr["staff"]
red_tree = staff["beacon"].data.materials[0].node_tree
red_node = [n.name for n in red_tree.nodes if n.type == "EMISSION"][0]
screens = staff["screens"]


def screen_material(scr, folder, start=1):
    mt = scr.data.materials[0]
    nt = mt.node_tree
    p_ = nt.nodes["Principled BSDF"]
    path = os.path.join(FEED, folder)
    files = sorted(n for n in os.listdir(path) if n.endswith((".jpg", ".png"))) if os.path.isdir(path) else []
    if not files:
        return None
    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(os.path.join(path, files[0]))
    if len(files) > 1:
        img.source = "SEQUENCE"
        tex.image_user.frame_duration = len(files)
        tex.image_user.frame_start = start
        tex.image_user.use_auto_refresh = True
    tex.image = img
    nt.links.new(tex.outputs["Color"], p_.inputs["Emission Color"])
    p_.inputs["Emission Strength"].default_value = 1.0
    return tex


SCREEN_TEX = {}
for i, scr in enumerate(screens):
    SCREEN_TEX[i + 1] = screen_material(scr, f"monitor{i + 1}", T(B.FEED_START))

frames = range(1, N + 1)
for f in frames:
    t = (f - 1) / FPS
    # ---------------- train / platform / outside
    put(TR, "location", 1, f, B.train_y(t))
    put(pf["root"], "location", 1, f, -B.platform_shift(t))
    put(outside, "location", 1, f, -(B.travelled(t) % 240.0))
    show([outside], f, t > B.DEPART - 1)
    show([pf["root"]] + list(pf["root"].children), f, t < B.DEPART + 25)
    for val, objs in pf["clock"].items():
        show(objs, f, (val == "02:13") == (t >= B.CLOCK13))
    flick = 1.0 if int(t * 13) % 7 else 0.15
    # side doors of car 3 (slide along y), end doors (slide along x), staff door (hinged)
    so = B.side_door_open(t)
    a_, b_ = SET.SIDE_DOOR
    for k, leaf in enumerate(tr["side_doors"]):
        put(leaf, "delta_location", 1, f, (-1 if k == 0 else 1) * so * (b_ - a_) / 2 * 0.95)
    put(tr["door_front"], "delta_location", 0, f, 0.85 * B.door_front_open(t))
    put(tr["door_rear"], "delta_location", 0, f, 0.85 * B.door_rear_open(t))
    put(tr["door_car4"], "delta_location", 0, f, 0.85 * B.door_rear_open(t))
    put(staff["door"], "delta_location", 0, f, -0.85 * B.staff_door_open(t))
    # ---------------- lights
    lv = B.car3_light(t)
    for l in lights3:
        put(l.data, "energy", 0, f, 70 * lv)
    for l in lights_other:
        put(l.data, "energy", 0, f, 55 * B.other_light(t))
    put(lamp_mat.node_tree, f'nodes["{lamp_node}"].inputs[1].default_value', 0, f, 9.0 * lv)
    put(ceil_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', 0, f, 0.5 * lv)
    rv = B.red_light(t)
    put(staff["red"].data, "energy", 0, f, 450 * rv)
    put(red_tree, f'nodes["{red_node}"].inputs[1].default_value', 0, f, 40 * rv)
    put(staff["light"].data, "energy", 0, f, 18 * B.staff_light(t))
    # ---------------- camera
    pos, yaw, pitch = cam_base(t)
    amp, bob = B.shake(t, cam_speed(t))
    hx, hy, hz = smooth_noise(t, 0), smooth_noise(t, 1), smooth_noise(t, 2)
    jx, jy, jz = noise[f]
    loc = pos + Vector((0, 0, bob))
    put_vec(cam, "location", f, loc)
    put_vec(cam, "rotation_euler", f, (D(90 + pitch + 0.8 * hx + jx * amp), D(0.5 * hy + jy * amp * 0.5),
                                       D(yaw + 0.8 * hz + jz * amp)))
    fd, fs = B.focus(t)
    put(cam_d, "dof.focus_distance", 0, f, fd)
    put(cam_d, "dof.aperture_fstop", 0, f, fs)
    show(me.objects + [watch_band, watch_face], f, not B.my_body_hidden(t))
    show([FACE_POLE], f, t < B.DROP - 0.05)
    # ---------------- my hands
    look = fwd(yaw, pitch)
    rt = right_of(yaw)
    up = rt.cross(look)
    for side in ("l", "r"):
        e, c = IKT[side]
        w, rel = B.my_hand(side, t)
        cput(c, f, w)
        p_ = pos + look * rel[1] + rt * rel[0] + up * rel[2]
        put_vec(e, "location", f, p_)
        if side == "r":
            # phone screen faces my eyes
            q = (pos - p_).to_track_quat("Z", "Y").to_euler()
            put_vec(e, "rotation_euler", f, q)
    show([my_phone], f, B.my_phone_visible(t))
    key = B.my_phone_screen(t)
    for k, (s, _) in my_screens.items():
        show([s], f, k == key and B.my_phone_visible(t))
    # ---------------- the masked man / double
    vis = B.masked_visible(t)
    masked.hide(f, not vis)
    show([mask_obj], f, vis and t < B.MASK_T)
    show(masked_hair, f, vis and t >= B.MASK_T)
    ph_w, ph_pos = B.his_phone(t, pos, yaw)
    cput(ikm, f, ph_w)
    put_vec(H_L, "location", f, ph_pos)
    q = (pos - ph_pos).to_track_quat("Z", "Y").to_euler()
    put_vec(H_L, "rotation_euler", f, q)
    show([his_phone], f, vis and ph_w > 0.3)
    for k, (s, _) in his_screens.items():
        show([s], f, vis and ph_w > 0.3 and k == B.his_phone_screen(t))
    aw, apos = B.his_aim(t, pos)
    cput(ikr, f, aw)
    put_vec(H_R, "location", f, apos)
    show([GUN[masked.name]], f, vis and t < B.MASK_T + 1.0)
    put_vec(LOOK[masked.name], "location", f, B.masked_look(t, pos))
    face(masked, f, t, talking=talk("Masked", t), worry=0.0, smile=0.25 * seg(t, B.at("x13"), B.at("x13") + 0.6))
    # ---------------- the reflection (only while I look out of the window in scene 2)
    mirror.hide(f, not (B.mirror_visible(t) or FEED_MODE == "4"))
    put_vec(LOOK[mirror.name], "location", f, B.mirror_look(t, pos))
    face(mirror, f, t, worry=0.2)
    # ---------------- passengers
    for ch, vis_fn, look_fn, fst in ((boy, B.boy_visible, B.boy_look, dict(worry=1.8)),
                                     (woman, B.woman_visible, B.woman_look, dict(worry=2.0)),
                                     (oldman, B.old_visible, B.old_look, dict(worry=1.6)),
                                     (off1, B.off1_visible, B.off1_look, dict(worry=0.3)),
                                     (off2, B.off2_visible, B.off2_look, dict(worry=0.3))):
        ch.hide(f, not vis_fn(t))
        put_vec(LOOK[ch.name], "location", f, look_fn(t, pos))
        who = {"Officer1": "Officer1", "Officer2": "Officer2"}.get(ch.name)
        st = dict(fst)
        if who:
            st["talking"] = talk(who, t)
        if ch is woman:
            st["scream"] = B.woman_scream(t)
        face(ch, f, t, **st)
    show([hp_head], f, B.boy_visible(t) and t < B.SHOT1 + 0.35)
    hpl = B.headphones(t)
    show([hp_floor], f, hpl is not None)
    if hpl is not None:
        put_vec(hp_floor, "location", f, hpl[0])
        put_vec(hp_floor, "rotation_euler", f, hpl[1])
    pl = B.newspaper(t)
    put_vec(paper, "location", f, pl[0])
    put_vec(paper, "rotation_euler", f, pl[1])
    show([paper], f, B.old_visible(t))
    for ch in (off1, off2):
        lo, tgt = TORCH[ch.name]
        put_vec(tgt, "location", f, B.torch_target(ch.name, t, pos))
    # ---------------- exposure (cut to black on the last shot)
    put(sc, "view_settings.exposure", 0, f, B.exposure(t))

flush_keys()
for ch in PEOPLE:
    ch.flush()

# mirror the reflection (it is seen through the dark glass like a reflection)
mirror.rig.scale.x = -1.0

# text -> mesh
bpy.ops.object.select_all(action="DESELECT")
fonts = [o for o in bpy.data.objects if o.type == "FONT"]
if fonts:
    for o in fonts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = fonts[0]
    bpy.ops.object.convert(target="MESH")

# soft light on the reflection only through the window glass, dim world
l = bpy.data.lights.new("Reflection fill", "AREA")
l.energy, l.size, l.color = 6.0, 0.6, (0.75, 0.85, 1.0)
lo = bpy.data.objects.new("Reflection fill", l)
sc.collection.objects.link(lo)
lo.location = (-2.1, 6.9, 1.6)
lo.rotation_euler = (D(90), 0, D(-120))
world = bpy.data.worlds.new("Night")
sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.005, 0.008, 1)
sc.render.engine = "BLENDER_EEVEE"
ee = sc.eevee
ee.taa_render_samples = int(os.environ.get("SAMPLES", "24"))
for prop, v in (("use_raytracing", False), ("use_shadows", True), ("use_fast_gi", False)):
    if hasattr(ee, prop):
        setattr(ee, prop, v)
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast" if "AgX - Medium High Contrast" in [
    i.identifier for i in sc.view_settings.bl_rna.properties["look"].enum_items] else "None"
sc.render.resolution_x, sc.render.resolution_y = 960, 540     # upscaled to 1280x720 in post
sc.render.image_settings.file_format = "PNG"
sc.frame_set(1)

# ============================================================ CCTV feeds for the staff-room monitors ===
FEED_MODE = os.environ.get("FEED")
if FEED_MODE:
    sc.render.resolution_x, sc.render.resolution_y = 384, 216
    ee.taa_render_samples = 8
    sc.view_settings.look = "None"
    for f in range(1, N + 1):
        put(sc, "view_settings.exposure", 0, f, 0.6)
    flush_keys()
    cd2 = bpy.data.cameras.new("CCTV")
    cd2.lens = 14
    cctv = bpy.data.objects.new("CCTV", cd2)
    sc.collection.objects.link(cctv)
    sc.camera = cctv

    def aim(p_from, p_to):
        cctv.location = p_from
        cctv.rotation_euler = (Vector(p_to) - Vector(p_from)).to_track_quat("-Z", "Y").to_euler()

    out_dir = os.path.join(FEED, "raw" + FEED_MODE)
    os.makedirs(out_dir, exist_ok=True)
    if FEED_MODE == "stills":
        for name, a_, b_ in (("monitor1", (1.2, 35.6, 2.1), (-0.5, 24, 0.6)), ("monitor2", (1.2, 17.6, 2.1), (-0.5, 6, 0.6)),
                             ("monitor3", (1.2, -0.4, 2.1), (-0.5, -12, 0.6)), ("monitor6", (-1.2, 53.6, 2.1), (0.5, 42, 0.6))):
            aim(a_, b_)
            sc.frame_set(T(B.AT_MON))
            sc.render.filepath = os.path.join(out_dir, name + ".png")
            bpy.ops.render.render(write_still=True)
    else:
        if FEED_MODE == "4":
            # the me on the monitor: the reflection model, sitting in MY seat, head down, then looking up at the lens
            mirror.rig.scale.x = 1.0
            for f in range(T(B.FEED_START) - 2, T(B.FEED_END) + 2):
                mirror._put(mirror.rig, "location", 0, f, B.MY_SEAT.x + 1.87)   # the clip offset already puts him at x -1.87
            mirror.flush()
            lk = LOOK[mirror.name]
            lk.animation_data_clear()
            cam4 = Vector((0.9, 9.6, 2.15))
            for tt, p_ in ((B.FEED_START, Vector((B.MY_SEAT.x, B.MY_SEAT.y + 0.6, 0.2))),
                           (B.FEED_HEAD - 0.1, Vector((B.MY_SEAT.x, B.MY_SEAT.y + 0.6, 0.2))),
                           (B.FEED_HEAD + 1.6, cam4)):
                lk.location = p_
                lk.keyframe_insert("location", frame=T(tt))
            for c in mirror.rig.pose.bones["head"].constraints:
                c.influence = 0.95
            aim(cam4, (B.MY_SEAT.x, B.MY_SEAT.y, 0.9))
        else:
            # the staff-room camera above the door: me at the monitors, him behind me
            for o in me.objects:
                for md in o.modifiers:
                    if md.type == "MASK":
                        md.show_render = False
            for o in [o for o in bpy.data.objects if o.name.startswith("Me") and o.type == "MESH"]:
                o.hide_render = False
            aim(Vector((1.25, -18.45, 2.15)), (-0.4, -20.6, 1.0))
        fr = [int(v) for v in os.environ.get("FEED_RANGE", "1-99999").split("-")]
        for f in range(odd(T(B.FEED_START)), T(B.FEED_END) + 1, 4):      # CCTV at 6 fps
            if not fr[0] <= f <= fr[1]:
                continue
            if FEED_MODE == "5" and f < T(B.FEED5):
                continue
            p_ = os.path.join(out_dir, f"f_{f:04d}.png")
            if os.path.exists(p_):
                continue
            sc.frame_set(f)
            sc.render.filepath = p_
            bpy.ops.render.render(write_still=True)
    print("FEED_DONE", FEED_MODE)
    sys.exit(0)


if "--still" in argv:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in argv[argv.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "last_call.blend"))
