"""«پرواز بی‌بازگشت» — POV through Arian (aisle seat 6C) on a narrow-body airliner, Mashhad -> Tehran, hijacked by two
young men with one knife towards New York (lines_f.py, timing.json). Puppet cast (hs_cast + a few puppets of the
other films as passengers), Mixamo motion, cel look, Cycles.
Plane axis +y = forward (cockpit), floor z = 0, aisle x = 0. Outside: PIVOT (roll / yaw of the plane) -> OUT (the
world moving past: runway, fields, coast, sea with unknown islands, a cloud layer), the sun hangs on PIVOT.
    ../../cast/bpy.sh scene_f.py --still 40,200,...   -> test/s_XXXX.png
    ../../cast/bpy.sh scene_f.py --save               -> sf.blend (render_f.py renders it)
"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (HERE, ROOT, os.path.join(ROOT, "ep3"), os.path.join(ROOT, "..", "cast"), os.path.join(ROOT, "..", "studio"),
          os.path.join(ROOT, "..", "puppets")):
    sys.path.insert(0, p)
bpy.ops.wm.read_factory_settings(use_empty=True)
import hs_cast as HC   # noqa: E402
import mocap, lipsync  # noqa: E402
import props as P      # noqa: E402
import puppets as PP   # noqa: E402
import cast            # noqa: E402
from lines_f import LINES, END, FPS, fr, T, E  # noqa: E402
from reach import reach  # noqa: E402

cast.STYLE = cast.CARTOON
N = int(END * FPS)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
MOC = os.path.join(ROOT, "..", "mocap")
rnd = random.Random(11)


import time  # noqa: E402
_T0 = time.time()


def stamp(what):
    import resource
    print(f"[{(time.time() - _T0) / 60:6.1f} min, {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.1f} GB] {what}", flush=True)


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def fcurves(o):
    act = o.animation_data.action
    if hasattr(act, "layers") and act.layers:
        return [fc for st in act.layers[0].strips for cb in st.channelbags for fc in cb.fcurves]
    return act.fcurves


def interp(o, kind):
    if o.animation_data and o.animation_data.action:
        for fc in fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = kind


_M = {}


def M(name, rgb, glow=0.12):
    if name not in _M:
        _M[name] = PP.toon_mat("set " + name, rgb, glow)
    return _M[name]


def box(loc, size, mat, name="Set", rot=(0, 0, 0), bevel=0.0):
    return P.box(loc, size, mat if not isinstance(mat, tuple) else M(str(mat), mat), name, rot=rot, bevel=bevel)


def emit(name, rgb, strength):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*rgb, 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0])
    return m, e


def key_strength(node, keys):
    for t, v in keys:
        node.inputs["Strength"].default_value = v
        node.inputs["Strength"].keyframe_insert("default_value", frame=max(1, fr(t)))


C_WALL = M("cabin wall", (0.93, 0.92, 0.88), 0.18)
C_LOW = M("cabin low wall", (0.78, 0.78, 0.76), 0.12)
C_CARPET = M("carpet", (0.24, 0.3, 0.46), 0.08)
C_AISLE = M("aisle carpet", (0.2, 0.24, 0.36), 0.08)
C_SEAT = M("seat fabric", (0.16, 0.26, 0.55), 0.1)
C_HEAD = M("headrest cover", (0.92, 0.92, 0.9), 0.15)
C_PLAST = M("seat plastic", (0.55, 0.56, 0.58), 0.1)
C_BIN = M("bins", (0.95, 0.95, 0.93), 0.18)
C_FRAME = M("window bezel", (0.86, 0.86, 0.84), 0.15)
C_DARK = M("dark panel", (0.12, 0.12, 0.14), 0.05)
C_METAL = M("galley metal", (0.66, 0.68, 0.7), 0.12)
C_DOOR = M("cockpit door", (0.82, 0.82, 0.8), 0.12)
C_WING = M("wing", (0.8, 0.82, 0.85), 0.2)
C_ENG = M("engine", (0.7, 0.72, 0.75), 0.15)

# ------------------------------------------------------------------ the fuselage (a tube with real window holes)
R_F, ZC = 1.95, 1.2
Y0, Y1 = -12.0, 10.9
ROWS = 13
XS = {"A": -1.38, "B": -0.92, "C": -0.46, "D": 0.46, "E": 0.92, "F": 1.38}


def rowy(r):
    return 7.0 - 0.82 * (r - 1)


bm = bmesh.new()
bmesh.ops.create_circle(bm, cap_ends=False, radius=R_F, segments=96)
for v in bm.verts:
    v.co = Vector((v.co.x, 0.0, v.co.y + ZC))
edges = list(bm.edges)
ext = bmesh.ops.extrude_edge_only(bm, edges=edges)
for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]:
    v.co.y += Y1 - Y0
for v in bm.verts:
    v.co.y += Y0
me = bpy.data.meshes.new("Fuselage")
bm.to_mesh(me)
bm.free()
fus = bpy.data.objects.new("Fuselage", me)
sc.collection.objects.link(fus)
fus.data.materials.append(C_WALL)
sol = fus.modifiers.new("thick", "SOLIDIFY")
sol.thickness = 0.06
sol.offset = 1.0
# window cutters: one row of windows per row of seats on each side, plus two in the galley
cut = bmesh.new()
WIN_Y = [rowy(r) + 0.12 for r in range(1, ROWS + 1)] + [7.85]
WZ, WW, WH = 1.17, 0.27, 0.38
for y in WIN_Y:
    for s in (-1, 1):
        mtx = Matrix.Translation((s * (R_F - 0.05), y, WZ)) @ Matrix.Diagonal((0.5, WW, WH, 1.0))
        bmesh.ops.create_cube(cut, size=1.0, matrix=mtx)
cme = bpy.data.meshes.new("Window cutters")
cut.to_mesh(cme)
cut.free()
cutters = bpy.data.objects.new("Window cutters", cme)
sc.collection.objects.link(cutters)
bv = cutters.modifiers.new("round", "BEVEL")
bv.width = 0.09
bv.segments = 4
cutters.hide_render = True
cutters.hide_viewport = True
bo = fus.modifiers.new("windows", "BOOLEAN")
bo.operation = "DIFFERENCE"
bo.object = cutters
bo.solver = "EXACT"
# a white bezel around each window (the plastic lining), and a lower wall colour band
for y in WIN_Y:
    for s in (-1, 1):
        x = s * (R_F - 0.12)
        for dz, h in ((WH / 2 + 0.05, 0.08), (-WH / 2 - 0.05, 0.08)):
            box((x, y, WZ + dz), (0.06, WW + 0.16, h), C_FRAME, "Window bezel", bevel=0.02)
        for dy in (WW / 2 + 0.05, -WW / 2 - 0.05):
            box((x, y + dy, WZ), (0.06, 0.08, WH + 0.18), C_FRAME, "Window bezel", bevel=0.02)
        box((s * (R_F - 0.2), y, 0.55), (0.12, 0.7, 0.9), C_LOW, "Side panel")
box((0, (Y0 + Y1) / 2 - 1.2, -0.05), (3.6, Y1 - Y0 - 2.4, 0.1), C_CARPET, "Floor")
box((0, (Y0 + 8.45) / 2, 0.003), (0.5, 8.45 - Y0, 0.006), C_AISLE, "Aisle carpet")
box((0, Y0 + 0.05, ZC), (4.0, 0.1, 4.0), C_WALL, "Rear wall")
# overhead bins and the light strips under them
L_BIN = 7.6 - (-11.0)
for s in (-1, 1):
    b = box((s * 1.28, (7.6 + -11.0) / 2, 2.02), (0.72, L_BIN, 0.44), C_BIN, "Overhead bin", rot=(0, s * math.radians(-18), 0), bevel=0.04)
    for r in range(1, ROWS + 1):
        box((s * 0.93, rowy(r) - 0.38, 1.86), (0.02, 0.01, 0.4), C_PLAST, "Bin seam")
LIGHT_M, LIGHT_E = emit("Cabin strip", (1.0, 0.93, 0.8), 3.0)
for s in (-1, 1):
    box((s * 0.86, (7.6 + -11.0) / 2, 2.3), (0.05, L_BIN, 0.03), LIGHT_M, "Light strip")
box((0, (7.6 + -11.0) / 2, 2.62), (1.7, L_BIN, 0.06), C_WALL, "Ceiling panel")
# the passenger service units: seatbelt signs (one material for all, keyed on/off) and the PA speaker above row 6
SIGN_M, SIGN_E = emit("Seatbelt sign", (1.0, 0.82, 0.3), 0.0)
key_strength(SIGN_E, [(0, 6.0), (T("07_bardia_ny") + 11.2, 6.0), (T("07_bardia_ny") + 11.25, 0.0),
                      (T("29_captain_empty") - 0.3, 0.0), (T("29_captain_empty") - 0.25, 6.0)])
interp(bpy.data.materials["Seatbelt sign"].node_tree, "CONSTANT")
SIGNS = {}
for r in range(1, ROWS + 1):
    for s in (-1, 1):
        y = rowy(r) - 0.1
        box((s * 0.72, y, 1.79), (0.26, 0.2, 0.05), C_PLAST, "PSU")
        sg = box((s * 0.72, y - 0.04, 1.763), (0.07, 0.05, 0.01), SIGN_M, f"Seatbelt sign {r}{s}")
        SIGNS[(r, s)] = sg
SPK = box((-0.45, rowy(6) + 0.2, 2.585), (0.2, 0.2, 0.03), C_DARK, "PA speaker", bevel=0.01)
for k in range(4):
    box((-0.45, rowy(6) + 0.2 - 0.06 + 0.04 * k, 2.568), (0.16, 0.01, 0.005), C_PLAST, "PA grille")
PA = SPK.location.copy()

# ------------------------------------------------------------------ the seats
def seat(x, y, name):
    box((x, y, 0.38), (0.46, 0.48, 0.12), C_SEAT, name, bevel=0.03)
    box((x, y - 0.29, 0.86), (0.46, 0.1, 0.82), C_SEAT, name + " back", rot=(math.radians(-9), 0, 0), bevel=0.03)
    box((x, y - 0.31, 1.18), (0.44, 0.11, 0.22), C_HEAD, name + " headrest", rot=(math.radians(-9), 0, 0), bevel=0.02)
    box((x, y, 0.16), (0.36, 0.4, 0.3), C_PLAST, name + " base")


for r in range(1, ROWS + 1):
    y = rowy(r)
    for k, x in XS.items():
        seat(x, y, f"Seat {r}{k}")
    for s in (-1, 1):
        for xa in (0.23, 0.69, 1.15, 1.61):
            box((s * xa, y - 0.05, 0.6), (0.05, 0.42, 0.05), C_PLAST, "Armrest")

# ------------------------------------------------------------------ the galley, the cockpit wall and door, the cockpit
YW = 8.45
box((-1.0, YW, 1.2), (1.6, 0.1, 2.6), C_WALL, "Cockpit wall L")
box((1.0, YW, 1.2), (1.6, 0.1, 2.6), C_WALL, "Cockpit wall R")
box((0, YW, 2.35), (0.42, 0.1, 0.9), C_WALL, "Cockpit wall top")
box((1.3, 7.95, 0.5), (0.6, 0.8, 1.0), C_METAL, "Galley unit")
box((-1.3, 7.95, 0.5), (0.6, 0.8, 1.0), C_METAL, "Galley unit")
box((1.3, 7.95, 1.55), (0.6, 0.8, 0.5), C_METAL, "Galley cupboard")
hinge = bpy.data.objects.new("Door hinge", None)
sc.collection.objects.link(hinge)
hinge.location = (0.4, YW + 0.02, 0)
door = box((-0.39, 0, 0.975), (0.78, 0.05, 1.95), C_DOOR, "Cockpit door", bevel=0.01)
door.parent = hinge
box((-0.7, -0.04, 1.0), (0.04, 0.03, 0.12), C_DARK, "Door handle").parent = door
box((-0.39, -0.03, 1.45), (0.12, 0.01, 0.12), C_DARK, "Door peephole").parent = door
T_DOOR = T("14_bardia_go") + 1.6               # the attendant opens the door (Kaveh goes in)
for t, a in ((0, 0), (T_DOOR, 0), (T_DOOR + 0.9, 100)):
    hinge.rotation_euler = (0, 0, math.radians(a))
    hinge.keyframe_insert("rotation_euler", frame=max(1, fr(t)))
# the cockpit: floor, two seats, the instrument panel with screens, the overhead panel, the windshield frame
box((0, 9.7, -0.02), (2.6, 2.6, 0.04), C_DARK, "Cockpit floor")
for x in (-0.5, 0.5):
    box((x, 9.55, 0.42), (0.5, 0.5, 0.14), C_DARK, "Pilot seat", bevel=0.03)
    box((x, 9.25, 0.95), (0.5, 0.12, 0.9), C_DARK, "Pilot seat back", rot=(math.radians(-10), 0, 0), bevel=0.03)
box((0, 10.45, 0.55), (2.8, 0.7, 1.1), C_DARK, "Instrument panel")
box((0, 10.2, 1.12), (2.4, 0.4, 0.06), C_DARK, "Glare shield")
SCR_M, SCR_E = emit("Cockpit screens", (0.35, 0.75, 1.0), 2.2)
for x in (-0.9, -0.45, 0.0, 0.45, 0.9):
    box((x, 10.09, 0.82), (0.34, 0.02, 0.26), SCR_M, "Screen")
ALARM_M, ALARM_E = emit("Fuel alarm", (1.0, 0.08, 0.05), 0.0)
T_ALARM = T("29_captain_empty") - 2.2
ak = [(0, 0.0), (T_ALARM - 0.05, 0.0)]
t = T_ALARM
while t < END:
    ak += [(t, 25.0), (t + 0.35, 0.0)]
    t += 0.7
key_strength(ALARM_E, ak)
interp(bpy.data.materials["Fuel alarm"].node_tree, "CONSTANT")
ALARM = box((0.0, 10.08, 1.02), (0.22, 0.02, 0.07), ALARM_M, "Fuel alarm light")
box((-0.25, 10.08, 1.02), (0.12, 0.02, 0.07), ALARM_M, "Fuel alarm light 2")
box((0, 10.0, 2.45), (1.6, 1.0, 0.12), C_DARK, "Overhead panel")
for x in (-1.2, 1.2):
    box((x, 10.7, 1.55), (0.25, 0.3, 1.1), C_DARK, "Windshield pillar")
box((0, 10.75, 1.5), (0.08, 0.1, 0.8), C_DARK, "Windshield centre post")
box((0, 10.8, 2.25), (3.2, 0.3, 0.6), C_DARK, "Windshield top")

# ------------------------------------------------------------------ outside: the wings and engines (fixed to the plane)
def wing(s):
    bmw = bmesh.new()
    pts = [(s * 1.9, 4.7, -0.45), (s * 16.0, -2.6, 0.35), (s * 16.0, -3.9, 0.35), (s * 1.9, 0.2, -0.45)]
    vs = [bmw.verts.new(p) for p in pts]
    bmw.faces.new(vs if s < 0 else vs[::-1])
    mw = bpy.data.meshes.new("Wing")
    bmw.to_mesh(mw)
    bmw.free()
    o = bpy.data.objects.new("Wing", mw)
    sc.collection.objects.link(o)
    o.data.materials.append(C_WING)
    so = o.modifiers.new("thick", "SOLIDIFY")
    so.thickness = 0.3
    so.offset = -1
    bpy.ops.mesh.primitive_cylinder_add(radius=0.95, depth=3.6, location=(s * 5.6, 3.4, -1.3), rotation=(math.pi / 2, 0, 0))
    en = bpy.context.object
    en.name = "Engine"
    en.data.materials.append(C_ENG)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.7, depth=0.05, location=(s * 5.6, 5.22, -1.3), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(C_DARK)
    box((s * 5.6, 3.6, -0.6), (0.3, 2.2, 0.6), C_ENG, "Pylon")
    return en


ENG_L = wing(-1)
wing(1)

# ------------------------------------------------------------------ outside: the world moving past
PIVOT = bpy.data.objects.new("PIVOT", None)
sc.collection.objects.link(PIVOT)
PIVOT.rotation_mode = "YXZ"
OUT = bpy.data.objects.new("OUT", None)
sc.collection.objects.link(OUT)
OUT.parent = PIVOT


def toon_tex(name, colors, scale, detail=6.0, mapping="Object"):
    """Toon ground material: noise -> colour ramp (patches of fields / water), a little glow so the distance is bright."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    nt.links.new(tc.outputs[mapping], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.interpolation = "CONSTANT"
    els = cr.color_ramp.elements
    while len(els) < len(colors):
        els.new(0.5)
    for i, (pos, rgb) in enumerate(colors):
        els[i].position = pos
        els[i].color = (*[c ** 2.2 for c in rgb], 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    d = nt.nodes.new("ShaderNodeBsdfDiffuse")
    nt.links.new(cr.outputs["Color"], d.inputs["Color"])
    e = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(cr.outputs["Color"], e.inputs["Color"])
    e.inputs["Strength"].default_value = 0.35
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(d.outputs[0], add.inputs[0])
    nt.links.new(e.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


LAND = toon_tex("Land", [(0.0, (0.62, 0.55, 0.38)), (0.42, (0.7, 0.63, 0.44)), (0.5, (0.46, 0.58, 0.3)),
                         (0.58, (0.78, 0.7, 0.5)), (0.66, (0.55, 0.47, 0.33))], 0.0009)
SEA = toon_tex("Sea", [(0.0, (0.06, 0.28, 0.48)), (0.48, (0.08, 0.34, 0.56)), (0.62, (0.12, 0.42, 0.62))], 0.002, detail=3)
GRASS = toon_tex("Airfield grass", [(0.0, (0.48, 0.58, 0.3)), (0.5, (0.56, 0.62, 0.34)), (0.65, (0.68, 0.62, 0.42))], 0.02)
COAST_Y = 29000.0
box((0, (-4000 + COAST_Y) / 2, 0), (60000, COAST_Y + 4000, 1.0), LAND, "Land").parent = OUT
box((0, COAST_Y + 45000, -0.5), (90000, 90000, 1.0), SEA, "Sea").parent = OUT
box((0, 600, 0.6), (900, 4400, 0.2), GRASS, "Airfield").parent = OUT
box((0, 900, 0.75), (45, 3600, 0.1), (0.25, 0.25, 0.27), "Runway").parent = OUT
C_MARK = M("runway marks", (0.96, 0.96, 0.94), 0.4)
for k in range(60):
    box((0, -800 + 60 * k, 0.81), (1.2, 30, 0.02), C_MARK, "Centre line").parent = OUT
for s in (-1, 1):
    box((s * 21, 900, 0.81), (0.9, 3600, 0.02), C_MARK, "Edge line").parent = OUT
for k in range(8):
    o = box((-190 - 40 * (k % 3), -300 + 170 * k, 8), (30 + 12 * (k % 2), 60, 16), (0.82, 0.8, 0.74), "Hangar")
    o.parent = OUT
box((-260, 200, 14), (60, 300, 28), (0.88, 0.86, 0.8), "Terminal").parent = OUT
box((-140, 120, 30), (8, 8, 60), (0.85, 0.85, 0.82), "Tower").parent = OUT
box((-140, 120, 62), (16, 16, 8), (0.2, 0.32, 0.4), "Tower cab").parent = OUT
LAMP = M("runway lamp", (1.0, 0.95, 0.7), 2.5)
for k in range(70):
    for s in (-1, 1):
        box((s * 24, -800 + 55 * k, 1.0), (0.6, 0.6, 0.5), LAMP, "Edge lamp").parent = OUT
# clouds: one joined mesh of flattened puffs on a layer 1700 m up, plus a few higher wisps
CLOUD_Z = 1700.0
cb = bmesh.new()
for i in range(420):
    cx, cy = rnd.uniform(-16000, 16000), rnd.uniform(1500, 48000)
    n = rnd.randint(3, 6)
    sz = rnd.uniform(90, 260)
    for j in range(n):
        p = Vector((cx + rnd.uniform(-1.6, 1.6) * sz, cy + rnd.uniform(-1.2, 1.2) * sz, CLOUD_Z + rnd.uniform(-0.2, 0.5) * sz))
        s_ = sz * rnd.uniform(0.6, 1.1)
        mtx = Matrix.Translation(p) @ Matrix.Diagonal((s_, s_ * rnd.uniform(0.8, 1.3), s_ * 0.45, 1))
        bmesh.ops.create_icosphere(cb, subdivisions=2, radius=1.0, matrix=mtx)
cm = bpy.data.meshes.new("Clouds")
cb.to_mesh(cm)
cb.free()
clouds = bpy.data.objects.new("Clouds", cm)
sc.collection.objects.link(clouds)
clouds.parent = OUT
cmat = PP.toon_mat("clouds", (0.97, 0.97, 0.99), 0.55)
clouds.data.materials.append(cmat)
for p in clouds.data.polygons:
    p.use_smooth = True
# the islands nobody knows (left of the course), sand rims, green hills
C_SAND = M("sand", (0.92, 0.84, 0.6), 0.3)
C_JUNGLE = M("jungle", (0.18, 0.5, 0.24), 0.2)
C_ROCK = M("rock", (0.45, 0.42, 0.38), 0.15)
ISL = [(-2600, 35500, 900), (-5200, 37200, 1400), (-1700, 38600, 600), (-7600, 34800, 700), (2600, 37800, 800),
       (-3900, 40200, 1100), (-900, 41500, 500)]
for i, (x, y, r) in enumerate(ISL):
    for nm, rr, h, mat in (("Island sand", r * 1.12, 6, C_SAND), ("Island", r, 60, C_JUNGLE), ("Island hill", r * 0.45, 260, C_ROCK)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=12, location=(x, y, 0))
        o = bpy.context.object
        o.name = f"{nm} {i}"
        o.scale = (rr * (1 + 0.3 * math.sin(i)), rr, h)
        o.data.materials.append(mat)
        o.parent = OUT
        bpy.ops.object.shade_smooth()

# the plane's path: take-off roll, lift-off, climb, cruise; the turn to New York; the descent through the clouds
V_CRUISE = 230.0


def plane_state(t):
    """(distance flown along +y, height above the ground, roll deg, yaw deg, pitch deg) at film time t."""
    if t < 10.0:
        dist = 0.5 * 7.0 * t * t
    else:
        dist = 350.0 + 70.0 * (t - 10.0) + 0.5 * min(t - 10.0, 25.0) ** 2 * 6.4 + max(0.0, t - 35.0) * 160.0
    h = 3.2
    if t > 8.6:
        h += 26.0 * (t - 8.6) ** 1.55
    h = min(h, 7800.0)
    t_dn = T("29_captain_empty") - 1.0
    if t > t_dn:
        h = 7800.0 - (7800.0 - 380.0) * seg(t, t_dn, END - 6.5)
    pitch = 7.0 * seg(t, 8.2, 9.6) * (1 - seg(t, 30.0, 40.0)) - 4.0 * seg(t, t_dn, t_dn + 4.0)
    t_turn = T("15_captain_ny") + 3.5
    roll = 24.0 * seg(t, t_turn, t_turn + 3.0) * (1 - seg(t, t_turn + 8.0, t_turn + 12.0))
    yaw = -55.0 * seg(t, t_turn + 0.5, t_turn + 11.5)
    return dist, h, roll, yaw, pitch


for f in range(1, N + 1, 2):
    t = (f - 1) / FPS
    dist, h, roll, yaw, pitch = plane_state(t)
    # turbulence near the end
    tb = seg(t, T("29_captain_empty"), T("29_captain_empty") + 3.0)
    roll += tb * (3.0 * math.sin(t * 2.3) + 1.6 * math.sin(t * 5.1))
    pitch += tb * 1.2 * math.sin(t * 3.7)
    PIVOT.rotation_euler = (math.radians(-pitch), math.radians(roll), math.radians(yaw))
    PIVOT.keyframe_insert("rotation_euler", frame=f)
    OUT.location = (0.0, -dist, -h)
    OUT.keyframe_insert("location", frame=f)
interp(PIVOT, "LINEAR")
interp(OUT, "LINEAR")
# the sun (fixed to the sky, so it swings through the windows in the turn) and the sky
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sc.collection.objects.link(sun)
sun.parent = PIVOT
sun.data.energy = 3.6
sun.data.color = (1.0, 0.94, 0.84)
sun.data.angle = math.radians(1.5)
sun.rotation_euler = (Vector((-0.75, 0.45, 0.6))).to_track_quat("Z", "Y").to_euler()
w = bpy.data.worlds.new("Sky")
sc.world = w
w.use_nodes = True
wn = w.node_tree
bg = next(n for n in wn.nodes if n.type == "BACKGROUND")
grad = wn.nodes.new("ShaderNodeTexGradient")
mp = wn.nodes.new("ShaderNodeMapping")
tcw = wn.nodes.new("ShaderNodeTexCoord")
wn.links.new(tcw.outputs["Generated"], mp.inputs["Vector"])
mp.inputs["Rotation"].default_value = (0, math.radians(-90), 0)
wn.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
crw = wn.nodes.new("ShaderNodeValToRGB")
crw.color_ramp.elements[0].position = 0.45
crw.color_ramp.elements[0].color = (0.62, 0.78, 0.95, 1)
crw.color_ramp.elements[1].position = 0.75
crw.color_ramp.elements[1].color = (0.12, 0.32, 0.78, 1)
wn.links.new(grad.outputs["Fac"], crw.inputs["Fac"])
wn.links.new(crw.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.0
# cabin lights (warm area lights), flickering when the engines die
CAB = []
for k, y in enumerate((7.2, 4.6, 2.0, -0.6, -3.2, -5.8)):
    lt = bpy.data.objects.new(f"Cabin light {k}", bpy.data.lights.new(f"Cabin light {k}", "AREA"))
    sc.collection.objects.link(lt)
    lt.location = (0, y, 2.45)
    lt.data.shape = "RECTANGLE"
    lt.data.size, lt.data.size_y = 1.4, 2.4
    lt.data.energy = 140.0
    lt.data.color = (1.0, 0.92, 0.8)
    CAB.append(lt)
for k, y in enumerate((9.6,)):
    lt = bpy.data.objects.new("Cockpit light", bpy.data.lights.new("Cockpit light", "AREA"))
    sc.collection.objects.link(lt)
    lt.location = (0, y, 2.2)
    lt.data.size = 1.2
    lt.data.energy = 60.0
T_FLICK = T("29_captain_empty") - 0.6


def flicker(t):
    if t < T_FLICK:
        return 1.0
    u = t - T_FLICK
    if u < 3.0:
        return 0.25 if int(u * 9) % 3 == 0 else 1.0
    return 0.45 + 0.25 * (math.sin(t * 13.0) > 0.6)


for f in range(1, N + 1):
    t = (f - 1) / FPS
    if t < T_FLICK - 0.2 and f > 1 and f % 48:
        continue
    fl = flicker(t)
    for lt in CAB:
        lt.data.energy = 140.0 * fl
        lt.data.keyframe_insert("energy", frame=f)
    LIGHT_E.inputs["Strength"].default_value = 3.0 * fl
    LIGHT_E.inputs["Strength"].keyframe_insert("default_value", frame=f)
# smoke from the dying left engine
C_SMOKE = M("engine smoke", (0.3, 0.3, 0.32), 0.05)
for k in range(10):
    t0 = T("29_captain_empty") + 1.0 + 1.3 * k
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(-5.6, 1.2, -1.3))
    o = bpy.context.object
    o.name = f"Smoke puff {k}"
    o.data.materials.append(C_SMOKE)
    for t, s, dy in ((0, 0.001, 0), (t0, 0.001, 0), (t0 + 0.05, 0.5, 0), (t0 + 2.2, 2.2, -38.0)):
        o.scale = (s, s, s)
        o.location = (-5.6 + 0.3 * math.sin(k), 1.2 + dy, -1.3 + 0.2 * k % 0.6)
        o.keyframe_insert("scale", frame=max(1, fr(t)))
        o.keyframe_insert("location", frame=max(1, fr(t)))
    o.scale = (0.001, 0.001, 0.001)
    o.keyframe_insert("scale", frame=fr(t0 + 2.3))

# ------------------------------------------------------------------ the cast
SEATS = {"arian": "6C", "daniel": "6B", "sara": "6A", "teacher": "5D", "s4": "4C", "s1": "5A", "s2": "5B",
         "s3": "4A", "s5": "4B", "kaveh": "3E", "bardia": "3D",
         "mom": "2A", "kazemi": "2B", "rezaei": "1E", "anchor": "1D", "kian": "7D", "mahsa": "7E", "me": "8A"}
EXTRA = ("mom", "kazemi", "rezaei", "anchor", "kian", "mahsa", "me")
CH = {}
for k in list(SEATS) + ["attendant", "captain"]:
    CH[k] = PP.spawn(k) if k in EXTRA else HC.spawn(k)
stamp("characters spawned")
CLIP = {}


def clip(n):
    if n not in CLIP:
        CLIP[n] = mocap.load(os.path.join(MOC, n + ".fbx"))
    return CLIP[n]


def hold(who, name, t0, t1, pos, facing, **kw):
    mocap.apply(CH[who], clip(name), start=fr(t0), length=max(1, fr(t1) - fr(t0)), offset=pos, facing=facing, **kw)


def heading(a, b):
    return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))


