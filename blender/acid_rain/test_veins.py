import bpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from mathutils import Vector
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
import fx, cast
sc = bpy.context.scene; sc.render.fps = 24
lena = cast.spawn("mahsa")
fx.veins(lena, "r", [(1, -1.0), (20, 0.0), (50, 0.1)])
for slot in lena.body.material_slots:
    m = slot.material
    print("SLOT", m.name if m else None, [n.name for n in m.node_tree.nodes if n.name == "ACID_FRONT"] if m and m.use_nodes else "-")
sc.frame_set(50)
rig = lena.rig; hand = rig.matrix_world @ rig.pose.bones["hand_r"].head
print("HAND", hand)
w = bpy.data.worlds.new("W"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 1.0; sc.world = w
L = bpy.data.lights.new("S", "SUN"); L.energy = 3; lo = bpy.data.objects.new("S", L); sc.collection.objects.link(lo); lo.rotation_euler = (0.6, 0.2, 0.5)
sc.view_settings.view_transform = "AgX"; sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 512, 512
cd = bpy.data.cameras.new("c"); cd.lens = 50; c = bpy.data.objects.new("c", cd); sc.collection.objects.link(c)
for n, off in (("veins_a", Vector((0, -0.7, 0.1))), ("veins_b", Vector((0.7, 0, 0.1)))):
    c.location = hand + off; c.rotation_euler = (hand - c.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = c
    sc.render.filepath = os.path.join(HERE, "out", "test", n + ".png"); bpy.ops.render.render(write_still=True)
