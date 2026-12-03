"""Check the captured walk on the look-alike: side and front stills -> test/walk_*.png"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
import me3d, landmarks, mocap
sc = bpy.context.scene
sc.render.fps = 24
ch = me3d.spawn()
clip = landmarks.load(os.path.join(HERE, "raw", "pose.json"), 8.93, 10.93, loop=True)
mocap.apply(ch, clip, start=1, length=48, loop=True, in_place=True, facing=180.0)
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 8
sc.render.resolution_x, sc.render.resolution_y = 300, 500
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
bpy.ops.object.light_add(type="SUN"); bpy.context.object.data.energy = 3
bpy.context.object.rotation_euler = (math.radians(40), 0, math.radians(30))
bpy.ops.mesh.primitive_plane_add(size=6)
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 40
out = []
for view, eye in (("side", (4.5, 0, 1.0)), ("front", (0, -4.5, 1.0))):
    cam.location = eye
    cam.rotation_euler = (Vector((0, 0, 0.9)) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    for f in range(1, 48, 4):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"walk_{view}_{f:03d}.png")
        bpy.ops.render.render(write_still=True)