def move(who, clipname, t0, t1, a, b, z=0.0, f0=None, f1=None, speed=1.0, blend=4):
    a, b = Vector(a), Vector(b)
    hd = math.degrees(math.atan2(-(b - a).x, (b - a).y)) if (b - a).length > 1e-4 else 0.0
    dur = t1 - t0
    if f0 is not None:
        f1 = f0 + ((f1 - f0 + 180) % 360 - 180)

    def place(i):
        u = min(1.0, (i / FPS) / dur)
        u = u * u * (3 - 2 * u)
        p = a.lerp(b, u)
        return (p.x, p.y, z), (hd if f0 is None else f0 + (f1 - f0) * u)
    mocap.apply(CH[who], clip(clipname), start=fr(t0), length=max(1, fr(t1) - fr(t0)), in_place=True, loop=True,
                place=place, blend=blend, speed=speed)


def spot(code):
    return (XS[code[-1]], rowy(int(code[:-1])) - 0.05)


FWD, AFT = 0.0, 180.0
SIT = (0.0, 0.0)                                    # the seated clip sits on cushions at this height
# everyone seated who stays seated (small idle moves, different phases)
STAYS = [k for k in SEATS if k not in ("arian", "daniel", "sara", "teacher", "s4", "kaveh", "bardia")]
CYC = {}                                            # extras: key one cycle of the idle, repeat it (memory + hours)
for i, k in enumerate(STAYS):
    x, y = spot(SEATS[k])
    sp = 0.55 + 0.08 * (i % 3)
    CYC[k] = max(48, int(clip("sitting_idle").seconds / sp * FPS))
    hold(k, "sitting_idle", 0.0, CYC[k] / FPS, (x, y, 0.0), FWD, src_from=(i * 0.7) % 3.5, loop=True, speed=sp)
