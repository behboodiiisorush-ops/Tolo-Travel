import os, sys, math
import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), sys.argv[sys.argv.index("--blend") + 1]))
sc = bpy.context.scene
rigs = [o for o in bpy.data.objects if o.type == "ARMATURE"]
for i, r in enumerate(rigs):
    r.location = (i * 0.9 - (len(rigs) - 1) * 0.45, 0, 0)
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 16; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
w = bpy.data.worlds.new("w"); sc.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.5, 0.52, 1)
bpy.ops.object.light_add(type="AREA", location=(1.5, -4, 3)); L = bpy.context.object; L.data.energy = 800; L.data.size = 3
L.rotation_euler = (Vector((0, 0, 1)) - L.location).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.cameras.new("c"); cam.lens = 40; co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0, -4.8 - 0.3 * len(rigs), 1.1); co.rotation_euler = (math.radians(88), 0, 0)
sc.render.filepath = sys.argv[sys.argv.index("--out") + 1]
bpy.ops.render.render(write_still=True)
