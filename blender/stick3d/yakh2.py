# «یخ‌زدگی» — the long film, PART 2 (4:00–8:00), 16:9 1280x720, no words. The basement under Machi's shop.
#   The step breaks, a half-frozen boy grabs Ash's ankle; Ash's touch melts his legs (nobody notices).
#   Machi finds her father frozen by the boiler, takes his hand — his finger snaps off like glass.
#   Ash puts his palm on the old man's chest: the ice retreats. The hatch slams, frost pours in, the boy stumbles
#   toward the frozen father and Ash catches him an inch away. Ash opens the gas: flame burst, his sleeve burns,
#   the father wakes. The blast knocked a panel off the wall: a dark tunnel.
# usage: bpy.sh yakh2.py still <t> [...]  -> test/y2_<t>.png
#        bpy.sh yakh2.py anim <f0> <f1>    -> frames/yakh2/f_####.png (24 fps, frame 1 = t 0)
#        bpy.sh yakh2.py serve <cmdfile>   (build once, render what the file asks)
import bpy, sys, os, math, time, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import city, ashchar
mode = sys.argv[1]; args = sys.argv[2:]
FPS = 24; END = 240.0
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

CLIPS = ["walking", "walking_backwards", "goofy_running", "falling_down", "laying_breathless", "terrified",
         "kneeling_idle", "pushing_2", "nervously_look_around", "looking_around", "breathing_idle", "sitting_idle",
         "sit_to_stand", "crying", "hands_forward_gesture", "opening_door_inwards", "picking_up"]
ARM = {}
for clip in CLIPS:
    before = set(sc.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, "..", "mocap", clip + ".fbx"))
    new = [o for o in sc.objects if o not in before]
    for o in new:
        if o.type == "MESH": bpy.data.objects.remove(o)
    ARM[clip] = next(o for o in new if o.type == "ARMATURE"); ARM[clip].name = "arm_" + clip

# ------------------------------------------------------------------ the basement (same place as the end of Part 1)
M_ = city.material
X0, X1, Y0, Y1, BD = -9.0, -3.0, -6.35, 1.53, -3.0
HX0, HX1, HY0, HY1 = -6.9, -5.9, -1.5, 0.1                       # the hatch in the shop floor
CON = M_("concrete", (0.32, 0.31, 0.29, 1), 0.95, 0); CON2 = M_("concrete2", (0.27, 0.26, 0.25, 1), 0.95, 0)
WOOD = M_("hatchwood", (0.22, 0.13, 0.06, 1), 0.7, 0); CR = M_("crate", (0.4, 0.3, 0.17, 1), 0.8, 0)
B = city.box
B(((X0 + X1) / 2, (Y0 + Y1) / 2, BD - 0.05), (X1 - X0, Y1 - Y0, 0.1), CON, "bfloor")
for (x, y, sx, sy) in ((X0, (Y0 + Y1) / 2, 0.1, Y1 - Y0), (X1, (Y0 + Y1) / 2, 0.1, Y1 - Y0), ((X0 + X1) / 2, Y1, X1 - X0, 0.1)):
    B((x, y, BD / 2), (sx, sy, -BD), CON2, "bwall")
# the far wall (-y) with the hole of the tunnel behind a rusty panel at x -4.3..-3.5
TX0, TX1, TZ1 = -4.45, -3.55, BD + 1.5
B(((X0 + TX0) / 2, Y0, BD / 2), (TX0 - X0, 0.1, -BD), CON2, "bwall"); B(((TX1 + X1) / 2, Y0, BD / 2), (X1 - TX1, 0.1, -BD), CON2, "bwall")
B(((TX0 + TX1) / 2, Y0, (TZ1 + 0) / 2), (TX1 - TX0, 0.1, -TZ1), CON2, "bwall")
B(((TX0 + TX1) / 2, Y0 - 1.6, BD - 0.05), (TX1 - TX0 + 0.3, 3.2, 0.1), CON, "tfloor")               # the tunnel behind
for xx in (TX0 - 0.1, TX1 + 0.1): B((xx, Y0 - 1.6, BD + 0.75), (0.1, 3.2, 1.7), CON2, "twall")
B(((TX0 + TX1) / 2, Y0 - 1.6, TZ1 + 0.05), (TX1 - TX0 + 0.3, 3.2, 0.1), CON2, "troof")
B(((TX0 + TX1) / 2, Y0 - 3.2, BD + 0.75), (TX1 - TX0 + 0.3, 0.1, 1.7), M_("black", (0.0, 0.0, 0.0, 1), 1.0, 0), "tend")
RUST = M_("rust", (0.35, 0.16, 0.07, 1), 0.7, 0.0, 0.4)
PANEL = B((0, 0.0, 0.775), (TX1 - TX0 + 0.12, 0.04, 1.55), RUST, "panel")
PANEL_E = bpy.data.objects.new("panel_hinge", None); sc.collection.objects.link(PANEL_E); PANEL.parent = PANEL_E
PANEL_E.location = ((TX0 + TX1) / 2, Y0 + 0.08, BD)
# the ceiling = the shop floor, with the hatch hole
for (ax, bx, ay, by) in ((X0, HX0, Y0, Y1), (HX1, X1, Y0, Y1), (HX0, HX1, Y0, HY0), (HX0, HX1, HY1, Y1)):
    B(((ax + bx) / 2, (ay + by) / 2, -0.08), (bx - ax, by - ay, 0.16), CON, "ceiling")
L_ = HY1 - HY0
LID = B((0, -L_ / 2, 0.03), (HX1 - HX0, L_, 0.05), WOOD, "hatchlid")
LIDH = bpy.data.objects.new("lid_hinge", None); sc.collection.objects.link(LIDH); LID.parent = LIDH
LIDH.location = ((HX0 + HX1) / 2, HY1, 0.02)
# the shop above the hatch (seen through it): a lit ceiling
B(((HX0 + HX1) / 2, (HY0 + HY1) / 2, 3.0), (3.0, 3.0, 0.1), M_("shopceil", (0.9, 0.88, 0.84, 1), 0.8, 0), "shopceil")
# the stairs down toward +y; step 7 breaks
NST = 12; RISE = -BD / NST; RUN = 0.22
STEPS = []
for k in range(NST):
    zt = -RISE * (k + 1); yy = HY0 + 0.11 + RUN * k
    STEPS.append(B(((HX0 + HX1) / 2, yy, zt + RISE / 2 - 0.02), (HX1 - HX0 - 0.04, RUN + 0.02, 0.06), WOOD, "step"))
for e in (HX0 + 0.03, HX1 - 0.03):
    st = B((e, HY0 + RUN * NST / 2, BD / 2), (0.05, 0.12, math.hypot(RUN * NST, -BD) + 0.2), WOOD, "stringer")
    st.rotation_euler = (math.atan2(RUN * NST, -BD), 0, 0)