stamp("extras seated")
for k in ("daniel", "sara"):
    x, y = spot(SEATS[k])
    hold(k, "sitting_idle", 0.0, END + 0.2, (x, y, 0.0), FWD, src_from=1.3 if k == "sara" else 0.2, loop=True, speed=0.6)

# Arian: seated; stands into the aisle for the knife, picks it up, holds it out at Kaveh; sits again
AX, AY = spot("6C")
T_KNIFE_LAND = T("24_behrad_now") + 4.6
T_UP = T_KNIFE_LAND + 0.3
T_PICK0 = T_UP + 2.3
T_PICK = T_PICK0 + 2.6                              # the moment the knife leaves the floor
T_HOLD = T_PICK0 + 4.4
T_SITBACK = T("28_daniel_grab") + 4.2
ASTAND = (AX + 0.36, AY + 0.12)                     # standing in the aisle in front of my seat
hold("arian", "sitting_idle", 0.0, T_UP, (AX, AY, 0.0), FWD, loop=True, speed=0.6)
hold("arian", "sit_to_stand", T_UP, T_PICK0, (AX, AY, 0.0), FWD + 25, speed=1.0, blend=6)
hold("arian", "picking_up", T_PICK0, T_HOLD, (*ASTAND, 0.0), FWD, src_from=0.4, speed=1.6, blend=6)
hold("arian", "breathing_idle", T_HOLD, T_SITBACK, (*ASTAND, 0.0), FWD, loop=True, blend=8)
hold("arian", "sit_to_stand", T_SITBACK, T_SITBACK + 2.3, (AX, AY, 0.0), FWD, src_from=2.29, speed=-1.0, blend=6)
hold("arian", "sitting_idle", T_SITBACK + 2.3, END + 0.2, (AX, AY, 0.0), FWD, loop=True, speed=0.9, blend=8)

