# «یخ‌زدگی» — Ash gets a warning on his phone: everyone in the street will freeze, get into the shops.
# People freeze one by one; Ash throws himself into a shop.
# usage: bpy.sh freeze_film.py still <t> [<t> ...]     -> test/ff_<t>.png
#        bpy.sh freeze_film.py anim <f0> <f1>           -> frames/freeze/f_####.png (24 fps, frame 1 = t 0)
import bpy, sys, os, math, time
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import city, ashchar
mode = sys.argv[1]; args = sys.argv[2:]
FPS = 24; END = 40.0
S = 0.0                                   # y of the shop door; Ash stops here
A0 = S + 14.2                              # Ash's start y
SHOTS = [(0, 4, "A"), (4, 8, "B"), (8, 11, "C"), (11, 15, "D"), (15, 19, "E"), (19, 22.3, "F"), (22.3, 26, "G"),
         (26, 29, "H"), (29, 30.7, "I1"), (30.7, 32.5, "I2"), (32.5, 35.6, "J"), (35.6, END, "K")]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
ARM = {}
for clip in ["walking", "walking_3", "pistol_walk", "terrified", "goofy_running", "jump", "falling_down", "laying_breathless",
             "nervously_look_around", "breathing_idle", "hands_forward_gesture", "pointing", "terrified"]:
    before = set(sc.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, "..", "mocap", clip + ".fbx"))
    new = [o for o in sc.objects if o not in before]
    for o in new:
        if o.type == "MESH": bpy.data.objects.remove(o)
    ARM[clip] = next(o for o in new if o.type == "ARMATURE"); ARM[clip].name = "arm_" + clip

city.build(shop_y=S)
assert "woodfloor" in bpy.data.materials, "no shop at S"

CH = {n: ashchar.Character(ARM["walking"], ashchar.CAST[n], n) for n in ashchar.CAST}
# Machi (ماچی), the woman hiding in the shop (no hijab)
ZAN = dict(skin=(0.62, 0.34, 0.18, 1), top="dress", top_col=(0.04, 0.3, 0.15, 1), bottom=None, hair="long",
           hair_col=(0.03, 0.02, 0.02, 1), shoe_col=(0.1, 0.05, 0.03, 1), lip=(0.6, 0.05, 0.15, 1))
CH["zan"] = ashchar.Character(ARM["walking"], ZAN, "zan")
ZW = (-7.2, S + 1.0); ZYAW = 1.14                      # where she stands, facing Ash

# ------------------------------------------------------------------ the automatic sliding glass door
DOOR = bpy.data.objects.new("door", None); sc.collection.objects.link(DOOR)
_gl = city.material("doorglass", (0.75, 0.85, 0.9, 1), 0.04, 0.0, trans=0.9)
_fr = city.material("doorframe", (0.6, 0.62, 0.64, 1), 0.3, 0.0, 0.9)
for loc, size, m_ in (((0, 0, 1.2), (0.03, 1.42, 2.32), _gl), ((0, -0.73, 1.2), (0.06, 0.06, 2.4), _fr), ((0, 0.73, 1.2), (0.06, 0.06, 2.4), _fr),
                      ((0, 0, 0.03), (0.06, 1.52, 0.06), _fr), ((0, 0, 2.37), (0.06, 1.52, 0.06), _fr), ((-0.05, 0.6, 1.05), (0.03, 0.03, 0.7), _fr)):
    city.box(loc, size, m_, "doorpart").parent = DOOR
DOOR_OPEN, DOOR_SHUT = S - 1.45, S
BLIGHT = bpy.data.objects["basement_light"]
# lying / falling clips: the Mixamo floor is the same as in the walking clip
ashchar.Character.pose(CH["ash"], ARM["walking"], 0, (0, 0))
ashchar.GROUND[ARM["falling_down"].name] = ashchar.GROUND[ARM["walking"].name]
def _lying_low(arm):
    a0 = arm.animation_data.action.frame_range[0]; sc.frame_set(int(a0))
    bl = {pb.name.split(":")[-1]: pb for pb in arm.pose.bones}
    return min((arm.matrix_world @ bl[n].head).z for n in ("Hips", "Spine", "Spine1", "Spine2")) - ashchar.R * 1.9
