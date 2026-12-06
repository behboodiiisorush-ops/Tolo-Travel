"""«واگن آخر ۶ — علامت» — dawn, inside our car.  A helicopter with no markings paces the train; Rahim makes us lie
down; its searchlight crosses the windows one by one and stops on grandma's shawl; it lands on the track ahead and
Mom's voice comes out of its loudspeaker.  Comic look (cel + ink) on the cast, bodies from Mixamo through
cast/motion.py (Timeline + foot_lock + check).  POV = «من».

    ../cast/bpy.sh scene.py --check            -> report/motion.txt (must be CLEAN)
    ../cast/bpy.sh scene.py --still 40,300     -> test/s_XXXX.png
    ../cast/bpy.sh scene.py --save             -> wagon6.blend (render.py renders from it)
    ../cast/bpy.sh scene.py --preview a b step -> preview/p_XXXX.png (half size)

Car: x -1.45..1.45, y 0..14 (forward = +Y), floor z 0; the driver's cab y 14..16.  facing: 0 = +Y, 90 = -X.
"""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.append(os.path.join(HERE, "..", "studio"))
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.append(os.path.join(HERE, "..", "shelter3"))          # look.py (after ours)
import cast, anim          # noqa: E402
import motion as MO        # noqa: E402
import props as P          # noqa: E402
import toon_look as T      # noqa: E402
import look as LK          # noqa: E402
from captions import END, TIMES, CAPTIONS, speaking  # noqa: E402

cast.STYLE = LK.STYLE
LK.SKIN.update({"rahim": (0.72, 0.46, 0.33)})
LK.IRIS.update({"rahim": (0.14, 0.09, 0.05)})
args = sys.argv
FPS = 24
N = int(END * FPS) + 1
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
FA, FB = 1, N
T0, T1 = 0.0, END


def fr(t):
    return int(round(t * FPS)) + 1


def TS(f):
    return (f - 1) / FPS


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def seg(t, a, b):
    return ease((t - a) / (b - a))


def tk(k):
    return TIMES[k][0]


def te(k):
    return TIMES[k][1]


def face_to(p, q):
    return math.degrees(math.atan2(-(q[0] - p[0]), q[1] - p[1]))


