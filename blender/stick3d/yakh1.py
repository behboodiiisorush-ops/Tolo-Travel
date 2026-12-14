# «یخ‌زدگی» — the long film, PART 1 (0:00–4:00), 16:9 1280x720, no words.
# usage: bpy.sh yakh1.py still <t> [...]  -> test/y1_<t>.png
#        bpy.sh yakh1.py anim <f0> <f1>    -> frames/yakh1/f_####.png (24 fps, frame 1 = t 0)
import bpy, sys, os, math, time, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import city, ashchar
mode = sys.argv[1]; args = sys.argv[2:]
FPS = 24; END = 240.0
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

CLIPS = ["walking", "walking_3", "pistol_walk", "terrified", "goofy_running", "jump", "falling_down", "laying_breathless",
         "looking_around", "nervously_look_around", "breathing_idle", "hands_forward_gesture", "pointing", "shaking_head_no",
         "kneeling_idle", "crawling", "picking_up", "start_walking"]
ARM = {}
for clip in CLIPS:
    before = set(sc.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, "..", "mocap", clip + ".fbx"))
    new = [o for o in sc.objects if o not in before]
    for o in new:
        if o.type == "MESH": bpy.data.objects.remove(o)
    ARM[clip] = next(o for o in new if o.type == "ARMATURE"); ARM[clip].name = "arm_" + clip

S = float(os.environ.get("SHOP_Y", "-3.5"))     # the shop door; the Iranian street puts the deep shop here
city.build(shop_y=S); city.skyline()
for o in bpy.data.objects:                                   # the basement hatch starts closed
    if o.name.startswith("hatchlid"): LID = o
LID.rotation_euler = (0, 0, 0)

# ------------------------------------------------------------------ people
def spec_extra(i):
    r = random.Random(100 + i)
    skins = [(0.9, 0.55, 0.1, 1), (0.2, 0.55, 0.9, 1), (0.95, 0.75, 0.2, 1), (0.55, 0.85, 0.3, 1), (0.85, 0.3, 0.5, 1),
             (0.4, 0.8, 0.75, 1), (0.98, 0.6, 0.45, 1), (0.6, 0.45, 0.9, 1), (0.75, 0.4, 0.2, 1)]
    tops = ["tee", "hoodie", "sweater", "shirt", "jacket", "leather", "dress"]
    top = r.choice(tops); hair = r.choice(["short", "spiky", "ponytail", "afro", "quiff", "long", "bald"])
    cl = lambda: (r.random() * 0.8 + 0.1, r.random() * 0.8 + 0.1, r.random() * 0.8 + 0.1, 1)
    return dict(skin=r.choice(skins), top=top, top_col=cl(), bottom=None if top == "dress" else r.choice(["pants", "jeans"]),
                bottom_col=(0.1 + 0.3 * r.random(), 0.1 + 0.3 * r.random(), 0.15 + 0.4 * r.random(), 1), hair=hair,
                hair_col=r.choice([(0.03, 0.02, 0.02, 1), (0.25, 0.1, 0.03, 1), (0.6, 0.15, 0.05, 1), (0.8, 0.8, 0.78, 1)]),
                shoe_col=cl(), glasses=r.random() < 0.2, beard=(hair in ("bald", "short") and r.random() < 0.3), detail=True)
MACHI = dict(skin=(0.62, 0.34, 0.18, 1), top="dress", top_col=(0.04, 0.3, 0.15, 1), bottom=None, hair="long",
             hair_col=(0.03, 0.02, 0.02, 1), shoe_col=(0.1, 0.05, 0.03, 1), lip=(0.6, 0.05, 0.15, 1), detail=True)
SPECS = {n: dict(ashchar.CAST[n], detail=True) for n in ashchar.CAST}
SPECS["machi"] = MACHI
for i in range(13): SPECS[f"x{i}"] = spec_extra(i)
CH = {n: ashchar.Character(ARM["walking"], sp, n) for n, sp in SPECS.items()}
ashchar.Character.pose(CH["ash"], ARM["walking"], 0, (0, 0))
ashchar.GROUND[ARM["falling_down"].name] = ashchar.GROUND[ARM["walking"].name]
def _low(arm, names):
    a0 = arm.animation_data.action.frame_range[0]; sc.frame_set(int(a0))
    bl = {pb.name.split(":")[-1]: pb for pb in arm.pose.bones}
    return min((arm.matrix_world @ bl[n].head).z for n in names)
ashchar.GROUND[ARM["laying_breathless"].name] = _low(ARM["laying_breathless"], ("Hips", "Spine", "Spine1", "Spine2")) - ashchar.R * 1.9
for c in ("crawling", "kneeling_idle"):
    ashchar.GROUND[ARM[c].name] = _low(ARM[c], ("LeftLeg", "RightLeg", "LeftToeBase", "RightToeBase")) - ashchar.R * 1.3

# ------------------------------------------------------------------ helpers
def smooth(a, b, t):
    x = min(1.0, max(0.0, (t - a) / (b - a))); return x * x * (3 - 2 * x)
def snap(ch, clip, ct, pos, yaw, loop=True):
    ch.pose(ARM[clip], ct, pos, yaw, loop); return {n: ch.M @ pb.head for n, pb in ch.bones.items()}
