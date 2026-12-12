"""«همزاد» — sample stills: the same moment from two pairs of eyes.
blender -b -P still.py -> out/pov_me.png, out/pov_mom.png"""
import bpy, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import kit
from kit import mat, box, cyl, local_box
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
sc = kit.setup(16)

# ---------- bedroom at night ----------
WALL = mat("wall", (0.42, 0.42, 0.52), 0.8)
FLOOR = mat("floor", (0.55, 0.36, 0.2), 0.6)
WOOD = mat("wood", (0.45, 0.28, 0.15), 0.6)
SHEET = mat("sheet", (0.85, 0.88, 0.95), 0.8)
BLANKET = mat("blanket", (0.2, 0.45, 0.75), 0.8)
PILLOW = mat("pillow", (0.95, 0.95, 0.97), 0.8)
TRIM = mat("trim", (0.9, 0.88, 0.84), 0.4)
RUG = mat("rug", (0.75, 0.25, 0.3), 0.9)
box("floor", (14, 14, 0.2), (0, 0, -0.1), FLOOR, bevel=0)
for x in range(-7, 8, 2):                          # floor boards
    box("board", (0.05, 14, 0.02), (x, 0, 0.005), mat("gap", (0.3, 0.18, 0.1), 0.8), bevel=0)
box("wallBack", (14, 0.4, 10), (0, 7, 5), WALL, bevel=0)
box("wallLeft", (0.4, 14, 10), (-7, 0, 5), WALL, bevel=0)
box("wallRight", (0.4, 14, 10), (7, 0, 5), WALL, bevel=0)
# front wall with an open door at x = 2.5
box("wallFrontL", (7.2, 0.4, 10), (-3.4, -7, 5), WALL, bevel=0)
box("wallFrontR", (2.8, 0.4, 10), (5.6, -7, 5), WALL, bevel=0)
box("wallFrontTop", (3.0, 0.4, 3.4), (2.7, -7, 8.3), WALL, bevel=0)
box("doorFrameL", (0.3, 0.6, 6.6), (1.1, -7, 3.3), TRIM, bevel=0.04)
box("doorFrameR", (0.3, 0.6, 6.6), (4.3, -7, 3.3), TRIM, bevel=0.04)
box("doorFrameT", (3.5, 0.6, 0.3), (2.7, -7, 6.6), TRIM, bevel=0.04)
box("door", (0.2, 2.9, 6.3), (4.2, -8.5, 3.15), WOOD, bevel=0.05)        # swung open into the hall
# hallway: warm light
box("hallFloor", (8, 6, 0.2), (2.7, -10, -0.1), FLOOR, bevel=0)
box("hallWall", (8, 0.4, 10), (2.7, -12.5, 5), mat("hallwall", (0.85, 0.7, 0.45), 0.8), bevel=0)
bpy.ops.object.light_add(type="POINT", location=(2.7, -10, 6.5))
bpy.context.object.data.energy = 900
bpy.context.object.data.color = (1.0, 0.72, 0.4)
bpy.context.object.data.shadow_soft_size = 1.0
# window with the moon on the left wall
box("winFrame", (0.5, 3.6, 3.6), (-6.85, 0.5, 5.6), TRIM, bevel=0.05)
box("winGlass", (0.5, 3.0, 3.0), (-6.8, 0.5, 5.6), mat("night", (0.05, 0.08, 0.25), 0.1, 1.0), bevel=0)
box("winBarV", (0.55, 0.15, 3.0), (-6.78, 0.5, 5.6), TRIM, bevel=0)
box("winBarH", (0.55, 3.0, 0.15), (-6.78, 0.5, 5.6), TRIM, bevel=0)
box("curtainL", (0.3, 0.9, 4.4), (-6.5, -1.7, 5.4), mat("curtain", (0.55, 0.2, 0.45), 0.9), bevel=0.1)
box("curtainR", (0.3, 0.9, 4.4), (-6.5, 2.7, 5.4), mat("curtain", (0.55, 0.2, 0.45), 0.9), bevel=0.1)
bpy.ops.object.light_add(type="AREA", location=(-5.6, 0.5, 5.8), rotation=(0, math.radians(-90), 0))
L = bpy.context.object.data; L.energy = 900; L.size = 3; L.color = (0.45, 0.6, 1.0)
# bed with headboard against the back wall
box("bedFrame", (4.6, 7.4, 1.0), (-2.5, 3.1, 0.6), WOOD, bevel=0.08)
box("headboard", (4.8, 0.5, 3.4), (-2.5, 6.8, 1.7), WOOD, bevel=0.1)
box("mattress", (4.3, 7.0, 0.7), (-2.5, 3.1, 1.4), SHEET, bevel=0.15)
box("pillow", (2.6, 1.2, 0.6), (-2.5, 6.0, 2.0), PILLOW, bevel=0.25)
box("blanket", (4.5, 4.6, 0.5), (-2.5, 1.8, 1.95), BLANKET, bevel=0.2)
box("blanketFold", (4.55, 0.6, 0.6), (-2.5, 4.1, 2.05), SHEET, bevel=0.2)
# nightstand + lamp (off) + a few toys / books
box("stand", (1.6, 1.6, 2.0), (1.2, 6.0, 1.0), WOOD, bevel=0.06)
cyl("lampBase", 0.3, 0.2, (1.2, 6.0, 2.1), mat("lampmetal", (0.7, 0.6, 0.3), 0.3))
cyl("lampPole", 0.07, 1.0, (1.2, 6.0, 2.7), mat("lampmetal", (0.7, 0.6, 0.3), 0.3))
cyl("lampShade", 0.55, 0.6, (1.2, 6.0, 3.4), mat("shade", (0.95, 0.85, 0.6), 0.8))
for i, c in enumerate([(0.8, 0.2, 0.2), (0.2, 0.6, 0.3), (0.95, 0.75, 0.2)]):
    box("book", (0.25, 0.9, 1.1), (5.6 + i * 0.3, 6.4, 4.95), mat("book%d" % i, c, 0.7), bevel=0.02)
