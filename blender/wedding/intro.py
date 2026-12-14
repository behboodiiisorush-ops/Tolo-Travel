"""Intro card picture: Mr Kazemi (the thief of «گردنبند») in a striped prison outfit, mugshot style.
    ../cast/bpy.sh intro.py   -> out/kazemi_jail.png (1080x1350; post adds the red «دزد!» sticker and the text)"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_wedding.blend"))
import mocap              # noqa: E402
import props as P         # noqa: E402
import anim               # noqa: E402
import cast               # noqa: E402

rig = [o for o in bpy.data.objects if o.type == "ARMATURE" and o.get("nb_who") == "kazemi"][0]
keep = {o.name for o in bpy.data.objects if o == rig or o.parent == rig or (o.parent and o.parent.parent == rig)}
keep |= {o.name for o in bpy.data.objects if o.name.startswith("Kazemi")}
for o in list(bpy.data.objects):
    if o.name not in keep:
        bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
ch = object.__new__(cast.Character)
ch.key, ch.rig, ch.who = rig["nb_key"], rig, "kazemi"
ch.body = bpy.data.objects[rig["nb_body"]]
ch.name, ch.seed = ch.body.name, int(rig["nb_seed"])
ch.keys = [k.name for k in ch.body.data.shape_keys.key_blocks]
ch.objects = [o for o in bpy.data.objects if o.name in keep]
ch.d = {}
# brows: pin to the head (their surface binding floats on this body)
br = bpy.data.objects.get("Kazemi brows")
if br:
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    for m in [m for m in br.modifiers if m.type == "SURFACE_DEFORM"]:
        br.modifiers.remove(m)
    mw = br.matrix_world.copy()
    br.parent, br.parent_type, br.parent_bone = rig, "BONE", "head"
    bpy.context.view_layer.update()
    br.matrix_world = mw
    rig.data.pose_position = "POSE"
rig.location = (0, 0, 0)
clipd = mocap.load(os.path.join(HERE, "..", "mocap", "breathing_idle.fbx"))
mocap.apply(ch, clipd, start=1, length=30, offset=(0, 0, 0), facing=180.0)
sc.frame_set(12)
# a sorry face: worried brows, mouth a little open
sk = ch.body.data.shape_keys
for kname, val in anim.face(dict(t=0.3, seed=1, worry=1.6, smile=0.0, talking=False)).items():
    if kname in ch.keys:
        sk.key_blocks[kname].value = max(0.0, min(1.0, val))
sk.key_blocks.get("eye-left-closure") and setattr(sk.key_blocks["eye-left-closure"], "value", 0.0)
sk.key_blocks.get("eye-right-closure") and setattr(sk.key_blocks["eye-right-closure"], "value", 0.0)

# prison stripes on his sweater and trousers (black / off-white bands)
for o in ch.objects:
    if o.type != "MESH" or not any(s in o.name.lower() for s in ("sweater", "trousers")):
        continue
    for slot in o.material_slots:
        m = slot.material
        nt = m.node_tree
        bs = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type, wv.bands_direction = "BANDS", "Z"
        wv.inputs["Scale"].default_value = 1.0
        wv.inputs["Distortion"].default_value = 0.0
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (2.2, 2.2, 2.2)
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.interpolation = "CONSTANT"
        cr.color_ramp.elements[0].color = (0.02, 0.02, 0.022, 1)
        cr.color_ramp.elements[1].position = 0.5
        cr.color_ramp.elements[1].color = (0.8, 0.79, 0.74, 1)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
        nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
        for l in list(bs.inputs["Base Color"].links):
            nt.links.remove(l)
        nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])

# mugshot wall: grey with a height chart (lines every 10 cm, Persian numbers)
wall = P.mat("Mugshot wall", (0.55, 0.56, 0.58), 0.8)
P.plane((0, 0.6, 1.2), (4, 2.6), wall, rot=(math.pi / 2, 0, 0), name="Wall")
P.plane((0, 0, 0), (4, 4), P.mat("Floor", (0.25, 0.25, 0.26), 0.7), name="Floor")
line_m = P.mat("Chart line", (0.05, 0.05, 0.06), 0.6)
for i in range(4, 22):
    z = i * 0.1
    P.box((0, 0.585, z), (3.4 if i % 5 == 0 else 2.6, 0.004, 0.008 if i % 5 else 0.016), line_m, "chart")
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 60
bpy.context.view_layer.update()
head = rig.matrix_world @ rig.pose.bones["head"].head
tgt = head + Vector((0, 0, -0.22))
cam.location = tgt + Vector((0, -3.2, 0.05))
cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
P.area_light((1.2, -2.0, 2.4), tgt, 300, size=1.6, color=(1.0, 0.95, 0.9), name="Key")
P.area_light((-1.6, -1.4, 1.8), tgt, 90, size=2.0, color=(0.85, 0.9, 1.0), name="Fill")
w = bpy.data.worlds.new("w")
sc.world = w
w.node_tree.nodes["Background"].inputs[0].default_value = (0.3, 0.3, 0.32, 1)
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"
sc.render.resolution_x, sc.render.resolution_y = 1080, 1350
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
sc.render.filepath = os.path.join(HERE, "out", "kazemi_jail.png")
bpy.ops.render.render(write_still=True)
print("INTRO DONE")