def step_z(k): return -RISE * (k + 1)
def step_y(k): return HY0 + 0.11 + RUN * k
BROKEN = 7; STEP0 = STEPS[BROKEN].matrix_world.copy()
for (bx_, by_, s_) in ((-4.2, 1.1, 0.7), (-4.9, 1.0, 0.5), (-7.6, -5.35, 0.8), (-8.3, -1.5, 0.6), (-8.4, -2.2, 0.5), (-3.6, -2.5, 0.6)):
    B((bx_, by_, BD + s_ / 2), (s_, s_, s_), CR, "crate", bevel=0.02)
# shelves with jars along the left wall
SH = M_("shelf", (0.3, 0.22, 0.14, 1), 0.7, 0)
for z in (BD + 0.5, BD + 1.1, BD + 1.7):
    B((X0 + 0.25, -2.8, z), (0.4, 2.6, 0.04), SH, "shelf")
    for j in range(9):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.16, location=(X0 + 0.25, -3.9 + 0.27 * j, z + 0.1))
        o = bpy.context.object; o.data.materials.append(M_("jar", (0.6, 0.35 + 0.05 * (j % 3), 0.15, 1), 0.1, 0.3, trans=0.5))
for yy in (-4.1, -1.5):
    B((X0 + 0.25, yy, BD + 0.9), (0.4, 0.04, 1.8), SH, "shelfside")
# the boiler: a tall cylinder with a burner window, pipes into the ceiling, a red gas wheel
BX, BY = -6.1, -5.6
STEEL = M_("boiler", (0.45, 0.47, 0.48, 1), 0.45, 0.1, 0.8)
bpy.ops.mesh.primitive_cylinder_add(radius=0.48, depth=1.9, location=(BX, BY, BD + 0.95)); o = bpy.context.object
o.name = "boiler"; o.data.materials.append(STEEL); bpy.ops.object.shade_smooth()
for zz in (BD + 0.15, BD + 1.85):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.49, minor_radius=0.025, location=(BX, BY, zz)); bpy.context.object.data.materials.append(STEEL)
FLAME_M = bpy.data.materials.new("flame"); FLAME_M.use_nodes = True
_em = FLAME_M.node_tree.nodes.new("ShaderNodeEmission"); _em.inputs["Color"].default_value = (1.0, 0.45, 0.08, 1)
_em.inputs["Strength"].default_value = 0.0
FLAME_M.node_tree.links.new(_em.outputs[0], FLAME_M.node_tree.nodes["Material Output"].inputs[0])
WIN = B((BX, BY + 0.47, BD + 0.45), (0.26, 0.03, 0.16), FLAME_M, "burnerwindow")
for px in (BX - 0.2, BX + 0.2):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=1.1, location=(px, BY, BD + 2.45)); bpy.context.object.data.materials.append(STEEL)
bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=0.5, location=(BX + 0.25, BY + 0.6, BD + 0.9))
o = bpy.context.object; o.rotation_euler = (math.radians(90), 0, 0); o.data.materials.append(STEEL)     # the gas pipe
VALVE = bpy.data.objects.new("valve", None); sc.collection.objects.link(VALVE); VALVE.location = (BX + 0.25, BY + 0.86, BD + 0.9)
VALVE.rotation_euler = (math.radians(90), 0, 0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.09, minor_radius=0.014); w = bpy.context.object
w.data.materials.append(M_("red", (0.75, 0.04, 0.03, 1), 0.4, 0.3)); w.parent = VALVE
for a in (0, 60, 120):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.008, depth=0.18); s_ = bpy.context.object
    s_.rotation_euler = (0, math.radians(90), math.radians(a)); s_.data.materials.append(w.data.materials[0]); s_.parent = VALVE
# the father's stool
STOOL_X, STOOL_Y = -7.0, -4.5

# ------------------------------------------------------------------ people
MACHI = dict(skin=(0.62, 0.34, 0.18, 1), top="dress", top_col=(0.04, 0.3, 0.15, 1), bottom=None, hair="long",
             hair_col=(0.03, 0.02, 0.02, 1), shoe_col=(0.1, 0.05, 0.03, 1), lip=(0.6, 0.05, 0.15, 1), detail=True)
BABA = dict(skin=(0.6, 0.33, 0.17, 1), top="sweater", top_col=(0.35, 0.22, 0.12, 1), bottom="pants",
            bottom_col=(0.22, 0.2, 0.18, 1), hair="bald", beard=True, hair_col=(0.82, 0.82, 0.8, 1), glasses=True,
            shoe_col=(0.12, 0.08, 0.05, 1), detail=True)
BOY = dict(skin=(0.55, 0.85, 0.3, 1), top="hoodie", top_col=(0.75, 0.08, 0.06, 1), bottom="jeans",
           bottom_col=(0.15, 0.2, 0.4, 1), hair="spiky", hair_col=(0.08, 0.05, 0.03, 1), shoe_col=(0.9, 0.9, 0.9, 1), detail=True)
SPECS = {"ash": dict(ashchar.CAST["ash"], detail=True), "machi": MACHI, "baba": BABA, "boy": BOY}
CH = {n: ashchar.Character(ARM["walking"], sp, n) for n, sp in SPECS.items()}
CH["boy"].scale = 0.7
ashchar.GROUND[ARM["falling_down"].name] = None
def _low(arm, names):
    a0 = arm.animation_data.action.frame_range[0]; sc.frame_set(int(a0))
    bl = {pb.name.split(":")[-1]: pb for pb in arm.pose.bones}
    return min((arm.matrix_world @ bl[n].head).z for n in names)
ashchar.GROUND[ARM["laying_breathless"].name] = _low(ARM["laying_breathless"], ("Hips", "Spine", "Spine1", "Spine2")) - ashchar.R * 1.9
for c in ("kneeling_idle", "pushing_2"):
    ashchar.GROUND[ARM[c].name] = _low(ARM[c], ("LeftLeg", "RightLeg", "LeftToeBase", "RightToeBase")) - ashchar.R * 1.3
# the stool under the seated father: as high as his hips sit in the clip
_a = ARM["sitting_idle"]; sc.frame_set(int(_a.animation_data.action.frame_range[0]))
_bl = {pb.name.split(":")[-1]: pb for pb in _a.pose.bones}
_toe = min((_a.matrix_world @ _bl[n].head).z for n in ("LeftToeBase", "RightToeBase")) - ashchar.R * 1.3
SEAT_H = (_a.matrix_world @ _bl["Hips"].head).z - _toe - 0.1
B((STOOL_X - 0.08, STOOL_Y, BD + SEAT_H / 2), (0.42, 0.42, SEAT_H), WOOD, "stool")

# ------------------------------------------------------------------ helpers (as in yakh1)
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
    k = 0
    for i, e in enumerate(seq):
        if t >= e[0]: k = i
    def lay(e, w):
        ts, c, c0, P, Y, lp = e
        return (w, c, t - c0, P(t) if callable(P) else P, Y(t) if callable(Y) else Y, lp)
    if k > 0 and t < seq[k][0] + blend:
        w = smooth(seq[k][0], seq[k][0] + blend, t)
        return [lay(seq[k - 1], 1 - w), lay(seq[k], w)]
    return [lay(seq[k], 1.0)]
