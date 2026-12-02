"""«باران» — the city street at dusk: east sidewalk, Arin's shop with a rolling shutter, a bus-stop shelter at the curb.

    import set_street
    S = set_street.build()

Layout (metres): street along Y, road x ∈ [-4.5, 4.5]; east sidewalk x ∈ [4.5, 9]; building line (facades) at x = 9.
  SHOP: opening in the facade at y ∈ [-1.6, 1.6], height 2.8, interior x ∈ [9.3, 14.5], y ∈ [-2.6, 2.6].
        rolling shutter in the opening (x = 9.15), a small mesh window at y = -1.15, z ≈ 1.45;
        the RED BUTTON box sits on the inside of the left guide rail (y = -1.78, z = 1.25) — window and button
        fit in one vertical POV frame.
  BUS STOP: shelter at the curb x ∈ [4.75, 6.05], y ∈ [1.4, 4.2], roof at 2.45 m (rain cannot pass it).
No words, signs, logos, flags or place names anywhere.
"""
import bpy, math, random, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "zombie_center", "sets")]
import props as P
import env_city as E

R = random.Random(11)
FL = 0.15                                                  # sidewalk / shop floor height
SHOP = dict(x=9.0, y0=-1.6, y1=1.6, h=2.8, depth=5.2)
WIN = dict(y=-1.15, z=FL + 1.45, w=0.42, h=0.3)                 # mesh window in the shutter (centre, size)
BUTTON = (9.36, -1.78, FL + 1.25)                               # front face of the red button box (on the inner face of the left post, facing into the shop)
STOP = dict(x0=4.75, x1=6.05, y0=7.0, y1=9.8, h=2.45)


def _own(o):
    return E._own(o)


def shopfront(y0, y1, lit, seed, h=3.2):
    """A neighbouring shop: lit display window (no sign) or a closed shutter."""
    w = y1 - y0
    if lit:
        col = R.choice([(1.0, 0.86, 0.62), (0.95, 0.95, 1.0), (1.0, 0.78, 0.55)])
        m = P.mat(f"MAT_ShopLit_{seed}", (0.15, 0.15, 0.15), rough=0.05, emit=col, strength=R.uniform(1.6, 3.0))
        _own(P.box((SHOP["x"] - 0.02, (y0 + y1) / 2, 1.45), (0.04, w - 0.4, 2.3), m, f"ENV_ShopWindow_{seed}"))
        L = bpy.data.lights.new(f"LGT_Shop_{seed}", "AREA"); L.energy = 160; L.size = w - 0.6; L.size_y = 2.0
        L.shape = "RECTANGLE"; L.color = col
        lo = bpy.data.objects.new(f"LGT_Shop_{seed}", L); lo.location = (SHOP["x"] - 0.15, (y0 + y1) / 2, 1.5)
        lo.rotation_euler = (0, math.radians(-90), 0); E._coll().objects.link(lo)
    else:
        sh = bpy.data.materials.get("MAT_Shutter") or P.grime(P.mat("MAT_Shutter", (0.32, 0.32, 0.31), rough=0.5, metal=0.5), 0.8, 0.5, 0.2, 0.0)
        _own(P.box((SHOP["x"] - 0.03, (y0 + y1) / 2, 1.5), (0.06, w - 0.4, 2.9), sh, f"ENV_ShutterClosed_{seed}"))
    # blank lightbox above the shop (no words)
    bm = P.mat(f"MAT_Lightbox_{seed}", (0.2, 0.2, 0.2), rough=0.3, emit=R.choice([(0.9, 0.3, 0.2), (0.2, 0.5, 0.9), (0.95, 0.85, 0.5)]),
               strength=1.2 if lit else 0.0)
    _own(P.box((SHOP["x"] - 0.08, (y0 + y1) / 2, 3.25), (0.12, w - 0.6, 0.5), bm, f"ENV_Lightbox_{seed}"))