# the attendant: galley, serves our row with the cart, back to the galley; grabbed; then cowering by the door
GAL = (0.35, 7.75)
SERVE = (0.0, rowy(6) + 0.95)
T_CART0 = T("03_sara_hungry") - 0.6
T_CART1 = T("04_att_tea") - 0.3
T_BACK0 = E("05_daniel_two") + 0.4
T_BACK1 = T_BACK0 + 4.0
T_GRAB = T("10_bardia_nomove") + 1.6
hold("attendant", "breathing_idle", 0.0, T_CART0, (*GAL, 0.0), AFT, loop=True)
move("attendant", "walking", T_CART0, T_CART1, GAL, SERVE, speed=0.8, blend=6)
hold("attendant", "hands_forward_gesture", T_CART1, T_CART1 + 2.8, (*SERVE, 0.0), heading(SERVE, (AX, AY)), blend=6)
hold("attendant", "breathing_idle", T_CART1 + 2.8, T_BACK0, (*SERVE, 0.0), heading(SERVE, (AX, AY)), loop=True, blend=6)
move("attendant", "walking_backwards", T_BACK0, T_BACK1, SERVE, (0.0, 7.55), f0=AFT, f1=AFT, speed=0.9, blend=6)
hold("attendant", "breathing_idle", T_BACK1, T_GRAB - 0.6, (0.0, 7.55, 0.0), AFT, loop=True, blend=6)
DOORP = (0.0, 8.05)
move("attendant", "walking_backwards", T_GRAB - 0.6, T_GRAB + 0.4, (0.0, 7.55), DOORP, f0=AFT, f1=AFT, speed=1.4, blend=3)
hold("attendant", "terrified", T_GRAB + 0.4, T_DOOR - 1.6, (*DOORP, 0.0), AFT, src_from=6.0, loop=True, blend=4)
hold("attendant", "opening_door_inwards", T_DOOR - 1.6, T_DOOR + 1.2, (0.0, 8.1, 0.0), FWD, blend=6)
CROUCH = (0.75, 7.75)
move("attendant", "sneak_walk", T_DOOR + 1.2, T_DOOR + 2.4, (0.0, 8.1), CROUCH, blend=4)
hold("attendant", "terrified", T_DOOR + 2.4, END + 0.2, (*CROUCH, 0.0), heading(CROUCH, (0, 5.0)), src_from=2.0, loop=True, blend=6)