def lerp2(a, b, u): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
def path(pts, a, b):
    def P(t):
        u = smooth(a, b, t) * (len(pts) - 1); i = min(int(u), len(pts) - 2)
        return lerp2(pts[i], pts[i + 1], u - i)
    return P
def yaw_to(a, b): return math.atan2(b[0] - a[0], -(b[1] - a[1]))
def lin(a, b, t, v0, v1): return v0 + (v1 - v0) * min(1.0, max(0.0, (t - a) / (b - a)))

# ------------------------------------------------------------------ the timeline
DOWN0, BREAK = 8.0, 24.0          # Ash goes down; step 7 breaks
LIE = BREAK + 2.3
GRAB = 34.0                        # the frozen hand grabs his ankle
M_DOWN0, M_DOWN1 = 30.0, 44.0      # Machi follows down with the torch
TOUCH0, TOUCH1 = 46.0, 57.0        # Ash's hand on the boy's knee: the ice melts (nobody looks)
SWEEP0, SEE = 60.0, 70.0           # the torch sweeps, finds the father
RUN0, RUN1 = 75.0, 83.5            # Machi goes to him
HANDS, CRACK = 88.0, 89.6          # she takes his hand — his finger snaps
A_RUN0, A_RUN1 = 91.0, 96.0        # Ash runs over, pulls her back
PALM0, PALM1 = 101.0, 124.0        # Ash's palm on the father's chest: the ice retreats
LOOKH0, LOOKH1 = 126.0, 137.0      # Ash looks at his own hands
SLAM = 138.0                       # the hatch slams shut above
POUR0 = 140.0                      # frost pours in over the floor
STUMBLE0, CATCH = 150.0, 157.0     # the boy backs away from it toward the frozen father; Ash catches him
VALVE0, BURST = 170.0, 184.0       # Ash turns the gas wheel; flame burst, his sleeve burns
FIRE1 = 189.5
WAKE = 198.0                       # the father wakes
TUNNEL = 214.0                     # the panel is down: the tunnel

STAIR_X = (HX0 + HX1) / 2
def ash_stair(t):                  # 2 s per step from the top, slowing
    k = min(BROKEN + 0.0, max(-1.0, (t - DOWN0) / 2.0 - 1.0))
    return k
ASH_LIE = (-5.35, 0.3); ASH_KNEEL = (-5.15, 0.45); BOY_AT = (-4.45, 0.72)
FATHER = (STOOL_X - 0.05, STOOL_Y); FACE_F = math.pi / 2            # he sits facing +x
M_FRONT = (-6.3, -4.45); M_BACK = (-5.5, -3.55)
A_BEHIND = (-5.75, -3.85); A_PALM = (-6.4, -4.45); A_LOOK = (-6.0, -4.05)
A_VALVE = (-6.3, -4.9)

def ash_z(t):
    if t < DOWN0: return 0.0
    if t < BREAK:
        k = ash_stair(t); u = k - math.floor(k)
        z0 = step_z(int(math.floor(k))) if k >= 0 else 0.0; z1 = step_z(int(math.floor(k)) + 1)
        return z0 + (z1 - z0) * smooth(0.0, 1.0, u)
    return lin(BREAK, BREAK + 0.55, t, step_z(BROKEN - 1), BD) if t < BREAK + 0.55 else BD
def ash_y_stairs(t):
    k = ash_stair(t)
    return HY0 - 0.25 + (step_y(0) + 0.25 - HY0) * 0 + (HY0 + 0.11 + RUN * max(k, -1.0)) if t >= DOWN0 else HY0 - 0.3
def ash_layers(t):
    if t < DOWN0:
        return [(1.0, "kneeling_idle", t, (STAIR_X, HY0 - 0.35), math.pi, True)]
    if t < BREAK:
        P = lambda t: (STAIR_X, ash_y_stairs(t))
        return seq_layers([(0, "kneeling_idle", 0, (STAIR_X, HY0 - 0.35), math.pi, True),
                           (DOWN0 + 0.2, "walking", DOWN0, P, math.pi, True)], t, blend=0.6)
    if t < LIE:                                                     # falls sideways off the stairs
        P = lambda t: lerp2((STAIR_X, step_y(BROKEN)), ASH_LIE, smooth(BREAK, BREAK + 1.4, t))
        return seq_layers([(BREAK, "falling_down", BREAK - 0.5, P, -math.pi / 2, False)], t)
    seq = [(LIE, "laying_breathless", BREAK, ASH_LIE, -math.pi / 2, True),
           (GRAB + 0.2, "terrified", GRAB + 0.2, ASH_LIE, math.pi / 2, False),
           (GRAB + 3.0, "kneeling_idle", GRAB + 3.0, path([ASH_LIE, ASH_KNEEL], GRAB + 3.0, GRAB + 5.0), math.pi / 2, True),
           (TOUCH0 - 1.5, "pushing_2", TOUCH0 - 1.5, ASH_KNEEL, math.pi / 2 + 0.25, False),
           (TOUCH1 + 1.0, "kneeling_idle", TOUCH1 + 1.0, ASH_KNEEL, math.pi / 2, True),
           (SWEEP0 + 3, "looking_around", SWEEP0 + 3, path([ASH_KNEEL, (-5.4, 0.0)], SWEEP0 + 3, SWEEP0 + 5), math.pi, True),
           (A_RUN0, "goofy_running", A_RUN0, path([(-5.4, 0.0), (-5.3, -2.0), A_BEHIND], A_RUN0, A_RUN1),
            lambda t: yaw_to((-5.4, 0.0), A_BEHIND) if t < A_RUN1 - 0.3 else yaw_to(A_BEHIND, M_FRONT), True),
           (A_RUN1, "hands_forward_gesture", A_RUN1 - 0.6, path([A_BEHIND, (-5.6, -3.7)], A_RUN1, A_RUN1 + 3), lambda t: yaw_to(A_BEHIND, M_FRONT), False),
           (A_RUN1 + 3.5, "walking", A_RUN1 + 3.5, path([(-5.6, -3.7), A_PALM], A_RUN1 + 3.5, PALM0 - 0.6), yaw_to((-5.6, -3.7), A_PALM), True),
           (PALM0 - 0.5, "pushing_2", PALM0 - 1.2, A_PALM, yaw_to(A_PALM, FATHER), False),
           (PALM1 + 0.5, "breathing_idle", PALM1 + 0.5, path([A_PALM, A_LOOK], PALM1 + 0.5, LOOKH0), yaw_to(A_PALM, FATHER), True),
           (LOOKH0, "hands_forward_gesture", LOOKH0 - 0.8, A_LOOK, yaw_to(A_LOOK, (-5.0, -4.0)), False),
           (LOOKH1, "breathing_idle", LOOKH1, A_LOOK, yaw_to(A_LOOK, (-5.0, -4.0)), True),
           (SLAM + 0.1, "terrified", SLAM + 0.1, A_LOOK, yaw_to(A_LOOK, (STAIR_X, 1.0)), False),
           (CATCH - 1.6, "goofy_running", CATCH - 1.6, path([A_LOOK, (-6.15, -3.6)], CATCH - 1.6, CATCH - 0.2), yaw_to(A_LOOK, (-6.15, -3.6)), True),
           (CATCH - 0.2, "hands_forward_gesture", CATCH - 0.9, (-6.15, -3.6), math.pi * 0.95, False),
           (CATCH + 3.0, "breathing_idle", CATCH + 3.0, path([(-6.15, -3.6), A_VALVE], CATCH + 6, VALVE0 - 1), yaw_to((-6.15, -3.6), A_VALVE), True),
           (VALVE0 - 0.8, "opening_door_inwards", VALVE0 - 0.8, A_VALVE, 0.0, False),
           (BURST + 0.3, "terrified", BURST + 0.2, path([A_VALVE, (-5.7, -4.2)], BURST + 0.2, BURST + 1.5), 0.3, False),
           (BURST + 2.0, "hands_forward_gesture", BURST + 1.4, (-5.7, -4.2), 0.6, False),
           (FIRE1 + 0.5, "breathing_idle", FIRE1 + 0.5, (-5.7, -4.2), yaw_to((-5.7, -4.2), FATHER), True),
           (TUNNEL - 2, "walking", TUNNEL - 2, path([(-5.7, -4.2), (-4.3, -5.4)], TUNNEL - 2, TUNNEL + 4), yaw_to((-5.7, -4.2), (-4.0, -6.3)), True),
           (TUNNEL + 4, "nervously_look_around", TUNNEL + 4, (-4.3, -5.4), math.pi * 0.98, True)]
    return seq_layers(seq, t, blend=0.45)

