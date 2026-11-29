"""The CCTV clip on the masked man's phone: an underground car park at 02:13, a man in MY jacket and watch
shoves a stranger, who falls behind a column and does not get up; the man walks closer and looks straight up
into the camera — my face.  Renders feeds/parking_raw/, then post_feed.py makes the phone-screen frames.

    ../cast/bpy.sh parking.py [--still 120]
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.append(os.path.join(HERE, "..", "shelter3"))
import cast  # noqa: E402
import anim  # noqa: E402
import mocap2 as MC  # noqa: E402
import mpfb_tools as MT  # noqa: E402
import props as P  # noqa: E402
import beats as B  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
FPS = 24
LEN = B.PHONE1 + 0.4 - B.VIDEO0
N = int(LEN * FPS) + 1
D = math.radians

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
CL = {k: MC.load(os.path.join(HERE, "..", "mocap", k + ".fbx")) for k in (
    "breathing_idle", "thinking", "cross_punch", "getting_smashed", "laying_idle", "walking_3", "looking_around")}

# ---------------------------------------------------------------- the car park
conc = P.mat("Concrete", (0.5, 0.49, 0.47), rough=0.85)
P.grime(conc, scale=1.5, dark=0.5, bump=0.04)
P.box((0, 0, -0.05), (40, 40, 0.1), conc, "floor")
P.box((0, 0, 2.85), (40, 40, 0.1), conc, "ceiling")
P.box((0, 9, 1.4), (40, 0.3, 2.8), conc, "back wall")
paint = P.mat("Bay lines", (0.85, 0.85, 0.8), rough=0.6)
for x in range(-8, 9, 3):
    P.box((x - 0.0, 4.5, 0.002), (0.1, 5.0, 0.004), paint, "bay line")
for x in (-6, -3.4, 5.2):
    for y in (2.0, 8.0):
        P.box((x, y, 1.4), (0.6, 0.6, 2.8), conc, "column")
        P.box((x, y, 0.5), (0.62, 0.62, 1.0), P.mat("Column stripe", (0.7, 0.6, 0.15), rough=0.6), "stripe")
fluo = P.emit("Tube", (0.9, 1.0, 0.95), 12)
for x in (-5, 0, 5):
    for y in (0, 5):
        P.box((x, y, 2.78), (1.3, 0.12, 0.05), fluo, "tube")
        l = P.area_light((x, y, 2.7), (x, y, 0), 60, size=1.3, size_y=0.2, color=(0.9, 1.0, 0.95), name="Tube light")


def car(x, y, col, yaw=0):
    m = P.mat("Car paint", col, rough=0.25, metal=0.6)
    g = P.mat("Car glass", (0.03, 0.04, 0.05), rough=0.05)
    t = P.mat("Tyre", (0.03, 0.03, 0.03), rough=0.8)
    parts = [P.box((x, y, 0.62), (1.8, 4.3, 0.7), m, "car body", bevel=0.18),
             P.box((x, y - 0.2, 1.18), (1.55, 2.3, 0.5), g, "car cabin", bevel=0.15)]
    for sx in (-0.82, 0.82):
        for sy in (-1.35, 1.35):
            c = P.cyl((x + sx - 0.12, y + sy, 0.34), (x + sx + 0.12, y + sy, 0.34), 0.34, t, "tyre", verts=20)
            parts.append(c)
    return parts


car(-3.0, 5.0, (0.15, 0.17, 0.2))
car(3.0, 5.0, (0.55, 0.55, 0.57))
car(6.0, 5.0, (0.35, 0.08, 0.07))

# ---------------------------------------------------------------- the two men
me = cast.spawn("me_adult", name="Attacker")
him = cast.spawn_extra("passerby", 4, quality="hero")
watch = P.mat("Watch steel", (0.85, 0.86, 0.88), rough=0.15, metal=1.0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.034, minor_radius=0.008)
wb = bpy.context.object
wb.data.materials.append(watch)
sc.frame_set(1)
bpy.context.view_layer.update()
w0 = me.bone("lowerarm_l", tail=True)
d = (w0 - me.bone("lowerarm_l")).normalized()
wb.location = w0 - d * 0.045
wb.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
MT.attach(wb, me.rig, "lowerarm_l")


def T(t):
    return int(round(t * FPS)) + 1


def play(ch, clip, t0, t1, **kw):
    f0, f1 = T(t0), T(t1)
    MC.apply(ch, CL[clip], start=f0, length=f1 - f0 + 1, step=1, in_place=True, **kw)


A = Vector((0.4, 2.3, 0))          # attacker stands with his back to the camera at first
S_ = Vector((1.15, 3.05, 0))         # the stranger faces him
PUSH = 3.2
play(me, "thinking", 0.0, PUSH - 0.4, offset=A, facing=-45)
play(me, "cross_punch", PUSH - 0.4, PUSH + 1.4, offset=A, facing=-45)
play(me, "breathing_idle", PUSH + 1.4, PUSH + 4.2, offset=A, facing=-45, loop=True)
TURN0 = PUSH + 4.2
WALK1 = TURN0 + 1.8
play(me, "walking_3", TURN0, WALK1, loop=True,
     place=lambda j: (A.lerp(Vector((0.2, 0.2, 0)), min(1.0, j / FPS / (WALK1 - TURN0))), 180))
play(me, "breathing_idle", WALK1, LEN + 0.1, offset=(0.2, 0.2, 0), facing=180, loop=True)
MC.flush(me)
play(him, "breathing_idle", 0.0, PUSH, offset=S_, facing=135, loop=True)
play(him, "getting_smashed", PUSH, PUSH + 2.3, offset=S_, facing=135)
play(him, "laying_idle", PUSH + 2.3, LEN + 0.1, offset=S_, facing=135, src_from=0.0, loop=True, speed=0.2)
MC.flush(him)

# heads: he looks up into the camera at the end
cam_pos = Vector((-1.2, -2.6, 2.6))
look = P.empty("Look")
for bn, inf in (("head", 0.8), ("neck_01", 0.4)):
    c = me.rig.pose.bones[bn].constraints.new("DAMPED_TRACK")
    c.target, c.track_axis = look, "TRACK_Z"
    c.influence = 0.0
    for tt, v in ((0, 0.0), (WALK1 + 0.4, 0.0), (WALK1 + 1.2, 1.0)):
        c.influence = v
        c.keyframe_insert("influence", frame=T(tt))
look.location = cam_pos
for f in range(1, N + 1):
    t = (f - 1) / FPS
    st = dict(t=t, seed=me.seed, worry=0.0)
    for k, v in anim.face(st).items():
        if k in me.keys:
            me._put(me.body.data.shape_keys, f'key_blocks["{k}"].value', 0, f, v)
    st = dict(t=t, seed=him.seed, worry=1.0 if t < PUSH + 1 else 0.0)
    for k, v in anim.face(st).items():
        if k in him.keys:
            v = 1.0 if (k.endswith("closure") and t > PUSH + 1.5) else v
            him._put(him.body.data.shape_keys, f'key_blocks["{k}"].value', 0, f, v)
me.flush()
him.flush()

cd = bpy.data.cameras.new("CCTV")
cd.lens = 16
cam = bpy.data.objects.new("CCTV", cd)
sc.collection.objects.link(cam)
sc.camera = cam
cam.location = cam_pos
cam.rotation_euler = (Vector((0.4, 2.6, 0.9)) - cam_pos).to_track_quat("-Z", "Y").to_euler()

w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.01, 0.01, 1)
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 6
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 400, 225
sc.render.image_settings.file_format = "PNG"
OUT = os.path.join(HERE, "feeds", "parking_raw")
os.makedirs(OUT, exist_ok=True)
if "--still" in argv:
    for f in [int(v) for v in argv[argv.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"park_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    for f in range(1, N + 1, 4):      # CCTV at 6 fps
        p = os.path.join(OUT, f"p_{f:04d}.png")
        if os.path.exists(p):
            continue
        sc.frame_set(f)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
    print("PARKING_DONE", N)
