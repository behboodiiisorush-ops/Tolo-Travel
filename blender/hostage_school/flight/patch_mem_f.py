"""Render memory fix for sf.blend: MPFB clothes carry a Subdivision modifier with 0 viewport / 1 render level, which
multiplies ~60 garments x4 at render time and pushed one Cycles frame past 14 GB (OOM). Render them at level 0
(peak ~5 GB). Idempotent.   ../../cast/bpy.sh patch_mem_f.py"""
import os, bpy
BLEND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sf.blend")
bpy.ops.wm.open_mainfile(filepath=BLEND)
n = 0
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type == "SUBSURF" and m.levels == 0 and m.render_levels > 0:
            m.render_levels = 0
            n += 1
bpy.ops.wm.save_mainfile(filepath=BLEND)
print("MEM_PATCHED", n)
