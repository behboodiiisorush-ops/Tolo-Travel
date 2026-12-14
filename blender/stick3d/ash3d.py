# Ash 3D: smooth metaball stickman with a face (eyes, brows, lips/mouth), a fuller body, driven by Mixamo clips.
# usage: bpy.sh ash3d.py <clip> still <frame>...      -> out/<clip>_<f>.png
#        bpy.sh ash3d.py <clip> anim <first> <last>   -> out/anim_<clip>/f_####.png
import bpy, sys, os, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
clip, mode = sys.argv[1], sys.argv[2]
args = [int(a) for a in sys.argv[3:]]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, "..", "mocap", clip + ".fbx"))
arm = next(o for o in sc.objects if o.type == "ARMATURE")
for o in list(sc.objects):
    if o.type == "MESH": bpy.data.objects.remove(o)

def material(name, col, rough=0.35, coat=0.3, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    return m
BODY = material("body", (0.9, 0.16, 0.01, 1))
WHITE = material("eye", (0.95, 0.95, 0.95, 1), 0.15, 0.6)
BLACK = material("pupil", (0.01, 0.01, 0.012, 1), 0.1, 0.8)
MOUTH = material("mouth", (0.12, 0.01, 0.01, 1), 0.5, 0)
LIP = material("lip", (0.55, 0.05, 0.02, 1), 0.3, 0.4)

def bone(n):
    for pb in arm.pose.bones:
        if pb.name.split(":")[-1] == n: return pb
def wpos(n): return arm.matrix_world @ bone(n).head

R = 0.07
mb = bpy.data.metaballs.new("ash"); mb.resolution = 0.012; mb.render_resolution = 0.008; mb.threshold = 0.5
MB = bpy.data.objects.new("ash", mb); sc.collection.objects.link(MB); mb.materials.append(BODY)
PARTS = []
def capsule(a_, b_, r0, r1=None):
    # tapered limbs: two capsules, thick half then thin half
    e = mb.elements.new(); e.type = "CAPSULE"; e.stiffness = 2.0
    PARTS.append((e, a_, b_, -1, 0.5 * (r0 + (r1 or r0))))
T = 1.0
for a_, b_, r0, r1 in [
        ("LeftArm", "LeftForeArm", 1.25, 1.05), ("LeftForeArm", "LeftHand", 1.05, 0.85),
        ("RightArm", "RightForeArm", 1.25, 1.05), ("RightForeArm", "RightHand", 1.05, 0.85),
        ("LeftUpLeg", "LeftLeg", 1.45, 1.15), ("LeftLeg", "LeftFoot", 1.15, 0.9),
        ("RightUpLeg", "RightLeg", 1.45, 1.15), ("RightLeg", "RightFoot", 1.15, 0.9),
        ("LeftFoot", "LeftToeBase", 0.95, 0.85), ("RightFoot", "RightToeBase", 0.95, 0.85),
        ("Hips", "Spine1", 1.5, 1.7), ("Spine1", "Spine2", 1.8, 2.0), ("Spine2", "Neck", 1.9, 1.2),
        ("LeftShoulder", "LeftArm", 1.35, 1.35), ("RightShoulder", "RightArm", 1.35, 1.35),
        ("Hips", "LeftUpLeg", 1.4, 1.45), ("Hips", "RightUpLeg", 1.4, 1.45), ("Neck", "Head", 1.7, 1.5)]:
    capsule(a_, b_, R * r0, R * r1)
for n in ("LeftHand", "RightHand"):              # round fists
    e = mb.elements.new(); e.type = "BALL"; e.radius = R * 1.35; e.stiffness = 2.0
    PARTS.append((e, n, None, 0, 0))

def sphere(r, mat, name):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=48, ring_count=24)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return o
HEAD = sphere(0.16, BODY, "head")
# face, built in head space: +Z forward (face), +Y up
face = []
def on_head(o, loc, scale=(1, 1, 1)):
    o.parent = HEAD; o.location = loc; o.scale = scale; face.append(o); return o
for sx in (-1, 1):
    on_head(sphere(0.045, WHITE, "eye"), (sx * 0.058, 0.035, 0.135), (1, 1.25, 0.55))
    on_head(sphere(0.022, BLACK, "pupil"), (sx * 0.056, 0.03, 0.16), (1, 1.2, 0.5))
    on_head(sphere(0.006, WHITE, "glint"), (sx * 0.05, 0.042, 0.171))
    br = on_head(sphere(0.035, BLACK, "brow"), (sx * 0.06, 0.098, 0.135), (1.4, 0.22, 0.4))
    br.rotation_euler = (0, 0, sx * -0.18)
