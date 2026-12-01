import bpy, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from mathutils import Vector
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
import set_street as S
sc = bpy.context.scene
R = S.build()
S.shutter_keys(R["shutter"], [(1, 1.0), (2, 0.45)])
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 8
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"; sc.view_settings.exposure = 0.5
OUT = os.path.join(HERE, "out", "test"); os.makedirs(OUT, exist_ok=True)
def shot(n, loc, tgt, lens=22, f=1):
    cd = bpy.data.cameras.new(n); cd.lens = lens; cd.sensor_width = 36; cd.sensor_fit = "VERTICAL"
    c = bpy.data.objects.new(n, cd); sc.collection.objects.link(c)
    c.location = loc; c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c; sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, n + ".png"); bpy.ops.render.render(write_still=True)
shot("street", (6.6, -14, 1.75), (6.0, 0, 1.4), f=1)
shot("inside", (10.6, -1.4, 1.75), (9.15, -1.4, 1.45), f=2)
shot("stop", (10.0, 0.5, 1.75), (5.4, 2.8, 1.0), f=1)
shot("storm", (6.6, -8, 1.75), (2, 2, 4.0), f=1)
