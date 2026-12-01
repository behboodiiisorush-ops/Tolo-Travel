"""History channel, episode 1 — «Fire: The First Spark» (English narrator only, documentary camera).
Early humans from the cast (firekeeper, hunter, elder, child), Mixamo motion (blender/mocap), EEVEE.

    ../../cast/bpy.sh scene.py --still 100,300,...   -> test/<LOOK>_XXXX.png   (LOOK=toy|comic|cinema)
    ../../cast/bpy.sh scene.py --save                -> fire.blend (render.py renders from it)
Shots (seconds):
  A  0.0- 8.0  night savanna: a small group huddles under a tree, eyes shine in the grass around them
  B  8.0-16.0  a storm: lightning strikes a dead tree, it catches fire; the group watches
  C 16.0-26.0  grey dawn: a burning branch on the ground; the woman walks to it and picks it up
  D 26.0-36.0  night: she carries the fire back to the camp; the eyes back away into the dark
  E 36.0-48.0  a rock shelter: fire in a pit, meat roasting on a stick, the group around it
  F 48.0-58.0  close-up: two stones struck together, sparks fall on dry grass, it catches
  G 58.0-70.0  night in the shelter: the elder tells a story, hand prints on the rock wall
  H 70.0-80.0  the camera rises out of the shelter: fires burning all across the dark valley
"""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "cast"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "studio"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import cast, mocap         # noqa: E402
import props as P          # noqa: E402
import toon_look as T      # noqa: E402
from captions import END   # noqa: E402

LOOK = os.environ.get("LOOK", "toy")          # toy | comic | cinema
if LOOK != "cinema":
    cast.STYLE = cast.CARTOON
FPS = 24
N = int(END * FPS)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
MOC = os.path.join(HERE, "..", "..", "mocap")
R = random.Random(7)


def fr(t):
    return int(round(t * FPS)) + 1


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def facing_to(a, b):
    d = Vector(tuple(b)[:2]) - Vector(tuple(a)[:2])
    return math.degrees(math.atan2(-d.x, d.y))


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


def constant(o, path=None):
    for fc in fcurves_of(o):
        if path is None or fc.data_path == path:
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"


def key_vis(o, pts):
    for t, v in pts:
        o.hide_render = not v
        o.hide_viewport = False
        o.keyframe_insert("hide_render", frame=max(1, fr(t)) if t > 0 else 1)
    constant(o, "hide_render")


def show(objs, spans):
    for o in objs:
        pts = [(0, False)]
        for a, b in spans:
            pts += [(a, True), (b, False)]
        key_vis(o, pts)


# ------------------------------------------------------------------ cast
CH = {}
for k in ("firekeeper", "hunter", "elder", "child"):
    ch = cast.spawn(k, quality="hero")
    T.register(ch, k, realistic=True)
    if LOOK != "cinema":
        cast.comic_eyes(ch)
    CH[k] = ch
CLIP = {}


def clip(name):
    if name not in CLIP:
        CLIP[name] = mocap.load(os.path.join(MOC, name + ".fbx"))
    return CLIP[name]


