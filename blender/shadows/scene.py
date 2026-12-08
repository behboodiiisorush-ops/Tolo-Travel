"""«سایه‌ها» (lines.py): POV through Arian on the roof of a one-storey building, in the «مدرسه‌ی گروگان‌ها» look
(hostage_school: the wagon puppets in Cycles toon, the camera in Arian's head, fisheye in post).
Lena calls from the empty yard; black shadow-figures walk in from every side; I throw her the rope, she climbs,
a shadow grabs her foot, I pull her up... the yard is empty — and the rope still hangs down. A shadow climbs it.
World: the yard is z = 0, the building x -4..4, y 0..6, roof z = 3; I stand at the front edge (y = 0) facing -y.
    ../cast/bpy.sh scene.py --still 40,200,...   -> test/s_XXXX.png
    ../cast/bpy.sh scene.py --save               -> shadows.blend (render.py renders from it)
"""
import bpy, sys, os, math, random, json, time
from mathutils import Vector, Matrix, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
for p in (HERE, os.path.join(ROOT, "hostage_school"), os.path.join(ROOT, "hostage_school", "ep3"),
          os.path.join(ROOT, "cast"), os.path.join(ROOT, "studio"), os.path.join(ROOT, "puppets")):
    sys.path.insert(0, p)
bpy.ops.wm.read_factory_settings(use_empty=True)
import hs_cast as HC      # noqa: E402
import puppets as PP      # noqa: E402
import characters as C    # noqa: E402
import mocap, lipsync     # noqa: E402
import props as P         # noqa: E402
import cast               # noqa: E402
from reach import reach   # noqa: E402
from lines import LINES, END, FPS, fr, T, E  # noqa: E402

cast.STYLE = cast.CARTOON
N = int(END * FPS)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
MOC = os.path.join(ROOT, "mocap")
ROOF = 3.0
rnd = random.Random(5)
_T0 = time.time()


def stamp(what):
    print(f"[{(time.time() - _T0) / 60:5.1f} min] {what}", flush=True)


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def fcurves(o):
    ad = o.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "layers") and act.layers:
        return [fc for st in act.layers[0].strips for cb in st.channelbags for fc in cb.fcurves]
    return list(act.fcurves)


def interp(o, kind):
    for fc in fcurves(o):
        for kp in fc.keyframe_points:
            kp.interpolation = kind


def visible(o, keys):
    for t, v in keys:
        o.hide_render = not v
        o.keyframe_insert("hide_render", frame=max(1, fr(t)))
    interp(o, "CONSTANT")


_M = {}


def M(name, rgb, glow=0.12):
    if name not in _M:
        _M[name] = PP.toon_mat("set " + name, rgb, glow)
    return _M[name]


def box(loc, size, rgb, name="Set", glow=0.1):
    return P.box(loc, size, M(name, rgb, glow) if isinstance(rgb, tuple) else rgb, name)


def emit_mat(name, rgb, strength):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*rgb, 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


# ------------------------------------------------------------------ the set: an empty school yard at dusk
box((0, -8, -0.05), (60, 60, 0.1), (0.46, 0.48, 0.52), "Yard concrete", 0.12)
for x in range(-24, 25, 4):                                    # paving joints
    box((x, -8, 0.003), (0.04, 60, 0.004), (0.36, 0.38, 0.42), "Joint")
for y in range(-34, 18, 4):
    box((0, y, 0.003), (60, 0.04, 0.004), (0.36, 0.38, 0.42), "Joint")
for x0, x1 in ((-7.5, -3.0), (3.0, 7.5)):                       # painted court lines
    box(((x0 + x1) / 2, -11.0, 0.006), (x1 - x0, 0.08, 0.004), (0.86, 0.84, 0.7), "Court line", 0.25)
box((0, -11.0, 0.006), (0.08, 9.0, 0.004), (0.86, 0.84, 0.7), "Court line", 0.25)
# the building: one storey, flat roof
WALL = (0.82, 0.76, 0.62)
box((0, 3.0, ROOF / 2), (8.0, 6.0, ROOF), WALL, "Building wall", 0.14)
box((0, 3.0, ROOF + 0.03), (8.1, 6.1, 0.06), (0.38, 0.38, 0.41), "Roof", 0.1)
for x, y, sx, sy in ((0, 6.0, 8.1, 0.16), (-4.0, 3.0, 0.16, 6.1), (4.0, 3.0, 0.16, 6.1),
                     (-2.4, 0.0, 3.3, 0.16), (2.6, 0.0, 2.9, 0.16)):     # low lip, open where the rope goes over
    box((x, y, ROOF + 0.1), (sx, sy, 0.14), (0.56, 0.54, 0.5), "Roof lip", 0.12)