ashchar.GROUND[ARM["laying_breathless"].name] = _lying_low(ARM["laying_breathless"])

# ------------------------------------------------------------------ the phone
def phone_tex(name):
    im = bpy.data.images.load(os.path.join(HERE, "out", name)); return im
IM_LOCK, IM_MSG = phone_tex("phone_lock.png"), phone_tex("phone_msg.png")
PH_W, PH_H = 0.078, 0.16
bpy.ops.mesh.primitive_cube_add(size=1); PHONE = bpy.context.object; PHONE.name = "phone"
PHONE.scale = (PH_W, PH_H, 0.009); bpy.ops.object.transform_apply(scale=True)
bm_ = PHONE.modifiers.new("b", "BEVEL"); bm_.width = 0.006; bm_.segments = 3
PHONE.data.materials.append(city.material("phonebody", (0.02, 0.02, 0.025, 1), 0.25, 1.0, 0.5))
bpy.ops.mesh.primitive_plane_add(size=1); SCREEN = bpy.context.object; SCREEN.name = "screen"
SCREEN.scale = (PH_W * 0.9, PH_H * 0.92, 1); bpy.ops.object.transform_apply(scale=True)
SM = bpy.data.materials.new("screen"); SM.use_nodes = True; nt = SM.node_tree
for n_ in list(nt.nodes):
    if n_.type != "OUTPUT_MATERIAL": nt.nodes.remove(n_)
TEX = nt.nodes.new("ShaderNodeTexImage"); TEX.image = IM_LOCK
EM = nt.nodes.new("ShaderNodeEmission"); EM.inputs["Strength"].default_value = 1.6
nt.links.new(TEX.outputs["Color"], EM.inputs["Color"]); nt.links.new(EM.outputs[0], nt.nodes["Material Output"].inputs[0])
SCREEN.data.materials.append(SM)
SCREEN.parent = PHONE; SCREEN.location = (0, 0, 0.0052)
GRIP = []                                            # Ash's thumbs on the screen edge, fingers around the back
for sx in (-1, 1):
    for loc, sc_, rot in (((sx * 0.034, -0.068, 0.010), (0.011, 0.024, 0.009), sx * 0.6),
                          ((sx * 0.046, -0.01, -0.006), (0.016, 0.06, 0.016), 0.0)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=12); g = bpy.context.object
        g.scale = sc_; g.rotation_euler = (0, 0, rot); g.location = loc; bpy.ops.object.shade_smooth()
        g.data.materials.append(CH["ash"].skin); g.parent = PHONE; GRIP.append(g)

# ------------------------------------------------------------------ motion helpers
def smooth(a, b, t):
    x = min(1.0, max(0.0, (t - a) / (b - a))); return x * x * (3 - 2 * x)
def snap(ch, clip, ct, pos, yaw, loop=True):
    ch.pose(ARM[clip], ct, pos, yaw, loop)
    return {n: ch.M @ pb.head for n, pb in ch.bones.items()}
def place_mix(ch, layers, mouth=0.25, blink=1.0):
    """layers: [(weight, clip, clip_t, pos, yaw, loop)] — blended bone positions"""
    if len(layers) == 1 or layers[1][0] <= 0.001:
        _, c, ct, p, y, lp = layers[0]; ch.pose(ARM[c], ct, p, y, lp, mouth, blink); return
    if layers[0][0] <= 0.001:
        _, c, ct, p, y, lp = layers[1]; ch.pose(ARM[c], ct, p, y, lp, mouth, blink); return
    snaps = [(w, snap(ch, c, ct, p, y, lp)) for w, c, ct, p, y, lp in layers]
    tot = sum(w for w, _ in snaps)
    mix = {n: sum((s[n] * w for w, s in snaps), Vector()) / tot for n in snaps[0][1]}
    ch.wp = lambda n: mix[n]
    ch.place(Vector((0, 0, 0)), mouth, blink)
    del ch.wp

def blink_at(t, seed):
    ph = (t + seed * 1.37) % 3.7
    return 0.12 if ph < 0.12 else 1.0

# ------------------------------------------------------------------ Ash
def ash_y(t):
    if t < 8: return A0 - 1.25 * t
    return A0 - 10 - 0.6 * (min(t, 15) - 8)
