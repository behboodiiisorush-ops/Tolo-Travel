"""«پرواز ۴۱۷» · 38.0–70.0 s · the jungle (POV = Mohammad walking; his body is not seen).

    ../cast/bpy.sh flight417/jungle.py still 1009,1105,1225,1310,1465,1560
Beats
  j1 38.0–43.0  into the jungle behind Sara (path along +Y)
  j2 43.0–48.0  skulls on stakes, tied with airplane seat belts: «اینا… کمربند هواپیماست.»
  j3 48.0–54.0  an old wreck grown over with plants — the same number on it: 417. «۴۱۷؟… این پرواز ماست.»
  j4 54.0–58.0  a pale thing drops head-first from the canopy, grabs Sara and pulls her up into the leaves
  j5 58.0–64.0  silence; from the dark between the trees, in Sara's voice: «محمد… کمکم کن…»
  j6 64.0–70.0  he turns: Mr Kazemi right behind him: «اون سارا نیست.» — black at 68.5
"""
import bpy, bmesh, os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import f417 as F
from mathutils import Vector

sc = F.reset()
F0, F1 = F.T(38.0), F.T(70.0) - 1
sc.frame_start, sc.frame_end = F0, F1
bg = F.world_hdri("forest_grove", strength=1.3, rot=0)

import cast, mocap, perform as A

rnd = random.Random(4170)
# ---------------------------------------------------------------- materials
M_SOIL = F.noise_bump(F.mat("Soil", (0.2, 0.15, 0.1), rough=0.95), scale=20, strength=0.5)
M_LEAVES = F.noise_bump(F.mat("Leaf_litter", (0.28, 0.22, 0.12), rough=0.9), scale=45, strength=0.4)
M_WOOD = F.noise_bump(F.mat("Stake_wood", (0.3, 0.22, 0.14), rough=0.85), scale=30, strength=0.5)
M_BONE = F.grime(F.noise_bump(F.mat("Bone", (0.78, 0.72, 0.6), rough=0.7), scale=25, strength=0.25), (0.25, 0.2, 0.12), scale=6, amount=0.7)
M_HOLE = F.mat("Socket", (0.01, 0.008, 0.006), rough=1.0)
M_BELT = F.grime(F.mat("Old_belt", (0.12, 0.13, 0.15), rough=0.75), (0.15, 0.12, 0.08), scale=8, amount=0.5)
M_BUCKLE = F.grime(F.mat("Old_buckle", (0.6, 0.6, 0.62), rough=0.4, metal=1.0), (0.2, 0.12, 0.06), scale=10, amount=0.7)
M_HULL = F.grime(F.grime(F.mat("Old_hull", (0.74, 0.75, 0.74), rough=0.6, metal=0.2), (0.12, 0.16, 0.06), scale=1.2, amount=1.0),
                 (0.05, 0.04, 0.03), scale=3.0, amount=0.6)
M_VINE = F.mat("Vine", (0.12, 0.22, 0.06), rough=0.8)
M_BRANCH = F.noise_bump(F.mat("Branch", (0.22, 0.17, 0.12), rough=0.9), scale=12, strength=0.6)
M_417 = F.image_mat("Num417", os.path.join(F.HERE, "tex", "num417.png"), alpha=True)
M_DARK = F.mat("Dark_gap", (0.0, 0.0, 0.0), rough=1.0)

# ---------------------------------------------------------------- ground, jungle
F.plane((0, 15, 0), (120, 120), M_SOIL, name="Ground")
F.plane((0, 15, 0.005), (2.2, 60), M_LEAVES, name="Path")
TREES = ["island_tree_01", "island_tree_02", "island_tree_03"]          # (pachira sprawls 15 m sideways: not here)
UNDER = ["fern_02", "shrub_02", "shrub_04", "calathea_orbifolia_01", "anthurium_botany_01"]
def clear(x, y):          # keep the view from the path to the old wreck open
    return 0.0 < x < 5.5 and 13.0 < y < 20.4


for i in range(90):
    side = rnd.choice((-1, 1))
    x = side * rnd.uniform(3.6, 22.0); y = rnd.uniform(-6.0, 40.0)
    if clear(x, y):
        continue
    F.place(rnd.choice(TREES), (x, y, 0.0), rot_z=rnd.uniform(0, 360), scale=rnd.uniform(2.4, 3.4))