def walk_speed(who, name):
    ch = CH[who]
    rig = ch.rig
    s0 = 5000
    n = mocap.apply(ch, clip(name), start=s0, length=48, offset=(0, 0, 0), facing=0, in_place=True, loop=True)
    pts = []
    for f in range(s0, s0 + n):
        sc.frame_set(f)
        for side in ("l", "r"):
            p = (rig.matrix_world @ rig.pose.bones[f"foot_{side}"].matrix).translation
            pts.append((side, f, p.y, p.z))
    v = []
    for side in ("l", "r"):
        s = [(f, y, z) for sd, f, y, z in pts if sd == side]
        zmin = min(z for _, _, z in s)
        for (f0, y0, z0), (f1, y1, z1) in zip(s, s[1:]):
            if z0 < zmin + 0.025 and z1 < zmin + 0.025:
                v.append(abs(y1 - y0) * FPS)
    v.sort()
    return v[len(v) // 2] if v else 1.0


V = {}
for who in CH:
    for name in ("walking", "pistol_walk"):
        V[(who, name)] = walk_speed(who, name)
for _ch in CH.values():
    for fc in fcurves_of(_ch.rig):
        for kp in [kp for kp in fc.keyframe_points if kp.co.x >= 4999][::-1]:
            fc.keyframe_points.remove(kp)
mocap.LAST.clear()
print("WALK SPEEDS", {f"{a}/{b}": round(v, 2) for (a, b), v in V.items()})

CUTS = {0.0, 8.0, 16.0, 26.0, 36.0, 48.0, 58.0, 70.0}
LASTSEG = {}


def act(who, name, t0, t1, pos, facing, **kw):
    """`who` plays clip `name` from t0 to t1 at pos/facing; inside a shot it blends out of the previous pose."""
    rig = CH[who].rig
    n = fr(t1) - fr(t0)
    in_shot = t0 not in CUTS and LASTSEG.get(who) == t0
    mocap.apply(CH[who], clip(name), start=fr(t0), length=n, offset=pos, facing=facing,
                blend=8 if in_shot else 0, **kw)
    rig.location = pos
    rig.rotation_euler = (0, 0, math.radians(facing) + math.pi)
    rig.keyframe_insert("location", frame=fr(t1) - 1)
    rig.keyframe_insert("rotation_euler", index=2, frame=fr(t1) - 1)
    LASTSEG[who] = t1


def walk(who, t0, t1, p0, p1, name="walking"):
    p0, p1 = Vector(p0), Vector(p1)
    facing = facing_to(p0, p1)
    v = (p1 - p0).length / (t1 - t0)
    d = (p1 - p0).normalized()
    n = fr(t1) - fr(t0)
    in_shot = t0 not in CUTS and LASTSEG.get(who) == t0
    mocap.apply(CH[who], clip(name), start=fr(t0), length=n, speed=v / V[(who, name)], in_place=True, loop=True,
                place=lambda j: (tuple(p0 + d * v * j / FPS), facing), blend=8 if in_shot else 0)
    LASTSEG[who] = t1


def away(who, t0, t1):
    """Park someone far away (out of every shot) for a span."""
    act(who, "breathing_idle", t0, t1, (0, -400, 0), 0)


def bone(who, name, f=None):
    if f is not None:
        sc.frame_set(f)
    rig = CH[who].rig
    return (rig.matrix_world @ rig.pose.bones[name].matrix).translation.copy()


# ------------------------------------------------------------------ materials
M_ = dict(
    ground=P.mat("Dry ground", (0.3, 0.24, 0.15), 0.95), grass=P.mat("Dry grass", (0.52, 0.44, 0.22), 0.9),
    bark=P.mat("Bark", (0.24, 0.17, 0.11), 0.9), dead=P.mat("Dead wood", (0.32, 0.27, 0.22), 0.9),
    leaves=P.mat("Leaves", (0.2, 0.3, 0.14), 0.9), rock=P.mat("Rock", (0.42, 0.36, 0.3), 0.95),
    rock2=P.mat("Shelter rock", (0.46, 0.38, 0.3), 0.95), hills=P.mat("Far hills", (0.16, 0.15, 0.17), 0.95),
    stick=P.mat("Stick", (0.36, 0.24, 0.13), 0.85), meat=P.mat("Meat", (0.45, 0.16, 0.1), 0.6),
    char=P.mat("Charcoal", (0.05, 0.04, 0.035), 0.9), stone=P.mat("Flint", (0.25, 0.25, 0.27), 0.5),
    tinder=P.mat("Tinder", (0.62, 0.52, 0.28), 0.95),
)
FLAME_IN = P.emit("Flame core", (1.0, 0.78, 0.32), 9.0)
FLAME_OUT = P.emit("Flame outer", (1.0, 0.36, 0.06), 6.0)
EMBER = P.emit("Ember", (1.0, 0.3, 0.05), 5.0)
SPARK = P.emit("Spark", (1.0, 0.7, 0.3), 25.0)
EYE = P.emit("Night eyes", (0.85, 0.95, 0.45), 6.0)
BOLT = P.emit("Lightning", (0.85, 0.9, 1.0), 60.0)
OCHRE = P.mat("Ochre paint", (0.55, 0.13, 0.06), 0.9)


def mesh_from(name, verts, faces, m):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def flame_mesh(name, base, r, h, m, tilt=(0, 0, 0)):
    """Teardrop: round bottom, pulled to a soft point at the top (origin at the base)."""
    vs, fs = [], []
    rings, seg_ = 9, 14
    for i in range(rings + 1):
        u = i / rings                       # 0 bottom .. 1 tip
        z = h * u
        rr = r * (math.sin(math.pi * min(1.0, u * 2.2)) if u < 0.23 else (1 - u) ** 1.3 * 1.25)
        for k in range(seg_):
            a = 2 * math.pi * k / seg_
            vs.append((rr * math.cos(a), rr * math.sin(a), z))
    for i in range(rings):
        for k in range(seg_):
            a0, a1 = i * seg_ + k, i * seg_ + (k + 1) % seg_
            fs.append((a0, a1, a1 + seg_, a0 + seg_))
    o = mesh_from(name, vs, fs, m)
    for p_ in o.data.polygons:
        p_.use_smooth = True
    o.location = base
    o.rotation_euler = tilt
    return o


def cone(name, base, r, h, m, verts=10, tilt=(0, 0, 0)):
    vs = [(r * math.cos(2 * math.pi * i / verts), r * math.sin(2 * math.pi * i / verts), 0) for i in range(verts)]
    vs.append((0, 0, h))
    fs = [(i, (i + 1) % verts, verts) for i in range(verts)] + [tuple(range(verts))[::-1]]
    o = mesh_from(name, vs, fs, m)
    for p in o.data.polygons:
        p.use_smooth = True
    o.location = base
    o.rotation_euler = tilt
    return o


# ------------------------------------------------------------------ land
bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=420, location=(0, 0, 0))
land = bpy.context.object
land.name = "Land"
for v in land.data.vertices:          # gentle rolling ground, flat where people stand, rising far away
    x, y = v.co.x, v.co.y
    d = math.hypot(x, y)
    v.co.z = (0.35 * math.sin(x * 0.07) * math.cos(y * 0.05) + 0.25 * math.sin(x * 0.19 + y * 0.13)) * min(1, d / 25)
    v.co.z += max(0.0, d - 90) * 0.12
land.data.materials.append(M_["ground"])
for p in land.data.polygons:
    p.use_smooth = True


def ground_z(x, y):
    d = math.hypot(x, y)
    return ((0.35 * math.sin(x * 0.07) * math.cos(y * 0.05) + 0.25 * math.sin(x * 0.19 + y * 0.13)) * min(1, d / 25)
            + max(0.0, d - 90) * 0.12)


# grass tufts (instanced) around the camp, the dead tree and the path
tuft = mesh_from("Grass tuft", [], [], M_["grass"])
bm_v, bm_f = [], []
for k in range(7):
    a = 2 * math.pi * k / 7
    ca, sa = math.cos(a), math.sin(a)
    i = len(bm_v)
    lean = 0.12
    bm_v += [(-0.015 * sa, 0.015 * ca, 0), (0.015 * sa, -0.015 * ca, 0), (lean * ca, lean * sa, 0.42 + 0.1 * (k % 3))]
    bm_f.append((i, i + 1, i + 2))
tuft.data.from_pydata(bm_v, [], bm_f)
tuft.data.update()
tuft.hide_render = True
tuft.location = (0, 0, -50)
emit_area = mesh_from("Grass area", [(-30, -25, 0), (30, -25, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)],
                      M_["ground"])
emit_area.location = (2, 4, 0.02)
ps = emit_area.modifiers.new("Grass", "PARTICLE_SYSTEM").particle_system
pset = ps.settings
pset.type = "HAIR"
pset.count = 9000
pset.hair_length = 1.0
pset.render_type = "OBJECT"
pset.instance_object = tuft
pset.particle_size = 1.0
pset.size_random = 0.6
pset.use_rotations = True
pset.rotation_mode = "OB_Z"
pset.phase_factor_random = 2.0
emit_area.show_instancer_for_render = False


