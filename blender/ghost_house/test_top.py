import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gh as F, house
sc = F.reset()
F.world_hdri("moonless_golf", strength=0.5)
O = house.build()
for o in bpy.data.objects:
    if o.name.startswith(("Slab", "UpperCeiling", "RoomCeil")): o.hide_render = True
F.light("SUN", (0,0,10), 3.0, name="S")
cd = bpy.data.cameras.new("T"); cd.type = "ORTHO"; cd.ortho_scale = 11
c = bpy.data.objects.new("T", cd); sc.collection.objects.link(c); c.location = (4.5, 5, 20); sc.camera = c
sc.render.resolution_x = 900; sc.render.resolution_y = 1000; sc.render.resolution_percentage = 80; sc.cycles.samples = 8
sc.render.filepath = os.path.join(F.HERE, "test", "top.png"); bpy.ops.render.render(write_still=True)
