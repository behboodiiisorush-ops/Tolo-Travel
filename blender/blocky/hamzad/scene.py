"""«همزاد» — the whole film set, cast and staging; renders frames with a per-frame POV camera.
    ../../cast/bpy.sh scene.py --still            -> test/<shot>.png  (one frame from the middle of every shot)
    ../../cast/bpy.sh scene.py --still me_call,peephole
    ../../cast/bpy.sh scene.py --frames 60-200    -> frames/f_XXXX.png (skips frames already on disk)"""
import bpy, os, sys, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
for p in ("puppets", "cast", "studio"):
    sys.path.insert(0, os.path.join(B, p))
import puppets as PP   # noqa: E402
import mocap           # noqa: E402
from lines import SHOTS, FPS, END, fr, shot_at   # noqa: E402
MOC = os.path.join(B, "mocap")
AWAY = (60.0, 60.0, 0.0)
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc.render.engine = "CYCLES"
sc.cycles.samples = int(os.environ.get("SAMPLES", "14"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
RES = float(os.environ.get("RES", "0.5"))
sc.render.resolution_x, sc.render.resolution_y = int(1080 * RES), int(1920 * RES)
sc.view_settings.view_transform = "Standard"
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, fr(END)


def mat(name, rgb, rough=0.6, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def box(name, size, loc, m, rot=(0, 0, 0), bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        o.modifiers.new("bv", "BEVEL").width = bevel
    o.data.materials.append(m)
    return o


def span(name, x0, x1, y0, y1, z0, z1, m, bevel=0.0):
    return box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bevel=bevel)


def cyl(name, r, d, loc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=32)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    return o


def light(name, kind, loc, energy, color, size=0.3, rot=(0, 0, 0)):
    bpy.ops.object.light_add(type=kind, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.energy = energy
    o.data.color = color
    if kind == "AREA":
        o.data.size = size
    else:
        o.data.shadow_soft_size = size
    return o


# ================================================================== the house
WALL = mat("wall", (0.55, 0.52, 0.48), 0.9)
HWALL = mat("hallwall", (0.62, 0.55, 0.45), 0.9)
FLOOR = mat("floor", (0.35, 0.22, 0.13), 0.5)
WOOD = mat("wood", (0.3, 0.18, 0.1), 0.5)
SHEET = mat("sheet", (0.8, 0.8, 0.82), 0.9)
BLANKET = mat("blanket", (0.25, 0.3, 0.45), 0.9)
TRIM = mat("trim", (0.85, 0.83, 0.8), 0.5)
OUTW = mat("outwall", (0.62, 0.6, 0.56), 0.95)
ROOF = mat("roof", (0.25, 0.14, 0.12), 0.8)
GRASS = mat("grass", (0.12, 0.22, 0.1), 0.95)
WARM = mat("warmwin", (1.0, 0.72, 0.4), 0.5, 3.0)
NIGHT = mat("night", (0.1, 0.13, 0.3), 0.1, 1.5)
H = 2.7
# --- bedroom (x -2.2..2.2, y -2.2..2.2)
span("floor", -3.7, 5.7, -4.15, 2.3, -0.05, 0, FLOOR)
span("bedWallN", -2.2, 2.2, 2.1, 2.2, 0, H, WALL)
span("bedWallW", -2.2, -2.1, -2.2, 2.2, 0, H, WALL)
span("bedWallE", 2.1, 2.2, -2.2, 2.2, 0, H, WALL)
span("bedWallS_a", -2.2, -0.12, -2.2, -2.1, 0, H, WALL)
span("bedWallS_b", 0.86, 2.2, -2.2, -2.1, 0, H, WALL)
span("bedWallS_top", -0.12, 0.86, -2.2, -2.1, 2.05, H, WALL)
for x in (-0.12, 0.86):
    box("doorFrame", (0.07, 0.16, 2.06), (x, -2.15, 1.03), TRIM)
box("doorFrameT", (1.05, 0.16, 0.07), (0.37, -2.15, 2.05), TRIM)
box("bedroomDoor", (0.05, 0.88, 2.0), (0.84, -2.62, 1.0), WOOD)      # open into the hall
span("ceiling", -3.7, 5.7, -4.15, 2.3, H, H + 0.05, WALL)
# window (west wall) with curtains; moonlight in the room
box("winFrame", (0.08, 1.1, 1.1), (-2.1, 0.15, 1.6), TRIM)
box("winGlass", (0.08, 0.95, 0.95), (-2.09, 0.15, 1.6), NIGHT, bevel=0)
box("winBarV", (0.09, 0.04, 0.95), (-2.08, 0.15, 1.6), TRIM, bevel=0)
box("winBarH", (0.09, 0.95, 0.04), (-2.08, 0.15, 1.6), TRIM, bevel=0)
for y in (-0.55, 0.85):
    box("curtain", (0.06, 0.3, 1.4), (-2.04, y, 1.55), mat("curtain", (0.4, 0.15, 0.2), 0.95))
MOON_IN = light("moonIn", "AREA", (-1.8, 0.15, 1.7), 60, (0.55, 0.65, 1.0), 1.0, (0, math.radians(-90), 0))
# bed, nightstand, lamp, rug, a shelf
box("bedFrame", (1.05, 2.05, 0.3), (-0.75, 1.05, 0.2), WOOD)
box("headboard", (1.1, 0.08, 1.0), (-0.75, 2.07, 0.5), WOOD)
box("mattress", (1.0, 2.0, 0.2), (-0.75, 1.05, 0.45), SHEET, bevel=0.04)
box("pillow", (0.7, 0.35, 0.14), (-0.75, 1.8, 0.6), SHEET, bevel=0.05)
box("blanket", (1.04, 1.3, 0.08), (-0.75, 0.7, 0.58), BLANKET, bevel=0.03)
box("stand", (0.45, 0.4, 0.55), (0.1, 1.85, 0.275), WOOD)
cyl("lampBase", 0.08, 0.05, (0.1, 1.85, 0.58), mat("brass", (0.6, 0.5, 0.25), 0.3))
cyl("lampPole", 0.015, 0.3, (0.1, 1.85, 0.75), mat("brass", (0.6, 0.5, 0.25), 0.3))
cyl("lampShade", 0.14, 0.16, (0.1, 1.85, 0.95), mat("shade", (0.85, 0.8, 0.65), 0.9, 0.6))
BEDLAMP = light("bedLamp", "POINT", (0.1, 1.85, 0.9), 18, (1.0, 0.75, 0.45), 0.1)
CH = mat("chair", (0.28, 0.17, 0.1), 0.5)            # a chair by the bed
box("chairSeat", (0.45, 0.45, 0.05), (0.32, 0.4, 0.45), CH)
box("chairBack", (0.45, 0.05, 0.5), (0.47, 0.22, 0.72), CH, rot=(0, 0, math.radians(38)))
for dx, dy in ((-0.18, -0.18), (0.18, -0.18), (-0.18, 0.18), (0.18, 0.18)):
    box("chairLeg", (0.04, 0.04, 0.45), (0.32 + dx, 0.4 + dy, 0.225), CH)
box("rug", (1.6, 1.1, 0.01), (0.1, -0.6, 0.005), mat("rug", (0.45, 0.2, 0.2), 0.95), bevel=0)
box("shelf", (0.9, 0.25, 0.04), (1.4, 2.0, 1.5), WOOD)
for i in range(5):
    box("book", (0.06, 0.2, 0.24 + 0.03 * (i % 2)), (1.1 + i * 0.08, 2.0, 1.64), mat("book%d" % i, (0.3 + 0.1 * i, 0.25, 0.2), 0.8))
box("wardrobe", (1.0, 0.6, 2.0), (1.55, -0.6, 1.0), WOOD)
# glasses on the nightstand (white milk / red)
GLASS = mat("glass", (0.85, 0.9, 0.95), 0.05)
MILK = mat("milk", (0.95, 0.95, 0.92), 0.4)
RED = mat("redmilk", (0.75, 0.02, 0.02), 0.35)
stand_milk = [cyl("standGlass", 0.035, 0.11, (0.2, 1.75, 0.61), GLASS), cyl("standMilk", 0.032, 0.09, (0.2, 1.75, 0.6), MILK)]
LAP = box("lapBlanket", (1.04, 1.15, 0.22), (-0.75, 0.95, 0.7), BLANKET, bevel=0.06)
stand_red = [cyl("standGlassR", 0.035, 0.11, (0.2, 1.75, 0.61), GLASS), cyl("standRed", 0.032, 0.09, (0.2, 1.75, 0.6), RED)]

# --- hallway (x -3.6..5.6, y -4.05..-2.2) with the kitchen corner (west) and the front door (east)
span("hallS", -3.6, 5.6, -4.15, -4.05, 0, H, HWALL)
span("hallW", -3.7, -3.6, -4.15, -2.2, 0, H, HWALL)
span("hallN_w", -3.7, -2.2, -2.3, -2.2, 0, H, HWALL)
span("hallN_e", 2.2, 5.7, -2.3, -2.2, 0, H, HWALL)
span("hallE_a", 5.6, 5.7, -4.15, -3.63, 0, H, HWALL)
span("hallE_b", 5.6, 5.7, -2.67, -2.2, 0, H, HWALL)
span("hallE_top", 5.6, 5.7, -3.63, -2.67, 2.1, H, HWALL)
for y in (-3.66, -2.64):
    box("fdFrame", (0.16, 0.07, 2.1), (5.65, y, 1.05), TRIM)
box("fdFrameT", (0.16, 1.03, 0.07), (5.65, -3.15, 2.1), TRIM)
FRONT_HINGE = (5.62, -3.6, 0)
fdoor = bpy.data.objects.new("frontDoorPivot", None); sc.collection.objects.link(fdoor); fdoor.location = FRONT_HINGE
fd = box("frontDoor", (0.06, 0.92, 2.05), (0, 0.46, 1.025), mat("fdoor", (0.22, 0.12, 0.07), 0.5))
fd.parent = fdoor
knob = cyl("knob", 0.03, 0.05, (-0.05, 0.82, 1.0), mat("brass2", (0.6, 0.5, 0.25), 0.3), rot=(0, math.radians(90), 0))
knob.parent = fdoor
cyl("peep", 0.012, 0.08, (0, 0.46, 1.55), mat("black", (0.02, 0.02, 0.02), 0.3), rot=(0, math.radians(90), 0)).parent = fdoor
HALL_LAMP = light("hallLamp", "POINT", (0.4, -3.15, 2.5), 90, (1.0, 0.78, 0.5), 0.2)
cyl("hallLampShade", 0.18, 0.1, (0.4, -3.15, 2.62), mat("shade", (0.85, 0.8, 0.65), 0.9, 0.6))
# coats, a mirror frame, a small table by the front door
box("hallTable", (0.4, 0.8, 0.8), (5.3, -2.55, 0.4), WOOD)
box("bowl", (0.2, 0.2, 0.06), (5.3, -2.6, 0.83), mat("bowl", (0.5, 0.45, 0.4), 0.6))
for i in range(3):
    box("coat", (0.15, 0.35, 0.8), (3.6 + i * 0.4, -4.0, 1.3), mat("coat%d" % i, (0.25 + 0.1 * i, 0.2, 0.18), 0.9))
box("frame", (0.6, 0.04, 0.8), (2.5, -2.32, 1.5), TRIM)
box("pic", (0.5, 0.05, 0.7), (2.5, -2.33, 1.5), mat("pic", (0.3, 0.35, 0.4), 0.8))
# kitchen corner: fridge (front faces +X), counter
FR = mat("fridge", (0.82, 0.82, 0.8), 0.25)
span("fridgeBack", -3.6, -3.55, -3.53, -2.77, 0, 1.8, FR)
span("fridgeL", -3.55, -2.88, -3.53, -3.48, 0, 1.8, FR)
span("fridgeR", -3.55, -2.88, -2.82, -2.77, 0, 1.8, FR)
span("fridgeTop", -3.55, -2.88, -3.53, -2.77, 1.75, 1.8, FR)
span("fridgeBot", -3.55, -2.88, -3.53, -2.77, 0, 0.1, FR)
INSIDE = mat("fridgein", (0.9, 0.92, 0.95), 0.4)
span("fridgeIn", -3.54, -3.53, -3.48, -2.82, 0.1, 1.75, INSIDE)
for z in (0.55, 0.95, 1.35):
    span("shelfF", -3.53, -2.92, -3.48, -2.82, z, z + 0.02, mat("shelfglass", (0.8, 0.88, 0.95), 0.05))
box("jar", (0.1, 0.1, 0.16), (-3.3, -3.3, 1.06), mat("jar", (0.7, 0.3, 0.1), 0.4))
box("box1", (0.2, 0.15, 0.12), (-3.25, -3.0, 0.62), mat("box1", (0.5, 0.6, 0.3), 0.6))
cyl("bottle", 0.04, 0.25, (-3.4, -2.95, 1.1), mat("bottle", (0.3, 0.5, 0.35), 0.1))
fpiv = bpy.data.objects.new("fridgeDoorPivot", None); sc.collection.objects.link(fpiv); fpiv.location = (-2.86, -3.53, 0)
fdr = box("fridgeDoor", (0.05, 0.76, 1.8), (0, 0.38, 0.9), FR); fdr.parent = fpiv
fpiv.rotation_euler = (0, 0, math.radians(-100))
FRIDGE_L = light("fridgeLight", "AREA", (-3.0, -3.15, 1.6), 0, (0.85, 0.92, 1.0), 0.5, (0, math.radians(-90), 0))
span("counter", -3.6, -2.95, -4.05, -3.6, 0, 0.9, WOOD)
span("counterTop", -3.6, -2.92, -4.05, -3.57, 0.9, 0.94, mat("stone", (0.5, 0.5, 0.52), 0.3))

# --- outside: shell, roof, garden, porch, street lamp, moon
span("shellW", -3.8, -3.7, -4.25, 2.4, 0, H + 0.1, OUTW)
span("shellN", -3.8, 5.8, 2.3, 2.4, 0, H + 0.1, OUTW)
span("shellS", -3.8, 5.8, -4.25, -4.15, 0, H + 0.1, OUTW)
span("shellE_a", 5.7, 5.8, -4.25, -3.63, 0, H + 0.1, OUTW)
span("shellE_b", 5.7, 5.8, -2.67, 2.4, 0, H + 0.1, OUTW)
span("shellE_top", 5.7, 5.8, -3.63, -2.67, 2.1, H + 0.1, OUTW)
me_ = bpy.data.meshes.new("roof")
x0, x1, y0, y1, z0, zr = -4.0, 6.0, -4.45, 2.6, H + 0.1, H + 1.9
me_.from_pydata([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, (y0 + y1) / 2, zr), (x1, (y0 + y1) / 2, zr)],
                [], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)])
ro = bpy.data.objects.new("roof", me_); sc.collection.objects.link(ro); ro.data.materials.append(ROOF)
outside_lit = []
for x in (-1.6, 2.6):                                   # two warm windows on the south face
    box("owFrame", (1.2, 0.1, 1.2), (x, -4.27, 1.5), TRIM)
    outside_lit.append(box("owGlow", (1.0, 0.04, 1.0), (x, -4.3, 1.5), WARM, bevel=0))
    box("owBarV", (0.05, 0.06, 1.0), (x, -4.33, 1.5), TRIM, bevel=0)
    box("owBarH", (1.0, 0.06, 0.05), (x, -4.33, 1.5), TRIM, bevel=0)
box("owGlowW", (0.04, 1.0, 1.0), (-3.84, 0.15, 1.6), WARM, bevel=0)
box("owFrameW", (0.1, 1.2, 1.2), (-3.81, 0.15, 1.6), TRIM)
span("ground", -40, 40, -40, 40, -0.08, -0.06, GRASS)
span("path", 5.8, 9.5, -3.7, -2.6, -0.07, -0.04, mat("pathstone", (0.4, 0.4, 0.42), 0.9))
span("porch", 5.8, 6.9, -4.0, -2.3, -0.06, 0.02, mat("pathstone", (0.4, 0.4, 0.42), 0.9))
PORCH = light("porchLamp", "POINT", (6.0, -3.15, 2.35), 25, (1.0, 0.8, 0.5), 0.1)
cyl("porchLampBox", 0.08, 0.2, (5.9, -3.15, 2.35), mat("shade", (0.85, 0.8, 0.65), 0.9, 0.6))
for i in range(14):                                     # a low fence
    box("fencePost", (0.08, 0.08, 0.9), (-6 + i * 1.2, -8.0, 0.45), WOOD)
span("fenceRail", -6, 10, -8.03, -7.97, 0.65, 0.73, WOOD)
for x, y in ((-8.0, -1.5), (9.0, 1.0)):
    cyl("trunk", 0.15, 2.4, (x, y, 1.2), WOOD)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1.3, location=(x, y, 3.0), subdivisions=2)
    bpy.context.object.data.materials.append(mat("tree", (0.1, 0.18, 0.1), 0.9))