box("shelf", (2.4, 1.0, 0.2), (6.0, 6.4, 4.3), WOOD, bevel=0.03)
box("rug", (5, 3.6, 0.05), (1.5, -1.5, 0.03), RUG, bevel=0.02)
world = bpy.data.worlds.new("night"); sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.06, 0.12, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

# ---------- people ----------
# «من» sits up in bed (legs hidden under the blanket); Mom stands in the doorway with the milk
me = kit.person("me", (-2.5, 4.4, -0.55), facing=-20, faces=("worried",))
mom = kit.person("mom", (2.7, -6.2, 0), facing=160, faces=("mom_smile",))
mom["armR"].rotation_euler = (math.radians(-70), 0, 0)
MILK = mat("milk", (0.97, 0.97, 0.95), 0.3)
GLASS = mat("glassrim", (0.8, 0.9, 1.0), 0.05)

# ---------- shot A: my eyes (sitting in bed, holding the blanket) ----------
camA = kit.pov_camera((-2.5, 4.1, 4.05), (2.6, -6.2, 4.2), lens=24)
SLEEVE_ME = mat("top_me", (0.08, 0.12, 0.3), 0.75)
SKIN_ME = mat("skin_me", (0.80, 0.50, 0.32), 0.5)
for sx in (-1, 1):
    local_box(camA, "mySleeve", (0.28, 0.28, 0.8), (0.5 * sx, -0.95, -2.05), SLEEVE_ME,
              rot=(math.radians(55), 0, math.radians(-10 * sx)))
    local_box(camA, "myHand", (0.25, 0.2, 0.24), (0.42 * sx, -0.7, -2.45), SKIN_ME,
              rot=(math.radians(55), 0, math.radians(-10 * sx)))
local_box(camA, "myBlanketEdge", (2.4, 0.2, 0.4), (0, -0.82, -2.55), BLANKET, rot=(math.radians(55), 0, 0), bevel=0.1)
# Mom's glass in her raised hand (world space)
bpy.context.view_layer.update()
hand_obj = [c for c in mom["armR"].children if c.name.startswith("hand")][0]
hp = hand_obj.matrix_world.translation
mglass = cyl("momGlass", 0.24, 0.65, (hp.x, hp.y, hp.z + 0.55), GLASS)
cyl("momMilk", 0.22, 0.55, (hp.x, hp.y, hp.z + 0.52), MILK)

# ---------- shot B: Mom's eyes (standing by the bed, glass in her hand) ----------
camB = kit.pov_camera((0.9, -1.8, 5.6), (-2.5, 4.4, 3.6), lens=24)
SLEEVE_MOM = mat("top_mom", (0.93, 0.85, 0.68), 0.75)
SKIN_MOM = mat("skin_mom", (0.80, 0.50, 0.32), 0.5)
R = (math.radians(58), 0, math.radians(8))
local_box(camB, "momSleeve", (0.32, 0.32, 0.9), (0.55, -0.95, -2.0), SLEEVE_MOM, rot=R)
local_box(camB, "momCuff", (0.35, 0.35, 0.14), (0.5, -0.76, -2.35), SLEEVE_MOM, rot=R)
local_box(camB, "momHand", (0.26, 0.22, 0.25), (0.48, -0.66, -2.5), SKIN_MOM, rot=R)
g = cyl("myGlass", 0.13, 0.38, (0, 0, 0), GLASS); g.parent = camB; g.location = (0.48, -0.44, -2.55)
g.rotation_euler = (math.radians(75), 0, 0)
m2 = cyl("myMilk", 0.12, 0.33, (0, 0, 0), MILK); m2.parent = camB; m2.location = (0.48, -0.455, -2.55)
m2.rotation_euler = g.rotation_euler

# each shot: show its own hands, hide the other shot's hands and the body whose eyes we are inside
def tree(o):
    out = [o]
    for c in o.children:
        out += tree(c)
    return out
me_body = tree(me["root"])
mom_body = tree(mom["root"]) + [mglass, bpy.data.objects["momMilk"]]
shots = (("pov_me", camA, me_body + tree(camB)[1:]), ("pov_mom", camB, mom_body + tree(camA)[1:]))
base = {o.name: o.hide_render for o in bpy.data.objects}
for name, cam, hide in shots:
    for o in bpy.data.objects:
        o.hide_render = base[o.name]
    for o in hide:
        o.hide_render = True
    sc.camera = cam
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