box((-2.4, -0.02, 1.05), (1.1, 0.08, 2.1), (0.3, 0.36, 0.48), "Door", 0.1)
box((-2.4, -0.05, 2.35), (0.3, 0.1, 0.16), (1.0, 0.85, 0.55), "Door lamp", 1.6)
for x in (1.6, 3.2):
    box((x, -0.02, 1.7), (1.0, 0.06, 0.8), (0.16, 0.2, 0.3), "Window", 0.2)
box((-1.8, 3.6, ROOF + 0.45), (1.2, 0.8, 0.9), (0.72, 0.74, 0.76), "AC unit", 0.14)
P.cyl((-2.6, 4.6, ROOF), (-2.6, 4.6, ROOF + 1.6), 0.03, M("pipe", (0.3, 0.3, 0.32)), "Antenna")
ANCHOR = Vector((0.6, 1.7, ROOF))
P.cyl(ANCHOR, ANCHOR + Vector((0, 0, 0.55)), 0.06, M("pipe", (0.3, 0.3, 0.32)), "Vent pipe")
# yard: walls, a gate, trees, lamps
FENCE = (0.6, 0.56, 0.52)
for x, y, sx, sy in ((-9.5, -22.0, 13.0, 0.3), (9.5, -22.0, 13.0, 0.3), (-16.0, -9.0, 0.3, 26.0), (16.0, -9.0, 0.3, 26.0)):
    box((x, y, 1.0), (sx, sy, 2.0), FENCE, "Yard wall", 0.1)
for x in (-3.0, 3.0):
    box((x, -22.0, 1.3), (0.5, 0.5, 2.6), (0.5, 0.47, 0.44), "Gate post", 0.1)
for i in range(9):                                             # the open gate bars, swung inwards
    x = -2.7 + i * 0.3
    P.cyl((x, -21.5, 0.05), (x, -21.5, 2.0), 0.02, M("gate", (0.2, 0.22, 0.25)), "Gate bar")
for x, y, s in ((-12.0, -10.0, 1.0), (-13.0, -16.5, 1.2), (-11.0, -3.5, 0.9), (12.5, -12.0, 1.1), (13.0, -4.0, 0.95),
                (-6.5, -19.0, 0.8), (7.0, -19.5, 0.9)):
    P.cyl((x, y, 0), (x, y, 2.4 * s), 0.18 * s, M("trunk", (0.32, 0.22, 0.14)), "Trunk")
    for k in range(3):
        P.sphere((x + rnd.uniform(-0.5, 0.5) * s, y + rnd.uniform(-0.5, 0.5) * s, (2.9 + 0.5 * k) * s),
                 (1.3 - 0.25 * k) * s, M("crown", (0.14, 0.3, 0.2), 0.08), "Crown")
for x, y in ((-6.0, -9.0), (7.0, -14.0)):
    P.cyl((x, y, 0), (x, y, 4.2), 0.06, M("pole", (0.22, 0.22, 0.24)), "Lamp pole")
    box((x, y, 4.25), (0.5, 0.26, 0.12), (1.0, 0.86, 0.6), "Lamp head", 2.0)
# far town silhouettes beyond the walls
for i in range(16):
    a = -math.pi * 0.95 + i * (math.pi * 0.9 / 15)
    r = 55 + rnd.uniform(-5, 10)
    h = rnd.uniform(6, 16)
    box((r * math.cos(a), -8 + r * math.sin(a), h / 2), (rnd.uniform(6, 12), 6, h), (0.16, 0.17, 0.25), "Far block", 0.1)
stamp("set done")

