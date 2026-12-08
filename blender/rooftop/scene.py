"""«پشت بام» — a night rooftop. Realistic cast look (EEVEE, AgX, soft night light), bodies driven by Mixamo.
(The comic look was banned by the user on 8 Dec.)

Me and Arian look over the city; three men burst out of the stair door; I fight and knock all three down; then
Arian walks up and pushes me over the parapet.  From the alley we see them at the edge: «تموم شد... مُرد.»
I lie on a heap of cardboard boxes... and open my eyes.

    ../cast/bpy.sh scene.py --still 40,120,...      -> test/s_XXXX.png
    ../cast/bpy.sh scene.py --save                  -> roof.blend (render.py renders from it)
"""
import bpy, sys, os, math, json, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, os.path.join(HERE, "..", "studio"))
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.append(os.path.join(HERE, "..", "shelter3"))     # look.py, mocap2.py
import cast, anim  # noqa: E402
import look as LK         # noqa: E402
import mocap2 as MC       # noqa: E402
import props as P         # noqa: E402
import toon_look as T     # noqa: E402
from captions import LINES, END, speaking  # noqa: E402

cast.STYLE = None                     # realistic faces (no cartoon targets)
LK.CLOTHES.pop("me", None)
LK.SKIN.update({"arian": (0.76, 0.46, 0.31), "leader": (0.68, 0.42, 0.28), "thug1": (0.74, 0.47, 0.33),
                "thug2": (0.64, 0.4, 0.27)})
LK.IRIS.update({"arian": (0.12, 0.07, 0.03), "leader": (0.1, 0.06, 0.03), "thug1": (0.12, 0.08, 0.04),
                "thug2": (0.1, 0.06, 0.03)})
FPS = 24
N = int(END * FPS)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
sc.frame_step = 2
MOC = os.path.join(HERE, "..", "mocap")
ALLEY_Z = -12.0                       # the alley floor, 12 m below the roof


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
    act = ad.action
    if hasattr(act, "fcurves") and len(act.fcurves):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                out += list(cb.fcurves)
    return out


def key_vis(o, pts):
    for t, v in pts:
        f = max(1, fr(t)) if t > 0 else 1
        o.hide_render = not v
        o.hide_viewport = False
        o.keyframe_insert("hide_render", frame=f)
    for fc in fcurves_of(o):
        if fc.data_path == "hide_render":
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"


# ------------------------------------------------------------------ set
M_ = dict(
    roof=P.mat("Roof", (0.36, 0.35, 0.34), 0.9), parapet=P.mat("Parapet", (0.55, 0.52, 0.48), 0.9),
    wall=P.mat("Building wall", (0.5, 0.42, 0.36), 0.9), stair=P.mat("Stair house", (0.6, 0.56, 0.5), 0.9),
    door=P.mat("Steel door", (0.25, 0.3, 0.34), 0.4, metal=0.5), tank=P.mat("Water tank", (0.75, 0.75, 0.72), 0.5),
    ac=P.mat("AC unit", (0.82, 0.82, 0.8), 0.5), pipe=P.mat("Pipe", (0.3, 0.3, 0.32), 0.5, metal=0.6),
    alley=P.mat("Alley floor", (0.2, 0.2, 0.22), 0.9), box=P.mat("Cardboard", (0.55, 0.4, 0.24), 0.9),
    bag=P.mat("Bin bag", (0.06, 0.06, 0.07), 0.4), far=P.mat("Far building", (0.12, 0.13, 0.18), 0.9),
    win=P.mat("Lit window", (1.0, 0.78, 0.45), 0.5, emit=(1.0, 0.78, 0.45), strength=2.5),
    winb=P.mat("Blue window", (0.6, 0.75, 1.0), 0.5, emit=(0.6, 0.75, 1.0), strength=1.6),
    bulb=P.mat("Bulb", (1.0, 0.85, 0.6), 0.5, emit=(1.0, 0.85, 0.6), strength=8.0),
)
SET = []


def box(loc, size, m, name="Set"):
    o = P.box(loc, size, M_[m] if isinstance(m, str) else m, name)
    o.data.transform(Matrix.Translation(-Vector(loc)))
    o.location = loc
    SET.append(o)
    return o


