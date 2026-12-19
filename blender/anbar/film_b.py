"""«انبار آتش‌گرفته» v2 — ONE image: POV of «من» trapped in the burning carton warehouse (style of «۱۲ دقیقه»:
charsys cast from night_bus/people.py, Mixamo motion, POV camera on my head, my phone in my right hand by IK).
آرین is only a voice on the phone. The phone screen (call + battery 5% -> 0%) is drawn in post on the screen corners
this script exports (screen_b.json). Natural 28 mm lens, no fisheye.
    ../cast/bpy.sh film_b.py --still 3,30,40 -> test/B_<t>.png
    ../cast/bpy.sh film_b.py --save          -> b.blend + screen_b.json
"""
import bpy, sys, os, math, random, json
from mathutils import Vector, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
args = sys.argv
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_b.blend"))
import mocap              # noqa: E402
import props as P         # noqa: E402
import anim               # noqa: E402
import cast               # noqa: E402
import lipsync            # noqa: E402
from lines_b import LINES, T, E, FPS  # noqa: E402

sc = bpy.context.scene
sc.render.fps = FPS
END = E("b14_arian_left") + 1.2 + 2.4 + 4.6   # T_OPEN + 4.6 s; the question card (post) runs after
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
T_COLLAPSE = T("b07_me_blocked") - 0.75      # the burning rack falls across my aisle
T_KNOCK0 = E("b10_arian_knock") + 0.4          # Arian bangs on the side door (sound only)
T_PULL = T("b14_arian_left") + 1.0             # I reach the door
T_DEAD = E("b14_arian_left") + 1.2             # my phone dies (0 %)
T_KNOCK1 = T_DEAD + 0.2                        # ... and the knocking stops with it
T_OPEN = T_DEAD + 2.4                          # I push the bar: the door opens
T_SIREN = T_OPEN - 3.0                         # blue/red lights outside
print("BEATS", dict(T_COLLAPSE=T_COLLAPSE, T_KNOCK0=T_KNOCK0, T_PULL=T_PULL, T_DEAD=T_DEAD, T_OPEN=T_OPEN), flush=True)
json.dump(dict(T_COLLAPSE=T_COLLAPSE, T_KNOCK0=T_KNOCK0, T_KNOCK1=T_KNOCK1, T_PULL=T_PULL, T_DEAD=T_DEAD, T_OPEN=T_OPEN,
               END=END), open(os.path.join(HERE, "beats_b.json"), "w"), indent=1)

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
       (62, -2.1, 0.5, 0.07), (74, -2.2, 0.55, 0.08), (END, -2.2, 0.55, 0.08)]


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
for c, (x, y) in (((1.0, 0.05, 0.05), (-19, -2.5)), ((0.1, 0.25, 1.0), (-20, 3.0))):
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
for t, s, d_, x in ((0, 0.01, 0.0, -XW - 0.2), (T_OPEN, 0.01, 0.0, -XW - 0.2), (T_OPEN + 0.9, 1.4, 0.7, -XW - 1.3),
                    (T_OPEN + 3.0, 2.6, 0.5, -XW - 2.0), (END, 3.6, 0.45, -XW - 2.3)):
    puff.scale = (s, s, s * 0.8)
    puff.location = (x, DOOR_Y + 0.2, 0.2 + s * 0.75)
    puff.keyframe_insert("scale", frame=max(1, fr(t)))
    puff.keyframe_insert("location", frame=max(1, fr(t)))
    pd.inputs[1].default_value = d_
    pd.inputs[1].keyframe_insert("default_value", frame=max(1, fr(t)))
    pnz.inputs["W"].default_value = t * 0.5
    pnz.inputs["W"].keyframe_insert("default_value", frame=max(1, fr(t)))
# the door swings open (hinge on -y) when I push the bar
hinge.rotation_mode = "XYZ"
for t, a in ((0, 0), (T_OPEN - 0.05, 0), (T_OPEN + 0.12, -6), (T_OPEN + 0.9, -70), (T_OPEN + 1.6, -96), (T_OPEN + 2.0, -92)):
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

# ------------------------------------------------------------------ me (the only actor) from the cast file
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


me = wrap(RIGS["me"])
for o in me.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == "SUBSURF":
            m.levels, m.render_levels = 0, 1
rig_me = me.rig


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