def fcurves_of(owner):
    ad = owner.animation_data
    if not ad or not ad.action:
        return []
    act_ = ad.action
    if hasattr(act_, "fcurves") and len(act_.fcurves):
        return list(act_.fcurves)
    out = []
    for layer in getattr(act_, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                out += list(cb.fcurves)
    return out


# key beats (seconds) from the voices
B = dict(stand_down=te("rahim2") - 0.6, rahim_in=tk("rahim1") - 1.0, beam_a=tk("n2") - 0.6, beam_stop=tk("n3") + 0.3,
         beam_go=te("n3") + 0.9, brake_a=te("n3") - 2.0, stop=tk("rahim3") + 0.4, land=tk("mom1") - 0.3,
         lena_up=tk("lena4") - 0.2, grab=tk("me2") - 0.1)

# ------------------------------------------------------------------ set: our car (static), the world outside moves
M_ = dict(
    wall=P.mat("Car wall", (0.62, 0.66, 0.58), 0.8), trim=P.mat("Car trim", (0.36, 0.42, 0.36), 0.7),
    floor=P.mat("Car floor", (0.3, 0.26, 0.22), 0.9), ceil=P.mat("Car ceiling", (0.78, 0.78, 0.72), 0.9),
    seat=P.mat("Seat", (0.42, 0.18, 0.14), 0.9), seatback=P.mat("Seat back", (0.36, 0.15, 0.12), 0.9),
    metal=P.mat("Metal", (0.55, 0.56, 0.58), 0.4, metal=0.7), door=P.mat("Car door", (0.5, 0.55, 0.48), 0.7),
    dark=P.mat("Dark", (0.05, 0.05, 0.06), 0.9), panel=P.mat("Cab panel", (0.18, 0.2, 0.2), 0.6),
    ground=P.mat("Ground", (0.62, 0.5, 0.3), 1.0), grass=P.mat("Grass", (0.45, 0.42, 0.22), 1.0),
    rail=P.mat("Rail", (0.4, 0.38, 0.36), 0.4, metal=0.8), sleeper=P.mat("Sleeper", (0.3, 0.22, 0.15), 0.9),
    pole=P.mat("Pole", (0.32, 0.25, 0.18), 0.9), tree=P.mat("Tree", (0.22, 0.32, 0.18), 1.0),
    trunk=P.mat("Trunk", (0.3, 0.22, 0.15), 1.0), hill=P.mat("Hill", (0.55, 0.42, 0.36), 1.0),
    heli=P.mat("Heli body", (0.2, 0.22, 0.22), 0.5), heli_d=P.mat("Heli dark", (0.06, 0.07, 0.07), 0.5),
    heli_glass=P.mat("Heli glass", (0.12, 0.16, 0.2), 0.1), dust=P.mat("Dust", (0.75, 0.66, 0.5), 1.0),
    shawl=P.mat("Grandma shawl", (0.85, 0.12, 0.15), 0.9), dot=P.mat("Shawl dot", (0.98, 0.85, 0.3), 0.9),
    dot2=P.mat("Shawl dot white", (0.96, 0.94, 0.9), 0.9),
)
STATIC = []
SETMATS = {m.name for m in M_.values()}      # plain (lit) materials: the set


def box(loc, size, m, name="Set", static=True):
    o = P.box(loc, size, M_[m] if isinstance(m, str) else m, name)
    o.data.transform(Matrix.Translation(-Vector(loc)))
    o.location = loc
    if static:
        STATIC.append(o)
    return o


W2, H2 = 1.45, 2.35          # half width, ceiling height
WIN_Z = (0.85, 1.95)
BAY = 1.6
WIN_Y = [0.8 + BAY * i for i in range(9)]          # window centres 0.8 .. 13.6
WIN_W = 1.0
box((0, 7.0, -0.06), (2 * W2, 14.0, 0.12), "floor", "Floor")
box((0, 7.0, H2 + 0.05), (2 * W2, 14.0, 0.1), "ceil", "Ceiling")
for s in (-1, 1):
    x = s * (W2 + 0.04)
    box((x, 7.0, WIN_Z[0] / 2), (0.08, 14.0, WIN_Z[0]), "wall", "Side low")
    box((x, 7.0, (WIN_Z[1] + H2) / 2), (0.08, 14.0, H2 - WIN_Z[1]), "wall", "Side high")
    edges = [0.0] + [v for y in WIN_Y for v in (y - WIN_W / 2, y + WIN_W / 2)] + [14.0]
    for a, b in zip(edges[0::2], edges[1::2]):
        if b - a > 0.01:
            box((x, (a + b) / 2, (WIN_Z[0] + WIN_Z[1]) / 2), (0.08, b - a, WIN_Z[1] - WIN_Z[0]), "wall", "Pillar")
    box((s * (W2 - 0.02), 7.0, WIN_Z[0] - 0.03), (0.08, 14.0, 0.06), "trim", "Sill")
    box((s * (W2 - 0.03), 7.0, 2.05), (0.18, 14.0, 0.04), "metal", "Luggage rack")
box((0, -0.04, H2 / 2), (2 * W2 + 0.16, 0.08, H2), "wall", "Rear wall")
# front wall with the door to the cab (hole x -0.45..0.45, z 0..2.0)
box((-(W2 + 0.45) / 2 - 0.0, 14.04, H2 / 2), (W2 - 0.45 + 0.08, 0.08, H2), "wall", "Front wall")
box(((W2 + 0.45) / 2, 14.04, H2 / 2), (W2 - 0.45 + 0.08, 0.08, H2), "wall", "Front wall")
box((0, 14.04, (2.0 + H2) / 2), (0.9, 0.08, H2 - 2.0), "wall", "Front wall")
# seats: per bay two benches facing each other on both sides (aisle |x| < 0.42)
for i, yc in enumerate(WIN_Y):
    for s in (-1, 1):
        xc = s * (W2 + 0.42) / 2
        for dy, fa in ((-0.52, 1), (0.52, -1)):
            y = yc + dy
            if not (0.3 < y < 13.7):
                continue
            box((xc, y, 0.22), (W2 - 0.42, 0.48, 0.44), "seat", "Seat")
            box((xc, y - fa * 0.27, 0.72), (W2 - 0.42, 0.1, 0.62), "seatback", "Seat back")
    box((-W2 + 0.2, yc, 0.72), (0.28, 0.5, 0.04), "trim", "Table")
# the cab: walls, floor, ceiling, dashboard, windshield hole (x -1..1, z 1.0..1.9) at y 16
box((0, 15.0, -0.06), (2 * W2, 2.0, 0.12), "floor", "Cab floor")
box((0, 15.0, H2 + 0.05), (2 * W2, 2.0, 0.1), "ceil", "Cab ceiling")
for s in (-1, 1):
    box((s * (W2 + 0.04), 15.0, H2 / 2), (0.08, 2.0, H2), "panel", "Cab side")
box((0, 16.04, 0.5), (2 * W2, 0.08, 1.0), "panel", "Cab front")
box((0, 16.04, (1.9 + H2) / 2), (2 * W2, 0.08, H2 - 1.9), "panel", "Cab front")
for s in (-1, 1):
    box((s * (W2 + 1.0) / 2, 16.04, 1.45), (W2 - 1.0, 0.08, 0.9), "panel", "Cab front")
box((0, 15.65, 0.85), (2.0, 0.55, 0.1), "panel", "Dashboard")
box((0.2, 15.2, 0.25), (0.5, 0.5, 0.5), "dark", "Driver seat")
# the door leaf (hinge at x=-0.45, y 14.0; opens into our car, towards -Y)
hinge = P.empty("Cab door hinge", (-0.45, 13.98, 0))
leaf = box((0.0, 13.98, 1.0), (0.88, 0.05, 1.98), "door", "Cab door", static=False)
knob = P.sphere((0.33, 13.93, 1.0), 0.035, M_["metal"], "Cab door knob")
for o in (leaf, knob):
    o.parent = hinge
    o.matrix_parent_inverse = hinge.matrix_world.inverted()
for t, a in ((0.0, 0), (B["rahim_in"], 0), (B["rahim_in"] + 0.9, 100), (END, 100)):
    hinge.rotation_euler = (0, 0, math.radians(-a))
    hinge.keyframe_insert("rotation_euler", index=2, frame=fr(t))

# grandma's shawl, left on the window seat where Lena stood (red, yellow / white dots), crumpled
SHAWL = Vector((0.16, 7.85, 0.02))        # fell into the aisle when Lena dived down
sh = P.sphere(tuple(SHAWL), 1.0, M_["shawl"], "Shawl cloth")
sh.scale = (0.24, 0.18, 0.03)
STATIC.append(sh)
rr = random.Random(6)
for j in range(14):
    a, r_ = rr.uniform(0, 6.28), rr.uniform(0.03, 0.17)
    d = P.sphere((SHAWL.x + r_ * math.cos(a), SHAWL.y + 0.7 * r_ * math.sin(a), SHAWL.z + 0.028), 0.013,
                 M_["dot" if j % 2 else "dot2"], "Shawl dot")
    d.scale = (1, 1, 0.4)
    STATIC.append(d)
for j, (dx, dy, sx_, sy_) in enumerate(((0.12, -0.1, 0.16, 0.1), (-0.1, 0.08, 0.12, 0.14))):   # folds
    fo = P.sphere((SHAWL.x + dx, SHAWL.y + dy, SHAWL.z + 0.03), 1.0, M_["shawl"], "Shawl fold")
    fo.scale = (sx_, sy_, 0.035)
    STATIC.append(fo)

for o in [x for x in STATIC if x.name.startswith("Shawl")]:      # it slips off the seat when we all get down
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=1)
    o.hide_render = False
    o.keyframe_insert("hide_render", frame=fr(B["stand_down"] + 0.5))
    for fc in fcurves_of(o):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"

# ------------------------------------------------------------------ the world outside moves past (towards -Y)
GROUND_Z = -1.15