# our roof: x -5..5, y -5..4 at z 0; parapet 0.45 high; the building wall goes down to the alley
box((0, -0.5, -0.1), (10, 9, 0.2), "roof", "Roof floor")
box((0, 3.95, 0.22), (10, 0.18, 0.45), "parapet", "Parapet front")
box((0, -5.0, 0.22), (10, 0.18, 0.45), "parapet", "Parapet back")
for x in (-5.0, 5.0):
    box((x, -0.5, 0.22), (0.18, 9, 0.45), "parapet", "Parapet side")
box((0, 4.0, ALLEY_Z / 2 - 0.1), (10, 0.2, -ALLEY_Z), "wall", "Building front wall")
for i in range(5):                                   # dark windows down the wall (seen while falling)
    for xx in (-3.0, -1.0, 1.0, 3.0):
        w = box((xx, 4.11, -1.8 - i * 2.2), (0.9, 0.04, 1.1), "far" if (i + int(xx)) % 3 else "win", "Wall window")
# stair house with the steel door (door faces +Y), lamp above it
box((-3.0, -3.8, 1.2), (2.4, 2.2, 2.4), "stair", "Stair house")
hinge = P.empty("Door hinge", (-3.55, -2.68, 0))
leaf = box((-3.1, -2.68, 1.0), (0.9, 0.06, 2.0), "door", "Stair door")
leaf.parent = hinge
leaf.matrix_parent_inverse = hinge.matrix_world.inverted()
for t, a in ((0.0, 0), (7.2, 0), (7.45, -105), (7.7, -92), (END, -92)):     # kicked open
    hinge.rotation_euler = (0, 0, math.radians(a))
    hinge.keyframe_insert("rotation_euler", index=2, frame=fr(t))
SET.append(P.sphere((-3.0, -2.6, 2.25), 0.07, M_["bulb"], "Door bulb"))
# water tank, AC units, a pipe and an antenna
SET.append(P.cyl((3.2, -3.4, 0.0), (3.2, -3.4, 1.4), 0.75, M_["tank"], "Water tank"))
box((3.8, 1.2, 0.35), (0.9, 0.6, 0.7), "ac", "AC unit")
box((-4.2, 1.6, 0.35), (0.9, 0.6, 0.7), "ac", "AC unit 2")
SET.append(P.cyl((-4.8, -4.6, 0.0), (-4.8, -4.6, 3.2), 0.03, M_["pipe"], "Antenna"))
SET.append(P.cyl((4.8, 3.8, 0.0), (4.8, -4.8, 0.0), 0.05, M_["pipe"], "Roof pipe"))
# the alley below: floor, the building across, a heap of cardboard and bin bags where I land
box((0, 6.5, ALLEY_Z - 0.1), (14, 5, 0.2), "alley", "Alley floor")
box((0, 9.2, ALLEY_Z / 2 - 1.5), (14, 0.4, -ALLEY_Z + 3), "far", "Building across")
rnd = random.Random(4)
for j in range(12):                                  # flattened boxes: a low heap, ~0.3 m
    sx, sy, sz = rnd.uniform(0.7, 1.1), rnd.uniform(0.5, 0.9), 0.07
    b = box((rnd.uniform(-1.1, 1.1), 5.2 + rnd.uniform(-0.8, 0.8), ALLEY_Z + 0.04 + 0.06 * (j % 4)),
            (sx, sy, sz), "box", "Cardboard")
    b.rotation_euler = (0, 0, rnd.uniform(-0.5, 0.5))
for j in range(4):
    SET.append(P.sphere((-2.0 - 0.7 * j, 5.0 + rnd.uniform(-0.4, 0.8), ALLEY_Z + 0.3), 0.4, M_["bag"],
                        "Bin bag", scale=(1, 0.8, 0.7)))