MESHES = [o for o in me.objects if o.type in ("MESH", "CURVE")]
for o in MESHES:
    o["vis"] = int(not o.hide_viewport)
    o.hide_viewport = True
import time
_T0 = time.time()
SLEEP = [o for o in bpy.data.objects if o.type != "ARMATURE" and not o.hide_viewport and o.parent not in (pivot, hinge)]
for o in SLEEP:
    o.hide_viewport = True

# facing: 0 = +y, 90 = -x, -90 = +x, 180 = -y.  Aisle x = 0, fire at the back (-y), the door at x = -10, y = 0
M0 = V(0.2, -8.6)
M_BLUE = V(0.15, BLUE_BAY[1] + 0.3)
M_STOP = V(0.0, -0.2)                    # the cross aisle: the rack falls 2.7 m ahead of me
M_DOOR = V(-XW + 0.7, DOOR_Y + 0.12)
stand(me, 0.0, 8.4, M0, 165, "terrified", src=0.0, speed=0.9)              # facing the fire at the back
stand(me, 8.4, 14.3, M0, 0, "nervously_look_around", src=0.5, speed=0.9)
t_ = walk_path(me, 14.3, [M0, V(0.35, -7.0), M_BLUE], speed=0.85, clip_speed=0.95)
stand(me, t_, 25.6, M_BLUE, -50, "nervously_look_around", src=2.0, speed=0.8)
crouch_len = path_len([M_BLUE, V(0.15, -2.4), M_STOP])
walk_path(me, 25.6, [M_BLUE, V(0.15, -2.4), M_STOP], speed=crouch_len / (T_COLLAPSE - 25.6 + 0.2), name="sneak_walk",
          clip_speed=1.0, t_stop=T_COLLAPSE + 0.25)
stand(me, T_COLLAPSE + 0.25, 37.8, M_STOP, 0, "pushing_2", loop=False, speed=0.9)      # flinch back from the fall
stand(me, 37.8, 45.5, M_STOP, 15, "kneeling_idle")
stand(me, 45.5, T_KNOCK0 + 0.6, M_STOP, 55, "kneeling_idle", src=1.5)                  # turns to the left
door_len = path_len([M_STOP, V(-1.0, 0.0), V(-6.0, 0.1), M_DOOR])
walk_path(me, T_KNOCK0 + 0.6, [M_STOP, V(-1.0, 0.0), V(-6.0, 0.1), M_DOOR], speed=door_len / (T_PULL - T_KNOCK0 - 0.6),
          name="sneak_walk", clip_speed=1.05, t_stop=T_PULL)
stand(me, T_PULL, T_PULL + 1.3, M_DOOR, 90, "sit_to_stand", loop=False, speed=1.4, src=0.8)
stand(me, T_PULL + 1.3, END, M_DOOR, 90, "breathing_idle", speed=1.3)
print("STAGE motion", round(time.time() - _T0), flush=True)


def all_fcurves(act):
    if getattr(act, "layers", None):
        for lay in act.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    for fc in list(cb.fcurves):
                        yield cb.fcurves, fc
    else:
        for fc in list(act.fcurves):
            yield act.fcurves, fc


FING = [f"{n}_0{i}_r" for n in ("index", "middle", "ring", "pinky") for i in (1, 2, 3)] + ["thumb_02_r", "thumb_03_r"]
act = rig_me.animation_data.action
for coll, fc in all_fcurves(act):
    if any(f'"{n}"' in fc.data_path for n in FING):
        coll.remove(fc)
CURL = float(os.environ.get("CURL", "65"))
PH_OFF = float(os.environ.get("PH_OFF", "0.04"))
PH_SIDE = float(os.environ.get("PH_SIDE", "-0.03"))
THUMB = float(os.environ.get("THUMB", "0.2"))
PH_UP = float(os.environ.get("PH_UP", "0.065"))
for n in FING:
    pb = rig_me.pose.bones[n]
    pb.rotation_mode = "QUATERNION"
    ang = math.radians(CURL * (0.45 if n.startswith("thumb") else (0.8 if n.endswith("01_r") else 1.0)))
    pb.rotation_quaternion = Quaternion((1, 0, 0), ang if "thumb" not in n else -ang * THUMB)