JUMP0, FALL0 = 19.9, 21.75
def ash_layers(t):
    W = []
    if t < 15:
        w = smooth(8.0, 8.6, t)
        W = [(1 - w, "walking", t, (0, ash_y(t)), 0.0, True), (w, "pistol_walk", t - 8, (0, ash_y(t)), 0.0, True)]
    elif t < 19:
        w = smooth(15.0, 15.35, t)
        W = [(1 - w, "pistol_walk", t - 8, (0, ash_y(t)), 0.0, True), (w, "terrified", t - 15, (0, S), 0.0, False)]
    elif t < JUMP0:
        w = smooth(19.0, 19.2, t); x = -2.1 * smooth(19.0, JUMP0 + 0.1, t) * 1.0
        x = -1.9 * (t - 19.0) / (JUMP0 - 19.0)
        W = [(1 - w, "terrified", t - 15, (0, S), 0.0, False), (w, "goofy_running", t - 19, (x, S), -math.pi / 2, True)]
    elif t < FALL0:
        w = smooth(JUMP0, JUMP0 + 0.15, t); ct = t - JUMP0
        x = -1.9 - 2.9 * smooth(0.3, 1.45, ct)
        W = [(1 - w, "goofy_running", t - 19, (-1.9, S), -math.pi / 2, True), (w, "jump", ct, (x, S), -math.pi / 2, False)]
    else:
        ct = t - FALL0 + 0.7                          # skip the standing start of falling_down
        x = -4.8 - 0.25 * smooth(0.7, 1.8, ct)
        w = smooth(FALL0 + 1.5, FALL0 + 2.1, t)
        W = [(1 - w, "falling_down", ct, (x, S), -math.pi / 2, False),
             (w, "laying_breathless", t - FALL0, (x, S), -math.pi / 2, True)]
        if t < FALL0 + 0.15:
            k = smooth(FALL0, FALL0 + 0.15, t)
            W = [(1 - k, "jump", t - JUMP0, (-4.8, S), -math.pi / 2, False), (k, "falling_down", ct, (x, S), -math.pi / 2, False)]
    return W

LIE_X = -4.8 - 0.25
def shiver(t, amp):
    return (amp * math.sin(t * 157.0) * math.sin(t * 9.1 + 1.0), amp * math.sin(t * 131.0 + 2.0) * math.cos(t * 7.3))
def ash_lying(t):
    a = 0.012 * smooth(23.0, 24.0, t)                  # he starts to tremble once the door is shut
    dx, dy = shiver(t, a)
    return [(1.0, "laying_breathless", t - FALL0, (LIE_X + dx, S + dy), -math.pi / 2, True)]

# hums (closed mouth, no words): (start, length) — the mouth pulses on these
HUM = {"zan": [(27.3, 0.8), (31.0, 0.9), (34.0, 0.6)], "ash": [(29.5, 1.0)]}
def hum_mouth(n, t, rest):
    for a, l in HUM[n]:
        if a <= t < a + l: return rest + 0.2 * abs(math.sin((t - a) * math.pi * 3.2))
    return rest
def zan_layers(t):
    P = (ZW[0], ZW[1])
    seq = [(None, "nervously_look_around", 0.0, True), (27.0, "breathing_idle", 27.0, True),
           (30.6, "hands_forward_gesture", 30.7, False), (33.3, "pointing", 33.35, False), (36.2, "terrified", 36.2, False)]
    k = 0
    for i, (ts, *_r) in enumerate(seq):
        if ts is not None and t >= ts: k = i
    _, c, o, lp = seq[k]
    cur = (1.0, c, t - o, P, ZYAW, lp)
    if k > 0:
        w = smooth(seq[k][0], seq[k][0] + 0.4, t)
        _, c0, o0, lp0 = seq[k - 1]
        return [(1 - w, c0, t - o0, P, ZYAW, lp0), (w, c, t - o, P, ZYAW, lp)]
    return [cur]

