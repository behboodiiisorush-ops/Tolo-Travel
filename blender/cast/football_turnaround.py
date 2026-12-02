"""Turnaround sheet for «ستاره‌های کوچه»: every kid from 4 directions (front, 3/4, side, back) with the ball,
plus the ball itself from several angles.   bpy.sh football_turnaround.py -> sheets_football/turn_*.png, ball_*.png
"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "studio"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import football_people as FP, props as P, toon_look as TL

OUT = os.path.join(HERE, "sheets_football")
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene


def football(loc, r=0.11, name="ball"):
    """White ball with 12 black pentagon patches (icosahedron directions) and dark seams."""
    white = P.mat("Ball white", (0.96, 0.96, 0.94), 0.35)
    black = P.mat("Ball black", (0.05, 0.05, 0.06), 0.35)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24)
    b = bpy.context.object
    b.name = name
    b.data.materials.append(white)
    bpy.ops.object.shade_smooth()
    phi = (1 + 5 ** 0.5) / 2
    dirs = []
    for a, c in ((1, phi), (-1, phi), (1, -phi), (-1, -phi)):
        dirs += [Vector((0, a, c)), Vector((a, c, 0)), Vector((c, 0, a))]
    for i, d in enumerate(dirs):
        d.normalize()
        bpy.ops.mesh.primitive_cylinder_add(vertices=5, radius=r * 0.36, depth=r * 0.06,
                                            location=Vector(loc) + d * r * 0.985,
                                            rotation=d.to_track_quat("Z", "Y").to_euler())
        p = bpy.context.object
        p.name = f"{name} patch{i}"
        p.data.materials.append(black)
        p.parent = b
        p.matrix_parent_inverse = b.matrix_world.inverted()
    return b


keys = ["arman", "omid", "reza", "nasser"]
chars, balls = [], []
for i, k in enumerate(keys):
    x = i * 10.0
    ch = FP.spawn(k, "kid")
    ch.animate(1, 0.0, (x, 0, 0), 180, arms="rest", worry=0.0)
    ch.flush()
    chars.append(ch)
    s = ch.look["h"] / 1.7
    balls.append(football((x - 0.22 * s, -0.25 * s, 0.11), name=f"ball{i}"))
big = football((100, 0, 0.6), r=0.6, name="hero ball")
P.plane((0, 0, 0), (400, 400), P.mat("Grass", (0.22, 0.55, 0.2), 0.9), name="grass")
TL.toonify(sc, samples=32)
TL.ink([o for ch in chars for o in ch.objects] + balls + [big] + [c for b in balls + [big] for c in b.children],
       thickness=0.007)
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sc.collection.objects.link(sun)
sun.data.energy = 4.0
sun.rotation_euler = (math.radians(45), math.radians(-10), math.radians(-30))
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.75, 1.0, 1)
cam = bpy.data.objects.new("C", bpy.data.cameras.new("C"))
sc.collection.objects.link(cam)
sc.camera = cam
sc.frame_set(1)


def look(cam, loc, tgt):
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


# 1) turnarounds: 4 views per character
sc.render.resolution_x, sc.render.resolution_y = 450, 800
cam.data.lens = 50
VIEWS = [("front", 0), ("three_quarter", 40), ("side", 90), ("back", 180)]
ONLY = os.environ.get("ONLY", "")
for i, ch in enumerate(chars if ONLY in ("", "turn") else []):
    x = i * 10.0
    hh = ch.look["h"] * 0.55
    for tag, yaw in VIEWS:
        a = math.radians(yaw)
        d = 4.2 * ch.look["h"] / 1.45
        look(cam, (x + math.sin(a) * d, -math.cos(a) * d, hh + 0.25), (x, 0, hh))
        sc.render.filepath = os.path.join(OUT, f"turn_{ch.key}_{tag}.png")
        bpy.ops.render.render(write_still=True)
# 2) the ball from several directions: front, low angle from the grass, top, and the "super shot" close-up
sc.render.resolution_x, sc.render.resolution_y = 500, 500
for tag, loc, lens in [] if ONLY not in ("", "ball") else (("front", (100, -3.2, 0.6), 50), ("low", (101.6, -2.4, 0.05), 35),
                       ("top", (100.01, -0.6, 3.3), 50), ("close", (100.5, -1.25, 1.05), 30)):
    cam.data.lens = lens
    look(cam, loc, (100, 0, 0.6))
    sc.render.filepath = os.path.join(OUT, f"ball_{tag}.png")
    bpy.ops.render.render(write_still=True)
# 3) hand close-ups (Arman's right hand, Reza's glove)
sc.render.resolution_x, sc.render.resolution_y = 500, 500
cam.data.lens = 85
for i, sd in ((0, "r"), (2, "r")) if ONLY in ("", "hands") else ():
    ch = chars[i]
    hp = ch.rig.matrix_world @ ch.rig.pose.bones[f"hand_{sd}"].head
    for tag, off in (("front", (-0.1, -0.7, 0.05)), ("out", (-0.7, -0.15, 0.05)), ("in", (0.55, -0.35, 0.1))):
        look(cam, (hp.x + off[0], hp.y + off[1], hp.z + off[2]), (hp.x, hp.y, hp.z - 0.06))
        sc.render.filepath = os.path.join(OUT, f"hand_{ch.key}_{tag}.png")
        bpy.ops.render.render(write_still=True)
print("TURN_DONE")