# Bardia: seated 3D; up at the seatbelt ding, to the attendant, knife at her; holds the front; the fuel row; punched
BX, BY = spot("3D")
T_BUP = T("10_bardia_nomove") - 1.0
BFRONT = (0.0, 7.45)
hold("bardia", "sitting_talking", 0.0, T_BUP, (BX, BY, -0.07), FWD, src_from=6.0, loop=True, speed=0.6)
hold("bardia", "sit_to_stand", T_BUP, T_BUP + 1.4, (BX, BY, 0.0), FWD - 40, speed=1.6, blend=4)
move("bardia", "walking", T_BUP + 1.4, T_GRAB, (BX - 0.25, BY + 0.2), BFRONT, speed=1.3, blend=4)
hold("bardia", "breathing_idle", T_GRAB, T_DOOR + 0.5, (*BFRONT, 0.0), FWD, loop=True, blend=4)
B2 = (0.25, 7.0)
move("bardia", "walking", T_DOOR + 0.5, T_DOOR + 1.6, BFRONT, B2, f0=FWD, f1=AFT, speed=0.8, blend=4)
hold("bardia", "breathing_idle", T_DOOR + 1.6, T("19_bardia_sit") - 0.3, (*B2, 0.0), AFT, loop=True, blend=6)
B3 = (0.05, 5.7)
move("bardia", "walking", T("19_bardia_sit") - 0.3, T("19_bardia_sit") + 1.2, B2, B3, speed=1.2, blend=4)
hold("bardia", "pointing", T("19_bardia_sit") + 1.2, T("19_bardia_sit") + 3.6, (*B3, 0.0), AFT - 40, blend=6)
hold("bardia", "breathing_idle", T("19_bardia_sit") + 3.6, T("21_bardia_dubai") - 0.4, (*B3, 0.0), AFT, loop=True, blend=6)
B4 = (0.0, 6.75)
move("bardia", "walking", T("21_bardia_dubai") - 0.4, T("21_bardia_dubai") + 1.2, B3, B4, f0=AFT, f1=FWD, speed=1.0, blend=4)
hold("bardia", "hands_forward_gesture", T("21_bardia_dubai") + 1.2, T("23_bardia_shut") + 1.0, (*B4, 0.0), FWD, loop=True, blend=6)
T_PUNCH = T("24_behrad_now") + 1.3                 # Behrad's fist lands
move("bardia", "breathing_idle", T("23_bardia_shut") + 1.0, T_PUNCH - 0.4, B4, B4, f0=FWD, f1=AFT, blend=4)
hold("bardia", "getting_smashed", T_PUNCH - 0.4, T_PUNCH + 2.0, (*B4, 0.0), AFT, blend=2)
BFLOOR = (0.0, 7.55)
hold("bardia", "laying_breathless", T_PUNCH + 2.0, END + 0.2, (*BFLOOR, 0.0), AFT, loop=True, blend=8)

# Kaveh: seated 3E, whispers; follows Bardia, goes into the cockpit; in the doorway; runs at me; tackled; on the floor
KX, KY = spot("3E")
T_KUP = T("12_bardia_door") + 1.5
hold("kaveh", "sitting_talking", 0.0, T_KUP, (KX, KY, -0.07), FWD, src_from=12.0, loop=True, speed=0.7)
hold("kaveh", "sit_to_stand", T_KUP, T_KUP + 1.6, (KX, KY, 0.0), FWD - 50, speed=1.4, blend=4)
KQ = (0.15, 6.6)
move("kaveh", "walking", T_KUP + 1.6, T_KUP + 3.4, (KX - 0.3, KY + 0.2), KQ, speed=1.0, blend=4)
hold("kaveh", "nervously_look_around", T_KUP + 3.4, T_DOOR + 0.9, (*KQ, 0.0), FWD, loop=True, blend=6)
KIN = (0.3, 9.25)
move("kaveh", "walking", T_DOOR + 0.9, T_DOOR + 2.9, KQ, KIN, speed=1.0, blend=4)
hold("kaveh", "breathing_idle", T_DOOR + 2.9, T("20_kaveh_dubai") - 1.0, (*KIN, 0.0), FWD, loop=True, blend=6)
KDOOR = (0.05, 8.35)
move("kaveh", "walking", T("20_kaveh_dubai") - 1.0, T("20_kaveh_dubai"), KIN, KDOOR, f0=FWD, f1=AFT, blend=4)
hold("kaveh", "hands_forward_gesture", T("20_kaveh_dubai"), T("22_kaveh_youSaid"), (*KDOOR, 0.0), AFT, loop=True, blend=6)
hold("kaveh", "crying", T("22_kaveh_youSaid"), T_KNIFE_LAND + 1.5, (*KDOOR, 0.0), AFT, loop=True, blend=6)
KAT = (0.05, AY + 1.05)                            # one step from me
T_KRUN = T("26_kaveh_give") - 2.6
move("kaveh", "walking", T_KNIFE_LAND + 1.5, T_KRUN, KDOOR, (0.4, 7.9), f0=AFT, f1=AFT, speed=1.0, blend=4)
move("kaveh", "walking", T_KRUN, T("26_kaveh_give"), (0.4, 7.9), KAT, speed=1.45, blend=3)
hold("kaveh", "hands_forward_gesture", T("26_kaveh_give"), T("28_daniel_grab") + 0.9, (*KAT, 0.0), AFT, loop=True, blend=6)
T_TACKLE = T("28_daniel_grab") + 0.9
hold("kaveh", "getting_smashed", T_TACKLE, T_TACKLE + 2.2, (*KAT, 0.0), AFT + 70, blend=2)
KFLOOR = (0.25, AY + 2.05)
hold("kaveh", "laying_breathless", T_TACKLE + 2.2, END + 0.2, (*KFLOOR, 0.0), AFT + 70, loop=True, blend=8)

# the teacher: seated 5D; whispers to us; stands into the aisle about the fuel; sits again; tackles Kaveh, kneels on him
TX, TY = spot("5D")
TSTAND = (TX - 0.3, TY + 0.15)
T_TUP = T("18_teacher_fuel") - 1.6
hold("teacher", "sitting_idle", 0.0, T("17_teacher_down") - 0.5, (TX, TY, 0.0), FWD, loop=True, speed=0.6)
hold("teacher", "sitting_talking", T("17_teacher_down") - 0.5, T_TUP, (TX, TY, -0.07), FWD + 150, src_from=3.0, blend=8)
hold("teacher", "sit_to_stand", T_TUP, T_TUP + 1.6, (TX, TY, 0.0), FWD + 30, speed=1.4, blend=4)
hold("teacher", "hands_forward_gesture", T_TUP + 1.6, E("18_teacher_fuel") + 0.6, (*TSTAND, 0.0), FWD, loop=True, blend=6)
T_TSIT = E("19_bardia_sit") + 0.2
hold("teacher", "breathing_idle", E("18_teacher_fuel") + 0.6, T_TSIT, (*TSTAND, 0.0), FWD, loop=True, blend=6)
hold("teacher", "sit_to_stand", T_TSIT, T_TSIT + 2.2, (TX, TY, 0.0), FWD, src_from=2.29, speed=-1.05, blend=6)
hold("teacher", "sitting_idle", T_TSIT + 2.2, T_TACKLE - 1.3, (TX, TY, 0.0), FWD, loop=True, speed=0.9, blend=6)
hold("teacher", "sit_to_stand", T_TACKLE - 1.3, T_TACKLE - 0.2, (TX, TY, 0.0), FWD + 60, speed=2.0, blend=3)
hold("teacher", "cross_punch", T_TACKLE - 0.2, T_TACKLE + 1.4, (TX - 0.35, TY + 0.25, 0.0), heading((TX, TY), KAT) + 10, src_from=0.4, blend=3)
hold("teacher", "kneeling_idle", T_TACKLE + 1.4, END + 0.2, (KFLOOR[0] + 0.15, KFLOOR[1] - 0.55, 0.0), FWD + 20, loop=True, blend=8)