def machi_z(t):
    if t < M_DOWN0: return 0.0
    k = min(NST - 1.0, (t - M_DOWN0) / (M_DOWN1 - M_DOWN0) * NST - 1.0)
    if k < 0: return 0.0
    u = k - math.floor(k); i = int(math.floor(k))
    if i >= NST - 1: return BD
    return step_z(i) + (step_z(i + 1) - step_z(i)) * smooth(0, 1, u) if i + 1 < NST else BD
def machi_layers(t):
    STAIR_P = lambda t: (STAIR_X + 0.12, HY0 - 0.25 + (step_y(NST - 1) - HY0 + 0.4) * min(1, max(0, (t - M_DOWN0) / (M_DOWN1 - M_DOWN0))))
    BOT = (STAIR_X + 0.12, step_y(NST - 1) + 0.15)
    seq = [(0, "terrified", -1.0, (STAIR_X + 0.75, HY0 - 0.6), math.pi * 0.9, False),
           (3.0, "nervously_look_around", 3.0, (STAIR_X + 0.75, HY0 - 0.6), math.pi, True),
           (M_DOWN0, "walking", M_DOWN0, STAIR_P, math.pi, True),
           (M_DOWN1, "walking", M_DOWN1, path([BOT, (-5.5, 0.6), (-5.2, -0.5)], M_DOWN1, M_DOWN1 + 2.5),
            lambda t: yaw_to(BOT, (-5.2, -0.5)), True),
           (M_DOWN1 + 2.5, "looking_around", M_DOWN1 + 2.5, (-5.2, -0.5), lambda t: lin(SWEEP0, SEE, t, 0.6, -0.2) + math.pi * 0.0, True),
           (SEE + 0.5, "terrified", SEE + 0.5, (-5.2, -0.5), yaw_to((-5.2, -0.5), FATHER), False),
           (RUN0, "walking", RUN0, path([(-5.2, -0.5), (-5.8, -2.5), M_FRONT], RUN0, RUN1), yaw_to((-5.2, -0.5), M_FRONT), True),
           (RUN1, "breathing_idle", RUN1, M_FRONT, yaw_to(M_FRONT, FATHER), True),
           (HANDS - 1.5, "picking_up", HANDS - 1.3, M_FRONT, yaw_to(M_FRONT, FATHER), False),
           (CRACK + 0.15, "terrified", CRACK + 0.1, M_FRONT, yaw_to(M_FRONT, FATHER), False),
           (A_RUN1 + 0.3, "walking_backwards", A_RUN1 + 0.3, path([M_FRONT, M_BACK], A_RUN1 + 0.3, A_RUN1 + 3.2), yaw_to(M_BACK, FATHER), True),
           (A_RUN1 + 3.2, "crying", A_RUN1 + 3.2, M_BACK, yaw_to(M_BACK, FATHER), True),
           (SLAM + 0.1, "terrified", SLAM + 0.1, M_BACK, yaw_to(M_BACK, (STAIR_X, 1.0)), False),
           (SLAM + 3, "nervously_look_around", SLAM + 3, M_BACK, yaw_to(M_BACK, (STAIR_X, 1.0)), True),
           (BURST + 0.1, "terrified", BURST, M_BACK, yaw_to(M_BACK, (BX, BY)), False),
           (WAKE + 1.0, "walking", WAKE + 1.0, path([M_BACK, M_FRONT], WAKE + 1.0, WAKE + 3.5), yaw_to(M_BACK, M_FRONT), True),
           (WAKE + 3.5, "crying", WAKE + 3.5, M_FRONT, yaw_to(M_FRONT, FATHER), True),
           (TUNNEL + 3, "nervously_look_around", TUNNEL + 3, M_FRONT, yaw_to(M_FRONT, (-4.0, -6.3)), True)]
    return seq_layers(seq, t, blend=0.45)

def baba_layers(t):
    seq = [(0, "sitting_idle", 1.2, FATHER, FACE_F, False)]                      # frozen still in the seat
    if t >= WAKE: seq.append((WAKE, "sitting_idle", 1.2 + (t - WAKE) * 0.0, FATHER, FACE_F, True))
    if t >= WAKE + 6: seq.append((WAKE + 6, "sit_to_stand", WAKE + 6, FATHER, FACE_F, False))
    if t >= WAKE + 8.5: seq.append((WAKE + 8.5, "breathing_idle", WAKE + 8.5, (FATHER[0] + 0.35, FATHER[1]), FACE_F, True))
    if len(seq) == 1: return [(1.0, "sitting_idle", 1.2, FATHER, FACE_F, False)]
    return seq_layers(seq, t, blend=0.6)