def place_mix(ch, layers, mouth=0.15, blink=1.0):
    layers = [l for l in layers if l[0] > 0.001]
    if len(layers) == 1:
        _, c, ct, p, y, lp = layers[0]; ch.pose(ARM[c], ct, p, y, lp, mouth, blink); return
    snaps = [(w, snap(ch, c, ct, p, y, lp)) for w, c, ct, p, y, lp in layers]
    tot = sum(w for w, _ in snaps); keys = set.intersection(*[set(s) for _, s in snaps])
    mix = {n: sum((s[n] * w for w, s in snaps), Vector()) / tot for n in keys}
    ch.wp = lambda n: mix[n]; ch.place(Vector((0, 0, 0)), mouth, blink); del ch.wp
def blink_at(t, seed):
    ph = (t + seed * 1.37) % 3.7
    return 0.1 if ph < 0.13 else 1.0
def seq_layers(seq, t, blend=0.4):
    """seq: [(start, clip, clip_start, pos(t)->(x,y), yaw(t) or float, loop)] — cross-fades between entries"""
    k = 0
    for i, e in enumerate(seq):
        if t >= e[0]: k = i
    def lay(e, w):
        ts, c, c0, P, Y, lp = e
        yv = Y(t) if callable(Y) else Y
        return (w, c, t - c0, P(t) if callable(P) else P, yv, lp)
    if k > 0 and t < seq[k][0] + blend:
        w = smooth(seq[k][0], seq[k][0] + blend, t)
        return [lay(seq[k - 1], 1 - w), lay(seq[k], w)]
    return [lay(seq[k], 1.0)]
def lerp2(a, b, u): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
def yaw_to(a, b):                                    # yaw that faces from a toward b (yaw 0 faces -Y)
    return math.atan2(b[0] - a[0], -(b[1] - a[1]))