# Behrad (s4, 4C): stands, rushes Bardia, punches; kneels on him
SX4, SY4 = spot("4C")
T_RUSH = T("24_behrad_now") - 0.6
hold("s4", "sitting_idle", 0.0, T_RUSH, (SX4, SY4, 0.0), FWD, loop=True, speed=0.7)
hold("s4", "sit_to_stand", T_RUSH, T_RUSH + 0.9, (SX4, SY4, 0.0), FWD + 30, speed=2.4, blend=3)
BHIT = (0.0, B4[1] - 0.95)
move("s4", "walking", T_RUSH + 0.9, T_PUNCH - 0.7, (SX4 + 0.3, SY4 + 0.1), BHIT, speed=1.8, blend=3)
hold("s4", "cross_punch", T_PUNCH - 0.7, T_PUNCH + 1.3, (*BHIT, 0.0), FWD, src_from=0.2, blend=2)
move("s4", "walking", T_PUNCH + 1.3, T_PUNCH + 2.4, BHIT, (0.0, BFLOOR[1] - 0.6), speed=1.2, blend=4)
hold("s4", "kneeling_idle", T_PUNCH + 2.4, END + 0.2, (0.0, BFLOOR[1] - 0.6, 0.0), FWD, loop=True, blend=8)

# the captain flies (seen through the open door)
hold("captain", "driving", 0.0, END + 0.2, (-0.5, 9.5, 0.0), FWD, loop=True, speed=0.7)
for ch in CH.values():
    if ch.rig.animation_data and ch.rig.animation_data.action:
        for fc in fcurves(ch.rig):
            if fc.data_path in ("location", "rotation_euler"):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"

# ------------------------------------------------------------------ props: the cart, the knife (in the sleeve, flying, in my hand)
cart = box((0, 0, 0.5), (0.36, 0.72, 0.95), C_METAL, "Cart", bevel=0.02)
box((0, 0, 0.99), (0.34, 0.6, 0.03), C_DARK, "Cart top").parent = cart
for k in range(3):
    box((0.06 * (k - 1), -0.1, 1.07), (0.05, 0.05, 0.12), (0.95, 0.95, 0.95), "Cup").parent = cart
cart.location = (0, 7.9, 0)
att = CH["attendant"].rig
for f in range(fr(T_CART0) - 2, fr(T_BACK1) + 3):
    sc.frame_set(f)
    pv = (att.matrix_world @ att.pose.bones["pelvis"].matrix).translation if "pelvis" in att.pose.bones else att.location
    cart.location = (0.0, pv.y - 0.62, 0.0)
    cart.keyframe_insert("location", frame=f)
C_BLADE = M("blade", (0.86, 0.88, 0.92), 0.6)
C_GRIP = M("knife grip", (0.08, 0.06, 0.05), 0.05)


def knife(name):
    root = bpy.data.objects.new(name, None)
    sc.collection.objects.link(root)
    for o in (box((0, 0.11, 0), (0.008, 0.15, 0.028), C_BLADE, name + " blade"),
              box((0, -0.01, 0), (0.022, 0.1, 0.026), C_GRIP, name + " grip", bevel=0.005)):
        o.parent = root
    return root


def to_bone(o, who, bone, loc, rot):
    o.parent = CH[who].rig
    o.parent_type = "BONE"
    o.parent_bone = bone
    o.location = loc
    o.rotation_euler = rot


def show(o, keys):
    for t, v in keys:
        s = 1.0 if v else 0.001
        o.scale = (s, s, s)
        o.keyframe_insert("scale", frame=max(1, fr(t)))
    interp(o, "CONSTANT")


T_FLY = T_PUNCH + 0.15
kb_ = knife("Knife Bardia")
to_bone(kb_, "bardia", "hand_r", (0.0, 0.04, 0.03), (0, 0, 0))
show(kb_, [(0, True), (T_FLY, False)])
kf = knife("Knife flying")
show(kf, [(0, False), (T_FLY, True), (T_PICK, False)])
KNIFE_FLOOR = Vector((AX + 0.4, AY + 0.55, 0.02))
sc.frame_set(fr(T_FLY))
p0 = (CH["bardia"].rig.matrix_world @ CH["bardia"].rig.pose.bones["hand_r"].matrix).translation.copy()
LAND = Vector((0.05, KNIFE_FLOOR.y + 1.1, 0.02))
for f in range(fr(T_FLY), fr(T_KNIFE_LAND) + 1):
    t = (f - 1) / FPS
    u = (t - T_FLY) / (T_KNIFE_LAND - 0.7 - T_FLY)
    if u <= 1.0:
        p = p0.lerp(LAND, u)
        p.z = p0.z * (1 - u) + 0.02 * u + 0.9 * math.sin(math.pi * u)
        kf.rotation_euler = (0.3 * t, 0.2, 14.0 * t)
    else:
        v = seg(t, T_KNIFE_LAND - 0.7, T_KNIFE_LAND)
        p = LAND.lerp(KNIFE_FLOOR, v)
        kf.rotation_euler = (math.pi / 2, 0, 14.0 * (T_KNIFE_LAND - 0.7) + 3.0 * v)
    kf.location = p
    kf.keyframe_insert("location", frame=f)
    kf.keyframe_insert("rotation_euler", frame=f)
km = knife("Knife me")
to_bone(km, "arian", "hand_r", (0.0, 0.05, 0.03), (0, 0, 0))
show(km, [(0, False), (T_PICK, True)])
# arms: Bardia's knife hand at the attendant, then at the passengers; my knife hand at Kaveh; Daniel points out
_b, _a = CH["bardia"].rig, CH["attendant"].rig


HEADS = {}                                          # head positions per frame, filled while the camera is keyed


def head_of(who):
    rig = CH[who].rig

    def f_(f):
        h = HEADS.get(who, {}).get(f)
        if h is None:
            h = (rig.matrix_world @ rig.pose.bones["head"].matrix).translation
        return h + Vector((0, 0, 0.1))
    return f_


def bone_at(who, b, off=(0, 0, 0)):
    rig = CH[who].rig
    return lambda f: (rig.matrix_world @ rig.pose.bones[b].matrix).translation + Vector(off)


def wgt(t0, t1, t2, t3):
    return lambda f: seg((f - 1) / FPS, t0, t1) * (1 - seg((f - 1) / FPS, t2, t3))


reach(_b, "r", fr(T_GRAB - 0.3), fr(T_DOOR + 0.6), bone_at("attendant", "neck_01", (0.0, -0.22, -0.05)),
      wgt(T_GRAB - 0.3, T_GRAB + 0.2, T_DOOR, T_DOOR + 0.6))
reach(_b, "r", fr(T_DOOR + 1.6), fr(T("21_bardia_dubai") - 0.2), lambda f: Vector((0.1, 3.0, 1.35)),
      wgt(T_DOOR + 1.6, T_DOOR + 2.4, T("21_bardia_dubai") - 0.8, T("21_bardia_dubai") - 0.2))
reach(CH["arian"].rig, "r", fr(T_HOLD - 0.4), fr(T_SITBACK + 0.6), head_of("kaveh"),
      wgt(T_HOLD - 0.4, T_HOLD + 0.4, T_SITBACK - 0.2, T_SITBACK + 0.6))
WINDOW_OUT = Vector((-4.0, AY + 0.6, 0.2))
reach(CH["daniel"].rig, "r", fr(T("31_daniel_island") - 0.4), fr(E("31_daniel_island") + 1.0), lambda f: WINDOW_OUT,
      wgt(T("31_daniel_island") - 0.4, T("31_daniel_island") + 0.4, E("31_daniel_island"), E("31_daniel_island") + 1.0))

# ------------------------------------------------------------------ hide my head: the camera sits there
ar = CH["arian"]
arig = ar.rig
hb = arig.pose.bones["head"]
hb.scale = (0.001, 0.001, 0.001)
hb.keyframe_insert("scale", frame=1)
nb = arig.pose.bones["neck_01"]
nb.scale = (0.2, 0.2, 0.2)
nb.keyframe_insert("scale", frame=1)


