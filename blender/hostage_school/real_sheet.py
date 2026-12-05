"""Lineup of the realistic hostage-school cast: ../cast/bpy.sh real_sheet.py -> sheets/real_lineup.png"""
import bpy, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
import hs_real as HR  # noqa: E402
sc = bpy.context.scene
keys = ["daniel", "sara", "teacher", "leader", "a1", "a2", "s1", "s4"]
for i, k in enumerate(keys):
    ch = HR.spawn(k)
    ch.rig.location = ((i - (len(keys) - 1) / 2) * 0.75, 0, 0)
w = bpy.data.worlds.new("w"); sc.world = w
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.35, 0.36, 0.38, 1)
bpy.ops.mesh.primitive_plane_add(size=40)
bpy.ops.object.light_add(type="AREA", location=(2, -5, 4)); L = bpy.context.object
L.data.energy = 1500; L.data.size = 4; L.rotation_euler = (math.radians(55), 0, math.radians(20))
cd = bpy.data.cameras.new("c"); cd.lens = 40
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -9.5, 1.15); cam.rotation_euler = (math.radians(88), 0, 0)
sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1920, 820
sc.view_settings.view_transform = "AgX"
sc.render.filepath = os.path.join(HERE, "sheets", "real_lineup.png")
bpy.ops.render.render(write_still=True)
# face close-ups: daniel and the masked leader
for k, x in (("daniel", 0), ("leader", 3)):
    i = keys.index(k)
    xx = (i - (len(keys) - 1) / 2) * 0.75
    hz = 1.55 if k != "leader" else 1.75
    cam.location = (xx, -1.1, hz); cam.rotation_euler = (math.radians(90), 0, 0); cd.lens = 60
    sc.render.resolution_x, sc.render.resolution_y = 800, 800
    sc.render.filepath = os.path.join(HERE, "sheets", f"real_face_{k}.png")
    bpy.ops.render.render(write_still=True)
