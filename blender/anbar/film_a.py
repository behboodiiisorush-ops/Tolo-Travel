"""«انبار آتش‌گرفته» — 90 s vertical Short, split screen. Style of «اتوبوس شب» / «۱۲ دقیقه» (charsys cast from
night_bus/people.py, Mixamo motion, necks to targets, Cycles). Two cameras in ONE warehouse:
  CamK (top half)    : کیان inside the burning carton warehouse (smoke volume, fire, his phone flashlight)
  CamA (bottom half) : آرین outside the same building's left wall at night (plan board, the side emergency door)
Times: lines_a.py / timing.json (fitted ElevenLabs takes).
    ../cast/bpy.sh film_a.py --still 3,30,36,60 [--cam K|A]  -> test/<cam>_<t>.png
    ../cast/bpy.sh film_a.py --save                           -> a.blend (render_a.py renders both cameras)
"""
import bpy, sys, os, math, random
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
args = sys.argv
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_a.blend"))
import mocap              # noqa: E402
import props as P         # noqa: E402
import anim               # noqa: E402
import cast               # noqa: E402
import lipsync            # noqa: E402
from lines_a import LINES, T, E, FPS  # noqa: E402

sc = bpy.context.scene
sc.render.fps = FPS
END = 90.6                                 # the question card (post) runs on a still after this
N = int(END * FPS) + 1
sc.frame_start, sc.frame_end = 1, N
FR = range(1, N + 1)
MOC = os.path.join(HERE, "..", "mocap")
RND = random.Random(7)


def fr(t):
    return int(round(t * FPS)) + 1


def tof(f):
    return (f - 1) / FPS


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


CLIP = {}


def clip(name):
    if name not in CLIP:
        CLIP[name] = mocap.load(os.path.join(MOC, name + ".fbx"))
    return CLIP[name]


def V(x, y, z=0.0):
    return Vector((x, y, z))


# ------------------------------------------------------------------ beats (seconds)
T_COLLAPSE = T("07_kian_blocked") - 0.75     # the burning rack falls across Kian's aisle
T_KNOCK0 = E("10_arian_knock") + 0.3         # Arian starts banging on the side door
T_KNOCK1 = E("14_arian_left") + 0.2          # ... and stops
T_PULL = T("14_arian_left") + 1.2            # Kian reaches the handle
T_DEAD = E("14_arian_left") + 1.6            # Kian's phone dies: his half goes black (post)
T_BURST = 79.8                               # the door bursts open, smoke rolls out
T_FIG = T_BURST + 1.0                        # a figure walks out of the smoke
T_SIREN = 76.0                               # blue/red lights reach the wall
print("BEATS", dict(T_COLLAPSE=T_COLLAPSE, T_KNOCK0=T_KNOCK0, T_KNOCK1=T_KNOCK1, T_PULL=T_PULL, T_DEAD=T_DEAD,
                    T_BURST=T_BURST, T_FIG=T_FIG), flush=True)

# ------------------------------------------------------------------ materials
def corrugated(name, color, along="X", rough=0.55, metal=0.5):
    m = P.mat(name, color, rough, metal)
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type, wv.bands_direction = "BANDS", along
    wv.inputs["Scale"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], P._bsdf(m).inputs["Normal"])
    P.grime(m, scale=1.5, dark=0.55, rough_var=0.2, bump=0.0)
    return m


WALL_IN = corrugated("Wall inside", (0.42, 0.43, 0.42), "X")
WALL_OUT = corrugated("Wall outside", (0.5, 0.52, 0.5), "X")
CONC = P.mat("Concrete floor", (0.42, 0.41, 0.38), 0.85)
P.grime(CONC, scale=0.6, dark=0.5, rough_var=0.15, bump=0.03)
ASPH = P.mat("Asphalt", (0.16, 0.16, 0.17), 0.9)
P.grime(ASPH, scale=0.8, dark=0.55, rough_var=0.1, bump=0.05)
RACK_O = P.mat("Rack orange", (0.85, 0.38, 0.08), 0.45, 0.6)
RACK_UP = P.mat("Rack upright", (0.15, 0.25, 0.45), 0.45, 0.6)
RACK_BLUE = P.mat("Rack blue", (0.05, 0.3, 0.95), 0.35, 0.5)
DECK = P.mat("Rack deck", (0.55, 0.42, 0.28), 0.8)
CART = [P.mat(f"Carton {i}", c, 0.85) for i, c in enumerate(
    [(0.62, 0.45, 0.28), (0.55, 0.39, 0.23), (0.7, 0.54, 0.36), (0.5, 0.36, 0.22), (0.66, 0.5, 0.3)])]
for m in CART:
    P.grime(m, scale=3.0, dark=0.7, rough_var=0.1, bump=0.02)
STEEL = P.mat("Door steel", (0.32, 0.34, 0.36), 0.4, 0.8)
P.grime(STEEL, scale=2.0, dark=0.6, rough_var=0.2, bump=0.01)
BLACK = P.mat("Black", (0.03, 0.03, 0.03), 0.6)
PLAN = P.image("Plan", os.path.join(HERE, "tex", "plan.png"), strength=0.0, rough=0.6)