def tree(base, h, crown, name):
    x, y = base
    z = ground_z(x, y)
    P.cyl((x, y, z), (x + 0.3, y, z + h), 0.18, M_["bark"], name + " trunk")
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        P.cyl((x + 0.3, y, z + h * 0.8), (x + 0.3 + 1.6 * math.cos(a), y + 1.6 * math.sin(a), z + h + 0.5), 0.07,
              M_["bark"], name + " branch")
    c = P.sphere((x + 0.3, y, z + h + 0.8), crown, M_["leaves"], name + " crown", scale=(1, 1, 0.28))
    return c


tree((0.6, 1.8), 2.6, 3.2, "Camp tree")
for i, (x, y) in enumerate([(-24, 12), (22, 30), (-12, 60), (40, -10), (-45, -20), (30, 70)]):
    tree((x, y), 2.2 + (i % 3) * 0.6, 2.4 + (i % 2), f"Far tree {i}")
# the dead tree the lightning hits
DEAD = Vector((9.0, 14.0, ground_z(9, 14)))
P.cyl(tuple(DEAD), tuple(DEAD + Vector((0.2, 0, 5.5))), 0.26, M_["dead"], "Dead tree trunk")
DEAD_BR = []
for k, (a, z, l) in enumerate([(0.3, 3.2, 2.2), (2.1, 3.8, 1.8), (3.6, 4.5, 2.0), (5.0, 2.6, 1.6), (1.2, 5.0, 1.5)]):
    p0 = DEAD + Vector((0.1, 0, z))
    p1 = p0 + Vector((l * math.cos(a), l * math.sin(a), l * 0.7))
    P.cyl(tuple(p0), tuple(p1), 0.08, M_["dead"], "Dead tree branch")
    DEAD_BR.append(p1)
for i in range(40):
    a, d = R.uniform(0, 2 * math.pi), R.uniform(4, 30)
    x, y = 2 + d * math.cos(a), 6 + d * math.sin(a)
    P.sphere((x, y, ground_z(x, y)), R.uniform(0.15, 0.6), M_["rock"], "Rock", scale=(1.3, 1, 0.6))
for i in range(9):            # far hills on the horizon
    a = -0.5 + i * 0.45
    P.sphere((160 * math.sin(a) + 20, 160 * math.cos(a) + 20, 0), 45 + 10 * (i % 3), M_["hills"], "Far hill",
             scale=(1.4, 1, 0.35))

# ------------------------------------------------------------------ the rock shelter (cave): mouth faces -Y
CAVE = Vector((-30.0, 40.0, ground_z(-30, 40)))
bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=6.5, location=tuple(CAVE))
shell = bpy.context.object
shell.name = "Shelter rock"
shell.scale = (1.15, 1.0, 0.62)
import bmesh  # noqa: E402
bm = bmesh.new()
bm.from_mesh(shell.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -2.2 or v.co.z < -0.5], context="VERTS")
for v in bm.verts:            # lumpy rock
    n = 0.35 * math.sin(v.co.x * 2.1) * math.cos(v.co.y * 1.7) + 0.2 * math.sin(v.co.z * 3.3 + v.co.x)
    v.co += v.co.normalized() * n
bm.to_mesh(shell.data)
bm.free()
solid = shell.modifiers.new("Thick", "SOLIDIFY")
solid.thickness = 0.8
shell.data.materials.append(M_["rock2"])
for p in shell.data.polygons:
    p.use_smooth = True
P.cyl(tuple(CAVE + Vector((0, 0, -0.05))), tuple(CAVE + Vector((0, 0, 0.02))), 7.0, M_["ground"], "Shelter floor",
      verts=40)
PIT = CAVE + Vector((0, 0.6, 0.02))
for k in range(9):            # stones around the fire pit
    a = 2 * math.pi * k / 9
    P.sphere(tuple(PIT + Vector((0.55 * math.cos(a), 0.55 * math.sin(a), 0.05))), 0.13, M_["rock"], "Pit stone",
             scale=(1.2, 1, 0.7))
for k in range(5):
    a = 2 * math.pi * k / 5 + 0.3
    P.cyl(tuple(PIT + Vector((0.32 * math.cos(a), 0.32 * math.sin(a), 0.03))),
          tuple(PIT + Vector((-0.05 * math.cos(a), -0.05 * math.sin(a), 0.22))), 0.04, M_["char"], "Pit log")
# the painted wall: hand prints on the back of the shelter
WALL_C = CAVE + Vector((0.0, 4.3, 1.6))
for i, (dx, dz, s, rot) in enumerate([(-1.3, 0.3, 1.0, 10), (-0.8, 0.6, 0.9, -15), (-0.2, 0.2, 1.1, 5), (0.5, 0.7, 0.8, 25),
                                      (1.1, 0.25, 1.0, -5), (-0.5, -0.3, 0.7, 40), (0.8, -0.2, 0.9, -30)]):
    o = bpy.data.objects.new(f"Hand print {i}", bpy.data.meshes.new(f"Hand print {i}"))
    sc.collection.objects.link(o)
    vs, fs = [], []
    def blob(cx, cz, rx, rz, a=0.0):
        i0 = len(vs)
        n = 10
        for k in range(n):
            t = 2 * math.pi * k / n
            x, z = rx * math.cos(t), rz * math.sin(t)
            ca, sa = math.cos(a), math.sin(a)
            vs.append((cx + x * ca - z * sa, 0, cz + x * sa + z * ca))
        fs.append(tuple(range(i0, i0 + n)))
    blob(0, 0, 0.07, 0.08)                     # palm
    for f_, (fx, l, a) in enumerate([(-0.065, 0.07, 0.5), (-0.035, 0.09, 0.1), (0.0, 0.1, 0.0), (0.035, 0.09, -0.1),
                                     (0.06, 0.07, -0.2)]):
        blob(fx * 1.1 + (0.04 if f_ == 0 else 0), 0.09 + l * 0.5 + (-0.06 if f_ == 0 else 0), 0.014, l * 0.55, a)
    o.data.from_pydata(vs, [], fs)
    o.data.materials.append(OCHRE)
    o.scale = (s, s, s)
    o.location = WALL_C + Vector((dx, -0.02 * abs(dx), dz))
    o.rotation_euler = (0, math.radians(rot), math.radians(180 + dx * 8))

