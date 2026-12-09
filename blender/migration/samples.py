"""Migration channel («آرش»), episode 1 — style sample stills, one scene per run.

    ../cast/bpy.sh samples.py -- --scene room|kitchen|border --style real|toon [--quick]
        -> out/sample_<scene>_<style>.png

    room     night, Tehran: the passport site says «رد شد» (he never did military service), city behind the window
    kitchen  dawn: mother at the table with two glasses of tea, Arash at the door with his backpack
    border   night, snow on the mountains at the Iran–Turkey border: Arash and two others climbing, a torch
"""
import bpy, sys, os, math, random
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, os.path.join(HERE, "..", "studio"))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default):
    return argv[argv.index(name) + 1] if name in argv else default


SCENE = arg("--scene", "room")
STYLE = arg("--style", "real")
QUICK = "--quick" in argv
TEX = os.path.join(HERE, "textures")

bpy.ops.wm.read_factory_settings(use_empty=True)
import cast            # noqa: E402
import props as P      # noqa: E402
import toon_look as T  # noqa: E402

if STYLE == "toon":
    cast.STYLE = cast.CARTOON
sc = bpy.context.scene
CHARS = []


def facing_to(a, b):
    return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))


def put(ch, pos, facing, **st):
    ch.animate(1, 0.0, pos, facing, **st)
    ch.flush()


def spawn(key, extra=None, **kw):
    if extra is not None:
        ch = cast.spawn_extra("adult", extra, quality="extra")
        d = cast.extra_def("adult", extra)
    else:
        ch = cast.spawn(key, **kw)
        d = cast.CAST[key]
    skin = tuple(c * 0.78 for c in d.get("skin_tint", cast.WARM))
    T.SKIN[ch.name] = (skin, {k: v for k, v in d.get("clothes", {}).items() if v})
    CHARS.append(ch)
    return ch


def camera(eye, look, lens, fstop=2.8):
    c = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(c)
    c.location = eye
    c.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    c.data.lens = lens
    c.data.sensor_width = 36
    c.data.dof.use_dof = STYLE == "real"
    c.data.dof.focus_distance = (Vector(look) - Vector(eye)).length
    c.data.dof.aperture_fstop = fstop
    sc.camera = c
    return c


def world(top, bottom, strength=1.0):
    w = bpy.data.worlds.new("W")
    sc.world = w
    nt = w.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = P.lin(bottom) + (1,)
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = P.lin(top) + (1,)
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    return w, nt, ramp, bg


def point(loc, energy, color, radius=0.05, name="Pt"):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT"))
    sc.collection.objects.link(l)
    l.location = loc
    l.data.energy = energy
    l.data.color = color
    l.data.shadow_soft_size = radius
    return l


def room_shell(x0, x1, y0, y1, h, wall_m, floor_m, ceil_m, skip=()):
    P.box(((x0 + x1) / 2, (y0 + y1) / 2, -0.05), (x1 - x0 + 0.4, y1 - y0 + 0.4, 0.1), floor_m, "floor")
    P.box(((x0 + x1) / 2, (y0 + y1) / 2, h + 0.05), (x1 - x0 + 0.4, y1 - y0 + 0.4, 0.1), ceil_m, "ceiling")
    if "x0" not in skip:
        P.box((x0 - 0.08, (y0 + y1) / 2, h / 2), (0.16, y1 - y0 + 0.3, h), wall_m, "wall_x0")
    if "x1" not in skip:
        P.box((x1 + 0.08, (y0 + y1) / 2, h / 2), (0.16, y1 - y0 + 0.3, h), wall_m, "wall_x1")
    if "y0" not in skip:
        P.box(((x0 + x1) / 2, y0 - 0.08, h / 2), (x1 - x0 + 0.3, 0.16, h), wall_m, "wall_y0")


