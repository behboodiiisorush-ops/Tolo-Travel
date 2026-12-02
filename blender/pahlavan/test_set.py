import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "cast"), os.path.join(HERE, "..", "studio")):
    sys.path.insert(0, p)
bpy.ops.wm.read_factory_settings(use_empty=True)
from mathutils import Vector
import pv_set as V, toon_look as T, stylized_look as S
sc = bpy.context.scene
O = V.build()
w = bpy.data.worlds.new("Sky"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.45, 0.68, 0.95, 1); bg.inputs[1].default_value = 1.0
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 4.0; sun.data.color = (1.0, 0.9, 0.75); sun.rotation_euler = (math.radians(58), 0, math.radians(-115))
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 20
LOOK = sys.argv[-1]
if LOOK == "comic":
    T.toonify(sc, samples=8)
    T.ink([o for o in bpy.data.objects if o.type == "MESH" and o.name not in ("Ground",) and "Mountain" not in o.name], 0.02)
elif LOOK == "toy":
    S.stylize(sc, samples=8)
else:
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "AgX"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
for i, (p, t) in enumerate((((0.5, -12, 1.6), (0, 4, 2.2)), ((-2, 0, 1.6), (4.5, 2.0, 1.6)), ((2, -2, 1.6), (-9, 6, 2.2)))):
    cam.location = p
    cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(HERE, "test", f"set_{LOOK}_{i}.png")
    bpy.ops.render.render(write_still=True)