# the city: rows of dark towers with lit windows far beyond the parapet (+Y) and to the sides
rnd = random.Random(11)
for row, (y0, n) in enumerate(((22, 14), (38, 16), (60, 18))):
    for i in range(n):
        x = -60 + i * (120 / n) + rnd.uniform(-3, 3)
        h = rnd.uniform(10, 34) + row * 6
        wd = rnd.uniform(5, 9)
        box((x, y0 + rnd.uniform(-3, 3), ALLEY_Z + h / 2), (wd, 6, h), "far", "City tower")
        for k in range(int(h / 3)):
            for m in range(3):
                if rnd.random() < 0.35:
                    box((x - wd / 3 + m * wd / 3, y0 - 3.05, ALLEY_Z + 2 + k * 3), (0.9, 0.05, 1.2),
                        "win" if rnd.random() < 0.7 else "winb", "City window")
# lights: cold moon, warm door bulb, the city's glow, a dim lamp in the alley
moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
sc.collection.objects.link(moon)
moon.data.energy, moon.data.color = 0.9, (0.6, 0.7, 1.0)
moon.data.use_shadow = True
moon.rotation_euler = (math.radians(55), 0, math.radians(150))
door_l = P.area_light((-3.0, -2.2, 2.3), (-2.0, 0.5, 0), 120, 1.0, (1.0, 0.75, 0.45), name="Door lamp")
city_l = P.area_light((0, 12, 4), (0, 0, 0.8), 260, 12.0, (0.55, 0.6, 0.95), name="City glow")
fill_l = P.area_light((2, -2, 4.5), (0, 2.2, 0.8), 70, 4.0, (0.7, 0.75, 1.0), name="Fill")
alley_l = P.area_light((1.5, 7.5, ALLEY_Z + 3.5), (0, 5.2, ALLEY_Z), 160, 2.0, (1.0, 0.7, 0.4), name="Alley lamp")
w = bpy.data.worlds.new("W")
sc.world = w
w.color = (0.02, 0.025, 0.05)
w.use_nodes = True
_bg = w.node_tree.nodes.get("Background")
_bg.inputs[0].default_value = (0.006, 0.009, 0.025, 1)
_bg.inputs[1].default_value = 0.35

# ------------------------------------------------------------------ cast
THUG = dict(gender=1.0, age=0.5, height=0.6, weight=0.55, muscle=0.7, skin="young_caucasian_male",
            skin_tint=cast.WARM, brow="eyebrow006", hair_col=(0.05, 0.04, 0.035))
DEFS = {
    "leader": dict(THUG, fa="سردسته", age=0.55, height=0.65, weight=0.6, hair="short04",
                   clothes={"elvs_hooded_sweat_jacket1": (0.06, 0.06, 0.07), "cortu_cargo_pants": (0.12, 0.12, 0.12),
                            "shoes01": None}),
    "thug1": dict(THUG, fa="مرد ۱", hair="short01",
                  clothes={"elvs_hooded_sweat_jacket1": (0.22, 0.08, 0.08), "punkduck_male_classic_jeans": None,
                           "shoes01": None}),
    "thug2": dict(THUG, fa="مرد ۲", age=0.45, height=0.5, hair="short03",
                  clothes={"toigo_fisherman_sweater": (0.15, 0.17, 0.2), "cortu_cargo_pants": (0.2, 0.18, 0.12),
                           "shoes01": None}),
}
cast.CAST.update(DEFS)
CH = {}
for k in ("me", "arian", "leader", "thug1", "thug2"):
    if k in DEFS:
        ch = cast._build(k, DEFS[k], "hero")
    else:
        ch = cast.spawn(k)
    CH[k] = ch
CLIP = {}
DIRTY = set()


def clip(name):
    if name not in CLIP:
        CLIP[name] = MC.load(os.path.join(MOC, name + ".fbx"))
    return CLIP[name]


def sync():
    for w_ in list(DIRTY):
        MC.flush(CH[w_])
    DIRTY.clear()


def act(who, name, t0, t1, pos, facing, **kw):
    n = fr(t1) - fr(t0)
    pos = (pos[0], pos[1], pos[2] if len(pos) > 2 else 0.0)
    MC.apply(CH[who], clip(name), start=fr(t0), length=n, offset=pos, facing=facing, **kw)
    DIRTY.add(who)


def face_to(a, b):
    """facing angle (0 = +Y, 90 = -X) for someone at a looking at b"""
    return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))