def speed(t):
    """train speed (m/s): steady, then the brakes from B['brake_a'] to a stop at B['stop']"""
    v0 = 15.0
    if t < B["brake_a"]:
        return v0
    return v0 * (1 - seg(t, B["brake_a"], B["stop"]))


DIST = [0.0]
for f in range(1, N + 1):
    DIST.append(DIST[-1] + speed(TS(f)) / FPS)
TOTAL = DIST[-1]
world = P.empty("World mover")
for f in range(1, N + 1):
    world.location = (0, -DIST[f - 1], 0)
    world.keyframe_insert("location", index=1, frame=f)
MOVING_SET = []


def wbox(loc, size, m, name):
    o = P.box(loc, size, M_[m], name)
    MOVING_SET.append(o)
    return o


L0, L1 = -80.0, TOTAL + 260.0
P.box((0, (L0 + L1) / 2, GROUND_Z - 0.05), (500, L1 - L0, 0.1), M_["ground"], "Ground")
STATIC.append(bpy.data.objects["Ground"])
for x in (-0.72, 0.72):                                  # rails (along the whole run) + sleepers
    wbox((x, (L0 + L1) / 2, GROUND_Z + 0.18), (0.07, L1 - L0, 0.12), "rail", "Rail")
y = L0
while y < L1:
    wbox((0, y, GROUND_Z + 0.06), (2.4, 0.22, 0.12), "sleeper", "Sleeper")
    y += 1.4
wbox((0, (L0 + L1) / 2, GROUND_Z + 0.01), (3.4, L1 - L0, 0.04), "sleeper", "Ballast")
rr = random.Random(11)
y = L0
while y < L1:                                            # telegraph poles on the left
    wbox((-5.5, y, GROUND_Z + 3.5), (0.16, 0.16, 7.0), "pole", "Pole")
    wbox((-5.5, y, GROUND_Z + 6.6), (1.2, 0.1, 0.1), "pole", "Pole arm")
    y += 32.0
for k in range(70):                                      # trees and bushes on both sides
    s_ = -1 if k % 3 else 1
    x = s_ * rr.uniform(9, 60)
    y = rr.uniform(L0, L1)
    h = rr.uniform(3, 8)
    wbox((x, y, GROUND_Z + h * 0.25), (0.35, 0.35, h * 0.5), "trunk", "Trunk")
    o = P.sphere((x, y, GROUND_Z + h * 0.7), h * 0.32, M_["tree"], "Tree")
    o.scale = (1, 1, 1.2)
    MOVING_SET.append(o)
for k in range(9):                                       # far hills (static: too far for parallax)
    o = P.sphere((rr.choice((-1, 1)) * rr.uniform(160, 260), rr.uniform(-100, 500), GROUND_Z - 20), rr.uniform(40, 90),
                 M_["hill"], "Hill")
    o.scale = (1.6, 1.6, 0.55)
    STATIC.append(o)
for o in MOVING_SET:
    o.parent = world
    o.matrix_parent_inverse = world.matrix_world.inverted()

# ------------------------------------------------------------------ the helicopter: no markings, dark grey
heli = P.empty("Heli")
parts_ = []


def hpart(o):
    o.parent = heli
    parts_.append(o)
    return o


body_ = hpart(P.sphere((0, 0, 0), 1.0, M_["heli"], "Heli body"))
body_.scale = (1.15, 2.1, 1.1)
glass_ = hpart(P.sphere((0, 1.25, 0.15), 0.8, M_["heli_glass"], "Heli glass"))
glass_.scale = (1.0, 0.9, 0.75)
boom = hpart(P.cyl((0, -1.6, 0.25), (0, -6.2, 0.55), 0.22, M_["heli"], "Heli boom", verts=12))
fin = hpart(P.box((0, -6.1, 1.0), (0.1, 0.8, 1.2), M_["heli"], "Heli fin"))
for s in (-1, 1):
    hpart(P.cyl((s * 0.85, -1.2, -1.35), (s * 0.85, 1.6, -1.35), 0.06, M_["heli_d"], "Heli skid", verts=8))
    hpart(P.cyl((s * 0.85, 0.8, -1.35), (s * 0.6, 0.6, -0.8), 0.04, M_["heli_d"], "Heli strut", verts=6))
    hpart(P.cyl((s * 0.85, -0.8, -1.35), (s * 0.6, -0.8, -0.8), 0.04, M_["heli_d"], "Heli strut", verts=6))
mast = hpart(P.cyl((0, 0, 1.0), (0, 0, 1.45), 0.12, M_["heli_d"], "Heli mast", verts=10))
rotor = P.empty("Heli rotor", (0, 0, 1.5))
rotor.parent = heli
for k in range(4):
    bl = P.box((0, 0, 0), (0.22, 9.5, 0.04), M_["heli_d"], "Heli blade")
    bl.parent = rotor
    bl.rotation_euler = (0, 0, k * math.pi / 4)        # 4 blades, half crossed: reads as a blurred disc on twos
    parts_.append(bl)
trot = P.empty("Heli tail rotor", (0.18, -6.1, 1.0))
trot.parent = heli
tb = P.box((0, 0, 0), (0.03, 1.5, 0.1), M_["heli_d"], "Heli tail blade")
tb.parent = trot
parts_.append(tb)
for f in range(1, N + 1, 2):
    rotor.rotation_euler = (0, 0, f * 1.37)
    rotor.keyframe_insert("rotation_euler", index=2, frame=f)
    trot.rotation_euler = (f * 2.1, 0, 0)
    trot.keyframe_insert("rotation_euler", index=0, frame=f)
