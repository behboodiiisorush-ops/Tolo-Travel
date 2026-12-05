"""Patch s3.blend (idempotent; chain3.sh runs it before rendering): the yard lies in the shadow of the houses across
the street and was only lit by the ep1 blast light before — give it a soft warm daylight fill so the father and the
men read clearly from the window."""
import bpy, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "s3.blend"))
if "Yard fill" not in bpy.data.objects:
    L = bpy.data.objects.new("Yard fill", bpy.data.lights.new("Yard fill", "AREA"))
    bpy.context.scene.collection.objects.link(L)
    L.data.shape = "RECTANGLE"
    L.data.size, L.data.size_y = 16.0, 9.0
    L.data.energy = float(os.environ.get("YARD", "4200"))
    L.data.color = (1.0, 0.93, 0.8)
    L.location = (24.0, -6.5, 9.0)
    L.rotation_euler = (math.radians(-18), 0, 0)
    bpy.ops.wm.save_mainfile()
    print("patched: yard fill")
else:
    L = bpy.data.objects["Yard fill"]
    e = float(os.environ.get("YARD", "4200"))
    if abs(L.data.energy - e) > 1:
        L.data.energy = e
        bpy.ops.wm.save_mainfile()
    print("already patched")