MOUTH_O = on_head(sphere(0.045, MOUTH, "mouth"), (0, -0.062, 0.135), (1.2, 0.5, 0.45))
bpy.ops.mesh.primitive_torus_add(major_radius=0.05, minor_radius=0.012, major_segments=48, minor_segments=12)
LIPS = bpy.context.object; bpy.ops.object.shade_smooth(); LIPS.data.materials.append(LIP)
LIPS.rotation_euler = (math.pi / 2, 0, 0); on_head(LIPS, (0, -0.06, 0.142), (1.15, 0.45, 1))
LIPS.rotation_euler = (math.radians(90), 0, 0)

def place(f, dz):
    off = Vector((0, 0, dz))
    for e, a_, b_, k, r in PARTS:
        e.radius = r
        if b_ is None:
            p = wpos(a_) + off; d = (p - (wpos(a_.replace("Hand", "ForeArm")) + off)).normalized()
            e.co = p + d * 0.05; continue
        p0, p1 = wpos(a_) + off, wpos(b_) + off
        if b_ == "Head": p1 = p1 + (arm.matrix_world @ bone("HeadTop_End").head - wpos("Head")) * 0.3
        m = p0.lerp(p1, 0.5)
        q0, q1 = (p0, p1) if k < 0 else ((p0, m) if k == 0 else (m, p1))
        d = q1 - q0
        e.co = (q0 + q1) / 2; e.size_x = max(d.length / 2, 1e-3); e.rotation = d.to_track_quat("X", "Z")
    pb = bone("Head")
    hd = wpos("Head") + off; top = arm.matrix_world @ bone("HeadTop_End").head + off
    up = (top - hd).normalized()
    side = (wpos("RightArm") - wpos("LeftArm")).normalized()
    fwd = up.cross(side).normalized()
    xa = up.cross(fwd).normalized()
    hm = Matrix((xa, up, fwd)).transposed()
    HEAD.matrix_world = Matrix.Translation(hd + (top - hd) * 0.5) @ hm.to_4x4()
    # talk / breathe: mouth opens a little in a rhythm, eyes blink every ~3 s
    o = 0.35 + 0.5 * max(0.0, math.sin(f * 0.55)) * (1 if mode == "anim" else 0.4)
    MOUTH_O.scale = (1.15, 0.25 + 0.6 * o, 0.45); LIPS.scale = (1.1, 0.3 + 0.75 * o, 1)
    blink = 0.12 if (f % 72) in (0, 1, 2) else 1.0
    for ob in face:
        if ob.name.startswith(("eye", "pupil", "glint")):
            ob.scale.y = (1.25 if ob.name.startswith("eye") else 1.2 if ob.name.startswith("pupil") else 1) * blink

# stage
bpy.ops.mesh.primitive_plane_add(size=60); fl = bpy.context.object
fl.data.materials.append(material("floor", (0.9, 0.9, 0.93, 1), 0.6, 0))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.82, 0.85, 0.92, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
for loc, rot, en, sz in [((2.5, -3, 4.5), (45, 0, 35), 900, 3), ((-3, 2, 3), (-50, 0, -120), 300, 4), ((0, 3, 2.5), (-70, 0, 180), 250, 2)]:
    bpy.ops.object.light_add(type="AREA", location=loc); L = bpy.context.object
    L.data.energy, L.data.size = en, sz; L.rotation_euler = [math.radians(a) for a in rot]
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 40
tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt)
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = (720, 1280) if mode == "still" else (540, 960)
sc.cycles.samples = 48 if mode == "still" else 20

frames = args if mode == "still" else range(args[0], args[1] + 1)
outdir = os.path.join(HERE, "out") if mode == "still" else os.path.join(HERE, "out", f"anim_{clip}")
os.makedirs(outdir, exist_ok=True)
sc.frame_set(frames[0]); ground = None
for f in frames:
    sc.frame_set(f)
    low = min(wpos(n).z for n in ("LeftToeBase", "RightToeBase", "LeftFoot", "RightFoot")) - R
    if mode == "anim":                 # one floor height for the whole clip (jumps leave the floor)
        if ground is None:
            ground = min(min(wpos(n).z for n in ("LeftToeBase", "RightToeBase")) for _ in [0]) - R
        low = ground
    place(f, -low)
    hips = wpos("Hips")
    hz = 0.82
    tgt.location = (hips.x, hips.y, hz + 0.1)
    cam.location = (hips.x + 0.45, hips.y - 3.0, hz + 0.45)
    out = os.path.join(outdir, f"{clip}_{f:03d}.png" if mode == "still" else f"f_{f:04d}.png")
    if os.path.exists(out) and mode == "anim": continue
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("wrote", out)