def shutter_material():
    m = P.mat("MAT_RollingShutter", (0.5, 0.51, 0.5), rough=0.38, metal=0.75)
    nt = m.node_tree; p = P._bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 3.6; wv.inputs["Distortion"].default_value = 0.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.6; b.inputs["Distance"].default_value = 0.02
    nt.links.new(wv.outputs["Fac"], b.inputs["Height"]); nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    P.grime(m, scale=1.2, dark=0.6, rough_var=0.2, bump=0.0)
    return m


def build_shop():
    x, y0, y1, h, D = SHOP["x"], SHOP["y0"], SHOP["y1"], SHOP["h"], SHOP["depth"]
    wall_m = E.facade("MAT_Facade_Shop", (0.55, 0.5, 0.44), lit_frac=0.12, seed=101)
    tiles = P.tiles("MAT_ShopFloor", (0.75, 0.74, 0.7), (0.62, 0.61, 0.58), (0.4, 0.4, 0.38), size=0.4, rough=0.25)
    inner = P.grime(P.mat("MAT_ShopWall", (0.82, 0.8, 0.74), rough=0.8), 1.5, 0.7, 0.1, 0.0)
    # the building: facade pieces around the opening (wall thickness 0.3) + upper floors
    yA, yB, top = -13.0, 13.0, 15.0
    _own(P.box((x + 0.15, (yA + y0 - 1.0) / 2, top / 2), (0.3, (y0 - 1.0) - yA, top), wall_m, "ENV_Facade_L"))
    _own(P.box((x + 0.15, (y1 + 1.0 + yB) / 2, top / 2), (0.3, yB - (y1 + 1.0), top), wall_m, "ENV_Facade_R"))
    _own(P.box((x + 0.15, y0 - 0.5, top / 2), (0.3, 1.0, top), wall_m, "ENV_Facade_PostL"))
    _own(P.box((x + 0.15, y1 + 0.5, top / 2), (0.3, 1.0, top), wall_m, "ENV_Facade_PostR"))
    _own(P.box((x + 0.15, 0, (FL + h + top) / 2), (0.3, y1 - y0, top - h - FL), wall_m, "ENV_Facade_Lintel"))
    _own(P.box((x + 8.0, 0, top / 2), (16, yB - yA, top), wall_m, "ENV_Building_Shop_Back")).location.x = x + 0.3 + D + 8.0
    # interior box (floor, ceiling, side + back walls)
    _own(P.box((x + 0.3 + D / 2, 0, FL / 2), (D + 0.3, 5.2, FL), tiles, "SHOP_Floor"))
    _own(P.box((x + 0.3 + D / 2, 0, FL + 3.1), (D, 5.2, 0.1), inner, "SHOP_Ceiling"))
    for s in (-1, 1):
        _own(P.box((x + 0.3 + D / 2, s * 2.65, FL + 1.55), (D, 0.1, 3.1), inner, f"SHOP_SideWall_{s}"))
    _own(P.box((x + 0.3 + D + 0.05, 0, FL + 1.55), (0.1, 5.2, 3.1), inner, "SHOP_BackWall"))
    # shelves with goods (plain boxes / bottles, no labels), a counter on the right
    shelf_m = P.mat("MAT_ShopShelf", (0.85, 0.85, 0.84), rough=0.4, metal=0.3)
    goods = [P.mat(f"MAT_Goods_{i}", c, rough=0.45) for i, c in enumerate(
        [(0.75, 0.2, 0.15), (0.2, 0.45, 0.75), (0.9, 0.75, 0.3), (0.3, 0.6, 0.35), (0.85, 0.85, 0.82), (0.55, 0.3, 0.6)])]
    for sx in (x + 2.0, x + 3.6):
        for sy in (-2.3,):
            for z in (FL + 0.15, FL + 0.6, FL + 1.05, FL + 1.5, FL + 1.95):
                _own(P.box((sx, sy, z), (1.4, 0.45, 0.03), shelf_m, "SHOP_ShelfBoard"))
                k = 0
                while k < 6:
                    g = R.choice(goods)
                    bw = R.uniform(0.12, 0.2); bh = R.uniform(0.15, 0.32)
                    _own(P.box((sx - 0.6 + k * 0.23, sy + R.uniform(-0.05, 0.05), z + bh / 2 + 0.015), (bw, 0.16, bh), g, "SHOP_Good"))
                    k += 1
    _own(P.box((x + 4.6, -2.3, FL + 1.1), (0.04, 0.5, 2.2), shelf_m, "SHOP_ShelfEnd"))
    counter_m = P.wood("MAT_Counter", (0.45, 0.3, 0.18))
    _own(P.box((x + 3.4, 1.8, FL + 0.5), (2.2, 0.7, 1.0), counter_m, "SHOP_Counter"))
    fridge = P.mat("MAT_Fridge", (0.9, 0.95, 1.0), rough=0.1, emit=(0.85, 0.95, 1.0), strength=1.4)
    _own(P.box((x + 5.2, 1.5, FL + 1.0), (0.6, 1.6, 2.0), fridge, "SHOP_Fridge"))
    # fluorescent tubes + their light
    tube = P.mat("MAT_Tube", (0.9, 0.9, 0.9), emit=(0.92, 0.97, 1.0), strength=12.0)
    for ty in (-1.0, 1.0):
        _own(P.box((x + 2.8, ty, FL + 3.03), (2.4, 0.08, 0.05), tube, "SHOP_Tube"))
        L = bpy.data.lights.new(f"LGT_ShopTube_{ty}", "AREA"); L.energy = 260; L.shape = "RECTANGLE"; L.size = 2.4; L.size_y = 0.2
        L.color = (0.92, 0.97, 1.0)
        lo = bpy.data.objects.new(f"LGT_ShopTube_{ty}", L); lo.location = (x + 2.8, ty, FL + 2.98); E._coll().objects.link(lo)
    # shutter guide rails + top housing
    rail_m = P.mat("MAT_Rail", (0.35, 0.36, 0.36), rough=0.45, metal=0.7)
    for yy in (y0 - 0.04, y1 + 0.04):
        _own(P.box((x + 0.15, yy, FL + h / 2), (0.12, 0.08, h), rail_m, "SHOP_Rail"))
    _own(P.box((x + 0.42, 0, FL + h + 0.2), (0.5, y1 - y0 + 0.2, 0.4), rail_m, "SHOP_ShutterHousing"))
    # the shutter itself: slatted metal with a mesh window; travel = up into the lintel (hidden) / down to the floor
    sm = shutter_material()
    sh = P.box((x + 0.15, 0, FL + h / 2), (0.03, y1 - y0 - 0.02, h), sm, "SHOP_Shutter")
    _own(sh)
    cut = P.box((x + 0.15, WIN["y"], WIN["z"]), (0.2, WIN["w"], WIN["h"]), sm, "SHOP_ShutterCut")
    _own(cut); cut.hide_render = True; cut.hide_viewport = True; cut.display_type = "WIRE"
    bo = sh.modifiers.new("window", "BOOLEAN"); bo.object = cut; bo.operation = "DIFFERENCE"
    P.parent_keep(cut, sh)
    wire = P.mat("MAT_MeshWire", (0.2, 0.2, 0.2), rough=0.4, metal=0.8)
    grid = []
    n = 7
    for i in range(1, n):
        yy = WIN["y"] - WIN["w"] / 2 + i * WIN["w"] / n
        grid.append(P.box((x + 0.15, yy, WIN["z"]), (0.006, 0.005, WIN["h"]), wire, "SHOP_MeshWire"))
    for i in range(1, 5):
        zz = WIN["z"] - WIN["h"] / 2 + i * WIN["h"] / 5
        grid.append(P.box((x + 0.15, WIN["y"], zz), (0.006, WIN["w"], 0.005), wire, "SHOP_MeshWire"))
    frame_m = P.mat("MAT_WinFrame", (0.25, 0.25, 0.25), rough=0.5, metal=0.7)
    for dz in (-1, 1):
        grid.append(P.box((x + 0.15, WIN["y"], WIN["z"] + dz * (WIN["h"] / 2 + 0.012)), (0.05, WIN["w"] + 0.05, 0.025), frame_m, "SHOP_WinFrame"))
    for dy in (-1, 1):
        grid.append(P.box((x + 0.15, WIN["y"] + dy * (WIN["w"] / 2 + 0.012), WIN["z"]), (0.05, 0.025, WIN["h"] + 0.05), frame_m, "SHOP_WinFrame"))
    for g in grid:
        _own(g); P.parent_keep(g, sh)
    sh["open_z"] = h + 0.05                     # location.z offset when fully open (hidden in the lintel)
    sh["base_z"] = sh.location.z
    # red button control box on the inside of the left rail
    box_m = P.mat("MAT_CtrlBox", (0.75, 0.74, 0.7), rough=0.4)
    red = P.mat("MAT_RedButton", (0.75, 0.03, 0.02), rough=0.25, emit=(1.0, 0.05, 0.02), strength=0.6)
    grn = P.mat("MAT_GreenButton", (0.05, 0.4, 0.08), rough=0.25)
    bx, by, bz = BUTTON
    ctrl = P.box((bx - 0.03, by, bz), (0.06, 0.14, 0.22), box_m, "SHOP_CtrlBox", bevel=0.01); _own(ctrl)
    btn = P.cyl((bx, by, bz + 0.04), (bx + 0.03, by, bz + 0.04), 0.032, red, "SHOP_RedButton", 24); _own(btn)
    bg_ = P.cyl((bx, by, bz - 0.05), (bx + 0.02, by, bz - 0.05), 0.022, grn, "SHOP_GreenButton", 20); _own(bg_)
    cable = P.cyl((bx - 0.03, by, bz + 0.11), (bx - 0.03, by, FL + h + 0.05), 0.012, rail_m, "SHOP_Cable"); _own(cable)
    return dict(shutter=sh, button=btn)


