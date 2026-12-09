"""Rainy alley at sunset — a look test in the "Claude + Blender" reel style (everything built by code, no downloads).
Steps like the reel: model -> colour -> texture -> materials -> sky -> lights -> air -> rain.

    blender/cast/bpy.sh blender/rain_alley/alley.py [--samples 64] [--res 540] [--out out/test.png] [--stage 8]

--stage N stops after step N (1 = clay model ... 8 = rain), to make the step-by-step breakdown.
No real place: generic narrow street, signs are blank glowing panels (no writing, no logos).
"""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv
def arg(name, default):
    return type(default)(argv[argv.index(name) + 1]) if name in argv else default
SAMPLES = arg("--samples", 64)
RES = arg("--res", 540)
STAGE = arg("--stage", 8)
OUT = arg("--out", os.path.join(HERE, "out", f"test_s{STAGE}.png"))
R = random.Random(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection

# ------------------------------------------------------------------ helpers
def box(name, loc, size, mat=None, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc; ob.rotation_euler = rot
    col.objects.link(ob)
    if mat: me.materials.append(mat)
    return ob

def cyl(name, loc, r, h, mat=None, rot=(0, 0, 0), verts=12):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=h)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc; ob.rotation_euler = rot
    col.objects.link(ob)
    if mat: me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return ob

MATS = {}
def mat(name, color=(0.5, 0.5, 0.5), rough=0.6, metal=0.0, emit=None, estr=0.0, kind=None, scale=1.0):
    """kind: None | 'plaster' | 'concrete' | 'asphalt' | 'metal' | 'glass' | 'wood' | 'tile'."""
    if STAGE < 2:            # clay
        color, rough, metal, emit, kind = (0.6, 0.6, 0.6), 0.8, 0.0, None, None
    key = (name, STAGE)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bs = N["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    if emit and STAGE >= 6:
        bs.inputs["Emission Color"].default_value = (*emit, 1)
        bs.inputs["Emission Strength"].default_value = estr
    if kind == "glass":
        bs.inputs["Roughness"].default_value = 0.05
        bs.inputs["Specular IOR Level"].default_value = 0.8
    if STAGE >= 3 and kind in ("plaster", "concrete", "asphalt", "wood", "tile", "metal"):
        tc = N.new("ShaderNodeTexCoord")
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
        L.new(tc.outputs["Object"], mp.inputs["Vector"])
        nz = N.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = {"plaster": 2.5, "concrete": 6, "asphalt": 30, "wood": 1.5, "tile": 3, "metal": 4}[kind]
        nz.inputs["Detail"].default_value = 12; nz.inputs["Roughness"].default_value = 0.65
        L.new(mp.outputs["Vector"], nz.inputs["Vector"])
        ramp = N.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*[c * 0.55 for c in color], 1)
        ramp.color_ramp.elements[1].color = (*[min(1, c * 1.15) for c in color], 1)
        L.new(nz.outputs["Fac"], ramp.inputs["Fac"])
        # grime: darker towards the ground and in streaks (rain stains)
        sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs["Vector"])
        streak = N.new("ShaderNodeTexWave"); streak.wave_type = "BANDS"; streak.bands_direction = "X"
        streak.inputs["Scale"].default_value = 9; streak.inputs["Distortion"].default_value = 6
        streak.inputs["Detail"].default_value = 4
        L.new(mp.outputs["Vector"], streak.inputs["Vector"])
        gm = N.new("ShaderNodeMath"); gm.operation = "MULTIPLY"; gm.inputs[1].default_value = 0.25
        L.new(streak.outputs["Fac"], gm.inputs[0])
        g2 = N.new("ShaderNodeMath"); g2.operation = "ADD"
        L.new(sep.outputs["Z"], g2.inputs[0]); L.new(gm.outputs[0], g2.inputs[1])
        g3 = N.new("ShaderNodeMath"); g3.operation = "MINIMUM"; g3.inputs[1].default_value = 1.0
        L.new(g2.outputs[0], g3.inputs[0])
        mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        L.new(g3.outputs[0], mix.inputs["Factor"]) if kind in ("plaster", "concrete") else None
        mix.inputs["Factor"].default_value = 0.6
        mix.inputs["B"].default_value = (0.35, 0.33, 0.3, 1)
        inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
        L.new(g3.outputs[0], inv.inputs[1])
        if kind in ("plaster", "concrete"):
            L.new(inv.outputs[0], mix.inputs["Factor"])
        L.new(ramp.outputs["Color"], mix.inputs["A"])
        L.new(mix.outputs["Result"], bs.inputs["Base Color"])
        if STAGE >= 4:
            bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25 if kind != "asphalt" else 0.5
            bump.inputs["Distance"].default_value = 0.02
            L.new(nz.outputs["Fac"], bump.inputs["Height"])
            L.new(bump.outputs["Normal"], bs.inputs["Normal"])
            rr = N.new("ShaderNodeMapRange")
            rr.inputs["To Min"].default_value = max(0.05, rough - 0.25); rr.inputs["To Max"].default_value = min(1, rough + 0.15)
            L.new(nz.outputs["Fac"], rr.inputs["Value"])
            L.new(rr.outputs["Result"], bs.inputs["Roughness"])
    MATS[key] = m
    return m