# ------------------------------------------------------------------ the others: (x, y0, dir, speed, clip, freeze time, phase)
OTH = {
    "ali":     (1.2,  S + 17, -1, 0.9,  "walking_3", 15.6, 0.0),
    "kazem":   (-1.0, S + 21, -1, 1.0,  "walking",   16.1, 0.3),
    "reza":    (-1.9, S - 3,  1,  0.8,  "walking",   16.5, 0.5),
    "soghra":  (0.9,  S + 24, -1, 1.0,  "walking_3", 17.0, 0.2),
    "ghasem":  (1.9,  S - 7,  1,  0.75, "walking",   17.3, 0.7),
    "sakineh": (-1.2, S - 10, 1,  1.0,  "walking_3", 17.6, 0.4),
    "mohsen":  (1.6,  S + 19, -1, 0.95, "walking",   18.0, 0.1),
}
MOHSEN_RUN = 15.3
def other_layers(n, t):
    x, y0, d, sp, clip, tf, ph = OTH[n]
    tt = min(t, tf); yaw = 0.0 if d < 0 else math.pi
    if n == "mohsen" and tt > MOHSEN_RUN:
        y = y0 + d * sp * MOHSEN_RUN + 3.0 * (tt - MOHSEN_RUN - 0.25 * (1 - smooth(MOHSEN_RUN, MOHSEN_RUN + 0.5, tt)))
        w = smooth(MOHSEN_RUN, MOHSEN_RUN + 0.35, tt)
        yaw_ = math.pi * w
        return [(1 - w, clip, tt * sp / 1.25 + ph, (x, y), yaw_, True), (w, "goofy_running", tt - MOHSEN_RUN, (x, y), yaw_, True)]
    y = y0 + d * sp * tt
    return [(1.0, clip, tt * sp / 1.25 + ph, (x, y), yaw, True)]

def set_time(t):
    ash = CH["ash"]
    m = 0.25 if t < 15 else 0.95
    if t >= FALL0 + 2.1:
        m = 0.55 if t < 26 else hum_mouth("ash", t, 0.12)
        place_mix(ash, ash_lying(t), mouth=m, blink=blink_at(t, 0) if t > 24 else 1.0)
    else:
        place_mix(ash, ash_layers(t), mouth=m, blink=blink_at(t, 0) if t < 15 else 1.0)
    place_mix(CH["zan"], zan_layers(t), mouth=hum_mouth("zan", t, 0.12), blink=blink_at(t, 9))
    DOOR.location = (-3.2, DOOR_OPEN + (DOOR_SHUT - DOOR_OPEN) * smooth(22.5, 23.3, t), 0)
    fl = 0.75 + 0.25 * math.sin(t * 13.0) * math.sin(t * 4.1)
    if t > 32.5: fl = 0.55 + 0.45 * abs(math.sin(t * 23.0) * math.sin(t * 5.7 + 1.0))
    BLIGHT.data.energy = 120 * fl
    for i, n in enumerate(OTH):
        ch = CH[n]; frozen = t >= OTH[n][5]
        place_mix(ch, other_layers(n, t), mouth=0.6 if frozen else 0.25, blink=1.0 if frozen else blink_at(t, i + 1))
        ch.freeze(frozen)
    # phone: out from 8.3 to 15, between the hands, screen toward the eyes
    show = 8.3 <= t < 15.2
    PHONE.hide_render = SCREEN.hide_render = not show
    for g in GRIP: g.hide_render = not show
    if show:
        lh, rh = ash.wp("LeftHand"), ash.wp("RightHand")
        head = ash.HEAD.matrix_world.translation
        c = (lh + rh) / 2
        side = (rh - lh).normalized()
        nrm = (head - c).normalized()
        xa = (side - nrm * side.dot(nrm)).normalized(); ya = nrm.cross(xa)
        buzz = 0.004 * math.sin(t * 160) if 8.3 < t < 9.3 else 0.0
        PHONE.matrix_world = Matrix.Translation(c + nrm * 0.045 + ya * 0.065 + xa * buzz) @ Matrix((xa, ya, nrm)).transposed().to_4x4()
    TEX.image = IM_MSG if t >= 11.8 else IM_LOCK

# ------------------------------------------------------------------ cameras
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM
def look(pos, tgt, lens):
    CAM.location = pos; d = Vector(tgt) - Vector(pos)
    CAM.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); CAM.data.lens = lens
def shot_of(t):
    for a, b, k in SHOTS:
        if a <= t < b: return a, b, k
    return SHOTS[-1]