AWN = dict(x0=5.2, x1=9.0, y0=-3.2, y1=3.2, z_wall=3.0, z_edge=2.6)   # the shop's canopy over the sidewalk (dry under it)


def build_awning():
    """Dark-green canvas canopy from the facade out over the sidewalk, on two thin posts; front valance."""
    a = AWN
    cloth = P.grime(P.mat("MAT_Awning", (0.08, 0.22, 0.14), rough=0.85), 1.0, 0.6, 0.1, 0.0)
    frame = P.mat("MAT_AwningFrame", (0.15, 0.15, 0.15), rough=0.4, metal=0.7)
    me = bpy.data.meshes.new("SHOP_Awning")
    vs = [(a["x1"], a["y0"], a["z_wall"]), (a["x1"], a["y1"], a["z_wall"]), (a["x0"], a["y1"], a["z_edge"]), (a["x0"], a["y0"], a["z_edge"])]
    me.from_pydata(vs, [], [(0, 1, 2, 3)]); me.update()
    ob = bpy.data.objects.new("SHOP_Awning", me); bpy.context.scene.collection.objects.link(ob)
    sol = ob.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.02
    ob.data.materials.append(cloth); _own(ob)
    _own(P.box((a["x0"], 0, a["z_edge"] - 0.15), (0.02, a["y1"] - a["y0"], 0.3), cloth, "SHOP_AwningValance"))
    for yy in (a["y0"] + 0.1, a["y1"] - 0.1):
        _own(P.cyl((a["x0"] + 0.05, yy, FL), (a["x0"] + 0.05, yy, a["z_edge"]), 0.03, frame, "SHOP_AwningPost"))
    return ob