def fire_mat(name, strength=8.0, seed=0.0):
    """Flames: a moving noise in emission + transparency (cheap, no simulation)."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.2, 2.2, 0.9)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])
    # height fade (flames thin out at the top) and a soft edge left/right
    hf = nt.nodes.new("ShaderNodeMapRange")
    hf.inputs["From Min"].default_value, hf.inputs["From Max"].default_value = 0.0, 1.0
    hf.inputs["To Min"].default_value, hf.inputs["To Max"].default_value = 0.65, -0.35
    nt.links.new(sep.outputs["Y"], hf.inputs["Value"])
    ex = nt.nodes.new("ShaderNodeMath")
    ex.operation = "PINGPONG"
    ex.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs["X"], ex.inputs[0])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(nz.outputs["Fac"], add.inputs[0])
    nt.links.new(hf.outputs["Result"], add.inputs[1])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(add.outputs[0], mul.inputs[0])
    nt.links.new(ex.outputs[0], mul.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.28, (0, 0, 0, 1)
    cr.elements[1].position, cr.elements[1].color = 0.62, (1.0, 0.85, 0.35, 1)
    e2 = cr.elements.new(0.38)
    e2.color = (1.0, 0.22, 0.02, 1)
    nt.links.new(mul.outputs[0], ramp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    alpha = nt.nodes.new("ShaderNodeMapRange")
    alpha.inputs["From Min"].default_value, alpha.inputs["From Max"].default_value = 0.26, 0.4
    nt.links.new(mul.outputs[0], alpha.inputs["Value"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(alpha.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], o.inputs["Surface"])
    w = nz.inputs["W"]
    for f in (1, N):                               # the flames move upwards and boil
        w.default_value = seed + tof(f) * 1.3
        w.keyframe_insert("default_value", frame=f)
        mp.inputs["Location"].default_value = (0, -tof(f) * 1.1, 0)
        mp.inputs["Location"].keyframe_insert("default_value", frame=f)
    for fc in (nt.animation_data.action.fcurves if nt.animation_data and hasattr(nt.animation_data.action, "fcurves") else []):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    return m


# ------------------------------------------------------------------ the warehouse (x -10..10, y -15..15, h 7)
XW, YF, YB, HGT = 10.0, 15.0, -15.0, 7.0
DOOR_Y, DOOR_W, DOOR_H = 0.0, 1.0, 2.1
P.box((0, 0, -0.05), (2 * XW, YF - YB, 0.1), CONC, "Floor")
P.box((0, 0, HGT + 0.1), (2 * XW + 0.4, YF - YB + 0.4, 0.2), WALL_IN, "Roof")
P.box((XW + 0.05, 0, HGT / 2), (0.1, YF - YB, HGT), WALL_IN, "Wall right")
P.box((0, YB - 0.05, HGT / 2), (2 * XW, 0.1, HGT), WALL_IN, "Wall back")
# front wall with the big roller door (closed, the fire is on that side)
P.box((0, YF + 0.05, HGT / 2), (2 * XW, 0.1, HGT), WALL_IN, "Wall front")
# left wall in pieces around the emergency door; inside and outside skins
for skin, x, m in (("in", -XW - 0.03, WALL_IN), ("out", -XW - 0.12, WALL_OUT)):
    y0, y1 = DOOR_Y - DOOR_W / 2, DOOR_Y + DOOR_W / 2
    P.box((x, (YB + y0) / 2, HGT / 2), (0.06, y0 - YB, HGT), m, f"Wall left {skin} a")
    P.box((x, (y1 + YF) / 2, HGT / 2), (0.06, YF - y1, HGT), m, f"Wall left {skin} b")
    P.box((x, DOOR_Y, (DOOR_H + HGT) / 2), (0.06, DOOR_W, HGT - DOOR_H), m, f"Wall left {skin} c")
# door frame + the door (hinge on the -y side, swings out towards -x)
for dy in (-DOOR_W / 2 - 0.04, DOOR_W / 2 + 0.04):
    P.box((-XW - 0.075, DOOR_Y + dy, DOOR_H / 2), (0.2, 0.08, DOOR_H), STEEL, "Door frame")
P.box((-XW - 0.075, DOOR_Y, DOOR_H + 0.04), (0.2, DOOR_W + 0.16, 0.08), STEEL, "Door frame top")
hinge = P.empty("Door hinge", (-XW - 0.075, DOOR_Y - DOOR_W / 2, 0))
door = P.box((-XW - 0.075, DOOR_Y, DOOR_H / 2), (0.05, DOOR_W - 0.02, DOOR_H - 0.02), STEEL, "Door", bevel=0.005)
bar = P.box((-XW - 0.01, DOOR_Y + 0.05, 1.0), (0.05, 0.75, 0.05), P.mat("Push bar", (0.75, 0.1, 0.08), 0.4, 0.3), "Door bar")
lever = P.box((-XW + 0.02, DOOR_Y + 0.35, 1.02), (0.06, 0.16, 0.03), STEEL, "Door lever")
for o in (door, bar, lever):
    P.parent_keep(o, hinge)
# little red emergency lamp over the door inside (so the viewer knows where the door is)
P.box((-XW + 0.06, DOOR_Y, DOOR_H + 0.3), (0.08, 0.32, 0.12), P.emit("Exit lamp", (1.0, 0.12, 0.08), 6.0), "Exit lamp")
exit_l = bpy.data.objects.new("Exit light", bpy.data.lights.new("Exit light", "POINT"))
sc.collection.objects.link(exit_l)
exit_l.location = (-XW + 0.4, DOOR_Y, DOOR_H + 0.2)
exit_l.data.energy, exit_l.data.color, exit_l.data.shadow_soft_size = 30, (1.0, 0.15, 0.1), 0.2


# ------------------------------------------------------------------ racks
def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    return o


LEVELS = (0.12, 1.5, 2.95, 4.35)
RACK_L, RACK_D, RACK_H = 2.7, 1.1, 4.6


def rack_segment(name, beam_m, up_m, seed, origin=(0, 0, 0)):
    """One bay along y (length 2.7) with cartons; origin of the mesh = the bay centre on the floor."""
    rnd = random.Random(seed)
    ox, oy, oz = origin
    parts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(P.box((ox + sx * (RACK_D / 2 - 0.04), oy + sy * (RACK_L / 2 - 0.04), RACK_H / 2),
                               (0.08, 0.08, RACK_H), up_m, "up"))
    for z in LEVELS[1:]:
        for sx in (-1, 1):
            parts.append(P.box((ox + sx * (RACK_D / 2 - 0.04), oy, z), (0.06, RACK_L, 0.12), beam_m, "beam"))
        parts.append(P.box((ox, oy, z + 0.07), (RACK_D - 0.06, RACK_L - 0.1, 0.03), DECK, "deck"))
    for z in LEVELS:
        y = -RACK_L / 2 + 0.1
        while y < RACK_L / 2 - 0.3:
            w = rnd.uniform(0.35, 0.65)
            if y + w > RACK_L / 2 - 0.08:
                break
            if rnd.random() < 0.88:
                h = rnd.uniform(0.3, 0.6)
                d = rnd.uniform(0.6, 0.95)
                stack = 2 if (h < 0.45 and rnd.random() < 0.6) else 1
                for k in range(stack):
                    parts.append(P.box((ox + rnd.uniform(-0.05, 0.05), oy + y + w / 2, oz + z + 0.09 + h * (k + 0.5)),
                                       (d, w - 0.02, h - 0.01), rnd.choice(CART), "carton",
                                       rot=(0, 0, math.radians(rnd.uniform(-4, 4)))))
            y += w + rnd.uniform(0.01, 0.06)
    return join(parts, name)


ROWS = (-6.0, -2.0, 2.0, 6.0)
BAYS = [(-12.0 + RACK_L * (i + 0.5)) for i in range(4)] + [(1.2 + RACK_L * (i + 0.5)) for i in range(4)]
BLUE_BAY = (2.0, BAYS[2])                    # the blue rack, next to Kian's start
FALL_BAY = (-2.0, BAYS[4])                   # the rack that falls across Kian's aisle (y 1.2..3.9)
proto = [rack_segment(f"Rack proto {k}", RACK_O, RACK_UP, 100 + k) for k in range(4)]
for p_ in proto:
    p_.location = (0, -60 - 4 * proto.index(p_), 0)
k = 0
for x in ROWS:
    for y in BAYS:
        if (x, y) in (BLUE_BAY, FALL_BAY):
            continue
        o = proto[k % 4].copy()
        sc.collection.objects.link(o)
        o.location = (x, y, 0)
        o.rotation_euler = (0, 0, math.pi if k % 3 == 0 else 0)
        k += 1
for p_ in proto:
    p_.hide_render = True
blue = rack_segment("Blue rack", RACK_BLUE, RACK_BLUE, 210)
blue.location = (BLUE_BAY[0], BLUE_BAY[1], 0)
# the falling rack: pivot on its aisle-side bottom edge (x = -1.45), falls towards +x across the aisle
fall = rack_segment("Falling rack", RACK_O, RACK_UP, 220, origin=(-RACK_D / 2, 0, 0))
pivot = P.empty("Fall pivot", (FALL_BAY[0] + RACK_D / 2, FALL_BAY[1], 0))
fall.location = (0, 0, 0)
fall.parent = pivot
pivot.rotation_mode = "XYZ"
FALL_ANG = math.radians(41)
for t, a in ((0, 0), (T_COLLAPSE - 0.5, 0.0), (T_COLLAPSE - 0.2, math.radians(3)), (T_COLLAPSE + 0.15, math.radians(12)),
             (T_COLLAPSE + 0.5, math.radians(32)), (T_COLLAPSE + 0.68, FALL_ANG), (T_COLLAPSE + 0.82, FALL_ANG - math.radians(3)),
             (T_COLLAPSE + 0.95, FALL_ANG)):
    pivot.rotation_euler = (0, a, 0)
    pivot.keyframe_insert("rotation_euler", index=1, frame=max(1, fr(t)))
# a few cartons fall off into the aisle and tumble
for i in range(7):
    c = P.box((0, 0, 0), (RND.uniform(0.35, 0.6), RND.uniform(0.35, 0.6), RND.uniform(0.3, 0.5)), RND.choice(CART),
              f"Falling carton {i}")
    y0 = FALL_BAY[1] + RND.uniform(-1.1, 1.1)
    z0 = RND.choice(LEVELS[1:]) + 0.35
    x_end = RND.uniform(-0.9, 1.0)
    t0 = T_COLLAPSE + RND.uniform(0.25, 0.55)
    for j in range(0, 16):
        tt = t0 + j * 0.06
        u = j / 15
        z = max(0.22, z0 + 1.5 * u - 9.8 * (j * 0.06) ** 2 / 2 * 1.2)
        c.location = (-1.6 + (x_end + 1.6) * u, y0 + RND.uniform(-0.05, 0.05), z)
        c.rotation_euler = (u * RND.uniform(1, 3), u * RND.uniform(1, 3), u * RND.uniform(-1, 1))
        c.keyframe_insert("location", frame=fr(tt))
        c.keyframe_insert("rotation_euler", frame=fr(tt))
    c.location = (-1.6, y0, z0)
    c.keyframe_insert("location", frame=fr(t0 - 0.05))
    c.keyframe_insert("location", frame=1)

# ------------------------------------------------------------------ fire
FIRES = []


def fire(loc, w, h, rot_z, strength=8.0, t_on=0.0, name="Fire"):
    m = fire_mat(name + " mat", strength, seed=RND.uniform(0, 50))
    o = P.plane((loc[0], loc[1], loc[2] + h / 2), (w, h), m, rot=(math.radians(90), 0, rot_z), name=name)
    o.visible_shadow = False
    if t_on > 0:
        o.scale = (1, 0.02, 1)
        o.keyframe_insert("scale", frame=1)
        o.keyframe_insert("scale", frame=fr(t_on))
        o.scale = (1, 1, 1)
        o.keyframe_insert("scale", frame=fr(t_on + 1.5))
    FIRES.append(o)
    return o


for i, (x, y) in enumerate([(-4, -14.2), (0, -14.0), (4.5, -14.3), (7.5, -13.0), (-7.5, -13.4), (2.0, -12.6), (-2.0, -12.8)]):
    fire((x, y, 0), 2.6, 3.6 + (i % 3) * 0.8, RND.uniform(-0.2, 0.2), 9.0, name=f"Fire back {i}")
for i, (x, y) in enumerate([(-2.0, -12.0), (2.0, -12.0), (6.0, -12.0), (-6.0, -12.0)]):
    fire((x, y, 1.5), 1.4, 2.0, math.radians(90), 7.0, name=f"Fire rack {i}")
for i, (x, y, z) in enumerate([(-0.4, FALL_BAY[1] + 0.1, 0), (0.7, FALL_BAY[1] + 0.8, 0.2), (-1.2, FALL_BAY[1] - 0.2, 1.0)]):
    fire((x, y, z), 1.8, 2.4, RND.uniform(-0.3, 0.3), 8.0, t_on=T_COLLAPSE + 0.7 + i * 0.6, name=f"Fire fallen {i}")
fire((1.5, 12.0, 0), 3.0, 3.2, 0.1, 9.0, name="Fire front")      # why the main door is no way out
FIRE_L = []
for x, y, z, e in [(0, -13.0, 2.0, 2600), (-6, -12.5, 2.0, 1500), (6, -12.5, 2.0, 1500), (0, -8.0, 4.5, 500),
                   (0, FALL_BAY[1], 1.6, 0), (1.0, 12.0, 2.0, 900)]:
    l = bpy.data.objects.new("Fire light", bpy.data.lights.new("Fire light", "POINT"))
    sc.collection.objects.link(l)
    l.location = (x, y, z)
    l.data.color, l.data.shadow_soft_size, l.data.energy = (1.0, 0.42, 0.12), 1.2, e
    l["e"] = e
    FIRE_L.append(l)

# ------------------------------------------------------------------ smoke (inside) — a volume that comes down
smoke = P.box((0, 0, HGT / 2), (2 * XW - 0.1, YF - YB - 0.1, HGT - 0.02), bpy.data.materials.new("Smoke"), "Smoke")
sm = smoke.data.materials[0]
nt = sm.node_tree
nt.nodes.clear()
so = nt.nodes.new("ShaderNodeOutputMaterial")
pv = nt.nodes.new("ShaderNodeVolumePrincipled")
pv.inputs["Color"].default_value = (0.32, 0.3, 0.29, 1)
pv.inputs["Anisotropy"].default_value = 0.35
tc = nt.nodes.new("ShaderNodeTexCoord")
sx = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(tc.outputs["Object"], sx.inputs["Vector"])
lay = nt.nodes.new("ShaderNodeMapRange")                       # 0 under the smoke layer -> 1 inside it
lay.inputs["To Min"].default_value, lay.inputs["To Max"].default_value = 0.0, 1.0
nt.links.new(sx.outputs["Z"], lay.inputs["Value"])
nz = nt.nodes.new("ShaderNodeTexNoise")
nz.noise_dimensions = "4D"
nz.inputs["Scale"].default_value = 0.35
nz.inputs["Detail"].default_value = 3.0
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
nm = nt.nodes.new("ShaderNodeMapRange")
nm.inputs["From Min"].default_value, nm.inputs["From Max"].default_value = 0.3, 0.7
nm.inputs["To Min"].default_value, nm.inputs["To Max"].default_value = 0.35, 1.4
nt.links.new(nz.outputs["Fac"], nm.inputs["Value"])
m1 = nt.nodes.new("ShaderNodeMath")
m1.operation = "MULTIPLY"
nt.links.new(lay.outputs["Result"], m1.inputs[0])
nt.links.new(nm.outputs["Result"], m1.inputs[1])
dens = nt.nodes.new("ShaderNodeMath")
dens.operation = "MULTIPLY_ADD"                                # layer * noise * top + haze
nt.links.new(m1.outputs[0], dens.inputs[0])
nt.links.new(dens.outputs[0], pv.inputs["Density"])
nt.links.new(pv.outputs[0], so.inputs["Volume"])
# smoke layer: bottom edge (object z: -3.5 .. 3.5) comes down; top density and haze grow
SMK = [(0, 1.0, 0.25, 0.03), (10, 0.3, 0.32, 0.04), (26, -0.8, 0.4, 0.05), (45, -1.7, 0.45, 0.06),
       (62, -2.2, 0.5, 0.07), (74, -2.5, 0.55, 0.08), (END, -2.6, 0.55, 0.08)]


def smk(t):
    for (a, *va), (b, *vb) in zip(SMK, SMK[1:]):
        if a <= t <= b:
            u = seg(t, a, b)
            return [x + (y - x) * u for x, y in zip(va, vb)]
    return SMK[-1][1:]


for f in range(1, N + 1, 6):
    t = tof(f)
    z0, top, haze = smk(t)
    lay.inputs["From Min"].default_value = z0
    lay.inputs["From Max"].default_value = z0 + 1.6
    dens.inputs[1].default_value = top
    dens.inputs[2].default_value = haze
    nz.inputs["W"].default_value = t * 0.12
    for s_ in (lay.inputs["From Min"], lay.inputs["From Max"], dens.inputs[1], dens.inputs[2], nz.inputs["W"]):
        s_.keyframe_insert("default_value", frame=f)

# ------------------------------------------------------------------ outside: yard, lamp, the plan board, siren light
P.box((-40, 0, -0.06), (60, 90, 0.1), ASPH, "Yard")
P.box((-40, 0, -0.06 + 0.001), (60, 90, 0.1), ASPH, "Yard")
P.box((-XW - 0.17, 4.0, 1.55), (0.03, 0.64, 0.88), BLACK, "Plan frame")
P.plane((-XW - 0.19, 4.0, 1.55), (0.6, 0.84), PLAN, rot=(math.radians(90), 0, math.radians(-90)), name="Plan board")
P.box((-XW - 0.25, 2.0, 2.75), (0.25, 0.4, 0.1), STEEL, "Wall lamp")
P.box((-XW - 0.25, 2.0, 2.69), (0.2, 0.34, 0.02), P.emit("Wall lamp glow", (0.85, 0.92, 1.0), 12.0), "Wall lamp glow")
wl = P.area_light((-XW - 0.35, 2.0, 2.62), (-XW - 2.0, 2.0, 0.0), 120, 0.3, (0.8, 0.88, 1.0), name="Wall lamp light")
# high windows of the warehouse glowing orange from inside (outside only)
WIN = fire_mat("Window fire", 14.0, seed=3.0)
WIN_BG = P.emit("Window glow", (1.0, 0.32, 0.06), 3.0)
WIN_L = []
for y in (-11, -6, 6, 11):
    P.plane((-XW - 0.155, y, 5.9), (2.2, 0.7), WIN_BG, rot=(math.radians(90), 0, math.radians(-90)), name="High window")
    P.plane((-XW - 0.16, y, 5.75), (2.2, 1.0), WIN, rot=(math.radians(90), 0, math.radians(-90)), name="Window flames")
    l = P.area_light((-XW - 0.5, y, 5.9), (-XW - 6.0, y, 0.0), 500, 2.2, (1.0, 0.45, 0.15), size_y=0.7, name="Window light")
    l["e"] = 500
    WIN_L.append(l)
# smoke out of the roof (a soft column, cheap noise volume)
roof_smoke = P.box((-2.0, 2.0, HGT + 5.0), (16, 22, 9.6), bpy.data.materials.new("Roof smoke"), "Roof smoke")
rm = roof_smoke.data.materials[0]
rn = rm.node_tree
rn.nodes.clear()
ro = rn.nodes.new("ShaderNodeOutputMaterial")
rv = rn.nodes.new("ShaderNodeVolumePrincipled")
rv.inputs["Color"].default_value = (0.2, 0.19, 0.19, 1)
rv.inputs["Emission Color"].default_value = (1.0, 0.35, 0.08, 1)
rtc = rn.nodes.new("ShaderNodeTexCoord")
rnz = rn.nodes.new("ShaderNodeTexNoise")
rnz.noise_dimensions = "4D"
rnz.inputs["Scale"].default_value = 0.25
rnz.inputs["Detail"].default_value = 4.0
rn.links.new(rtc.outputs["Object"], rnz.inputs["Vector"])
rmr = rn.nodes.new("ShaderNodeMapRange")
rmr.inputs["From Min"].default_value, rmr.inputs["From Max"].default_value = 0.42, 0.7
rmr.inputs["To Min"].default_value, rmr.inputs["To Max"].default_value = 0.0, 1.6
rn.links.new(rnz.outputs["Fac"], rmr.inputs["Value"])
rn.links.new(rmr.outputs["Result"], rv.inputs["Density"])
rsx = rn.nodes.new("ShaderNodeSeparateXYZ")
rn.links.new(rtc.outputs["Object"], rsx.inputs["Vector"])
rem = rn.nodes.new("ShaderNodeMapRange")                       # orange glow at the bottom of the column
rem.inputs["From Min"].default_value, rem.inputs["From Max"].default_value = -4.8, -1.5
rem.inputs["To Min"].default_value, rem.inputs["To Max"].default_value = 2.5, 0.15
rn.links.new(rsx.outputs["Z"], rem.inputs["Value"])
rn.links.new(rem.outputs["Result"], rv.inputs["Emission Strength"])
rn.links.new(rv.outputs[0], ro.inputs["Volume"])
for f in (1, N):
    rnz.inputs["W"].default_value = tof(f) * 0.15
    rnz.inputs["W"].keyframe_insert("default_value", frame=f)
# street lamp across the yard (cold)
P.cyl((-21, 9, 0), (-21, 9, 6), 0.08, STEEL, "Lamp post")
P.box((-20.6, 9, 6.0), (0.9, 0.3, 0.12), STEEL, "Lamp head")
st = bpy.data.objects.new("Street light", bpy.data.lights.new("Street light", "SPOT"))
sc.collection.objects.link(st)
st.location = (-20.4, 9, 5.9)
st.rotation_euler = (0, 0, 0)
st.data.energy, st.data.color, st.data.spot_size, st.data.shadow_soft_size = 3000, (0.7, 0.8, 1.0), math.radians(110), 0.3
# some yard clutter: pallets, a skip
for i, (x, y) in enumerate([(-15, -6), (-15.4, -4.6), (-17, 13)]):
    P.box((x, y, 0.07 + 0.15 * (i % 2)), (1.2, 1.0, 0.14), DECK, "Pallet")
P.box((-16.5, -11, 0.7), (1.8, 3.2, 1.4), P.mat("Skip", (0.2, 0.32, 0.22), 0.6, 0.4), "Skip")
SIREN = []
for c, (x, y) in (((1.0, 0.05, 0.05), (-24, 16)), ((0.1, 0.25, 1.0), (-25, 13))):
    l = bpy.data.objects.new("Siren light", bpy.data.lights.new("Siren light", "POINT"))
    sc.collection.objects.link(l)
    l.location = (x, y, 2.5)
    l.data.color, l.data.shadow_soft_size, l.data.energy = c, 0.5, 0
    SIREN.append(l)
# the door bursts: smoke rolling out (outside volume puff that grows)
puff = P.sphere((-XW - 0.5, DOOR_Y, 1.2), 1.0, bpy.data.materials.new("Door smoke"), "Door smoke")
pm = puff.data.materials[0]
pn = pm.node_tree
pn.nodes.clear()
pout = pn.nodes.new("ShaderNodeOutputMaterial")
pvv = pn.nodes.new("ShaderNodeVolumePrincipled")
pvv.inputs["Color"].default_value = (0.35, 0.33, 0.32, 1)
ptc = pn.nodes.new("ShaderNodeTexCoord")
pnz = pn.nodes.new("ShaderNodeTexNoise")
pnz.inputs["Scale"].default_value = 1.4
pnz.noise_dimensions = "4D"
pn.links.new(ptc.outputs["Object"], pnz.inputs["Vector"])
pgr = pn.nodes.new("ShaderNodeTexGradient")
pgr.gradient_type = "SPHERICAL"
pn.links.new(ptc.outputs["Object"], pgr.inputs["Vector"])
pmul = pn.nodes.new("ShaderNodeMath")
pmul.operation = "MULTIPLY"
pn.links.new(pnz.outputs["Fac"], pmul.inputs[0])
pn.links.new(pgr.outputs["Fac"], pmul.inputs[1])
pd = pn.nodes.new("ShaderNodeMath")
pd.operation = "MULTIPLY"
pn.links.new(pmul.outputs[0], pd.inputs[0])
pn.links.new(pd.outputs[0], pvv.inputs["Density"])
pn.links.new(pvv.outputs[0], pout.inputs["Volume"])
for t, s, d_, x in ((0, 0.01, 0.0, -XW - 0.2), (T_BURST, 0.01, 0.0, -XW - 0.2), (T_BURST + 0.6, 1.6, 2.4, -XW - 1.3),
                    (T_BURST + 3.0, 3.0, 3.0, -XW - 2.0), (END, 3.6, 2.6, -XW - 2.3)):
    puff.scale = (s, s, s * 0.8)
    puff.location = (x, DOOR_Y + 0.2, 0.2 + s * 0.75)
    puff.keyframe_insert("scale", frame=max(1, fr(t)))
    puff.keyframe_insert("location", frame=max(1, fr(t)))
    pd.inputs[1].default_value = d_
    pd.inputs[1].keyframe_insert("default_value", frame=max(1, fr(t)))
    pnz.inputs["W"].default_value = t * 0.5
    pnz.inputs["W"].keyframe_insert("default_value", frame=max(1, fr(t)))
door_glow = bpy.data.objects.new("Door glow", bpy.data.lights.new("Door glow", "POINT"))
sc.collection.objects.link(door_glow)
door_glow.location = (-XW + 1.5, DOOR_Y, 1.4)
door_glow.data.color, door_glow.data.shadow_soft_size = (1.0, 0.45, 0.15), 0.6
for t, e in ((0, 0), (T_BURST, 0), (T_BURST + 0.4, 1800), (END, 1400)):
    door_glow.data.energy = e
    door_glow.data.keyframe_insert("energy", frame=max(1, fr(t)))
# the door swings open (hinge on -y): bursts out at T_BURST
hinge.rotation_mode = "XYZ"
for t, a in ((0, 0), (T_BURST - 0.05, 0), (T_BURST + 0.25, -95), (T_BURST + 0.45, -88), (T_BURST + 0.7, -92)):
    hinge.rotation_euler = (0, 0, math.radians(a))
    hinge.keyframe_insert("rotation_euler", index=2, frame=max(1, fr(t)))

# night sky
wd = bpy.data.worlds.new("Night")
sc.world = wd
wd.use_nodes = True
bg = next(n for n in wd.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.012, 0.018, 0.04, 1)
bg.inputs["Strength"].default_value = 1.0
moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
sc.collection.objects.link(moon)
moon.data.energy, moon.data.color, moon.data.angle = 0.08, (0.6, 0.7, 1.0), math.radians(1)
moon.rotation_euler = (math.radians(55), 0, math.radians(-60))

# ------------------------------------------------------------------ characters from the cast file
RIGS = {o["nb_who"]: o for o in bpy.data.objects if o.type == "ARMATURE" and "nb_who" in o}


def objects_of(rig):
    return [o for o in bpy.data.objects if o == rig or o.parent == rig or (o.parent and o.parent.parent == rig)]


def wrap(rig):
    ch = object.__new__(cast.Character)
    ch.key, ch.rig = rig["nb_key"], rig
    ch.body = bpy.data.objects[rig["nb_body"]]
    ch.name, ch.seed = ch.body.name, int(rig["nb_seed"])
    ch.keys = [k.name for k in ch.body.data.shape_keys.key_blocks]
    ch.objects = objects_of(rig)
    ch.d = {}
    return ch


CH = {w: wrap(r) for w, r in RIGS.items()}
for w, ch in CH.items():
    for o in ch.objects:
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.levels, m.render_levels = 0, 1
kian, arian = CH["kian"], CH["arian"]


def span(t0, t1):
    a, b = max(1, fr(t0)), min(N, fr(t1))
    return (a, b) if b >= a else None


def path_len(pts):
    return sum((q - p).length for p, q in zip(pts, pts[1:]))


def walk_path(ch, t0, pts, speed=1.4, name="walking", blend=6, clip_speed=1.25, t_stop=None, src=0.0):
    pts = [Vector(p) for p in pts]
    L = path_len(pts)
    t1 = t0 + L / speed
    o = span(t0, min(t1 + 0.1, t_stop - 1.0 / FPS) if t_stop else t1 + 0.1)
    if not o:
        return t1
    a, b = o
    seglen = [(q - p).length for p, q in zip(pts, pts[1:])]

    def at(dd):
        for (p, q), l in zip(zip(pts, pts[1:]), seglen):
            if dd <= l:
                return p.lerp(q, dd / max(l, 1e-6)), (q - p)
            dd -= l
        return pts[-1], pts[-1] - pts[-2]
    hd = {}

    def place(j):
        t = tof(a + j)
        p, v = at(max(0.0, min(L, (t - t0) * speed)))
        want = math.degrees(math.atan2(-v.x, v.y)) if v.length > 1e-4 else 0.0
        prev = hd.get("f", want)
        hd["f"] = prev + ((want - prev + 180) % 360 - 180) * 0.25
        return (p.x, p.y, p.z), hd["f"]
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=src, loop=True, in_place=True,
                place=place, blend=blend, speed=clip_speed)
    return t1


def stand(ch, t0, t1, pos, facing, name="breathing_idle", blend=6, loop=True, speed=1.0, src=0.0, in_place=True):
    o = span(t0, t1)
    if not o:
        return
    a, b = o
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, offset=tuple(pos), facing=facing, src_from=src,
                loop=loop, blend=blend, speed=speed, in_place=in_place)


MESHES = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o.parent is not None and
          any(o.parent == r or (o.parent and o.parent.parent == r) for r in RIGS.values())]
for o in MESHES:
    o["vis"] = int(not o.hide_viewport)
    o.hide_viewport = True
import time
_T0 = time.time()
SLEEP = [o for o in bpy.data.objects if o.type != "ARMATURE" and not o.hide_viewport and o.parent not in (pivot, hinge)]
for o in SLEEP:
    o.hide_viewport = True

# facing: 0 = +y, 90 = -x, -90 = +x, 180 = -y
# --- Kian inside: aisle x = 0; start between the racks near the back, fire behind him
K0 = V(0.2, -9.0)
K_BLUE = V(0.75, BLUE_BAY[1] + 0.2)
K_CRAWL0 = V(0.1, BLUE_BAY[1] + 1.2)
K_STOP = V(0.0, -0.1)                    # the cross aisle: the rack falls 2.5 m ahead of him
K_DOOR = V(-XW + 0.75, DOOR_Y + 0.15)
stand(kian, 0.0, 4.6, K0, 0, "terrified", src=0.0, speed=0.9)
stand(kian, 4.6, 9.5, K0, 10, "nervously_look_around", src=0.5)
stand(kian, 9.5, 14.2, K0, 0, "looking_around", src=0.0)
t_ = walk_path(kian, 14.2, [K0, V(0.3, -7.5), K_BLUE], speed=0.9, clip_speed=0.95)
stand(kian, t_, 23.4, K_BLUE, -60, "nervously_look_around", src=2.0)
stand(kian, 23.4, 26.0, K_BLUE, -20, "opening_a_filing_cabinet", src=0.6, loop=False, speed=1.2)   # gets down low
t_ = walk_path(kian, 26.0, [K_BLUE, K_CRAWL0, K_STOP], speed=0.52, name="crawling", clip_speed=1.25, t_stop=T_COLLAPSE + 0.3)
stand(kian, T_COLLAPSE + 0.3, 38.4, K_STOP, 0, "pushing_2", loop=False, speed=0.9)     # flinches back from the fall
stand(kian, 38.4, 50.6, K_STOP, 20, "kneeling_idle")
t_ = walk_path(kian, 50.6, [K_STOP, V(-1.0, 0.05), V(-6.0, 0.15), K_DOOR], speed=0.47, name="crawling", clip_speed=1.15,
               t_stop=T_PULL - 1.6)
stand(kian, T_PULL - 1.6, T_PULL + 0.2, K_DOOR, 90, "sit_to_stand", loop=False, speed=1.4)
stand(kian, T_PULL + 0.2, T_DEAD + 1.0, K_DOOR + V(0.1, 0.1), 90, "opening_door_inwards", loop=False, speed=0.8)
# he is not seen between T_DEAD and the burst; then a figure walks out of the smoke (Arian's camera)
stand(kian, T_DEAD + 1.0, T_FIG, K_DOOR + V(0.3, 0), 90, "terrified", src=6.0)
t_ = walk_path(kian, T_FIG, [V(-XW + 1.2, DOOR_Y), V(-XW + 0.1, DOOR_Y + 0.05)], speed=0.35, clip_speed=0.55)
stand(kian, t_, END, V(-XW + 0.1, DOOR_Y + 0.05), 90, "breathing_idle")   # stays a dark shape in the doorway smoke

# --- Arian outside: left of the left wall (x < -10), facing the wall = -90
A0 = V(-14.6, 6.2)
A_BOARD = V(-XW - 0.75, 4.05)
A_PACE = V(-12.4, 4.8)
A_DOOR = V(-XW - 0.6, DOOR_Y + 0.35)
A_BACK = V(-12.1, 1.9)
stand(arian, 0.0, 12.6, A0, 38, "talking_phone_pacing", src=3.0, in_place=True)
t_ = walk_path(arian, 12.6, [A0, V(-12.6, 4.6), A_BOARD], speed=1.6, clip_speed=1.3)
stand(arian, t_, 17.4, A_BOARD, -90, "breathing_idle")
stand(arian, 17.4, 20.4, A_BOARD + V(-0.1, 0.0), -125, "pointing", loop=False)
t_ = walk_path(arian, 22.8, [A_BOARD, A_PACE], speed=1.0, clip_speed=0.9)
stand(arian, t_, 45.6, A_PACE, 38, "talking_phone_pacing", src=12.0)
t_ = walk_path(arian, 45.6, [A_PACE, V(-11.8, 1.6), A_DOOR], speed=1.5, clip_speed=1.25)
stand(arian, t_, T_KNOCK0, A_DOOR, -90, "breathing_idle")
k_ = T_KNOCK0
while k_ < T_KNOCK1 - 0.2:                                 # banging in bursts with short pauses (listening)
    burst = min(3.0, T_KNOCK1 - k_)
    stand(arian, k_, k_ + burst, A_DOOR, -90, "punching_bag", src=0.2, loop=True)
    if k_ + burst + 1.2 < T_KNOCK1:
        stand(arian, k_ + burst, k_ + burst + 1.2, A_DOOR, -90, "breathing_idle", src=1.0)
    k_ += burst + 1.2
stand(arian, T_KNOCK1, T_KNOCK1 + 1.2, A_DOOR, -90, "breathing_idle")
t_ = walk_path(arian, T_KNOCK1 + 1.2, [A_DOOR, A_BACK], speed=0.7, name="walking_backwards", clip_speed=0.8)
stand(arian, t_, T_BURST, A_BACK, -100, "nervously_look_around", src=1.0)
stand(arian, T_BURST, T_BURST + 3.5, A_BACK + V(-0.3, 0.2), -110, "terrified", src=6.5)
stand(arian, T_BURST + 3.5, END, A_BACK + V(-0.3, 0.2), -120, "breathing_idle")
print("STAGE motion", round(time.time() - _T0), flush=True)


# ------------------------------------------------------------------ phones in the right hands (bone-parented)
def phone_for(ch, name, flash=False):
    rig = ch.rig
    sc.frame_set(1)
    bpy.context.view_layer.update()
    ph = P.box((0, 0, 0), (0.075, 0.009, 0.15), P.mat(name + " body", (0.05, 0.05, 0.06), 0.3), name, bevel=0.004)
    scr = P.plane((0, -0.0052, 0), (0.066, 0.138), P.emit(name + " glow", (0.75, 0.85, 1.0), 2.0),
                  rot=(math.radians(90), 0, 0), name=name + " screen")
    scr.parent = ph
    ph.parent = rig
    ph.parent_type = "BONE"
    ph.parent_bone = "hand_r"
    ph.matrix_parent_inverse.identity()
    ph.location = (0.0, 0.065, 0.0)            # bone space: hand_r is a 3 cm wrist bone, y along the hand
    ph.rotation_euler = (math.radians(-90), 0, 0)   # the phone's long side along the fingers
    if flash:
        sp = bpy.data.objects.new(name + " flash", bpy.data.lights.new(name + " flash", "SPOT"))
        sc.collection.objects.link(sp)
        sp.parent = ph
        sp.location = (0, 0.0, 0.07)
        sp.rotation_euler = (math.radians(180), 0, 0)  # shines out past the fingertips
        sp.data.energy, sp.data.spot_size, sp.data.spot_blend = 60, math.radians(48), 0.35
        sp.data.color, sp.data.shadow_soft_size = (0.95, 0.97, 1.0), 0.01
        return ph, scr, sp
    return ph, scr, None


k_phone, k_scr, k_flash = phone_for(kian, "Kian phone", flash=True)
a_phone, a_scr, _ = phone_for(arian, "Arian phone")
# Kian's battery dies: the flashlight stutters and goes out
for t, e in ((0, 60), (T("13_kian_battery") - 0.1, 60), (T("13_kian_battery") + 0.4, 25), (T("13_kian_battery") + 0.6, 60),
             (E("13_kian_battery") - 0.2, 40), (E("13_kian_battery"), 8), (E("13_kian_battery") + 0.15, 40),
             (T_DEAD - 0.5, 30), (T_DEAD - 0.2, 0)):
    k_flash.data.energy = e
    k_flash.data.keyframe_insert("energy", frame=max(1, fr(t)))

# ------------------------------------------------------------------ necks
def neck_rig(ch):
    rig = ch.rig
    tgt = P.empty(f"{ch.name} neck target")
    for bone, infl in (("neck_01", 0.4), ("head", 0.9)):
        pb = rig.pose.bones[bone]
        fwd = pb.bone.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0))
        ax = max((("TRACK_X", fwd.x), ("TRACK_NEGATIVE_X", -fwd.x), ("TRACK_Z", fwd.z), ("TRACK_NEGATIVE_Z", -fwd.z)),
                 key=lambda a_: a_[1])[0]
        c = pb.constraints.new("LOCKED_TRACK")
        c.target, c.lock_axis, c.track_axis, c.influence = tgt, "LOCK_Y", ax, infl
    return tgt


def head_pos(ch):
    r = ch.rig
    return (r.matrix_world @ r.pose.bones["head"].matrix).translation + Vector((0, 0, 0.1))


def body_fwd(ch):
    m = ch.rig.matrix_world.to_3x3()
    v = m @ Vector((0, -1, 0))
    v.z = 0
    return v.normalized() if v.length > 1e-4 else Vector((0, -1, 0))


DOOR_PT = V(-XW - 0.1, DOOR_Y, 1.3)
LOOK = {
    "arian": [(0, None), (13.0, V(-XW - 0.2, 4.0, 1.55)), (22.6, None), (46.0, DOOR_PT), (T_KNOCK1 + 1.2, DOOR_PT),
              (T_BURST, V(-XW - 1.5, DOOR_Y, 1.6))],
    "kian": [(0, None), (T("03_kian_smoke") - 0.3, V(4, -12, 2.5)), (E("03_kian_smoke"), None),
             (T("05_kian_blue") - 0.6, V(BLUE_BAY[0], BLUE_BAY[1], 1.4)), (23.0, None),
             (T_COLLAPSE - 0.1, V(-0.5, FALL_BAY[1], 1.6)), (T("09_kian_noway"), None),
             (E("10_arian_knock") - 1.0, V(-XW, DOOR_Y, 1.0)), (T_PULL - 1.6, V(-XW, DOOR_Y + 0.35, 1.0))],
}
NECK = {w: neck_rig(CH[w]) for w in LOOK}
D_PREV = {}
for o in MESHES:
    o.hide_viewport = True
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    for w, tgt in NECK.items():
        ch = CH[w]
        cur = None
        for a_, x in LOOK[w]:
            if t >= a_:
                cur = x
        hp = head_pos(ch)
        bf = body_fwd(ch)
        want = (cur - hp) if cur is not None else bf.copy()
        flat = Vector((want.x, want.y, 0))
        if flat.length < 1e-4:
            flat = bf.copy()
        ang = bf.xy.angle_signed(flat.xy)
        ang = max(-math.radians(75), min(math.radians(75), ang))
        c_, s_ = math.cos(-ang), math.sin(-ang)
        d = Vector((bf.x * c_ - bf.y * s_, bf.x * s_ + bf.y * c_, 0)).normalized()
        d.z = max(-0.5, min(0.4, want.normalized().z)) if cur is not None else 0.0
        dp = D_PREV.get(w)
        d = d if dp is None else dp.lerp(d, 0.25).normalized()
        D_PREV[w] = d
        tgt.location = hp + d * 2.0
        tgt.keyframe_insert("location", frame=f)
print("STAGE necks", round(time.time() - _T0), flush=True)

# ------------------------------------------------------------------ faces: fear + lips on the real voices
LS = lipsync.Voices(fps=FPS)
for a, b, who, text, fn in LINES:
    LS.add(who, os.path.join(HERE, "voices_fit", fn + ".wav"), a)
WORRY = {"kian": [(0, 1.9)], "arian": [(0, 1.5), (T("07_kian_blocked"), 1.9)]}
for w, ch in CH.items():
    sk = ch.body.data.shape_keys
    for f in FR:
        t = tof(f)
        v = 0.0
        for a_, x in WORRY[w]:
            if t >= a_:
                v = x
        lv = LS.level(w, t)
        scream = 0.7 * seg(t, T_COLLAPSE, T_COLLAPSE + 0.3) * (1 - seg(t, T_COLLAPSE + 1.2, T_COLLAPSE + 2.0)) if w == "kian" else 0.0
        st_ = dict(t=t, seed=ch.seed, worry=v, talking=lv if lv > 0.03 else False, zombie=0.0, scream=scream)
        for kname, val in anim.face(st_).items():
            if kname in ch.keys:
                ch._put(sk, f'key_blocks["{kname}"].value', 0, f, max(0.0, min(1.0, val)))
    ch.flush()

# ------------------------------------------------------------------ light flicker, sirens
for f in FR:
    t = tof(f)
    for i, l in enumerate(FIRE_L):
        e = l["e"]
        if i == 4:
            e = 1300 * seg(t, T_COLLAPSE + 0.6, T_COLLAPSE + 2.0)
        fl = 0.78 + 0.12 * math.sin(t * 11.3 + i * 1.7) + 0.1 * math.sin(t * 23.1 + i * 3.1)
        l.data.energy = e * fl * (0.6 + 0.4 * seg(t, 0, 60))
        l.data.keyframe_insert("energy", frame=f)
    for i, l in enumerate(WIN_L):
        l.data.energy = l["e"] * (0.75 + 0.15 * math.sin(t * 9.1 + i) + 0.1 * math.sin(t * 21.7 + 2 * i))
        l.data.keyframe_insert("energy", frame=f)
    for i, l in enumerate(SIREN):
        on = seg(t, T_SIREN, T_SIREN + 2.5)
        ph_ = (t * 2.2 + i * 0.5) % 1.0
        l.data.energy = on * (2500 if ph_ < 0.35 else 150)
        l.data.keyframe_insert("energy", frame=f)

# ------------------------------------------------------------------ cameras
def rig_root(ch):
    r = ch.rig
    return (r.matrix_world @ r.pose.bones["pelvis"].matrix).translation


def cam_new(name, lens):
    c = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    sc.collection.objects.link(c)
    c.rotation_mode = "QUATERNION"
    c.data.sensor_width, c.data.clip_start, c.data.clip_end, c.data.lens = 36, 0.05, 300.0, lens
    return c


# Kian camera: offsets from his hips (world axes), what it looks at; smoothed follow, cuts are hard
CAMK = [  # (t, offset, look-at (fn of hips/head), lens)
    (0.0, V(-1.3, 2.2, 0.55), "head", 30),           # front: the face lit by the screen, fire behind him
    (5.2, V(0.9, -1.9, 0.75), "ahead", 30),          # over the shoulder: the aisle, smoke
    (9.6, V(-1.1, 1.8, 0.45), "head", 32),
    (14.2, V(-0.7, -2.4, 0.8), "ahead", 30),         # follow him to the blue rack
    (19.6, V(-1.6, 1.0, 0.25), "head", 32),          # the blue rack beside him
    (26.0, V(0.55, 1.9, -0.3), "head", 28),          # low, in front: his face as he crawls up the aisle
    (T_COLLAPSE - 1.3, V(0.45, -2.0, -0.35), "ahead_low", 28),   # low, behind: the rack falls in view
    (T_COLLAPSE + 0.9, V(0.85, 1.15, -0.05), "head", 28),   # his face after the fall
    (42.0, V(-0.75, 0.9, -0.1), "head", 30),
    (50.6, V(-2.3, -0.4, 0.25), "head", 28),        # ahead of him, low: he crawls left towards the knocking
    (60.6, V(1.6, 0.6, -0.3), "ahead_left", 28),     # behind him: the red lamp over the door ahead
    (65.0, V(-0.6, 1.4, -0.1), "head", 32),          # battery dying
    (T_PULL - 1.6, V(1.0, 1.3, 0.5), "door", 30),    # the handle
]
CAMA = [  # (t, camera position, look-at, lens)
    (0.0, V(-20.5, 9.5, 2.0), "arian", 26),          # wide: Arian small, the burning warehouse, smoke above
    (5.2, V(-17.6, 10.0, 1.45), "arian_head", 34),   # his face, the burning wall behind him
    (13.0, V(-12.9, 2.2, 1.7), "board", 30),         # over his shoulder at the plan
    (23.0, V(-14.3, 7.2, 1.45), "arian_head", 34),
    (38.6, V(-14.6, 7.0, 1.3), "arian_head", 38),
    (45.6, V(-14.4, 3.4, 1.7), "arian", 30),
    (T_KNOCK0 - 0.6, V(-11.9, -1.7, 1.45), "arian_door", 30),
    (60.6, V(-12.6, 2.7, 1.35), "arian_head", 32),
    (69.0, V(-11.5, -1.6, 1.6), "arian_head", 34),
    (T_KNOCK1 + 1.2, V(-15.0, 3.4, 1.45), "door", 30),   # the closed door, Arian in front of it
    (T_BURST + 3.0, V(-15.6, 3.0, 1.35), "door_low", 32),
]
camK = cam_new("CamK", 30)
camA = cam_new("CamA", 30)
for c_, col, e in ((camK, (1.0, 0.6, 0.35), 12), (camA, (0.75, 0.82, 1.0), 10)):   # soft fill riding on each camera
    fl_ = bpy.data.objects.new(c_.name + " fill", bpy.data.lights.new(c_.name + " fill", "POINT"))
    sc.collection.objects.link(fl_)
    fl_.parent = c_
    fl_.location = (0.25, 0.3, 0.2)
    fl_.data.energy, fl_.data.color, fl_.data.shadow_soft_size = e, col, 0.4
    fl_.data.use_shadow = False
    if c_ is camA:                                  # no fill at the end: the figure in the door stays a silhouette
        for t, e_ in ((0, e), (T_BURST - 0.1, e), (T_BURST + 0.3, 0)):
            fl_.data.energy = e_
            fl_.data.keyframe_insert("energy", frame=max(1, fr(t)))


def cur_shot(lst, t):
    s = lst[0]
    for x in lst:
        if t >= x[0]:
            s = x
    return s


for o in MESHES:
    o.hide_viewport = True
k_prev = {"pos": None, "dir": None, "shot": None}
a_prev = {"dir": None, "shot": None, "q": None}
qk_prev = None
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    # --- CamK
    s = cur_shot(CAMK, t)
    hips = rig_root(kian)
    hp = head_pos(kian)
    bf = body_fwd(kian)
    off = s[1]
    pos = hips + off
    pos.z = max(0.35, pos.z + 0.0)
    if s[2] == "head":
        tgt = hp - Vector((0, 0, 0.12))
    elif s[2] == "ahead":
        tgt = hp + Vector((0, 4.0, -0.4))
    elif s[2] == "ahead_low":
        tgt = hips + Vector((0, 3.5, 0.15))
    elif s[2] == "ahead_left":
        tgt = hips + Vector((-4.0, 0.0, 0.4))
    elif s[2] == "side":
        tgt = hips + Vector((-0.3, 0, 0.05))
    else:
        tgt = V(-XW + 0.05, DOOR_Y + 0.3, 1.05)
    new = s is not k_prev["shot"]
    if not new:
        pos = k_prev["pos"].lerp(pos, 0.12)
    d = (tgt - pos).normalized()
    if not new:
        d = k_prev["dir"].lerp(d, 0.15).normalized()
    k_prev.update(pos=pos, dir=d, shot=s)
    shake = 0.008 + 0.02 * seg(t, T_COLLAPSE, T_COLLAPSE + 0.2) * (1 - seg(t, T_COLLAPSE + 0.6, T_COLLAPSE + 1.6))
    camK.location = pos + Vector((shake * math.sin(t * 13.0), shake * math.cos(t * 9.7), shake * 0.6 * math.sin(t * 17.3)))
    q = d.to_track_quat("-Z", "Y")
    if qk_prev is not None and qk_prev.dot(q) < 0:
        q.negate()
    qk_prev = q
    camK.rotation_quaternion = q
    camK.data.lens = s[3]
    camK.keyframe_insert("location", frame=f)
    camK.keyframe_insert("rotation_quaternion", frame=f)
    camK.data.keyframe_insert("lens", frame=f)
    # --- CamA
    s = cur_shot(CAMA, t)
    ahp = head_pos(arian)
    if s[2] == "arian":
        tgt = rig_root(arian) + Vector((0, 0, 0.35))
    elif s[2] == "arian_head":
        tgt = ahp - Vector((0, 0, 0.1))
    elif s[2] == "board":
        tgt = V(-XW - 0.4, 3.9, 1.5)
    elif s[2] == "arian_door":
        tgt = (ahp + DOOR_PT) / 2
    elif s[2] == "door_low":
        tgt = V(-XW - 1.0, DOOR_Y + 0.2, 1.15)
    else:
        tgt = V(-XW - 0.6, DOOR_Y + 0.4, 1.2)
    pos = s[1].copy()
    push = 0.0
    if s[2] == "door_low":
        push = 0.12 * (t - s[0])                         # slow push in on the figure
    d = (tgt - pos).normalized()
    pos = pos + d * min(push, 1.4)
    if s is a_prev["shot"]:
        d = a_prev["dir"].lerp(d, 0.12).normalized()
    a_prev.update(dir=d, shot=s)
    hand = 0.006
    camA.location = pos + Vector((hand * math.sin(t * 1.7), hand * math.cos(t * 1.3), hand * math.sin(t * 2.1)))
    q = d.to_track_quat("-Z", "Y")
    if a_prev["q"] is not None and a_prev["q"].dot(q) < 0:
        q.negate()
    a_prev["q"] = q
    camA.rotation_quaternion = q
    camA.data.lens = s[3]
    camA.keyframe_insert("location", frame=f)
    camA.keyframe_insert("rotation_quaternion", frame=f)
    camA.data.keyframe_insert("lens", frame=f)
print("STAGE cameras", round(time.time() - _T0), flush=True)
for c in CLIP.values():
    bpy.data.objects.remove(c.arm)

# ------------------------------------------------------------------ render settings, stills, save
for o in SLEEP:
    o.hide_viewport = False
for o in MESHES:
    o.hide_viewport = not o["vis"]
sc.frame_set(1)
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.cycles.volume_bounces = 1
sc.cycles.volume_step_rate = 3.0
sc.cycles.volume_max_steps = 96
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x, sc.render.resolution_y = 540, 600
sc.camera = camK
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    cams = args[args.index("--cam") + 1] if "--cam" in args else "KA"
    for tt in [float(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(fr(tt))
        for cn in cams:
            sc.camera = camK if cn == "K" else camA
            sc.render.resolution_y = 600 if (cn == "K" or tt < T_DEAD) else 960
            sc.render.filepath = os.path.join(HERE, "test", f"{cn}_{tt:06.2f}.png")
            bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "a.blend"))
print("FILM DONE", round(time.time() - _T0), flush=True)