# ------------------------------------------------------------------ light: blue dusk, warm yard lamps
w = bpy.data.worlds.new("Dusk")
sc.world = w
wn = w.node_tree
bg = wn.nodes.get("Background") or wn.nodes.new("ShaderNodeBackground")
tc = wn.nodes.new("ShaderNodeTexCoord")
sep = wn.nodes.new("ShaderNodeSeparateXYZ")
ramp = wn.nodes.new("ShaderNodeValToRGB")
wn.links.new(tc.outputs["Generated"], sep.inputs[0])
wn.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
el = ramp.color_ramp.elements
el[0].position, el[0].color = 0.5, (0.11, 0.07, 0.13, 1)
el[1].position, el[1].color = 0.6, (0.015, 0.02, 0.05, 1)
wn.links.new(ramp.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.9
moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
sc.collection.objects.link(moon)
moon.data.energy, moon.data.color = 1.6, (0.62, 0.7, 1.0)
moon.rotation_euler = (math.radians(52), 0, math.radians(200))
for x, y in ((-6.0, -9.0), (7.0, -14.0)):
    lt = bpy.data.objects.new("Yard lamp", bpy.data.lights.new("Yard lamp", "POINT"))
    sc.collection.objects.link(lt)
    lt.location = (x, y, 4.0)
    lt.data.energy, lt.data.color, lt.data.shadow_soft_size = 900, (1.0, 0.78, 0.5), 0.3
dl = bpy.data.objects.new("Door light", bpy.data.lights.new("Door light", "POINT"))
sc.collection.objects.link(dl)
dl.location = (-2.4, -0.4, 2.3)
dl.data.energy, dl.data.color = 160, (1.0, 0.8, 0.5)
fill = P.area_light((0.5, -6.0, 9.0), (0.5, -3.0, 0.0), 500, 10.0, (0.55, 0.62, 0.95), name="Sky fill")
roof_fill = P.area_light((0.0, 2.5, ROOF + 4.0), (0.0, 1.5, ROOF), 120, 4.0, (0.6, 0.66, 0.95), name="Roof fill")

# ------------------------------------------------------------------ the cast
PP.CAST["lena"] = dict(fa="لنا", desc="Lena, 8, brown hair in a bun, light-blue sweater, purple trousers, pink flats",
                       gender=0.0, age=0.17, height=0.3, weight=0.45, skin=(0.95, 0.78, 0.64), hair=("bun", (0.3, 0.16, 0.08)),
                       clothes={"mindfront_knitted_sweater_02": (0.4, 0.68, 0.92), "toigo_wool_pants": (0.5, 0.25, 0.6),
                                "elvs_flatshoe_plain1": (0.92, 0.42, 0.6)})
C.SHEET["pp_lena"] = PP.CAST["lena"]
CH = {"arian": HC.spawn("arian"), "lena": PP.spawn("lena")}
SHADOW_KEYS = ["a1", "a2", "a3", "a4", "a5", "a6", "leader"]
for i, k in enumerate(SHADOW_KEYS):
    CH[f"s{i}"] = HC.spawn(k, name=f"Shadow {i}")
CH["climber"] = HC.spawn("a2", name="Shadow climber")
SHADOWS = [f"s{i}" for i in range(len(SHADOW_KEYS))]
stamp("characters spawned")
SLEEP = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_viewport and not o.animation_data]
for o in SLEEP:
    o.hide_viewport = True
CLIP = {}


def clip(n):
    if n not in CLIP:
        CLIP[n] = mocap.load(os.path.join(MOC, n + ".fbx"))
    return CLIP[n]


def heading(a, b):
    return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))


def hold(who, name, t0, t1, pos, facing, **kw):
    mocap.apply(CH[who], clip(name), start=fr(t0), length=max(1, fr(t1) - fr(t0)), offset=tuple(pos), facing=facing, **kw)


def move(who, clipname, t0, t1, a, b, z=0.0, speed=1.0, blend=4, face=None):
    a, b = Vector(a[:2]), Vector(b[:2])
    hd = heading(a, b) if face is None else face
    dur = t1 - t0

    def place(i):
        u = min(1.0, (i / FPS) / dur)
        u = u * u * (3 - 2 * u)
        p = a.lerp(b, u)
        return (p.x, p.y, z), hd
    mocap.apply(CH[who], clip(clipname), start=fr(t0), length=max(1, fr(t1) - fr(t0)), in_place=True, loop=True,
                place=place, blend=blend, speed=speed)


def pelvis(who, t):
    sc.frame_set(fr(t))
    r = CH[who].rig
    return r.matrix_world @ r.pose.bones["pelvis"].head


def bone_w(who, b, f):
    sc.frame_set(f)
    r = CH[who].rig
    return (r.matrix_world @ r.pose.bones[b].matrix).translation.copy()


# me: standing at the front edge of the roof, facing the yard
ME = (0.15, 0.62, ROOF)
hold("arian", "breathing_idle", 0.0, END, ME, 180.0, loop=True)