def body_fwd(ch):
    m = ch.rig.matrix_world.to_3x3()
    v = m @ Vector((0, -1, 0))
    v.z = 0
    return v.normalized() if v.length > 1e-4 else Vector((0, -1, 0))


def my_eye():
    hm = rig_me.matrix_world @ rig_me.pose.bones["head"].matrix
    return hm.translation + Vector((0, 0, 0.1)) + body_fwd(me) * 0.1


# ------------------------------------------------------------------ my phone (right hand, IK) + flashlight
glow = P.emit("Phone glow", (0.75, 0.85, 1.0), 2.5)
phone = P.box((0, 0, 0), (0.075, 0.009, 0.15), P.mat("Phone body", (0.05, 0.05, 0.06), 0.3), "My phone", bevel=0.004)
scr = P.plane((0, -0.0052, 0), (0.066, 0.138), glow, rot=(math.radians(90), 0, 0), name="My phone screen")
scr.parent = phone
phone.rotation_mode = "QUATERNION"
flash = bpy.data.objects.new("Phone flash", bpy.data.lights.new("Phone flash", "SPOT"))
sc.collection.objects.link(flash)
flash.parent = phone
flash.location = (0.02, 0.006, 0.06)
flash.rotation_euler = (math.radians(90), 0, 0)          # out of the back of the phone, away from me
flash.data.energy, flash.data.spot_size, flash.data.spot_blend = 70, math.radians(50), 0.35
flash.data.color, flash.data.shadow_soft_size = (0.95, 0.97, 1.0), 0.01
em = glow.node_tree.nodes.get("Emission") or next(n for n in glow.node_tree.nodes if "Strength" in n.inputs)
# the battery dies: flashlight and screen stutter, then black
for t, e, s_ in ((0, 70, 2.5), (T("b13_me_one") - 0.1, 70, 2.5), (T("b13_me_one") + 0.3, 30, 1.6), (T("b13_me_one") + 0.5, 70, 2.5),
                 (T_DEAD - 0.6, 55, 2.2), (T_DEAD - 0.35, 10, 0.8), (T_DEAD - 0.2, 45, 2.0), (T_DEAD, 0, 0.0)):
    flash.data.energy = e * 2.2
    flash.data.keyframe_insert("energy", frame=max(1, fr(t)))
    em.inputs["Strength"].default_value = s_
    em.inputs["Strength"].keyframe_insert("default_value", frame=max(1, fr(t)))

tgt_h = P.empty("Phone hand target")
ik = rig_me.pose.bones["lowerarm_r"].constraints.new("IK")
ik.target, ik.chain_count = tgt_h, 2
# the hand keeps one real grip on the phone all film long (taken from a good frame): its rotation follows the phone
Q_REL = Quaternion((0.79464, 0.52016, -0.31302, -0.00032))
LOC_H = Vector((0.01583, 0.12943, 0.06311))           # the phone's centre in my hand's space
hand_or = P.empty("Hand orient")
hand_or.rotation_mode = "QUATERNION"
cr = rig_me.pose.bones["hand_r"].constraints.new("COPY_ROTATION")
cr.target, cr.target_space, cr.owner_space = hand_or, "WORLD", "WORLD"
tgt_l = P.empty("Left hand target", (-XW + 0.02, DOOR_Y + 0.2, 1.0))
ikl = rig_me.pose.bones["lowerarm_l"].constraints.new("IK")
ikl.target, ikl.chain_count = tgt_l, 2
for t, v in ((0, 0.0), (T_OPEN - 1.3, 0.0), (T_OPEN - 0.5, 1.0), (END, 1.0)):
    ikl.influence = v
    ikl.keyframe_insert("influence", frame=max(1, fr(t)))
for t, x in ((0, -XW + 0.05), (T_OPEN - 0.05, -XW + 0.05), (T_OPEN + 0.9, -XW - 0.45), (END, -XW - 0.5)):
    tgt_l.location = (x, DOOR_Y + 0.2, 1.0)
    tgt_l.keyframe_insert("location", frame=max(1, fr(t)))

# ------------------------------------------------------------------ POV camera: snaps to a target and holds
t_now = [0.0]


def P_(v):
    return lambda: Vector(v)