# ------------------------------------------------------------------ fire
FIRES = []


def fire(name, loc, size, spans, light=60.0, grow=None, parent=None):
    """A flickering fire: emissive flame cones keyed every 2 frames + a flickering point light.
    spans: [(t0, t1)] when it burns; grow: (t_start, t_full) for a fire that starts small."""
    objs = []
    root = P.empty(name, tuple(loc))
    if parent is not None:
        root.parent = parent
    flames = []
    for k in range(6):
        a = 2 * math.pi * k / 6 + R.uniform(-0.3, 0.3)
        r = 0.0 if k == 0 else 0.35
        base = (r * size * math.cos(a), r * size * math.sin(a), 0)
        fl = flame_mesh(f"{name} flame {k}", base, size * (0.3 if k == 0 else 0.2), size * (1.1 if k == 0 else 0.65),
                  FLAME_IN if k % 2 == 0 else FLAME_OUT, tilt=(R.uniform(-0.15, 0.15), R.uniform(-0.15, 0.15), 0))
        fl.parent = root
        flames.append((fl, R.uniform(0, 10), base))
        objs.append(fl)
    lamp = bpy.data.objects.new(name + " light", bpy.data.lights.new(name + " light", "POINT"))
    sc.collection.objects.link(lamp)
    lamp.parent = root
    lamp.location = (0, 0, size * 0.7)
    lamp.data.color = (1.0, 0.55, 0.22)
    lamp.data.shadow_soft_size = size * 0.4
    for t0, t1 in spans:
        for f in range(fr(t0), fr(t1) + 1, 2):
            t = (f - 1) / FPS
            g = 1.0 if grow is None else max(0.02, seg(t, *grow))
            for fl, ph, base in flames:
                s = g * (0.8 + 0.25 * math.sin(t * 11 + ph) + 0.15 * math.sin(t * 23 + ph * 2))
                fl.scale = (g * (0.9 + 0.1 * math.sin(t * 7 + ph)), g * (0.9 + 0.1 * math.cos(t * 9 + ph)), s)
                fl.keyframe_insert("scale", frame=f)
            lamp.data.energy = light * g * (0.85 + 0.15 * math.sin(t * 13) + 0.1 * math.sin(t * 29 + 1))
            lamp.data.keyframe_insert("energy", frame=f)
    show(objs, spans)
    key_vis(lamp, [(0, False)] + sum([[(a, True), (b, False)] for a, b in spans], []))
    lamp.data.energy = 0
    FIRES.append(root)
    return root


# B/C: the dead tree burns (starts in the crown where the lightning hits)
T_STRIKE = 10.6
fire("Tree fire", DEAD + Vector((0.15, 0, 4.6)), 1.3, [(T_STRIKE + 0.05, 16.0)], light=900, grow=(T_STRIKE, 14.0))
for k, p in enumerate(DEAD_BR[:3]):
    fire(f"Branch fire {k}", p + Vector((0, 0, -0.2)), 0.8, [(T_STRIKE + 0.8 + k * 0.6, 16.0)], light=150,
         grow=(T_STRIKE + 0.8 + k * 0.6, 15.0))
fire("Tree fire late", DEAD + Vector((0.15, 0, 3.6)), 0.9, [(16.0, 26.0)], light=260)
# E/G: the pit fire; F: the tinder that catches
fire("Pit fire", PIT + Vector((0, 0, 0.12)), 0.55, [(36.0, 48.0)], light=160)
fire("Pit fire big", PIT + Vector((0, 0, 0.12)), 0.75, [(58.0, 80.0)], light=260)

# ------------------------------------------------------------------ eyes in the dark (predators): pairs of glints
EYES = []


def eyes(name, p, spans, look_at, retreat=None):
    """retreat: (t0, t1, direction) - they back away into the dark and go out."""
    root = P.empty(name, tuple(p))
    objs = []
    for s in (-1, 1):
        e = P.sphere((0, 0, 0), 0.035, EYE, f"{name} {s}", scale=(1, 0.4, 0.8))
        e.parent = root
        e.location = (0.07 * s, 0, 0)
        objs.append(e)
    root.rotation_euler = (0, 0, math.radians(facing_to(p, look_at)))
    show(objs, spans)
    # blink now and then
    t0, t1 = spans[0]
    t = t0 + R.uniform(0.5, 2.5)
    while t < t1 - 0.3:
        for o in objs:
            o.scale = (1, 0.4, 0.8)
            o.keyframe_insert("scale", frame=fr(t))
            o.scale = (1, 0.4, 0.05)
            o.keyframe_insert("scale", frame=fr(t + 0.08))
            o.scale = (1, 0.4, 0.8)
            o.keyframe_insert("scale", frame=fr(t + 0.18))
        t += R.uniform(1.6, 3.5)
    if retreat:
        a, b, d = retreat
        root.keyframe_insert("location", frame=fr(a))
        root.location = Vector(p) + Vector(d)
        root.keyframe_insert("location", frame=fr(b))
        for o in objs:
            key_vis(o, [(0, False), (spans[0][0], True), (b, False)])
    EYES.append(root)
    return root


for i, (x, y) in enumerate([(-5.5, 3.0), (-4.6, 3.4), (5.2, 5.5), (6.5, -1.0), (-7.0, -2.5), (3.0, 8.0)]):
    eyes(f"Eyes A{i}", (x, y, ground_z(x, y) + 0.55 + 0.1 * (i % 2)), [(0.0, 8.0)], (0, 0, 0.8))
# D: around the camp, ahead of her path; they back away as the fire comes
for i, (x, y, dx, dy) in enumerate([(-3.0, 1.5, -4, 3), (3.2, 2.5, 4, 3), (-2.4, -2.5, -5, -1), (2.6, -3.5, 5, -2),
                                    (-4.5, 5.5, -4, 2), (4.2, 6.5, 4, 2)]):
    a = 27.5 + i * 0.9
    eyes(f"Eyes D{i}", (x, y, ground_z(x, y) + 0.55), [(26.0, 36.0)], (0, 4, 0.8), retreat=(a, a + 1.6, (dx, dy, 0)))

