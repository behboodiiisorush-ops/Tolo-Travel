"""«پرواز بی‌بازگشت ۲ — جزیره» (STORY.md, lines_f2.py): POV through Arian, straight after the impact of part 1.
1 the flooded cabin (the plane lies tilted in a lagoon, water knee-deep, masks hanging, green light),
2 up the aisle to the open front door, the slide, 3 the beach: the count, Bardia is missing, 4 the runway under the
sand, 5 Kaveh's confession (I kneel in front of him with the knife), 6 night: a fire, a light on the hill, the
radio, 7 Bardia at the water's edge looks at me.  Scenes are joined by short blinks (post).
The camera looks at eye level (the user, 2026-12-07: «سر دوربین خیلی بالاست، معمولی باشه که همه چی دیده بشه»):
targets at face height, the pitch clamped to -17°..+7° except two short looks down (the asphalt, the radio).
World: level, sand at z = G for x < -10, the lagoon (water at z = WL) everywhere else. The cabin (built in the
coordinates of part 1: floor z = 0, aisle x = 0, nose +y) hangs under CABIN, which tilts it into the water.
    ../../cast/bpy.sh scene_f2.py --still 40,200,...   -> test/s_XXXX.png
    ../../cast/bpy.sh scene_f2.py --save               -> sf2.blend
"""
import bpy, bmesh, sys, os, math, random, time
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (HERE, ROOT, os.path.join(ROOT, "flight"), os.path.join(ROOT, "ep3"), os.path.join(ROOT, "..", "cast"),
          os.path.join(ROOT, "..", "studio"), os.path.join(ROOT, "..", "puppets")):
    sys.path.insert(0, p)
bpy.ops.wm.read_factory_settings(use_empty=True)
import hs_cast as HC   # noqa: E402
import mocap, lipsync  # noqa: E402
import props as P      # noqa: E402
import puppets as PP   # noqa: E402
import cast            # noqa: E402
import crowd           # noqa: E402
import characters as CHR  # noqa: E402
from lines_f2 import LINES, END, FPS, fr, T, E  # noqa: E402
from reach import reach  # noqa: E402

cast.STYLE = cast.CARTOON
N = int(END * FPS)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
MOC = os.path.join(ROOT, "..", "mocap")
rnd = random.Random(21)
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


def visible(o, keys):
    """keys: [(t, bool)] -> hide_render / hide_viewport keyed, constant."""
    for t, v in keys:
        o.hide_render = not v
        o.hide_viewport = not v
        o.keyframe_insert("hide_render", frame=max(1, fr(t)))
        o.keyframe_insert("hide_viewport", frame=max(1, fr(t)))
    interp(o, "CONSTANT")


# ------------------------------------------------------------------ scene times (from the voices)
S_SLIDE = E("03_sara_alive") + 0.9          # I get up
T_DOOR_OUT = E("06_kaveh_ok") + 0.6          # I reach the door: the slide, the beach
CUT1 = T_DOOR_OUT + 2.2                      # blink -> the beach
CUT2 = E("19_sara_number") + 2.4             # blink -> night
T_LAMP = T("20_behrad_power") - 2.2          # the light on the hill comes on
T_RADIO = T("22_radio_welcome") - 1.4        # the radio crackles
T_BARDIA = E("22_radio_welcome") + 0.9       # I turn: Bardia at the water
T_BTURN = T_BARDIA + 3.0                     # ...he turns and looks at me
T_BLACK = T_BARDIA + 6.2                     # black
CUTS = [CUT1, CUT2]
NIGHT = CUT2

# ------------------------------------------------------------------ the cabin (as in part 1), built level, then tilted
C_WALL = M("cabin wall", (0.93, 0.92, 0.88), 0.16)
C_LOW = M("cabin low wall", (0.78, 0.78, 0.76), 0.1)
C_CARPET = M("carpet", (0.24, 0.3, 0.46), 0.08)
C_SEAT = M("seat fabric", (0.16, 0.26, 0.55), 0.1)
C_HEAD = M("headrest cover", (0.92, 0.92, 0.9), 0.15)
C_PLAST = M("seat plastic", (0.55, 0.56, 0.58), 0.1)
C_BIN = M("bins", (0.95, 0.95, 0.93), 0.16)
C_FRAME = M("window bezel", (0.86, 0.86, 0.84), 0.15)
C_DARK = M("dark panel", (0.12, 0.12, 0.14), 0.05)
C_METAL = M("galley metal", (0.66, 0.68, 0.7), 0.12)
C_DOOR = M("cabin door", (0.82, 0.82, 0.8), 0.12)
C_WING = M("wing", (0.8, 0.82, 0.85), 0.2)
C_ENG = M("engine", (0.7, 0.72, 0.75), 0.15)
C_MASK = M("oxygen mask", (0.98, 0.86, 0.1), 0.25)
C_TUBE = M("mask tube", (0.92, 0.92, 0.9), 0.2)
before = set(bpy.data.objects)
R_F, ZC = 1.95, 1.2
Y0, Y1 = -12.0, 10.9
ROWS = 13
XS = {"A": -1.38, "B": -0.92, "C": -0.46, "D": 0.46, "E": 0.92, "F": 1.38}


def rowy(r):
    return 7.0 - 0.82 * (r - 1)


DOOR_Y = 7.85                                  # the front left door (the galley)
bm = bmesh.new()
bmesh.ops.create_circle(bm, cap_ends=False, radius=R_F, segments=96)
for v in bm.verts:
    v.co = Vector((v.co.x, 0.0, v.co.y + ZC))
ext = bmesh.ops.extrude_edge_only(bm, edges=list(bm.edges))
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
cut = bmesh.new()
WIN_Y = [rowy(r) + 0.12 for r in range(1, ROWS + 1)]
WZ, WW, WH = 1.17, 0.27, 0.38
for y in WIN_Y:
    for s in (-1, 1):
        bmesh.ops.create_cube(cut, size=1.0, matrix=Matrix.Translation((s * (R_F - 0.05), y, WZ)) @ Matrix.Diagonal((0.5, WW, WH, 1.0)))
bmesh.ops.create_cube(cut, size=1.0, matrix=Matrix.Translation((-(R_F - 0.05), DOOR_Y, 1.0)) @ Matrix.Diagonal((0.6, 0.86, 1.85, 1.0)))
cme = bpy.data.meshes.new("Window cutters")
cut.to_mesh(cme)
cut.free()
cutters = bpy.data.objects.new("Window cutters", cme)
sc.collection.objects.link(cutters)
bv = cutters.modifiers.new("round", "BEVEL")
bv.width = 0.09
bv.segments = 4
cutters.hide_render = cutters.hide_viewport = True
bo = fus.modifiers.new("windows", "BOOLEAN")
bo.operation = "DIFFERENCE"
bo.object = cutters
bo.solver = "EXACT"
for y in WIN_Y:
    for s in (-1, 1):
        x = s * (R_F - 0.12)
        for dz in (WH / 2 + 0.05, -WH / 2 - 0.05):
            box((x, y, WZ + dz), (0.06, WW + 0.16, 0.08), C_FRAME, "Window bezel", bevel=0.02)
        for dy in (WW / 2 + 0.05, -WW / 2 - 0.05):
            box((x, y + dy, WZ), (0.06, 0.08, WH + 0.18), C_FRAME, "Window bezel", bevel=0.02)
        box((s * (R_F - 0.2), y, 0.55), (0.12, 0.7, 0.9), C_LOW, "Side panel")
box((0, (Y0 + Y1) / 2 - 1.2, -0.05), (3.6, Y1 - Y0 - 2.4, 0.1), C_CARPET, "Floor")
box((0, Y0 + 0.05, ZC), (4.0, 0.1, 4.0), C_WALL, "Rear wall")
L_BIN = 7.6 + 11.0
for s in (-1, 1):
    box((s * 1.28, (7.6 - 11.0) / 2, 2.02), (0.72, L_BIN, 0.44), C_BIN, "Overhead bin", rot=(0, s * math.radians(-18), 0), bevel=0.04)
LIGHT_M, LIGHT_E = emit("Cabin strip", (1.0, 0.93, 0.8), 0.0)      # the power is gone; one strip flickers
for s in (-1, 1):
    box((s * 0.86, (7.6 - 11.0) / 2, 2.3), (0.05, L_BIN, 0.03), LIGHT_M, "Light strip")
box((0, (7.6 - 11.0) / 2, 2.62), (1.7, L_BIN, 0.06), C_WALL, "Ceiling panel")
for r in range(1, ROWS + 1):
    for s in (-1, 1):
        box((s * 0.72, rowy(r) - 0.1, 1.79), (0.26, 0.2, 0.05), C_PLAST, "PSU")


def seat(x, y, name):
    box((x, y, 0.38), (0.46, 0.48, 0.12), C_SEAT, name, bevel=0.03)
    box((x, y - 0.29, 0.86), (0.46, 0.1, 0.82), C_SEAT, name + " back", rot=(math.radians(-9), 0, 0), bevel=0.03)
    box((x, y - 0.31, 1.18), (0.44, 0.11, 0.22), C_HEAD, name + " headrest", rot=(math.radians(-9), 0, 0), bevel=0.02)
    box((x, y, 0.16), (0.36, 0.4, 0.3), C_PLAST, name + " base")


