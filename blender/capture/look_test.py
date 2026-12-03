"""Portrait + full-body test stills of the look-alike -> test/look_*.png"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
import me3d
ch = me3d.spawn()
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 32
sc.render.resolution_x, sc.render.resolution_y = 450, 600
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.58, 0.62, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
bpy.ops.object.light_add(type="AREA", location=(1.2, -2.0, 2.2)); k = bpy.context.object
k.data.energy = 400; k.data.size = 1.5; k.rotation_euler = (math.radians(55), 0, math.radians(30))
bpy.ops.object.light_add(type="AREA", location=(-1.5, -1.5, 1.8)); f = bpy.context.object
f.data.energy = 150; f.data.size = 2; f.rotation_euler = (math.radians(60), 0, math.radians(-40))
rig = ch.rig
head = rig.matrix_world @ rig.data.bones["head"].head_local
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam


def shot(name, eye, at, lens):
    cam.location = eye
    cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    sc.render.filepath = os.path.join(HERE, "test", name + ".png")
    bpy.ops.render.render(write_still=True)


shot("look_face", head + Vector((0.0, -0.75, 0.08)), head + Vector((0, 0, 0.08)), 60)
#shot("look_face34", head + Vector((0.45, -0.6, 0.1)), head + Vector((0, 0, 0.08)), 60)
#shot("look_full", Vector((0.0, -4.0, 1.0)), Vector((0, 0, 0.9)), 40)
shot("look_side", head + Vector((0.75, -0.2, 0.08)), head + Vector((0, 0, 0.08)), 60)