# ------------------------------------------------------------------ step 1: model
W = 3.2           # street width (m), walls at x = ±W
LEN = 70.0        # street length along +y
wall_cols = [(0.78, 0.74, 0.66), (0.62, 0.6, 0.57), (0.7, 0.66, 0.6), (0.55, 0.58, 0.6), (0.74, 0.7, 0.63)]
M = {
    "asph": mat("asphalt", (0.09, 0.09, 0.095), 0.55, kind="asphalt", scale=1),
    "curb": mat("curb", (0.45, 0.44, 0.42), 0.7, kind="concrete"),
    "paint": mat("paint", (0.85, 0.85, 0.82), 0.4),
    "frame": mat("frame", (0.16, 0.16, 0.17), 0.4, 0.8, kind="metal"),
    "glass": mat("glass", (0.05, 0.06, 0.07), 0.05, kind="glass"),
    "winwarm": mat("win_warm", (0.2, 0.15, 0.1), 0.3, emit=(1.0, 0.62, 0.32), estr=3.0),
    "shop": mat("shop", (0.03, 0.025, 0.02), 0.08, emit=(1.0, 0.6, 0.3), estr=0.35, kind="glass"),
    "wincool": mat("win_cool", (0.15, 0.17, 0.2), 0.3, emit=(0.75, 0.85, 1.0), estr=2.0),
    "ac": mat("ac_unit", (0.82, 0.82, 0.8), 0.45, kind="metal"),
    "pole": mat("pole", (0.42, 0.41, 0.39), 0.7, kind="concrete"),
    "wire": mat("wire", (0.02, 0.02, 0.02), 0.5),
    "rust": mat("rust", (0.32, 0.18, 0.1), 0.8, 0.3, kind="metal"),
    "wood": mat("wood", (0.35, 0.22, 0.13), 0.7, kind="wood"),
    "awn": mat("awning", (0.45, 0.12, 0.1), 0.65),
    "vend": mat("vending", (0.9, 0.9, 0.92), 0.3, emit=(0.95, 0.97, 1.0), estr=4.0),
    "lamp": mat("lamp", (1, 0.9, 0.7), 0.3, emit=(1.0, 0.75, 0.45), estr=25.0),
}
SIGN_COLS = [(1.0, 0.25, 0.2), (1.0, 0.75, 0.3), (0.3, 0.75, 1.0), (0.95, 0.95, 0.85), (0.4, 1.0, 0.6), (1.0, 0.4, 0.75)]

# road + sidewalks (gutters)
box("road", (0, LEN / 2, -0.05), (W * 2 + 1, LEN + 20, 0.1), M["asph"])
for s in (-1, 1):
    box(f"gutter{s}", (s * (W - 0.15), LEN / 2, 0.02), (0.3, LEN + 20, 0.06), M["curb"])
# road markings (abstract bars + an arrow-free stop line, no writing)
for y in (6.0, 6.6, 7.2):
    box(f"mark{y}", (-1.0, y, 0.002), (1.4, 0.25, 0.004), M["paint"])
box("stopline", (0, 11.0, 0.002), (W * 2 - 0.6, 0.35, 0.004), M["paint"])
for y in range(16, 60, 6):
    box(f"dash{y}", (0, y, 0.002), (0.12, 2.5, 0.004), M["paint"])

lights_pts = []      # (location, colour, watts) for step 6

