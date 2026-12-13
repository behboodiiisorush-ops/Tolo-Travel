"""Stage 1 quality test: ONE character (the blue-sweater boy), studio renders -> out/stage1_*.png, hero.blend"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "cast")):
    sys.path.insert(0, p)
bpy.ops.wm.read_factory_settings(use_empty=True)
import props as P, character  # noqa
sc = bpy.context.scene
ch = character.build("hero")
P.box((0, 0, -0.05), (14, 12, 0.1), P.mat("Studio floor", (0.05, 0.05, 0.06), 0.9), "Studio floor")
P.box((0, 4, 3), (14, 0.1, 8), P.mat("Studio wall", (0.045, 0.045, 0.055), 0.9), "Studio wall")
P.area_light((2.2, -3.2, 3.0), (0, 0, 1.3), 380, 2.5, (1.0, 0.96, 0.9), name="Key")
P.area_light((-3.0, -2.0, 1.8), (0, 0, 1.2), 130, 3.0, (0.8, 0.88, 1.0), name="Fill")
P.area_light((-1.5, 3.0, 3.0), (0, 0, 1.5), 350, 1.5, (0.9, 0.95, 1.0), name="Rim")
w = bpy.data.worlds.new("Studio"); sc.world = w; w.color = (0.02, 0.02, 0.025)
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 48
try:
    sc.eevee.use_raytracing = True
except Exception:
    pass
sc.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
rig = ch.rig
bpy.context.view_layer.update()
head = (rig.matrix_world @ rig.pose.bones["head"].matrix).translation
top = head.z + 0.3
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)


def shot(name, eye, at, lens, res):
    cam.location = eye
    cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(HERE, "out", name + ".png")
    bpy.ops.render.render(write_still=True)


mid = top / 2
shot("stage1_front", (0, -4.3, mid), (0, 0, mid), 50, (700, 1100))
shot("stage1_34", (2.5, -3.5, mid), (0, 0, mid), 50, (700, 1100))
shot("stage1_face", (0.25, -1.25, head.z + 0.1), (0, 0, head.z + 0.1), 60, (800, 800))
shot("stage1_face34", (0.85, -0.95, head.z + 0.12), (0, 0, head.z + 0.1), 60, (800, 800))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "hero.blend"), compress=True)