# Lena: in the yard, calls, sees them, runs to the wall
L0, L1, LW = (0.5, -8.0, 0), (0.5, -6.2, 0), (0.6, -0.45, 0)
hold("lena", "nervously_look_around", 0.0, 8.4, L0, 0.0, loop=True)
move("lena", "walking", 8.4, 9.4, L0, L1, speed=1.5)
hold("lena", "terrified", 9.4, 12.7, L1, 0.0, blend=6, loop=True)
move("lena", "walking", 12.7, 14.9, L1, LW, speed=1.9)
hold("lena", "nervously_look_around", 14.9, 18.3, LW, 0.0, blend=6, loop=True)
# the rope climb: the first part of the ledge climb, almost frozen, while she pulls herself up the rope;
# then the real climb over the lip onto the roof. The heights come from the clip itself (measured).
T_ROPE, T_STALL0, T_STALL1, T_TOP, T_UP_END = 18.3, 21.0, 23.0, 25.2, 28.6
hold("lena", "climbing_to_top", T_TOP, T_UP_END, (LW[0], LW[1], 0.0), 0.0, src_from=0.9)
# (the clip starts standing at the foot of the ledge: its last frame stands on top, `RISE_FULL` higher)
hold("lena", "climbing_to_top", T_TOP - 3.0, T_TOP, (LW[0], LW[1], 0.0), 0.0)
p_start = pelvis("lena", T_TOP - 3.0)
p_end = pelvis("lena", T_UP_END)
RISE_FULL = p_end.z - p_start.z
ZC = ROOF - RISE_FULL                       # the clip's ground: its top lands on the roof
hold("lena", "nervously_look_around", 14.9, 18.3, LW, 0.0, blend=6, loop=True)
hold("lena", "climbing_to_top", T_TOP, T_UP_END, (LW[0], LW[1], ZC), 0.0, src_from=0.9, blend=6)
d_rope = pelvis("lena", T_TOP).z - ZC       # pelvis above the clip ground at src 0.9
stand_pz = pelvis("lena", 14.0).z            # standing pelvis height (ground 0)


def rope_z(t):
    """the clip-ground height while she pulls herself up the rope (a stall when the shadow has her foot)"""
    z0 = stand_pz - d_rope                  # her feet just off the ground
    za = z0 + (ZC - z0) * 0.42
    if t < T_STALL0:
        return z0 + (za - z0) * seg(t, T_ROPE + 0.4, T_STALL0)
    if t < T_STALL1:
        return za - 0.12 * math.sin(math.pi * seg(t, T_STALL0 + 0.2, T_STALL0 + 1.2)) + 0.04 * math.sin(t * 9)
    return za + (ZC - za) * seg(t, T_STALL1, T_TOP)


def rope_place(i):
    t = T_ROPE + i / FPS
    return (LW[0], LW[1], rope_z(t)), 0.0


mocap.apply(CH["lena"], clip("climbing_to_top"), start=fr(T_ROPE), length=fr(T_TOP) - fr(T_ROPE), src_from=0.55,
            speed=0.05, in_place=True, place=rope_place, blend=6)
T_SLIP = 26.0                                # her foot slips off the wall: she hangs from my hands alone


def hang_place(i):
    t = T_TOP + i / FPS
    if t < T_SLIP:                           # my pull: up a little
        z = ZC + 0.12 * seg(t, T_TOP, T_SLIP - 0.1)
    else:                                    # the drop, then dangling, a slow swing
        z = ZC + 0.12 - 0.42 * seg(t, T_SLIP, T_SLIP + 0.22) + 0.05 * math.exp(-(t - T_SLIP - 0.22) / 0.4) * \
            math.sin((t - T_SLIP) * 14) * (t > T_SLIP + 0.22)
    sway = 0.05 * math.sin(t * 2.1) * seg(t, T_SLIP, T_SLIP + 1.0)
    return (LW[0] + sway, LW[1] - 0.06 * seg(t, T_SLIP, T_SLIP + 0.3), z), 6.0 * math.sin(t * 1.7) * seg(t, T_SLIP, T_SLIP + 1.0)


mocap.apply(CH["lena"], clip("climbing_to_top"), start=fr(T_TOP), length=fr(END) - fr(T_TOP) + 1, src_from=0.9,
            speed=0.03, in_place=True, place=hang_place, blend=4)
print("LENA rise", round(RISE_FULL, 2), "ZC", round(ZC, 2))
stamp("lena done")

# the shadows: from the gate, the trees, the corners — all walking at her; at the wall they claw up at her
GOAL = Vector((LW[0], LW[1] - 0.2))
PATHS = [   # start, end, t_start, t_arrive
    ((-13.5, -5.0), (-0.2, -1.3), 7.0, 19.6),
    ((-10.0, -19.0), (-1.0, -2.1), 7.6, 20.2),
    ((-1.5, -23.5), (0.3, -2.3), 8.2, 20.6),
    ((9.0, -20.5), (1.4, -2.0), 7.4, 20.0),
    ((14.0, -6.5), (1.5, -1.2), 7.0, 19.8),
    ((-9.0, -0.9), (-0.7, -0.9), 10.5, 20.4),
    ((9.5, -1.0), (2.0, -0.7), 10.8, 20.8),
]
SHOW = []
for k, (a, b, t0, t1) in zip(SHADOWS, PATHS):
    move(k, "zombie_walk", t0, t1, a, b, speed=1.25)
    hold(k, "zombie_attack", t1, END, (b[0], b[1], 0.0), heading(b, GOAL), blend=6, loop=True,
         src_from=rnd.uniform(0, 2.0))
    SHOW.append((k, t0))