# ------------------------------------------------------------------ lightning
def bolt(top, bottom, name):
    pts = [Vector(top)]
    n = 14
    for i in range(1, n):
        u = i / n
        p = Vector(top).lerp(Vector(bottom), u) + Vector((R.uniform(-1.2, 1.2), R.uniform(-0.6, 0.6), 0)) * (1 - u * 0.6)
        pts.append(p)
    pts.append(Vector(bottom))
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.12
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (q.x, q.y, q.z, 1)
    o = bpy.data.objects.new(name, cu)
    sc.collection.objects.link(o)
    o.data.materials.append(BOLT)
    return o


B1 = bolt(DEAD + Vector((-6, 8, 60)), DEAD + Vector((0.15, 0, 5.3)), "Lightning bolt")
B2 = bolt(DEAD + Vector((25, 30, 60)), DEAD + Vector((30, 20, 0)), "Far lightning")
key_vis(B1, [(0, False), (T_STRIKE, True), (T_STRIKE + 0.13, False), (T_STRIKE + 0.25, True), (T_STRIKE + 0.34, False)])
key_vis(B2, [(0, False), (9.1, True), (9.2, False)])

# ------------------------------------------------------------------ props in hands
BRANCH = P.empty("Burning branch")
_st = P.cyl((0, 0, -0.55), (0, 0, 0.55), 0.035, M_["stick"], "Burning branch stick")
_st.parent = BRANCH
fire("Branch flame", (0, 0, 0.5), 0.32, [(16.0, 36.0)], light=60, parent=BRANCH)
BRANCH.rotation_mode = "QUATERNION"
STICK = P.empty("Roast stick")
_rs = P.cyl((0, 0, 0), (0, 0, 1.2), 0.015, M_["stick"], "Roast stick wood")
_rs.parent = STICK
_mt = P.sphere((0, 0, 1.05), 0.09, M_["meat"], "Roast meat", scale=(1, 1, 1.6))
_mt.parent = STICK
STICK.rotation_mode = "QUATERNION"
STONE_L = P.sphere((0, 0, 0), 0.045, M_["stone"], "Flint L", scale=(1.2, 1, 0.8))
STONE_R = P.sphere((0, 0, 0), 0.045, M_["stone"], "Flint R", scale=(1.1, 1, 0.9))
show([STONE_L, STONE_R], [(48.0, 58.0)])
show([_rs, _mt], [(36.0, 48.0)])


def hands_mid(who, f):
    sc.frame_set(f)
    rig = CH[who].rig
    mw = rig.matrix_world
    pts = []
    for side in ("l", "r"):
        hb = rig.pose.bones[f"hand_{side}"]
        pts.append(mw @ (hb.head + (hb.tail - hb.head) * 0.8))
    return pts[0], pts[1], (pts[0] + pts[1]) / 2


def fwd_of(who):
    rz = CH[who].rig.matrix_world.to_euler().z
    return Vector((-math.sin(rz - math.pi), math.cos(rz - math.pi), 0))


# ================================================================== the action
# A (0-8): the huddle under the tree at night
CAMP = Vector((0.0, 0.0, ground_z(0, 0)))
act("hunter", "nervously_look_around", 0.0, 8.0, (1.0, 0.0, CAMP.z), 200)
act("firekeeper", "kneeling_idle", 0.0, 8.0, (-0.4, 0.5, CAMP.z), 170)
act("elder", "kneeling_idle", 0.0, 8.0, (-1.2, 1.0, CAMP.z), 150, src_from=1.5)
act("child", "terrified", 0.0, 8.0, (0.3, 1.0, CAMP.z), 185, src_from=2.0)
# B (8-16): the storm; they face the dead tree
FT = facing_to(CAMP, DEAD)
act("hunter", "looking_around", 8.0, 11.6, (0.9, 0.3, CAMP.z), FT)
act("hunter", "pointing", 11.6, 16.0, (0.9, 0.3, CAMP.z), FT + 55)
act("firekeeper", "breathing_idle", 8.0, 16.0, (-0.2, 0.7, CAMP.z), FT - 8)
act("elder", "kneeling_idle", 8.0, 16.0, (-1.0, 0.2, CAMP.z), FT - 15)
act("child", "terrified", 8.0, 16.0, (0.15, -0.2, CAMP.z), FT + 10, src_from=6.0)
# C (16-26): dawn; she walks to the burning branch and picks it up
C_START, C_PICK = Vector((5.0, 7.2, 0)), Vector((7.3, 10.2, 0))
walk("firekeeper", 16.0, 20.6, (C_START.x, C_START.y, ground_z(*C_START.xy)), (C_PICK.x, C_PICK.y, ground_z(*C_PICK.xy)))
PICK_FACE = facing_to(C_START, C_PICK)
act("firekeeper", "picking_up", 20.6, 26.0, (C_PICK.x, C_PICK.y, ground_z(*C_PICK.xy)), PICK_FACE)
act("hunter", "looking_around", 16.0, 26.0, (4.2, 5.6, ground_z(4.2, 5.6)), facing_to((4.2, 5.6), C_PICK))
act("child", "terrified", 16.0, 26.0, (3.4, 5.4, ground_z(3.4, 5.4)), facing_to((3.4, 5.4), C_PICK), src_from=9.0)
act("elder", "breathing_idle", 16.0, 26.0, (2.6, 4.6, ground_z(2.6, 4.6)), facing_to((2.6, 4.6), C_PICK))
# D (26-36): she carries the fire back to the camp; the others behind her
D0, D1 = Vector((0.4, 9.0, 0)), Vector((0.2, 0.6, 0))
walk("firekeeper", 26.0, 36.0, (D0.x, D0.y, ground_z(*D0.xy)), (D1.x, D1.y, ground_z(*D1.xy)), name="pistol_walk")
walk("hunter", 26.0, 36.0, (D0.x + 1.1, D0.y + 1.6, 0), (D1.x + 1.0, D1.y + 1.7, 0))
walk("child", 26.0, 36.0, (D0.x - 0.8, D0.y + 1.4, 0), (D1.x - 0.7, D1.y + 1.3, 0))
walk("elder", 26.0, 36.0, (D0.x + 0.2, D0.y + 3.0, 0), (D1.x + 0.1, D1.y + 3.0, 0))
# E (36-48): in the shelter around the pit fire; the hunter roasts meat on a stick
def around(a, r=1.3):
    return (PIT.x + r * math.sin(math.radians(a)), PIT.y - r * math.cos(math.radians(a)), CAVE.z)