def facade(side, y0, length):
    """One building on side ±1, front face at x = side*W, from y0 to y0+length."""
    h = R.choice([6.5, 7.5, 9.0, 10.5, 12.5, 14.0])
    c = R.choice(wall_cols)
    wm = mat(f"wall{len(MATS)}", c, 0.85, kind=R.choice(["plaster", "concrete"]))
    depth = 8.0
    xc = side * (W + depth / 2)
    box(f"bld{side}_{y0:.0f}", (xc, y0 + length / 2, h / 2), (depth, length - 0.05, h), wm)
    # parapet + roof clutter
    box(f"parapet{side}_{y0:.0f}", (side * (W + 0.1), y0 + length / 2, h + 0.35), (0.25, length - 0.05, 0.7), wm)
    if R.random() < 0.6:
        box(f"tank{side}_{y0:.0f}", (side * (W + 2.5), y0 + length / 2, h + 1.0), (1.2, 1.2, 1.6), M["rust"])
    floors = int(h // 3.0)
    for f in range(floors):
        z = 0.2 + f * 3.0
        if f == 0:
            # shop front: shutter/glass + awning + sign
            shop = R.random()
            gl = M["shop"] if shop < 0.55 else M["glass"]
            box(f"shopglass{side}_{y0:.0f}", (side * (W - 0.02), y0 + length / 2, 1.3), (0.04, length - 1.0, 2.2), gl)
            nm_ = max(2, int((length - 1.0) // 1.2))
            for k in range(nm_ + 1):          # mullions so the shop front reads as glass, not a wall
                yy = y0 + 0.5 + k * (length - 1.0) / nm_
                box(f"mull{side}_{yy:.1f}", (side * (W - 0.06), yy, 1.3), (0.06, 0.07, 2.2), M["frame"])
            box(f"kick{side}_{y0:.0f}", (side * (W - 0.06), y0 + length / 2, 0.15), (0.08, length - 0.9, 0.3), M["frame"])
            box(f"shopframe{side}_{y0:.0f}", (side * (W - 0.05), y0 + length / 2, 2.45), (0.08, length - 0.8, 0.12), M["frame"])
            if R.random() < 0.6:
                aw = box(f"awn{side}_{y0:.0f}", (side * (W - 0.55), y0 + length / 2, 2.75), (1.1, length - 1.2, 0.05), M["awn"],
                         rot=(0, side * math.radians(-12), 0))
            sc_ = R.choice(SIGN_COLS)
            sm = mat(f"sign{len(MATS)}", tuple(v * 0.3 for v in sc_), 0.3, emit=sc_, estr=R.uniform(4, 9))
            box(f"signh{side}_{y0:.0f}", (side * (W - 0.08), y0 + length / 2, 3.05), (0.12, length * 0.7, 0.5), sm)
            if STAGE >= 6:
                lights_pts.append(((side * (W - 1.2), y0 + length / 2, 2.4), (1.0, 0.7, 0.45), 120))
            continue
        nwin = max(1, int(length // 1.8))
        for k in range(nwin):
            y = y0 + (k + 0.5) * length / nwin
            lit = R.random()
            gm = M["winwarm"] if lit < 0.3 else (M["wincool"] if lit < 0.4 else M["glass"])
            box(f"win{side}_{y:.1f}_{f}", (side * (W + 0.03), y, z + 1.3), (0.06, 1.0, 1.3), gm)
            box(f"winf{side}_{y:.1f}_{f}", (side * (W - 0.01), y, z + 1.3), (0.04, 1.12, 1.42), M["frame"])
            box(f"sill{side}_{y:.1f}_{f}", (side * (W - 0.06), y, z + 0.6), (0.14, 1.2, 0.06), M["curb"])
            if R.random() < 0.25:     # AC unit under the window
                box(f"ac{side}_{y:.1f}_{f}", (side * (W - 0.22), y + 0.3, z + 0.3), (0.42, 0.75, 0.55), M["ac"])
        if R.random() < 0.35:         # balcony slab + railing
            box(f"balc{side}_{y0:.0f}_{f}", (side * (W - 0.45), y0 + length / 2, z), (0.9, length * 0.6, 0.12), wm)
            box(f"rail{side}_{y0:.0f}_{f}", (side * (W - 0.88), y0 + length / 2, z + 0.5), (0.04, length * 0.6, 0.9), M["frame"])
        if R.random() < 0.3:          # vertical blade sign
            sc_ = R.choice(SIGN_COLS)
            sm = mat(f"blade{len(MATS)}", tuple(v * 0.3 for v in sc_), 0.3, emit=sc_, estr=R.uniform(5, 10))
            box(f"blade{side}_{y0:.0f}_{f}", (side * (W - 0.45), y0 + 0.4, z + 1.5), (0.7, 0.14, 2.4), sm)
    # drain pipe
    cyl(f"pipe{side}_{y0:.0f}", (side * (W - 0.08), y0 + 0.15, h / 2), 0.05, h, M["frame"])

for side in (-1, 1):
    y = -4.0
    while y < LEN:
        L = R.uniform(4.0, 8.5)
        facade(side, y, L)
        y += L

# utility poles + wires
poles = []
for i, y in enumerate(range(4, int(LEN), 12)):
    side = 1 if i % 2 == 0 else -1
    x = side * (W - 0.35)
    cyl(f"pole{y}", (x, y, 4.5), 0.14, 9.0, M["pole"])
    box(f"cross{y}", (x, y, 8.4), (1.6, 0.1, 0.1), M["wood"])
    box(f"tr{y}", (x - side * 0.3, y, 7.2), (0.5, 0.5, 0.8), M["frame"])
    poles.append((x, y))
    # street lamp arm + bulb
    box(f"arm{y}", (x - side * 0.5, y, 5.3), (1.0, 0.06, 0.06), M["frame"])
    box(f"bulb{y}", (x - side * 0.95, y, 5.22), (0.35, 0.18, 0.06), M["lamp"])
    if STAGE >= 6:
        lights_pts.append(((x - side * 0.95, y, 5.0), (1.0, 0.72, 0.42), 250))

def wire(a, b, sag=0.6, r=0.012, n=16):
    cu = bpy.data.curves.new("wire", "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = r; cu.bevel_resolution = 1
    sp = cu.splines.new("POLY"); sp.points.add(n - 1)
    for i in range(n):
        t = i / (n - 1)
        p = Vector(a).lerp(Vector(b), t)
        p.z -= sag * 4 * t * (1 - t)
        sp.points[i].co = (*p, 1)
    ob = bpy.data.objects.new("wire", cu); col.objects.link(ob)
    cu.materials.append(M["wire"])
for (x1, y1), (x2, y2) in zip(poles, poles[1:]):
    for dz, dx in ((8.45, -0.7), (8.45, 0.7), (8.0, 0.0), (7.6, -0.4)):
        wire((x1 + dx, y1, dz), (x2 + dx, y2, dz), sag=R.uniform(0.3, 0.8))
    # wires crossing to the buildings
    for _ in range(2):
        wire((x1, y1, 7.8), (-x1, y1 + R.uniform(-3, 3), R.uniform(5.5, 8)), sag=0.3, r=0.008)

# street clutter: vending machines, crates, bins, bikes (simple), plant pots, a small van
for y, side in ((9.0, 1), (9.85, 1), (24.0, -1)):
    box(f"vend{y}", (side * (W - 0.45), y, 0.95), (0.75, 0.8, 1.85), M["vend"])
    box(f"vendt{y}", (side * (W - 0.45), y, 1.92), (0.8, 0.85, 0.08), M["frame"])
    if STAGE >= 6:
        lights_pts.append(((side * (W - 1.1), y, 1.2), (0.85, 0.92, 1.0), 40))
for i in range(14):
    side = R.choice((-1, 1)); y = R.uniform(3, 45)
    k = R.random()
    if k < 0.4:
        for j in range(R.randint(1, 3)):
            box(f"crate{i}_{j}", (side * (W - 0.4), y, 0.2 + j * 0.4), (0.55, 0.42, 0.38), M["wood"], rot=(0, 0, R.uniform(-0.2, 0.2)))
    elif k < 0.7:
        cyl(f"bin{i}", (side * (W - 0.35), y, 0.45), 0.28, 0.9, mat("bin", (0.15, 0.3, 0.2), 0.5, kind="metal"))
    else:
        cyl(f"pot{i}", (side * (W - 0.3), y, 0.25), 0.22, 0.5, mat("pot", (0.45, 0.25, 0.18), 0.8, kind="concrete"))
        ico = bpy.data.meshes.new("leaves"); bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.4); bm.to_mesh(ico); bm.free()
        lo = bpy.data.objects.new("leaves", ico); lo.location = (side * (W - 0.3), y, 0.75); col.objects.link(lo)
        ico.materials.append(mat("leaf", (0.08, 0.2, 0.06), 0.6, kind="wood"))
# small van parked on the right
vm = mat("van", (0.85, 0.85, 0.83), 0.25, 0.2)
box("van", (1.8, 20.0, 1.0), (1.7, 4.2, 1.6), vm)
box("vancab", (1.8, 18.2, 0.9), (1.7, 0.8, 1.2), vm)
box("vanwin", (1.8, 17.82, 1.25), (1.5, 0.04, 0.55), M["glass"])
for dy in (-1.3, 1.3):
    for dx in (-0.85, 0.85):
        cyl("tyre", (1.8 + dx, 20 + dy, 0.33), 0.33, 0.22, mat("tyre", (0.03, 0.03, 0.03), 0.8), rot=(0, math.pi / 2, 0), verts=20)
if STAGE >= 6:
    for dx in (-0.6, 0.6):
        box("headl", (1.8 + dx, 17.82, 0.75), (0.25, 0.03, 0.12), mat("headl", (1, 1, 1), 0.2, emit=(1, 0.95, 0.85), estr=30))

# ------------------------------------------------------------------ step 8: wet road (puddles) — set on the asphalt
if STAGE >= 8:
    m = M["asph"]; nt = m.node_tree; N = nt.nodes; Ln = nt.links
    bs = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    pn = N.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = 0.35; pn.inputs["Detail"].default_value = 6
    Ln.new(tc.outputs["Object"], pn.inputs["Vector"])
    pr = N.new("ShaderNodeValToRGB")
    pr.color_ramp.elements[0].position = 0.48; pr.color_ramp.elements[1].position = 0.53
    Ln.new(pn.outputs["Fac"], pr.inputs["Fac"])          # 1 = puddle
    # roughness: puddles mirror-like, the rest wet (0.18)
    mr = N.new("ShaderNodeMix"); mr.data_type = "FLOAT"
    mr.inputs["A"].default_value = 0.18; mr.inputs["B"].default_value = 0.015
    Ln.new(pr.outputs["Color"], mr.inputs["Factor"])
    Ln.new(mr.outputs["Result"], bs.inputs["Roughness"])
    # darker base colour when wet
    prev = bs.inputs["Base Color"].links[0].from_socket if bs.inputs["Base Color"].links else None
    mc = N.new("ShaderNodeMix"); mc.data_type = "RGBA"; mc.blend_type = "MULTIPLY"
    mc.inputs["Factor"].default_value = 1.0
    if prev: Ln.new(prev, mc.inputs["A"])
    mc.inputs["B"].default_value = (0.45, 0.45, 0.47, 1)
    Ln.new(mc.outputs["Result"], bs.inputs["Base Color"])
    # rain ripples on the puddles only (small voronoi rings)
    vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 18
    Ln.new(tc.outputs["Object"], vo.inputs["Vector"])
    rb = N.new("ShaderNodeBump"); rb.inputs["Strength"].default_value = 0.12; rb.inputs["Distance"].default_value = 0.004
    Ln.new(vo.outputs["Distance"], rb.inputs["Height"])
    old_n = bs.inputs["Normal"].links[0].from_socket if bs.inputs["Normal"].links else None
    mn = N.new("ShaderNodeMix"); mn.data_type = "VECTOR"
    if old_n: Ln.new(old_n, mn.inputs["A"])
    Ln.new(rb.outputs["Normal"], mn.inputs["B"])
    Ln.new(pr.outputs["Color"], mn.inputs["Factor"])
    Ln.new(mn.outputs["Result"], bs.inputs["Normal"])

# ------------------------------------------------------------------ step 5: sky (low sun at the far end of the street)
world = bpy.data.worlds.new("sky"); sc.world = world; world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links
bg = wn["Background"]
SUN_EL, SUN_AZ = math.radians(4.5), math.radians(180)      # sun straight down the street (+y), just above the roofs
if STAGE >= 5:
    sky = wn.new("ShaderNodeTexSky")
    for t in ("MULTIPLE_SCATTERING", "NISHITA", "SINGLE_SCATTERING"):
        try:
            sky.sky_type = t; break
        except TypeError:
            pass
    sky.sun_elevation = SUN_EL; sky.sun_rotation = SUN_AZ
    try: sky.air_density = 2.0; sky.dust_density = 4.0
    except AttributeError: pass
    wl.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.12
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.5; sun.color = (1.0, 0.55, 0.28)
    sun.angle = math.radians(1.5)
    so = bpy.data.objects.new("sun", sun); col.objects.link(so)
    so.rotation_euler = (math.pi / 2 - SUN_EL, 0, SUN_AZ)
else:
    bg.inputs["Color"].default_value = (0.8, 0.8, 0.8, 1); bg.inputs["Strength"].default_value = 1.0

# ------------------------------------------------------------------ step 6: lights
for i, (p, c, w) in enumerate(lights_pts):
    ld = bpy.data.lights.new(f"pt{i}", "POINT"); ld.energy = w; ld.color = c; ld.shadow_soft_size = 0.15
    lo = bpy.data.objects.new(f"pt{i}", ld); lo.location = p; col.objects.link(lo)

# ------------------------------------------------------------------ step 7: air (haze → sun rays)
if STAGE >= 7:
    vm_ = bpy.data.materials.new("haze"); vm_.use_nodes = True
    vn = vm_.node_tree.nodes; vn.remove(vn["Principled BSDF"])
    pv = vn.new("ShaderNodeVolumePrincipled")
    pv.inputs["Density"].default_value = 0.010
    pv.inputs["Color"].default_value = (1.0, 0.85, 0.7, 1)
    pv.inputs["Anisotropy"].default_value = 0.6
    vm_.node_tree.links.new(pv.outputs["Volume"], vn["Material Output"].inputs["Volume"])
    box("haze", (0, LEN / 2 - 5, 8), (W * 2 + 2, LEN + 25, 16), vm_)

# ------------------------------------------------------------------ step 8: rain streaks
if STAGE >= 8:
    me = bpy.data.meshes.new("rain"); bm = bmesh.new()
    rr = random.Random(3)
    for _ in range(5000):
        x = rr.uniform(-W, W); y = rr.uniform(0.6, 30); z = rr.uniform(0, 9)
        ln = rr.uniform(0.25, 0.5); wd = 0.0025 + 0.002 * (1 - min(y, 20) / 20)
        tilt = 0.08
        v = [bm.verts.new((x - wd, y, z)), bm.verts.new((x + wd, y, z)),
             bm.verts.new((x + wd + tilt * ln, y, z + ln)), bm.verts.new((x - wd + tilt * ln, y, z + ln))]
        bm.faces.new(v)
    bm.to_mesh(me); bm.free()
    ro = bpy.data.objects.new("rain", me); col.objects.link(ro)
    rm = bpy.data.materials.new("rainmat"); rm.use_nodes = True
    rn = rm.node_tree.nodes; rl = rm.node_tree.links
    rn.remove(rn["Principled BSDF"])
    tr = rn.new("ShaderNodeBsdfTransparent"); em = rn.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.9, 0.8, 1); em.inputs["Strength"].default_value = 0.25
    mx = rn.new("ShaderNodeMixShader"); mx.inputs["Fac"].default_value = 0.35
    rl.new(tr.outputs[0], mx.inputs[1]); rl.new(em.outputs[0], mx.inputs[2])
    rl.new(mx.outputs[0], rn["Material Output"].inputs["Surface"])
    me.materials.append(rm)
    ro.visible_shadow = False

# ------------------------------------------------------------------ camera + render
cd = bpy.data.cameras.new("cam"); cd.lens = 26; cd.sensor_width = 36
cd.dof.use_dof = True; cd.dof.focus_distance = 14; cd.dof.aperture_fstop = 4.0
cam = bpy.data.objects.new("cam", cd); col.objects.link(cam); sc.camera = cam
cam.location = (-0.6, -2.0, 1.55)
cam.rotation_euler = (math.radians(92), 0, math.radians(-2))

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6; sc.cycles.volume_bounces = 1
sc.cycles.volume_step_rate = 4.0
sc.render.resolution_x, sc.render.resolution_y = RES, int(RES * 16 / 9)
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = -0.6
try: sc.view_settings.look = "AgX - Medium High Contrast"
except TypeError: pass
sc.render.filepath = OUT
os.makedirs(os.path.dirname(OUT), exist_ok=True)
nm = sum(1 for o in bpy.data.objects if o.type in ("MESH", "CURVE"))
print(f"stage {STAGE}: {nm} objects, {len(lights_pts)} lights, {len(bpy.data.materials)} materials")
bpy.ops.render.render(write_still=True)
print("wrote", OUT)