def walk(who, t0, t1, p0, p1, clip_name="walking"):
    """walk in place along p0 -> p1 (straight line), facing the way he goes"""
    fac = face_to(p0, p1)
    n = fr(t1) - fr(t0)

    def place(j, p0=p0, p1=p1, n=n, fac=fac):
        u = j / max(1, n - 1)
        return (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, 0.0), fac
    MC.apply(CH[who], clip(clip_name), start=fr(t0), length=n, in_place=True, loop=True, place=place)
    DIRTY.add(who)


def toward(a, b, d):
    """a moved d metres towards b (the step into a kick)"""
    v = Vector((b[0] - a[0], b[1] - a[1]))
    v.normalize()
    return (a[0] + v.x * d, a[1] + v.y * d)


def guard_step(t0, t1, opp, t_hit, step):
    """«من» in the guard stance facing `opp`; he skips in by `step` metres for the kick that lands at t_hit"""
    fac = face_to(ME, opp)
    n = fr(t1) - fr(t0)
    near = toward(ME, opp, step)

    def place(j):
        t = t0 + j / FPS
        u = seg(t, t_hit - 0.42, t_hit - 0.12) * (1 - seg(t, t_hit + 0.4, t_hit + 0.75))
        return (ME[0] + (near[0] - ME[0]) * u, ME[1] + (near[1] - ME[1]) * u, 0.0), fac
    MC.apply(CH["me"], clip("cross_punch"), start=fr(t0), length=n, speed=0.04, place=place)
    DIRTY.add("me")


# positions (x, y) on the roof
ME = (0.0, 2.9)
AR0 = (1.1, 3.0)
DOOR = (-3.0, -2.4)
T1 = (0.15, 1.85)          # thug 1 in front of me
T2 = (1.0, 3.5)            # thug 2 sneaks along the parapet behind me
LD = (-0.85, 2.05)         # the leader, from my left
# ---- 0-7.4: me and Arian at the parapet
act("me", "breathing_idle", 0.0, 4.0, ME, 0)
act("arian", "breathing_idle", 0.0, 4.0, AR0, 0, src_from=2.0)
act("me", "breathing_idle", 4.0, 7.4, ME, -75, src_from=4.0)
act("arian", "thinking", 4.0, 7.4, AR0, 95)
# ---- 7.4: the door is kicked open; three men come out and walk at me
walk("leader", 7.4, 10.6, (DOOR[0], DOOR[1] + 0.3), (LD[0] - 0.9, LD[1] - 1.6), "start_walking")
walk("thug1", 7.7, 11.8, (DOOR[0] + 0.4, DOOR[1] + 0.2), (T1[0], T1[1] - 0.55))
walk("thug2", 7.9, 12.6, (DOOR[0] + 0.8, DOOR[1]), (2.2, 3.3))
act("me", "male_action_pose", 7.4, 10.5, ME, face_to(ME, DOOR))
act("arian", "terrified", 7.4, 10.5, AR0, face_to(AR0, DOOR), src_from=1.0)
act("me", "breathing_idle", 10.5, 12.0, ME, face_to(ME, T1), src_from=1.0)
walk("arian", 10.6, 12.2, AR0, (3.0, 2.2))
act("arian", "terrified", 12.2, 25.0, (3.0, 2.2), face_to((3.0, 2.2), ME), src_from=3.0)
act("leader", "breathing_idle", 10.6, 16.6, (LD[0] - 0.9, LD[1] - 1.6), face_to((LD[0] - 0.9, LD[1] - 1.6), ME))
# ---- fight 1 (12.0-14.5): thug 1 swings, I hit him with a straight punch
act("thug1", "cross_punch", 11.8, 12.9, (T1[0], T1[1] - 0.55), face_to(T1, ME))
guard_step(12.3, 14.4, T1, 13.458, 0.6)       # taekwondo guard; a skip-step in for the kick
# ---- fight 2 (14.4-17.0): thug 2 comes from behind along the parapet; I turn and hammer him
walk("thug2", 12.6, 14.6, (2.2, 3.3), T2)
act("thug2", "zombie_attack", 14.6, 15.3, T2, face_to(T2, ME))
guard_step(14.4, 17.0, T2, 15.833, 0.7)
# ---- fight 3 (16.6-20.0): the leader charges, I knock him down
walk("leader", 16.6, 17.5, (LD[0] - 0.9, LD[1] - 1.6), LD, "zombie_run")
act("leader", "zombie_attack", 17.5, 18.2, LD, face_to(LD, ME))
guard_step(17.0, 20.2, LD, 18.875, 0.35)
sync()


