"""Hotel test: characters from every system of the library, each exactly as it was built, side by side in a lobby.
    ../cast/bpy.sh lineup.py   -> test/lineup.png"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "library"))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import load      # noqa: E402
import props as P  # noqa: E402
sc = bpy.context.scene
PICK = ["realistic/me", "realistic/arian", "realistic/mahsa", "realistic/kazemi", "realistic/rezaei", "realistic/soldier",
        "realistic/masked", "realistic/hunter", "cartoon/anchor", "cartoon/kian", "studio/nina", "studio/mom",
        "sheet/glasses", "sheet/teacher", "puppets/arian", "toon/mahsa", "zombie_center/zc_nika", "zombie_center/zc_elena",
        "nila/nila", "soroush/soroush", "charsys/hero"]
for k, name in enumerate(PICK):
    row, col = divmod(k, 7)
    x = (col - 3) * 0.95 + (0.45 if row % 2 else 0)
    y = row * 1.6
    try:
        objs = load.load(name, location=(x, y, 0))
        print("OK", name, len(objs))
    except Exception as e:
        print("FAIL", name, e)
import pahlevan_people as PP   # noqa: E402  («پهلوان‌ها»: built by code, exactly as in their episode)
for k, key in enumerate(("bahram", "jafar", "sadegh", "shahrokh")):
    ch = PP.spawn(key)
    ch.rig.location = (-3.3 + k * 2.2, -1.6, 0)
    print("OK pahlevan", key)
# keep memory down for a crowd: no render subdivision
for o in bpy.data.objects:
    for md in getattr(o, "modifiers", []):
        if md.type == "SUBSURF":
            md.levels = md.render_levels = 0
# lobby: marble floor, columns, a warm chandelier light
P.box((0, 3, -0.05), (14, 14, 0.1), P.mat("Marble", (0.85, 0.82, 0.76), 0.3), "Floor")
P.box((0, 8.5, 2.5), (14, 0.3, 5.0), P.mat("Wall red", (0.45, 0.12, 0.12), 0.8), "Back wall")
for x in (-5.5, 5.5):
    P.cyl((x, 7.5, 0), (x, 7.5, 5), 0.3, P.mat("Gold", (0.8, 0.62, 0.3), 0.3, metal=0.8), "Column")
P.area_light((0, -2, 5), (0, 3, 1), 900, 6.0, (1.0, 0.9, 0.75), name="Key")
P.area_light((-6, 1, 3), (0, 3, 1), 300, 4.0, (0.8, 0.85, 1.0), name="Fill")
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (0.08, 0.07, 0.07, 1)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.location = (0, -9.0, 2.3)
cam.rotation_euler = (math.radians(83), 0, 0)
cam.data.lens = 30
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 8
sc.render.resolution_x, sc.render.resolution_y = 1200, 675
sc.view_settings.view_transform = "AgX"
os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
sc.render.filepath = os.path.join(HERE, "test", "lineup.png")
bpy.ops.render.render(write_still=True)