BOY_BACK0 = (-4.95, 0.05); BOY_STOP = (-6.55, -4.0)
def boy_layers(t):
    seq = [(0, "kneeling_idle", 0.0, BOY_AT, -math.pi / 2, False),
           (GRAB - 0.6, "pushing_2", GRAB - 0.9, BOY_AT, -math.pi / 2 - 0.25, False),
           (TOUCH1 + 2.0, "kneeling_idle", TOUCH1 + 2.0, BOY_AT, -math.pi / 2, True),
           (SWEEP0 + 6, "nervously_look_around", SWEEP0 + 6, path([BOY_AT, BOY_BACK0], SWEEP0 + 6, SWEEP0 + 8), -math.pi * 0.6, True),
           (STUMBLE0, "walking_backwards", STUMBLE0, path([BOY_BACK0, (-5.6, -2.0), BOY_STOP], STUMBLE0, CATCH), lambda t: yaw_to(BOY_STOP, BOY_BACK0), True),
           (CATCH, "terrified", CATCH - 0.3, BOY_STOP, yaw_to(BOY_STOP, BOY_BACK0), False),
           (CATCH + 2.5, "walking", CATCH + 2.5, path([BOY_STOP, (-5.2, -3.4)], CATCH + 2.5, CATCH + 5.0), yaw_to(BOY_STOP, (-5.2, -3.4)), True),
           (CATCH + 5.0, "nervously_look_around", CATCH + 5.0, (-5.2, -3.4), yaw_to((-5.2, -3.4), (BX, BY)), True)]
    return seq_layers(seq, t, blend=0.45)

def boy_frost(t):                  # frozen to the waist; Ash's hand melts it from the knee
    return BD + 0.55
def boy_thaw(t):
    if t < TOUCH0: return None, -1.0
    if t < TOUCH1: return CH["ash"].wp("RightHand").copy(), 1.2 * smooth(TOUCH0, TOUCH1, t)
    return Vector((BOY_AT[0], BOY_AT[1], BD)), 5.0
PALM_PT = None
def baba_thaw(t):
    global PALM_PT
    if t < PALM0 + 1.0: return None, -1.0
    if PALM_PT is None or t < PALM0 + 1.3: PALM_PT = CH["baba"].wp("Spine2").copy()
    if t < WAKE: return PALM_PT, 0.12 + 0.48 * smooth(PALM0 + 1.0, PALM1, t) + 0.5 * smooth(VALVE0, BURST + 6, t)
    return PALM_PT, 0.95 + 3.0 * smooth(WAKE - 2.0, WAKE + 2.0, t)

# the father's ring finger (an ice copy of it): snaps off and falls when Machi pulls
bpy.ops.mesh.primitive_cylinder_add(radius=0.011, depth=0.075); FINGER = bpy.context.object; FINGER.name = "icefinger"
FINGER.data.materials.append(ashchar.ice()); FINGER.hide_render = True
SHARDS = []
for k in range(7):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.012 + 0.004 * (k % 3), subdivisions=1); o = bpy.context.object
    o.data.materials.append(ashchar.ice()); o.hide_render = True; SHARDS.append(o)
RING = [p for p in CH["baba"].parts if p[1].startswith("LeftHandRing")]
F_START = {}
def finger(t):
    if t < CRACK:
        FINGER.hide_render = True; [setattr(s_, "hide_render", True) for s_ in SHARDS]; return
    for e, a, b, r, t0, t1 in RING: e.radius = 0.0
    if not F_START:
        F_START["p"] = CH["baba"].wp("LeftHandRing2").copy(); F_START["d"] = (CH["baba"].wp("LeftHandRing4") - CH["baba"].wp("LeftHandRing1")).normalized()
    p0, d = F_START["p"], F_START["d"]; dt = t - CRACK
    fall = 0.5 * 9.8 * dt * dt; z = max(BD + 0.012, p0.z - fall)
    landed = p0.z - fall <= BD + 0.012
    FINGER.hide_render = landed
    FINGER.location = (p0.x + 0.25 * dt, p0.y + 0.1 * dt, z); FINGER.rotation_euler = (dt * 9.0, dt * 4.0, 0)
    if landed:
        tl = math.sqrt(2 * (p0.z - BD) / 9.8); u = min(1.0, (dt - tl) / 0.35)
        for k, s_ in enumerate(SHARDS):
            a = k * 2.4; r_ = 0.05 + 0.25 * u * (0.5 + 0.5 * ((k * 37) % 10) / 10)
            s_.hide_render = False; s_.location = (p0.x + 0.25 * tl + r_ * math.cos(a), p0.y + 0.1 * tl + r_ * math.sin(a), BD + 0.01)

# fire on Ash's right sleeve after the burst
FLAMES = []
for k in range(5):
    bpy.ops.mesh.primitive_cone_add(radius1=0.035, depth=0.14); o = bpy.context.object; o.data.materials.append(FLAME_M)
    m2 = bpy.data.materials.new("sleevefire"); m2.use_nodes = True
    em = m2.node_tree.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.5, 0.1, 1); em.inputs["Strength"].default_value = 12
    m2.node_tree.links.new(em.outputs[0], m2.node_tree.nodes["Material Output"].inputs[0]); o.data.materials[0] = m2
    o.hide_render = True; FLAMES.append(o)
bpy.ops.object.light_add(type="POINT"); FIRE_L = bpy.context.object; FIRE_L.data.color = (1.0, 0.5, 0.15); FIRE_L.data.shadow_soft_size = 0.05
def sleeve_fire(t):
    on = BURST + 0.2 <= t < FIRE1
    a, b = CH["ash"].wp("RightForeArm"), CH["ash"].wp("RightHand")
    for k, o in enumerate(FLAMES):
        o.hide_render = not on
        if not on: continue
        u = (k + 0.5) / len(FLAMES); p = a.lerp(b, 0.2 + 0.6 * u)
        fl = 0.7 + 0.5 * abs(math.sin(t * (23 + k * 7) + k))
        o.location = p + Vector((0, 0, 0.05 * fl)); o.scale = (1, 1, fl * (1 - 0.6 * smooth(FIRE1 - 1.2, FIRE1, t)))
        o.rotation_euler = (0.2 * math.sin(t * 13 + k), 0.2 * math.cos(t * 11 + k), 0)
    FIRE_L.data.energy = (60 * (0.7 + 0.3 * math.sin(t * 31))) if on else 0.0
    FIRE_L.location = a.lerp(b, 0.5) + Vector((0, 0, 0.12))