def build_stop():
    x0, x1, y0, y1, h = STOP["x0"], STOP["x1"], STOP["y0"], STOP["y1"], STOP["h"]
    post = P.mat("MAT_StopPost", (0.2, 0.22, 0.24), rough=0.4, metal=0.7)
    glass = P.glass("MAT_StopGlass", tint=(0.85, 0.92, 0.95), rough=0.05)
    roof = P.mat("MAT_StopRoof", (0.25, 0.27, 0.3), rough=0.5, metal=0.5)
    objs = []
    for (xx, yy) in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
        objs.append(P.cyl((xx, yy, FL), (xx, yy, h), 0.04, post, "STOP_Post"))
    objs.append(P.box(((x0 + x1) / 2, (y0 + y1) / 2, h + 0.04), (x1 - x0 + 0.5, y1 - y0 + 0.4, 0.08), roof, "STOP_Roof"))
    objs.append(P.box((x1, (y0 + y1) / 2, 1.25), (0.02, y1 - y0, 2.0), glass, "STOP_BackGlass"))
    objs.append(P.box(((x0 + x1) / 2, y1, 1.25), (x1 - x0, 0.02, 2.0), glass, "STOP_SideGlass"))
    bench = P.wood("MAT_StopBench", (0.5, 0.35, 0.2))
    objs.append(P.box((x1 - 0.35, (y0 + y1) / 2, 0.6), (0.4, y1 - y0 - 0.6, 0.05), bench, "STOP_Bench"))
    lit = P.mat("MAT_StopLit", (0.2, 0.2, 0.2), emit=(0.95, 0.97, 1.0), strength=2.5)
    objs.append(P.box(((x0 + x1) / 2, (y0 + y1) / 2, h - 0.02), (0.3, y1 - y0 - 0.4, 0.03), lit, "STOP_Lamp"))
    for o in objs:
        _own(o)
    L = bpy.data.lights.new("LGT_StopLamp", "AREA"); L.energy = 60; L.size = 0.4; L.size_y = 2.4; L.shape = "RECTANGLE"
    lo = bpy.data.objects.new("LGT_StopLamp", L); lo.location = ((x0 + x1) / 2, (y0 + y1) / 2, h - 0.06); E._coll().objects.link(lo)
    return objs


