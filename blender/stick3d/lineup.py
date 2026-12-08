# Character lineup in the city: every cast member side by side, front camera.
# usage: bpy.sh lineup.py [frame]
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import city, ashchar
f = int(sys.argv[1]) if len(sys.argv) > 1 else 20
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
CLIPS = ["breathing_idle", "thinking", "looking_around", "head_nod_yes", "breathing_idle", "breathing_idle", "thinking", "head_nod_yes"]
names = ["ali", "sakineh", "mohsen", "ash", "reza", "soghra", "kazem", "ghasem"]
chars = []
for i, n in enumerate(names):
    before = set(sc.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, "..", "mocap", CLIPS[i] + ".fbx"))
    new = [o for o in sc.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    for o in new:
        if o.type == "MESH": bpy.data.objects.remove(o)
    chars.append((ashchar.Character(arm, ashchar.CAST[n], n), arm))
city.build()
sc.frame_set(f)
for i, (ch, arm) in enumerate(chars):
    x = (i - 3.5) * 0.74
    low = min(ch.wp(n).z for n in ("LeftToeBase", "RightToeBase")) - ashchar.R * 1.3
    ch.place(Vector((x - ch.wp("Hips").x, -ch.wp("Hips").y, -low)))
bpy.ops.object.camera_add(location=(0.0, -6.2, 1.25)); cam = bpy.context.object; sc.camera = cam
cam.rotation_euler = (math.radians(88), 0, 0); cam.data.lens = 29
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.use_denoising = True; sc.cycles.samples = 32
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
sc.render.filepath = os.path.join(HERE, "out", "cast_lineup.png")
bpy.ops.render.render(write_still=True); print("wrote", sc.render.filepath)

from PIL import Image, ImageDraw, ImageFont
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
img = Image.open(sc.render.filepath).convert("RGB"); d = ImageDraw.Draw(img)
font = ImageFont.truetype(os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf"), 40, layout_engine=ImageFont.Layout.RAQM)
W, H = img.size
for (ch, arm), n in zip(chars, names):
    p = world_to_camera_view(sc, cam, V((ch.HEAD.matrix_world.translation.x, 0, 0.02)))
    x = p.x * W; t = ashchar.NAMES_FA[n]
    tw = d.textlength(t, font=font)
    d.rounded_rectangle((x - tw / 2 - 14, H - 110, x + tw / 2 + 14, H - 52), 14, fill=(20, 20, 24))
    d.text((x - tw / 2, H - 108), t, font=font, fill=(255, 255, 255))
img.save(os.path.join(HERE, "out", "cast_names.png")); print("wrote names")