def peak_reach(who, t0, t1, target):
    """time when `who`'s right fist is closest to `target` (x, y) between t0 and t1"""
    rig = CH[who].rig
    best = (1e9, t0)
    for f in range(fr(t0), fr(t1)):
        sc.frame_set(f)
        p = (rig.matrix_world @ rig.pose.bones["hand_r"].matrix).translation
        for side in ("hand_r", "hand_l"):
            p = (rig.matrix_world @ rig.pose.bones[side].matrix).translation
            d = (Vector((p.x, p.y)) - Vector(target)).length
            if d < best[0]:
                best = (d, (f - 1) / FPS)
    return best[1]


HIT1, HIT2, HIT3 = 13.458, 15.833, 18.875      # the frames the kicks land (the rendered reactions are keyed to these)
print("HITS", round(HIT1, 2), round(HIT2, 2), round(HIT3, 2))
# the men react on the frame my fist lands (getting_smashed: the blow lands ~0.35 s into the clip)
act("thug1", "getting_smashed", HIT1 - 0.35, END, T1, face_to(T1, ME))
act("thug2", "zombie_death", HIT2 - 0.3, 25.0, T2, face_to(T2, ME))
act("leader", "getting_smashed", HIT3 - 0.35, 23.2, LD, face_to(LD, ME))
# ---- 20-27.3: I stand there breathing; the leader laughs on the floor; Arian walks up to me
act("me", "breathing_idle", 20.2, 27.25, ME, face_to(ME, LD))
act("leader", "pushing", 23.2, 30.0, LD, face_to(LD, ME), speed=0.35)      # props himself up on the floor
AR_P = (0.05, 2.25)
walk("arian", 25.0, 26.8, (3.0, 2.2), AR_P)
act("arian", "hands_forward_gesture", 26.8, 30.0, AR_P, face_to(AR_P, ME))
# ---- 27.3: the push.  I'm thrown back over the parapet (the clip ends lying; the fall is added below)
act("me", "getting_smashed", 27.2, END, ME, face_to(ME, AR_P), src_from=0.15)
# ---- 30-36.3: at the edge, the three men and Arian look down into the alley
EDGE = {"leader": (-0.6, 3.72), "thug1": (0.45, 3.7), "thug2": (1.35, 3.68), "arian": (-1.5, 3.7)}
for k, p in EDGE.items():
    act(k, "breathing_idle", 30.0, END, p, 0, src_from=1.0 + 0.7 * len(k))
sync()
for k in EDGE:
    pb = CH[k].rig.pose.bones
    for bn, ang in (("neck_01", 25), ("head", 30)):
        if bn in pb:
            c = pb[bn].constraints.new("TRANSFORM")
            c.owner_space = c.target_space = "LOCAL"
            c.target = CH[k].rig
            c.subtarget = bn
            c.map_to = "ROTATION"
            c.influence = 0.0
            c.to_min_x_rot = c.to_max_x_rot = math.radians(ang)
            c.keyframe_insert("influence", frame=fr(29.9))
            c.influence = 1.0
            c.keyframe_insert("influence", frame=fr(30.0))

# the fall: once my pelvis passes the parapet, gravity takes me down to the cardboard heap
rig = CH["me"].rig
t_cross, p_cross = None, None
for f in range(fr(27.2), fr(30.0)):
    sc.frame_set(f)
    p = rig.matrix_world @ rig.pose.bones["pelvis"].head
    if p.y > 3.9 and t_cross is None:
        t_cross, p_cross = (f - 1) / FPS, p.copy()
if t_cross is None:
    t_cross = 27.75