PHONE_PT = lambda: phone.matrix_world.translation.copy()      # noqa: E731
FIRE_PT = V(0.5, -13.0, 1.9)
CAM = [(0.0, P_(FIRE_PT), 0.3), (1.0, PHONE_PT, 0.35), (3.6, P_(V(3.0, -12.0, 2.4)), 0.25), (6.2, P_(V(-3.5, -12.5, 1.8)), 0.15),
       (8.6, "walk", 0.2), (10.3, P_(V(0.0, -3.5, 5.0)), 0.2), (12.4, "walk", 0.25), (15.8, PHONE_PT, 0.35),
       (17.0, P_(V(-2.0, -4.5, 1.4)), 0.3), (18.0, P_(V(2.0, -5.0, 1.6)), 0.3),
       (T("b05_me_blue") - 0.2, P_(V(BLUE_BAY[0], BLUE_BAY[1] + 1.6, 1.4)), 0.35), (T("b06_arian_down") + 0.2, P_(V(0.4, -3.0, 4.6)), 0.3),
       (25.4, "walk", 0.25), (T_COLLAPSE - 0.7, P_(V(-0.9, FALL_BAY[1], 2.2)), 0.45), (T_COLLAPSE + 0.6, P_(V(-0.2, FALL_BAY[1], 0.6)), 0.3),
       (T("b08_arian_answer") + 0.4, P_(V(0.8, FALL_BAY[1] + 0.6, 1.4)), 0.12),
       (T("b09_me_two") - 0.3, PHONE_PT, 0.4), (T("b10_arian_knock") + 1.0, P_(V(-6.0, 0.1, 1.0)), 0.25),
       (T_KNOCK0 + 0.6, "walk", 0.2), (T("b11_me_hear") + 0.5, P_(V(-XW, DOOR_Y, 2.2)), 0.25), (T("b12_arian_closer"), "walk", 0.2),
       (T("b13_me_one") - 0.3, PHONE_PT, 0.4), (E("b13_me_one") + 0.3, "walk", 0.25),
       (T_PULL - 0.4, P_(V(-XW, DOOR_Y + 0.15, 1.1)), 0.3), (T_DEAD - 0.9, PHONE_PT, 0.45),
       (T_DEAD + 0.8, P_(V(-XW, DOOR_Y + 0.1, 1.4)), 0.25), (T_OPEN + 0.5, P_(V(-20.0, 0.6, 1.5)), 0.12)]
LENS = 28.0
HOLD_SIDE = -0.07                     # phone a little right of centre


def resolve(x):
    return x()


cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.sensor_width, cam.data.clip_start, cam.data.clip_end, cam.data.lens = 36, 0.04, 300.0, LENS
fill = bpy.data.objects.new("Cam fill", bpy.data.lights.new("Cam fill", "POINT"))
sc.collection.objects.link(fill)
fill.parent = cam
fill.location = (0.3, 0.35, 0.25)
fill.data.energy, fill.data.color, fill.data.shadow_soft_size, fill.data.use_shadow = 22, (1.0, 0.6, 0.35), 0.4, False
for o in MESHES:
    o.hide_viewport = True