cyl("streetPole", 0.06, 4.0, (-2.0, -10.0, 2.0), mat("pole", (0.15, 0.15, 0.16), 0.4))
STREET = light("streetLamp", "SPOT", (-2.0, -10.0, 3.9), 600, (1.0, 0.85, 0.6), 0.2)
STREET.data.spot_size = math.radians(80)
bpy.ops.mesh.primitive_uv_sphere_add(radius=2.0, location=(-30, 40, 22))
bpy.context.object.data.materials.append(mat("moon", (0.9, 0.92, 1.0), 0.5, 6.0))
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(55), 0, math.radians(200)))
MOON = bpy.context.object; MOON.data.energy = 0.25; MOON.data.color = (0.6, 0.7, 1.0)
w = bpy.data.worlds.new("night"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.025, 0.05, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

# ================================================================== the cast
# ---- looks after the user's reference pictures (12 Dec): boy — messy black hair, thick brows, orange hoodie
# over a peach tee, black cargo pants, white sneakers; Mom — a little older, dark-brown low bun, magenta sweater,
# blue cargo pants, white sneakers. Normal-ish head size (less "puppet").
PP.CAST["me"].update(age=0.42, weight=0.42, skin=(0.9, 0.7, 0.54), hair=("messy", (0.035, 0.03, 0.03)),
                     clothes={"elvs_crude_t-shirt_male": (0.98, 0.62, 0.48), "elvs_hooded_sweat_jacket1": (0.9, 0.45, 0.05),
                              "cortu_cargo_pants": (0.07, 0.065, 0.07), "culturalibre_sneakers": (0.96, 0.95, 0.93)})
PP.CAST["mom"].update(age=0.78, weight=0.52, skin=(0.9, 0.7, 0.56), hair=("bun", (0.2, 0.13, 0.09)),
                      clothes={"janexx_old_female_sweater": (0.86, 0.08, 0.36), "cortu_cargo_pants": (0.38, 0.5, 0.68),
                               "culturalibre_sneakers": (0.96, 0.95, 0.93)})
PP.HEAD = 1.12
# hair styles for these two: a high hairline so the brows show, fluffy volume on top (boy) / pulled back into a low bun (Mom)
PP.C.HAIR["fluffy"] = dict(cap=(0.55, 0.0, -0.45, 1.08), tufts=[
    (0.25, -0.58, 0.86, 0.28), (-0.3, -0.56, 0.88, 0.28), (0.0, -0.62, 0.84, 0.26), (0.6, -0.3, 0.72, 0.34),
    (-0.6, -0.3, 0.74, 0.34), (0.2, 0.15, 1.02, 0.45), (-0.3, 0.1, 1.0, 0.45), (0.62, 0.3, 0.55, 0.36),
    (-0.62, 0.35, 0.5, 0.36), (0.0, -0.3, 1.04, 0.42), (0.45, -0.45, 0.98, 0.26), (-0.15, -0.45, 1.06, 0.3)])
PP.C.HAIR["lowbun"] = dict(cap=(0.62, -0.1, -0.55, 1.05), tufts=[
    (0.0, 0.92, -0.22, 0.5), (0.0, 0.8, 0.08, 0.32), (0.8, -0.3, -0.12, 0.14), (-0.8, -0.3, -0.12, 0.14)])
PP.CAST["me"]["hair"] = ("fluffy", PP.CAST["me"]["hair"][1])
PP.CAST["mom"]["hair"] = ("lowbun", PP.CAST["mom"]["hair"][1])
me = PP.spawn("me")
mom = PP.spawn("mom")
hz = PP.spawn("mom", name="Hz")


# ---- «همزاد» faces: a little different from the library puppets (user, 12 Dec) — edits the rest-pose mesh only
def _part(ch, key):
    return [o for o in ch.objects if o.type == "MESH" and key in o.name.lower()]


def _shape(objs, s=(1, 1, 1), d=(0, 0, 0), about=None):
    for o in objs:
        vs = o.data.vertices
        if not len(vs):
            continue
        c = about if about is not None else sum((v.co for v in vs), Vector()) / len(vs)
        for v in vs:
            p = v.co - c
            v.co = c + Vector((p.x * s[0], p.y * s[1], p.z * s[2])) + Vector(d)


def retouch(ch, nose, eyes, brow_s, brow_d, mouth):
    _shape(_part(ch, " nose"), nose)
    for side in ("l", "r"):
        ball = _part(ch, f" eye {side}")
        if not ball:
            continue
        vs = ball[0].data.vertices
        ec = sum((v.co for v in vs), Vector()) / len(vs)
        _shape(ball + _part(ch, f" pupil {side}") + _part(ch, f" glint {side}") + _part(ch, f" lid {side}"),
               (eyes,) * 3, about=ec)
        _shape(_part(ch, f" brow {side}"), brow_s, brow_d)
    _shape(_part(ch, " mouth"), mouth)


# smaller, almond eyes; thick straight brows (boy) / thin arched worried brows (Mom); small nose and mouth
retouch(me, nose=(0.9, 1.1, 1.05), eyes=0.8, brow_s=(1.15, 1.2, 1.9), brow_d=(0, 0, -0.006), mouth=(0.85, 1, 1))
for _c in (mom, hz):          # the double must look exactly like Mom
    retouch(_c, nose=(0.8, 0.9, 0.9), eyes=0.8, brow_s=(1.0, 1.0, 0.5), brow_d=(0, 0, 0.002), mouth=(0.8, 1, 1))
for _c in (me, mom, hz):      # almond: flatter eyeballs, a smaller brown iris instead of a big black pupil
    for side in ("l", "r"):
        _shape(_part(_c, f" eye {side}") + _part(_c, f" lid {side}"), (1.0, 1.0, 0.72),
               about=sum((v.co for v in _part(_c, f" eye {side}")[0].data.vertices), Vector()) / len(_part(_c, f" eye {side}")[0].data.vertices))
        _shape(_part(_c, f" pupil {side}"), (0.78, 1.0, 0.7))
PEOPLE = {"me": me, "mom": mom, "hz": hz}
CL = {}


def clip(n):
    if n not in CL:
        CL[n] = mocap.load(os.path.join(MOC, n + ".fbx"))
    return CL[n]


for key, ch in PEOPLE.items():
    for s in SHOTS:
        name, t0, t1, cam, stage, extra = s
        a, b = fr(t0), fr(t1) - 1
        if b < a:
            continue
        if key in stage:
            c, pos, facing, src = stage[key][:4]
            spd = stage[key][4] if len(stage[key]) > 4 else 1.0
            mocap.apply(ch, clip(c), start=a, length=b - a + 1, offset=pos, facing=facing, src_from=src, loop=True,
                        speed=spd)
        else:
            mocap.apply(ch, clip("breathing_idle"), start=a, length=b - a + 1, offset=AWAY, facing=0, loop=True)
def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out


for ch in PEOPLE.values():                     # the rig jumps between places at the cuts (no sliding)
    for fc in fcurves(ch.rig):
        if fc.data_path in ("location", "rotation_euler"):
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"
PP.finish(me, smile=0.0)
PP.finish(mom, smile=0.1)
PP.finish(hz, smile=0.45)
IRIS = {"me": PP.toon_mat("iris me", (0.16, 0.08, 0.04), 0.15), "mom": PP.toon_mat("iris mom", (0.14, 0.08, 0.05), 0.15)}
for _k, _c in (("me", me), ("mom", mom), ("mom", hz)):
    for o in _part(_c, " pupil"):
        for slot in o.material_slots:
            if slot.material and not slot.material.name.startswith("Hull"):
                slot.material = IRIS[_k]
# the double: grey dead skin, black nails, a fixed stare
GREY = PP.toon_mat("Hz deadskin", (0.55, 0.58, 0.56), 0.2)
for o in hz.objects:
    if o.type == "MESH" and o == hz.body:
        for slot in o.material_slots:
            if slot.material and "skin" in slot.material.name.lower() or o == hz.body:
                if slot.material and not slot.material.name.startswith("Hull"):
                    slot.material = GREY
NAIL = mat("nail", (0.01, 0.01, 0.01), 0.2)
for side in ("l", "r"):
    for k in range(4):
        n = box("nail", (0.012, 0.05, 0.008), (0, 0, 0), NAIL, bevel=0)
        n.parent = hz.rig; n.parent_type = "BONE"; n.parent_bone = "hand_" + side
        n.location = ((k - 1.5) * 0.02 * (1 if side == "l" else -1), 0.0, 0.0)
        n.location = (n.location[0], 0.03, 0.0)
        n.scale = (1, 1, 1)
NAILS = [o for o in bpy.data.objects if o.name.startswith("nail")]


def in_hand(ch, side, liquid, name):
    g = cyl(name + "Glass", 0.035, 0.11, (0, 0, 0), GLASS)
    m = cyl(name + "Liquid", 0.032, 0.09, (0, 0, 0), liquid)
    for o, dy in ((g, -0.06), (m, -0.068)):
        o.parent = ch.rig; o.parent_type = "BONE"; o.parent_bone = "hand_" + side
        o.location = (0.0, dy, 0.03)
        o.rotation_euler = (math.radians(90), 0, 0)
    return [g, m]


red_hz = in_hand(hz, "r", RED, "hzRed")
milk_mom = in_hand(mom, "r", MILK, "momMilk")
WORLD_OBJS = {o.name for o in bpy.data.objects}


# ================================================================== per-frame camera
bpy.ops.object.camera_add()
CAM = bpy.context.object
sc.camera = CAM
CAM.data.lens = 16
CAM.data.clip_start = 0.22


def eyes(ch):
    pb = ch.rig.pose.bones["head"]
    m = ch.rig.matrix_world @ pb.matrix
    return m @ Vector((0, pb.length * 0.6, -0.1))


def aim(eye, tgt, t):
    d = tgt - eye
    yaw = math.atan2(-d.x, d.y)
    pitch = math.atan2(d.z, math.hypot(d.x, d.y))
    hand = 0.006 * math.sin(t * 2.1) + 0.004 * math.sin(t * 5.3)
    CAM.location = eye
    CAM.rotation_euler = (math.radians(90) + pitch + hand, 0.004 * math.sin(t * 1.7), yaw + 0.5 * hand)


def heads(hidden):
    for k, ch in PEOPLE.items():
        ch.rig.pose.bones["head"].scale = (0.001,) * 3 if k == hidden else (PP.HEAD,) * 3


def setup_frame(f):
    t = (f - 1) / FPS
    s = shot_at(t)
    name, t0, t1, cam, stage, extra = s
    if cam is None:
        return None
    # props and lights for this shot
    for o in red_hz:
        o.hide_render = not extra.get("redglass_hz")
    for o in milk_mom:
        o.hide_render = not extra.get("milk_mom")
    for o in stand_milk:
        o.hide_render = not extra.get("milk_stand")
    for o in stand_red:
        o.hide_render = not extra.get("red_stand")
    LAP.hide_render = not extra.get("lap")
    BEDLAMP.data.energy = 18 * extra.get("bedlamp", 0)
    HALL_LAMP.data.energy = 90 * extra.get("hall", 0)
    FRIDGE_L.data.energy = 40 * extra.get("fridge", 0)
    PORCH.data.energy = 25 if (extra.get("porch") or name == "outside") else 0
    fdoor.rotation_euler = (0, 0, math.radians(75) if extra.get("frontdoor") else 0)
    fd.hide_render = knob.hide_render = name == "peephole"
    for o in outside_lit:
        o.hide_render = name != "outside"
    heads(None)
    sc.frame_set(f)
    u = (t - t0) / max(1e-3, t1 - t0)
    if cam[0] == "out":
        a, look, b = Vector(cam[1]), Vector(cam[2]), Vector(cam[3])
        e = a.lerp(b, u * u * (3 - 2 * u))
        CAM.data.lens = 24
        aim(e, look, t)
    elif cam[0] == "peep":
        CAM.data.lens = 12
        aim(Vector((5.45, -3.15, 1.55)), eyes(hz) + Vector((0, 0, -0.15)), t)
    else:
        who, look = cam[1], cam[2]
        CAM.data.lens = 16
        e = eyes(PEOPLE[who])
        tgt = eyes(PEOPLE[look]) + Vector((0, 0, -0.25)) if isinstance(look, str) else Vector(look)
        fwd = tgt - e; fwd.z = 0
        if fwd.length > 1e-4:
            fwd.normalize()
        e = e + fwd * (0.22 if who in ("mom", "hz") else 0.06) + Vector((0, 0, 0.04))
        heads(who)
        for k, ch in PEOPLE.items():               # everyone else looks into the lens (into my eyes)
            if k != who and getattr(ch, "look_target", None) is not None:
                ch.look_target.location = e
        sc.frame_set(f)
        aim(e, tgt, t)
    return name


def render(f, path):
    if setup_frame(f) is None:
        return False
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return True


if "--still" in sys.argv:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    i = sys.argv.index("--still")
    want = sys.argv[i + 1].split(",") if len(sys.argv) > i + 1 and not sys.argv[i + 1].startswith("--") else None
    for s in SHOTS:
        if s[3] is None or (want and s[0] not in want):
            continue
        render(fr((s[1] + s[2]) / 2), os.path.join(HERE, "test", s[0] + ".png"))
elif "--frames" in sys.argv:
    a, b = [int(v) for v in sys.argv[sys.argv.index("--frames") + 1].split("-")]
    os.makedirs(os.path.join(HERE, "frames"), exist_ok=True)
    for f in range(a, b + 1):
        p = os.path.join(HERE, "frames", f"f_{f:04d}.png")
        if os.path.exists(p) and os.path.getsize(p) > 0:
            continue
        render(f, p)

if "--debug" in sys.argv:
    for s in SHOTS:
        if s[3] is None:
            continue
        f = fr((s[1] + s[2]) / 2)
        heads(None)
        sc.frame_set(f)
        print("DBG", s[0], f, {k: tuple(round(v, 2) for v in eyes(ch)) for k, ch in PEOPLE.items()})