stamp("shadows walking")
# the shadow behind me: it climbs up over the BACK edge of the roof (I see it come over), stands, walks at my back
T_BEHIND = 27.2
BACK_X = -0.5
hold("climber", "climbing_to_top", T_BEHIND, T_BEHIND + 3.9, (BACK_X, 6.45, 0.0), 180.0)
_c0 = pelvis("climber", T_BEHIND)
_c1 = pelvis("climber", T_BEHIND + 3.9)
CZB = ROOF - (_c1.z - _c0.z)                     # its ledge = the roof
hold("climber", "climbing_to_top", T_BEHIND, T_BEHIND + 3.9, (BACK_X, 6.45, CZB), 180.0)
_cr = CH["climber"].rig                          # (mocap keys the rig's place only on the first frame: hold it to the end)
_cr.keyframe_insert("location", frame=fr(T_BEHIND + 3.9) - 1)
_cr.keyframe_insert("rotation_euler", frame=fr(T_BEHIND + 3.9) - 1)
_up = pelvis("climber", T_BEHIND + 3.9)
UP_XY = (_up.x, _up.y)
print("CLIMBER up at", tuple(round(v, 2) for v in _up), "CZB", round(CZB, 2), "c0", round(_c0.z, 2), "c1", round(_c1.z, 2))
BEHIND_PATH = (UP_XY, (0.1, 1.3))
move("climber", "zombie_walk", T_BEHIND + 3.9, END - 1.2, BEHIND_PATH[0], BEHIND_PATH[1], z=ROOF, speed=0.8, blend=8)
hold("climber", "zombie_attack", END - 1.2, END + 0.1, (BEHIND_PATH[1][0], BEHIND_PATH[1][1], ROOF),
     heading(BEHIND_PATH[1], ME), blend=6)
hold("climber", "zombie_idle", 0.0, T_BEHIND - 0.05, (30, 30, 0), 0.0, loop=True)


def behind_target(f):
    """the back edge until its head comes over, then its head"""
    h = head_w("climber", f, 0.0)
    edge = Vector((BACK_X, 6.0, ROOF + 0.35))
    return edge.lerp(h, seg(h.z, ROOF + 0.1, ROOF + 0.9))


# my right arm: down to the rope coil, the throw; later down to Lena's hand and pull
COIL = Vector((-0.38, 0.95, ROOF + 0.08))


def wgt(a, b, c, d):
    return lambda f: seg((f - 1) / FPS, a, b) * (1 - seg((f - 1) / FPS, c, d))


reach(CH["arian"].rig, "r", fr(15.2), fr(16.7),
      lambda f: COIL if (f - 1) / FPS < 16.15 else Vector((0.55, -1.6, ROOF + 0.9)), wgt(15.2, 15.7, 16.45, 16.7))
reach(CH["arian"].rig, "r", fr(23.7), fr(END), lambda f: bone_w("lena", "hand_r", f), wgt(23.7, 24.6, 99, 100))
reach(CH["arian"].rig, "l", fr(24.6), fr(END), lambda f: bone_w("lena", "hand_l", f), wgt(24.6, 25.4, 99, 100))
# a shadow's hand on her foot
reach(CH["s0"].rig, "r", fr(20.6), fr(23.2), lambda f: bone_w("lena", "foot_l", f), wgt(20.6, 21.0, 22.7, 23.2))
reach(CH["s5"].rig, "l", fr(21.0), fr(24.5), lambda f: bone_w("lena", "foot_r", f) + Vector((0, 0, -0.15)),
      wgt(21.0, 21.6, 23.6, 24.5))
stamp("reaches done")

# hide my head: the camera sits there
arig = CH["arian"].rig
hb = arig.pose.bones["head"]
hb.scale = (0.001, 0.001, 0.001)
hb.keyframe_insert("scale", frame=1)
nb = arig.pose.bones["neck_01"]
nb.scale = (0.2, 0.2, 0.2)
nb.keyframe_insert("scale", frame=1)