for i in range(170):
    side = rnd.choice((-1, 1))
    x = side * rnd.uniform(1.7, 12.0); y = rnd.uniform(-4.0, 34.0)
    if clear(x, y):
        continue
    F.place(rnd.choice(UNDER), (x, y, 0.0), rot_z=rnd.uniform(0, 360), scale=rnd.uniform(1.0, 1.9))
for i, (x, y, r) in enumerate(((-2.0, 4.0, 30), (2.4, 9.0, 160), (-2.6, 17.5, 80), (2.0, 25.0, 10))):
    F.place(rnd.choice(["root_cluster_01", "tree_stump_01", "dead_tree_trunk_02"]), (x, y, 0.0), rot_z=r, scale=1.4)
# a thick branch over the path where the thing waits (in the canopy above Sara)
GRAB = Vector((-0.4, 20.2, 0.0))
br = F.cyl((GRAB.x, GRAB.y + 0.2, 7.4), 0.22, 9.0, M_BRANCH, name="Branch", rot=(0, 88, 20), verts=12)
for i in range(30):                              # canopy leaves hanging around it (shake when she is pulled up)
    F.place("shrub_02", (GRAB.x + rnd.uniform(-3, 3), GRAB.y + rnd.uniform(-2.5, 2.5), rnd.uniform(7.2, 9.0)),
            rot_z=rnd.uniform(0, 360), scale=rnd.uniform(1.0, 1.5), tilt=(rnd.uniform(-30, 30), rnd.uniform(150, 210)))
canopy = [o for o in bpy.data.objects if o.name.startswith("I_") and o.location.z > 6.0]

# sun through the canopy + soft forest light
sun = F.light("SUN", (0, 0, 30), 4.5, (1.0, 0.93, 0.8), name="Sun")
sky = F.light("AREA", (0, 15, 9.5), 2600.0, (0.85, 0.95, 0.85), size=1.0, name="SkyFill")   # light falling into the clearing
sky.data.shape = "RECTANGLE"; sky.data.size = 5.0; sky.data.size_y = 44.0
sun.data.angle = math.radians(2.0)
sun.rotation_euler = Vector((0.35, 0.45, -0.82)).normalized().to_track_quat("-Z", "Y").to_euler()

# ---------------------------------------------------------------- skulls on stakes, tied with airplane seat belts
def skull(loc, rot_z, s=1.0, tilt=0.0):
    e = bpy.data.objects.new("Skull", None); sc.collection.objects.link(e)
    parts = [F.sphere((0, 0, 0.05), 0.1, M_BONE, name="Cranium", scale=(0.85, 1.05, 0.95)),
             F.box((0, 0.065, -0.035), (0.12, 0.08, 0.08), M_BONE, name="Face", bevel=0.025),
             F.box((0, 0.07, -0.1), (0.09, 0.07, 0.035), M_BONE, name="Jaw", bevel=0.012),
             F.sphere((-0.033, 0.098, -0.005), 0.024, M_HOLE, name="Eye", scale=(1, 0.6, 0.85)),
             F.sphere((0.033, 0.098, -0.005), 0.024, M_HOLE, name="Eye", scale=(1, 0.6, 0.85)),
             F.sphere((0, 0.105, -0.05), 0.012, M_HOLE, name="Nose", scale=(0.8, 0.5, 1.3)),
             F.box((0, 0.1, -0.08), (0.06, 0.01, 0.012), M_HOLE, name="Teeth")]
    for p in parts:
        p.parent = e
    e.location = loc; e.scale = (s, s, s)
    e.rotation_euler = (math.radians(tilt), 0, math.radians(rot_z))
    return e


