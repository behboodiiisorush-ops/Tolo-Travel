"""«سروش روی تردمیل» — the user's look-alike walking on a treadmill in a small bright gym.
Real motion capture (Mixamo walking_3, in place) on the cast rig; the belt runs at the speed the feet push back.
    ../cast/bpy.sh treadmill.py --still 1,40,100   -> test/tm_XXXX.png
    ../cast/bpy.sh treadmill.py --save             -> treadmill.blend (render.py renders frames from it)
"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
import me3d, mocap
import props as P

FPS, SECS = 24, 8.0
N = int(FPS * SECS)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
DECK = 0.2                  # belt top height
FACE = 180.0                # faces -Y (towards the console end)

# ---------------------------------------------------------------- character + motion
ch = me3d.spawn()
clip = mocap.load(os.path.join(HERE, "..", "mocap", "walking_3.fbx"))
mocap.apply(ch, clip, start=1, length=N, loop=True, in_place=True, facing=FACE, offset=(0, 0.15, DECK))
dg = bpy.context.evaluated_depsgraph_get()


def shoe_min(f):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    zmin = 9
    for o in ch.parts.get("by_asset", {}).get("punkduck_comfortable_sneakers", []):
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = o.matrix_world
        zmin = min(zmin, min((mw @ v.co).z for v in me.vertices))
        ev.to_mesh_clear()
    return zmin


low = min(shoe_min(f) for f in range(1, 30, 2))
ch.rig.location.z += DECK - low + 0.004
for fc in (ch.rig.animation_data.action.fcurves if hasattr(ch.rig.animation_data.action, "fcurves") else []):
    if fc.data_path == "location" and fc.array_index == 2:
        for kp in fc.keyframe_points:
            kp.co.y += DECK - low + 0.004
            kp.handle_left.y += DECK - low + 0.004
            kp.handle_right.y += DECK - low + 0.004


def foot_speed():
    """How fast the planted foot moves backwards (m/s) = belt speed: median speed of a foot while it is
    within 1.5 cm of its lowest height."""
    rig = ch.rig
    samp = []
    for f in range(1, 50):
        sc.frame_set(f)
        samp.append({b: (rig.matrix_world @ rig.pose.bones[b].head).copy() for b in ("ball_l", "ball_r")})
    v = []
    for b in ("ball_l", "ball_r"):
        zmin = min(x[b].z for x in samp)
        for i in range(1, len(samp)):
            if samp[i][b].z < zmin + 0.015 and samp[i - 1][b].z < zmin + 0.015:
                v.append((samp[i][b].y - samp[i - 1][b].y) * FPS)
    v.sort()
    return v[len(v) // 2]


SPEED = foot_speed()
print("belt speed", round(SPEED, 2), "m/s")

# ---------------------------------------------------------------- treadmill (no brand, no text)
dark = P.mat("Treadmill dark", (0.06, 0.065, 0.07), rough=0.45)
grey = P.mat("Treadmill grey", (0.55, 0.57, 0.6), rough=0.3, metal=0.6)
P.box((0, 0.2, 0.09), (0.86, 2.0, 0.18), dark, "Deck", bevel=0.02)
for x in (-0.38, 0.38):
    P.box((x, 0.2, 0.19), (0.1, 2.0, 0.04), grey, "Side rail", bevel=0.01)
belt_m = bpy.data.materials.new("Belt")
nt = belt_m.node_tree
bs = nt.nodes["Principled BSDF"]
bs.inputs["Roughness"].default_value = 0.95
bs.inputs["Specular IOR Level"].default_value = 0.08
tc = nt.nodes.new("ShaderNodeTexCoord")
mp = nt.nodes.new("ShaderNodeMapping")
nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
wav = nt.nodes.new("ShaderNodeTexWave")
wav.wave_type = "BANDS"
wav.bands_direction = "Y"
wav.inputs["Scale"].default_value = 6.0
wav.inputs["Distortion"].default_value = 0.0
nz = nt.nodes.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 60.0
nt.links.new(mp.outputs["Vector"], wav.inputs["Vector"])
nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
mx = nt.nodes.new("ShaderNodeMix")
mx.data_type = "RGBA"
mx.inputs[6].default_value = (0.003, 0.003, 0.0035, 1)
mx.inputs[7].default_value = (0.016, 0.016, 0.018, 1)
mm = nt.nodes.new("ShaderNodeMath")
mm.operation = "MULTIPLY"
cr = nt.nodes.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].position = 0.45
cr.color_ramp.elements[1].position = 0.55
nt.links.new(wav.outputs["Fac"], cr.inputs["Fac"])
nt.links.new(cr.outputs["Color"], mm.inputs[0])
nt.links.new(nz.outputs["Fac"], mm.inputs[1])
nt.links.new(mm.outputs[0], mx.inputs[0])
nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
belt = P.plane((0, 0.2, DECK), (0.64, 1.9), belt_m, name="Belt")
# belt texture slides backwards (+Y) at SPEED
mp.inputs["Location"].default_value[1] = 0.0
mp.inputs["Location"].keyframe_insert("default_value", index=1, frame=1)
mp.inputs["Location"].default_value[1] = -SPEED * (N - 1) / FPS
mp.inputs["Location"].keyframe_insert("default_value", index=1, frame=N)
for fc in getattr(nt.animation_data.action, "fcurves", []):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
try:
    from bpy_extras import anim_utils
    for layer in nt.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"
except Exception:
    pass
# uprights, console, handrails
for x in (-0.36, 0.36):
    P.cyl((x, -0.72, 0.18), (x * 0.95, -0.92, 1.22), 0.035, grey, "Upright")
    P.cyl((x * 0.95, -0.9, 1.05), (x * 1.05, -0.35, 1.02), 0.025, grey, "Handrail")
P.box((0, -0.93, 1.26), (0.82, 0.22, 0.12), dark, "Console", rot=(math.radians(-25), 0, 0), bevel=0.02)
scr = P.mat("Screen", (0.02, 0.05, 0.08), rough=0.2, emit=(0.15, 0.45, 0.7), strength=0.6)
P.box((0, -0.91, 1.325), (0.34, 0.012, 0.09), scr, "Screen", rot=(math.radians(-25 + 90), 0, 0))
P.box((0, -0.85, 1.05), (0.5, 0.06, 0.05), grey, "Cross bar", bevel=0.01)

# ---------------------------------------------------------------- gym room
floor = P.tiles("Rubber floor", (0.13, 0.13, 0.14), (0.16, 0.16, 0.17), (0.08, 0.08, 0.085), size=1.0, rough=0.8)
P.plane((0, 0, 0), (10, 10), floor, name="Floor")
wall = P.mat("Wall", (0.86, 0.86, 0.84), rough=0.8)
P.plane((0, -3.5, 2.0), (10, 4), wall, rot=(math.radians(90), 0, 0), name="Front wall")
P.plane((-2.6, 0, 2.0), (10, 4), wall, rot=(0, math.radians(90), 0), name="Side wall")
P.plane((0, 0, 3.4), (10, 10), wall, rot=(math.radians(180), 0, 0), name="Ceiling")
# a second treadmill and a dumbbell rack in the background
for i, x in enumerate((-1.25,)):
    P.box((x, 0.2, 0.09), (0.86, 2.0, 0.18), dark, "Deck 2", bevel=0.02)
    P.plane((x, 0.2, DECK), (0.64, 1.9), belt_m, name="Belt 2")
    for s in (-0.36, 0.36):
        P.cyl((x + s, -0.72, 0.18), (x + s * 0.95, -0.92, 1.22), 0.035, grey, "Upright 2")
    P.box((x, -0.93, 1.26), (0.82, 0.22, 0.12), dark, "Console 2", rot=(math.radians(-25), 0, 0), bevel=0.02)
rack = P.mat("Rack", (0.1, 0.1, 0.11), rough=0.4, metal=0.5)
P.box((-2.3, 1.6, 0.45), (0.4, 1.6, 0.06), rack, "Rack shelf")
P.box((-2.3, 1.6, 0.85), (0.4, 1.6, 0.06), rack, "Rack shelf 2")
iron = P.mat("Iron", (0.08, 0.08, 0.085), rough=0.35, metal=0.7)
for k in range(6):
    for z in (0.53, 0.93):
        y = 0.95 + k * 0.26
        P.cyl((-2.42, y, z), (-2.18, y, z), 0.012, grey, "Bar")
        for xx in (-2.42, -2.18):
            P.cyl((xx - 0.03, y, z), (xx + 0.03, y, z), 0.045 + 0.005 * k, iron, "Plate", verts=20)
# light: big window on the side wall (soft daylight) + ceiling panels
sky = P.emit("Window light", (0.92, 0.95, 1.0), 4.0)
P.plane((-2.58, 0.3, 1.8), (3.0, 1.6), sky, rot=(0, math.radians(90), 0), name="Window")
P.area_light((-2.2, 0.3, 1.9), (0, 0.2, 1.0), 900, size=3.0, size_y=1.6, name="Window sun")
for y in (-1.5, 1.0):
    P.area_light((0.3, y, 3.35), (0.3, y, 0), 260, size=1.2, size_y=0.6, name="Ceiling panel")
P.area_light((2.5, -2.5, 2.0), (0, 0.2, 1.1), 160, size=2.0, name="Fill")
w = bpy.data.worlds.new("World")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.8, 0.82, 0.85, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.25

# ---------------------------------------------------------------- camera: 3/4 front, slow move along
bpy.ops.object.camera_add()
cam = bpy.context.object
sc.camera = cam
cam.data.lens = 32
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 4.0
KEYS = [(1, (1.9, -2.6, 1.25), (0, 0.1, 1.0)), (N * 0.55, (1.2, -2.2, 1.45), (0, 0.15, 1.15)),
        (N, (2.3, -0.4, 1.35), (0, 0.15, 1.05))]
focus = P.empty("Focus", (0, 0.15, 1.1))
cam.data.dof.focus_object = focus
for f, eye, at in KEYS:
    cam.location = eye
    cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=int(f))
    cam.keyframe_insert("rotation_euler", frame=int(f))

# ---------------------------------------------------------------- render settings
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = int(os.environ.get("SAMPLES", "48"))
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast" if "AgX - Medium High Contrast" in [
    l.name for l in []] else sc.view_settings.look
try:
    sc.eevee.use_raytracing = True
except Exception:
    pass

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(x) for x in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"tm_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "treadmill.blend"))
