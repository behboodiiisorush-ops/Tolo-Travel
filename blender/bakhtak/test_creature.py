import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bk as F, room
from mathutils import Vector, Matrix, Euler
sc = F.reset()
F.world_hdri("moonless_golf", strength=0.03)
O = room.build()
import cast, mocap, perform as A
zi = mocap.load(os.path.join(F.MOCAP, "zombie_idle.fbx"))
cr = mocap.load(os.path.join(F.MOCAP, "laying_breathless.fbx"))
c1 = F.spawn_bakhtak()
c1.rig.scale = (1.12, 1.12, 1.12)
mocap.apply(c1, zi, start=1, length=60, offset=(2.75, 1.45, 0), facing=-150, in_place=True, loop=True, speed=0.5)
c2 = F.spawn_bakhtak()
flip = bpy.data.objects.new("Flip", None); sc.collection.objects.link(flip)
flip.location = (0, 0, room.CEIL); flip.rotation_euler = (0, math.radians(180), 0)
mocap.apply(c2, cr, start=1, length=60, in_place=True, loop=True, speed=0.4, place=lambda j: ((-2.2, 2.6, 0.0), 180.0))
c2.rig.parent = flip
sc.frame_set(20)
pz = (c2.rig.matrix_world @ c2.rig.pose.bones["pelvis"].head).z
flip.location.z += (room.CEIL - 0.16) - pz
print("BONES", [b.name for b in c1.rig.pose.bones][:70])
sc.frame_set(20)
for nm, c in (("c1", c1), ("c2", c2)):
    for bn in ("head", "pelvis", "hand_l", "foot_l"):
        print("POS", nm, bn, tuple(round(v, 2) for v in (c.rig.matrix_world @ c.rig.pose.bones[bn].head)))
    print("RIG", nm, tuple(round(v,2) for v in c.rig.matrix_world.translation), tuple(round(v,2) for v in c.rig.scale), c.rig.parent)
if os.environ.get("ONLYPOS"): sys.exit(0)
cam = F.POV("POV", lens=24)
sc.cycles.samples = 12; sc.render.resolution_percentage = 40
for n, p, yaw, pitch in [("corner", (2.2, 3.72, 0.78), 192, 16), ("ceil", (2.2, 3.72, 0.78), 182, 62), ("ceil2", (2.2, 3.72, 0.78), 180, 84)]:
    cam.key(1, Vector(p), yaw, pitch)
    sc.frame_set(20)
    sc.render.filepath = os.path.join(F.HERE, "test", f"cr_{n}.png")
    bpy.ops.render.render(write_still=True)