for r in range(1, ROWS + 1):
    for k, x in XS.items():
        seat(x, rowy(r), f"Seat {r}{k}")
# the galley and the (broken, open) cockpit door
YW = 8.45
box((-1.0, YW, 1.2), (1.6, 0.1, 2.6), C_WALL, "Cockpit wall L")
box((1.0, YW, 1.2), (1.6, 0.1, 2.6), C_WALL, "Cockpit wall R")
box((0, YW, 2.35), (0.42, 0.1, 0.9), C_WALL, "Cockpit wall top")
box((1.3, 7.95, 0.5), (0.6, 0.8, 1.0), C_METAL, "Galley unit")
box((1.3, 7.95, 1.55), (0.6, 0.8, 0.5), C_METAL, "Galley cupboard")
box((0.7, YW + 0.4, 0.975), (0.78, 0.05, 1.95), C_DOOR, "Cockpit door", rot=(0, 0, math.radians(80)))
box((0, 10.45, 0.55), (2.8, 0.7, 1.1), C_DARK, "Instrument panel")
# the front left door: swung open outside, along the hull
box((-R_F - 0.45, DOOR_Y - 0.5, 1.0), (0.08, 0.86, 1.85), C_DOOR, "Front door", rot=(0, 0, math.radians(-70)))
# oxygen masks still hanging from every panel, swinging a little
MASKS = []
for r in range(1, ROWS + 1):
    for s in (-1, 1):
        for k in (0, 1):
            x, y = s * (0.62 + 0.2 * k), rowy(r) - 0.12
            piv = bpy.data.objects.new("Mask pivot", None)
            sc.collection.objects.link(piv)
            piv.location = (x, y, 1.76)
            L = 0.38 + 0.08 * rnd.random()
            tb = box((0, 0, -L / 2), (0.008, 0.008, L), C_TUBE, "Mask tube")
            tb.parent = piv
            bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.05, radius2=0.03, depth=0.07, location=(0, 0, -L - 0.03))
            cp = bpy.context.object
            cp.name = "Mask cup"
            cp.data.materials.append(C_MASK)
            cp.parent = piv
            MASKS.append((piv, rnd.uniform(0, 6.3)))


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
    box((s * 5.6, 3.6, -0.6), (0.3, 2.2, 0.6), C_ENG, "Pylon")
    return en


ENG_L = wing(-1)
wing(1)
# the tail fin (seen from the beach)
bmt = bmesh.new()
vs = [bmt.verts.new(p) for p in ((0, -8.5, 2.9), (0, -12.0, 2.9), (0, -13.2, 7.6), (0, -11.6, 7.6))]
bmt.faces.new(vs)
mt = bpy.data.meshes.new("Fin")
bmt.to_mesh(mt)
bmt.free()
fin = bpy.data.objects.new("Fin", mt)
sc.collection.objects.link(fin)
fin.data.materials.append(C_WING)
fin.modifiers.new("thick", "SOLIDIFY").thickness = 0.25
# a rounded nose and a tail cone close the tube
for y, nm in ((Y1 + 1.6, "Nose"), (Y0 - 2.2, "Tail cone")):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=32, ring_count=16, location=(0, y, ZC))
    o = bpy.context.object
    o.name = nm
    o.scale = (R_F + 0.06, 2.0 if nm == "Nose" else 2.6, R_F + 0.06)
    o.data.materials.append(C_WALL)
    bpy.ops.object.shade_smooth()
CABIN = bpy.data.objects.new("CABIN", None)
sc.collection.objects.link(CABIN)
for o in set(bpy.data.objects) - before:
    if o.parent is None and o is not CABIN:
        o.parent = CABIN
CAB_LOC, CAB_ROT = Vector((0.0, 0.0, 0.0)), (math.radians(-1.5), math.radians(-6.0), 0.0)
CABIN.location = CAB_LOC
CABIN.rotation_euler = CAB_ROT
bpy.context.view_layer.update()
CM = CABIN.matrix_world.copy()


def cw(x, y, z=0.0):
    """cabin coordinates -> world"""
    return CM @ Vector((x, y, z))


def spot(code):
    return (XS[code[-1]], rowy(int(code[:-1])) - 0.05)


# masks swing
for f in range(1, fr(CUT1) + 2, 3):
    t = (f - 1) / FPS
    for piv, ph in MASKS:
        piv.rotation_euler = (0.12 * math.sin(1.3 * t + ph), 0.1 * math.sin(0.9 * t + 2 * ph), 0)
        piv.keyframe_insert("rotation_euler", frame=f)
stamp("cabin built")

# ------------------------------------------------------------------ the island: lagoon, beach, the hill, palms
G = 0.5                                       # the sand where people stand
WL0, WL1 = 0.12, 0.3                         # the water rises while we get out (world z)
X_EDGE = -9.0                                 # the beach starts west of here


def toon_tex(name, colors, scale, detail=6.0, glow=0.3):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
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
    e.inputs["Strength"].default_value = glow
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(d.outputs[0], add.inputs[0])
    nt.links.new(e.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m, e


SAND, SAND_E = toon_tex("Beach sand", [(0.0, (0.9, 0.82, 0.62)), (0.5, (0.94, 0.87, 0.68)), (0.62, (0.86, 0.78, 0.58))], 0.6, glow=0.25)
LAGOON, LAG_E = toon_tex("Lagoon", [(0.0, (0.08, 0.55, 0.58)), (0.47, (0.12, 0.62, 0.62)), (0.6, (0.2, 0.7, 0.66))], 0.15, detail=3, glow=0.25)
JUNGLE, JUN_E = toon_tex("Jungle", [(0.0, (0.12, 0.38, 0.18)), (0.45, (0.16, 0.46, 0.2)), (0.6, (0.22, 0.55, 0.24))], 0.08, glow=0.15)
GLOWS = [SAND_E, LAG_E, JUN_E]
water = box((0, 0, 0), (900, 900, 0.02), LAGOON, "Lagoon water")
for t, z in ((0.0, WL0), (CUT1, WL1)):
    water.location = (0, 0, z)
    water.keyframe_insert("location", frame=max(1, fr(t)))
# the beach: a long low wedge (slope from the water up to G), then flat sand to the jungle
bmb = bmesh.new()
for (x, z) in ((X_EDGE, -0.3), (X_EDGE - 4.0, G), (-70.0, G)):
    pass
pts = [(X_EDGE + 1.0, -60, -0.4), (X_EDGE + 1.0, 60, -0.4), (X_EDGE - 4.0, 60, G), (X_EDGE - 4.0, -60, G)]
vs = [bmb.verts.new(p) for p in pts]
bmb.faces.new(vs)
vs2 = [bmb.verts.new(p) for p in ((X_EDGE - 4.0, -60, G), (X_EDGE - 4.0, 60, G), (-75, 60, G), (-75, -60, G))]
bmb.faces.new(vs2)
mb = bpy.data.meshes.new("Beach")
bmb.to_mesh(mb)
bmb.free()
beach = bpy.data.objects.new("Beach", mb)
sc.collection.objects.link(beach)
beach.data.materials.append(SAND)
# the jungle: a wall of green mounds, the hill behind (the light comes on up there at night)
for k in range(26):
    y = -50 + 4.2 * k + rnd.uniform(-1, 1)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=20, ring_count=10, location=(-48 - rnd.uniform(0, 6), y, G))
    o = bpy.context.object
    o.name = "Jungle mound"
    o.scale = (rnd.uniform(5, 8), rnd.uniform(3, 5), rnd.uniform(5, 9))
    o.data.materials.append(JUNGLE)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16, location=(-95, 30, 0))
hill = bpy.context.object
hill.name = "Hill"
hill.scale = (40, 34, 42)
hill.data.materials.append(JUNGLE)
HILLTOP = Vector((-80.0, 30.0, 41.5))
LAMP_M, LAMP_E = emit("Hill lamp", (1.0, 0.92, 0.7), 0.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=2.4, location=HILLTOP)
lamp = bpy.context.object
lamp.name = "Hill lamp"
lamp.data.materials.append(LAMP_M)
box(HILLTOP + Vector((0, 0, -4.0)), (0.5, 0.5, 7.0), (0.3, 0.3, 0.32), "Lamp post")
key_strength(LAMP_E, [(0, 0.0), (T_LAMP, 0.0), (T_LAMP + 0.08, 30.0), (T_LAMP + 0.2, 4.0), (T_LAMP + 0.3, 40.0)])
lamp_l = bpy.data.objects.new("Hill lamp light", bpy.data.lights.new("Hill lamp light", "POINT"))
sc.collection.objects.link(lamp_l)
lamp_l.location = HILLTOP + Vector((3, 0, 0))
for t, v in ((0, 0.0), (T_LAMP, 0.0), (T_LAMP + 0.3, 90000.0)):
    lamp_l.data.energy = v
    lamp_l.data.keyframe_insert("energy", frame=max(1, fr(t)))
