"""Blocky-world test (5 s, vertical): Arian lies to me in a block city and his ears grow.
    blender -b -P test_ears.py            -> out/frames/####.png
    blender -b -P test_ears.py -- still   -> out/still.png (one frame, quick look)"""
import bpy, math, os, sys, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
STILL = "still" in sys.argv
FPS, END = 30, 150
random.seed(4)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, END
try:
    sc.eevee.taa_render_samples = 16
    sc.eevee.use_shadows = True
    sc.eevee.use_raytracing = False
except Exception:
    pass
sc.view_settings.view_transform = "Standard"

# ---------- helpers ----------
MATS = {}


SAT = 1.55   # «پررنگ‌تر»: every colour more saturated (skin a little less)


def punch(rgb, k):
    import colorsys
    h, sat, v = colorsys.rgb_to_hsv(*rgb)
    return colorsys.hsv_to_rgb(h, min(1.0, sat * k), min(1.0, v * (1.0 + (k - 1) * 0.25)))


def mat(name, rgb, rough=0.45, emit=0.0):
    if name in MATS:
        return MATS[name]
    rgb = punch(rgb, 1.2 if name in ("skin", "earin") else SAT)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    MATS[name] = m
    return m


def box(name, size, loc, m, bevel=0.06, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments = bevel, 3
        bv.limit_method = "ANGLE"
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    if parent:
        bpy.context.view_layer.update()
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    sc.collection.objects.link(o)
    o.location = loc
    if parent:
        bpy.context.view_layer.update()
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def key(o, f, **kw):
    for k, v in kw.items():
        setattr(o, k, v)
        o.keyframe_insert(k, frame=f)


# ---------- colours ----------
SKIN = mat("skin", (0.80, 0.50, 0.32), 0.5)
POLO = mat("polo", (0.08, 0.22, 0.62), 0.6)           # Arian: slate-blue polo
JEANS = mat("jeans", (0.05, 0.09, 0.2), 0.7)
HAIR = mat("hair", (0.03, 0.025, 0.02), 0.5)
BLACK = mat("black", (0.01, 0.01, 0.01), 0.3)
WHITE = mat("white", (0.95, 0.95, 0.95), 0.3)
SHOE = mat("shoe", (0.9, 0.9, 0.88), 0.5)
CRUMB = mat("crumb", (0.45, 0.25, 0.10), 0.8)
MOUTH = mat("mouth", (0.35, 0.05, 0.06), 0.5)
SLEEVE = mat("sleeve", (0.18, 0.18, 0.2), 0.7)        # my own sleeve

# ---------- Arian (blocky) ----------
root = empty("arian", (0, 0, 0))
hips = empty("hips", (0, 0, 2.0), root)
torso = box("torso", (2.0, 1.0, 2.0), (0, 0, 3.0), POLO, parent=hips)
box("collar", (0.9, 1.02, 0.25), (0, -0.01, 3.88), mat("collar", (0.16, 0.25, 0.4), 0.6), parent=torso)
for sx, nm in ((-1, "L"), (1, "R")):
    leg = empty("leg" + nm, (0.5 * sx, 0, 2.0), hips)
    box("legm" + nm, (0.95, 0.98, 1.8), (0.5 * sx, 0, 1.1), JEANS, parent=leg)
    box("shoe" + nm, (0.98, 1.1, 0.3), (0.5 * sx, -0.05, 0.15), SHOE, parent=leg)
    arm = empty("arm" + nm, (1.5 * sx, 0, 3.8), torso)
    box("sleeve" + nm, (0.98, 1.0, 0.8), (1.5 * sx, 0, 3.55), POLO, parent=arm)
    box("armm" + nm, (0.92, 0.92, 1.4), (1.5 * sx, 0, 2.55), SKIN, parent=arm)

neck = empty("neck", (0, 0, 4.0), torso)
head = box("head", (1.3, 1.25, 1.25), (0, 0, 4.65), SKIN, bevel=0.22, parent=neck)
box("hairTop", (1.4, 1.35, 0.4), (0, 0.04, 5.3), HAIR, bevel=0.12, parent=head)
box("fringe", (1.3, 0.3, 0.32), (0.1, -0.6, 5.12), HAIR, bevel=0.1, parent=head, rot=(0, 0, math.radians(-4)))
box("hairBack", (1.4, 0.35, 0.9), (0, 0.55, 4.85), HAIR, bevel=0.12, parent=head)
# flat cartoon faces (2D decals drawn by faces.py), swapped by hiding/showing
FACES = {}
for fname in ("smirk", "talk", "shock"):
    fm = bpy.data.materials.new("face_" + fname)
    fm.use_nodes = True
    fb = fm.node_tree.nodes["Principled BSDF"]
    tx = fm.node_tree.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(HERE, "faces", fname + ".png"))
    fm.node_tree.links.new(tx.outputs["Color"], fb.inputs["Base Color"])
    fm.node_tree.links.new(tx.outputs["Alpha"], fb.inputs["Alpha"])
    fb.inputs["Roughness"].default_value = 0.6
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, -0.634, 4.66), rotation=(math.radians(90), 0, 0))
    fp = bpy.context.object
    fp.name = "face_" + fname
    fp.scale = (1.02, 1.02, 1)
    fp.data.materials.append(fm)
    bpy.context.view_layer.update()
    fp.parent = head
    fp.matrix_parent_inverse = head.matrix_world.inverted()
    FACES[fname] = fp