STAKES = [(-1.35, 12.2, -110), (-1.6, 13.4, -95), (1.4, 13.0, 100), (1.7, 14.4, 115), (-1.3, 15.3, -80)]
for i, (x, y, face) in enumerate(STAKES):
    h = 1.55 + 0.12 * math.sin(i * 2.1)
    F.cyl((x, y, h / 2), 0.035, h, M_WOOD, name="Stake", rot=(rnd.uniform(-4, 4), rnd.uniform(-4, 4), 0), verts=8)
    skull((x, y, h + 0.04), face + rnd.uniform(-15, 15), s=1.3, tilt=rnd.uniform(-10, 15))
    for k in range(3):                         # the strap wound round the stake + a hanging end with the buckle
        F.cyl((x, y, h - 0.25 - k * 0.05), 0.043, 0.04, M_BELT, name="BeltWrap", rot=(rnd.uniform(-8, 8), 0, 0), verts=10)
    F.box((x + 0.03, y + 0.03, h - 0.5), (0.045, 0.006, 0.42), M_BELT, name="BeltEnd", rot=(0, rnd.uniform(-10, 10), face))
    F.box((x + 0.03, y + 0.035, h - 0.73), (0.055, 0.012, 0.075), M_BUCKLE, name="Buckle", rot=(0, 0, face), bevel=0.004)

# ---------------------------------------------------------------- the old wreck, overgrown, «417»
R = 1.95
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=R, radius2=R, depth=7.0)
for v in bm.verts:
    if v.co.z > 3.3:
        v.co.z -= rnd.uniform(0.0, 1.3)
mh = bpy.data.meshes.new("OldWreck"); bm.to_mesh(mh); bm.free()
wreck = bpy.data.objects.new("OldWreck", mh); sc.collection.objects.link(wreck)
wreck.data.materials.append(M_HULL)
sol = wreck.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.1
wreck.rotation_euler = (math.radians(90), math.radians(-6), math.radians(-70))
wreck.location = (4.4, 22.5, 1.1)
# the number on its side (faces the path), faded
# a torn piece of the old hull leans against a stump by the path, its number turned to us
panel = F.box((0, 0, 0), (2.6, 0.06, 1.5), M_HULL, name="HullPanel", bevel=0.02)
cu = bpy.data.curves.new("Num417", "FONT"); cu.body = "417"
cu.font = bpy.data.fonts.load(os.path.join(F.B, "fonts", "Vazirmatn-FD-ExtraBold.ttf"), check_existing=True)
cu.size = 1.0; cu.extrude = 0.006; cu.align_x = "CENTER"; cu.align_y = "CENTER"
num = bpy.data.objects.new("Num417", cu); sc.collection.objects.link(num)
num.data.materials.append(F.grime(F.mat("Num_paint", (0.05, 0.05, 0.06), rough=0.7), (0.4, 0.4, 0.38), scale=9, amount=0.25))
num.parent = panel
num.location = (0.0, -0.036, 0.05); num.rotation_euler = (math.radians(90), 0, 0)
panel.location = (2.3, 17.5, 0.72)
panel.rotation_euler = (math.radians(-14), math.radians(6), math.radians(-34))
for i in range(26):                              # vines over the hull
    a = rnd.uniform(0, 2 * math.pi)
    F.cyl((4.4 + rnd.uniform(-2.5, 2.5), 22.5 + rnd.uniform(-2.0, 2.0), rnd.uniform(0.6, 2.8)), 0.02, rnd.uniform(1.2, 3.2), M_VINE,
          name="Vine", rot=(rnd.uniform(-60, 60), rnd.uniform(-60, 60), rnd.uniform(0, 180)), verts=5)
for i in range(16):
    x, y = 4.4 + rnd.uniform(-3.5, 3.5), 22.5 + rnd.uniform(-3, 3)
    if y < 20.8:
        continue
    F.place(rnd.choice(["fern_02", "shrub_02", "calathea_orbifolia_01"]), (x, y, 0.0), rot_z=rnd.uniform(0, 360), scale=rnd.uniform(1.3, 2.4))
F.place("tree_stump_01", (2.9, 18.3, 0.0), rot_z=40, scale=1.2)
# a black gap deep in the trees on the left: where the whisper comes from
F.plane((-9.0, 26.0, 1.6), (5.0, 3.5), M_DARK, name="DarkGap", rot=(90, 0, 55))

bpy.context.view_layer.update()
for m in bpy.data.materials:
    m.use_fake_user = True

# ---------------------------------------------------------------- Sara walks ahead, stops at the wreck, is taken
walk = mocap.load(os.path.join(F.MOCAP, "walking.fbx"))
look = mocap.load(os.path.join(F.MOCAP, "looking_around.fbx"))
terr = mocap.load(os.path.join(F.MOCAP, "terrified.fbx"))
zid = mocap.load(os.path.join(F.MOCAP, "zombie_idle.fbx"))
idle = mocap.load(os.path.join(F.MOCAP, "breathing_idle.fbx"))
sara = F.spawn_sara()
S0, S1 = F.T(38.0), F.T(52.4)
P0, P1 = Vector((0.15, 2.6, 0)), Vector((GRAB.x, GRAB.y, 0))