# searchlight under the nose
bpy.ops.object.light_add(type="SPOT", location=(0, 0, 0))
beam = bpy.context.object
beam.name = "Searchlight"
beam.data.color = (0.85, 0.92, 1.0)
beam.data.spot_size, beam.data.spot_blend, beam.data.shadow_soft_size = math.radians(16), 0.25, 0.0
beam.data.energy = 0
beam_tgt = P.empty("Searchlight target")
tr_ = beam.constraints.new("TRACK_TO")
tr_.target, tr_.track_axis, tr_.up_axis = beam_tgt, "TRACK_NEGATIVE_Z", "UP_Y"
# path in the car's frame: (t, heli position, heading deg, beam target, beam energy)
LAND = Vector((0.0, 58.0, 3.2))             # hovering low over the track, about to set down
HP = [
    (0.0, (-22.0, 7.6, 4.4), 0, (-1.5, 7.0, 1.3), 0),
    (tk("lena1"), (-19.0, 8.4, 4.2), 0, (-1.5, 8.0, 1.3), 0),
    (B["stand_down"], (-14.0, 12.5, 4.8), 0, (-1.5, 11.0, 1.3), 0),
    (B["beam_a"], (-9.0, 13.5, 6.8), 10, (0.0, 12.4, 0.2), 0),
    (B["beam_a"] + 0.5, (-9.0, 13.0, 6.8), 10, (0.0, 12.0, 0.1), 9000),
    (B["beam_stop"] - 0.6, (-9.0, 8.2, 6.8), 0, SHAWL + Vector((0.05, 0.0, 0.0)), 9000),
    (B["beam_go"], (-9.0, 8.0, 6.8), 0, SHAWL + Vector((0.05, 0.0, 0.0)), 9000),
    (B["beam_go"] + 1.6, (-6.0, 22.0, 7.0), -20, (-1.2, 18.0, 0.5), 9000),
    (B["stop"] - 0.6, (-2.0, 52.0, 6.0), -170, (0.0, 30.0, -1.0), 9000),
    (B["land"], tuple(LAND), 180, (0.0, 20.0, 0.6), 30000),
    (END, tuple(LAND), 180, (0.0, 16.0, 1.3), 30000),
]
for (ta, pa, ha, ga, ea), (tb_, pb, hb, gb, eb) in zip(HP, HP[1:]):
    for f in range(fr(ta), fr(tb_) + (1 if tb_ >= END else 0)):
        u = ease((TS(f) - ta) / max(1e-6, tb_ - ta))
        p = Vector(pa).lerp(Vector(pb), u)
        bob = Vector((0.15 * math.sin(TS(f) * 1.3), 0.1 * math.sin(TS(f) * 0.9), 0.12 * math.sin(TS(f) * 1.7)))
        if TS(f) > B["land"]:
            bob = Vector((0, 0, 0))
        heli.location = p + bob
        hd = ha + ((hb - ha + 180) % 360 - 180) * u
        heli.rotation_euler = (math.radians(-4 if TS(f) < B["land"] else 0), math.radians(3 * math.sin(TS(f))),
                               math.radians(hd))
        heli.keyframe_insert("location", frame=f)
        heli.keyframe_insert("rotation_euler", frame=f)
        beam_tgt.location = Vector(ga).lerp(Vector(gb), u)
        beam_tgt.keyframe_insert("location", frame=f)
        beam.location = heli.location + Vector((0, 0, -1.75))
        beam.keyframe_insert("location", frame=f)
        beam.data.energy = (ea + (eb - ea) * u) * 3.0
        beam.data.keyframe_insert("energy", frame=f)
# dust where it lands
rr = random.Random(3)
DUSTS = []
for j in range(10):
    a = rr.uniform(0, 6.28)
    d = P.sphere((LAND.x + 3.5 * math.cos(a), LAND.y + 3.5 * math.sin(a), GROUND_Z + 0.6), 1.0, M_["dust"], "Dust")
    DUSTS.append(d)
    for t_, s_ in ((0.0, 0.0), (B["stop"] - 0.6, 0.0), (B["land"] - 0.4, 1.3 + 0.3 * (j % 3)),
                   (B["land"] + 2.5, 1.6 + 0.3 * (j % 3)), (END, 0.9)):
        d.scale = (s_,) * 3
        d.keyframe_insert("scale", frame=fr(t_))

# ------------------------------------------------------------------ light: dawn
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sc.collection.objects.link(sun)
sun.data.energy, sun.data.color = 2.6, (1.0, 0.72, 0.5)
sun.data.angle = math.radians(1.0)
sun.rotation_euler = (math.radians(74), 0, math.radians(-128))      # low, from ahead-left: bars of light inside
fill = P.area_light((0, 7.0, 2.2), (0, 7.0, 0), 20, 13.0, (0.75, 0.8, 1.0), name="Car fill")
fill.data.shape, fill.data.size, fill.data.size_y = "RECTANGLE", 2.4, 13.0
fill.data.use_shadow = False
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.78, 0.55, 0.42, 1)
bg.inputs["Strength"].default_value = 0.25

# ------------------------------------------------------------------ cast
KEYS = ["me", "lena", "rahim"]
CH = {}
for k in KEYS:
    ch = cast.spawn(k)
    T.register(ch, k, realistic=True)
    LK.before(ch, k)
    CH[k] = ch
    print("CAST", k, flush=True)


def meshes_hidden(flag):
    for c_ in CH.values():
        for o_ in c_.objects:
            if o_.type == "MESH":
                o_.hide_viewport = flag


meshes_hidden(True)
CLIPS = MO.load(["breathing_idle", "walking", "start_walking", "terrified", "pushing", "pushing_2",
                 "opening_a_filing_cabinet", "hands_forward_gesture", "opening_door_inwards", "nervously_look_around",
                 "shaking_head_no"])


class Path:
    def __init__(self, pts):
        self.pts = pts

    def at(self, t):
        p = self.pts
        if t <= p[0][0]:
            return Vector(p[0][1]), p[0][2]
        for (t0, a, fa), (t1, b, fb) in zip(p, p[1:]):
            if t0 <= t <= t1:
                u = (t - t0) / max(1e-6, t1 - t0)
                d = (fb - fa + 180) % 360 - 180
                return Vector(a).lerp(Vector(b), u), fa + d * u
        return Vector(p[-1][1]), p[-1][2]

    def place(self, f0):
        return lambda j: (tuple(self.at(TS(f0 + j))[0]), self.at(TS(f0 + j))[1])


def still(x, y, facing):
    return Path([(0, (x, y, 0), facing), (END, (x, y, 0), facing)])


TL = {k: MO.Timeline(CH[k], FPS) for k in CH}
FACING = {}
MOVING = {k: [] for k in CH}
WALK_V = 1.73