# ------------------------------------------------------------------ the rope
ROPE_M = M("rope", (0.78, 0.6, 0.34), 0.2)
coil = []
for k in range(5):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.2 - 0.012 * k, minor_radius=0.022,
                                     location=(COIL.x, COIL.y, ROOF + 0.07 + 0.035 * k))
    o = bpy.context.object
    o.name = "Rope coil"
    o.data.materials.append(ROPE_M)
    coil.append(o)
lead = P.cyl(ANCHOR + Vector((0, 0, 0.3)), COIL + Vector((0.15, 0.05, 0.05)), 0.022, ROPE_M, "Rope to coil")
over = P.cyl(ANCHOR + Vector((0, 0, 0.3)), Vector((LW[0], 0.0, ROOF + 0.08)), 0.022, ROPE_M, "Rope over the edge")
T_THROW = 16.35
_D = ROOF + 0.03
bpy.ops.mesh.primitive_cylinder_add(radius=0.024, depth=_D, vertices=12, location=(LW[0], -0.06, ROOF + 0.08))
hang = bpy.context.object
hang.name = "Rope hanging"
hang.data.transform(Matrix.Translation(Vector((0, 0, -_D / 2))))     # origin at the top, the rope hangs down
hang.data.materials.append(ROPE_M)
bpy.ops.object.shade_smooth()
for o in coil + [lead]:
    visible(o, [(0, True), (T_THROW, False)])
for o in (over, hang):
    visible(o, [(0, False), (T_THROW, True)])
hang.rotation_mode = "XYZ"
for t, s in ((T_THROW, 0.05), (T_THROW + 0.5, 1.0)):
    hang.scale = (1, 1, s)
    hang.keyframe_insert("scale", frame=fr(t))
for t in [T_THROW + 0.5 + 0.1 * i for i in range(14)]:   # swing; later tugged
    a = 0.08 * math.exp(-(t - T_THROW - 0.5) / 0.6) if t < 30 else 0.035 * math.sin(t * 13) * seg(t, 35.6, 36.4)
    hang.rotation_euler = (a * math.sin(t * 11), a, 0)
    hang.keyframe_insert("rotation_euler", frame=fr(t))
hang.rotation_euler = (0, 0, 0)
hang.keyframe_insert("rotation_euler", frame=fr(T_THROW + 2.0))
hang.keyframe_insert("rotation_euler", frame=fr(35.5))

# ------------------------------------------------------------------ the POV camera: my eyes
HEADS = {}


def head_w(who, f, dz=0.08):
    h = HEADS.get(who, {}).get(f)
    if h is None:
        sc.frame_set(f)
        r = CH[who].rig
        h = (r.matrix_world @ r.pose.bones["head"].matrix).translation.copy()
    return h + Vector((0, 0, dz))


def hd(who, dz=0.08):
    return lambda f: head_w(who, f, dz)


def at(p):
    return lambda f: Vector(p)


def mid_shadows(names):
    return lambda f: sum((head_w(k, f, -0.2) for k in names), Vector()) / len(names)


LOOK = [   # (t, target(f), turn seconds)
    (0.0, lambda f: Vector((0.5, -14.0, 1.2)), 0.0),            # the yard from the roof
    (0.8, hd("lena"), 0.8),                                     # her, small, down there
    (6.9, mid_shadows(["s0", "s4"]), 0.9),                      # something at the left wall...
    (8.2, hd("lena"), 0.5),
    (9.7, mid_shadows(["s1", "s2", "s3"]), 0.7),                # ...the gate, the trees: from every side
    (10.9, mid_shadows(["s4", "s6"]), 0.6),
    (12.0, hd("lena"), 0.4),
    (15.1, at(COIL), 0.5),                                      # the rope at my feet
    (16.3, lambda f: Vector((LW[0], LW[1] - 0.3, 0.6)), 0.3),   # down the wall: the rope falls to her
    (17.8, hd("lena"), 0.6),
    (19.4, mid_shadows(["s0", "s1", "s5"]), 0.6),               # they are at the wall
    (20.6, lambda f: bone_w("lena", "foot_l", f), 0.4),         # her foot — the hand
    (23.0, hd("lena"), 0.4),
    (27.3, behind_target, 1.1),                                 # a sound behind me: I turn slowly over my shoulder...
    (31.4, hd("lena"), 0.45),                                   # ...it is on the roof. Back to her, hanging
    (33.0, hd("climber"), 0.4),                                 # it walks at me
    (34.4, hd("lena"), 0.3),
    (35.1, hd("climber"), 0.3),                                 # right behind me
]
MANUAL = [   # (t, eye, target) while I am off my feet; my body is hidden then
    (28.6, None, None),
    (29.2, Vector((-0.45, 1.5, ROOF + 0.32)), Vector((-0.3, 4.0, ROOF + 6.0))),     # on my back: the sky
    (30.3, Vector((-0.45, 1.5, ROOF + 0.32)), Vector((-0.3, 4.2, ROOF + 6.0))),
    (31.1, Vector((-0.5, 1.4, ROOF + 0.85)), None),                                # sitting up: Lena on the crate
    (32.8, Vector((-0.5, 1.4, ROOF + 0.85)), None),
    (34.0, None, None),                                                            # back on my feet at the edge
]
T_FALL, T_BACK = 999.0, 999.0             # (no fall in this cut: I never leave the edge)
LOOK2 = [
    (34.0, lambda f: Vector((0.4, -6.5, 0.2)), 0.8),            # the yard: empty
    (35.6, lambda f: Vector((LW[0], -0.12, 1.3)), 0.8),         # the rope down the wall, moving
    (39.3, hd("climber", 0.0), 1.0),                            # ...its head comes up over the edge, at me
]
ZOOM = [(0.0, 22.0), (28.4, 22.0), (30.6, 32.0), (31.3, 22.0), (34.8, 22.0), (END, 28.0)]