def obj_at(o, off=(0, 0, 0)):
    return lambda f: o.matrix_world.translation + Vector(off)


WIN_SARA = Vector((-1.9, rowy(6) + 0.12, WZ))
OUTSIDE = Vector((-12.0, AY + 3.0, -2.5))
FRONT = Vector((0.0, 8.2, 1.35))
COCKPIT = Vector((0.0, 10.4, 1.0))
SIGN6 = SIGNS[(6, -1)].location.copy()
ISLAND = lambda f: (OUT.matrix_world @ Vector((-2600, 35500, 0)))   # noqa: E731
stamp("motion done")
LOOK = [
    (0.0, OUTSIDE, 0.0),                                   # the runway racing past (Sara's window)
    (5.0, OUTSIDE + Vector((0, 0, -1.5)), 1.5),            # lift-off: the ground drops away
    (T("01_captain_welcome") - 0.4, PA, 0.6),              # the captain: the speaker above me
    (T("01_captain_welcome") + 3.4, OUTSIDE, 1.2),         # ...the city far below
    (T("02_daniel_sandwich") - 0.3, head_of("daniel"), 0.5),
    (T("03_sara_hungry") - 0.2, head_of("sara"), 0.5),
    (T("04_att_tea") - 1.6, head_of("attendant"), 0.6),    # the cart arrives
    (T("05_daniel_two") - 0.2, head_of("daniel"), 0.4),
    (E("05_daniel_two") + 0.3, head_of("attendant"), 0.4),
    (T("06_kaveh_sure") - 0.3, head_of("kaveh"), 0.6),     # two young men whispering, two rows ahead
    (T("07_bardia_ny") - 0.1, head_of("bardia"), 0.5),
    (E("07_bardia_ny") - 1.2, obj_at(kb_), 0.6),           # ...the blade in his sleeve
    (T("08_arian_knife") + 0.5, head_of("daniel"), 0.5),
    (T("09_daniel_dream") + 2.2, obj_at(kb_), 0.5),
    (T("10_bardia_nomove") - 2.4, SIGN6, 0.4),             # ding: the seatbelt sign goes off
    (T("10_bardia_nomove") - 1.1, head_of("bardia"), 0.4),  # he stands up
    (T_GRAB - 0.2, head_of("attendant"), 0.5),             # the knife at her
    (T("12_bardia_door") - 0.2, head_of("bardia"), 0.5),
    (T("13_kaveh_shake") - 0.2, head_of("kaveh"), 0.5),
    (T("14_bardia_go") - 0.1, head_of("bardia"), 0.4),
    (T_DOOR - 0.6, FRONT, 0.5),                            # the cockpit door opens
    (T_DOOR + 1.4, COCKPIT, 0.6),                          # the captain at the controls
    (T("15_captain_ny") - 0.3, PA, 0.6),                   # the speaker: «...به سمت نیویورک»
    (T("15_captain_ny") + 3.6, OUTSIDE + Vector((0, 4, 3)), 1.0),   # the plane banks hard
    (T("16_sara_ny") - 0.2, head_of("sara"), 0.4),
    (T("17_teacher_down") - 0.3, head_of("teacher"), 0.5),
    (T_TUP + 0.4, head_of("teacher"), 0.4),                # the teacher stands up
    (T("19_bardia_sit") - 0.4, head_of("bardia"), 0.5),
    (T("20_kaveh_dubai") - 0.2, head_of("kaveh"), 0.6),
    (T("21_bardia_dubai") - 0.1, head_of("bardia"), 0.4),
    (T("22_kaveh_youSaid") - 0.1, head_of("kaveh"), 0.4),
    (T("23_bardia_shut") - 0.1, head_of("bardia"), 0.3),
    (T("24_behrad_now") - 0.4, head_of("s4"), 0.3),        # Behrad jumps him
    (T_PUNCH - 0.3, head_of("bardia"), 0.3),
    (T_FLY + 0.2, obj_at(kf), 0.25),                       # the knife flies...
    (T_KNIFE_LAND + 0.3, obj_at(kf), 0.3),                 # ...at my feet
    (T("25_sara_knife") + 0.1, head_of("sara"), 0.35),
    (T_PICK0 + 0.2, obj_at(kf), 0.4),                      # I pick it up
    (T_PICK + 0.6, head_of("kaveh"), 0.5),                 # Kaveh comes at me
    (T("28_daniel_grab") - 0.1, head_of("daniel"), 0.3),
    (T_TACKLE - 0.3, head_of("kaveh"), 0.3),               # the teacher takes him down
    (T_SITBACK + 0.4, head_of("teacher"), 0.5),
    (T_ALARM - 0.2, COCKPIT, 0.5),                         # the fuel alarm in the cockpit
    (T("29_captain_empty") - 0.1, PA, 0.4),
    (T("29_captain_empty") + 2.4, obj_at(ENG_L, (0, -2.0, 0)), 0.8),   # the left engine dies, smoking
    (T("30_kaveh_sorry") - 0.3, head_of("kaveh"), 0.6),
    (E("30_kaveh_sorry") + 0.6, OUTSIDE + Vector((0, 6, -2)), 1.0),   # down through the clouds
    (T("31_daniel_island") - 0.3, head_of("daniel"), 0.4),
    (T("31_daniel_island") + 1.6, ISLAND, 0.9),            # the islands
    (T("33_captain_brace") - 0.2, PA, 0.4),
    (T("33_captain_brace") + 1.4, Vector((AX, AY + 0.9, 0.55)), 0.7),   # head down, brace
]
ZOOM = [(0.0, 26.0), (4.0, 30.0), (T("01_captain_welcome") - 0.4, 22.0), (T("01_captain_welcome") + 0.3, 48.0),
        (T("01_captain_welcome") + 3.0, 48.0), (T("01_captain_welcome") + 3.6, 22.0), (T("04_att_tea") - 1.6, 18.0),
        (T("06_kaveh_sure") - 0.3, 18.0), (T("06_kaveh_sure") + 0.5, 34.0), (E("07_bardia_ny") - 1.2, 34.0),
        (E("07_bardia_ny") - 0.4, 72.0), (T("08_arian_knife") + 0.4, 72.0), (T("08_arian_knife") + 0.9, 20.0),
        (T("09_daniel_dream") + 2.1, 20.0), (T("09_daniel_dream") + 2.7, 66.0), (T("10_bardia_nomove") - 2.5, 66.0),
        (T("10_bardia_nomove") - 2.3, 58.0), (T("10_bardia_nomove") - 1.2, 58.0), (T("10_bardia_nomove") - 0.8, 24.0),
        (T_GRAB, 34.0), (T("14_bardia_go") + 0.4, 34.0), (T_DOOR - 0.5, 30.0), (T_DOOR + 1.6, 46.0),
        (T("15_captain_ny") - 0.4, 40.0), (T("15_captain_ny") + 0.3, 48.0), (T("15_captain_ny") + 3.2, 48.0),
        (T("15_captain_ny") + 3.8, 20.0), (T("17_teacher_down") - 0.4, 20.0), (T("19_bardia_sit") - 0.4, 22.0),
        (T("20_kaveh_dubai") - 0.3, 30.0), (T("23_bardia_shut") + 1.0, 30.0), (T("24_behrad_now") - 0.4, 22.0),
        (T_FLY + 0.2, 20.0), (T_KNIFE_LAND, 20.0), (T_KNIFE_LAND + 0.4, 52.0), (T("25_sara_knife"), 52.0),
        (T("25_sara_knife") + 0.3, 20.0), (T_ALARM - 0.3, 20.0), (T_ALARM + 0.3, 46.0), (T("29_captain_empty") - 0.2, 46.0),
        (T("29_captain_empty") + 0.2, 42.0), (T("29_captain_empty") + 2.2, 42.0), (T("29_captain_empty") + 3.0, 34.0),
        (T("30_kaveh_sorry") - 0.4, 22.0), (T("31_daniel_island") + 1.5, 22.0), (T("31_daniel_island") + 2.6, 40.0),
        (T("33_captain_brace") - 0.3, 34.0), (T("33_captain_brace") + 0.2, 22.0), (END, 20.0)]


def lens_at(t):
    for (a, la), (b, lb) in zip(ZOOM, ZOOM[1:]):
        if a <= t <= b:
            return la + (lb - la) * seg(t, a, b)
    return ZOOM[-1][1]


SHAKES = [(T_GRAB, 0.012, 1.0), (T_PUNCH, 0.03, 1.2), (T_TACKLE, 0.03, 1.2), (T_PICK0, 0.012, 1.0)]