lamp_l.data.color = (1.0, 0.9, 0.7)
# palms along the beach
C_TRUNK = M("palm trunk", (0.5, 0.38, 0.24), 0.1)
C_LEAF = M("palm leaf", (0.2, 0.55, 0.22), 0.2)
for k in range(14):
    x, y = -34 - rnd.uniform(0, 10), -40 + 6.5 * k + rnd.uniform(-2, 2)
    h = rnd.uniform(7, 10)
    lean = rnd.uniform(-0.25, 0.25)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=h, location=(x + lean * h / 2, y, G + h / 2), rotation=(0, lean, 0))
    tr = bpy.context.object
    tr.name = "Palm trunk"
    tr.data.materials.append(C_TRUNK)
    top = Vector((x + lean * h, y, G + h))
    for j in range(7):
        a = j * 2 * math.pi / 7 + rnd.uniform(-0.2, 0.2)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.6, depth=3.4, location=top + Vector((1.5 * math.cos(a), 1.5 * math.sin(a), -0.3)),
                                        rotation=(math.radians(100), 0, a + math.pi / 2))
        lf = bpy.context.object
        lf.name = "Palm leaf"
        lf.scale = (1.0, 0.25, 1.0)
        lf.data.materials.append(C_LEAF)
# rocks at the water line
C_ROCK = M("rock", (0.45, 0.42, 0.38), 0.12)
for k in range(10):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=(X_EDGE - rnd.uniform(-1, 3), -30 + 7 * k, 0.1))
    o = bpy.context.object
    o.name = "Rock"
    o.scale = (rnd.uniform(0.4, 1.2), rnd.uniform(0.4, 1.0), rnd.uniform(0.3, 0.7))
    o.data.materials.append(C_ROCK)
# the slide: an inflated yellow ramp from the front door down onto the sand
C_SLIDE = M("slide", (0.98, 0.78, 0.12), 0.3)
DOOR_W = cw(-R_F, DOOR_Y, 0.0)
slide_end = Vector((X_EDGE - 3.0, DOOR_W.y + 0.4, G))
mid = (DOOR_W + slide_end) / 2
ln = (slide_end - DOOR_W).length
slide = box(mid, (1.3, ln, 0.35), C_SLIDE, "Escape slide", bevel=0.12)
d = slide_end - DOOR_W
slide.rotation_euler = (math.atan2(d.z, math.hypot(d.x, d.y)), 0, math.atan2(-d.x, d.y))
slide.rotation_mode = "XYZ"
dv = d.normalized()
slide.rotation_euler = dv.to_track_quat("Y", "Z").to_euler()
T_INFL = T("04_att_jump") - 1.2
for t, s in ((0, 0.001), (T_INFL, 0.001), (T_INFL + 0.8, 1.0)):
    slide.scale = (s, s, s)
    slide.keyframe_insert("scale", frame=max(1, fr(t)))
# smoke from the left engine (a slow rising column), thinner at night
C_SMOKE = M("smoke", (0.32, 0.32, 0.34), 0.05)
ENGW = cw(-5.6, 3.4, -0.4)
for k in range(9):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=ENGW)
    o = bpy.context.object
    o.name = f"Smoke {k}"
    o.data.materials.append(C_SMOKE)
    per = 9.0
    t = -per * k / 9.0
    while t < END:
        for u, s, dz in ((0.0, 0.6, 0.0), (per, 3.2, 14.0)):
            tt = t + u
            if 0 <= tt <= END:
                o.location = ENGW + Vector((1.2 * u / per, 0.5 * math.sin(k), dz))
                o.scale = (s, s, s * 0.8)
                o.keyframe_insert("location", frame=fr(tt))
                o.keyframe_insert("scale", frame=fr(tt))
        o.scale = (0.001, 0.001, 0.001)
        o.keyframe_insert("scale", frame=fr(min(END, max(0.0, t + per + 0.04))))
        t += per
    interp(o, "LINEAR")
# the asphalt under the sand: a long dark strip with a white centre line, mostly buried; a sand cover over the first part
ASPH = Vector((-21.0, 12.6, G))
C_ASPH = M("asphalt", (0.22, 0.22, 0.24), 0.05)
C_PAINT = M("runway paint", (0.96, 0.96, 0.94), 0.5)
T_REVEAL = T("11_sara_asphalt") - 2.0
for k in range(9):
    p = ASPH + Vector((-0.4 * k, 4.5 * k, 0.0))
    w = 2.4 if k == 0 else rnd.uniform(1.0, 2.2)
    box(p + Vector((0, 0, 0.006)), (w, 2.6 if k == 0 else rnd.uniform(1.2, 2.6), 0.012), C_ASPH, "Asphalt patch", rot=(0, 0, math.radians(-5)))
    box(p + Vector((0, 0, 0.014)), (0.22, 1.6 if k == 0 else 1.0, 0.006), C_PAINT, "Runway line", rot=(0, 0, math.radians(-5)))
cover = box(ASPH + Vector((0, 0, 0.03)), (2.6, 2.8, 0.06), SAND, "Sand cover", bevel=0.03)
for t, s in ((0, 1.0), (T_REVEAL, 1.0), (T_REVEAL + 1.6, 0.001)):
    cover.scale = (s, s, 1.0)
    cover.keyframe_insert("scale", frame=max(1, fr(t)))
# the night fire, and the radio from the cockpit by the captain
FIRE = Vector((-18.0, 6.4, G))
C_LOG = M("log", (0.32, 0.2, 0.12), 0.05)
for k in range(5):
    a = k * math.pi / 2.5
    box(FIRE + Vector((0.3 * math.cos(a), 0.3 * math.sin(a), 0.08)), (0.12, 0.9, 0.12), C_LOG, "Log", rot=(0, 0, a))
FLAME_M, FLAME_E = emit("Flame", (1.0, 0.42, 0.06), 2.2)
FLAMES = []
for k in range(5):
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.28 - 0.03 * k, depth=0.9, location=FIRE + Vector((0.12 * math.cos(2 * k), 0.12 * math.sin(2 * k), 0.45)))
    o = bpy.context.object
    o.name = "Flame"
    o.data.materials.append(FLAME_M)
    FLAMES.append(o)
fire_l = bpy.data.objects.new("Fire light", bpy.data.lights.new("Fire light", "POINT"))
sc.collection.objects.link(fire_l)
fire_l.location = FIRE + Vector((0, 0, 0.9))
fire_l.data.color = (1.0, 0.6, 0.25)
fire_l.data.shadow_soft_size = 0.4
for o in FLAMES + [fire_l]:
    visible(o, [(0, False), (NIGHT, True)])
for f in range(fr(NIGHT), N + 1, 2):
    t = (f - 1) / FPS
    fl = 0.8 + 0.2 * math.sin(17 * t) * math.sin(5.3 * t + 1)
    fire_l.data.energy = 900.0 * fl
    fire_l.data.keyframe_insert("energy", frame=f)
    for k, o in enumerate(FLAMES):
        o.scale = (1.0, 1.0, 0.8 + 0.35 * math.sin(11 * t + 2 * k))
        o.keyframe_insert("scale", frame=f)
RADIO = Vector((FIRE.x + 1.1, FIRE.y - 1.5, G))     # beside me, in reach (not behind the fire)
C_RADIO = M("radio", (0.1, 0.1, 0.11), 0.05)
radio = box(RADIO + Vector((0, 0, 0.1)), (0.08, 0.05, 0.2), C_RADIO, "Radio", rot=(math.radians(-15), 0, math.radians(30)), bevel=0.01)
box(RADIO + Vector((0.02, 0, 0.27)), (0.012, 0.012, 0.16), C_RADIO, "Radio aerial", rot=(math.radians(-15), 0, math.radians(30)))
LED_M, LED_E = emit("Radio LED", (1.0, 0.1, 0.05), 0.0)
box(RADIO + Vector((-0.02, -0.03, 0.17)), (0.02, 0.01, 0.015), LED_M, "Radio LED", rot=(math.radians(-15), 0, math.radians(30)))
lk = [(0, 0.0), (T_RADIO, 0.0)]
t = T_RADIO
while t < E("22_radio_welcome") + 0.4:
    lk += [(t, 30.0), (t + 0.25, 6.0)]
    t += 0.5
lk += [(E("22_radio_welcome") + 0.5, 0.0)]
key_strength(LED_E, lk)
stamp("island built")

# ------------------------------------------------------------------ light: day (sun, sky), the cabin's green window light, night
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sc.collection.objects.link(sun)
sun.data.angle = math.radians(1.5)
sun.rotation_euler = Vector((0.55, -0.35, 0.75)).to_track_quat("Z", "Y").to_euler()
for t, e, col in ((0, 3.4, (1.0, 0.94, 0.84)), (NIGHT - 0.05, 3.4, (1.0, 0.94, 0.84)), (NIGHT, 0.12, (0.55, 0.65, 1.0))):
    sun.data.energy = e
    sun.data.color = col
    sun.data.keyframe_insert("energy", frame=max(1, fr(t)))
    sun.data.keyframe_insert("color", frame=max(1, fr(t)))