def world(sc):
    """Dusk sky that is keyed to the acid storm by set_storm(frame_calm, frame_storm)."""
    w = bpy.data.worlds.new("WORLD_Dusk"); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexGradient"); sky.gradient_type = "LINEAR"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(sep.outputs[2], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = 0.5; ramp.color_ramp.elements[0].color = (0.9, 0.45, 0.25, 1)   # horizon glow
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (0.12, 0.16, 0.32, 1)  # dusk blue
    storm = nt.nodes.new("ShaderNodeMix"); storm.data_type = "RGBA"; storm.name = "STORM"
    storm.inputs[7].default_value = (0.32, 0.36, 0.08, 1)                                                    # sickly yellow-green
    nt.links.new(ramp.outputs[0], storm.inputs[6]); nt.links.new(storm.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = 1.6
    return w


def set_storm(sc, f_calm, f_storm, sun):
    """Sky + sun turn from dusk to the acid storm between the two frames."""
    st = sc.world.node_tree.nodes["STORM"]
    for f, v in ((f_calm, 0.0), (f_storm, 0.92)):
        st.inputs[0].default_value = v; st.inputs[0].keyframe_insert("default_value", frame=f)
    for f, (c, e) in ((f_calm, ((1.0, 0.62, 0.38), 2.2)), (f_storm, ((0.7, 0.85, 0.3), 1.0))):
        sun.data.color = c; sun.data.energy = e
        sun.data.keyframe_insert("color", frame=f); sun.data.keyframe_insert("energy", frame=f)


def build():
    sc = bpy.context.scene
    asph = E.asphalt()
    side = P.tiles("MAT_Sidewalk", (0.48, 0.46, 0.43), (0.42, 0.4, 0.38), (0.25, 0.25, 0.24), size=0.5, rough=0.6)
    curb = P.grime(P.mat("MAT_Curb", (0.55, 0.54, 0.52), rough=0.8), 2.0, 0.6, 0.1, 0.05)
    _own(P.plane((0, 0, 0), (9, 120), asph, name="ENV_Road"))
    _own(P.box((6.75, 0, 0.075), (4.5, 120, 0.15), side, "ENV_Sidewalk_E"))
    _own(P.box((-6.75, 0, 0.075), (4.5, 120, 0.15), side, "ENV_Sidewalk_W"))
    for s in (-1, 1):
        _own(P.box((s * 4.55, 0, 0.075), (0.15, 120, 0.16), curb, "ENV_Curb"))
    # lane markings (paint, no words)
    paint = P.mat("MAT_LinePaint", (0.85, 0.85, 0.8), rough=0.6)
    for y in range(-58, 60, 6):
        _own(P.plane((0, y, 0.003), (0.15, 3.0), paint, name="ENV_Lane"))
    shop = build_shop()
    # neighbouring shopfronts on the east side, south and north of Arin's shop
    k = 0
    for (a, b) in ((-12.6, -9.4), (-9.0, -5.4), (-5.0, -2.7), (2.7, 6.2), (6.6, 9.8), (10.2, 12.8)):
        shopfront(a, b, lit=(k % 3 != 2), seed=k); k += 1
    # the far (west) side: building blocks + more buildings north/south of the shop building
    cols = [(0.55, 0.5, 0.45), (0.48, 0.45, 0.42), (0.6, 0.55, 0.48), (0.42, 0.43, 0.45)]
    y = -60.0; sd = 200
    while y < 60:
        w = R.uniform(9, 15)
        E.building_block(-9.0, -22.0, y, min(60, y + w), R.uniform(12, 26), cols[sd % 4], sd); sd += 1
        y += w + 0.15
    for (a, b) in ((-60, -13.2), (13.2, 60)):
        y = a
        while y < b:
            w = min(R.uniform(9, 15), b - y)
            E.building_block(9.0, 22.0, y, y + w, R.uniform(12, 26), cols[sd % 4], sd); sd += 1
            y += w + 0.15
    stop = build_stop()
    awning = build_awning()
    # street lamps (sodium, on at dusk), parked cars (not in front of the shop or the stop)
    for i, (x, yy) in enumerate(((5.0, -16), (5.0, 11.5), (-5.0, -4), (-5.0, 18), (5.0, 30), (-5.0, -30))):
        E.street_lamp((x, yy, 0.15), True, f"PROP_STREET_LAMP_{i}", sodium=True)
    carcols = [(0.6, 0.6, 0.58), (0.15, 0.17, 0.22), (0.5, 0.1, 0.08), (0.75, 0.75, 0.72), (0.2, 0.3, 0.25), (0.08, 0.08, 0.09)]
    spots = [(3.4, 0.7, 0), (3.4, -5.6, 0), (3.4, -12.5, 0), (3.4, 14.5, 0), (-3.4, -6.0, 180), (-3.4, 12.0, 180)]   # [0] = the rabbit hides under it, [1] = first drop on its bonnet
    cars = [E.car((x, y, 0), yaw, carcols[i], f"PROP_CAR_{i}") for i, (x, y, yaw) in enumerate(spots)]
    w = world(sc)
    sun = bpy.data.lights.new("LGT_Sun", "SUN"); sun.energy = 2.2; sun.color = (1.0, 0.62, 0.38); sun.angle = math.radians(2)
    so = bpy.data.objects.new("LGT_Sun", sun); so.rotation_euler = (math.radians(78), 0, math.radians(-120)); E._coll().objects.link(so)
    return dict(shutter=shop["shutter"], button=shop["button"], stop=stop, cars=cars, sun=so, world=w, awning=awning)


def shutter_keys(sh, keys):
    """keys: [(frame, openness 0..1)] — 1 = fully up (hidden), 0 = closed to the floor."""
    for f, o in keys:
        sh.location.z = sh["base_z"] + sh["open_z"] * o
        sh.keyframe_insert("location", index=2, frame=f)