for i in range(6):   # crumbs of the cookie he "didn't eat"
    box("crumb", (0.07, 0.04, 0.06), (0.18 + random.uniform(-0.1, 0.2), -0.64, 4.33 + random.uniform(-0.12, 0.05)),
        CRUMB, bevel=0.01, parent=head)
for i in range(5):
    box("crumb2", (0.09, 0.03, 0.07), (random.uniform(-0.7, 0.7), -0.52, random.uniform(3.2, 3.8)), CRUMB,
        bevel=0.01, parent=torso)

ears = []
for sx, nm in ((-1, "L"), (1, "R")):
    piv = empty("earPivot" + nm, (0.66 * sx, 0.0, 4.75), head)
    piv.rotation_euler = (0, math.radians(25 * sx), 0)
    e = box("ear" + nm, (0.22, 0.42, 0.45), (0.66 * sx, 0.0, 4.75 + 0.21), SKIN, bevel=0.07, parent=piv)
    inner = box("earIn" + nm, (0.06, 0.26, 0.32), (0.66 * sx - 0.09 * sx, -0.1, 4.75 + 0.22),
                mat("earin", (0.85, 0.5, 0.45), 0.5), bevel=0.02, parent=piv)
    ears.append(piv)

root.location = (0, 0, 0)
root.rotation_euler = (0, 0, math.radians(6))

# ---------- block city ----------
GROUND = mat("road", (0.22, 0.22, 0.24), 0.8)
SIDE = mat("sidewalk", (0.85, 0.72, 0.55), 0.8)
box("road", (60, 14, 0.2), (0, 18, -0.1), GROUND, bevel=0)
box("walk", (60, 22, 0.25), (0, -4, -0.05), SIDE, bevel=0)
box("walkFar", (60, 10, 0.25), (0, 30, -0.05), SIDE, bevel=0)
for x in range(-28, 30, 6):
    box("stripe", (3, 0.4, 0.05), (x, 18, 0.02), WHITE, bevel=0)
# studs on the sidewalk tiles
for x in range(-10, 11, 2):
    for y in range(-4, 8, 2):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=0.12, location=(x + 1, y + 1, 0.12))
        bpy.context.object.data.materials.append(SIDE)
COLS = [(0.85, 0.3, 0.25), (0.95, 0.75, 0.25), (0.3, 0.6, 0.85), (0.4, 0.75, 0.4), (0.85, 0.5, 0.75),
        (0.95, 0.55, 0.2), (0.55, 0.45, 0.85)]
WIN = mat("win", (0.75, 0.88, 1.0), 0.15)
for i, x in enumerate(range(-30, 31, 8)):
    h = random.choice([12, 16, 20, 26, 32])
    c = mat("bld%d" % i, COLS[i % len(COLS)], 0.55)
    box("bld", (7, 7, h), (x, 40, h / 2), c, bevel=0.1)
    for wy in range(3, h - 1, 3):
        for wx in (-2, 0, 2):
            box("win", (1.2, 0.2, 1.4), (x + wx, 36.45, wy), WIN, bevel=0)
for x in (-9, 9):  # trees
    box("trunk", (0.8, 0.8, 3), (x, 6, 1.5), mat("trunk", (0.4, 0.25, 0.12), 0.8))
    box("leaves", (3.6, 3.6, 3.6), (x, 6, 4.6), mat("leaves", (0.3, 0.65, 0.25), 0.7), bevel=0.25)