interp(sun.data, "CONSTANT")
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
crw.color_ramp.elements[0].color = (0.66, 0.82, 0.96, 1)
crw.color_ramp.elements[1].position = 0.75
crw.color_ramp.elements[1].color = (0.15, 0.38, 0.8, 1)
wn.links.new(grad.outputs["Fac"], crw.inputs["Fac"])
wn.links.new(crw.outputs["Color"], bg.inputs["Color"])
for t, v in ((0, 1.0), (NIGHT - 0.05, 1.0), (NIGHT, 0.035)):
    bg.inputs["Strength"].default_value = v
    bg.inputs["Strength"].keyframe_insert("default_value", frame=max(1, fr(t)))
for node, day in ((SAND_E, 0.25), (LAG_E, 0.25), (JUN_E, 0.15)):
    key_strength(node, [(0, day), (NIGHT - 0.05, day), (NIGHT, 0.01)])
for m in list(_M.values()):
    pass
# inside the cabin: green-blue light from the lagoon through the left windows, a dim emergency glow on the floor
CAB_L = []
for k, y in enumerate((6.5, 3.5, 0.5, -2.5)):
    lt = bpy.data.objects.new(f"Lagoon light {k}", bpy.data.lights.new(f"Lagoon light {k}", "AREA"))
    sc.collection.objects.link(lt)
    lt.location = cw(-1.4, y, 1.2)
    lt.rotation_euler = Euler((0, math.radians(-90), 0))
    lt.data.size, lt.data.size_y = 1.0, 2.4
    lt.data.energy = 60.0
    lt.data.color = (0.55, 1.0, 0.75)
    CAB_L.append(lt)
for k, y in enumerate((6.8, 2.6, -1.6)):
    lt = bpy.data.objects.new(f"Cabin fill {k}", bpy.data.lights.new(f"Cabin fill {k}", "AREA"))
    sc.collection.objects.link(lt)
    lt.location = cw(0, y, 2.4)
    lt.data.size, lt.data.size_y = 1.2, 2.6
    lt.data.energy = 45.0
    lt.data.color = (1.0, 0.92, 0.8)
    CAB_L.append(lt)
for lt in CAB_L:
    visible(lt, [(0, True), (CUT1, False)])
# one strip still flickers
for f in range(1, fr(CUT1) + 2, 2):
    t = (f - 1) / FPS
    LIGHT_E.inputs["Strength"].default_value = 1.6 if (int(t * 7) % 9 in (0, 3) and math.sin(t * 3) > -0.2) else 0.0
    LIGHT_E.inputs["Strength"].keyframe_insert("default_value", frame=f)
stamp("lights done")

# ------------------------------------------------------------------ the cast
CH = {}
MAIN = ("arian", "daniel", "sara", "teacher", "s4", "kaveh", "bardia", "captain", "attendant")
EXTRA = ("mom", "kazemi", "rezaei", "anchor", "kian", "mahsa", "me")
for k in MAIN + EXTRA:
    CH[k] = PP.spawn(k) if k in EXTRA else HC.spawn(k)
stamp("characters spawned")
# speed: every frame_set in the motion / camera passes evaluates every mesh in the scene; only the rigs matter there,
# so the meshes are switched off until the faces are done (the 1st build spent > 2 h in the motion pass)
SLEEP = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_viewport and not o.animation_data]
for o in SLEEP:
    o.hide_viewport = True
CLIP = {}


def clip(n):
    if n not in CLIP:
        CLIP[n] = mocap.load(os.path.join(MOC, n + ".fbx"))
    return CLIP[n]


def W3(p, z=None):
    """a 2-D/3-D spot (world) -> (x, y, z)"""
    p = Vector(p)
    return (p.x, p.y, (z if z is not None else (p.z if len(p) > 2 else 0.0)))


def hold(who, name, t0, t1, pos, facing, **kw):
    mocap.apply(CH[who], clip(name), start=fr(t0), length=max(1, fr(t1) - fr(t0)), offset=pos, facing=facing, **kw)


def heading(a, b):
    return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))


def move(who, clipname, t0, t1, a, b, z=0.0, f0=None, f1=None, speed=1.0, blend=4):
    a, b = Vector(a[:2]), Vector(b[:2])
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


CAB_YAW = math.degrees(CAB_ROT[2])
FWD = CAB_YAW                                  # the plane's forward in world headings
SITZ = 0.0                                     # the seated clip sits on a 0.44 m cushion: on the beach people sit on
                                               # logs, rocks and suitcases from the plane, so their legs and knees show
                                               # (the user, 2026-12-07: «اگه نشستن باید زانوهاشون دیده بشه»)
C_LOGB = M("beach log", (0.45, 0.3, 0.18), 0.08)
C_CASES = [M(f"suitcase {k}", c, 0.12) for k, c in enumerate(((0.62, 0.12, 0.12), (0.15, 0.3, 0.6), (0.2, 0.2, 0.22), (0.75, 0.55, 0.2)))]
_ns = [0]


def sand_seat(p, face, show_from=0.0):
    """a seat 0.44 m high under someone sitting at p (pelvis spot) facing `face` degrees"""
    k = _ns[0]
    _ns[0] += 1
    a = math.radians(face)
    back = Vector((math.sin(a), -math.cos(a))) * 0.06          # the pelvis sits a little ahead of the seat centre
    c = Vector(p[:2]) + back
    if k % 3 == 0:
        o = box((c.x, c.y, G + 0.2), (0.9, 0.42, 0.4), C_LOGB, "Beach log", rot=(0, 0, a), bevel=0.12)
    elif k % 3 == 1:
        o = box((c.x, c.y, G + 0.21), (0.55, 0.36, 0.42), C_CASES[k % 4], "Suitcase seat", rot=(0, 0, a), bevel=0.04)
    else:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=(c.x, c.y, G + 0.12))
        o = bpy.context.object
        o.name = "Rock seat"
        o.scale = (0.38, 0.34, 0.32)
        o.data.materials.append(C_ROCK)
    if show_from > 0:
        visible(o, [(0, False), (show_from, True)])
    return o



def cpos(x, y):
    """a spot on the tilted cabin floor -> world (x, y, z of the floor there)"""
    p = cw(x, y, 0.0)
    return (p.x, p.y, p.z)


AX, AY = spot("6C")
FAR = (400.0, 400.0, -60.0)                   # off stage
# beach marks
B_ME = (-17.2, 3.6)
B_CAPT = (-15.4, 6.6)
B_ATT = (-16.2, 7.6)
B_BEH = (-18.9, 6.1)
B_DAN = (-16.0, 3.1)
B_SARA = (-18.4, 2.9)
B_TEA = (-19.7, 4.6)
B_KAV = (-20.2, 5.2)
LOOK_PLANE = cw(-1.95, -9.5, 1.2)              # the open rear door
# the runway scene
R_ME = (-19.8, 11.0)
R_SARA = (ASPH.x - 0.6, ASPH.y - 0.4)
R_TEA = (-19.0, 13.6)
R_CAPT = (-18.4, 10.4)
# the confession
K_KAV = (-23.4, 9.0)
K_ME = (-21.7, 9.05)
K_DAN = (-22.3, 10.3)
K_SARA = (-22.6, 7.7)
K_TEA = (-23.9, 10.1)
# night, around the fire (seated on the sand)
N_ME = (FIRE.x + 0.3, FIRE.y - 2.4)
N_SEAT = {"daniel": (FIRE.x - 1.1, FIRE.y - 2.0), "sara": (FIRE.x + 2.0, FIRE.y - 0.9), "teacher": (FIRE.x - 2.2, FIRE.y + 0.2),
          "s4": (FIRE.x - 1.6, FIRE.y + 1.8), "captain": (FIRE.x + 1.3, FIRE.y + 1.4), "attendant": (FIRE.x + 2.3, FIRE.y + 0.2),
          "kaveh": (FIRE.x - 3.4, FIRE.y + 2.6)}
B_EDGE = (X_EDGE - 2.6, -1.5)                 # Bardia at the water's edge
sand_seat(B_CAPT, heading(B_CAPT, (-17.2, 3.6)))
sand_seat(K_KAV, heading(K_KAV, K_ME))
sand_seat(N_ME, heading(N_ME, FIRE), NIGHT)
for _k, _p in N_SEAT.items():
    if _k != "kaveh":
        sand_seat(_p, heading(_p, FIRE), NIGHT)
sand_seat(N_SEAT["kaveh"], heading(N_SEAT["kaveh"], FIRE), NIGHT)