COUGH = [(a, b) for a, b, who, text, fn in LINES if who == "me"]
d_prev = q_prev = eye_prev = None
for f in FR:
    t = tof(f)
    t_now[0] = t
    sc.frame_set(f)
    eye = my_eye()
    bf = body_fwd(me)
    side = bf.cross(Vector((0, 0, 1)))                 # to my right
    # where my right hand holds the phone: in front, a bit low; nearer and higher when I look at it
    cur, sp = CAM[0][1], CAM[0][2]
    for a_, x, s_ in CAM:
        if t >= a_:
            cur, sp = x, s_
    look_phone = sum(seg(t, a_ - 0.3, a_ + 0.3) * (1 - seg(t, b_ - 0.3, b_ + 0.3))
                     for (a_, x, _), (b_, _, _) in zip(CAM, CAM[1:]) if x is PHONE_PT)
    hf = bf if d_prev is None else Vector((d_prev.x, d_prev.y, 0)).normalized()
    if hf.angle(bf) > math.radians(55):
        hf = bf.lerp(hf, math.radians(55) / hf.angle(bf)).normalized()
    side = hf.cross(Vector((0, 0, 1)))
    hold = eye + hf * (0.38 - 0.03 * look_phone) + Vector((0, 0, -0.2 + 0.05 * look_phone)) + side * -HOLD_SIDE
    drop = seg(t, T_DEAD + 1.0, T_DEAD + 2.0)        # the dead phone goes down: the door in front of me
    hold += Vector((0, 0, -0.42 * drop)) - hf * 0.1 * drop
    tgt_h.location = hold - (hold - eye).normalized() * 0.09
    tgt_h.keyframe_insert("location", frame=f)
    hand_or.rotation_quaternion = (eye - hold).normalized().to_track_quat("-Y", "Z") @ Q_REL
    hand_or.keyframe_insert("rotation_quaternion", frame=f)
    bpy.context.view_layer.update()
    hm = rig_me.matrix_world @ rig_me.pose.bones["hand_r"].matrix
    p = hm @ LOC_H                                    # its back on my palm: the fingers wrap its edge
    phone.location = p
    phone.rotation_quaternion = hm.to_quaternion() @ Q_REL.inverted()
    phone.keyframe_insert("location", frame=f)
    phone.keyframe_insert("rotation_quaternion", frame=f)
    bpy.context.view_layer.update()
    eye = eye if eye_prev is None else eye_prev.lerp(eye, 0.55)
    eye_prev = eye.copy()
    jolt = 0.012 * seg(t, T_COLLAPSE, T_COLLAPSE + 0.15) * (1 - seg(t, T_COLLAPSE + 0.5, T_COLLAPSE + 1.4))
    jolt += 0.004 * sum(seg(t, a_, a_ + 0.2) * (1 - seg(t, b_ - 0.2, b_)) for a_, b_ in COUGH)    # my breath shakes the view
    eye += Vector((jolt * math.sin(t * 37), jolt * math.cos(t * 29), jolt * 0.7 * math.sin(t * 41)))
    if cur == "walk":
        tp = eye + bf * 3.0 + Vector((0, 0, -0.35))
    else:
        tp = resolve(cur)
    want = (tp - eye).normalized()
    d = want if d_prev is None else d_prev.lerp(want, sp).normalized()
    d_prev = d
    cam.location = eye
    q = d.to_track_quat("-Z", "Y")
    if q_prev is not None and q_prev.dot(q) < 0:
        q.negate()
    q_prev = q
    cam.rotation_quaternion = q
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
print("STAGE camera", round(time.time() - _T0), flush=True)

# ------------------------------------------------------------------ me: no head in my own eyes
for o in list(me.objects) + [o_ for o_ in bpy.data.objects if o_.name.startswith("Me ")]:
    if o.type in ("MESH", "CURVE") and o is not me.body and not any(s_ in o.name.lower() for s_ in ("sweater", "trousers", "sneaker")):
        o.hide_render = True
        o["vis"] = 0
_md = me.body.modifiers.new("Hide my head", "MASK")
_md.vertex_group, _md.invert_vertex_group, _md.threshold = "head", True, 0.35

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
for c in CLIP.values():
    bpy.data.objects.remove(c.arm)

# ------------------------------------------------------------------ render settings
for o in SLEEP:
    o.hide_viewport = False
for o in MESHES:
    o.hide_viewport = not o["vis"]
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", "10"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.cycles.volume_bounces = 1
sc.cycles.volume_step_rate = 3.0
sc.cycles.volume_max_steps = 96
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x, sc.render.resolution_y = 540, 960

# ------------------------------------------------------------------ the phone screen's corners on the image, every frame (post draws the UI)
from bpy_extras.object_utils import world_to_camera_view   # noqa: E402
CORN = [Vector((-0.033, -0.0053, 0.069)), Vector((0.033, -0.0053, 0.069)), Vector((0.033, -0.0053, -0.069)),
        Vector((-0.033, -0.0053, -0.069))]                    # TL, TR, BR, BL seen from the screen side
SCR = {}
for f in FR:
    sc.frame_set(f)
    mw = phone.matrix_world
    pts = []
    for c in CORN:
        v = world_to_camera_view(sc, cam, mw @ c)
        pts.append((round(v.x, 5), round(1 - v.y, 5), round(v.z, 4)))
    SCR[f] = pts
json.dump(SCR, open(os.path.join(HERE, "screen_b.json"), "w"))
sc.frame_set(1)
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for tt in [float(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(fr(tt))
        sc.render.filepath = os.path.join(HERE, "test", f"B_{tt:06.2f}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "b.blend"))
print("FILM DONE", round(time.time() - _T0), flush=True)
