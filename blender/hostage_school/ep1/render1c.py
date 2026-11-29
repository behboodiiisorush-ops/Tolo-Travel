"""Render frames of s1c.blend (POV): ../../cast/bpy.sh render.py a-b -> frames/f_XXXX.png (skips frames on disk).
The camera of each frame comes from the shot list (lines1.SHOTS)."""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines1b import FPS  # noqa: E402
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "s1c.blend"))
sc = bpy.context.scene
a, b = [int(v) for v in sys.argv[-1].split("-")]
os.makedirs(os.path.join(HERE, "framesc"), exist_ok=True)
OUTSIDE_PEOPLE = {"Leader", "A1", "A2", "A3", "A4", "A5", "A6"}
CLASS_PEOPLE = {"Arian", "Daniel", "Sara", "Teacher", "S1", "S2", "S3", "S4", "S5"}


def top_of(o):
    while o.parent:
        o = o.parent
    return o.name


TOPS = [(o, top_of(o)) for o in bpy.data.objects if top_of(o) in OUTSIDE_PEOPLE | CLASS_PEOPLE]
print("people objects", len(TOPS))
for f in range(a, b + 1):
    out = os.path.join(HERE, "framesc", f"f_{f:04d}.png")
    if os.path.exists(out) and os.path.getsize(out) > 0:
        continue
    sc.frame_set(f)
    t = (f - 1) / FPS
    sc.camera = bpy.data.objects["Cam POV"]
    if 6.2 <= t < 21.6:                       # at the window (same rule as scene1c.hidden)
        hide = CLASS_PEOPLE - {"Arian"} - ({"Daniel"} if t < 14.0 else set())
    elif t >= 36.0:                           # the two men in the class
        hide = OUTSIDE_PEOPLE - {"A1", "A2"}
    else:
        hide = OUTSIDE_PEOPLE
    for o, top in TOPS:
        o.hide_render = top in hide
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