# --- Arian
hold("arian", "sitting_idle", 0.0, S_SLIDE, cpos(AX, AY), FWD, loop=True, speed=0.5)
hold("arian", "sit_to_stand", S_SLIDE, S_SLIDE + 1.6, cpos(AX, AY), FWD + 25, speed=1.2, blend=6)
A_AISLE = (0.05, AY + 0.3)
A_Q = (0.1, rowy(2) + 0.2)                    # waiting in the aisle near the front
A_DOOR = (-1.0, DOOR_Y - 0.4)
move("arian", "walking", S_SLIDE + 1.6, T("05_teacher_kaveh") - 0.6, cpos(*A_AISLE)[:2], cpos(*A_Q)[:2], z=cpos(*A_Q)[2], speed=0.85)
hold("arian", "breathing_idle", T("05_teacher_kaveh") - 0.6, E("06_kaveh_ok") - 0.6, cpos(*A_Q), FWD, loop=True, blend=6)
move("arian", "walking", E("06_kaveh_ok") - 0.6, T_DOOR_OUT, cpos(*A_Q)[:2], cpos(*A_DOOR)[:2], z=cpos(*A_DOOR)[2], speed=0.8)
hold("arian", "breathing_idle", T_DOOR_OUT, CUT1, cpos(*A_DOOR), FWD + 90, loop=True, blend=6)
hold("arian", "breathing_idle", CUT1, T("11_sara_asphalt") - 4.5, W3(B_ME, G), heading(B_ME, B_CAPT), loop=True)
move("arian", "walking", T("11_sara_asphalt") - 4.5, T("11_sara_asphalt") - 0.5, B_ME, R_ME, z=G, speed=0.9)
hold("arian", "breathing_idle", T("11_sara_asphalt") - 0.5, T("15_arian_notny") - 5.0, W3(R_ME, G), heading(R_ME, ASPH), loop=True, blend=6)
move("arian", "walking", T("15_arian_notny") - 5.0, T("15_arian_notny") - 2.0, R_ME, K_ME, z=G, speed=0.9)
hold("arian", "kneeling_idle", T("15_arian_notny") - 2.0, CUT2, W3(K_ME, G), heading(K_ME, K_KAV), loop=True, blend=8)
hold("arian", "sitting_idle", CUT2, END + 0.2, W3(N_ME, G + SITZ), heading(N_ME, FIRE), loop=True, speed=0.5)

# --- Daniel: kneels in the aisle beside me and shakes me; follows me out; the beach; the confession; the fire
DX, DY = AX + 0.85, AY + 0.1
hold("daniel", "kneeling_idle", 0.0, S_SLIDE + 0.6, cpos(DX, DY), heading((DX, DY), (AX, AY)) + FWD, loop=True)
move("daniel", "walking", S_SLIDE + 0.6, T("04_att_jump"), cpos(DX, DY)[:2], cpos(0.0, rowy(3))[:2], z=cpos(0.0, rowy(3))[2], speed=0.9)
move("daniel", "walking", T("04_att_jump"), T("04_att_jump") + 3.0, cpos(0.0, rowy(3))[:2], cpos(*A_DOOR)[:2], z=cpos(*A_DOOR)[2], speed=0.9)
hold("daniel", "breathing_idle", T("04_att_jump") + 3.0, CUT1, FAR, 0, loop=True)
hold("daniel", "breathing_idle", CUT1, T("10_daniel_jumped") - 0.3, W3(B_DAN, G), heading(B_DAN, B_ME), loop=True)
hold("daniel", "pointing", T("10_daniel_jumped") - 0.3, E("10_daniel_jumped") + 0.5, W3(B_DAN, G), heading(B_DAN, (X_EDGE, -4.0)), blend=6)
hold("daniel", "breathing_idle", E("10_daniel_jumped") + 0.5, T("15_arian_notny") - 4.0, W3(B_DAN, G), heading(B_DAN, B_ME), loop=True, blend=6)
move("daniel", "walking", T("15_arian_notny") - 4.0, T("15_arian_notny") - 0.5, B_DAN, K_DAN, z=G, speed=1.0)
hold("daniel", "breathing_idle", T("15_arian_notny") - 0.5, T("17_daniel_who") - 0.3, W3(K_DAN, G), heading(K_DAN, K_KAV), loop=True, blend=6)
hold("daniel", "hands_forward_gesture", T("17_daniel_who") - 0.3, E("17_daniel_who") + 0.8, W3(K_DAN, G), heading(K_DAN, K_KAV), blend=6)
hold("daniel", "breathing_idle", E("17_daniel_who") + 0.8, CUT2, W3(K_DAN, G), heading(K_DAN, K_KAV), loop=True, blend=6)
hold("daniel", "sitting_idle", CUT2, END + 0.2, W3(N_SEAT["daniel"], G + SITZ), heading(N_SEAT["daniel"], FIRE), loop=True, speed=0.6)

# --- Sara: in 6A (two seats left of me), crying; out; the beach; brushes the sand; the confession; the fire
SX, SY = spot("6A")
S_KN = (0.25, AY + 1.0)                      # she kneels in the aisle in front of me, facing me
hold("sara", "kneeling_idle", 0.0, S_SLIDE + 1.0, cpos(*S_KN), heading(S_KN, (AX, AY)) + FWD, loop=True, src_from=1.3)
hold("sara", "breathing_idle", S_SLIDE + 1.0, CUT1, FAR, 0, loop=True)
hold("sara", "breathing_idle", CUT1, T("11_sara_asphalt") - 5.0, W3(B_SARA, G), heading(B_SARA, B_CAPT), loop=True)
move("sara", "walking", T("11_sara_asphalt") - 5.0, T_REVEAL - 0.6, B_SARA, R_SARA, z=G, speed=1.0)
hold("sara", "kneeling_idle", T_REVEAL - 0.6, T("12_arian_runway") + 1.0, W3(R_SARA, G), heading(R_SARA, ASPH), loop=True, blend=6)
hold("sara", "breathing_idle", T("12_arian_runway") + 1.0, T("15_arian_notny") - 4.0, W3(R_SARA, G), heading(R_SARA, R_ME), loop=True, blend=8)
move("sara", "walking", T("15_arian_notny") - 4.0, T("15_arian_notny") - 0.5, R_SARA, K_SARA, z=G, speed=1.0)
hold("sara", "breathing_idle", T("15_arian_notny") - 0.5, T("19_sara_number") - 0.3, W3(K_SARA, G), heading(K_SARA, K_KAV), loop=True, blend=6)
hold("sara", "pointing", T("19_sara_number") - 0.3, CUT2, W3(K_SARA, G), heading(K_SARA, K_KAV), blend=6)
hold("sara", "sitting_idle", CUT2, END + 0.2, W3(N_SEAT["sara"], G + SITZ), heading(N_SEAT["sara"], FIRE), loop=True, speed=0.6, src_from=1.0)

# --- the attendant: at the open door, shouting and waving people down the slide; the count on the beach
ATT_D = (-0.95, DOOR_Y + 0.5)
hold("attendant", "hands_forward_gesture", 0.0, CUT1, cpos(*ATT_D), FWD + 160, loop=True)
hold("attendant", "breathing_idle", CUT1, T("08_att_count") - 0.4, W3(B_ATT, G), heading(B_ATT, B_ME), loop=True)
hold("attendant", "pointing", T("08_att_count") - 0.4, E("08_att_count") + 0.4, W3(B_ATT, G), heading(B_ATT, (-24.0, 6.0)), blend=6)
hold("attendant", "breathing_idle", E("08_att_count") + 0.4, CUT2, W3(B_ATT, G), heading(B_ATT, B_ME), loop=True, blend=6)
hold("attendant", "sitting_idle", CUT2, END + 0.2, W3(N_SEAT["attendant"], G + SITZ), heading(N_SEAT["attendant"], FIRE), loop=True, speed=0.5)

# --- the teacher holds Kaveh by the collar in the galley; on the beach he keeps him close
TEA_C = (0.55, rowy(1) + 0.6)
KAV_C = (0.25, rowy(1) + 1.05)
hold("teacher", "breathing_idle", 0.0, T("05_teacher_kaveh") - 0.3, cpos(*TEA_C), heading(TEA_C, KAV_C) + FWD, loop=True)
hold("teacher", "hands_forward_gesture", T("05_teacher_kaveh") - 0.3, E("05_teacher_kaveh") + 0.4, cpos(*TEA_C), heading(TEA_C, KAV_C) + FWD, blend=6)
hold("teacher", "breathing_idle", E("05_teacher_kaveh") + 0.4, CUT1, cpos(*TEA_C), heading(TEA_C, KAV_C) + FWD, loop=True, blend=6)
hold("teacher", "breathing_idle", CUT1, T("13_teacher_map") - 5.0, W3(B_TEA, G), heading(B_TEA, B_CAPT), loop=True)
move("teacher", "walking", T("13_teacher_map") - 5.0, T("13_teacher_map") - 0.5, B_TEA, R_TEA, z=G, speed=1.0)
hold("teacher", "hands_forward_gesture", T("13_teacher_map") - 0.5, E("13_teacher_map") + 0.5, W3(R_TEA, G), heading(R_TEA, R_ME), blend=6)
hold("teacher", "breathing_idle", E("13_teacher_map") + 0.5, T("15_arian_notny") - 4.0, W3(R_TEA, G), heading(R_TEA, R_CAPT), loop=True, blend=6)
move("teacher", "walking", T("15_arian_notny") - 4.0, T("15_arian_notny") - 0.5, R_TEA, K_TEA, z=G, speed=1.0)
hold("teacher", "breathing_idle", T("15_arian_notny") - 0.5, CUT2, W3(K_TEA, G), heading(K_TEA, K_KAV), loop=True, blend=6)
hold("teacher", "sitting_idle", CUT2, T("21_teacher_still") - 0.4, W3(N_SEAT["teacher"], G + SITZ), heading(N_SEAT["teacher"], FIRE), loop=True, speed=0.5)
hold("teacher", "sitting_talking", T("21_teacher_still") - 0.4, END + 0.2, W3(N_SEAT["teacher"], G + SITZ - 0.07), heading(N_SEAT["teacher"], N_ME), src_from=2.0, loop=True, blend=6)