# frost pouring over the floor from the stairs (+y) toward the boiler; it stops at the warm boiler
def frost_sheet(name, loc, size, axis):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    bs = N["Principled BSDF"]; bs.inputs["Base Color"].default_value = (0.78, 0.9, 1.0, 1)
    bs.inputs["Roughness"].default_value = 0.35; bs.inputs["Coat Weight"].default_value = 0.6
    bs.inputs["Emission Color"].default_value = (0.5, 0.75, 1.0, 1); bs.inputs["Emission Strength"].default_value = 0.1
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5; nz.inputs["Detail"].default_value = 8
    L.new(geo.outputs["Position"], nz.inputs["Vector"])
    vor = N.new("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"; vor.inputs["Scale"].default_value = 9
    L.new(geo.outputs["Position"], vor.inputs["Vector"])
    j = N.new("ShaderNodeMath"); j.operation = "MULTIPLY_ADD"; L.new(nz.outputs["Fac"], j.inputs[0])
    j.inputs[1].default_value = 1.2; j.inputs[2].default_value = -0.6
    a = N.new("ShaderNodeMath"); a.operation = "ADD"; L.new(sep.outputs[axis[-1]], a.inputs[0]); L.new(j.outputs[0], a.inputs[1])
    sg = N.new("ShaderNodeMath"); sg.operation = "MULTIPLY"; sg.inputs[1].default_value = -1.0 if axis.startswith("-") else 1.0
    L.new(a.outputs[0], sg.inputs[0])
    fr = N.new("ShaderNodeValue"); fr.outputs[0].default_value = -999
    cov = N.new("ShaderNodeMath"); cov.operation = "LESS_THAN"; L.new(sg.outputs[0], cov.inputs[0]); L.new(fr.outputs[0], cov.inputs[1])
    cr = N.new("ShaderNodeMapRange"); L.new(vor.outputs["Distance"], cr.inputs[0])
    cr.inputs[1].default_value = 0.0; cr.inputs[2].default_value = 0.12; cr.inputs[3].default_value = 1.0; cr.inputs[4].default_value = 0.55
    al = N.new("ShaderNodeMath"); al.operation = "MULTIPLY"; L.new(cov.outputs[0], al.inputs[0]); L.new(cr.outputs[0], al.inputs[1])
    L.new(al.outputs[0], bs.inputs["Alpha"])
    o.data.materials.append(m); return fr
FLOOR_FRONT = frost_sheet("frost_floor", ((X0 + X1) / 2, (Y0 + Y1) / 2, BD + 0.012), (X1 - X0, Y1 - Y0, 1), "-Y")
STAIR_FRONT = frost_sheet("frost_wall", ((X0 + X1) / 2, Y1 - 0.06, BD / 2), (X1 - X0, 1, 1), "-Z")
bpy.data.objects["frost_wall"].rotation_euler = (math.radians(90), 0, 0)
def frost_world(t):
    if t < POUR0: FLOOR_FRONT.outputs[0].default_value = -999; STAIR_FRONT.outputs[0].default_value = -999; return
    y = Y1 - 4.6 * smooth(POUR0, BURST, t) + 0.6 * smooth(BURST + 2, BURST + 20, t)       # it backs off from the fire
    FLOOR_FRONT.outputs[0].default_value = -y
    STAIR_FRONT.outputs[0].default_value = -(0.0 - 3.0 * smooth(POUR0, POUR0 + 15, t))

# ------------------------------------------------------------------ lights
bpy.ops.object.light_add(type="POINT", location=(-5.2, -1.0, BD + 2.3)); BULB = bpy.context.object
BULB.data.color = (1.0, 0.5, 0.18); BULB.data.shadow_soft_size = 0.05
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(-5.2, -1.0, BD + 2.38)); BULBG = bpy.context.object
BULB_M = bpy.data.materials.new("bulb"); BULB_M.use_nodes = True
_be = BULB_M.node_tree.nodes.new("ShaderNodeEmission"); _be.inputs["Color"].default_value = (1.0, 0.55, 0.2, 1)
BULB_M.node_tree.links.new(_be.outputs[0], BULB_M.node_tree.nodes["Material Output"].inputs[0]); BULBG.data.materials.append(BULB_M)
bpy.ops.object.light_add(type="AREA", location=((HX0 + HX1) / 2, (HY0 + HY1) / 2, 1.2)); HATCHL = bpy.context.object
HATCHL.data.size = 1.0; HATCHL.data.color = (0.75, 0.85, 1.0)
bpy.ops.object.light_add(type="POINT", location=(BX, BY + 0.7, BD + 0.5)); BOILL = bpy.context.object
BOILL.data.color = (1.0, 0.45, 0.12); BOILL.data.shadow_soft_size = 0.15
bpy.ops.object.light_add(type="SPOT"); TORCH = bpy.context.object
TORCH.data.energy = 320; TORCH.data.spot_size = math.radians(40); TORCH.data.spot_blend = 0.5; TORCH.data.color = (1, 0.95, 0.85)
TORCH.data.shadow_soft_size = 0.02
bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.18); TBODY = bpy.context.object
TBODY.data.materials.append(M_("torch", (0.1, 0.1, 0.11, 1), 0.3, 0.2, 0.6))
bpy.ops.object.light_add(type="AREA", location=(-6.0, -2.0, BD + 2.6)); FILL = bpy.context.object
FILL.data.size = 5.0; FILL.data.color = (0.55, 0.65, 0.9); FILL.data.energy = 25
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.0, 0.0, 0.0, 1)

def torch_target(t):
    if t < M_DOWN0: return Vector((STAIR_X, step_y(BROKEN), step_z(BROKEN)))
    if t < GRAB + 1: return Vector((ASH_LIE[0], ASH_LIE[1], BD + 0.3))
    if t < SWEEP0: return CH["boy"].HEAD.matrix_world.translation.copy() if t > GRAB + 5 else Vector((BOY_AT[0], BOY_AT[1], BD + 0.4))
    if t < SEE: u = smooth(SWEEP0, SEE, t); return Vector((-8.0 + 1.0 * u, 0.5 - 5.0 * u, BD + 0.9))
    if t < SLAM: return CH["baba"].HEAD.matrix_world.translation.copy() - Vector((0, 0, 0.3))
    if t < POUR0 + 6: return Vector((STAIR_X, 0.5, -1.0))
    if t < TUNNEL: return Vector((-6.2, -0.5, BD + 0.05))
    return Vector(((TX0 + TX1) / 2, Y0 - 1.5, BD + 0.7))
def lights(t):
    fl = 0.75 + 0.25 * abs(math.sin(t * 17) * math.sin(t * 4.3))
    BULB.data.energy = (70 * fl if t < SLAM + 0.3 else 70 * fl * (0.3 + 0.7 * abs(math.sin(t * 29))) * (1 - smooth(SLAM + 0.3, SLAM + 1.6, t)))
    _be.inputs["Strength"].default_value = BULB.data.energy * 0.12
    HATCHL.data.energy = 60.0 * (1 - smooth(SLAM - 0.1, SLAM + 0.15, t))
    warm = smooth(BURST, BURST + 0.15, t)
    flash = math.exp(-max(0.0, t - BURST) * 2.5) if t >= BURST else 0.0
    BOILL.data.energy = warm * (140 + 120 * abs(math.sin(t * 19))) + 2500 * flash
    _em.inputs["Strength"].default_value = warm * (6 + 3 * abs(math.sin(t * 23))) + 40 * flash
    TORCH.hide_render = TBODY.hide_render = t < 0.0
    h = CH["machi"].wp("RightHand"); tgt = torch_target(t)
    d = (tgt - h).normalized(); TORCH.location = h + d * 0.12; TORCH.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    TBODY.location = h + d * 0.05; TBODY.rotation_euler = d.to_track_quat("Z", "Y").to_euler()