def wall_with_window(y, x0, x1, h, wx, ww, wz0, wz1, m, name="wall_win"):
    """A wall in the XZ plane at y with a rectangular hole."""
    t = 0.16
    P.box(((x0 + wx - ww / 2) / 2, y + t / 2, h / 2), (wx - ww / 2 - x0, t, h), m, name + "_l")
    P.box(((wx + ww / 2 + x1) / 2, y + t / 2, h / 2), (x1 - wx - ww / 2, t, h), m, name + "_r")
    P.box((wx, y + t / 2, wz0 / 2), (ww, t, wz0), m, name + "_b")
    P.box((wx, y + t / 2, (wz1 + h) / 2), (ww, t, h - wz1), m, name + "_t")
    fm = P.mat("WinFrame", (0.85, 0.85, 0.82), 0.4)
    for z in (wz0, wz1):
        P.box((wx, y + 0.02, z), (ww + 0.06, 0.08, 0.05), fm, "frame_h")
    for x in (wx - ww / 2, wx, wx + ww / 2):
        P.box((x, y + 0.02, (wz0 + wz1) / 2), (0.05, 0.08, wz1 - wz0), fm, "frame_v")


# ============================================================================ scenes
def scene_room():
    wall = P.mat("Wall", (0.55, 0.53, 0.5), 0.9)
    P.grime(wall, scale=3, dark=0.8)
    room_shell(-1.8, 1.8, -1.5, 2.0, 2.7, wall, P.wood("Floor", (0.4, 0.27, 0.17)), P.mat("Ceil", (0.7, 0.7, 0.68), 0.9))
    wall_with_window(2.0, -1.9, 1.9, 2.7, 0.35, 1.3, 1.0, 2.25, wall)
    city = P.image("City", os.path.join(TEX, "city_night.png"), strength=1.6, rough=1)
    P.plane((0.35, 9.0, 1.6), (16, 8), city, rot=(math.radians(90), 0, 0), name="city")
    # desk, laptop, lamp, mug, books
    desk = P.wood("Desk", (0.32, 0.22, 0.15), planks=False)
    P.box((0.3, 1.62, 0.74), (1.4, 0.65, 0.04), desk, "desk_top")
    for x in (-0.36, 0.96):
        P.box((x, 1.62, 0.36), (0.04, 0.6, 0.72), desk, "desk_side")
    dark = P.mat("Laptop", (0.07, 0.07, 0.08), 0.35, 0.6)
    P.box((0.25, 1.55, 0.77), (0.36, 0.25, 0.015), dark, "laptop_base")
    P.box((0.25, 1.69, 0.88), (0.36, 0.012, 0.24), dark, "laptop_lid", rot=(math.radians(-12), 0, 0))
    scr = P.image("Screen", os.path.join(TEX, "laptop.png"), strength=1.2, rough=0.3)
    P.plane((0.25, 1.682, 0.88), (0.33, 0.21), scr, rot=(math.radians(78), 0, 0), name="screen")
    P.cyl((0.75, 1.5, 0.76), (0.75, 1.5, 0.86), 0.04, P.mat("Mug", (0.75, 0.2, 0.15), 0.4), "mug")
    P.cyl((-0.15, 1.75, 0.76), (-0.15, 1.75, 1.15), 0.012, P.mat("LampPole", (0.1, 0.1, 0.1), 0.3, 1), "lamp")
    P.cyl((-0.15, 1.75, 1.15), (-0.05, 1.65, 1.1), 0.07, P.mat("Shade", (0.1, 0.1, 0.1), 0.4, 1), "lampshade")
    for i, c in enumerate([(0.5, 0.15, 0.1), (0.15, 0.3, 0.45), (0.6, 0.55, 0.3)]):
        P.box((0.82, 1.82, 0.79 + 0.035 * i), (0.22, 0.16, 0.03), P.mat(f"Book{i}", c, 0.7), "book")
    # bed and shelf on the left
    P.box((-1.3, 0.2, 0.22), (0.95, 2.0, 0.44), P.wood("Bed", (0.3, 0.2, 0.13), planks=False), "bed")
    P.box((-1.3, 0.2, 0.5), (0.9, 1.95, 0.14), P.mat("Blanket", (0.22, 0.28, 0.4), 0.95), "blanket", bevel=0.05)
    P.box((-1.3, 1.0, 0.6), (0.6, 0.3, 0.14), P.mat("Pillow", (0.85, 0.83, 0.78), 0.95), "pillow", bevel=0.05)
    P.box((1.72, 0.5, 1.6), (0.25, 1.0, 0.03), desk, "shelf")
    # chair
    cm = P.mat("Chair", (0.1, 0.1, 0.11), 0.5)
    P.box((0.3, 1.0, 0.46), (0.48, 0.46, 0.06), cm, "seat", bevel=0.02)
    P.box((0.3, 0.76, 0.75), (0.46, 0.05, 0.5), cm, "back", bevel=0.02)
    P.cyl((0.3, 1.0, 0.0), (0.3, 1.0, 0.44), 0.025, cm, "chair_leg")
    # Arash at the desk, slumped, looking at the screen
    ar = spawn("arash")
    put(ar, (0.3, 0.95, 0.0), 0.0, sit=1.0, arms="desk", look=(0, -14), worry=1.6, lean=12)
    # light: the screen on his face, warm lamp, cold city through the window, very dim room
    P.area_light((0.25, 1.62, 0.9), (0.3, 0.9, 1.2), 6, 0.3, (0.75, 0.82, 1.0), name="screen_glow")
    point((-0.05, 1.62, 1.05), 12, (1.0, 0.72, 0.42), 0.04, "desk_lamp")
    P.area_light((0.35, 2.4, 1.6), (0.3, 0.0, 0.8), 25, 1.3, (0.45, 0.55, 1.0), name="window_fill")
    P.area_light((1.4, -1.2, 2.5), (0.3, 1.0, 1.0), 6, 1.0, (0.55, 0.6, 0.9), name="rim")
    world((0.02, 0.025, 0.05), (0.01, 0.01, 0.02), 0.3)
    camera((1.05, -0.35, 1.55), (0.05, 1.7, 0.95), 30, 2.2)