def act(who, clip, t0, t1, path, blend=14, **kw):
    """one clip from t0 to t1 (seconds) along a path (one piece; gestures are slowed to fit)."""
    t0, t1 = max(t0, T0), min(t1, T1)
    if t1 - t0 < 0.05:
        return
    prev = FACING.get(who)
    FACING.setdefault(who, [])
    FACING[who].append((t0, t1, path))
    c = CLIPS[clip]
    src0 = kw.pop("src_from", 0.0)
    if kw.pop("nolock", False) or (kw.get("in_place") and kw.get("loop")):
        MOVING[who].append((t0, t1))
    f0, f1 = fr(t0), min(FB, fr(t1))
    kw["place"] = path.place(f0)
    bl = blend if TL[who].segs else 0
    TL[who].add(c, f0, f1 - f0 + 1, blend=bl, match=0.5 if bl else 0, src_from=src0, **kw)


def facing_at(who, t):
    sp = FACING.get(who, [])
    for a, b, p in sp:
        if a <= t <= b:
            return p.at(t)[1]
    best = min(sp, key=lambda s: min(abs(t - s[0]), abs(t - s[1])))
    return best[2].at(t)[1]


def idle(who, path, t0, t1, src=0.0, blend=14):
    act(who, "breathing_idle", t0, t1, path, src_from=src, loop=True, blend=blend)


def walk(who, path, t0, t1, blend=12):
    pts = [p for p in path.pts if t0 <= p[0] <= t1]
    d = sum((Vector(q[1]) - Vector(p[1])).length for p, q in zip(pts, pts[1:]))
    sp = max(0.45, min(1.25, d / max(0.1, t1 - t0) / WALK_V))
    act(who, "walking", t0, t1, path, in_place=True, loop=True, speed=sp, blend=blend)


def gest(who, clip, t0, t1, path, speed=0.8, blend=20, **kw):
    """plays once over its span (slowed to fit)"""
    c = CLIPS[clip]
    fit = (c.seconds - kw.get("src_from", 0.0) - 0.3) / max(0.4, t1 - t0)
    if clip in ("nervously_look_around", "opening_door_inwards", "pushing", "opening_a_filing_cabinet",
                "terrified", "pushing_2", "start_walking"):
        kw.setdefault("nolock", True)
    act(who, clip, t0, t1, path, speed=max(0.35, min(speed, fit)), blend=blend, **kw)


# ---- me: standing in the aisle by the left windows, then down on the floor, then half up to catch Lena
ME = still(-0.32, 7.05, 75)
ME_LOW = still(-0.1, 6.3, 0)
idle("me", ME, 0.0, B["stand_down"])
gest("me", "opening_a_filing_cabinet", B["stand_down"], B["stand_down"] + 2.2, ME_LOW, speed=0.9, src_from=0.2)
act("me", "opening_a_filing_cabinet", B["stand_down"] + 2.2, B["lena_up"], ME_LOW, speed=0.14, src_from=2.4,
    blend=20, nolock=True)             # held low, searching the floor very slowly: we lie low
gest("me", "pushing", B["lena_up"], B["lena_up"] + 1.3, ME_LOW, speed=1.0, src_from=2.0, blend=16)
MEW = Path([(B["lena_up"] + 1.3, (-0.1, 6.3, 0), 0), (B["grab"], (-0.12, 8.45, 0), 0), (END, (-0.12, 8.45, 0), 0)])
walk("me", MEW, B["lena_up"] + 1.3, B["grab"])
idle("me", MEW, B["grab"], END, blend=16)
# ---- Lena: at the window (seat bay 7.35), waving; down; reaching for the shawl; up and running; caught
LW = still(-0.55, 8.7, 90)
idle("lena", LW, 0.0, tk("lena1") - 0.3)
gest("lena", "hands_forward_gesture", tk("lena1") - 0.3, te("lena1") + 0.6, LW, speed=0.9)
idle("lena", still(-0.55, 8.7, 160), te("lena1") + 0.6, B["stand_down"] - 0.2, src=1.2, blend=20)
LD = still(-0.33, 8.6, 170)
gest("lena", "terrified", B["stand_down"] - 0.2, tk("lena3") - 0.4, LD, speed=0.7, src_from=4.0)
gest("lena", "pushing_2", tk("lena3") - 0.4, te("me1") + 0.4, still(-0.3, 8.45, 175), speed=0.5, blend=20)
gest("lena", "terrified", te("me1") + 0.4, B["lena_up"], LD, speed=0.6, src_from=6.0, blend=24)
gest("lena", "pushing", B["lena_up"], B["lena_up"] + 1.4, still(-0.2, 8.6, 0), speed=1.0, src_from=2.0, blend=16)
LR = Path([(B["lena_up"] + 1.4, (-0.2, 8.6, 0), 0), (B["grab"] + 0.2, (-0.1, 9.25, 0), 0),
           (END, (-0.1, 9.25, 0), 0)])
walk("lena", LR, B["lena_up"] + 1.4, B["grab"] + 0.2)
idle("lena", Path([(B["grab"] + 0.2, (-0.1, 9.25, 0), 0), (B["grab"] + 1.2, (-0.1, 9.25, 0), 175),
                   (END, (-0.1, 9.25, 0), 175)]), B["grab"] + 0.2, END, blend=18)
# ---- Rahim: through the cab door, down the aisle, "get down!", crouches; peeks forward; listens
RD = Path([(0, (0.05, 14.55, 0), 180), (END, (0.05, 14.55, 0), 180)])
idle("rahim", RD, 0.0, B["rahim_in"] - 0.4)
gest("rahim", "opening_door_inwards", B["rahim_in"] - 0.4, B["rahim_in"] + 1.4, RD, speed=0.9, src_from=0.6)
RW = Path([(B["rahim_in"] + 1.4, (0.05, 13.6, 0), 180), (tk("rahim1") + 2.2, (0.0, 10.7, 0), 180),
           (END, (0.0, 10.7, 0), 180)])