def turn(d0, d1, u):
    """a head turn: yaw and pitch move separately (a big turn goes over my right shoulder, never through my feet)"""
    y0, y1 = math.atan2(d0.y, d0.x), math.atan2(d1.y, d1.x)
    dy = (y1 - y0 + math.pi) % (2 * math.pi) - math.pi
    if dy > math.radians(150):
        dy -= 2 * math.pi                          # facing -y, my right shoulder is towards -x: the long way round
    p0, p1 = math.asin(max(-1, min(1, d0.z))), math.asin(max(-1, min(1, d1.z)))
    yw = y0 + dy * u
    pt = p0 + (p1 - p0) * u + 0.25 * math.sin(math.pi * u) * (abs(dy) > math.radians(100))   # the head lifts as it turns
    return Vector((math.cos(pt) * math.cos(yw), math.cos(pt) * math.sin(yw), math.sin(pt)))


def lens_at(t):
    for (a, la), (b, lb) in zip(ZOOM, ZOOM[1:]):
        if a <= t <= b:
            return la + (lb - la) * seg(t, a, b)
    return ZOOM[-1][1]


def shake(t):
    sx = sy = 0.0
    for t0, amp in ((T_THROW, 0.01), (21.0, 0.012), (T_SLIP, 0.035), (28.0, 0.01), (35.1, 0.015)):
        if t0 <= t <= t0 + 1.0:
            a = amp * math.exp(-(t - t0) / 0.3)
            sx += a * math.sin(37 * t)
            sy += a * 0.7 * math.sin(29 * t)
    breath = 0.004 * math.sin(t * 2.6)
    return sx + breath, sy


