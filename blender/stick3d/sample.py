# 3D stickman sample: smooth capsule limbs + round head driven by a Mixamo clip.
# usage: bpy.sh sample.py <clip> <frame> [frame...]
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
clip, frames = sys.argv[1], [int(f) for f in sys.argv[2:]]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, "..", "mocap", clip + ".fbx"))
arm = next(o for o in sc.objects if o.type == "ARMATURE")
for o in list(sc.objects):
    if o.type == "MESH": bpy.data.objects.remove(o)
act = arm.animation_data.action
sc.frame_start, sc.frame_end = map(int, act.frame_range)
S = arm.scale.x  # fbx cm->m

COL = (0.9, 0.16, 0.01, 1)   # warm orange body
mat = bpy.data.materials.new("stick"); mat.use_nodes = True
b = mat.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = COL; b.inputs["Roughness"].default_value = 0.35
b.inputs["Coat Weight"].default_value = 0.3

def bone(n):
    for pb in arm.pose.bones:
        if pb.name.split(":")[-1] == n: return pb
def wpos(n, tail=False):
    pb = bone(n); return arm.matrix_world @ (pb.tail if tail else pb.head)
R = 0.085
mb = bpy.data.metaballs.new("stick"); mb.resolution = 0.012; mb.render_resolution = 0.008; mb.threshold = 0.5
MB = bpy.data.objects.new("stick", mb); sc.collection.objects.link(MB); mb.materials.append(mat)
PARTS = []
def capsule(a_, b_, r=R):
    e = mb.elements.new(); e.type = "CAPSULE"; e.radius = r; e.stiffness = 2.0
    PARTS.append((e, a_, b_, r))
for a_, b_ in [("LeftArm", "LeftForeArm"), ("LeftForeArm", "LeftHand"), ("RightArm", "RightForeArm"), ("RightForeArm", "RightHand"),
               ("LeftUpLeg", "LeftLeg"), ("LeftLeg", "LeftFoot"), ("RightUpLeg", "RightLeg"), ("RightLeg", "RightFoot"),
               ("LeftFoot", "LeftToeBase"), ("RightFoot", "RightToeBase"),
               ("Hips", "Spine2"), ("Spine2", "Neck"), ("LeftArm", "RightArm"), ("Neck", "Head"),
               ("Hips", "LeftUpLeg"), ("Hips", "RightUpLeg"), ("LeftShoulder", "LeftArm"), ("RightShoulder", "RightArm")]:
    capsule(a_, b_, R * (1.2 if a_ in ("Hips", "Spine2") else 0.85 if a_ == "LeftArm" and b_ == "RightArm" else 1.0))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, segments=64, ring_count=32); HEAD = bpy.context.object
bpy.ops.object.shade_smooth(); HEAD.data.materials.append(mat)
def place(dz=0.0):
    off = Vector((0, 0, dz))
    for e, a_, b_, r in PARTS:
        p0, p1 = wpos(a_) + off, wpos(b_) + off
        if b_ in ("LeftHand", "RightHand"): p1 = p1 + (p1 - p0).normalized() * 0.05
        if b_ == "Head": p1 = p1 + (wpos("HeadTop_End") - wpos("Head")) * 0.3
        d = p1 - p0
        e.co = (p0 + p1) / 2; e.size_x = max(d.length / 2, 1e-3)
        e.rotation = d.to_track_quat("X", "Z")
    hd = wpos("Head") + off; top = wpos("HeadTop_End") + off
    HEAD.location = hd + (top - hd) * 0.5

# stage: white cyclorama floor, soft light
bpy.ops.mesh.primitive_plane_add(size=40); fl = bpy.context.object
fm = bpy.data.materials.new("floor"); fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.92, 0.92, 0.94, 1)
fl.data.materials.append(fm)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.85, 0.87, 0.92, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
bpy.ops.object.light_add(type="AREA", location=(2.5, -3, 4.5)); k = bpy.context.object
k.data.energy, k.data.size = 900, 3; k.rotation_euler = (math.radians(45), 0, math.radians(35))
bpy.ops.object.light_add(type="AREA", location=(-3, 2, 3)); f2 = bpy.context.object
f2.data.energy, f2.data.size = 250, 4; f2.rotation_euler = (math.radians(-50), 0, math.radians(-120))

bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 40
tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt)
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"

sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.device = "CPU"
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
for f in frames:
    sc.frame_set(f)
    low = min(wpos(n).z for n in ("LeftToeBase", "RightToeBase", "LeftFoot", "RightFoot")) - R
    place(-low)
    hips = wpos("Hips")
    hz = (wpos("HeadTop_End").z - low) / 2
    tgt.location = (hips.x, hips.y, hz)
    cam.location = (hips.x + 1.2, hips.y - 3.2, hz + 0.35)
    print("height", wpos("HeadTop_End").z - low)
    sc.render.filepath = os.path.join(HERE, "out", f"{clip}_{f:03d}.png")
    bpy.ops.render.render(write_still=True)
    print("wrote", sc.render.filepath)