# --- Kaveh: held in the galley, terrified; on the beach beside the teacher; sits on the sand for the confession
hold("kaveh", "terrified", 0.0, CUT1, cpos(*KAV_C), heading(KAV_C, A_Q) + FWD, loop=True, src_from=3.0)
hold("kaveh", "nervously_look_around", CUT1, T("15_arian_notny") - 4.0, W3(B_KAV, G), heading(B_KAV, B_ME), loop=True)
move("kaveh", "walking", T("15_arian_notny") - 4.0, T("15_arian_notny") - 1.4, B_KAV, (K_KAV[0] + 0.1, K_KAV[1]), z=G, speed=0.8)
hold("kaveh", "sitting_idle", T("15_arian_notny") - 1.4, T("16_kaveh_paper") - 0.2, W3(K_KAV, G + SITZ), heading(K_KAV, K_ME), loop=True, blend=8)
hold("kaveh", "sitting_talking", T("16_kaveh_paper") - 0.2, CUT2, W3(K_KAV, G + SITZ - 0.07), heading(K_KAV, K_ME), loop=True, src_from=4.0, blend=6)
hold("kaveh", "sitting_idle", CUT2, END + 0.2, W3(N_SEAT["kaveh"], G + SITZ), heading(N_SEAT["kaveh"], FIRE), loop=True, speed=0.4)

# --- Behrad (s4): near the front in the cabin, out early; the beach; at the fire
hold("s4", "breathing_idle", 0.0, CUT1, cpos(-0.75, rowy(1) + 0.25), FWD + 130, loop=True, speed=0.8)
hold("s4", "breathing_idle", CUT1, T("09_behrad_missing") - 0.4, W3(B_BEH, G), heading(B_BEH, B_ATT), loop=True)
hold("s4", "looking_around", T("09_behrad_missing") - 0.4, CUT2, W3(B_BEH, G), heading(B_BEH, B_ME), loop=True, blend=6)
hold("s4", "sitting_idle", CUT2, T("20_behrad_power") - 0.4, W3(N_SEAT["s4"], G + SITZ), heading(N_SEAT["s4"], FIRE), loop=True, speed=0.5)
hold("s4", "sitting_talking", T("20_behrad_power") - 0.4, END + 0.2, W3(N_SEAT["s4"], G + SITZ - 0.07), heading(N_SEAT["s4"], HILLTOP), loop=True, blend=6)

# --- the captain: slumped in the cockpit; on the beach, sitting, his head bleeding; limps to the runway; at the fire
hold("captain", "sitting_idle", 0.0, CUT1, cpos(-0.5, 9.5), FWD, loop=True, speed=0.3)
hold("captain", "sitting_idle", CUT1, T("14_captain_fuel") - 9.0, W3(B_CAPT, G + SITZ), heading(B_CAPT, B_ME), loop=True, speed=0.4)
hold("captain", "sit_to_stand", T("14_captain_fuel") - 9.0, T("14_captain_fuel") - 7.4, W3(B_CAPT, G), heading(B_CAPT, R_CAPT), speed=1.0, blend=6)
move("captain", "walking", T("14_captain_fuel") - 7.4, T("14_captain_fuel") - 0.8, B_CAPT, R_CAPT, z=G, speed=0.6)
hold("captain", "breathing_idle", T("14_captain_fuel") - 0.8, CUT2, W3(R_CAPT, G), heading(R_CAPT, R_ME), loop=True, blend=6)
hold("captain", "sitting_idle", CUT2, END + 0.2, W3(N_SEAT["captain"], G + SITZ), heading(N_SEAT["captain"], FIRE), loop=True, speed=0.4)

# --- Bardia: gone (he jumped first); at the end, at the water's edge, looking at the hill; turns to me
hold("bardia", "breathing_idle", 0.0, T_BARDIA - 0.2, FAR, 0, loop=True)
hold("bardia", "breathing_idle", T_BARDIA - 0.2, T_BTURN, W3(B_EDGE, G - 0.05), heading(B_EDGE, HILLTOP), loop=True, speed=0.6)
move("bardia", "breathing_idle", T_BTURN, T_BTURN + 1.2, B_EDGE, B_EDGE, z=G - 0.05, f0=heading(B_EDGE, HILLTOP), f1=heading(B_EDGE, N_ME), blend=6)
hold("bardia", "breathing_idle", T_BTURN + 1.2, END + 0.2, W3(B_EDGE, G - 0.05), heading(B_EDGE, N_ME), loop=True, speed=0.6, blend=6)

# --- the extras (the other passengers we know): cabin seats in front, then off the slide; on the beach; at the fire
EX_SEAT = {"mom": "2A", "kazemi": "2B", "rezaei": "1E", "anchor": "1D", "kian": "7D", "mahsa": "7E", "me": "8A"}
EX_BEACH = {"mom": (-21.5, 2.0), "kazemi": (-22.4, 3.5), "rezaei": (-14.6, 9.0), "anchor": (-21.0, 7.8), "kian": (-15.0, 1.6),
            "mahsa": (-14.4, 2.6), "me": (-20.6, 0.6)}
EX_FIRE = {"mom": (FIRE.x - 2.6, FIRE.y - 1.2), "kazemi": (FIRE.x + 2.8, FIRE.y + 2.2), "rezaei": (FIRE.x + 0.2, FIRE.y + 2.6),
           "anchor": (FIRE.x + 3.1, FIRE.y - 1.4), "kian": (FIRE.x - 0.9, FIRE.y + 2.9), "mahsa": (FIRE.x + 2.0, FIRE.y + 2.9),
           "me": (FIRE.x - 3.0, FIRE.y + 0.9)}
for i, k in enumerate(EXTRA):
    x, y = spot(EX_SEAT[k])
    front = int(EX_SEAT[k][:-1]) < 6
    t_leave = S_SLIDE + 0.4 + 0.9 * i if front else CUT1
    if front:
        hold(k, "sitting_idle", 0.0, t_leave, cpos(x, y), FWD, loop=True, speed=0.6, src_from=0.7 * i)
        q = (0.0, y + 0.4)
        move(k, "walking", t_leave, t_leave + 2.4, cpos(*q)[:2], cpos(-1.0, DOOR_Y)[:2], z=cpos(-1.0, DOOR_Y)[2], speed=1.0)
        hold(k, "breathing_idle", t_leave + 2.4, CUT1, FAR, 0, loop=True)
    else:
        hold(k, "sitting_idle", 0.0, CUT1, cpos(x, y), FWD, loop=True, speed=0.6, src_from=0.7 * i)
    hold(k, "breathing_idle" if i % 2 else "looking_around", CUT1, CUT2, W3(EX_BEACH[k], G), heading(EX_BEACH[k], B_CAPT),
         loop=True, speed=0.5 + 0.1 * (i % 3), src_from=0.8 * i)
    sand_seat(EX_FIRE[k], heading(EX_FIRE[k], FIRE), NIGHT)
    hold(k, "sitting_idle", CUT2, END + 0.2, W3(EX_FIRE[k], G + SITZ), heading(EX_FIRE[k], FIRE), loop=True, speed=0.5, src_from=0.5 * i)
for ch in CH.values():
    if ch.rig.animation_data and ch.rig.animation_data.action:
        for fc in fcurves(ch.rig):
            if fc.data_path in ("location", "rotation_euler"):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
stamp("motion done")

# ------------------------------------------------------------------ props in hands: the attendant's list, my knife
C_PAPER = M("paper", (0.97, 0.97, 0.95), 0.4)
C_BLADE = M("blade", (0.86, 0.88, 0.92), 0.6)
C_GRIP = M("knife grip", (0.08, 0.06, 0.05), 0.05)


def to_bone(o, who, bone, loc, rot):
    o.parent = CH[who].rig
    o.parent_type = "BONE"
    o.parent_bone = bone
    o.location = loc
    o.rotation_euler = rot


clipb = box((0, 0, 0), (0.22, 0.012, 0.3), C_PAPER, "Passenger list")
to_bone(clipb, "attendant", "hand_l", (0.0, 0.1, 0.05), (0, 0, 0))
visible(clipb, [(0, False), (CUT1, True), (CUT2, False)])
knife = bpy.data.objects.new("Knife me", None)
sc.collection.objects.link(knife)
for o in (box((0, 0.11, 0), (0.008, 0.15, 0.028), C_BLADE, "Knife blade"), box((0, -0.01, 0), (0.022, 0.1, 0.026), C_GRIP, "Knife grip", bevel=0.005)):
    o.parent = knife
to_bone(knife, "arian", "hand_r", (0.0, 0.05, 0.03), (0, 0, 0))
# blood on the captain's forehead
C_BLOOD = M("blood", (0.6, 0.05, 0.05), 0.1)
cap = CH["captain"]
hc = cap.head_center
blood = HC._blob("Captain blood", hc + Vector((0.05, -0.12, 0.07)), (0.05, 0.02, 0.07), C_BLOOD, cap.rig)
cap.objects.append(blood)