def sara_path(j):
    u = min(1.0, j / (S1 - S0))
    p = P0.lerp(P1, u) + Vector((0.18 * math.sin(u * 7.0), 0, 0))
    return (tuple(p), 0.0)


mocap.apply(sara, walk, start=S0, length=S1 - S0, in_place=True, loop=True, place=sara_path)
mocap.apply(sara, look, start=S1, length=F.T(54.2) - S1, offset=tuple(P1), facing=-40, in_place=True, blend=8)
mocap.apply(sara, terr, start=F.T(54.2), length=F1 - F.T(54.2) + 1, offset=tuple(P1), facing=-10, in_place=True,
            src_from=9.0, blend=4)
yank = bpy.data.objects.new("YANK", None); sc.collection.objects.link(yank)
sara.rig.parent = yank
for t, z in ((54.25, 0.0), (54.45, 0.35), (55.0, 3.2), (55.5, 7.5), (56.0, 9.5)):
    yank.location = (0, 0, z); yank.keyframe_insert("location", frame=F.T(t))
A.face(sara, F0, F1, lambda f, t: dict(worry=1.3 if t < 53.5 else 2.0, scream=(1.0 if 54.2 <= t <= 55.6 else 0.0),
                                       talking=(41.0 <= t <= 43.22)))

# the thing: pale, long-fingered, hanging head-first from the branch; drops, grabs her shoulders, pulls her up
cre = cast.spawn_extra("passerby", 21, zombie=1.0)
for o in bpy.data.objects:                          # bare, pale grey: no clothes on it
    if o.type == "MESH" and o.name.startswith(cre.body.name) and o is not cre.body and "eye" not in o.name.lower():
        o.hide_render = True
for b in cre.rig.pose.bones:                         # long fingers
    if any(k in b.name for k in ("index", "middle", "ring", "pinky")):
        b.scale = (1.0, 1.5, 1.0)
mocap.apply(cre, zid, start=F0, length=F1 - F0 + 1, offset=(0, 0, 0), facing=180, in_place=True, loop=True)
hang = bpy.data.objects.new("HANG", None); sc.collection.objects.link(hang)
hang.rotation_euler = (math.radians(180), 0, 0)
cre.rig.parent = hang
for t, z in ((38.0, 12.0), (53.9, 11.5), (54.15, 3.55), (54.3, 3.5), (54.45, 3.9), (55.0, 7.1), (55.5, 11.4), (56.0, 13.4)):
    hang.location = (GRAB.x, GRAB.y + 0.35, z); hang.keyframe_insert("location", frame=F.T(t))
# its hands on her shoulders while both go up
keys_l, keys_r = [(F.T(54.0), None)], [(F.T(54.0), None)]
for f in range(F.T(54.15), F.T(56.0) + 1, 2):
    sc.frame_set(f)
    for side, keys in (("l", keys_l), ("r", keys_r)):
        b = sara.rig.pose.bones[f"upperarm_{side}"]
        keys.append((f, sara.rig.matrix_world @ b.head + Vector((0, 0, 0.05))))
A.hand(cre, "l", keys_l, ease=3, pole_offset=(0.0, 0.4, 0.3))
A.hand(cre, "r", keys_r, ease=3, pole_offset=(0.0, 0.4, 0.3))
A.face(cre, F0, F1, lambda f, t: dict(zombie=1.0, scream=(0.8 if 54.1 <= t <= 55.0 else 0.0)))

# leaves shake when they go through
for o in canopy:
    if (o.location - Vector((GRAB.x, GRAB.y, 7.4))).length < 4.5:
        base = o.rotation_euler.copy()
        for f in range(F.T(54.4), F.T(57.5), 2):
            k = max(0.0, 1.0 - (f - F.T(54.6)) / 70.0) if f > F.T(54.6) else (f - F.T(54.4)) / 5.0
            o.rotation_euler = (base.x + 0.12 * k * math.sin(f * 1.9 + o.location.x), base.y + 0.1 * k * math.sin(f * 2.3), base.z)
            o.keyframe_insert("rotation_euler", frame=f)