def set_time(t):
    for n, ch in CH.items():
        ch.z0 = 0.0
    CH["ash"].z0 = ash_z(t); CH["machi"].z0 = machi_z(t); CH["boy"].z0 = BD; CH["baba"].z0 = BD
    ash, mc, boy, bb = CH["ash"], CH["machi"], CH["boy"], CH["baba"]
    ash.expr = dict(worry=1.4, cry=0.0, squint=0.0, t=t)
    mc.expr = dict(worry=1.6 if t > SEE else 1.1, cry=1.0 if (CRACK < t < SLAM or WAKE + 3 < t < TUNNEL) else 0.0, t=t)
    boy.expr = dict(worry=1.8, cry=1.0 if GRAB < t < SWEEP0 + 10 else 0.0, t=t)
    bb.expr = dict(worry=0.0 if t < WAKE else 1.0, t=t)
    place_mix(ash, ash_layers(t), mouth=0.15 if t < BURST else 0.5 if t < FIRE1 else 0.2, blink=blink_at(t, 0))
    place_mix(mc, machi_layers(t), mouth=0.6 if CRACK < t < CRACK + 2.5 else 0.15, blink=blink_at(t, 9))
    place_mix(boy, boy_layers(t), mouth=0.5 if GRAB < t < GRAB + 2 else 0.15, blink=blink_at(t, 4))
    place_mix(bb, baba_layers(t), mouth=0.5 if WAKE < t < WAKE + 4 else 0.12, blink=1.0 if t < WAKE else blink_at(t, 2))
    boy.frost(boy_frost(t)); c, r = boy_thaw(t)
    if c is not None: boy.thaw(c, r)
    bb.frost(10.0); c, r = baba_thaw(t)
    if c is not None: bb.thaw(c, r)
    ash.frost(-10.0); mc.frost(-10.0)
    finger(t); sleeve_fire(t)
    # the broken step drops; the hatch slams; the panel falls off with the blast
    if t >= BREAK:
        u = min(1.0, (t - BREAK) / 0.5)
        STEPS[BROKEN].matrix_world = Matrix.Translation((0.15 * u, 0.05 * u, -(step_z(BROKEN) - BD - 0.05) * u * u)) @ STEP0 @ Matrix.Rotation(0.6 * u, 4, "Y")
    else:
        STEPS[BROKEN].matrix_world = STEP0
    LIDH.rotation_euler = (math.radians(-105) * (1 - smooth(SLAM - 0.25, SLAM, t)), 0, 0)
    PANEL_E.rotation_euler = (math.radians(84) * (smooth(BURST + 0.05, BURST + 0.45, t) ** 2), 0, 0)
    VALVE.rotation_euler = (math.radians(90), math.radians(560) * smooth(VALVE0 + 2.0, BURST - 0.3, t), 0)
    frost_world(t); lights(t)

# ------------------------------------------------------------------ cameras: (start, end, fn(u, t))
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM; CAM.data.clip_end = 300; CAM.data.clip_start = 0.03
SHOTS = []; LAST = {}
def look(pos, tgt, lens):
    CAM.location = pos; d = (tgt - pos); CAM.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); CAM.data.lens = lens
    LAST["p"] = Vector(pos); LAST["t"] = Vector(tgt)
def head(n): return CH[n].HEAD.matrix_world.translation.copy()
def bone(n, b): return CH[n].wp(b).copy()
def V(*a): return Vector(a)
def shot(a, b, fn): SHOTS.append((a, b, fn))
# 1. the hand on the bottom step; Ash above at the hatch; down the stairs
shot(0, 4, lambda u, t: look(V(STAIR_X + 0.6, step_y(11) - 0.4, BD + 0.25), V(STAIR_X, step_y(11), BD + 0.05), 40 + 10 * u))
shot(4, 9, lambda u, t: look(V(STAIR_X + 0.7, 1.1, BD + 0.6), head("ash"), 30))                        # up at Ash in the hatch
shot(9, 15, lambda u, t: look(V(STAIR_X - 0.3, HY0 - 0.9, 0.9), V(STAIR_X, step_y(4), step_z(4)), 30))  # over his shoulder, down
shot(15, 20, lambda u, t: look(head("ash") + V(0.4, 0.9, -0.2), head("ash"), 42))                     # his face, scared
shot(20, BREAK - 0.3, lambda u, t: look(V(STAIR_X + 0.35, step_y(BROKEN) + 0.5, step_z(BROKEN) + 0.15),
                                        V(STAIR_X, step_y(BROKEN), step_z(BROKEN)), 34))              # his foot on the old step