def head_of(who, dz=0.1):
    rig = CH[who].rig
    return lambda f: (rig.matrix_world @ rig.pose.bones["head"].matrix).translation + Vector((0, 0, dz))


def bone_at(who, b, off=(0, 0, 0)):
    rig = CH[who].rig
    return lambda f: (rig.matrix_world @ rig.pose.bones[b].matrix).translation + Vector(off)


def wgt(t0, t1, t2, t3):
    return lambda f: seg((f - 1) / FPS, t0, t1) * (1 - seg((f - 1) / FPS, t2, t3))


# Daniel shakes my shoulder; the teacher's hand on Kaveh's collar; Sara brushes the sand; my knife held out low
reach(CH["daniel"].rig, "r", 1, fr(S_SLIDE), lambda f: bone_at("arian", "neck_01", (0.12, 0.0, -0.12))(f) + Vector((0.04 * math.sin(f * 1.4), 0, 0)),
      wgt(0.0, 0.5, S_SLIDE - 1.2, S_SLIDE - 0.2))
reach(CH["teacher"].rig, "l", 1, fr(CUT1), bone_at("kaveh", "neck_01", (0.0, 0.0, -0.05)), wgt(0.0, 0.3, CUT1 - 0.5, CUT1 - 0.1))
reach(CH["sara"].rig, "r", fr(T_REVEAL - 0.4), fr(T_REVEAL + 2.4),
      lambda f: ASPH + Vector((0.5 * math.sin((f - 1) / FPS * 5.0), -0.3, 0.06)), wgt(T_REVEAL - 0.4, T_REVEAL, T_REVEAL + 1.8, T_REVEAL + 2.4))
reach(CH["arian"].rig, "r", fr(T("15_arian_notny") - 1.6), fr(CUT2), lambda f: Vector((K_ME[0] - 0.4, K_ME[1] - 0.12, G + 0.75)),
      wgt(T("15_arian_notny") - 1.6, T("15_arian_notny") - 0.6, CUT2 - 0.5, CUT2))
visible(knife, [(0, False), (T("15_arian_notny") - 1.8, True), (CUT2, False)])
for o in knife.children:
    visible(o, [(0, False), (T("15_arian_notny") - 1.8, True), (CUT2, False)])

# hide my head: the camera sits there
arig = CH["arian"].rig
hb = arig.pose.bones["head"]
hb.scale = (0.001, 0.001, 0.001)
hb.keyframe_insert("scale", frame=1)
nb = arig.pose.bones["neck_01"]
nb.scale = (0.2, 0.2, 0.2)
nb.keyframe_insert("scale", frame=1)

# ------------------------------------------------------------------ the POV camera: eye level, smooth turns
HEADS = {}


def hd(who, dz=0.08):
    def f_(f):
        h = HEADS.get(who, {}).get(f)
        if h is None:
            h = (CH[who].rig.matrix_world @ CH[who].rig.pose.bones["head"].matrix).translation
        return h + Vector((0, 0, dz))
    return f_


def obj_at(o, off=(0, 0, 0)):
    return lambda f: o.matrix_world.translation + Vector(off)


DOWN_OK = []                                     # (t0, t1) windows where looking down is allowed
FWD_V = cw(0, 1, 0) - cw(0, 0, 0)
OUT_SLIDE = slide_end + Vector((-2.0, 0.0, 1.3))
LOOK = [
    (0.0, lambda f: cw(AX + 0.1, AY + 1.2, 0.8), 0.0),                       # dazed: the seat in front, the water
    (T("01_daniel_wake") - 0.6, hd("daniel"), 0.6),                            # Daniel shaking me
    (E("01_daniel_wake") + 0.3, lambda f: cw(AX + 0.3, AY + 2.5, 0.75), 0.8),  # the water in the aisle
    (T("02_arian_arrived") - 0.2, hd("daniel"), 0.6),
    (T("03_sara_alive") - 0.3, hd("sara"), 0.6),
    (E("03_sara_alive") + 0.2, lambda f: cw(-1.6, AY + 0.3, 1.2), 0.7),       # green light through Sara's window
    (S_SLIDE + 0.6, lambda f: cw(0.0, 8.2, 1.45), 0.8),                       # standing: up the aisle, the masks
    (T("04_att_jump") - 0.4, hd("attendant"), 0.6),
    (T("05_teacher_kaveh") - 0.3, hd("teacher"), 0.5),
    (T("06_kaveh_ok") - 0.2, hd("kaveh"), 0.5),
    (E("06_kaveh_ok") + 0.1, lambda f: cw(-1.6, DOOR_Y, 1.4), 0.6),           # the open door
    (T_DOOR_OUT - 0.2, lambda f: OUT_SLIDE, 0.9),                             # the slide, the beach
    (CUT1, hd("captain"), 0.0),                                               # the beach: the captain sitting, bleeding
    (T("07_captain_count") + 2.0, hd("captain"), 0.5),
    (T("08_att_count") - 0.4, hd("attendant"), 0.6),
    (T("08_att_count") + 1.4, lambda f: Vector((-23.0, 5.0, G + 1.4)), 1.4),  # the people standing
    (T("09_behrad_missing") - 0.3, hd("s4"), 0.5),
    (E("09_behrad_missing") + 0.4, lambda f: LOOK_PLANE, 1.2),                # silence: the plane, its open rear door
    (T("10_daniel_jumped") - 0.2, hd("daniel"), 0.6),
    (E("10_daniel_jumped") + 0.3, lambda f: Vector((X_EDGE - 1.0, -6.0, G + 1.0)), 1.0),   # the empty water line
    (T("11_sara_asphalt") - 4.4, lambda f: Vector((R_ME[0] - 1.0, R_ME[1] + 4.0, G + 1.3)), 0.8),   # walking over
    (T_REVEAL - 0.3, lambda f: ASPH + Vector((0, -0.2, 0.0)), 0.8),          # down: the asphalt, the white line
    (T("11_sara_asphalt") + 1.4, hd("sara"), 0.6),
    (T("12_arian_runway") - 0.2, lambda f: ASPH + Vector((-3.2, 34.0, 1.4)), 1.4),   # along the line into the jungle
    (T("13_teacher_map") - 0.3, hd("teacher"), 0.6),
    (T("14_captain_fuel") - 0.3, hd("captain"), 0.6),
    (E("14_captain_fuel") + 0.8, lambda f: ASPH + Vector((-3.2, 34.0, 1.6)), 1.6),
    (T("15_arian_notny") - 4.6, hd("kaveh"), 1.0),                           # to Kaveh; I kneel
    (T("17_daniel_who") - 0.2, hd("daniel"), 0.4),
    (T("18_kaveh_dontknow") - 0.1, hd("kaveh"), 0.4),
    (T("19_sara_number") - 0.2, hd("sara"), 0.5),
    (E("19_sara_number") + 0.4, hd("kaveh"), 0.6),
    (CUT2, lambda f: FIRE + Vector((0, 0, 0.6)), 0.0),                        # night: the fire
    (CUT2 + 2.5, hd("daniel"), 1.0),
    (T_LAMP - 0.6, lambda f: HILLTOP, 1.2),                                   # the light on the hill
    (T("20_behrad_power") + 0.2, hd("s4"), 0.6),
    (T("21_teacher_still") - 0.2, hd("teacher"), 0.5),
    (T_RADIO - 0.2, lambda f: RADIO + Vector((0, 0, 0.15)), 0.8),             # the radio crackles
    (E("22_radio_welcome") - 1.0, lambda f: RADIO + Vector((0, 0, 0.15)), 0.4),
    (T_BARDIA, hd("bardia"), 0.55),                                           # whip round: Bardia at the water
]
DOWN_OK = [(T_REVEAL - 0.5, T("11_sara_asphalt") + 1.6), (T_RADIO - 0.4, E("22_radio_welcome") + 0.6),
           (0.0, T("01_daniel_wake") - 0.4), (E("01_daniel_wake"), T("02_arian_arrived"))]
ZOOM = [(0.0, 24.0), (T_RADIO - 0.3, 24.0), (T_RADIO + 0.5, 40.0), (E("22_radio_welcome") - 0.2, 40.0),
        (T_BARDIA, 22.0), (T_BARDIA + 0.8, 30.0), (T_BTURN + 0.4, 30.0), (T_BTURN + 1.4, 62.0), (END, 66.0)]


def lens_at(t):
    for (a, la), (b, lb) in zip(ZOOM, ZOOM[1:]):
        if a <= t <= b:
            return la + (lb - la) * seg(t, a, b)
    return ZOOM[-1][1]


def shake(t):
    sx = sy = 0.0
    if t < 4.0:                                    # dazed, swaying
        a = 0.03 * (1 - t / 4.0)
        sx += a * math.sin(2.1 * t)
        sy += a * 0.8 * math.sin(1.4 * t + 0.6)
    if T_BARDIA <= t <= T_BARDIA + 1.2:            # the startle
        a = 0.012 * math.exp(-(t - T_BARDIA) / 0.4)
        sx += a * math.sin(41 * t)
        sy += a * 0.7 * math.sin(33 * t)
    return sx, sy