def face_pit(p):
    return facing_to(p, PIT)


for who, a, clipn, sf in (("hunter", -35, "reloading", 0.0), ("elder", 70, "kneeling_idle", 0.0),
                          ("child", 25, "kneeling_idle", 1.8), ("firekeeper", 165, "kneeling_idle", 0.9)):
    p = around(a, 1.0 if who == "hunter" else 1.3)
    if clipn == "reloading":
        for k, t in enumerate((36.0, 39.7, 43.4)):
            act(who, clipn, t, min(48.0, t + 3.7), p, face_pit(p))
        act(who, clipn, 47.1, 48.0, p, face_pit(p))
    else:
        act(who, clipn, 36.0, 40.0, p, face_pit(p), src_from=sf)
        act(who, clipn, 40.0, 44.0, p, face_pit(p), src_from=sf * 0.5)
        act(who, clipn, 44.0, 48.0, p, face_pit(p), src_from=sf)
# F (48-58): she kneels and strikes two stones over a little nest of dry grass
F_POS = Vector((PIT.x + 2.4, PIT.y - 0.6, CAVE.z))
F_FACE = 90.0       # facing -X
act("firekeeper", "opening_a_filing_cabinet", 48.0, 58.0, tuple(F_POS), F_FACE, src_from=2.2)
for _t in (48.5, 50, 52, 54, 56, 57.8):
    print("F HANDS", _t, tuple(round(v, 2) for v in hands_mid("firekeeper", fr(_t))[2]))
for who in ("hunter", "elder", "child"):
    away(who, 48.0, 58.0)
# G (58-70): night in the shelter: the elder tells a story on a rock, the others listen
SEAT = around(-10, 1.6)
P.sphere((SEAT[0], SEAT[1], SEAT[2] + 0.2), 0.38, M_["rock"], "Story rock", scale=(1.2, 1.0, 0.55))
for t in (58.0, 64.0):
    act("elder", "sitting_talking", t, t + 6.0, (SEAT[0], SEAT[1], SEAT[2] + 0.06), face_pit(SEAT),
        src_from=4.0 + (t - 58.0) * 1.5)
for who, a, sf in (("child", 40, 0.6), ("firekeeper", 70, 1.4), ("hunter", 135, 2.4)):
    p = around(a, 1.35)
    for t in (58.0, 62.0, 66.0):
        act(who, "kneeling_idle", t, t + 4.0, p, face_pit(p), src_from=sf)
# H (70-80): everyone stays by the fire
for who, a in (("elder", -10), ("child", 40), ("firekeeper", 70), ("hunter", 135)):
    p = around(a, 1.35)
    act(who, "kneeling_idle", 70.0, 74.0, p, face_pit(p))
    act(who, "kneeling_idle", 74.0, 80.0, p, face_pit(p), src_from=1.0)

# ------------------------------------------------------------------ hands really hold things
# C: the branch lies where her hands reach lowest, and from that frame it follows the middle of her hands
low_f, low_z = None, 1e9
for f in range(fr(20.6), fr(26.0)):
    l, r, m = hands_mid("firekeeper", f)
    if m.z < low_z:
        low_z, low_f = m.z, f
_, _, GRAB = hands_mid("firekeeper", low_f)
REST = Vector((GRAB.x, GRAB.y, ground_z(GRAB.x, GRAB.y) + 0.05))
rest_q = Vector((1, 0.3, 0.12)).normalized().to_track_quat("Z", "Y")
BRANCH.location, BRANCH.rotation_quaternion = REST, rest_q
for f in (fr(16.0), low_f):
    BRANCH.keyframe_insert("location", frame=f)
    BRANCH.keyframe_insert("rotation_quaternion", frame=f)
print("GRAB at", (low_f - 1) / FPS, "s, hands", tuple(round(v, 2) for v in GRAB))
for f in range(low_f + 1, fr(26.0) + 1):
    l, r, m = hands_mid("firekeeper", f)
    up = Vector((0, 0, 1)) * seg((f - low_f) / FPS, 0.0, 1.2) + Vector((1, 0.3, 0.12)).normalized() * (
        1 - seg((f - low_f) / FPS, 0.0, 1.2)) + fwd_of("firekeeper") * 0.35
    BRANCH.location = m + up.normalized() * 0.15
    BRANCH.rotation_quaternion = up.normalized().to_track_quat("Z", "Y")
    BRANCH.keyframe_insert("location", frame=f)
    BRANCH.keyframe_insert("rotation_quaternion", frame=f)
# D: she carries it upright in front of her, both hands on it
for f in range(fr(26.0), fr(36.0) + 1):
    l, r, m = hands_mid("firekeeper", f)
    up = (Vector((0, 0, 1)) + fwd_of("firekeeper") * 0.25).normalized()
    BRANCH.location = m + up * 0.2
    BRANCH.rotation_quaternion = up.to_track_quat("Z", "Y")
    BRANCH.keyframe_insert("location", frame=f)
    BRANCH.keyframe_insert("rotation_quaternion", frame=f)
show([_st], [(16.0, 36.0)])
# E: the roast stick from the hunter's hands over the fire
for f in range(fr(36.0), fr(48.0) + 1):
    l, r, m = hands_mid("hunter", f)
    d = (PIT + Vector((0, 0, 0.55)) - m).normalized()
    STICK.location = m - d * 0.15
    STICK.rotation_quaternion = d.to_track_quat("Z", "Y")
    STICK.keyframe_insert("location", frame=f)
    STICK.keyframe_insert("rotation_quaternion", frame=f)