# ---------------------------------------------------------------- Mr Kazemi behind him at the end
kaz = cast.spawn("kazemi")
KZ = Vector((-0.05, 15.35, 0))
mocap.apply(kaz, idle, start=F0, length=F1 - F0 + 1, offset=(KZ.x, KZ.y - 40, 0), facing=0, in_place=True, loop=True)
mocap.apply(kaz, idle, start=F.T(63.5), length=F1 - F.T(63.5) + 1, offset=tuple(KZ), facing=0, in_place=True, loop=True)
A.face(kaz, F0, F1, lambda f, t: dict(worry=1.8, talking=(65.0 <= t <= 66.32)))

# ---------------------------------------------------------------- POV: walking, stopping, looking up, turning
cam = F.POV("POV_jungle", lens=22)
EYE_Z = 1.62
path = [(38.0, 0.0), (43.0, 6.0), (45.0, 10.0), (48.0, 11.0), (52.0, 15.4), (54.0, 16.6), (70.0, 16.6)]


def pos_y(t):
    for (t0, y0), (t1, y1) in zip(path, path[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0)
            return y0 + (y1 - y0) * (u * u * (3 - 2 * u) if t0 >= 48 else u)
    return path[-1][1]


aim = [(38.0, 2, -4), (40.5, -3, -3), (43.0, 0, -2), (44.2, 30, -1), (45.6, 33, -3), (46.6, -26, -1), (47.8, -30, -2),
       (48.6, -5, -2), (49.6, -34, -10), (51.6, -37, -11), (52.6, 2, 2), (54.1, 0, 6), (54.5, 0, 25), (54.95, -2, 52),
       (56.6, 4, 56), (57.6, 2, 18), (58.5, 8, 2), (61.5, 30, 0), (63.8, 38, -1), (64.05, 70, 0), (64.5, 168, -4),
       (65.0, 178, -6), (70.0, 180, -6)]


def interp(t, tab, i):
    for a, b in zip(tab, tab[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0]); u = u * u * (3 - 2 * u)
            return a[i] + (b[i] - a[i]) * u
    return tab[-1][i]


for f in range(F0, F1 + 1, 2):
    t = f / F.FPS
    walking = t < 54.0
    ph = t * 1.85 * 2 * math.pi
    bob = Vector((0.025 * math.sin(ph / 2), 0, 0.03 * abs(math.sin(ph / 2)) - 0.015)) if walking else Vector()
    cam.key(f, Vector((0.0, pos_y(t), EYE_Z)) + bob, interp(t, aim, 1), interp(t, aim, 2))
cam.shake(F0, F.T(54.0), amp_deg=0.6, freq=1.2, seed=11, pos=0.3)
cam.shake(F.T(54.0), F.T(58.0), amp_deg=2.0, freq=2.2, seed=12, pos=0.8)
cam.shake(F.T(58.0), F1, amp_deg=0.9, freq=1.0, seed=13, pos=0.4)
cd = cam.cam.data
cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.8
for t, d in ((38.0, 3.5), (44.0, 1.6), (48.4, 1.6), (49.6, 6.5), (52.4, 4.2), (54.4, 4.0), (56.0, 7.0), (58.5, 9.0),
             (64.3, 9.0), (64.6, 1.3), (70.0, 1.3)):
    cd.dof.focus_distance = d; cd.dof.keyframe_insert("focus_distance", frame=F.T(t))
vs = sc.view_settings
for t, e in ((38.0, 0.6), (57.5, 0.6), (59.0, -0.2), (63.8, -0.4), (64.6, 0.2), (68.0, 0.2), (68.6, -10.0), (70.0, -10.0)):
    vs.exposure = e; vs.keyframe_insert("exposure", frame=F.T(t))

SHOTS = [F.T(42.0), F.T(45.3), F.T(47.5), F.T(51.0), F.T(54.5), F.T(61.0), F.T(65.8)]
for nm in filter(None, os.environ.get("HIDE", "").split(",")):
    for o in bpy.data.objects:
        if o.name.startswith(nm):
            o.hide_render = True
if os.environ.get("DEBUGCAM"):
    d = F.POV("DBG", lens=18)
    d.key(F0, Vector((3.0, 12.0, 3.0)), 20, -12)
F.run(sc, "jungle", SHOTS)