sc.frame_set(fr(29.5))
p_lie = rig.matrix_world @ rig.pose.bones["pelvis"].head
LAND = Vector((0.1, 5.2, ALLEY_Z + 0.42))             # top of the heap
drop = LAND - p_lie
T_FALL = math.sqrt(2 * -drop.z / 9.8) * 1.5     # a little slow motion
print("FALL", round(t_cross, 2), round(T_FALL, 2), tuple(round(v, 2) for v in drop))
for f in range(fr(27.2), N + 1):
    t = (f - 1) / FPS
    u = 0.0 if t < t_cross else min(1.0, (t - t_cross) / T_FALL)
    rig.delta_location = (drop.x * u, drop.y * min(1.0, u * 1.6), drop.z * u * u)
    rig.keyframe_insert("delta_location", frame=f)
T_LAND = t_cross + T_FALL

# ---- taekwondo kicks (the user is a taekwondo fighter): the legs are keyed by hand on top of the guard stance.
# Bone-local X: thigh -X raises the leg forward, calf +X bends the knee; spine_01 -X leans back.
from mathutils import Quaternion, Euler


def qx(deg, z=0.0):
    return Euler((math.radians(deg), 0.0, math.radians(z)), "XYZ").to_quaternion()


def kick(t_hit, side, target):
    """chamber (knee up) -> snap the leg out so the foot lands on `target` (x, y, z) at t_hit -> rechamber -> down.
    The guard stance turns the hips, so the leg's aim (pitch + turn about the hip) is searched for."""
    rig_ = CH["me"].rig
    pbs = rig_.pose.bones
    th, ca, sp = pbs["thigh_" + side], pbs["calf_" + side], pbs["spine_01"]
    for b_ in (th, ca, sp):
        b_.rotation_mode = "QUATERNION"
    sc.frame_set(fr(t_hit))
    tgt = Vector(target)
    # aim the thigh straight at the target: world rotation from the bone's identity pose -> bone local
    base = {b_.name: b_.rotation_quaternion.copy() for b_ in (th, ca, sp)}
    sp.rotation_quaternion = qx(-14)
    ca.rotation_quaternion = qx(4)
    th.rotation_quaternion = Quaternion()
    bpy.context.view_layer.update()
    Mw = (rig_.matrix_world @ th.matrix).to_quaternion()
    hip = rig_.matrix_world @ th.head
    cur = Mw @ Vector((0, 1, 0))
    want = (tgt - hip).normalized()
    q_kick = Mw.inverted() @ cur.rotation_difference(want) @ Mw
    th.rotation_quaternion = q_kick
    bpy.context.view_layer.update()
    miss = ((rig_.matrix_world @ pbs["foot_" + side].tail) - tgt).length
    for b_ in (th, ca, sp):
        b_.rotation_quaternion = base[b_.name]
    q_ch = Quaternion().slerp(q_kick, 0.75)          # chamber: knee lifted most of the way, shin folded
    best = (miss, 0.0, 0.0)
    keys = [(-0.42, 0.0, (Quaternion(), 0, 0)), (-0.2, 1.0, (q_ch, 115, -4)), (0.0, 1.0, (q_kick, 4, -14)),
            (0.12, 1.0, (q_kick, 10, -14)), (0.32, 1.0, (q_ch, 115, -6)), (0.55, 0.0, (Quaternion(), 0, 0))]
    f0, f1 = fr(t_hit + keys[0][0]), fr(t_hit + keys[-1][0])
    for f in range(f0, f1 + 1):
        dt = (f - 1) / FPS - t_hit
        for (a, wa, pa), (b, wb, pb_) in zip(keys, keys[1:]):
            if a <= dt <= b:
                u = seg(dt, a, b)
                w_ = wa + (wb - wa) * u
                p = [pa[0].slerp(pb_[0], u), pa[1] + (pb_[1] - pa[1]) * u, pa[2] + (pb_[2] - pa[2]) * u]
                break
        sc.frame_set(f)
        for bone, q in ((th, p[0]), (ca, qx(p[1])), (sp, qx(p[2]))):
            cur = bone.rotation_quaternion.copy()
            bone.rotation_quaternion = cur.slerp(q, w_)
            bone.keyframe_insert("rotation_quaternion", frame=f)
    sc.frame_set(fr(t_hit))
    foot = rig_.matrix_world @ pbs["foot_" + side].tail
    hip = rig_.matrix_world @ th.head
    print("HIP", tuple(round(v, 2) for v in hip), "to target", round((hip - tgt).length, 2), "leg", round((rig_.matrix_world @ pbs["foot_" + side].tail - hip).length, 2))
    print("KICK", t_hit, side, "miss", round(best[0], 2), tuple(round(v, 2) for v in foot))


