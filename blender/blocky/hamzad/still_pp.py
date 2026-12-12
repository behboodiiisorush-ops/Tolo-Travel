"""«همزاد» in the «مدرسه‌ی گروگان‌ها» look (puppets: MakeHuman + cartoon head, toon + outlines, Cycles).
Two sample stills of the same moment: from my eyes (frame 10) and from Mom's eyes (frame 60).
    ../../cast/bpy.sh still_pp.py   -> out/pp_me.png, out/pp_mom.png  (graded in sample_pp.py)"""
import bpy, os, sys, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in ("puppets", "cast", "studio"):
    sys.path.insert(0, os.path.join(B, p))
import puppets as PP   # noqa: E402
import mocap           # noqa: E402
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
MOC = os.path.join(B, "mocap")
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc.render.engine = os.environ.get("ENGINE", "CYCLES")
sc.cycles.samples = 24
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.view_settings.view_transform = "Standard"
sc.frame_start, sc.frame_end = 1, 80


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


def cyl(name, r, d, loc, m):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, vertices=32)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    return o


# ---------- bedroom (metres) ----------
WALL = mat("wall", (0.55, 0.52, 0.48), 0.9)
FLOOR = mat("floor", (0.35, 0.22, 0.13), 0.5)
WOOD = mat("wood", (0.3, 0.18, 0.1), 0.5)
SHEET = mat("sheet", (0.8, 0.8, 0.82), 0.9)
BLANKET = mat("blanket", (0.25, 0.3, 0.45), 0.9)
TRIM = mat("trim", (0.85, 0.83, 0.8), 0.5)
box("floor", (4.4, 4.4, 0.05), (0, 0, -0.025), FLOOR, bevel=0)
box("wallBack", (4.4, 0.1, 2.7), (0, 2.15, 1.35), WALL, bevel=0)
box("wallLeft", (0.1, 4.4, 2.7), (-2.15, 0, 1.35), WALL, bevel=0)
box("wallRight", (0.1, 4.4, 2.7), (2.15, 0, 1.35), WALL, bevel=0)
box("ceiling", (4.4, 4.4, 0.05), (0, 0, 2.72), WALL, bevel=0)
box("wallFrontL", (2.08, 0.1, 2.7), (-1.16, -2.15, 1.35), WALL, bevel=0)
box("wallFrontR", (1.34, 0.1, 2.7), (1.53, -2.15, 1.35), WALL, bevel=0)
box("wallFrontTop", (1.0, 0.1, 0.65), (0.37, -2.15, 2.375), WALL, bevel=0)
for x in (-0.12, 0.86):
    box("doorFrame", (0.07, 0.16, 2.06), (x, -2.15, 1.03), TRIM)
box("doorFrameT", (1.05, 0.16, 0.07), (0.37, -2.15, 2.05), TRIM)
box("door", (0.05, 0.88, 2.0), (0.84, -2.62, 1.0), WOOD)
box("hallFloor", (2.4, 2.0, 0.05), (0.37, -3.2, -0.025), FLOOR, bevel=0)
box("hallWall", (2.4, 0.1, 2.7), (0.37, -4.0, 1.35), mat("hallwall", (0.75, 0.62, 0.42), 0.9), bevel=0)
bpy.ops.object.light_add(type="POINT", location=(0.37, -3.2, 2.2))
bpy.context.object.data.energy = 220; bpy.context.object.data.color = (1.0, 0.75, 0.45)
# window + moon
box("winFrame", (0.08, 1.1, 1.1), (-2.1, 0.15, 1.6), TRIM)
box("winGlass", (0.08, 0.95, 0.95), (-2.09, 0.15, 1.6), mat("night", (0.1, 0.13, 0.3), 0.1, 1.5), bevel=0)
box("winBarV", (0.09, 0.04, 0.95), (-2.08, 0.15, 1.6), TRIM, bevel=0)
box("winBarH", (0.09, 0.95, 0.04), (-2.08, 0.15, 1.6), TRIM, bevel=0)
for y in (-0.55, 0.85):
    box("curtain", (0.06, 0.3, 1.4), (-2.04, y, 1.55), mat("curtain", (0.4, 0.15, 0.2), 0.95))