walk("rahim", RW, B["rahim_in"] + 1.4, tk("rahim1") + 2.2)
RS = still(0.0, 10.7, 185)
gest("rahim", "hands_forward_gesture", tk("rahim1") + 2.2, te("lena2") + 0.2, RS, speed=0.8)
gest("rahim", "shaking_head_no", te("lena2") + 0.2, B["stand_down"] - 1.2, RS, speed=0.8)
RB = Path([(B["stand_down"] - 1.2, (0.0, 10.7, 0), 185), (B["stand_down"], (0.72, 11.15, 0), 200),
           (END, (0.72, 11.15, 0), 200)])
walk("rahim", RB, B["stand_down"] - 1.2, B["stand_down"])
RL = still(0.72, 11.15, 200)
gest("rahim", "opening_a_filing_cabinet", B["stand_down"], B["stand_down"] + 2.4, RL, speed=0.9, src_from=0.2)
act("rahim", "opening_a_filing_cabinet", B["stand_down"] + 2.4, tk("rahim3") - 0.2, RL, speed=0.22, src_from=2.6,
    blend=20, nolock=True)
gest("rahim", "nervously_look_around", tk("rahim3") - 0.2, END, still(0.75, 11.2, -25), speed=0.55, blend=24)

for k, tl in TL.items():
    tl.build()
print("TIMELINES BUILT", flush=True)

# ------------------------------------------------------------------ foot lock windows (standing spans minus cross-fades)
WIN = {}
for k in CH:
    spans, t = [], T0
    for a, b in sorted(MOVING[k]):
        if a - 0.7 - t > 0.95:
            spans.append((t + (0.0 if t == T0 else 0.75), a - 0.7))
        t = max(t, b)
    if T1 - t > 0.6:
        spans.append((t + (0.0 if t == T0 else 0.75), T1))
    w_ = []
    for a, b in spans:
        fa, fb = max(FA, fr(a)), min(FB, fr(b))
        cuts2 = sorted((x - 14, y + 14) for x, y in TL[k].transitions if x - 14 < fb and y + 14 > fa)
        f0 = fa
        for x, y in cuts2:
            if x - f0 >= 24:
                w_.append((f0, x))
            f0 = max(f0, y)
        if fb - f0 >= 24:
            w_.append((f0, fb))
    WIN[k] = w_
LOCKS = {}
for k, spans in WIN.items():
    for fa, fb in spans:
        MO.foot_lock(CH[k], fa, fb, free=[], ease=14)
        rg = CH[k].rig
        LOCKS.setdefault(k, []).append(dict(fa=fa, fb=fb, ra=0 if fa <= FA else 16, rb=0 if fb >= FB else 16,
                                            tg={}, pole={}, angle={}))
        for s_ in "lr":
            ikc = rg.pose.bones[f"calf_{s_}"].constraints[-1]
            LOCKS[k][-1]["tg"][s_], LOCKS[k][-1]["pole"][s_] = ikc.target, ikc.pole_target
            LOCKS[k][-1]["angle"][s_] = ikc.pole_angle
            rg.pose.bones[f"calf_{s_}"].constraints.remove(ikc)
            rg.pose.bones[f"foot_{s_}"].constraints.remove(rg.pose.bones[f"foot_{s_}"].constraints[-1])
print("FOOT LOCKS", {k: len(v) for k, v in LOCKS.items()}, flush=True)


def lock_weight(wn, f):
    if not (wn["fa"] <= f <= wn["fb"]):
        return 0.0
    u = 1.0
    if wn["ra"]:
        u = min(u, (f - wn["fa"]) / wn["ra"])
    if wn["rb"]:
        u = min(u, (wn["fb"] - f) / wn["rb"])
    return MO.smooth(u)


REC = {(k, s_): {"loc": [], "rot": [], "pole": []} for k in LOCKS for s_ in "lr"}
for f in range(FA, FB + 1):
    sc.frame_set(f)
    for k, wins in LOCKS.items():
        wn = next((wn for wn in wins if wn["fa"] <= f <= wn["fb"]), None)
        if wn is None:
            continue
        for s_ in "lr":
            mw = wn["tg"][s_].matrix_world
            REC[(k, s_)]["loc"].append((f, mw.translation.copy()))
            REC[(k, s_)]["rot"].append((f, mw.to_quaternion()))
            REC[(k, s_)]["pole"].append((f, wn["pole"][s_].matrix_world.translation.copy()))
for k, wins in LOCKS.items():
    rg = CH[k].rig
    for s_ in "lr":
        R_ = REC[(k, s_)]
        e_ = P.empty(f"{rg.name}_lock_foot_{s_}")
        e_.rotation_mode = "QUATERNION"
        pe_ = P.empty(f"{rg.name}_lock_knee_{s_}")
        for ob, chans in ((e_, (("location", 3, R_["loc"]), ("rotation_quaternion", 4, R_["rot"]))),
                          (pe_, (("location", 3, R_["pole"]),))):
            ob.animation_data_create()
            act_ = bpy.data.actions.new(ob.name + "Action")
            ob.animation_data.action = act_
            for path_, nc, pts in chans:
                for c in range(nc):
                    MO._fc(ob, act_, path_, c, [(f, v[c]) for f, v in pts])
        ik = rg.pose.bones[f"calf_{s_}"].constraints.new("IK")
        ik.target, ik.chain_count, ik.use_tail, ik.use_rotation = e_, 2, True, False
        ik.pole_target, ik.pole_angle = pe_, wins[0]["angle"][s_]
        cr = rg.pose.bones[f"foot_{s_}"].constraints.new("COPY_ROTATION")
        cr.target = e_
        keys = sorted({f for wn in wins for f in (wn["fa"] - 1, wn["fa"], wn["fa"] + wn["ra"], wn["fb"] - wn["rb"],
                                                 wn["fb"], wn["fb"] + 1) if FA <= f <= FB} |
                      {f for wn in wins for f in range(wn["fa"], wn["fa"] + wn["ra"])} |
                      {f for wn in wins for f in range(wn["fb"] - wn["rb"], wn["fb"] + 1)})
        for c_ in (ik, cr):
            for f in keys:
                c_.influence = max(lock_weight(wn, f) for wn in wins)
                c_.keyframe_insert("influence", frame=f)
print("LOCKS MERGED", flush=True)