# ------------------------------------------------------------------ phones (screens from freeze_film)
IM_LOCK = bpy.data.images.load(os.path.join(HERE, "out", "phone_lock.png"))
IM_MSG = bpy.data.images.load(os.path.join(HERE, "out", "phone_msg.png"))
PH_W, PH_H = 0.078, 0.16
def make_phone(owner):
    bpy.ops.mesh.primitive_cube_add(size=1); P = bpy.context.object; P.name = "phone_" + owner
    P.scale = (PH_W, PH_H, 0.009); bpy.ops.object.transform_apply(scale=True)
    b = P.modifiers.new("b", "BEVEL"); b.width = 0.006; b.segments = 3
    P.data.materials.append(city.material("phonebody", (0.02, 0.02, 0.025, 1), 0.25, 1.0, 0.5))
    bpy.ops.mesh.primitive_plane_add(size=1); Sc = bpy.context.object; Sc.scale = (PH_W * 0.9, PH_H * 0.92, 1)
    bpy.ops.object.transform_apply(scale=True)
    m = bpy.data.materials.new("screen_" + owner); m.use_nodes = True; nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type != "OUTPUT_MATERIAL": nt.nodes.remove(n_)
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = IM_LOCK; em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.6
    nt.links.new(tx.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    Sc.data.materials.append(m); Sc.parent = P; Sc.location = (0, 0, 0.0052)
    return P, Sc, tx
PHONES = {n: make_phone(n) for n in ("ash", "ali", "soghra", "reza")}
def phone_place(n, t, show, msg):
    P, Sc, tx = PHONES[n]; P.hide_render = Sc.hide_render = not show
    tx.image = IM_MSG if msg else IM_LOCK
    if not show: return
    ch = CH[n]; lh, rh = ch.wp("LeftHand"), ch.wp("RightHand"); head = ch.HEAD.matrix_world.translation
    c = (lh + rh) / 2; side = (rh - lh).normalized(); nrm = (head - c).normalized()
    xa = (side - nrm * side.dot(nrm)).normalized(); ya = nrm.cross(xa)
    buzz = 0.004 * math.sin(t * 160) if ALERT <= t < ALERT + 1.2 else 0.0
    P.matrix_world = Matrix.Translation(c + nrm * 0.045 + ya * 0.065 + xa * buzz) @ Matrix((xa, ya, nrm)).transposed().to_4x4()

# ------------------------------------------------------------------ the timeline
ALERT = 42.0          # the alert on every phone
LOOK = 50.0           # people stop and look around
F0, FD = 63.0, 2.3    # the freezing montage: one person every FD s
WAVE0 = 107.0         # the frost on the ground starts coming down the street (2 m/s from y=25)
WSPD = 2.0
J0 = 117.0            # Ash runs for the shop (then jump at J0+0.9, falls J0+2.75)
DOOR0 = J0 + 3.0      # the sliding door shuts
GLASS0 = DOOR0 + 1.0  # frost climbs the shop glass
KNOCK = 168.0         # the first knocks from below
DARK = 181.0          # the shop lights die
CRAWL = 198.0         # Ash crawls to the hatch
OPEN = 219.0          # Ash opens the hatch
HAND = 231.0          # a frozen hand on the bottom step

# freezers: name -> (x, y where they stop, dir, speed, clip, phase, stop time); frozen in ORDER
WALKERS = {
    "ali": (1.2, 9.0, -1, 0.9, "walking_3", 0.0, 49.0), "soghra": (0.9, 13.5, -1, 0.8, "walking_3", 0.2, 50.0),
    "reza": (-1.9, -6.0, 1, 0.8, "walking", 0.5, 50.0), "kazem": (-1.0, -12.0, -1, 0.7, "walking", 0.3, 53.0),
    "ghasem": (1.9, -16.0, 1, 0.75, "walking", 0.7, 55.0), "sakineh": (-1.2, -21.0, 1, 0.8, "walking_3", 0.4, 54.0),
    "mohsen": (1.4, 9.0, -1, 0.95, "walking", 0.1, 52.0),
}
for i in range(13):
    r = random.Random(7 + i); far = i % 3 == 0
    yf = r.uniform(-32, 20); d = 1 if yf > -4 else r.choice([-1, 1])
    WALKERS[f"x{i}"] = ((19.0 + 3.5 * r.random()) if far else (-2.4 + 4.6 * r.random()), yf, d, r.uniform(0.6, 0.85),
                        r.choice(["walking", "walking_3"]), r.random(), LOOK + 6 * r.random())
PHONE_READERS = ("ali", "soghra", "reza")
ORDER = ["x0", "ali", "x1", "x2", "reza", "x3", "soghra", "x4", "kazem", "x5", "x6", "ghasem", "x7", "sakineh", "x8",
         "x9", "x10", "x11", "x12", "mohsen"]
TF = {n: F0 + i * FD for i, n in enumerate(ORDER)}
M_RUN, M_FALL = 112.0, 113.4                  # Mohsen runs from the wave, trips, and the frost takes him on the ground
M_FALL_Y = 9.0 - 2.6 * (M_FALL - M_RUN)
TF["mohsen"] = WAVE0 + (25 - M_FALL_Y) / WSPD - 0.1
def walker_pos(n, t):
    x, yf, d, sp, clip, ph, tw = WALKERS[n]
    return (x, yf - d * sp * (tw - min(t, tw)))
def stop_time(n, t):                          # the clip slows to a stop as the ice takes the person
    tf = TF[n]
    return t if t < tf else tf + 0.35 * (1 - math.exp(-(t - tf) / 0.25))
def walker_layers(n, t):
    x, yf, d, sp, clip, ph, tw = WALKERS[n]; yaw = 0.0 if d < 0 else math.pi
    tt = stop_time(n, t)
    if n == "mohsen" and tt > M_RUN - 1.5:
        Y = lambda t: math.pi * (1 - smooth(M_RUN - 0.6, M_RUN, t))
        P = lambda t: (x, 9.0 - 2.6 * max(0.0, min(t, M_FALL) - M_RUN))
        return seq_layers([(0, "looking_around", 0, (x, 9.0), Y, True), (M_RUN - 0.2, "goofy_running", M_RUN, P, Y, True),
                           (M_FALL, "falling_down", M_FALL - 0.5, P, 0.0, False),
                           (M_FALL + 1.6, "laying_breathless", M_FALL, P, 0.0, True)], tt, blend=0.25)
    P = lambda t: walker_pos(n, t)
    stand = "looking_around" if sum(map(ord, n)) % 3 else "nervously_look_around"
    if n in PHONE_READERS:
        return seq_layers([(0, clip, -ph, P, yaw, True), (ALERT, "pistol_walk", ALERT, P, yaw, True),
                           (tw, "looking_around", tw - ph, P, yaw, True)], tt)
    if n == "mohsen": stand = "looking_around"; yaw = math.pi                    # he watches the street behind him
    return seq_layers([(0, clip, -ph * 1.2, P, yaw, True), (tw, stand, tw - 3 * ph, P, yaw, True)], tt)
def frost_level(n, t):
    tf = TF[n]
    if t < tf - 0.2: return -10.0
    return -0.1 + 2.3 * smooth(tf - 0.2, tf + 1.3, t)

# Ash
def ash_y(t):
    if t < ALERT: return S + 30 - (t - 18)
    if t < 52: return S + 6 - 0.6 * (t - ALERT)
    return S
LIE_X = -5.05
def ash_layers(t):
    P = lambda t: (0.0, ash_y(t))
    if t < J0:
        return seq_layers([(0, "walking", 0, P, 0.0, True), (ALERT + 0.3, "pistol_walk", ALERT, P, 0.0, True),
                           (52, "looking_around", 52, P, 0.0, True), (WAVE0 + 1, "terrified", WAVE0 + 1, P, 0.0, False)], t)
    JU, FA = J0 + 0.9, J0 + 2.75
    if t < JU:
        x = -1.9 * (t - J0) / (JU - J0); w = smooth(J0, J0 + 0.2, t)
        return [(1 - w, "terrified", t - WAVE0 - 1, (0, S), 0.0, False), (w, "goofy_running", t - J0, (x, S), -math.pi / 2, True)]
    if t < FA:
        w = smooth(JU, JU + 0.15, t); ct = t - JU; x = -1.9 - 2.9 * smooth(0.3, 1.45, ct)
        return [(1 - w, "goofy_running", t - J0, (-1.9, S), -math.pi / 2, True), (w, "jump", ct, (x, S), -math.pi / 2, False)]
    ct = t - FA + 0.7; x = -4.8 - 0.25 * smooth(0.7, 1.8, ct)
    if t < FA + 0.15:
        k = smooth(FA, FA + 0.15, t)
        return [(1 - k, "jump", t - JU, (-4.8, S), -math.pi / 2, False), (k, "falling_down", ct, (x, S), -math.pi / 2, False)]
    if t < CRAWL:
        w = smooth(FA + 1.5, FA + 2.1, t); a = 0.012 * smooth(FA + 2, FA + 3, t)
        dx = a * math.sin(t * 157.0) * math.sin(t * 9.1 + 1); dy = a * math.sin(t * 131.0 + 2) * math.cos(t * 7.3)
        return [(1 - w, "falling_down", ct, (x, S), -math.pi / 2, False),
                (w, "laying_breathless", t - FA, (LIE_X + dx, S + dy), -math.pi / 2, True)]
    # crawls (cut hides the change) toward the hatch, kneels, reaches down and opens it
    A, B = (LIE_X + 0.3, S + 0.2), (-6.35, S + 1.45)
    cp = lambda t: lerp2(A, B, smooth(CRAWL + 0.5, OPEN - 6, t))
    return seq_layers([(0, "laying_breathless", 0, (LIE_X, S), -math.pi / 2, True),
                       (CRAWL, "crawling", CRAWL, cp, yaw_to(A, B), True),
                       (OPEN - 6, "kneeling_idle", OPEN - 6, B, math.pi, True),
                       (OPEN - 2.2, "picking_up", OPEN - 2.2 - 0.6, B, math.pi, False),
                       (OPEN + 2.5, "kneeling_idle", OPEN, B, math.pi, True),
                       (HAND - 1.5, "terrified", HAND - 1.5, (B[0], B[1] - 0.5), math.pi, False)], t, blend=0.6)

# Machi: behind the counter, ducks when people freeze, comes to Ash, warns, takes the torch
M_BACK = (-5.2, S + 4.78); M_NEAR = (-6.9, S + 0.9)
def machi_path(t):
    if t < 140: return M_BACK
    pts = [M_BACK, (-4.15, S + 4.8), (-4.05, S + 3.5), (-4.6, S + 1.5), M_NEAR]
    u = smooth(140, 146.5, t) * (len(pts) - 1); i = min(int(u), len(pts) - 2)
    return lerp2(pts[i], pts[i + 1], u - i)
def machi_yaw(t):
    if t < 140: return 0.0
    if t < 146.5:
        p0, p1 = machi_path(t - 0.05), machi_path(t + 0.05)
        return yaw_to(p0, p1) if (p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2 > 1e-8 else 0.0
    if t < 186: return yaw_to(M_NEAR, (LIE_X, S))
    return yaw_to(M_NEAR, (-6.4, S + 2.8)) - 1.3                  # her left arm points at the hatch
def machi_layers(t):
    P, Y = machi_path, machi_yaw
    return seq_layers([(0, "breathing_idle", 0, P, Y, True), (F0 + 3, "nervously_look_around", F0 + 3, P, Y, True),
                       (F0 + 14, "kneeling_idle", F0 + 14, P, Y, True), (134, "nervously_look_around", 134, P, Y, True),
                       (140, "walking", 140, P, Y, True), (146.5, "breathing_idle", 146.5, P, Y, True),
                       (156, "hands_forward_gesture", 156, P, Y, False), (160, "shaking_head_no", 160, P, Y, False),
                       (162, "breathing_idle", 162, P, Y, True), (KNOCK + 0.4, "terrified", KNOCK + 0.4, P, Y, False),
                       (186, "pointing", 186, P, Y, False), (189.5, "nervously_look_around", 189.5, P, Y, True),
                       (HAND - 1.2, "terrified", HAND - 1.2, P, Y, False)], t, blend=0.45)
HUM = {"machi": [(147.5, 0.8), (157.0, 0.9), (160.3, 0.9), (187.0, 0.6), (OPEN - 4, 0.8)], "ash": [(149.5, 1.0), (200.5, 1.0)]}
def hum_mouth(n, t, rest=0.12):
    for a, l in HUM.get(n, []):
        if a <= t < a + l: return rest + 0.2 * abs(math.sin((t - a) * math.pi * 3.2))
    return rest

# ------------------------------------------------------------------ the frost on the ground, on the glass
def frost_sheet(name, loc, size, axis, rot=(0, 0, 0)):
    """a frost layer that grows where <axis coordinate> passes a moving front (value node 'front')"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = size; o.rotation_euler = rot; bpy.ops.object.transform_apply(scale=True)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    bs = N["Principled BSDF"]; bs.inputs["Base Color"].default_value = (0.78, 0.9, 1.0, 1)
    bs.inputs["Roughness"].default_value = 0.35; bs.inputs["Coat Weight"].default_value = 0.6
    bs.inputs["Emission Color"].default_value = (0.5, 0.75, 1.0, 1); bs.inputs["Emission Strength"].default_value = 0.08
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5; nz.inputs["Detail"].default_value = 8
    L.new(geo.outputs["Position"], nz.inputs["Vector"])
    vor = N.new("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"; vor.inputs["Scale"].default_value = 9
    L.new(geo.outputs["Position"], vor.inputs["Vector"])
    j = N.new("ShaderNodeMath"); j.operation = "MULTIPLY_ADD"; L.new(nz.outputs["Fac"], j.inputs[0])
    j.inputs[1].default_value = 1.6 if axis != "Z" else 0.5; j.inputs[2].default_value = -0.8 if axis != "Z" else -0.25
    a = N.new("ShaderNodeMath"); a.operation = "ADD"; L.new(sep.outputs[axis[-1]], a.inputs[0]); L.new(j.outputs[0], a.inputs[1])
    sg = N.new("ShaderNodeMath"); sg.operation = "MULTIPLY"; sg.inputs[1].default_value = -1.0 if axis.startswith("-") else 1.0
    L.new(a.outputs[0], sg.inputs[0])
    fr = N.new("ShaderNodeValue"); fr.name = "front"; fr.outputs[0].default_value = -999
    cov = N.new("ShaderNodeMath"); cov.operation = "LESS_THAN"; L.new(sg.outputs[0], cov.inputs[0]); L.new(fr.outputs[0], cov.inputs[1])
    cr = N.new("ShaderNodeMapRange"); L.new(vor.outputs["Distance"], cr.inputs[0])       # crystal veins
    cr.inputs[1].default_value = 0.0; cr.inputs[2].default_value = 0.12; cr.inputs[3].default_value = 1.0; cr.inputs[4].default_value = 0.55
    al = N.new("ShaderNodeMath"); al.operation = "MULTIPLY"; L.new(cov.outputs[0], al.inputs[0]); L.new(cr.outputs[0], al.inputs[1])
    L.new(al.outputs[0], bs.inputs["Alpha"])
    o.data.materials.append(m); return fr
# ground: x -3..23.5, y -62..25, front comes down from +y (value = -y)
GROUND_FRONT = frost_sheet("frost_ground", (10.2, -18.5, 0.012), (27, 87, 1), "-Y")
GLASS_FRONT = frost_sheet("frost_glass", (-2.97, 0.68, 1.55), (2.9, 10.2, 1), "Z", rot=(0, math.radians(90), 0))
def frost_world(t):
    GROUND_FRONT.outputs[0].default_value = -(25.0 - WSPD * max(0.0, t - WAVE0)) if t > WAVE0 else -999
    GLASS_FRONT.outputs[0].default_value = -0.3 + 3.4 * smooth(GLASS0, GLASS0 + 7.0, t) if t > GLASS0 else -999

# the sliding door (from freeze_film), the shop and basement lights, Machi's torch
DOOR = bpy.data.objects.new("door", None); sc.collection.objects.link(DOOR)
_gl = city.material("doorglass", (0.75, 0.85, 0.9, 1), 0.04, 0.0, trans=0.9)
_fr = city.material("doorframe", (0.6, 0.62, 0.64, 1), 0.3, 0.0, 0.9)
for loc, size, m_ in (((0, 0, 1.2), (0.03, 1.42, 2.32), _gl), ((0, -0.73, 1.2), (0.06, 0.06, 2.4), _fr), ((0, 0.73, 1.2), (0.06, 0.06, 2.4), _fr),
                      ((0, 0, 0.03), (0.06, 1.52, 0.06), _fr), ((0, 0, 2.37), (0.06, 1.52, 0.06), _fr), ((-0.05, 0.6, 1.05), (0.03, 0.03, 0.7), _fr)):
    city.box(loc, size, m_, "doorpart").parent = DOOR
SHOPL = next(o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "AREA")
BLIGHT = bpy.data.objects["basement_light"]
bpy.ops.object.light_add(type="SPOT", location=(0, 0, 0)); TORCH = bpy.context.object
TORCH.data.energy = 300; TORCH.data.spot_size = math.radians(38); TORCH.data.spot_blend = 0.5; TORCH.data.color = (1, 0.95, 0.85)
TORCH.data.shadow_soft_size = 0.02
bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.18); TBODY = bpy.context.object
TBODY.data.materials.append(city.material("torch", (0.1, 0.1, 0.11, 1), 0.3, 0.2, 0.6))
bpy.ops.object.light_add(type="AREA", location=(-3.5, S + 0.7, 1.6)); FILL = bpy.context.object
FILL.data.size = 3.0; FILL.data.color = (0.6, 0.75, 1.0); FILL.data.energy = 0; FILL.rotation_euler = (0, math.radians(90), 0)
SUN = next(o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN")
WORLD_BG = sc.world.node_tree.nodes["Background"]

def lights(t):
    if t < DARK: SHOPL.data.energy = 350 * (1.0 if t < KNOCK - 1 else 0.7 + 0.3 * abs(math.sin(t * 31) * math.sin(t * 7)))
    else: SHOPL.data.energy = 350 * (0.6 * (1 - smooth(DARK, DARK + 0.8, t)) * abs(math.sin(t * 40))) + 12 * smooth(DARK + 0.5, DARK + 1.2, t)
    FILL.data.energy = 110 * smooth(DARK, DARK + 1.0, t)            # cold daylight through the frosted glass
    sc.view_settings.exposure = 0.35 * smooth(DARK, DARK + 1.5, t)
    BLIGHT.data.energy = 0 if t < OPEN else 90 * (0.6 + 0.4 * abs(math.sin(t * 17) * math.sin(t * 4.3)))
    SUN.data.energy = 4.0 * (1 - 0.55 * smooth(WAVE0, WAVE0 + 15, t))       # the sky goes grey as the cold comes
    WORLD_BG.inputs[1].default_value = 0.9 * (1 - 0.45 * smooth(WAVE0, WAVE0 + 15, t))
    show = t >= 182.5
    TORCH.hide_render = TBODY.hide_render = not show
    if show:
        h = CH["machi"].wp("RightHand"); f = CH["machi"].wp("RightHandMiddle1")
        tgt = Vector((-6.4, S + 2.9, -0.8)) if t > OPEN else Vector((-6.4, S + 2.8, 0.0))
        d = (tgt - h).normalized(); q = d.to_track_quat("-Z", "Y")
        TORCH.location = h + d * 0.12; TORCH.rotation_euler = q.to_euler()
        TBODY.location = h + d * 0.05; TBODY.rotation_euler = d.to_track_quat("Z", "Y").to_euler()

def set_time(t):
    ash = CH["ash"]
    ash.expr = dict(worry=0.0 if t < ALERT + 1 else (1.0 if t < 75 else 1.6), cry=1.0 if 128 < t < 160 else 0.0, t=t)
    m = 0.15 if t < WAVE0 else (0.6 if t < J0 + 5 else hum_mouth("ash", t, 0.3 if t < 150 else 0.12))
    place_mix(ash, ash_layers(t), mouth=m, blink=blink_at(t, 0))
    mc = CH["machi"]; mc.expr = dict(worry=0.3 if t < F0 else 1.4, cry=0.0, t=t)
    place_mix(mc, machi_layers(t), mouth=hum_mouth("machi", t), blink=blink_at(t, 9))
    for i, n in enumerate(WALKERS):
        ch = CH[n]; fl = frost_level(n, t)
        ch.expr = dict(worry=0 if t < ALERT + 1 else (1.2 if n in PHONE_READERS or t > LOOK else 0.5), t=t)
        place_mix(ch, walker_layers(n, t), mouth=0.15 if fl < 0 else 0.45, blink=1.0 if fl > 1.5 else blink_at(t, i + 1))
        ch.frost(fl)
    for n in PHONES:
        phone_place(n, t, ALERT - 0.4 <= t < (LOOK if n != "ash" else 52.5), t >= ALERT + 0.6)
    DOOR.location = (-3.2, (S - 1.45) + 1.45 * smooth(DOOR0, DOOR0 + 0.8, t), 0)
    LID.rotation_euler = (math.radians(-105) * smooth(OPEN - 0.4, OPEN + 1.0, t), 0, 0)
    frost_world(t); lights(t)

# ------------------------------------------------------------------ cameras: (start, end, fn(u, t))
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM; CAM.data.clip_end = 2000
LAST = {}
def look(pos, tgt, lens):
    LAST["p"], LAST["t"] = Vector(pos), Vector(tgt)
    CAM.location = pos; d = Vector(tgt) - Vector(pos)
    CAM.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); CAM.data.lens = lens
def head(n): return CH[n].HEAD.matrix_world.translation.copy()
def bone(n, b): return CH[n].wp(b).copy()
def V(*a): return Vector(a)
def follow_frost(n):
    """the camera climbs with the frost: feet -> knees -> chest -> face"""
    def f(u, t):
        hp = head(n); x, y = hp.x, hp.y; lv = max(0.05, min(hp.z, frost_level(n, t)))
        side = 1 if x < 10 else -1
        look((x + side * 1.3, y - 1.6, 0.3 + 0.9 * lv), (x, y, lv), 38)
    return f
SHOTS = []
def shot(a, b, fn): SHOTS.append((a, b, fn))
# 1. the city from above, the sun, down to the street
shot(0, 9, lambda u, t: look(V(-120 + 60 * u, -220 + 70 * u, 120 - 30 * u), V(10, -10, 0), 30))
shot(9, 18, lambda u, t: look(V(-35 + 20 * u, -70 + 25 * u, 55 - 35 * u), V(6, 5, 2), 28))
# 2. street life
shot(18, 23, lambda u, t: look(V(6.5, ash_y(t) - 9, 1.6), V(0, ash_y(t) + 1, 1.2), 30))
shot(23, 27, lambda u, t: look(V(-1.6, ash_y(t) - 2.4 + 0.3 * u, 1.55), head("ash"), 45))
shot(27, 31, lambda u, t: look(V(-2.55, S - 1.6 + 0.3 * u, 1.45), V(-5.2, S + 4.78, 1.4), 30))                       # Machi through the glass
shot(31, 35, lambda u, t: look(V(12, 10 - 4 * u, 4.5), V(3, 0, 1.0), 24))
shot(35, 39, lambda u, t: look(head("kazem") + V(1.5, -2.5, 0.1), head("kazem"), 40))
shot(39, ALERT, lambda u, t: look(V(0.9, ash_y(t) - 1.7, 1.5), head("ash") - V(0, 0, 0.05), 40))
# 3. the alert on every phone
PH_OWNER = []
def phone_cu(n):
    def f(u, t):
        PH_OWNER.append(n)
        P = PHONES[n][0].matrix_world; p = P.translation; R3 = P.to_3x3().normalized()
        CAM.matrix_world = Matrix.Translation(p + R3.col[2] * (0.23 - 0.04 * u)) @ R3.to_4x4(); CAM.data.lens = 32
    return f
shot(ALERT, ALERT + 2.5, phone_cu("ash"))
shot(ALERT + 2.5, ALERT + 4, lambda u, t: look(head("ash") + V(0.25, -0.6, -0.12), head("ash"), 50))
shot(ALERT + 4, ALERT + 5.5, phone_cu("ali"))
shot(ALERT + 5.5, ALERT + 7, lambda u, t: look(head("soghra") + V(-0.3, -0.7, 0), head("soghra"), 48))
shot(ALERT + 7, LOOK, lambda u, t: look(V(4.5, ash_y(t) - 10, 3.0), V(0, ash_y(t) + 4, 1.0), 26))
shot(LOOK, LOOK + 6, lambda u, t: look(V(0.4 + 1.0 * u, -10, 2.4), V(0, 8, 1.0), 24))
shot(LOOK + 6, F0, lambda u, t: look(head("ash") + V(-0.5, -0.9, 0.05), head("ash"), 42))
# 4. the freezing montage, following the frost up each person; every 4th a wide
for i, n in enumerate(ORDER[:-1]):
    a = TF[n] - 0.5; b = a + FD
    if i % 4 == 3: shot(a, b, (lambda n: lambda u, t: look(head(n) + V(2.5 + u, -4.5, 0.8), head(n) - V(0, 0, 0.6), 30))(n))
    else: shot(a, b, follow_frost(n))
# 5. the wave and Ash's run
T5 = TF[ORDER[-2]] - 0.5 + FD
WF = lambda t: 25 - WSPD * (t - WAVE0)
shot(T5, 110.0, lambda u, t: look(head("ash") + V(0.2, -0.75, 0.0), head("ash"), 50))
shot(110.0, M_RUN, lambda u, t: look(V(1.8, WF(t) - 4.5, 0.3), V(1.0, WF(t) + 2.5, 0.0), 22))   # the frost racing down the pavement
shot(M_RUN, TF["mohsen"] + 0.3, lambda u, t: look(V(3.4, M_FALL_Y - 4.2, 1.2), V(1.4, M_FALL_Y + 0.8, 0.4), 28))
shot(TF["mohsen"] + 0.3, J0 + 2.0, lambda u, t: look(V(2.3, S - 4.8, 1.6), V(-2.0, S + 0.3, 1.0), 26))
shot(J0 + 2.0, J0 + 3.0, lambda u, t: look(V(2.4, M_FALL_Y - 1.4, 0.5), V(1.4, M_FALL_Y + 0.4, 0.15), 35))   # Mohsen, ice
shot(J0 + 3.0, GLASS0 + 3, lambda u, t: look(V(-7.5, S - 2.2, 1.7), V(-1.5, S + 3.2, 0.75), 22))
shot(GLASS0 + 3, GLASS0 + 8, lambda u, t: look(V(-4.2, S - 0.5, 0.2 + 2.2 * u), V(-2.97, S + 0.6, 0.1 + 2.4 * u), 30))  # frost on the glass
# 6. inside: shivering, Machi comes out
shot(GLASS0 + 8, 133, lambda u, t: look(bone("ash", "RightHand") + V(0.35, -0.45, 0.25), bone("ash", "RightHand"), 45))
shot(133, 137, lambda u, t: look(head("ash") + V(-0.1, -0.25, 0.55), head("ash"), 40))
shot(137, 140, lambda u, t: look(V(-5.2, S + 3.4, 1.35), head("machi"), 38))                           # her eyes over the counter
shot(140, 146.5, lambda u, t: look(V(-3.6, S - 1.0, 1.9), head("machi"), 28))
shot(146.5, 149.3, lambda u, t: look(head("machi") + V(1.0, -0.9, -0.2), head("machi"), 40))
shot(149.3, 151.5, lambda u, t: look(head("ash") + V(-0.4, 0.6, 0.6), head("ash"), 42))
shot(151.5, 156, lambda u, t: look(V(-4.0, S + 1.6, 1.3), V(-6.0, S + 0.4, 0.6), 26))
shot(156, 162, lambda u, t: look(head("machi") + V(1.2, -1.0, -0.25), head("machi") - V(0, 0, 0.25), 32))
shot(162, KNOCK - 1, lambda u, t: look(V(-2.0, S - 0.2, 1.3), V(-1.0, S + 0.3, 1.3), 30))           # the frozen street through frost
# 7. the knocks, the dark, the hatch
shot(KNOCK - 1, KNOCK + 3, lambda u, t: look(V(-6.4, S + 1.2, 1.4 - 0.3 * u), V(-6.4, S + 2.8, 0), 30))
shot(KNOCK + 3, KNOCK + 6, lambda u, t: look(head("machi") + V(0.9, -0.6, 0), head("machi"), 45))
shot(KNOCK + 6, KNOCK + 9, lambda u, t: look(head("ash") + V(0.3, 0.5, 0.45), head("ash"), 45))
shot(KNOCK + 9, DARK, lambda u, t: look(V(-6.4, S + 1.9, 0.35), V(-6.4, S + 2.8, 0.02), 26))
shot(DARK, DARK + 4, lambda u, t: look(V(-3.6, S - 1.2, 2.1), V(-6.3, S + 2.0, 0.5), 22))
shot(DARK + 4, DARK + 8, lambda u, t: look(head("machi") + V(-0.4, -1.2, 0.2), bone("machi", "RightHand"), 35))
shot(DARK + 8, CRAWL, lambda u, t: look(V(-4.5, S + 2.4, 1.6), V(-6.5, S + 1.3, 0.9), 30))
shot(CRAWL, CRAWL + 5, lambda u, t: look(V(-5.0, S + 2.6, 0.5), head("ash"), 30))
shot(CRAWL + 5, OPEN - 6, lambda u, t: look(V(-4.0, S - 0.6, 1.8), V(-6.3, S + 1.6, 0.4), 26))
shot(OPEN - 6, OPEN - 2.2, lambda u, t: look(head("ash") + V(0.5, 0.75, 0.1), head("ash"), 45))
shot(OPEN - 2.2, OPEN + 0.3, lambda u, t: look(bone("ash", "RightHand") + V(0.4, -0.4, 0.3), V(-6.4, S + 2.0, 0.05), 40))
shot(OPEN + 0.3, OPEN + 4, lambda u, t: look(V(-5.4, S + 4.8, 1.1), V(-6.3, S + 2.2, 0.6), 30))
shot(OPEN + 4, HAND - 2, lambda u, t: look(V(-6.4 + 0.1 * u, S + 1.7, 1.5 - 0.3 * u), V(-6.4, S + 3.6, -2.4), 26))
shot(HAND - 2, HAND + 4, lambda u, t: look(V(-6.4, S + 2.6, 0.3 - 0.2 * u), V(-6.35, S + 4.4, -2.9), 30 + 15 * u))
shot(HAND + 4, END, lambda u, t: look(head("ash") + V(0.0, 0.45, 0.05), head("ash"), 45))

# the frozen hand on the bottom step (Part 2 starts here)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05); FH = bpy.context.object; FH.scale = (1.0, 1.8, 0.5)
FH.location = (-6.35, S + 4.45, -2.95); FH.data.materials.append(ashchar.ice())
FINGERS = [FH]
for k in range(4):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.011, depth=0.08, location=(-6.38 + k * 0.022, S + 4.52, -2.93))
    o = bpy.context.object; o.rotation_euler = (math.radians(80), 0, 0); o.data.materials.append(ashchar.ice()); FINGERS.append(o)

def camera(t):
    for a, b, fn in SHOTS:
        if a <= t < b: fn((t - a) / (b - a), t); return
    SHOTS[-1][2](1.0, t)

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.use_denoising = True
sc.cycles.samples = int(os.environ.get("SAMPLES", "20")); sc.cycles.max_bounces = 6
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.image_settings.file_format = "PNG"

def ch_objects(ch): return ch.all_objects() + ch.face + [ch.lips]
def clear_view():
    """hide anyone standing between the camera and what it looks at"""
    LAST.clear(); return
HIDDEN = []
def hide_blockers():
    while HIDDEN: HIDDEN.pop().hide_render = False
    if "p" not in LAST: return
    p, q = LAST["p"], LAST["t"]; d = q - p; L = d.length
    if L < 1e-3: return
    d /= L
    for ch in CH.values():
        for pt in (ch.HEAD.matrix_world.translation, ch.wp("Hips"), ch.wp("Spine2")):
            s_ = (pt - p).dot(d)
            if 0.0 < s_ < L - 0.7 and (pt - (p + d * s_)).length < 0.45:
                for o in ch_objects(ch):
                    if not o.hide_render: o.hide_render = True; HIDDEN.append(o)
                break
def render_at(t, path):
    LAST.clear(); PH_OWNER.clear(); set_time(t); camera(t); hide_blockers()
    for n in PH_OWNER:                                   # the phone close-up: hide the owner's head and hair
        ch = CH[n]
        for o in [ch.HEAD, ch.lips, getattr(ch, "mouth", ch.lips)] + list(ch.face) + ch.all_objects():
            if not o.hide_render: o.hide_render = True; HIDDEN.append(o)
    for o in FINGERS: o.hide_render = t < HAND
    sc.render.filepath = path; t0 = time.time(); bpy.ops.render.render(write_still=True)
    print("frame", path, round(time.time() - t0, 1), flush=True)

if mode == "still":
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for a in args: render_at(float(a), os.path.join(HERE, "test", f"y1_{float(a):06.2f}.png"))
elif mode == "serve":                               # build once, then render whatever cmd file asks (test loop)
    CMD = args[0]; DONE = CMD + ".done"
    while True:
        if os.path.exists(CMD):
            lines = open(CMD).read().split("\n"); os.remove(CMD)
            for ln in lines:
                w = ln.split()
                if not w: continue
                if w[0] == "quit": sys.exit(0)
                if w[0] == "exec": exec(" ".join(w[1:]), globals()); continue
                if w[0] == "reload":                     # re-read the SHOTS from a file of shot() lines
                    exec(open(w[1]).read(), globals()); continue
                tt = float(w[1]); out = w[2]
                render_at(tt, out)
            open(DONE, "w").write("ok")
        time.sleep(1)
elif mode == "shots":
    for a, b, _ in SHOTS: print("SHOT", round(a, 2), round(b, 2))
else:
    f0, f1 = int(args[0]), int(args[1]); out = os.path.join(HERE, "frames", "yakh1"); os.makedirs(out, exist_ok=True)
    for f in range(f0, f1 + 1):
        p = os.path.join(out, f"f_{f:04d}.png")
        if os.path.exists(p): continue
        render_at((f - 1) / FPS, p)
