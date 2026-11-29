import sys, os, bpy, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vl as F, village_set as V
sc = F.reset(); F.world_hdri("misty_pines", 0.45, tint=(0.8, 0.86, 0.95))
O = V.build(); F.fog(color=(0.36, 0.39, 0.42), start=4, depth=55, amount=0.72)
c = F.POV(lens=24)
views = [((3.5, -2, 2.2), 125, -5), ((-1.5, -6, 1.8), 220, 0), ((2.0, 9.5, 1.7), 20, 3), ((1, 3.5, 1.62), 0, -3), ((-10.0, -15.5, 1.62), -60, 8)]
sc.render.resolution_percentage = 30; sc.cycles.samples = 12
for i, (p, y, pi) in enumerate(views):
    c.key(1, p, y, pi); sc.frame_set(1)
    sc.render.filepath = f"/tmp/claude-0/s/set{i}.png"; bpy.ops.render.render(write_still=True)