cam = bpy.data.objects.new("Cam POV", bpy.data.cameras.new("Cam POV"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_start = 0.03
cam.data.clip_end = 500.0
cam.data.sensor_width = 36
cam.rotation_mode = "QUATERNION"
_r = random.Random(7)
eye_s = d_s = None
EYES = {}
for f in range(1, N + 1):
    t = (f - 1) / FPS
    sc.frame_set(f)
    for w_, c_ in CH.items():
        HEADS.setdefault(w_, {})[f] = (c_.rig.matrix_world @ c_.rig.pose.bones["head"].matrix).translation.copy()
    hw = (arig.matrix_world @ hb.matrix).translation
    lena_h = HEADS["lena"][f] + Vector((0, 0, 0.08))
    if t < T_FALL or t >= T_BACK:
        L = LOOK if t < T_FALL else LOOK2
        k = max(i for i, l in enumerate(L) if l[0] <= t)
        tgt = L[k][1](f)
        if k > 0 and L[k][2] > 0:
            d0 = (L[k - 1][1](f) - hw).normalized()
            d1 = (tgt - hw).normalized()
            d = turn(d0, d1, seg(t, L[k][0], L[k][0] + L[k][2]))
        else:
            d = (tgt - hw).normalized()
        if T_TOP - 0.4 <= t < 27.4:                        # pulling her up: her face, close
            d = (lena_h - hw).normalized()
        fwd = Vector((d.x, d.y, 0)).normalized()
        lean = seg(-d.z, 0.25, 0.75) * (0.0 if T_TOP - 0.6 <= t < T_FALL else 1.0)
        eye = hw + Vector((0, 0, 0.07 - 0.18 * lean)) + fwd * (0.09 + 0.5 * lean)
    else:
        k = max(i for i, m in enumerate(MANUAL) if m[0] <= t)
        a_, b_ = MANUAL[k], MANUAL[min(k + 1, len(MANUAL) - 1)]
        ea = a_[1] if a_[1] is not None else eye_s
        eb = b_[1] if b_[1] is not None else (Vector(ME) + Vector((0, 0, 1.55)))
        u = seg(t, a_[0], b_[0]) if b_[0] > a_[0] else 1.0
        eye = ea.lerp(eb, u)
        ta = a_[2] if a_[2] is not None else lena_h
        tb = b_[2] if b_[2] is not None else (lena_h if b_[0] < T_BACK else Vector((0.4, -6.5, 0.2)))
        d = ((ta - eye).normalized()).lerp((tb - eye).normalized(), u).normalized()
    eye_s = eye if eye_s is None else eye_s.lerp(eye, 0.5)
    EYES[f] = eye_s.copy()
    d_s = d if d_s is None else d_s.lerp(d, 0.55).normalized()
    q = d_s.to_track_quat("-Z", "Y")
    sx, sy = shake(t)
    q.rotate(Matrix.Rotation(sx + 0.0012 * _r.uniform(-1, 1), 4, "X"))
    q.rotate(Matrix.Rotation(sy, 4, "Z"))
    cam.location = eye_s
    cam.rotation_quaternion = q
    cam.data.lens = lens_at(t)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
for o in (cam, cam.data):
    interp(o, "LINEAR")
stamp("camera done")

# ------------------------------------------------------------------ Lena's face: lips on her voice, eyes on me / on them
LS = lipsync.Voices(fps=FPS)                # lips on the user's own takes (takes/<key>.wav) when they exist
for a, b, who, text, key in LINES:
    if who == "lena" and os.path.exists(os.path.join(HERE, "takes", key + ".wav")):
        LS.add("lena", os.path.join(HERE, "takes", key + ".wav"), a)
TAKES = os.path.exists(os.path.join(HERE, "takes", "l1.wav"))
lena = CH["lena"]
for f in range(1, N + 1):
    t = (f - 1) / FPS
    me = EYES[f]
    if 9.4 <= t < 12.4:
        look = sum((HEADS[k][f] for k in ("s1", "s2", "s3")), Vector()) / 3
    elif 20.8 <= t < 22.6:
        look = HEADS["s0"][f]
    else:
        look = me
    if t >= T_BACK - 1.0:
        look = me
    lv = LS.level("lena", t) if TAKES else (0.6 + 0.4 * math.sin(t * 17) if any(a <= t <= b and w == "lena"
                                                                         for a, b, w, _, _ in LINES) else 0.0)
    st = dict(t=t, seed=lena.seed, talking=lv if lv > 0.05 else False, look_at=look,
              worry=1.0, brows="worried")
    lena.face_pose(f, t, st)
lena.flush()
for o in SLEEP:
    o.hide_viewport = False
sc.frame_set(1)
HC.finish(CH["arian"], outline=0.0016, smile=0, keep_head=True)
PP.finish(lena, outline=0.004, smile=0)
SHADOW_M = emit_mat("Shadow black", (0.0, 0.0, 0.0), 1.0)
for k in SHADOWS + ["climber"]:
    PP.finish(CH[k], outline=0.0, smile=0)
    for o in CH[k].objects:
        if o.type != "MESH":
            continue
        for slot in o.material_slots:
            slot.material = SHADOW_M
        for md in list(o.modifiers):
            if md.type == "SOLIDIFY":
                o.modifiers.remove(md)
# visibility: shadows appear where they enter, vanish while I lie on my back; my body hides while I am down
for k, t0 in SHOW:
    for o in CH[k].objects:
        if o.type == "MESH":
            visible(o, [(0, False), (t0, True)])
for o in CH["climber"].objects:
    if o.type == "MESH":
        visible(o, [(0, False), (T_BEHIND - 0.05, True)])
pass
stamp("faces + looks done")

for c in CLIP.values():
    bpy.data.objects.remove(c.arm)
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type == "SUBSURF" and m.levels == 0 and m.render_levels > 0:
            m.render_levels = 0
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
json.dump({"throw": T_THROW, "rope_top": T_TOP, "slip": T_SLIP, "behind": T_BEHIND, "end": END,
           "grab": 21.0, "run1": 8.4, "run2": 12.7, "wall": 14.9},
          open(os.path.join(HERE, "out", "events.json"), "w"), indent=1)
sc.render.engine = "CYCLES"
sc.cycles.samples = int(os.environ.get("SAMPLES", "14"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = -0.1
sc.render.resolution_x, sc.render.resolution_y = 1280, 720

args = sys.argv
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "shadows.blend"))
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
stamp("done")