# F: one flint in each hand; a spark burst every time the hands meet; the tinder below catches at 54 s
TINDER = F_POS + fwd_of("firekeeper") * 0.0
sc.frame_set(fr(48.0))
_fw = fwd_of("firekeeper")
_lo = min((hands_mid("firekeeper", f)[2] for f in range(fr(49.0), fr(53.0), 3)), key=lambda v: v.z)
TINDER = Vector((_lo.x, _lo.y, CAVE.z + 0.03)) + _fw * 0.08
P.sphere(tuple(TINDER), 0.09, M_["tinder"], "Tinder nest", scale=(1.3, 1.3, 0.5))
dists = []
for f in range(fr(48.0), fr(58.0) + 1):
    l, r, m = hands_mid("firekeeper", f)
    for s, h in ((STONE_L, l), (STONE_R, r)):
        s.location = h + (m - h).normalized() * 0.02
        s.keyframe_insert("location", frame=f)
    dists.append((f, (l - r).length, m.copy()))
hits = [f for (f, d, m), (_, d0, _), (_, d1, _) in zip(dists[1:-1], dists[:-2], dists[2:]) if d < d0 and d <= d1 and d < 0.25]
print("STRIKES", [(h - 1) / FPS for h in hits])
spark_n = 0
for h in hits[:12]:
    m = [m for f, d, m in dists if f == h][0]
    for k in range(7):
        sp = P.sphere((0, 0, 0), 0.006, SPARK, f"Spark {spark_n}")
        spark_n += 1
        v = Vector((R.uniform(-0.6, 0.6), R.uniform(-0.6, 0.6), R.uniform(0.2, 1.2)))
        life = R.uniform(0.3, 0.6)
        for j in range(0, int(life * FPS) + 1):
            tt = j / FPS
            p = m + v * tt + Vector((0, 0, -4.9 * tt * tt))
            p.z = max(p.z, TINDER.z)
            sp.location = p
            sp.keyframe_insert("location", frame=h + j)
        show([sp], [((h - 1) / FPS, (h - 1) / FPS + life)])
fire("Tinder fire", TINDER + Vector((0, 0, 0.04)), 0.22, [(54.0, 58.0)], light=40, grow=(54.0, 57.0))
show([o for o in bpy.data.objects if o.name.startswith("Tinder nest")], [(48.0, 58.0)])

# ------------------------------------------------------------------ the valley fires (H)
VALLEY = []
for i in range(70):
    x, y = R.uniform(-140, 110), R.uniform(-160, 25)
    if math.hypot(x - CAVE.x, y - CAVE.y) < 15:
        continue
    t_on = 71.0 + 6.5 * (math.hypot(x - CAVE.x, y - CAVE.y) / 190) + R.uniform(-0.4, 0.4)
    o = P.sphere((x, y, ground_z(x, y) + 0.4), 0.6, EMBER, f"Valley fire {i}")
    VALLEY.append(o)
    key_vis(o, [(0, False), (t_on, True), (80.5, False)])
    if i % 6 == 0:
        L = bpy.data.objects.new(f"Valley light {i}", bpy.data.lights.new(f"Valley light {i}", "POINT"))
        sc.collection.objects.link(L)
        L.location = (x, y, ground_z(x, y) + 2)
        L.data.energy = 3000
        L.data.color = (1.0, 0.5, 0.2)
        L.data.shadow_soft_size = 2
        key_vis(L, [(0, False), (t_on, True), (80.5, False)])

# ------------------------------------------------------------------ sky, moon, sun
w = bpy.data.worlds.new("Sky")
sc.world = w
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
ramp = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(sep.outputs["Z"], ramp.inputs[0])
ramp.color_ramp.elements[0].position = 0.5
ramp.color_ramp.elements[1].position = 0.75
noise = nt.nodes.new("ShaderNodeTexVoronoi")
noise.inputs["Scale"].default_value = 420
nt.links.new(tc.outputs["Generated"], noise.inputs["Vector"])
star = nt.nodes.new("ShaderNodeMapRange")
star.inputs["From Min"].default_value = 0.02
star.inputs["From Max"].default_value = 0.0
nt.links.new(noise.outputs["Distance"], star.inputs["Value"])
starm = nt.nodes.new("ShaderNodeMath")
starm.operation = "MULTIPLY"
nt.links.new(star.outputs["Result"], starm.inputs[0])
nt.links.new(sep.outputs["Z"], starm.inputs[1])
starv = nt.nodes.new("ShaderNodeMath")
starv.operation = "MULTIPLY"
nt.links.new(starm.outputs[0], starv.inputs[0])
add = nt.nodes.new("ShaderNodeMix")
add.data_type = "RGBA"
add.blend_type = "ADD"
add.inputs["Factor"].default_value = 1.0
nt.links.new(ramp.outputs["Color"], add.inputs["A"])
nt.links.new(starv.outputs[0], add.inputs["B"])
bg = nt.nodes.new("ShaderNodeBackground")
nt.links.new(add.outputs["Result"], bg.inputs["Color"])
nt.links.new(bg.outputs[0], nt.nodes.new("ShaderNodeOutputWorld").inputs[0])
moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
sc.collection.objects.link(moon)
moon.rotation_euler = (math.radians(58), 0, math.radians(200))
moon.data.angle = math.radians(2)
flash = bpy.data.objects.new("Lightning flash", bpy.data.lights.new("Lightning flash", "SUN"))
sc.collection.objects.link(flash)
flash.rotation_euler = (math.radians(40), 0, math.radians(160))
flash.data.color = (0.8, 0.85, 1.0)

# (t, horizon, zenith, star strength, bg strength, moon energy, moon colour)
NIGHT = ((0.06, 0.07, 0.12), (0.008, 0.011, 0.028), 2.0, 1.0, 0.9, (0.55, 0.65, 1.0))
STORM = ((0.05, 0.052, 0.07), (0.015, 0.015, 0.022), 0.0, 1.0, 0.35, (0.6, 0.65, 0.8))
DAWN = ((0.38, 0.3, 0.28), (0.08, 0.1, 0.16), 0.0, 1.0, 1.2, (1.0, 0.72, 0.5))
SKY = [(0.0, NIGHT), (8.0, STORM), (16.0, DAWN), (26.0, NIGHT), (36.0, NIGHT), (48.0, NIGHT), (58.0, NIGHT),
       (70.0, NIGHT)]