box("lampPole", (0.35, 0.35, 8), (-5.5, 9, 4), mat("pole", (0.2, 0.2, 0.22), 0.4))
box("lampHead", (1.4, 0.8, 0.5), (-5.0, 9, 8.1), mat("pole", (0.2, 0.2, 0.22), 0.4))
# a parked block car
CAR = mat("car", (0.8, 0.15, 0.12), 0.3)
box("carBody", (6, 3, 1.6), (6, 15, 1.3), CAR, bevel=0.2)
box("carTop", (3.6, 2.8, 1.3), (5.6, 15, 2.65), CAR, bevel=0.2)
box("carWin", (3.65, 2.85, 0.8), (5.6, 15, 2.75), WIN, bevel=0.15)
for wx in (4.2, 7.8):
    for wy in (13.5, 16.5):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.7, depth=0.5, location=(wx, wy, 0.7), rotation=(math.pi / 2, 0, 0))
        bpy.context.object.data.materials.append(BLACK)

# ---------- light & sky ----------
w = bpy.data.worlds.new("sky")
sc.world = w
w.use_nodes = True
nt = w.node_tree
sky = nt.nodes.new("ShaderNodeTexGradient")
ramp = nt.nodes.new("ShaderNodeValToRGB")
coord = nt.nodes.new("ShaderNodeTexCoord")
mp = nt.nodes.new("ShaderNodeMapping")
mp.inputs["Rotation"].default_value = (0, math.radians(90), 0)
nt.links.new(coord.outputs["Generated"], mp.inputs["Vector"])
nt.links.new(mp.outputs["Vector"], sky.inputs["Vector"])
nt.links.new(sky.outputs["Fac"], ramp.inputs["Fac"])
ramp.color_ramp.elements[0].color = (0.55, 0.8, 1.0, 1)
ramp.color_ramp.elements[1].color = (0.12, 0.4, 1.0, 1)
nt.links.new(ramp.outputs["Color"], nt.nodes["Background"].inputs["Color"])
nt.nodes["Background"].inputs["Strength"].default_value = 1.0
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), math.radians(10), math.radians(-35)))
bpy.context.object.data.energy = 4.5
bpy.context.object.data.angle = math.radians(3)

# ---------- my eyes (camera) + my hand ----------
bpy.ops.object.camera_add(location=(0.6, -8.2, 4.7), rotation=(math.radians(88), 0, math.radians(3)))
cam = bpy.context.object
sc.camera = cam
cam.data.lens = 30
cam.data.dof.use_dof = True
cam.data.dof.focus_object = head
cam.data.dof.aperture_fstop = 4.0
hand = bpy.data.objects.new("myHand", None)
sc.collection.objects.link(hand)
hand.parent = cam                      # local to the camera: x right, y up, -z forward


def local_box(name, size, loc, m, rot):
    o = box(name, size, (0, 0, 0), m, bevel=0.05, rot=rot)
    o.parent = hand
    o.location = loc
    return o


R = (math.radians(70), math.radians(-12), math.radians(8))   # forearm reaching forward from bottom-right
local_box("mySleeve", (0.42, 0.42, 1.3), (0.62, -1.25, -1.55), SLEEVE, R)
local_box("myHand", (0.36, 0.36, 0.34), (0.5, -0.78, -2.05), SKIN, R)
# an empty cookie plate in my hand (the cookies he "didn't" eat)
bpy.ops.mesh.primitive_cylinder_add(radius=0.42, depth=0.05, location=(0, 0, 0))
plate = bpy.context.object
plate.data.materials.append(WHITE)
plate.parent = hand
plate.location = (0.42, -0.62, -2.15)
plate.rotation_euler = (math.radians(65), 0, 0)
for i in range(7):
    c = local_box("plateCrumb", (0.05, 0.05, 0.03), (0.42 + random.uniform(-0.25, 0.25), -0.6 + random.uniform(-0.03, 0.08),
                  -2.12 + random.uniform(-0.15, 0.1)), CRUMB, (math.radians(65), 0, random.uniform(0, 3)))

# ---------- animation ----------
def ease_keys(o):
    if o.animation_data and o.animation_data.action:
        for fc in getattr(o.animation_data.action, "fcurves", []):
            for k in fc.keyframe_points:
                k.interpolation = "BEZIER"