def scene_kitchen():
    wall = P.mat("KWall", (0.78, 0.74, 0.66), 0.9)
    P.grime(wall, scale=3, dark=0.8)
    room_shell(-2.2, 2.2, -2.2, 1.9, 2.7, wall, P.tiles("KFloor", (0.55, 0.52, 0.48), (0.5, 0.47, 0.43), (0.3, 0.3, 0.3), 0.4),
               P.mat("KCeil", (0.8, 0.8, 0.78), 0.9))
    wall_with_window(1.9, -2.3, 2.3, 2.7, 0.0, 1.1, 1.05, 2.1, wall, "kwall")
    world((0.25, 0.38, 0.65), (0.5, 0.55, 0.65), 1.0)
    sky = P.emit("Dawn", (0.45, 0.6, 0.85), 1.5)
    P.plane((0, 6, 1.5), (14, 8), sky, rot=(math.radians(90), 0, 0), name="dawn")
    # tiles behind the counter on the left
    tm = P.tiles("KTiles", (0.82, 0.86, 0.86), (0.78, 0.82, 0.83), (0.6, 0.6, 0.6), 0.15, coords="Object", wall=True)
    P.box((-2.19, 0.3, 1.25), (0.02, 2.6, 0.6), tm, "backsplash")
    cab = P.mat("Cabinet", (0.55, 0.42, 0.3), 0.5)
    P.box((-1.9, 0.3, 0.45), (0.6, 2.6, 0.9), cab, "counter", bevel=0.01)
    P.box((-1.9, 0.3, 0.92), (0.64, 2.64, 0.04), P.mat("Stone", (0.3, 0.3, 0.32), 0.3), "counter_top")
    P.box((-2.0, 0.3, 1.95), (0.4, 2.6, 0.7), cab, "upper", bevel=0.01)
    P.box((-1.85, 1.55, 0.95), (0.7, 0.6, 1.9), P.mat("Fridge", (0.85, 0.85, 0.83), 0.25, 0.1), "fridge", bevel=0.03)
    # kettle on the counter
    P.cyl((-1.85, -0.4, 0.94), (-1.85, -0.4, 1.12), 0.09, P.mat("Kettle", (0.7, 0.7, 0.72), 0.2, 1), "kettle", 24)
    # table + two chairs
    tw = P.wood("Table", (0.5, 0.35, 0.22), planks=False)
    P.box((0.0, 0.55, 0.74), (1.2, 0.8, 0.04), tw, "table_top", bevel=0.01)
    for x in (-0.55, 0.55):
        for y in (0.2, 0.9):
            P.box((x, y, 0.36), (0.05, 0.05, 0.72), tw, "table_leg")
    cloth = P.mat("Cloth", (0.75, 0.68, 0.55), 0.95)
    P.box((0.0, 0.55, 0.765), (0.8, 0.5, 0.004), cloth, "runner")
    cm = P.wood("KChair", (0.42, 0.28, 0.17), planks=False)
    P.box((0.0, 1.2, 0.46), (0.44, 0.44, 0.05), cm, "mom_seat")
    P.box((0.0, 1.43, 0.75), (0.44, 0.04, 0.55), cm, "mom_back")
    P.box((-0.75, 0.55, 0.46), (0.44, 0.44, 0.05), cm, "empty_seat")
    P.box((-0.98, 0.55, 0.75), (0.04, 0.44, 0.55), cm, "empty_back")
    # mother at the table, Arash standing in the doorway with his backpack
    mom = spawn("arash_mom")
    put(mom, (0.0, 1.15, 0.0), 180.0, sit=1.0, arms="mug", look=(0, -18), worry=1.8)
    ar = spawn("arash")
    cast.add_backpack(ar, (0.12, 0.13, 0.12))
    put(ar, (1.0, -0.95, 0.0), facing_to((1.0, -0.95), (0.0, 1.15)) + 10, look=(0, -6), worry=1.2)
    bpy.context.view_layer.update()
    # tea: one glass in her hands, one untouched on his side of the table
    glass = P.glass("TeaGlass", (0.95, 0.95, 0.95))
    tea = P.mat("Tea", (0.55, 0.16, 0.04), 0.05, trans=0.6)
    hl, hr = mom.hand_world("l"), mom.hand_world("r")
    c = (hl + hr) / 2 + Vector((0, -0.05, 0))
    for i, (x, y) in enumerate(((c.x, c.y), (0.25, 0.3))):
        P.cyl((x, y, 0.765), (x, y, 0.86), 0.032, glass, "tea_glass")
        P.cyl((x, y, 0.77), (x, y, 0.84), 0.028, tea, "tea")
        P.cyl((x, y, 0.763), (x, y, 0.768), 0.06, P.mat("Saucer", (0.9, 0.9, 0.88), 0.2), "saucer")
    P.cyl((-0.3, 0.55, 0.765), (-0.3, 0.55, 0.8), 0.11, P.mat("Bowl", (0.2, 0.35, 0.55), 0.3), "sugar_bowl", 24)
    # lights: warm pendant over the table, cold dawn from the window
    P.cyl((0, 0.55, 2.7), (0, 0.55, 1.75), 0.006, P.mat("Cord", (0.05, 0.05, 0.05)), "cord")
    P.cyl((0, 0.55, 1.75), (0, 0.55, 1.6), 0.16, P.mat("PShade", (0.12, 0.25, 0.2), 0.4), "pendant", 24)
    point((0, 0.55, 1.55), 55, (1.0, 0.7, 0.42), 0.06, "pendant_bulb")
    P.area_light((0.0, 2.4, 1.6), (0.0, 0.0, 0.9), 120, 1.1, (0.55, 0.7, 1.0), name="dawn_window")
    P.area_light((1.9, -1.8, 2.4), (0.0, 0.6, 1.0), 25, 1.0, (0.9, 0.85, 0.8), name="fill")
    camera((1.95, -1.55, 1.5), (-0.1, 0.9, 1.0), 32, 2.4)


