"""Build ONE character from code and save it as a self-contained .blend (+ a preview .png).

    blender/cast/bpy.sh blender/library/build_one.py <system> <key>
systems: realistic (cast.CAST) | cartoon (cast with cast.STYLE = CARTOON) | studio (studio/characters.py)
         sheet (night_bus/people.py: the 5-character design sheet) | toon (cast/toon_people.py puppets)
         charsys (blender/charsys/character.py) | soroush (capture/me3d.py) | blocky (blender/blocky/blocky.py)
         zombie_center | hamzad (blocky/hamzad/hamzad_cast.py) | puppets  (with CODE_ROOT=<worktree of claude/great-newton-w2xf6z>)
Result: characters/<system>/<key>.blend — everything in one collection named after the character, textures linked (relative) from blender/cast/vendor.
"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
# CODE_ROOT: build with another branch's code (a worktree of it), e.g. THE ZOMBIE CENTER's cast
CB = os.path.join(os.environ["CODE_ROOT"], "blender") if os.environ.get("CODE_ROOT") else B
for d in ("cast", "studio", "night_bus", "capture", "charsys", "zombie_center", "puppets", "blocky"):
    sys.path.insert(0, os.path.join(CB, d))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
system, key = argv[0], argv[1]
zombie = float(argv[2]) if len(argv) > 2 else 0.0
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
import cast

if system == "realistic":
    ch = cast.spawn(key, zombie=zombie)
elif system == "cartoon":
    cast.STYLE = cast.CARTOON
    ch = cast.spawn(key, zombie=zombie)
elif system == "studio":
    import characters
    ch = characters.spawn(key, zombie=zombie)
elif system == "sheet":
    import people                    # night_bus cast (charsys bodies since «اتوبوس شب»); spawn() has no zombie option
    ch = people.spawn(key)
    if zombie:
        cast.zombify(ch, zombie)
elif system == "toon":
    import toon_people
    ch = toon_people.spawn(key, zombie=zombie)
elif system == "charsys":
    import character
    ch = character.build(key)
elif system == "soroush":
    import me3d
    ch = me3d.spawn()
elif system == "blocky":
    import blocky
    ch = blocky.build(key)
elif system == "zombie_center":
    import zc_cast
    ch = zc_cast.spawn(key)
    if zombie:
        cast.zombify(ch, zombie)
elif system == "hamzad":           # «همزاد» restyle of the puppets (me / mom / hz)
    sys.path.insert(0, os.path.join(CB, "blocky", "hamzad"))
    import hamzad_cast
    ch = hamzad_cast.build(key)
elif system == "puppets":
    import puppets
    ch = puppets.spawn(key)
    puppets.finish(ch)
else:
    raise SystemExit("unknown system " + system)

name = key + ("_zombie" if zombie else "")
sc = bpy.context.scene
col = bpy.data.collections.new("CHAR_" + name)
sc.collection.children.link(col)
for o in list(sc.collection.all_objects):
    if o.type in {"CAMERA", "LIGHT"}:
        continue
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
for c in list(sc.collection.children):
    if c is not col and not c.all_objects:
        sc.collection.children.unlink(c)

# preview: quick studio render
import props as P
from mathutils import Vector
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(v) for o in col.all_objects if o.type == "MESH" for v in o.bound_box]
zmax = max(p.z for p in pts) if pts else 1.8
P.area_light((2.0, -3.0, 3.0), (0, 0, zmax * 0.6), 350, 2.5, (1.0, 0.96, 0.9), name="Key")
P.area_light((-2.5, -2.0, 1.8), (0, 0, zmax * 0.6), 120, 3.0, (0.8, 0.88, 1.0), name="Fill")
w = bpy.data.worlds.new("Studio"); sc.world = w; w.color = (0.04, 0.04, 0.05)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
mid = zmax / 2
cam.location = (0.6, -max(3.2, zmax * 2.0), mid)
cam.rotation_euler = (Vector((0, 0, mid)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 50
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 8
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 360, 640
out = os.path.join(HERE, "characters", system)
os.makedirs(out, exist_ok=True)
sc.render.filepath = os.path.join(out, name + ".png")
bpy.ops.render.render(write_still=True)
# textures stay in blender/cast/vendor (setup.sh recreates it in every session): relative paths, small files
if CB != B:                       # textures: point at this checkout's vendor, not the worktree's
    for im in bpy.data.images:
        if im.filepath.startswith(CB):
            im.filepath = B + im.filepath[len(CB):]
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, name + ".blend"), compress=True, relative_remap=True)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_mainfile(compress=True)
print("SAVED", system, name)