bpy.ops.object.light_add(type="AREA", location=(-1.8, 0.15, 1.7), rotation=(0, math.radians(-90), 0))
L = bpy.context.object.data; L.energy = 60; L.size = 1.0; L.color = (0.55, 0.65, 1.0)
# bed (foot end towards the door), nightstand, lamp
box("bedFrame", (1.05, 2.05, 0.3), (-0.75, 1.05, 0.2), WOOD)
box("headboard", (1.1, 0.08, 1.0), (-0.75, 2.07, 0.5), WOOD)
box("mattress", (1.0, 2.0, 0.2), (-0.75, 1.05, 0.45), SHEET, bevel=0.04)
box("pillow", (0.7, 0.35, 0.14), (-0.75, 1.8, 0.6), SHEET, bevel=0.05)
box("blanket", (1.04, 1.3, 0.08), (-0.75, 0.7, 0.58), BLANKET, bevel=0.03)
box("stand", (0.45, 0.4, 0.55), (0.1, 1.85, 0.275), WOOD)
cyl("lampBase", 0.08, 0.05, (0.1, 1.85, 0.58), mat("brass", (0.6, 0.5, 0.25), 0.3))
cyl("lampPole", 0.015, 0.3, (0.1, 1.85, 0.75), mat("brass", (0.6, 0.5, 0.25), 0.3))
cyl("lampShade", 0.14, 0.16, (0.1, 1.85, 0.95), mat("shade", (0.85, 0.8, 0.65), 0.9))
box("rug", (1.6, 1.1, 0.01), (0.1, -0.6, 0.005), mat("rug", (0.45, 0.2, 0.2), 0.95), bevel=0)
w = bpy.data.worlds.new("night"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.025, 0.05, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

# ---------- people ----------
me = PP.spawn("me")
mom = PP.spawn("mom")
CL = {}
def clip(n):
    if n not in CL:
        CL[n] = mocap.load(os.path.join(MOC, n + ".fbx"))
    return CL[n]
SIT_Z = float(os.environ.get("SIT_Z", "0.05"))
# I sit on the foot end of the bed, facing the door (-Y)
mocap.apply(me, clip("sitting_idle"), start=1, length=80, offset=(-0.75, 0.2, SIT_Z), facing=180, loop=True)
# shot A (frame 10): Mom in the doorway; shot B (frame 60): Mom by the bed, hands forward with the milk
mocap.apply(mom, clip("breathing_idle"), start=1, length=40, offset=(0.37, -2.0, 0), facing=0, loop=True)
mocap.apply(mom, clip("hands_forward_gesture"), start=41, length=40, offset=(-0.6, -0.95, 0), facing=-8, src_from=0.6)
PP.finish(me, smile=0.0, look=(0.37, -2.0, 1.55))
PP.finish(mom, smile=0.35, look=(-0.75, 0.2, 1.0))
# the glass of milk in Mom's right hand
GL = mat("glass", (0.85, 0.9, 0.95), 0.05)
MILK = mat("milk", (0.95, 0.95, 0.92), 0.4)
g = cyl("glass", 0.035, 0.11, (0, 0, 0), GL)
mk = cyl("milk", 0.032, 0.09, (0, 0, -0.008), MILK)
for o in (g, mk):
    o.parent = mom.rig
    o.parent_type = "BONE"
    o.parent_bone = "hand_r"
    o.location = (0.0, -0.06 if o is g else -0.068, 0.03)
    o.rotation_euler = (math.radians(90), 0, 0)


def eyes(ch):
    """world position of the eyes and the 'forward' of the head"""
    pb = ch.rig.pose.bones["head"]
    m = ch.rig.matrix_world @ pb.matrix
    return m @ Vector((0, pb.length * 0.6, -0.1)), m


def tree_of(ch):
    return [o for o in ch.objects if o.type == "MESH"]


def head_hide(ch, on):
    ch.rig.pose.bones["head"].scale = (0.001, 0.001, 0.001) if on else (PP.HEAD,) * 3


bpy.ops.object.camera_add()
cam = bpy.context.object
sc.camera = cam
cam.data.lens = 16
cam.data.clip_start = 0.22
def aim(cam, eye, tgt):
    d = tgt - eye
    yaw = math.atan2(-d.x, d.y)
    pitch = math.atan2(d.z, math.hypot(d.x, d.y))
    cam.location = eye
    cam.rotation_euler = (math.radians(90) + pitch, 0, yaw)


for f, who, other, name, drop in ((10, me, mom, "pp_me", 0.55), (60, mom, me, "pp_mom", 0.25)):
    head_hide(who, False); head_hide(other, False)
    sc.frame_set(f)
    eye, _ = eyes(who)
    tgt, _ = eyes(other)
    fwd = (tgt - eye); fwd.z = 0; fwd.normalize()
    eye = eye + fwd * (0.22 if who is mom else 0.06) + Vector((0, 0, 0.04))
    head_hide(who, True)
    sc.frame_set(f)
    aim(cam, eye, tgt + Vector((0, 0, -drop)))
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