def shake(t):
    sx = sy = 0.0
    if t < 9.0:                                            # the runway rumble
        a = 0.004 + 0.006 * seg(t, 0, 8)
        sx += a * math.sin(61 * t)
        sy += a * 0.7 * math.sin(47 * t + 1.1)
    for t0, amp, dur in SHAKES:
        u = t - t0
        if 0 <= u <= dur:
            a = amp * math.exp(-u / 0.35)
            sx += a * math.sin(53 * t)
            sy += a * 0.7 * math.sin(41 * t + 1.3)
    tb = seg(t, T("29_captain_empty") + 0.5, T("29_captain_empty") + 3.0)
    tb += 1.5 * seg(t, T("33_captain_brace"), END - 6.5)
    sx += tb * 0.012 * (math.sin(17 * t) + 0.6 * math.sin(31 * t + 0.4))
    sy += tb * 0.009 * math.sin(23 * t + 1.7)
    return sx, sy


cam = bpy.data.objects.new("Cam POV", bpy.data.cameras.new("Cam POV"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_start = 0.03
cam.data.clip_end = 90000.0
cam.data.sensor_width = 36
cam.rotation_mode = "QUATERNION"
_rnd = random.Random(7)
eye_s = d_prev = None
for f in range(1, N + 1):
    t = (f - 1) / FPS
    sc.frame_set(f)
    for w_, c_ in CH.items():
        HEADS.setdefault(w_, {})[f] = (c_.rig.matrix_world @ c_.rig.pose.bones["head"].matrix).translation.copy()
    hw = (arig.matrix_world @ hb.matrix).translation
    k = max(i for i, l in enumerate(LOOK) if l[0] <= t)

    def target(i):
        v = LOOK[i][1]
        return v(f) if callable(v) else v
    d1 = target(k) - hw
    fwd = Vector((d1.x, d1.y, 0)).normalized()
    eye = hw + Vector((0, 0, 0.1)) + fwd * 0.08
    eye_s = eye if eye_s is None else eye_s.lerp(eye, 0.45)
    d1 = (target(k) - eye_s).normalized()
    if k > 0:
        d0 = (target(k - 1) - eye_s).normalized()
        d = d0.lerp(d1, seg(t, LOOK[k][0], LOOK[k][0] + LOOK[k][2])).normalized()
    else:
        d = d1
    d_prev = d if d_prev is None else d_prev.lerp(d, 0.5).normalized()
    dz = max(d_prev.z, -0.72)
    hz = Vector((d_prev.x, d_prev.y, 0)).normalized() * math.sqrt(1 - dz * dz)
    q = Vector((hz.x, hz.y, dz)).to_track_quat("-Z", "Y")
    sx, sy = shake(t)
    q.rotate(Matrix.Rotation(sx + 0.002 * _rnd.uniform(-1, 1), 4, "X"))
    q.rotate(Matrix.Rotation(sy, 4, "Z"))
    # the cabin tilts with the plane: the horizon in the windows is the world's, but my head rolls a little with it
    _, _, roll, _, _ = plane_state(t)
    q.rotate(Matrix.Rotation(math.radians(-0.15 * roll), 4, d_prev))
    cam.location = eye_s
    cam.rotation_quaternion = q
    cam.data.lens = lens_at(t)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
for fc in list(fcurves(cam)) + list(fcurves(cam.data)):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
EYE = {}

# ------------------------------------------------------------------ faces (lips follow the real voices)
stamp("camera done")
LS = lipsync.Voices(fps=FPS)
for a, b, who, text, fn in LINES:
    LS.add(who, os.path.join(HERE, "voices", fn + ".mp3"), a)
T_PANIC = T_GRAB - 0.3
SCREAM = [(T_GRAB - 0.2, T_GRAB + 1.6), (T_PUNCH - 0.2, T_PUNCH + 1.2), (T("33_captain_brace") + 1.0, END - 6.5)]


def look_target(who, f, t):
    me = cam.matrix_world.translation if False else None
    if who == "captain":
        return Vector((0, 20, 1.3))
    if who in ("daniel", "sara"):
        if T("31_daniel_island") - 0.5 <= t <= T("32_arian_map") + 4 or t < 6.0:
            return OUTSIDE
        if T_PANIC <= t:
            return head_of("bardia")(f) if t < T_PUNCH + 1.0 else head_of("kaveh")(f)
        return head_of("arian")(f) + Vector((0, 0, 0.6))
    if who == "attendant":
        return head_of("bardia")(f) if T_GRAB <= t < T_DOOR else Vector((AX, AY, 1.2))
    if who == "bardia":
        if t < T_BUP:
            return head_of("kaveh")(f)
        if t < T_DOOR:
            return head_of("attendant")(f)
        if T("20_kaveh_dubai") - 1.0 <= t < T_PUNCH - 0.4:
            return head_of("kaveh")(f) if t > T("21_bardia_dubai") - 0.4 or t < T("21_bardia_dubai") - 0.4 and t > T("20_kaveh_dubai") else head_of("teacher")(f)
        return head_of("teacher")(f)
    if who == "kaveh":
        if t < T_KUP:
            return head_of("bardia")(f)
        if t < T("20_kaveh_dubai") - 1.0:
            return head_of("bardia")(f)
        return Vector((AX, AY, 1.2)) if t > T_KNIFE_LAND else head_of("bardia")(f)
    if who == "teacher":
        if T("17_teacher_down") - 0.5 <= t < T_TUP:
            return Vector((AX, AY, 1.2))
        return head_of("bardia")(f) if t < T_TACKLE else head_of("kaveh")(f)
    if who == "s4":
        return head_of("bardia")(f)
    if t > T_PANIC:
        return head_of("bardia")(f) if t < T_PUNCH + 1.0 else FRONT
    return Vector((0, 20, 1.3))


MASKLESS_SCARED = ("daniel", "sara", "s1", "s2", "s3", "s5", "mom", "kazemi", "rezaei", "anchor", "kian", "mahsa", "me", "attendant")
for who, ch in CH.items():
    if who == "arian":
        continue
    step = 3 if who in EXTRA + ("s1", "s2", "s3", "s5", "captain") else 1
    for f in list(range(1, N + 1, step)) + ([N] if (N - 1) % step else []):
        t = (f - 1) / FPS
        lv = LS.level(who, t)
        scared = t > T_PANIC - 0.3
        worry = 0.0
        if who in MASKLESS_SCARED and scared:
            worry = 0.95
        elif who == "kaveh":
            worry = 0.7 if t < T_KNIFE_LAND else 1.0
        elif who == "teacher" and scared:
            worry = 0.6
        elif who == "captain":
            worry = 0.4 if t > T_DOOR else 0.0
        st = dict(t=t, seed=ch.seed, talking=lv if lv > 0.05 else False, look_at=look_target(who, f, t), worry=worry)
        st["brows"] = "angry" if who == "bardia" and t > T_BUP else ("worried" if worry > 0.3 else "neutral")
        if who in MASKLESS_SCARED and any(a <= t <= b for a, b in SCREAM) and lv < 0.05:
            st["scream"] = 0.85
        ch.face_pose(f, t, st)
    ch.flush()
sc.frame_set(1)
for who, ch in CH.items():
    HC.finish(ch, outline=0.0016 if who == "arian" else 0.004, smile=0 if who == "arian" else 0.15,
              keep_head=(who == "arian"))
# ------------------------------------------------------------------ a full plane: every other seat taken
stamp("faces done")
import crowd  # noqa: E402
TAKEN = set(SEATS.values())
FREE = [spot(f"{r}{k}") for r in range(1, ROWS + 1) for k in XS if f"{r}{k}" not in TAKEN]


def sway(t):
    for t0 in (T_GRAB, T_PUNCH, T_TACKLE):
        if t0 - 0.2 <= t <= t0 + 3.0:
            return 4.0
    if t > T("29_captain_empty"):
        return 3.5
    return 1.2


PAX = crowd.fill(FREE, clip("sitting_idle"), sway, fps=FPS, end=END + 1)
print("crowd:", len(PAX), "passengers")
for c in CLIP.values():
    bpy.data.objects.remove(c.arm)
for k, L in CYC.items():                              # repeat the extras' one idle cycle over the whole film
    for fc in fcurves(CH[k].rig):
        if fc.data_path.startswith("pose.bones") and len(fc.keyframe_points) > 1 and \
                max(kp.co[0] for kp in fc.keyframe_points) <= L + 2 and not fc.modifiers:
            fc.modifiers.new("CYCLES")
stamp("crowd + cycles done")
sc.render.engine = "CYCLES"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = -0.2
sc.render.resolution_x, sc.render.resolution_y = 1280, 720

args = sys.argv
if "--save" in args:                                   # save first: a still render must never lose hours of build
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "sf.blend"))
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