shot(BREAK - 0.3, LIE + 1.0, lambda u, t: look(V(-4.3, 0.9, BD + 1.2), V(-5.7, 0.2, BD + 0.7 - 0.4 * u), 26))   # the fall
shot(LIE + 1.0, GRAB - 2.0, lambda u, t: look(head("ash") + V(0.15, 0.5, 0.6), head("ash"), 38))      # on his back, breathing
shot(GRAB - 2.0, GRAB + 1.5, lambda u, t: look(V(-5.0, -0.3, BD + 0.35), V(-4.7, 0.55, BD + 0.15), 30))  # dark: the hand comes out
shot(GRAB + 1.5, GRAB + 4.0, lambda u, t: look(head("ash") + V(0.6, -0.3, 0.05), head("ash"), 45))    # Ash: terror
shot(GRAB + 4.0, M_DOWN1, lambda u, t: look(V(-5.3, -0.9, BD + 1.0), V(-4.6, 0.7, BD + 0.5), 28))     # the boy, frozen to the waist
shot(M_DOWN1, TOUCH0, lambda u, t: look(head("boy") + V(-0.55, -0.3, 0.05), head("boy"), 45))         # the boy's face, crying
shot(TOUCH0, TOUCH0 + 6, lambda u, t: look(bone("ash", "RightHand") + V(0.25, -0.45, 0.25), bone("ash", "RightHand"), 40))  # the hand on the knee
shot(TOUCH0 + 6, TOUCH1 + 1, lambda u, t: look(V(-4.5 + 0.2 * u, -0.3, BD + 0.3), V(-4.45, 0.7, BD + 0.15), 38))  # the ice melting (only we see it)
shot(TOUCH1 + 1, SWEEP0, lambda u, t: look(V(-6.4, -1.6, BD + 1.6), V(-5.0, 0.4, BD + 0.7), 28))
# 2. the torch finds the father; the finger
shot(SWEEP0, SEE, lambda u, t: look(head("machi") + V(0.35, 0.45, 0.1), torch_target(t), 30))         # over her shoulder, the sweep
shot(SEE, SEE + 4, lambda u, t: look(head("baba") + V(1.6 - 0.5 * u, 0.6, 0.05), head("baba"), 45))   # the frozen old man
shot(SEE + 4, RUN0, lambda u, t: look(head("machi") + V(-0.3, -0.7, 0.0), head("machi"), 45))         # Machi: «baba?»
shot(RUN0, RUN1, lambda u, t: look(V(-7.6, -3.0, BD + 1.6), head("machi"), 28))
shot(RUN1, HANDS - 0.6, lambda u, t: look(head("machi") + V(0.6, 0.5, 0.0), head("baba"), 38))
shot(HANDS - 0.6, CRACK + 1.2, lambda u, t: look(bone("baba", "LeftHand") + V(0.35, 0.3, 0.15), bone("baba", "LeftHand"), 50))  # the hands, the crack
shot(CRACK + 1.2, CRACK + 2.6, lambda u, t: look(V(-6.3, -4.1, BD + 0.35), V(-6.6, -4.4, BD + 0.02), 45))  # the finger shatters on the floor
shot(CRACK + 2.6, A_RUN0 + 0.5, lambda u, t: look(head("machi") + V(0.7, 0.2, 0.05), head("machi"), 40))   # her scream
shot(A_RUN0 + 0.5, A_RUN1 + 3.5, lambda u, t: look(V(-4.4, -3.0, BD + 1.5), V(-6.0, -4.1, BD + 1.0), 28))  # Ash pulls her back
# 3. the palm on the chest
shot(A_RUN1 + 3.5, PALM0 + 2, lambda u, t: look(V(-5.6, -5.3, BD + 1.4), V(-6.6, -4.45, BD + 1.0), 32))
shot(PALM0 + 2, PALM0 + 9, lambda u, t: look(bone("ash", "RightHand") + V(0.45, -0.35, 0.15), bone("ash", "RightHand"), 42))   # palm on the ice
shot(PALM0 + 9, PALM0 + 15, lambda u, t: look(bone("baba", "Spine2") + V(0.75, 0.05, 0.1), bone("baba", "Spine2"), 40))       # ice retreating
shot(PALM0 + 15, PALM1, lambda u, t: look(head("baba") + V(0.55, -0.2, 0.0), head("baba"), 50))       # one eye blinks?
shot(PALM1, LOOKH0, lambda u, t: look(head("machi") + V(-0.4, -0.6, 0.0), head("machi"), 42))         # Machi sees it
shot(LOOKH0, LOOKH1, lambda u, t: look(head("ash") + V(0.55, 0.1, -0.15), (bone("ash", "LeftHand") + bone("ash", "RightHand")) / 2, 40))  # his hands
shot(LOOKH1, SLAM - 0.2, lambda u, t: look(V(-4.8, -2.8, BD + 1.5), head("ash"), 30))
# 4. the slam, the frost, the catch
shot(SLAM - 0.2, SLAM + 2.0, lambda u, t: look(V(STAIR_X + 0.5, 1.1, BD + 0.4), V(STAIR_X, HY0 + 0.6, -0.05), 24))   # up the stairs: the slam
shot(SLAM + 2.0, POUR0 + 4, lambda u, t: look(V(-4.4, -2.0, BD + 1.6), V(-5.6, -3.6, BD + 1.2), 28))
shot(POUR0 + 4, STUMBLE0, lambda u, t: look(V(-5.4, -1.8, BD + 0.25), V(-5.6, 1.0, BD + 0.0), 28))      # frost pouring over the floor
shot(STUMBLE0, CATCH - 2.0, lambda u, t: look(V(-4.3, -4.8, BD + 1.0), head("boy"), 30))                # the boy backs away
shot(CATCH - 2.0, CATCH + 1.0, lambda u, t: look(V(-6.6, -3.2, BD + 0.9), V(-6.75, -4.3, BD + 0.75), 34))  # an inch from the frozen shoulder
shot(CATCH + 1.0, CATCH + 4.0, lambda u, t: look(head("boy") + V(0.5, 0.4, 0.05), head("boy"), 45))
shot(CATCH + 4.0, VALVE0, lambda u, t: look(V(-4.6, -3.4, BD + 1.4), V(-6.2, -4.8, BD + 1.0), 28))
# 5. the gas, the flame, the sleeve, the father wakes
shot(VALVE0, VALVE0 + 6, lambda u, t: look(V(BX + 0.9, BY + 1.5, BD + 1.2), VALVE.location.copy(), 40))   # the red wheel
shot(VALVE0 + 6, BURST - 0.2, lambda u, t: look(head("ash") + V(0.6, 0.5, 0.0), head("ash"), 45))
shot(BURST - 0.2, BURST + 1.5, lambda u, t: look(V(-4.8, -3.9, BD + 1.2), V(BX, BY, BD + 0.7), 24))    # the burst
shot(BURST + 1.5, FIRE1 + 0.5, lambda u, t: look(bone("ash", "RightForeArm") + V(0.6, 0.4, 0.25), bone("ash", "RightForeArm"), 38))  # the sleeve
shot(FIRE1 + 0.5, WAKE - 1, lambda u, t: look(head("baba") + V(0.8, 0.4, 0.05), head("baba"), 42))
shot(WAKE - 1, WAKE + 6, lambda u, t: look(head("baba") + V(0.5, -0.15, 0.0), head("baba"), 50))       # he gasps awake
shot(WAKE + 6, TUNNEL - 2, lambda u, t: look(V(-4.5, -3.0, BD + 1.4), V(-6.5, -4.4, BD + 1.0), 26))
# 6. the tunnel
shot(TUNNEL - 2, TUNNEL + 8, lambda u, t: look(V(-4.2, -3.2, BD + 1.3), V((TX0 + TX1) / 2, Y0, BD + 0.75), 30))
shot(TUNNEL + 8, TUNNEL + 16, lambda u, t: look(head("ash") + V(0.3, 0.6, 0.0), head("ash"), 45))
shot(TUNNEL + 16, END + 1, lambda u, t: look(V((TX0 + TX1) / 2, Y0 + 2.2 - 2.0 * u, BD + 0.85), V((TX0 + TX1) / 2, Y0 - 3.0, BD + 0.75), 32))
exec(open(os.path.join(HERE, "yakh2_tune.py")).read())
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
            if 0.0 < s_ < L - 0.7 and (pt - (p + d * s_)).length < 0.4:
                for o in ch_objects(ch):
                    if not o.hide_render: o.hide_render = True; HIDDEN.append(o)
                break
def render_at(t, path_):
    LAST.clear(); set_time(t); camera(t); hide_blockers()
    sc.render.filepath = path_; t0 = time.time(); bpy.ops.render.render(write_still=True)
    print("frame", path_, round(time.time() - t0, 1), flush=True)

if mode == "still":
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for a in args: render_at(float(a), os.path.join(HERE, "test", f"y2_{float(a):06.2f}.png"))
elif mode == "serve":
    CMD = args[0]; DONE = CMD + ".done"
    while True:
        if os.path.exists(CMD):
            lines = open(CMD).read().split("\n"); os.remove(CMD)
            for ln in lines:
                w = ln.split()
                if not w: continue
                if w[0] == "quit": sys.exit(0)
                if w[0] == "exec": exec(" ".join(w[1:]), globals()); continue
                render_at(float(w[1]), w[2])
            open(DONE, "w").write("ok")
        time.sleep(1)
else:
    f0, f1 = int(args[0]), int(args[1]); out = os.path.join(HERE, "frames", "yakh2"); os.makedirs(out, exist_ok=True)
    for f in range(f0, f1 + 1):
        p = os.path.join(out, f"f_{f:04d}.png")
        if os.path.exists(p): continue
        render_at((f - 1) / FPS, p)
