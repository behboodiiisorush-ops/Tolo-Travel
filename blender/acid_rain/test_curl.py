import bpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "zombie_center")]
from mathutils import Vector
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
import cast, perform as A
sc = bpy.context.scene; sc.render.fps = 24
w = bpy.data.worlds.new("W"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 1.0; sc.world = w
L = bpy.data.lights.new("S", "SUN"); L.energy = 3; lo = bpy.data.objects.new("S", L); sc.collection.objects.link(lo); lo.rotation_euler = (0.6, 0.2, 0.5)
sc.view_settings.view_transform = "AgX"; sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 400, 400
cd = bpy.data.cameras.new("c"); cd.lens = 60; c = bpy.data.objects.new("c", cd); sc.collection.objects.link(c); sc.camera = c
ar = cast.spawn("arian"); rig = ar.rig
print("FINGERS", [b.name for b in rig.pose.bones if "_l" in b.name and any(k in b.name for k in ("index", "thumb", "pinky"))])
for i, (ax, sg) in enumerate(((0, 1), (0, -1), (2, 1), (2, -1))):
    for fc in [o for o in bpy.data.objects if o.name.startswith("ZC_CURL")]: pass
    A.curl(ar, "l", 10, 30, amt=0.5 * sg, thumb=0.3 * sg, ease=1, axis=ax)
    sc.frame_set(20)
    hand = rig.matrix_world @ rig.pose.bones["hand_l"].tail
    for n, off in (("a", Vector((0, -0.5, 0.0))), ("b", Vector((0.5, 0, 0.0)))):
        c.location = hand + off; c.rotation_euler = (hand - c.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(HERE, "out", "test", f"curl{i}{n}.png"); bpy.ops.render.render(write_still=True)
