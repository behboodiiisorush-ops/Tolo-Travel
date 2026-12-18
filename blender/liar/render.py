"""Render odd frames a..b (renders are on twos) of film.blend -> frames/f_XXXX.jpg, skipping frames on disk.
    ../cast/bpy.sh render.py 1-301          (SAMPLES=14 by default)"""
import bpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
a, b = map(int, sys.argv[sys.argv.index("render.py") + 1].split("-")) if "render.py" in " ".join(sys.argv) else (1, 2713)
for v in sys.argv:
    if "-" in v and v.replace("-", "").isdigit():
        a, b = map(int, v.split("-"))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "film.blend"))
sc = bpy.context.scene
sc.cycles.samples = int(os.environ.get("SAMPLES", "14"))
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 93
os.makedirs(os.path.join(HERE, "frames"), exist_ok=True)
for f in range(a | 1, b + 1, 2):
    out = os.path.join(HERE, "frames", f"f_{f:04d}.jpg")
    if os.path.exists(out) and os.path.getsize(out) > 0:
        continue
    sc.frame_set(f)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("FRAME", f, flush=True)