# ------------------------------------------------------------------ heads (not mine): look at the speaker / the danger
HEAD = {}
for f in range(FA, FB + 1):
    sc.frame_set(f)
    HEAD[f] = {}
    for k, c_ in CH.items():
        HEAD[f][k] = (c_.rig.matrix_world @ c_.rig.pose.bones["head"].head).copy()
        HEAD[f][k + "_hand_r"] = (c_.rig.matrix_world @ c_.rig.pose.bones["hand_r"].tail).copy()
        HEAD[f][k + "_hand_l"] = (c_.rig.matrix_world @ c_.rig.pose.bones["hand_l"].tail).copy()
        HEAD[f][k + "_chest"] = (c_.rig.matrix_world @ c_.rig.pose.bones["spine_03"].head).copy()
    HEAD[f]["heli"] = heli.matrix_world.translation.copy()


def H(who, t):
    return HEAD[max(FA, min(FB, fr(t)))][who]


def lena_target(t):
    if t < B["stand_down"]:
        return H("heli", t) if t < tk("rahim1") else H("rahim", t)
    if t < tk("lena3") - 0.6:
        return Vector((-1.4, 9.6, 1.4))
    if t < B["lena_up"]:
        return SHAWL if t < te("n3") + 0.6 else H("me", t)          # (the shawl is behind her: she turns)
    if t < B["grab"] + 0.3:
        return Vector((0.0, 15.5, 1.3))
    return H("me", t)


def rahim_target(t):
    if t < tk("rahim1") + 2.0:
        return Vector((0.0, 6.0, 1.2))
    if t < B["stand_down"] + 1.0:
        return H("lena", t)
    if t < tk("rahim3") - 0.8:
        return Vector((-1.4, 10.8, 1.6))
    if t < te("mom1"):
        return Vector((0.0, 30.0, 1.0))
    return H("lena", t)


LOOKE = {}
for k, fn in (("lena", lena_target), ("rahim", rahim_target)):
    e_ = P.empty(f"Look {k}")
    LOOKE[k] = e_
    for bn, inf in (("head", 0.5), ("neck_01", 0.2)):
        c_ = CH[k].rig.pose.bones[bn].constraints.new("DAMPED_TRACK")
        c_.target, c_.track_axis, c_.influence = e_, "TRACK_Z", inf
    prev = None
    for f in range(FA, FB + 1):
        t = TS(f)
        tgt = fn(t)
        hp = H(k, t)
        fwd_ = facing_at(k, t)
        d_ = Vector((tgt.x - hp.x, tgt.y - hp.y))
        if d_.length > 1e-3:
            ang = math.atan2(-d_.x, d_.y) - math.radians(fwd_)
            ang = (ang + math.pi) % (2 * math.pi) - math.pi
            lim = math.radians(38)                     # a neck, not an owl
            ang = max(-lim, min(lim, ang)) + math.radians(fwd_)
            L_ = max(2.0, d_.length)
            dz = max(-0.3, min(0.35, (tgt.z - hp.z) * L_ / max(0.5, d_.length)))
            tgt = Vector((hp.x - math.sin(ang) * L_, hp.y + math.cos(ang) * L_, hp.z + dz))
        tgt = tgt if prev is None else prev.lerp(tgt, 0.08)
        prev = tgt.copy()
        e_.location = tgt
        e_.keyframe_insert("location", frame=f)
print("LOOKS", flush=True)

# ------------------------------------------------------------------ my hands: catch Lena's arm (IK on top of the capture)
def arm_ik(who, side, keys, target_fn, pole_off, name):
    rig = CH[who].rig
    tg = P.empty(f"{name} target")
    pl = P.empty(f"{name} pole")
    for f in range(FA, FB + 1):
        t = TS(f)
        tg.location = target_fn(t)
        tg.keyframe_insert("location", frame=f)
        pl.location = H(who, t) + Vector(pole_off)
        pl.keyframe_insert("location", frame=f)
    ik = rig.pose.bones[f"lowerarm_{side}"].constraints.new("IK")
    ik.target, ik.chain_count, ik.use_tail, ik.pole_target = tg, 2, True, pl
    ik.pole_angle = math.radians(-90 if side == "r" else 90)
    for t_, w_ in keys:
        ik.influence = w_
        ik.keyframe_insert("influence", frame=max(FA, min(FB, fr(t_))))
    return ik


arm_ik("me", "r", [(0, 0), (B["grab"] - 0.35, 0), (B["grab"] + 0.15, 1), (END, 1)],
       lambda t: H("lena_hand_l", t).lerp(H("lena_chest", t), 0.1),
       (0.5, -0.3, -0.6), "My right hand")

# ------------------------------------------------------------------ faces, my head off the lens
MOOD = {"lena": lambda t: dict(worry=0.2 if t < tk("rahim1") else (0.4 if t > tk("lena4") - 0.3 and t < B["grab"]
                                                                    else 1.0),
                               smile=0.7 if tk("lena1") - 0.2 < t < te("lena1") + 0.3 or tk("lena4") - 0.2 < t < B["grab"]
                               else 0.0),
        "rahim": lambda t: dict(worry=0.9), "me": lambda t: dict(worry=0.8)}
for k, c_ in CH.items():
    sk = c_.body.data.shape_keys
    for f in range(FA, FB + 1):
        t = TS(f)
        st = dict(t=t, seed=c_.seed, talking=speaking(k, t) or (k == "me" and speaking("me", t)), zombie=0.0)
        st.update(MOOD[k](t))
        for kk, v in anim.face(st).items():
            if kk in c_.keys:
                c_._put(sk, f'key_blocks["{kk}"].value', 0, f, max(0.0, min(1.0, v)))
    c_.flush()
ls = CH["me"].rig.pose.bones["head"].constraints.new("LIMIT_SCALE")
ls.use_max_x = ls.use_max_y = ls.use_max_z = True
ls.max_x = ls.max_y = ls.max_z = 0.001
ls.owner_space = "LOCAL"
for o in CH["me"].objects:                    # hair, brows, lashes, eyes: off the lens (they hang in front of it)
    if o.type == "MESH" and o is not CH["me"].body and not any(c in o.name.lower() for c in ("suit", "jacket", "shirt",
                                                                                           "pants", "jeans", "shoe",
                                                                                           "sweat", "trouser")):
        o.visible_camera = False