cam = bpy.data.objects.new("Cam POV", bpy.data.cameras.new("Cam POV"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_start = 0.03
cam.data.clip_end = 5000.0
cam.data.sensor_width = 36
cam.rotation_mode = "QUATERNION"
_rnd = random.Random(7)
eye_s = d_prev = None
cut_frames = {fr(c) for c in CUTS}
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
    eye = hw + Vector((0, 0, 0.06)) + fwd * 0.08
    if f in cut_frames:
        eye_s = d_prev = None
    eye_s = eye if eye_s is None else eye_s.lerp(eye, 0.45)
    d1 = (target(k) - eye_s).normalized()
    if k > 0 and LOOK[k][2] > 0:
        d0 = (target(k - 1) - eye_s).normalized()
        d = d0.lerp(d1, seg(t, LOOK[k][0], LOOK[k][0] + LOOK[k][2])).normalized()
    else:
        d = d1
    d_prev = d if d_prev is None else d_prev.lerp(d, 0.5).normalized()
    down = any(a <= t <= b for a, b in DOWN_OK)
    dz = min(max(d_prev.z, -0.85 if down else -0.29), 0.12)         # eye level: -17°..+7° (the user, 2026-12-07)
    if T_LAMP - 0.8 <= t <= T("20_behrad_power") + 0.4:
        dz = min(max(d_prev.z, -0.29), 0.3)                          # the light up on the hill
    hz = Vector((d_prev.x, d_prev.y, 0)).normalized() * math.sqrt(1 - dz * dz)
    q = Vector((hz.x, hz.y, dz)).to_track_quat("-Z", "Y")
    sx, sy = shake(t)
    q.rotate(Matrix.Rotation(sx + 0.0015 * _rnd.uniform(-1, 1), 4, "X"))
    q.rotate(Matrix.Rotation(sy, 4, "Z"))
    if t < CUT1:                                                     # inside: my head leans a little with the tilted floor
        q.rotate(Matrix.Rotation(math.radians(-2.5), 4, d_prev))
    cam.location = eye_s
    cam.rotation_quaternion = q
    cam.data.lens = lens_at(t)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
for fc in list(fcurves(cam)) + list(fcurves(cam.data)):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
stamp("camera done")

# ------------------------------------------------------------------ faces: lips follow the voices; listeners look at the speaker
LS = lipsync.Voices(fps=FPS)
for a, b, who, text, fn in LINES:
    if who in CH:
        LS.add(who, os.path.join(HERE, "voices", fn + ".mp3"), a)


def speaker_at(t):
    for a, b, who, text, fn in LINES:
        if a - 0.3 <= t <= b + 0.6 and who in CH:
            return who
    return None


def look_target(who, f, t):
    me = HEADS["arian"][f] + Vector((0, 0, 0.1))
    if who == "bardia":
        return HILLTOP if t < T_BTURN + 0.6 else me
    if t >= NIGHT and T_LAMP <= t < T_RADIO:
        return HILLTOP
    if t >= T_RADIO and t < T_BARDIA:
        return RADIO
    s = speaker_at(t)
    if s is None or s == who:
        if who == "kaveh" and t < CUT1:
            return hd("teacher")(f)
        if t >= NIGHT:
            return FIRE + Vector((0, 0, 0.5))
        return me
    if s == "arian":
        return me
    return hd(s)(f)


for who, ch in CH.items():
    if who == "arian":
        continue
    step = 3 if who in EXTRA else 1
    for f in list(range(1, N + 1, step)) + ([N] if (N - 1) % step else []):
        t = (f - 1) / FPS
        lv = LS.level(who, t)
        worry = 0.95 if t < CUT1 else (0.5 if t < NIGHT else 0.75)
        if who == "kaveh":
            worry = 1.0
        if who == "bardia":
            worry = 0.0
        st = dict(t=t, seed=ch.seed, talking=lv if lv > 0.05 else False, look_at=look_target(who, f, t), worry=worry)
        st["brows"] = "angry" if (who == "sara" and T("19_sara_number") - 0.3 <= t <= CUT2) or (who == "teacher" and t < CUT1) \
            else ("worried" if worry > 0.3 else "neutral")
        ch.face_pose(f, t, st)
    ch.flush()
for o in SLEEP:
    o.hide_viewport = False
sc.frame_set(1)
for who, ch in CH.items():
    HC.finish(ch, outline=0.0016 if who == "arian" else 0.004, smile=0 if who in ("arian", "bardia") else 0.1,
              keep_head=(who == "arian"))
stamp("faces done")

# ------------------------------------------------------------------ the crowd: seated in the cabin, standing on the beach, sitting at the fire
keys = crowd.templates()
TPL_SIT = [crowd.bake(k, clip("sitting_idle"), (i * 0.37) % 3.5) for i, k in enumerate(keys)]
keys2 = crowd.templates(seed=6)
for i, k in enumerate(keys2):
    nk = k + "s"
    PP.CAST[nk] = PP.CAST[k]
    CHR.SHEET["pp_" + nk] = CHR.SHEET["pp_" + k]
    keys2[i] = nk
TPL_STAND = [crowd.bake(k, clip("breathing_idle" if i % 2 else "looking_around"), (i * 0.6) % 3.0) for i, k in enumerate(keys2)]
stamp("crowd templates baked")
_used = set()


def put(tpl, j, loc, rot_z, show):
    src = tpl[j % len(tpl)]
    if src.name not in _used:
        o = src
        _used.add(src.name)
    else:
        o = src.copy()
        o.animation_data_clear()
        sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(rot_z))
    visible(o, show)
    return o


TAKEN = {"6C", "6A"} | {v for k, v in EX_SEAT.items()}
seats = [f"{r}{k}" for r in range(1, ROWS + 1) for k in XS if f"{r}{k}" not in TAKEN and not (r == 6 and k == "B")]
n_in = 0
for j, code in enumerate(seats):
    r = int(code[:-1])
    if rnd.random() < 0.25:
        continue                                  # some seats empty: they already got out
    x, y = spot(code)
    p = cw(x, y, 0.0)
    leave = S_SLIDE + 0.3 + 0.25 * (r - 1) if r < 6 else CUT1     # the rows in front empty out ahead of me
    o = put(TPL_SIT, j * 5 + j // 6, p, FWD + rnd.uniform(-8, 8), [(0, True), (leave, False)])
    o.rotation_euler = (CAB_ROT[0], CAB_ROT[1], math.radians(FWD + rnd.uniform(-8, 8)))
    n_in += 1
n_out = 0
for j in range(46):                               # the beach: loose groups facing the middle
    a = rnd.uniform(0, 2 * math.pi)
    rr = rnd.uniform(5.5, 10.0)
    x, y = -19.0 + rr * math.cos(a) * 0.8, 5.5 + rr * math.sin(a)
    if x > X_EDGE - 4.5:
        x = X_EDGE - 4.5 - rnd.uniform(0, 3)
    if min((Vector((x, y)) - Vector(p)).length for p in (R_ME, R_SARA, R_TEA, R_CAPT, K_KAV, K_ME, K_DAN, K_SARA, K_TEA,
                                                        ASPH[:2], B_ME, B_DAN, B_SARA)) < 2.2:
        continue
    put(TPL_STAND, j, (x, y, G), heading((x, y), (-18.5, 5.5)) + rnd.uniform(-25, 25), [(0, False), (CUT1, True), (CUT2, False)])
    n_out += 1
for j in range(30):                               # night: sitting around the fire, a second ring further out
    a = j * 2 * math.pi / 30 + rnd.uniform(-0.05, 0.05)
    rr = 4.4 + (j % 2) * 1.4
    x, y = FIRE.x + rr * math.cos(a), FIRE.y + rr * math.sin(a)
    if (Vector((x, y)) - Vector(N_ME)).length < 1.6:
        continue
    if abs(((math.degrees(a) - math.degrees(math.atan2(B_EDGE[1] - FIRE.y, B_EDGE[0] - FIRE.x)) + 180) % 360) - 180) < 28:
        continue                                  # keep the view to the water (Bardia) clear
    put(TPL_SIT, j + 3, (x, y, G + SITZ), heading((x, y), FIRE), [(0, False), (CUT2, True)])
    sand_seat((x, y), heading((x, y), FIRE), NIGHT)
for tpl in TPL_SIT + TPL_STAND:
    if tpl.name not in _used:
        tpl.hide_render = tpl.hide_viewport = True
for c in CLIP.values():
    bpy.data.objects.remove(c.arm)
for o in bpy.data.objects:                         # render memory: clothes at subdivision level 0
    for m in o.modifiers:
        if m.type == "SUBSURF" and m.levels == 0 and m.render_levels > 0:
            m.render_levels = 0
print("crowd:", n_in, "in the cabin,", n_out, "on the beach")
stamp("crowd done")
sc.render.engine = "CYCLES"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = -0.2
sc.render.resolution_x, sc.render.resolution_y = 1280, 720

args = sys.argv
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "sf2.blend"))
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
