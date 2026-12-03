"""Style test «round look» (the user's reference: flat colours, thick ink, big round heads, big white eyes,
slow puppet-like motion, warm night room by a window).  4 s, our own character (Nina) and set.
    ../cast/bpy.sh test.py --still 1,48,96      -> test/s_XXXX.png
    ../cast/bpy.sh test.py --render             -> frames/f_XXXX.png"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("studio", "cast"):
    sys.path.insert(0, os.path.join(HERE, "..", p))
bpy.ops.wm.read_factory_settings(use_empty=True)
import characters as C   # noqa: E402
import toon_look as T    # noqa: E402
import props as P        # noqa: E402

FPS, N = 24, 96
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
sc.render.resolution_x, sc.render.resolution_y = 540, 960


def mat(name, rgb, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.9
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def box(name, loc, size, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    o.data.materials.append(m)
    bpy.ops.object.transform_apply(scale=True)
    return o


def cyl(name, loc, r, h, m):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=24)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    return o


# ---------------------------------------------------------------- the room: window wall behind her (y = 1.2)
WOOD, WALL, SILL = mat("wood", (0.62, 0.38, 0.2)), mat("wall", (0.93, 0.86, 0.68)), mat("sill", (0.96, 0.94, 0.88))
for i in range(14):                                                     # floor boards (two tones)
    box(f"board{i}", (-3.5 + i * 0.5, -1, -0.01), (0.48, 6, 0.02), WOOD if i % 2 else mat("wood2", (0.56, 0.33, 0.17)))
box("wall_l", (-1.6, 1.2, 0.45), (2.0, 0.12, 0.9), WALL)                # below the window
box("wall_low", (0.0, 1.2, 0.45), (5.4, 0.12, 0.9), WALL)
box("wall_side_l", (-2.1, 1.2, 1.6), (1.2, 0.12, 3.2), WALL)
box("wall_side_r", (2.1, 1.2, 1.6), (1.2, 0.12, 3.2), WALL)
box("wall_top", (0.0, 1.2, 3.0), (3.0, 0.12, 0.8), WALL)
box("sill", (0.0, 1.05, 0.92), (3.1, 0.38, 0.06), SILL)
for k in range(7):                                                      # radiator under the window
    box(f"rad{k}", (-0.6 + k * 0.2, 1.0, 0.45), (0.14, 0.08, 0.62), SILL)
CURT = mat("curtain", (0.05, 0.38, 0.4))
for k, x in enumerate((-1.45, -1.25, 1.3, 1.5)):
    box(f"curtain{k}", (x, 1.05, 1.75), (0.22, 0.06, 2.3), CURT)
cyl("pot", (1.05, 1.0, 1.05), 0.11, 0.22, mat("pot", (0.3, 0.6, 0.72)))
P_LEAF = mat("leaf", (0.2, 0.42, 0.2))
for k in range(5):
    box(f"leaf{k}", (1.05, 1.0, 1.35), (0.04, 0.02, 0.45), P_LEAF, rot=(0, math.radians(-30 + 15 * k), 0))
# ---------------------------------------------------------------- outside: the block across the street, lit windows
FAC, FAC2 = mat("facade", (0.33, 0.18, 0.2)), mat("facade2", (0.2, 0.22, 0.36))
box("facade", (-0.4, 7.0, 3.0), (6.0, 0.4, 8.0), FAC)
box("facade2", (3.6, 6.5, 3.0), (2.0, 0.4, 8.0), FAC2)
LIT, DARK = mat("lit", (1.0, 0.82, 0.35), emit=2.5), mat("dark", (0.04, 0.05, 0.12))
for r in range(5):
    for c in range(5):
        on = (r * 7 + c * 3) % 5 not in (0, 3)
        box(f"win{r}{c}", (-2.6 + c * 1.1, 6.78, 0.9 + r * 1.15), (0.55, 0.05, 0.75), LIT if on else DARK)
w = bpy.data.worlds.new("night")
sc.world = w
w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (0.03, 0.03, 0.09, 1)

# ---------------------------------------------------------------- Nina, big round head and eyes
nina = C.spawn("nina")
rig = nina.rig
hb = rig.pose.bones["head"]
hb.scale = (1.32, 1.32, 1.32)                    # big head
for s in "lr":
    if f"eye_{s}" in rig.pose.bones:
        rig.pose.bones[f"eye_{s}"].scale = (1.25, 1.25, 1.25)

# lighter clothes read better in this look
for o in nina.objects:
    for sl in getattr(o, "material_slots", []):
        m = sl.material
        if not m or not m.use_nodes:
            continue
        n = m.name.lower()
        col = ((0.55, 0.72, 0.9) if "sweater" in n else (0.86, 0.5, 0.58) if "pants" in n else
               (0.98, 0.8, 0.66) if ("skin" in n or n.endswith((".body", ".ears", ".lips"))) else None)
        if col:
            b = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
            if b:
                for l in list(b.inputs["Base Color"].links):
                    m.node_tree.links.remove(l)
                b.inputs["Base Color"].default_value = (*col, 1)
# smaller pupils (big white eyes) and pink cheeks
for o in nina.objects:
    if o.name.startswith(("Nina pupil", "Nina glint")):
        o.scale = tuple(float(v) for v in os.environ.get("PS", "0.7,1,0.7").split(","))
for o in nina.objects:
    if o.name.startswith("Nina lid"):
        o.rotation_euler.x += math.radians(float(os.environ.get("LIDOFF", "0")))
        o.scale = tuple(float(v) for v in os.environ.get("LIDS", "1,1,1").split(","))
for o in nina.objects:
    if o.name == "Nina hair":
        o.location.z += float(os.environ.get("HAIRUP", "0"))
        o.location.y += float(os.environ.get("HAIRY", "0"))
sc.frame_set(1)
BLUSH = mat("blush", (1.0, 0.55, 0.6))
eyes = [bpy.data.objects[f"Nina eye {s_}"] for s_ in "lr"]
head_c = bpy.data.objects["Nina head"].matrix_world.translation
for k, e_ in enumerate(eyes):
    p = e_.matrix_world.translation.copy()
    out = (p - head_c)
    out.z = 0
    out.normalize()
    c = p + Vector((0, 0, -0.055)) + out * 0.02
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, location=c, segments=16, ring_count=8)
    b = bpy.context.object
    b.name = f"Nina blush {k}"
    b.scale = (1.0, 0.35, 0.65)
    b.rotation_euler = (0, 0, math.atan2(out.y, out.x) + math.pi / 2)
    b.data.materials.append(BLUSH)
    m_ = b.matrix_world.copy()
    b.parent, b.parent_type, b.parent_bone = rig, "BONE", "head"
    b.matrix_world = m_
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 32
# warm ceiling light + cool window light + soft fill
sun = bpy.data.objects.new("key", bpy.data.lights.new("key", "SUN"))
sun.data.energy, sun.data.color = 3.2, (1.0, 0.9, 0.75)
sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
sc.collection.objects.link(sun)
fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
fill.data.energy, fill.data.color = 0.6, (0.6, 0.7, 1.0)
fill.rotation_euler = (math.radians(70), 0, math.radians(160))
sc.collection.objects.link(fill)


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


for f in range(1, N + 1):
    t = (f - 1) / FPS
    sway = 0.012 * math.sin(t * 1.3)
    cam_p = Vector((0.03 * math.sin(t * 0.7), -1.75 + 0.3 * ease(t / 4), 1.1 + 0.01 * math.sin(t * 1.1)))
    talk = 0.55 + 0.4 * abs(math.sin(t * 10)) if 1.6 < t < 3.4 else 0.0
    nina.animate(f, t, (sway, 0.35, 0), 180, arms="rest", look_at=cam_p, brows="neutral",
                 talking=talk, hands="relaxed", worry=0.2)
    cam.location = cam_p
    d = Vector((0, 0.35, 1.12)) - cam_p
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
nina.flush()

T.toonify(sc, samples=8)
T.ink([o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith(("win", "board"))], 0.007)
sc.view_settings.view_transform = "Standard"
for m in bpy.data.materials:                     # eye whites and blush stay flat (no shading bands)
    if m.name.startswith(("Nina eye white", "blush")):
        nt = m.node_tree
        nt.nodes.clear()
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (1, 1, 1, 1) if "eye" in m.name else (1.0, 0.5, 0.55, 1)
        nt.links.new(em.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])

if "--mats" in sys.argv:
    for o in nina.objects:
        print("MAT", o.name, [s_.material.name for s_ in o.material_slots if s_.material])
    sys.exit(0)
if "--still" in sys.argv:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in map(int, sys.argv[sys.argv.index("--still") + 1].split(",")):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--render" in sys.argv:
    sc.render.filepath = os.path.join(HERE, "frames", "f_")
    bpy.ops.render.render(animation=True)