# ------------------------------------------------------------------ camera: my eyes
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_start = 0.12
cam.data.sensor_width = 36


def target(t):
    if t < tk("lena1") - 0.4:
        return H("heli", t) + Vector((0, 0, -0.6))                                  # the helicopter outside
    if t < tk("rahim1") - 0.1:
        return H("lena", t) + Vector((0, 0, -0.05))
    if t < te("rahim1") + 0.2:
        return H("rahim", t)
    if t < tk("rahim2") - 0.2:
        return H("lena", t)
    if t < B["stand_down"] + 0.4:
        return H("rahim", t)
    if t < tk("n2") + 0.4:
        return H("lena", t)
    if t < tk("lena3") - 0.3:                                                      # the light crosses the windows
        u = seg(t, tk("n2") + 0.4, tk("lena3") - 0.3)
        return Vector((-0.1, 13.0 - 3.0 * u, 1.35 - 0.6 * u))
    if t < te("n3") + 0.5:
        return SHAWL.lerp(H("lena", t), 0.25 if t < te("me1") else 0.0)
    if t < tk("rahim3") + 0.3:
        return H("lena", t)
    if t < tk("mom1") + 0.4:
        return H("rahim", t)
    if t < tk("lena4"):
        return Vector((0.0, 30.0, 0.2))                                            # through the cab: it lands
    if t < te("me2") + 0.6:
        return H("lena", t)
    return Vector((0.0, 40.0, 0.0)) if t < te("n4") - 1.6 else H("lena", t)


LENS = lambda t: (22 + 14 * seg(t, tk("mom1") - 0.4, tk("mom1") + 1.2) - 14 * seg(t, tk("lena4") - 0.2, tk("lena4") + 0.4)  # noqa: E731
                  + 18 * seg(t, te("me2") + 0.7, te("n4") - 1.6) - 18 * seg(t, te("n4") - 1.6, te("n4") - 1.0))
yaw = pitch = None
prev_h = None
for f in range(FA, FB + 1):
    t = TS(f)
    hh = H("me", t)
    hh = hh if prev_h is None else prev_h.lerp(hh, 0.4)
    prev_h = hh.copy()
    g = target(t) - hh
    ty, tp = math.atan2(-g.x, g.y), math.atan2(g.z, Vector((g.x, g.y)).length)
    if yaw is None:
        yaw, pitch = ty, tp
    k = 0.13
    yaw += ((ty - yaw + math.pi) % (2 * math.pi) - math.pi) * k
    pitch += (tp - pitch) * k
    fwd = Vector((-math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
    shake = Vector((0.004 * math.sin(t * 23), 0.0, 0.006 * math.sin(t * 31))) * (speed(t) / 15.0)   # the rails
    cam.location = hh + Vector((0, 0, 0.05)) + Vector((fwd.x, fwd.y, 0)).normalized() * 0.08 + shake
    cam.rotation_euler = (math.pi / 2 + pitch, 0.0, yaw)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.lens = LENS(t)
    cam.data.keyframe_insert("lens", frame=f)

# ------------------------------------------------------------------ look (cel + ink), render settings
meshes_hidden(False)
sc.frame_set(1)
# the comic cel shader ignores lamps in this Blender: only the people get it; the car, the land and the helicopter
# keep plain materials so the sun bars, the searchlight and the shadows show (ink outlines on everything)
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = int(os.environ.get("SAMPLES", "8"))
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
for m in bpy.data.materials:
    if m.name.startswith("Ink") or m.name in SETMATS or not m.use_nodes:
        continue
    n_ = m.name.lower()
    imgs = [x.image.name.lower() for x in m.node_tree.nodes if x.type == "TEX_IMAGE" and x.image]
    eyes = (("eye" in n_ and "brow" not in n_ and "lash" not in n_) or "teeth" in n_
            or any(i.endswith("_eye.png") or "eye.png" in i and "brow" not in i and "lash" not in i for i in imgs))
    T.cel(m, shine=0.06 if ("eye" in n_ or "pupil" in n_) and "brow" not in n_ and "lash" not in n_ else 0.0,
          flat=T._flat_for(m), keep_tex=eyes and T._flat_for(m) is None)
LK.after()
for attr, v in (("use_raytracing", False), ("shadow_ray_count", 1), ("shadow_step_count", 2)):
    if hasattr(sc.eevee, attr):
        setattr(sc.eevee, attr, v)
sc.render.dither_intensity = 0.0
inked = [o for o in bpy.data.objects if o.type == "MESH" and not any(
    k in o.name.lower() for k in ("high-poly", "lash", "brow", "teeth", "tongue", "dot", "dust", "ground", "ballast",
                                  "sleeper", "hill", "blade", "floor", "ceiling", "rail"))]
T.ink(inked, 0.004)
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.film_transparent = False
sc.frame_step = 2

# ------------------------------------------------------------------ outputs
if "--check" in args:
    meshes_hidden(True)
    rep = []
    for k, spans in WIN.items():
        r_ = []
        for fa, fb in spans:
            r_ += MO.check(CH[k], fa, fb)
        rep.append(f"== {k}: {len(r_)} findings")
        if r_:
            rep.append(f"   windows {spans}  transitions {TL[k].transitions}")
        rep += [str(x) for x in r_[:30]]
    os.makedirs(os.path.join(HERE, "report"), exist_ok=True)
    open(os.path.join(HERE, "report", "motion.txt"), "w").write("\n".join(rep) + "\n")
    print("\n".join(rep[:80]))
    meshes_hidden(False)
if os.environ.get("DEBUGCAM"):
    x_, y_, z_, ax, ay, az = [float(v) for v in os.environ["DEBUGCAM"].split(",")]
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    cam.location = (x_, y_, z_)
    cam.rotation_euler = (Vector((ax, ay, az)) - Vector((x_, y_, z_))).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 16
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "wagon6.blend"))
if "--preview" in args:
    i = args.index("--preview")
    a, b, st_ = int(args[i + 1]), int(args[i + 2]), int(args[i + 3])
    sc.render.resolution_percentage = 50
    os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
    for f in range(a, b + 1, st_):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "preview", f"p_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