kick(HIT1, "r", (T1[0], T1[1], 1.15))      # ap chagi into thug 1's chest
kick(HIT2, "r", (T2[0], T2[1], 1.5))       # a high kick to thug 2's head
kick(HIT3, "l", (LD[0], LD[1], 1.35))      # the leader, with the left leg

# ---- faces, lips and visibility
WORRY = {"me": [(0, 0.2), (7.3, 1.4), (12.0, 0.9), (20.2, 1.2), (26.0, 0.6), (27.4, 2.0), (39.6, 1.8)],
         "arian": [(0, 0.2), (7.3, 2.0), (25.0, 1.6)], "leader": [(0, 0.0)], "thug1": [(0, 0.0)], "thug2": [(0, 0.0)]}
EYES_SHUT = {"me": (T_LAND, 39.4)}
PRESENT = {"me": [(0, END)], "arian": [(0, END)], "leader": [(7.3, END)], "thug1": [(7.5, END)],
           "thug2": [(7.7, END)]}


def worry(who, t):
    pts = WORRY[who]
    v = pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:] + [(999, pts[-1][1])]):
        if a <= t < b:
            v = va + (vb - va) * seg(t, a, min(b, a + 0.6))
    return v


def present(who, t):
    return any(a <= t < b for a, b in PRESENT[who])


for who, ch in CH.items():
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        st = dict(t=t, seed=ch.seed, worry=worry(who, t), talking=speaking(who, t), zombie=0.0)
        if who == "leader" and 23.4 <= t <= 25.7:
            st["smile"] = 0.8
        if who == "me" and 27.5 <= t <= 28.5:
            st["scream"] = 0.9
        vals = anim.face(st)
        a, b = EYES_SHUT.get(who, (1e9, 0))
        if a <= t < b:
            vals["eye-left-closure"] = vals["eye-right-closure"] = 1.0
        elif b <= t < b + 0.5:
            vals["eye-left-closure"] = vals["eye-right-closure"] = 1.0 - seg(t, b, b + 0.4)
        sk = ch.body.data.shape_keys
        for k, v in vals.items():
            if k in ch.keys:
                ch._put(sk, f'key_blocks["{k}"].value', 0, f, max(0.0, min(1.0, v)))
        if f == 1 or present(who, t) != present(who, t - 1 / FPS):
            ch.hide(f, not present(who, t))
    ch.flush()

# ------------------------------------------------------------------ camera: (t0, t1, cam0, cam1, aim0, aim1, lens)
sc.frame_set(1)


def head(who, t):
    sc.frame_set(fr(t))
    r = CH[who].rig
    return tuple(r.matrix_world @ r.pose.bones["head"].head)


