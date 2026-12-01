import bpy, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from mathutils import Vector
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
import set_street as S, fx, cast
sc = bpy.context.scene; sc.render.fps = 24
R = S.build()
S.set_storm(sc, 1, 30, R["sun"])
holes = [(S.STOP["x0"] - 0.3, S.STOP["x1"] + 0.3, S.STOP["y0"] - 0.25, S.STOP["y1"] + 0.25, -1, S.STOP["h"])]
fx.rain((-4.5, 9.0, -16, 16), holes, [(1, 0.0), (20, 0.15), (40, 1.0)])
fx.sizzle((-4.5, 9.0, -10, 10), holes, [(1, 0.0), (20, 0.2), (40, 1.0)])
rb = fx.rabbit(); rb.location = (5.2, 2.6, 0.15)
man = cast.spawn_extra("passerby", 3)
man.rig.location = (0.0, -1.0, 0.0)
fx.dissolve(man, 10, 22, 60, ground=0.0)
lena = cast.spawn("mahsa")
lena.rig.location = (6.5, 0.5, 0.15)
fx.veins(lena, "r", [(1, -1.0), (20, 0.0), (50, 0.12)])
sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 432, 768
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"; sc.view_settings.exposure = 0.5
OUT = os.path.join(HERE, "out", "test"); os.makedirs(OUT, exist_ok=True)
def shot(n, loc, tgt, f, lens=22):
    cd = bpy.data.cameras.new(n); cd.lens = lens; cd.sensor_width = 36; cd.sensor_fit = "VERTICAL"
    c = bpy.data.objects.new(n, cd); sc.collection.objects.link(c)
    c.location = loc; c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c; sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, n + ".png"); bpy.ops.render.render(write_still=True)
shot("fx_man_a", (6.6, -4.5, 1.7), (0, -1, 1.0), 18)
shot("fx_man_b", (6.6, -4.5, 1.7), (0, -1, 1.0), 40)
shot("fx_rain", (7.5, -2.0, 1.7), (5.4, 2.8, 1.0), 45)
shot("fx_hand", (6.5, -0.4, 1.5), (6.5, 0.5, 1.0), 50, lens=35)
