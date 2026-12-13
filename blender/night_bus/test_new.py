"""Look test of the new full-film people: ../cast/bpy.sh test_new.py mahsa,driver,officer -> test/new_<key>.png"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import props as P   # noqa
import people       # noqa
keys = sys.argv[-1].split(",")
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 600, 600
w = bpy.data.worlds.new("w"); sc.world = w; w.color = (0.3, 0.3, 0.35)
P.area_light((0.8, -2.0, 2.0), (0, 0, 1.5), 300, 2.0, (1, 0.95, 0.9), name="key")
P.area_light((-1.5, -1.0, 1.6), (0, 0, 1.5), 120, 2.0, (0.8, 0.85, 1), name="fill")
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 60
os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
for i, k in enumerate(keys):
    ch = people.spawn(k, name=k.capitalize())
    for o in ch.objects:
        if o.parent is None or o == ch.rig:
            pass
    ch.rig.location.x = i * 3.0
    bpy.context.view_layer.update()
    hp = ch.rig.matrix_world @ ch.rig.pose.bones["head"].head
    for nm, off in (("front", Vector((0.35, -1.6, 0.05))), ("back", Vector((-0.6, 1.4, 0.05)))):
        cam.location = hp + off + Vector((0, 0, 0.08))
        cam.rotation_euler = (hp + Vector((0, 0, 0.08)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(HERE, "test", f"new_{k}_{nm}.png")
        bpy.ops.render.render(write_still=True)