def ground(x, y):
    """Mountain pass: the path climbs toward +Y; behind (-Y) the land falls away to a valley with a town."""
    z = 0.16 * y
    if y < -12:
        z -= 0.012 * (y + 12) ** 2
    z = max(z, -60.0)
    z += 1.3 * noise.noise(Vector((x * 0.08, y * 0.08, 0.3))) + 0.25 * noise.noise(Vector((x * 0.4, y * 0.4, 1.7)))
    z += 0.004 * x * x * (1 if y > -12 else 0.3)
    return z


def scene_border():
    import bmesh
    random.seed(4)
    bm = bmesh.new()
    n = 160
    xs = [-70 + 140 * i / (n - 1) for i in range(n)]
    ys = [-170 + 190 * (j / (n - 1)) ** 0.6 for j in range(n)]
    vs = [[bm.verts.new((x, y, ground(x, y))) for x in xs] for y in ys]
    for j in range(n - 1):
        for i in range(n - 1):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new("land")
    bm.to_mesh(me)
    land = bpy.data.objects.new("land", me)
    sc.collection.objects.link(land)
    for p in me.polygons:
        p.use_smooth = True
    snow = P.mat("Snow", (0.86, 0.9, 0.97), 0.55)
    P.grime(snow, scale=0.6, dark=0.85, bump=0.15)
    land.data.materials.append(snow)
    # rocks poking through the snow
    rock = P.mat("Rock", (0.16, 0.15, 0.15), 0.85)
    P.grime(rock, scale=3, dark=0.6, bump=0.3)
    for k in range(70):
        x, y = random.uniform(-14, 14), random.uniform(-14, 18)
        if abs(x - 0.2 * y) < 1.6:
            continue
        s = random.uniform(0.2, 1.1)
        o = P.box((x, y, ground(x, y) + s * 0.15), (s * 1.4, s, s * 0.8), rock, "rock",
                  rot=(random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4), random.uniform(0, 6)), bevel=s * 0.2)
        o.modifiers.new("dis", "DISPLACE").strength = 0.15 * s
    # the town far below: scattered warm lights in the valley
    lamp = P.emit("TownLight", (1.0, 0.72, 0.4), 30)
    for k in range(380):
        x = random.gauss(0, 22)
        y = random.uniform(-160, -95)
        P.sphere((x, y, ground(x, y) + 0.3), random.uniform(0.15, 0.35), lamp, "townlight")
    # a far ridge on the horizon
    ridge = P.mat("Ridge", (0.45, 0.5, 0.62), 0.9)
    for k in range(9):
        x = -140 + 35 * k + random.uniform(-10, 10)
        o = P.sphere((x, -260, -30), 1, ridge, "ridge", scale=(random.uniform(35, 60), 20, random.uniform(28, 55)))
    # the three walkers: Arash in front, two strangers behind him; the last carries a torch
    ar = spawn("arash")
    cast.add_backpack(ar, (0.12, 0.13, 0.12))
    a0 = (0.0, 0.0)
    put(ar, (a0[0], a0[1], ground(*a0)), facing_to(a0, (0.4, 3)), walk=1.0, phase=0.9, look=(0, -8), worry=1.4, lean=10)
    walkers = [(ar, a0)]
    for i, (pos, ph) in enumerate((((0.9, -2.6), 2.6), ((-0.4, -5.0), 4.0))):
        ex = spawn(None, extra=3 + i)
        cast.add_backpack(ex, (0.2, 0.17, 0.12))
        put(ex, (pos[0], pos[1], ground(*pos)), facing_to(pos, (0.2, 2)), walk=1.0, phase=ph, look=(0, -12), lean=10,
            arms="hold" if i == 1 else "rest")
        walkers.append((ex, pos))
    bpy.context.view_layer.update()
    # torch in the last one's hand
    tor = walkers[-1][0]
    h = tor.hand_world("r")
    P.cyl(h, h + Vector((0.0, 0.2, -0.04)), 0.02, P.mat("Torch", (0.08, 0.08, 0.08), 0.4, 0.6), "torch")
    beam = bpy.data.objects.new("beam", bpy.data.lights.new("beam", "SPOT"))
    sc.collection.objects.link(beam)
    beam.location = h + Vector((0, 0.22, -0.04))
    beam.rotation_euler = (Vector((0.3, 2.0, ground(0.3, 2.0))) - beam.location).to_track_quat("-Z", "Y").to_euler()
    beam.data.energy = 220
    beam.data.color = (1.0, 0.9, 0.75)
    beam.data.spot_size = math.radians(28)
    beam.data.spot_blend = 0.5
    beam.data.shadow_soft_size = 0.02
    # moonlight + night sky with stars
    moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
    sc.collection.objects.link(moon)
    moon.rotation_euler = (math.radians(62), 0, math.radians(150))
    moon.data.energy = 0.9
    moon.data.color = (0.6, 0.7, 1.0)
    moon.data.angle = math.radians(1.5)
    w, nt, ramp, bg = world((0.012, 0.018, 0.045), (0.05, 0.06, 0.1), 1.0)
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 500
    nt.links.new(nt.nodes["Texture Coordinate"].outputs["Generated"], vor.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.025
    mr.inputs["From Max"].default_value = 0.0
    mr.inputs["To Max"].default_value = 3.0
    nt.links.new(vor.outputs["Distance"], mr.inputs["Value"])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 4
    nt.links.new(mr.outputs["Result"], pw.inputs[0])
    add = nt.nodes.new("ShaderNodeMix")
    add.data_type = "RGBA"
    add.blend_type = "ADD"
    add.inputs["Factor"].default_value = 1.0
    nt.links.new(ramp.outputs["Color"], add.inputs["A"])
    nt.links.new(pw.outputs[0], add.inputs["B"])
    nt.links.new(add.outputs["Result"], bg.inputs["Color"])
    # cold fill so faces read in the dark
    P.area_light((3.5, 4.0, ground(3.5, 4.0) + 3.0), (0, -1.5, ground(0, -1.5) + 1.2), 160, 3.0, (0.6, 0.7, 1.0), name="fill")
    # falling snow
    flake = P.emit("Flake", (0.9, 0.93, 1.0), 2.0)
    for k in range(500):
        x, y = random.uniform(-4, 5), random.uniform(-7, 6)
        P.sphere((x, y, ground(x, y) + random.uniform(0.2, 3.2)), random.uniform(0.006, 0.014), flake, "flake")
    eye = Vector((1.5, 3.6, ground(1.5, 3.6) + 1.35))
    camera(eye, (0.0, -1.2, ground(0, -1.2) + 1.15), 35, 2.8)
    if STYLE == "real":
        sc.world.node_tree  # mist: a thin volume over the valley
        vol = bpy.data.materials.new("Mist")
        vnt = vol.node_tree
        vnt.nodes.clear()
        vs_ = vnt.nodes.new("ShaderNodeVolumePrincipled")
        vs_.inputs["Density"].default_value = 0.004
        vs_.inputs["Color"].default_value = (0.6, 0.65, 0.8, 1)
        vnt.links.new(vs_.outputs[0], vnt.nodes.new("ShaderNodeOutputMaterial").inputs["Volume"])
        P.box((0, -90, -15), (300, 200, 60), vol, "mist")


{"room": scene_room, "kitchen": scene_kitchen, "border": scene_border}[SCENE]()

# ============================================================================ look + render
sc.frame_set(1)
spp = 16 if QUICK else 48
if STYLE == "toon":
    T.SAT = 0.75
    T.toonify(sc, samples=spp)
    inked = [o for o in bpy.data.objects if o.type == "MESH" and not any(
        k in o.name.lower() for k in ("high-poly", "lash", "brow", "teeth", "tongue", "eyes", "land", "flake", "townlight",
                                      "ridge", "city", "screen", "dawn", "mist", "floor", "ceiling", "tea"))]
    T.ink(inked, 0.006)
    sc.view_settings.exposure = 0.3 if SCENE == "border" else 0.0
else:
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = spp
    sc.eevee.use_shadows = True
    if hasattr(sc.eevee, "use_raytracing"):
        sc.eevee.use_raytracing = True
    sc.eevee.use_fast_gi = True
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = {"room": 0.6, "kitchen": 0.2, "border": 0.9}[SCENE]
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = 50 if QUICK else 100
sc.render.film_transparent = False
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
sc.render.filepath = os.path.join(HERE, "out", f"sample_{SCENE}_{STYLE}{'_q' if QUICK else ''}.png")
bpy.ops.render.render(write_still=True)
print("WROTE", sc.render.filepath)
