"""Line-up of the user's character sheet in the soft stylized look -> test/cast.png"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "cast"), os.path.join(HERE, "..", "studio")):
    sys.path.insert(0, p)
bpy.ops.wm.read_factory_settings(use_empty=True)
import props as P, toon_look as T, stylized_look as S, people  # noqa
sc = bpy.context.scene
keys = ["hero", "glasses", "red", "teacher"]
for i, k in enumerate(keys):
    ch = people.spawn(k)
    ch.animate(1, 0.0, ((i - 1.5) * 0.8, 0, 0), 180.0)
    ch.flush()
P.box((0, 0, -0.05), (10, 8, 0.1), P.mat("floor", (0.1, 0.1, 0.12), 0.6), "floor")
P.box((0, 2.5, 2.5), (10, 0.1, 5), P.mat("wall", (0.1, 0.1, 0.12), 0.8), "wall")
P.area_light((1.5, -3, 3), (0, 0, 1), 600, 3.0, name="Key")
P.area_light((-3, -2, 2), (0, 0, 1), 250, 3.0, name="Fill")
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -4.6, 1.0); cam.rotation_euler = (Vector((0, 0, 0.92)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 40
w = bpy.data.worlds.new("W"); sc.world = w; w.color = (0.08, 0.08, 0.1)
sc.frame_set(1)
S.stylize(sc, samples=16)
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.filepath = os.path.join(HERE, "test", "cast.png")
bpy.ops.render.render(write_still=True)
