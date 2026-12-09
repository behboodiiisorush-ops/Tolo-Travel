"""Studio renders of one blocky character -> out/<key>_{front,34,wave}.png, out/<key>.blend, out/<key>.fbx
    blender -b --python blender/blocky/render_one.py -- hero [--quick]
"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
key = argv[0] if argv else "hero"
QUICK = "--quick" in argv
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
import blocky as B

sc = bpy.context.scene
ch = B.build(key)
B.pose(ch, "stand")
H = 5.6 * B.S


def light(name, loc, energy, size, rgb):
    L = bpy.data.lights.new(name, "AREA")
    L.energy, L.size, L.color = energy, size, rgb
    o = bpy.data.objects.new(name, L)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector((0, 0, H * 0.55)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


# curved studio backdrop
bpy.ops.mesh.primitive_plane_add(size=1)
bd = bpy.context.object
bd.name = "Backdrop"
bd.scale = (12, 12, 1)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.subdivide(number_cuts=24)
bpy.ops.object.mode_set(mode="OBJECT")
for v in bd.data.vertices:
    y = v.co.y * 12
    if y > 1.0:
        v.co.z = (y - 1.0) ** 2 / 3.0 / 12 * 12 / 12
bd.scale = (12, 12, 12)
for p in bd.data.polygons:
    p.use_smooth = True
bd.data.materials.append(B.mat("backdrop", (0.05, 0.055, 0.07), 0.9))
light("Key", (2.4, -3.4, 3.2), 300, 2.5, (1.0, 0.96, 0.9))
light("Fill", (-3.2, -2.4, 1.8), 90, 3.0, (0.82, 0.88, 1.0))
light("Rim", (-1.2, 3.0, 2.8), 300, 1.5, (0.9, 0.95, 1.0))
light("Rim2", (1.8, 2.6, 2.0), 260, 1.2, (1.0, 0.9, 0.85))
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.035, 0.045, 1)
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 16 if QUICK else 64
try:
    sc.eevee.use_raytracing = True
except Exception:
    pass
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "Medium High Contrast"
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
sc.camera = cam
out = os.path.join(HERE, "out")
os.makedirs(out, exist_ok=True)


def shot(name, eye, at, lens, res):
    cam.location = eye
    cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 50 if QUICK else 100
    sc.render.filepath = os.path.join(out, f"{key}_{name}.png")
    bpy.ops.render.render(write_still=True)


mid = H * 0.5
shot("front", (0, -4.2, mid + 0.1), (0, 0, mid), 50, (1080, 1350))
shot("34", (2.3, -3.5, mid + 0.35), (0, 0, mid), 50, (1080, 1350))
shot("face", (0.45, -1.7, H * 0.86), (0, 0, H * 0.84), 70, (1080, 1080))
B.pose(ch, "wave")
shot("wave", (-1.4, -3.9, mid + 0.2), (0, 0, mid + 0.05), 50, (1080, 1350))
B.pose(ch, "stand")
if not QUICK:
    for o in list(sc.objects):                       # keep only the character in the saved file
        if o.name in ("Backdrop", "Cam") or o.type == "LIGHT":
            pass
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{key}.blend"), compress=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in ch["collection"].all_objects:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, f"{key}.fbx"), use_selection=True,
                             object_types={"ARMATURE", "MESH"}, apply_unit_scale=True, add_leaf_bones=False,
                             use_mesh_modifiers=True)
print("DONE", key)
