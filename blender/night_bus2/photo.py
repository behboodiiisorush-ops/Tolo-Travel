"""The photo on Kian's phone: Mahsa and me from behind in our seats, earlier tonight (lights still on).
    ../cast/bpy.sh photo.py  -> sfx/../photo.png  (used by post.py)"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, os.path.join(HERE, "..", "night_bus"))
sys.path.insert(0, HERE)
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_bus2.blend"))
import mocap, props as P, bus_set as B   # noqa: E402,E401
sc = bpy.context.scene
B.build()
for o in list(B.OUT):
    if o.name.startswith(("Police car", "Tree")):
        bpy.data.objects.remove(o, do_unlink=True)
sit = mocap.load(os.path.join(HERE, "..", "mocap", "sitting_idle.fbx"))
import cast  # noqa: E402
for o in bpy.data.objects:
    if o.type == "ARMATURE" and "nb_who" in o:
        ch = object.__new__(cast.Character)
        ch.rig = o
        x = B.R1_X if o["nb_who"] == "me" else B.LEFT_X
        mocap.apply(ch, sit, start=1, length=10, offset=(x, B.ROWS[5] + 0.14, 0), facing=180, src_from=1.0 + (o["nb_who"] == "me"))
        sc.frame_set(2)
        th = min((o.matrix_world @ o.pose.bones[n].head).z for n in ("thigh_l", "thigh_r"))
        o.location.z += 0.51 - th
        for f in range(1, 11):
            o.keyframe_insert("location", index=2, frame=f)
sc.frame_set(3)
w = bpy.data.worlds.new("Night"); sc.world = w; w.color = (0.02, 0.025, 0.06)
P.area_light((0, 6.5, 2.1), (0, 6.5, 0), 260, 1.2, (0.6, 0.7, 1.0), size_y=11.0, name="Cabin light")
P.area_light((B.AISLE_X, 9.0, 1.9), (B.AISLE_X, 6.0, 1.0), 60, 1.0, (1.0, 0.85, 0.7), name="Back fill")
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (B.AISLE_X + 0.15, B.ROWS[8] + 0.2, 1.55)
cam.rotation_mode = "QUATERNION"
cam.rotation_quaternion = (Vector((-0.25, B.ROWS[5], 1.05)) - cam.location).normalized().to_track_quat("-Z", "Y")
cam.data.lens = 24
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 600, 800
sc.render.filepath = os.path.join(HERE, "photo.png")
bpy.ops.render.render(write_still=True)
print("PHOTO DONE")
