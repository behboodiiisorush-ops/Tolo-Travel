"""Realistic test (the user, 2026-12-05: «با بلندر امتحان کن» — like the reel's rainy night street, but made in Blender):
a real 360° night-street photo (Poly Haven HDRI, CC0) as the world + light, a shadow-catcher ground, the permanent
realistic cast (Arian, MakeHuman) walking toward the camera with Mixamo motion, falling rain, Cycles.
    ../cast/bpy.sh scene.py --still 60      -> test/s_0060.png
    ../cast/bpy.sh scene.py --save          -> real_test.blend (then render.py a-b)"""
import bpy, math, os, sys, random
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import cast, mocap  # noqa: E402

FPS, N = 24, 120
args = sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
sc.render.engine = "CYCLES"
sc.cycles.samples = int(os.environ.get("SAMPLES", "64"))
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.film_transparent = False
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.3
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"

# --- the world: the real night street
w = bpy.data.worlds.new("street")
sc.world = w
w.use_nodes = True
nt = w.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(os.path.join(HERE, "street_night_4k.hdr"))
mp = nt.nodes.new("ShaderNodeMapping")
tc = nt.nodes.new("ShaderNodeTexCoord")
mp.inputs["Rotation"].default_value[2] = math.radians(float(os.environ.get("HDRI_ROT", "-160")))
nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
bg = nt.nodes["Background"]
bg.inputs["Strength"].default_value = 1.0
nt.links.new(env.outputs["Color"], bg.inputs["Color"])

# --- ground: catches the shadows and the wet sheen, otherwise shows the photo
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
ground = bpy.context.object
ground.is_shadow_catcher = True

# --- a warm street lamp above the path
bpy.ops.object.light_add(type="POINT", location=(1.8, 5.0, 4.2))
lamp = bpy.context.object
lamp.data.energy = 900
lamp.data.color = (1.0, 0.72, 0.42)
lamp.data.shadow_soft_size = 0.3

# --- Arian walks toward me
ch = cast.spawn("arian")
clip = mocap.load(os.path.join(HERE, "..", "mocap", "walking.fbx"))
Y0, Y1 = 11.0, 3.0
def place(j):
    t = j / (N - 1)
    return (1.5 - 0.6 * t, Y0 + (Y1 - Y0) * t, 0), 184.0
mocap.apply(ch, clip, start=1, length=N, in_place=True, loop=True, place=place)
ch.flush()

# --- rain: thin falling streaks over the whole view
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0025, depth=0.18, location=(0, 0, -50))
drop = bpy.context.object
dm = bpy.data.materials.new("rain")
dm.use_nodes = True
p = dm.node_tree.nodes["Principled BSDF"]
p.inputs["Base Color"].default_value = (0.8, 0.85, 0.9, 1)
p.inputs["Roughness"].default_value = 0.05
p.inputs["Emission Color"].default_value = (0.85, 0.9, 1.0, 1)
p.inputs["Emission Strength"].default_value = 0.25
p.inputs["Alpha"].default_value = 0.35
drop.data.materials.append(dm)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 7, 7))
em = bpy.context.object
em.scale = (14, 16, 1)
ps = em.modifiers.new("rain", "PARTICLE_SYSTEM").particle_system.settings
ps.count = 9000
ps.frame_start, ps.frame_end = -40, N
ps.lifetime = 40
ps.normal_factor = 0.0
ps.object_align_factor[2] = -9.0
ps.render_type = "OBJECT"
ps.instance_object = drop
ps.particle_size = 1.0
ps.use_rotation_instance = True
ps.rotation_mode = "VEL"
ps.use_dynamic_rotation = False
ps.effector_weights.gravity = 0.0
em.show_instancer_for_render = False
ps.normal_factor = 0.0
ps.factor_random = 0.0
for i, v in enumerate((0.4, -0.6, -9.0)):
    ps.object_align_factor[i] = v
ps.display_method = 'DOT'

# --- my eyes: a slightly handheld camera
cam_data = bpy.data.cameras.new("cam")
cam_data.lens = 32
cam = bpy.data.objects.new("Cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
rnd = random.Random(3)
ph = [rnd.uniform(0, 6.28) for _ in range(4)]
for f in range(1, N + 1):
    t = (f - 1) / FPS
    cam.location = (0.0, 0.0, 1.62 + 0.012 * math.sin(2.1 * t + ph[0]))
    tgt = Vector((0.9, 6.0, 1.4))
    d = tgt - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.rotation_euler.x += 0.006 * math.sin(1.7 * t + ph[1])
    cam.rotation_euler.z += 0.008 * math.sin(1.3 * t + ph[2])
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)


# --- make him sit in the photo: fabric weave + damp clothes, warm rim light from the lamps behind, depth of field
def fabric(mat, scale, dark):
    nt = mat.node_tree
    bs = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bs is None:
        return
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = scale
    wv.inputs["Distortion"].default_value = 2.0
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale * 0.6
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "ADD"
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], mx.inputs[0])
    nt.links.new(nz.outputs["Fac"], mx.inputs[1])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(mx.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = 0.75
    if not bs.inputs["Base Color"].is_linked:
        c = bs.inputs["Base Color"].default_value
        bs.inputs["Base Color"].default_value = (c[0] * dark, c[1] * dark, c[2] * dark, 1)
    else:                                   # textured: darken it a little (damp from the rain)
        lk = bs.inputs["Base Color"].links[0]
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type = "RGBA"
        mul.blend_type = "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0 - dark
        nt.links.new(lk.from_socket, mul.inputs[6])
        mul.inputs[7].default_value = (0.35, 0.35, 0.35, 1)
        nt.links.new(mul.outputs[2], bs.inputs["Base Color"])
for o in ch.objects:
    if o.type != "MESH":
        continue
    for m in o.data.materials:
        if m and m.use_nodes and ("polo" in m.name or "jeans" in m.name):
            fabric(m, 900 if "polo" in m.name else 700, 0.8)
for o in ch.objects:                     # the jeans' waistband poked through the shirt: push the shirt out a little
    if o.type == "MESH" and "polo" in o.name:
        dm_ = o.modifiers.new("puff", "DISPLACE")
        dm_.strength = 0.014
        dm_.mid_level = 0.0
bpy.ops.object.light_add(type="AREA", location=(0.6, 16.0, 3.4))
rim = bpy.context.object
rim.data.energy = 2500
rim.data.size = 2.0
rim.data.color = (1.0, 0.7, 0.4)
rim.rotation_euler = (math.radians(-75), 0, math.radians(180))
head = ch.rig.pose.bones["head"]
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 2.0
for f in range(1, N + 1):
    sc.frame_set(f)
    hp = ch.rig.matrix_world @ head.head
    cam.data.dof.focus_distance = (hp - cam.matrix_world.translation).length
    cam.data.dof.keyframe_insert("focus_distance", frame=f)

if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "real_test.blend"))
