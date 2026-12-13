"""Fast head check: build hero, render head front / 3-4 / side / back at low samples -> out/dbg_*.png"""
import bpy, sys, os, time
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "cast")):
    sys.path.insert(0, p)
bpy.ops.wm.read_factory_settings(use_empty=True)
import props as P, character
t0 = time.time()
sc = bpy.context.scene
ch = character.build("hero")
print("build", time.time() - t0)
for o in ch.hair:
    print("hair part", o.name, o.type, len(o.data.vertices) if o.type == "MESH" else "")
P.area_light((2.2, -3.2, 3.0), (0, 0, 1.3), 380, 2.5, (1.0, 0.96, 0.9), name="Key")
P.area_light((-3.0, -2.0, 1.8), (0, 0, 1.2), 130, 3.0, (0.8, 0.88, 1.0), name="Fill")
P.area_light((-1.5, 3.0, 3.0), (0, 0, 1.5), 350, 1.5, (0.9, 0.95, 1.0), name="Rim")
w = bpy.data.worlds.new("W"); sc.world = w; w.color = (0.05, 0.05, 0.06)
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = int(os.environ.get("SAMPLES", 16))
sc.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
bpy.context.view_layer.update()
head = (ch.rig.matrix_world @ ch.rig.pose.bones["head"].matrix).translation
c = head + Vector((0, 0, 0.11))
sc.render.resolution_x = sc.render.resolution_y = 500
for name, d in (("front", (0, -1, 0)), ("34", (0.7, -0.7, 0.05)), ("side", (1, 0, 0)), ("back", (-0.4, 0.9, 0.1)), ("face", (0.15, -1, 0.02))):
    d = Vector(d).normalized()
    cam.location = c + d * (0.45 if name == "face" else 1.05)
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 60
    sc.render.filepath = os.path.join(HERE, "out", "dbg_" + name + ".png")
    bpy.ops.render.render(write_still=True)
print("total", time.time() - t0)
if os.environ.get("SAVE"):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "dbg.blend"))
