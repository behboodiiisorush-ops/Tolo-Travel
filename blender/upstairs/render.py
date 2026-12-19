"""Render the odd frames a..b of scene.blend (on twos) as JPEG:  ../cast/bpy.sh render.py a-b  -> frames/f_XXXX.jpg
Skips frames already on disk, so it can be restarted any time."""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "scene.blend"))
sc = bpy.context.scene
sc.cycles.samples = int(os.environ.get("SAMPLES", "12"))
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 93
a, b = [int(v) for v in sys.argv[-1].split("-")]
b = min(b, sc.frame_end)
os.makedirs(os.path.join(HERE, "frames"), exist_ok=True)
for f in range(a | 1, b + 1, 2):
    out = os.path.join(HERE, "frames", f"f_{f:04d}.jpg")
    if os.path.exists(out) and os.path.getsize(out) > 0:
        continue
    sc.frame_set(f)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