for t, (hz, zn, stars, bgs, me, mc) in SKY:
    f = max(1, fr(t))
    ramp.color_ramp.elements[0].color = hz + (1,)
    ramp.color_ramp.elements[1].color = zn + (1,)
    starv.inputs[1].default_value = stars
    bg.inputs["Strength"].default_value = bgs
    moon.data.energy = me
    moon.data.color = mc
    for e in ramp.color_ramp.elements:
        e.keyframe_insert("color", frame=f)
    starv.inputs[1].keyframe_insert("default_value", frame=f)
    moon.data.keyframe_insert("energy", frame=f)
    moon.data.keyframe_insert("color", frame=f)
for o in (w.node_tree, moon.data):
    constant(o)
flash.data.energy = 0
flash.data.keyframe_insert("energy", frame=1)
for a, b, e in ((9.1, 9.2, 4.0), (T_STRIKE, T_STRIKE + 0.13, 12.0), (T_STRIKE + 0.25, T_STRIKE + 0.34, 8.0)):
    for t, v in ((a - 0.01, 0), (a, e), (b, e * 0.5), (b + 0.01, 0)):
        flash.data.energy = v
        flash.data.keyframe_insert("energy", frame=max(1, fr(t)))
constant(flash.data)

# ------------------------------------------------------------------ the documentary camera
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.sensor_width = 36
cam.data.clip_start = 0.05
cam.data.clip_end = 900
cam.rotation_mode = "QUATERNION"
cam.data.dof.use_dof = LOOK == "cinema"
cam.data.dof.aperture_fstop = 2.4


def head(who):
    return lambda: bone(who, "head") + Vector((0, 0, 0.05))


def hands(who):
    return lambda: hands_mid(who, sc.frame_current)[2]


def ev(v):
    return v() if callable(v) else Vector(v)


# per shot: keys (t, eye, look-at, lens); between keys the camera eases; look-at may follow someone
SHOTS = [
    [(0.0, (3.2, -13.0, 1.7), (0.0, 1.0, 1.0), 30), (8.0, (1.6, -6.8, 1.3), (0.0, 0.8, 0.8), 32)],
    [(8.0, (-1.9, -4.6, 1.3), DEAD + Vector((0, 0, 3.0)), 26), (16.0, (-1.5, -3.8, 1.15), DEAD + Vector((0, 0, 3.6)), 28)],
    [(16.0, (10.8, 5.2, 1.5), head("firekeeper"), 35), (20.6, (10.2, 7.6, 1.2), head("firekeeper"), 40),
     (26.0, (9.4, 8.6, 0.9), hands("firekeeper"), 45)],
    [(26.0, (0.5, 5.2, 1.6), head("firekeeper"), 30), (36.0, (0.0, -3.6, 1.6), head("firekeeper"), 30)],
    [(36.0, PIT + Vector((-3.2, -2.6, 1.3)), PIT + Vector((0, 0, 0.5)), 28),
     (48.0, PIT + Vector((1.5, -3.6, 1.0)), PIT + Vector((0, 0, 0.5)), 30)],
    [(48.0, TINDER + Vector((-0.9, -1.4, 0.7)), hands("firekeeper"), 40),
     (53.5, TINDER + Vector((-0.8, -1.1, 0.45)), TINDER + Vector((0, 0, 0.12)), 45),
     (58.0, TINDER + Vector((-0.7, -0.9, 0.3)), TINDER + Vector((0, 0, 0.1)), 50)],
    [(58.0, PIT + Vector((1.3, 2.7, 1.35)), head("elder"), 40), (64.0, PIT + Vector((0.7, 2.4, 1.45)), head("elder"), 34),
     (70.0, PIT + Vector((-1.0, 0.6, 1.5)), WALL_C, 26)],
    [(70.0, PIT + Vector((0, -2.0, 1.6)), PIT + Vector((0, 0, 0.5)), 24),
     (73.0, CAVE + Vector((0, -6.0, 6.0)), CAVE + Vector((0, -30, 0)), 22),
     (80.0, CAVE + Vector((0, -12.0, 32.0)), CAVE + Vector((10, -110, 0)), 20)],
]
for keys in SHOTS:
    t0, t1 = keys[0][0], keys[-1][0]
    last = fr(t1) - 1 if t1 < END else fr(t1)
    for f in range(fr(t0), last + 1):
        t = (f - 1) / FPS
        sc.frame_set(f)
        for (a, ea, la, lena), (b, eb, lb, lenb) in zip(keys, keys[1:]):
            if a <= t <= b:
                u = seg(t, a, b)
                eye = ev(ea).lerp(ev(eb), u)
                look = ev(la).lerp(ev(lb), u)
                lens = lena + (lenb - lena) * u
                break
        cam.location = eye
        cam.rotation_quaternion = (look - eye).to_track_quat("-Z", "Y")
        cam.data.lens = lens
        cam.data.dof.focus_distance = (look - eye).length
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
        cam.data.keyframe_insert("dof.focus_distance", frame=f)
        for o in FIRES:       # flames face nothing in particular; nothing to do per frame
            pass

# ------------------------------------------------------------------ look
sc.frame_set(1)
_spp = int(os.environ.get("SAMPLES", "12"))
if LOOK == "comic":
    T.SAT = 0.6
    T.toonify(sc, samples=_spp)
elif LOOK == "toy":
    import stylized_look as STY
    STY.stylize(sc, samples=_spp)
else:
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = max(_spp, 32)
    sc.eevee.use_shadows = True
    sc.eevee.use_fast_gi = True
    sc.eevee.fast_gi_method = "GLOBAL_ILLUMINATION"
    sc.eevee.fast_gi_distance = 2.0
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.4
if LOOK == "comic":
    inked = [o for o in bpy.data.objects if o.type == "MESH" and not any(
        k in o.name.lower() for k in ("high-poly", "lash", "brow", "teeth", "tongue", "flame", "spark", "eyes", "land",
                                      "grass", "ember", "valley", "hand print", "lightning", "hill", "tinder"))]
    T.ink(inked, 0.006)
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.film_transparent = False

args = sys.argv
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"{LOOK}_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "fire.blend"))
