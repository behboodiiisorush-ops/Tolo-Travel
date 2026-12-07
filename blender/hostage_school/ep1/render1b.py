"""Render frames of s1.blend: ../../cast/bpy.sh render.py a-b -> frames/f_XXXX.png (skips frames on disk).
The camera of each frame comes from the shot list (lines1.SHOTS)."""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines1b import FPS, shot_at  # noqa: E402
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "s1b.blend"))
sc = bpy.context.scene
a, b = [int(v) for v in sys.argv[-1].split("-")]
os.makedirs(os.path.join(HERE, "framesb"), exist_ok=True)
OUTSIDE_PEOPLE = {"Leader", "A1", "A2", "A3", "A4", "A5", "A6"}
CLASS_PEOPLE = {"Arian", "Daniel", "Sara", "Teacher", "S1", "S2", "S3", "S4", "S5"}


def top_of(o):
    while o.parent:
        o = o.parent
    return o.name


TOPS = [(o, top_of(o)) for o in bpy.data.objects if top_of(o) in OUTSIDE_PEOPLE | CLASS_PEOPLE]
print("people objects", len(TOPS))
for f in range(a, b + 1):
    out = os.path.join(HERE, "framesb", f"f_{f:04d}.png")
    if os.path.exists(out) and os.path.getsize(out) > 0:
        continue
    sc.frame_set(f)
    shot = shot_at((f - 1) / FPS)
    sc.camera = bpy.data.objects["Cam " + shot]
    hide = OUTSIDE_PEOPLE if shot in ("A", "B", "G", "H") else (CLASS_PEOPLE if shot in ("E", "F") else set())
    for o, top in TOPS:
        o.hide_render = top in hide
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