# camera: close on his face while he lies, hard cut wider on the BOING, slow push in
def cam_at(f, base, rx):
    key(cam, f, location=Vector((base[0] + 0.03 * math.sin(f * 0.21), base[1], base[2] + 0.03 * math.sin(f * 0.17))),
        rotation_euler=(math.radians(rx), 0, math.radians(2)))
for f in range(1, 76, 8):
    cam_at(f, (0.3, -4.7 - 0.004 * f, 4.95), 86.5)
cam_at(75, (0.3, -5.0, 4.95), 86.5)
cam_at(76, (0.4, -6.6, 5.9), 83.5)
for f in range(84, END + 1, 10):
    cam_at(f, (0.4, -6.6 + 0.01 * (f - 76), 5.9), 83.5)
# my hand: points at him, then drops when the ears go
key(hand, 1, location=(0, -0.4, 0), rotation_euler=(0, 0, 0))
key(hand, 14, location=(0, 0.0, 0), rotation_euler=(0, 0, 0))
key(hand, 60, location=(0, 0.05, 0), rotation_euler=(math.radians(3), 0, 0))
key(hand, 92, location=(0, 0.05, 0), rotation_euler=(0, 0, 0))
key(hand, 110, location=(0, -1.6, 0), rotation_euler=(math.radians(-10), 0, 0))
# idle breathing / bob
for f in range(1, END + 1, 15):
    key(hips, f, location=(0, 0, 2.0 + 0.04 * math.sin(f * 0.25)))
# arms: shrug "who, me?" while lying, then hands up to the ears
armL, armR = bpy.data.objects["armL"], bpy.data.objects["armR"]
for a, s in ((armL, -1), (armR, 1)):
    key(a, 1, rotation_euler=(0, 0, 0))
    key(a, 20, rotation_euler=(math.radians(-15), math.radians(-25 * s), 0))     # palms out, shrug
    key(a, 70, rotation_euler=(math.radians(-15), math.radians(-25 * s), 0))
    key(a, 95, rotation_euler=(0, math.radians(-8 * s), 0))
    key(a, 118, rotation_euler=(math.radians(-10), math.radians(-150 * s), 0))   # grabs his head
    key(a, END, rotation_euler=(math.radians(-10), math.radians(-145 * s), 0))
# head: innocent tilt while lying, then looks up at his ears
key(neck, 1, rotation_euler=(0, 0, 0))
key(neck, 22, rotation_euler=(0, math.radians(8), math.radians(-6)))
key(neck, 70, rotation_euler=(0, math.radians(8), math.radians(-6)))
key(neck, 100, rotation_euler=(math.radians(-14), 0, 0))
key(neck, 125, rotation_euler=(math.radians(-18), math.radians(-5), 0))
key(neck, END, rotation_euler=(math.radians(-6), 0, 0))
# face: sly smirk, talking while he lies (18..68), shock when the ears pop
def show_face(f, name):
    for n, o in FACES.items():
        o.hide_render = (n != name)
        o.hide_viewport = (n != name)
        o.keyframe_insert("hide_render", frame=f)
        o.keyframe_insert("hide_viewport", frame=f)
show_face(1, "smirk")
for f in range(18, 70, 4):
    show_face(f, "talk" if (f // 4) % 2 else "smirk")
show_face(70, "smirk")
show_face(80, "shock")
# ears: grow with an overshoot (BOING) at the end of the lie, then wobble
for i, p in enumerate(ears):
    s = -1 if i == 0 else 1
    key(p, 1, scale=(1, 1, 1))
    key(p, 76, scale=(1, 1, 1))
    key(p, 84, scale=(1.3, 1.1, 7.5))
    key(p, 90, scale=(1.2, 1.05, 5.6))
    key(p, 96, scale=(1.25, 1.08, 6.6))
    key(p, 103, scale=(1.22, 1.06, 6.1))
    key(p, END, scale=(1.22, 1.06, 6.2))
    for f in range(84, END + 1, 6):   # wobble
        p.rotation_euler = (math.radians(6 * math.sin(f * 0.6 + i)), math.radians(25 * s + 6 * s * math.sin(f * 0.5)), 0)
        p.keyframe_insert("rotation_euler", frame=f)

for o in bpy.data.objects:
    ease_keys(o)
for fc in getattr(cam.animation_data.action, "fcurves", []):
    for k in fc.keyframe_points:
        k.interpolation = "LINEAR"

os.makedirs(OUT, exist_ok=True)
if STILL:
    for f in (40, 110):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(OUT, "still_%d.png" % f)
        bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = os.path.join(OUT, "frames", "")
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(animation=True)
