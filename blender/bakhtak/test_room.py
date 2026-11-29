"""Layout test: room + a few POV views -> test/room_*.png"""
import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bk as F, room
from mathutils import Vector
sc = F.reset()
F.world_hdri("moonless_golf", strength=0.03)
O = room.build()
cam = F.POV("POV", lens=24)
sc.cycles.samples = 12
sc.render.resolution_percentage = 40
VIEWS = [("feet", (2.2, 3.72, 0.78), 190, 16), ("door_sit", (2.2, 3.45, 1.12), 186, -2), ("ceiling", (2.2, 3.72, 0.78), 185, 72),
         ("clock", (2.2, 3.72, 0.78), 78, -14), ("over", (2.2, -1.6, 2.4), 0, -32)]
os.makedirs(os.path.join(F.HERE, "test"), exist_ok=True)
for n, p, yaw, pitch in VIEWS:
    cam.key(1, Vector(p), yaw, pitch)
    sc.frame_set(1)
    sc.render.filepath = os.path.join(F.HERE, "test", f"room_{n}.png")
    bpy.ops.render.render(write_still=True)
