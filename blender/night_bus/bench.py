"""Time one frame of a saved part with different render settings: ../cast/bpy.sh bench.py 4 47.0"""
import bpy, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
part, t = int(sys.argv[-2]), float(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "parts", f"part{part}.blend"))
sc = bpy.context.scene
sc.frame_set(int(round(t * 24)) + 1)
def run(tag, fn):
    fn()
    t0 = time.time()
    sc.render.filepath = os.path.join(HERE, "test", f"bench_{tag}.png")
    bpy.ops.render.render(write_still=True)
    print("BENCH", tag, round(time.time() - t0, 1), flush=True)
def ee(s, res=(540, 960)):
    def f():
        sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = s
        sc.render.resolution_x, sc.render.resolution_y = res
    return f
def cy(s, res=(540, 960)):
    def f():
        sc.render.engine = "CYCLES"; sc.cycles.samples = s; sc.cycles.use_denoising = True
        sc.cycles.device = "CPU"; sc.render.resolution_x, sc.render.resolution_y = res
        sc.cycles.max_bounces = 3
    return f
run("ee16_warm", ee(16))
run("ee16", ee(16))
run("ee4", ee(4))
run("ee1", ee(1))
run("cy16", cy(16))
run("ee4_small", ee(4, (360, 640)))