def camera(t):
    a, b, k = shot_of(t); u = (t - a) / (b - a); AY = ash_y(t)
    if k == "A": look((0.45, AY - 3.4 + 0.3 * u, 1.45), (0, AY, 1.2), 28)
    elif k == "B": look((-1.4 + 0.5 * u, AY - 9.5, 7.2 - 0.8 * u), (0.2, AY + 2.5, 0.8), 22)
    elif k == "C": look((1.25 - 0.2 * u, AY - 2.3 + 0.4 * u, 1.55), (-0.05, AY, 1.25), 32)
    elif k == "D":
        M = PHONE.matrix_world; p = M.translation; R3 = M.to_3x3().normalized()
        dist = 0.34 - 0.1 * smooth(0, 1, u)               # Ash's own eyes, moving closer to the screen
        CAM.matrix_world = Matrix.Translation(p + R3.col[2] * dist) @ R3.to_4x4(); CAM.data.lens = 30
    elif k == "E": look((0.35, S - 3.3 + 0.5 * u, 1.4), (0, S + 3, 1.25), 26)
    elif k == "F": look((2.3, S - 4.8, 1.6), (-2.4 + 0.4 * (1 - u), S + 0.3, 1.0), 26)
    elif k == "G": look((-7.5, S - 2.2, 1.7), (-1.5, S + 3.2, 0.75), 22)
    elif k in ("H", "I2"):
        hz = CH["zan"].HEAD.matrix_world.translation
        look((-5.5 - 0.15 * u, S + 0.15, 1.1), (hz.x, hz.y, hz.z - 0.15), 26 + 3 * u)
    elif k == "I1":
        ha = CH["ash"].HEAD.matrix_world.translation
        look((-6.6 + 0.1 * u, S + 1.0, 1.5 - 0.1 * u), (ha.x, ha.y, ha.z), 30)
    elif k == "J": look((-3.6, S - 1.6, 2.2), (-6.3, S + 2.2, 0.5), 20)
    else:
        e = smooth(0, 1, u)
        look((-5.4 - 0.8 * e, S + 1.2 + 0.8 * e, 2.0 - 1.0 * e), (-6.4, S + 3.6, -2.4), 26)

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.use_denoising = True
sc.cycles.samples = 20; sc.cycles.max_bounces = 6
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
if os.environ.get("WIDE"): sc.render.resolution_x, sc.render.resolution_y = 1280, 720
if os.environ.get("ENGINE") == "EEVEE":
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = int(os.environ.get("SAMPLES", "32"))
    for attr, v in (("use_raytracing", True), ("use_shadows", True), ("use_gtao", True)):
        if hasattr(sc.eevee, attr): setattr(sc.eevee, attr, v)
sc.render.image_settings.file_format = "PNG"

def render_at(t, path):
    set_time(t); camera(t)
    pov = shot_of(t)[2] == "D"                     # Ash's own eyes: hide his head
    for o in CH["ash"].all_objects() + CH["ash"].face + [CH["ash"].lips]: o.hide_render = pov
    sc.render.filepath = path; t0 = time.time(); bpy.ops.render.render(write_still=True)
    print("frame", path, round(time.time() - t0, 1), flush=True)

if mode == "probe": pass
elif mode == "still":
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for a in args: render_at(float(a), os.path.join(HERE, "test", f"ff_{float(a):05.2f}.png"))
else:
    f0, f1 = int(args[0]), int(args[1]); out = os.path.join(HERE, "frames", "freeze"); os.makedirs(out, exist_ok=True)
    for f in range(f0, f1 + 1):
        p = os.path.join(out, f"f_{f:04d}.png")
        if os.path.exists(p): continue
        render_at((f - 1) / FPS, p)
if mode == "probe":                                 # what does the camera see in the middle of the frame
    dg = bpy.context.evaluated_depsgraph_get()
    for a in args:
        t = float(a); set_time(t); camera(t)
        for o in [CH["ash"].HEAD] + CH["ash"].face: o.hide_render = o.hide_viewport = True
        dg.update(); M = CAM.matrix_world
        for dy in (-0.3, 0.0, 0.3):
            d = (M.to_3x3() @ Vector((0, dy, -1))).normalized()
            hit, loc, nrm_, idx, ob, _ = sc.ray_cast(dg, M.translation, d)
            print("probe", t, dy, ob.name if hit else None, round((loc - M.translation).length, 3) if hit else None)