SHOTS = [
    (0.0, 4.0, (0.7, -1.4, 1.75), (0.6, -0.6, 1.7), (0.4, 6.0, 1.2), (0.4, 6.0, 1.25), 22),      # the two, the city
    (4.0, 7.4, (0.5, 5.4, 1.55), (0.55, 5.2, 1.55), (0.55, 2.95, 1.45), (0.55, 2.95, 1.45), 30),  # from the air
    (7.4, 10.5, (0.6, 3.6, 1.65), (0.5, 3.5, 1.6), (-2.8, -2.4, 1.2), (-2.0, -1.2, 1.15), 22),    # the door
    (10.5, 12.0, (-1.3, 0.9, 1.6), (-1.2, 1.0, 1.6), (0.0, 2.9, 1.5), (0.0, 2.9, 1.5), 30),        # «برو عقب»
    (12.0, 14.4, (1.4, 5.0, 2.1), (1.3, 4.8, 2.0), (0.05, 2.25, 1.05), (0.05, 2.15, 1.0), 22),   # fight 1 (side)
    (14.4, 17.0, (0.6, 5.6, 1.35), (0.65, 5.4, 1.3), (0.75, 3.35, 1.1), (0.75, 3.35, 0.95), 22),  # fight 2 (side)
    (17.0, 20.2, (2.0, 0.3, 1.3), (1.8, 0.45, 1.3), (-0.4, 2.4, 1.0), (-0.5, 2.3, 0.8), 22),      # fight 3
    (20.2, 23.3, (-1.7, 0.7, 0.55), (-1.6, 0.8, 0.6), (0.0, 2.9, 1.5), (0.0, 2.9, 1.55), 24),     # I breathe
    (23.3, 25.8, (0.3, 1.3, 1.1), (0.25, 1.35, 1.05), (-0.8, 2.0, 0.45), (-0.8, 2.0, 0.5), 30),   # the leader laughs
    (25.8, 27.8, (2.6, 2.4, 1.45), (2.5, 2.6, 1.45), (0.0, 2.7, 1.25), (0.0, 3.1, 1.2), 24),      # Arian: the push
    (27.8, 30.0, (-1.4, 5.3, 2.4), (-1.4, 5.3, 2.4), (0.0, 4.9, -2.0), (0.05, 5.2, ALLEY_Z), 24),  # looking down
    (30.0, 36.3, (5.0, 7.8, ALLEY_Z + 2.5), (4.8, 7.7, ALLEY_Z + 2.6), (0.0, 3.8, 1.35), (0.0, 3.8, 1.4), 62),  # up
    (36.3, END, (0.35, 5.4, ALLEY_Z + 1.6), (0.25, 5.3, ALLEY_Z + 1.35), (0.0, 5.2, ALLEY_Z + 0.6),
     (0.0, 5.2, ALLEY_Z + 0.6), 34),                                                               # my face
]
# the last shot aims at my head where it lies
_h = Vector(head("me", 40.0))
sc.frame_set(fr(40.0))
_pv = CH["me"].rig.matrix_world @ CH["me"].rig.pose.bones["pelvis"].head
_d = (_pv - _h)
_d.z = 0
_d.normalize()
SHOTS[-1] = (36.3, END, tuple(_h + _d * 0.9 + Vector((0, 0, 1.0))), tuple(_h + _d * 0.55 + Vector((0, 0, 0.6))),
             tuple(_h), tuple(_h), 30)
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_start = 0.05
cam.data.clip_end = 400
for t0, t1, c0, c1, a0, a1, lens in SHOTS:
    f0, f1 = fr(t0), fr(t1) - 1
    for f, c, a in ((f0, c0, a0), (f1, c1, a1)):
        cam.location = c
        cam.rotation_euler = (Vector(a) - Vector(c)).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
for owner in (cam, cam.data):
    for fc in fcurves_of(owner):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
_c = Vector(SHOTS[10][2])
for f in range(fr(SHOTS[10][0]), fr(SHOTS[10][1])):
    sc.frame_set(f)
    _p = rig.matrix_world @ rig.pose.bones["spine_02"].head if "spine_02" in rig.pose.bones else rig.matrix_world @ rig.pose.bones["pelvis"].head
    cam.location = _c
    cam.rotation_euler = (_p - _c).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
# hits and events for the sound
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
json.dump({"door": 7.3, "hit1": HIT1, "hit2": HIT2, "hit3": HIT3, "fall1": HIT1 - 0.35 + 1.2,
           "fall2": HIT2 - 0.3 + 1.6, "fall3": HIT3 - 0.35 + 1.2, "push": 27.35, "cross": t_cross, "land": T_LAND,
           "eyes": 39.4}, open(os.path.join(HERE, "out", "events.json"), "w"), indent=1)

# ------------------------------------------------------------------ look
sc.frame_set(1)
sync()
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in
    bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
sc.eevee.taa_render_samples = int(os.environ.get("SAMPLES", "24"))
for attr, v in (("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 2), ("shadow_step_count", 6),
                ("use_gtao", True), ("use_bloom", True), ("bloom_intensity", 0.04)):
    if hasattr(sc.eevee, attr):
        setattr(sc.eevee, attr, v)
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = float(os.environ.get("EXPO", "1.0"))
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.film_transparent = False

args = sys.argv
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "roof.blend"))
