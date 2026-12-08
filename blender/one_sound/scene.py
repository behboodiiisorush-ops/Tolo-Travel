"""
«فقط یک صدا» — night, 20:13, a foggy park and a library.  The «مدرسه‌ی گروگان‌ها» look: MakeHuman puppets with
face rigs (blinks, brows, lids, mouths on the real ElevenLabs lines), real Mixamo motion, POV through Arin's head
(head hidden, camera in it; fisheye in post).  The monsters: tall, pale, faceless, huge ears, long arms.

    ../cast/bpy.sh scene.py --still 40,300,...   -> test/s_XXXX.png
    ../cast/bpy.sh scene.py --save               -> os.blend (render.py renders it)
"""
import os, sys, math, random, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (os.path.join(ROOT, "puppets"), os.path.join(ROOT, "studio"), os.path.join(ROOT, "cast"),
          os.path.join(ROOT, "hostage_school"), HERE):
    sys.path.insert(0, p)
import bpy  # noqa: E402
bpy.ops.wm.read_factory_settings(use_empty=True)
from mathutils import Vector, Matrix  # noqa: E402
from captions import LINES, END  # noqa: E402
import hs_cast as HC   # noqa: E402
import puppets as PP   # noqa: E402
import characters as C  # noqa: E402
import mocap, lipsync  # noqa: E402

FPS = 24
N = int(round(END * FPS))
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
MOC = os.path.join(ROOT, "mocap")
TEX = os.path.join(HERE, "textures")
PL = {int(k): v for k, v in json.load(open(os.path.join(HERE, "voice", "placed.json"))).items()}


def L(i):            # start of line i
    return PL[i][0]


def E(i):            # end of line i
    return PL[i][1]


def fr(t):
    return int(round(t * FPS)) + 1


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def fcurves(o):
    act = o.animation_data.action
    return act.layers[0].strips[0].channelbags[0].fcurves if hasattr(act, "layers") else act.fcurves


def interp(o, kind):
    for fc in fcurves(o):
        for kp in fc.keyframe_points:
            kp.interpolation = kind


# ------------------------------------------------------------------ story beats (from the real line times)
T_PICK = E(2) + 0.1                 # Lena picks Flocke up
T_ALERT = (T_PICK + 0.4, L(3) - 0.2)  # the phone alert in my hand
T_BACK = L(6) + 0.1                 # backing away
T_RUN = L(7) - 0.1                  # «بدو!»
T_SLIP = L(8) - 0.3                 # Flocke slips out of her arms, the leash catches on the bench
T_OPEN = L(9) - 0.7                 # the guard slides the door open
T_PULL = E(9) - 0.2                 # he pulls Lena in
T_IN = T_PULL + 0.4                 # I run in
T_CLOSE = L(10) + 0.2               # door shut
T_KNEEL = L(12) - 0.4               # Lena kneels at the glass
T_WHIMPER = L(17) - 0.9             # Flocke whimpers
T_TURN = L(18) - 0.6                # Lena turns to me
T_FREEZE = E(25) + 0.1              # freeze on Lena's face
M_ARRIVE = [L(12) + 0.5, L(13) + 1.5, L(14) + 0.5, L(14) + 3.0, L(15) - 0.6, L(16) + 0.8]

# ------------------------------------------------------------------ materials + primitives
M = PP.toon_mat


def emit(name, rgb, s):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*[c ** 2.2 for c in rgb], 1)
    e.inputs["Strength"].default_value = s
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def img_mat(name, path, strength=1.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tx.outputs["Color"], e.inputs["Color"])
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def glass_mat(name="Glass", tint=(0.6, 0.7, 0.8), alpha=0.16):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.08
    gl.inputs["Color"].default_value = (*tint, 1)
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = alpha
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs[0])
    return m


def fog_mat(name, alpha=0.22, color=(0.55, 0.62, 0.72), glow=0.35):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(TEX, "fog.png"))
    tx.image.colorspace_settings.name = "Non-Color"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = alpha
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*[c ** 2.2 for c in color], 1)
    em.inputs["Strength"].default_value = glow
    mx = nt.nodes.new("ShaderNodeMixShader")
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tx.outputs["Color"], mul.inputs[0])
    nt.links.new(mul.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs[0])
    return m


def box(loc, size, m, name="Box", rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    return o


def ball(loc, r, m, name="Ball", scale=(1, 1, 1), seg_=20):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg_, ring_count=max(8, seg_ // 2))
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def rod(a, b, r, m, name="Rod", verts=12):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=max(1e-3, d.length), location=(a + b) / 2, vertices=verts)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def plane(loc, size, m, name, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    return o


def outline(o, w=0.012):
    hull = C._hull_mat()
    o.data.materials.append(hull)
    md = o.modifiers.new("Ink", "SOLIDIFY")
    md.thickness = w
    md.offset = 1.0
    md.use_flip_normals = True
    md.use_rim = False
    md.material_offset = len(o.data.materials) - 1


def light(kind, loc, energy, color, name, rot=(0, 0, 0), size=0.3, spot=None):
    bpy.ops.object.light_add(type=kind, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.energy = energy
    o.data.color = color
    if hasattr(o.data, "shadow_soft_size"):
        o.data.shadow_soft_size = size
    if spot:
        o.data.spot_size = math.radians(spot)
        o.data.spot_blend = 0.5
    return o


# ------------------------------------------------------------------ the park
rnd = random.Random(13)
grass = M("Night grass", (0.13, 0.2, 0.16), 0.04)
path_m = M("Path", (0.33, 0.34, 0.37), 0.04)
pave = M("Plaza", (0.36, 0.36, 0.38), 0.04)
trunk_m = M("Trunk", (0.16, 0.11, 0.08), 0.02)
leaf_m = M("Leaves", (0.1, 0.17, 0.15), 0.03)
metal = M("Lamp metal", (0.12, 0.13, 0.15), 0.05)
wood = M("Bench wood", (0.4, 0.27, 0.16), 0.04)
box((0, 6, -0.05), (140, 120, 0.1), grass, "Ground")
box((0, 8, 0.005), (2.6, 52, 0.02), path_m, "Path")
box((0, -16, 0.008), (18, 9, 0.02), pave, "Plaza")
ball((5.5, 27.0, -2.6), 7.0, grass, "Hill", scale=(1.3, 1.0, 0.65))
for k in range(36):
    while True:
        x, y = rnd.uniform(-26, 26), rnd.uniform(-10, 44)
        if abs(x) > 3.2 and not (abs(x) < 10 and y < -11) and (Vector((x - 5.5, y - 27, 0)).length > 7):
            break
    h = rnd.uniform(3.5, 6.0)
    rod((x, y, 0), (x, y, h * 0.55), 0.14, trunk_m, "Trunk")
    ball((x, y, h * 0.7), rnd.uniform(1.4, 2.2), leaf_m, "Crown", scale=(1, 1, rnd.uniform(1.1, 1.5)))
LAMPS = [(1.8, y) for y in (-6, 12, 30)] + [(-1.8, y) for y in (3, 21)] + [(3.4, -14.6), (-3.4, -14.6)]
for (x, y) in LAMPS:
    z = 3.6 if y > -12 else 3.4
    rod((x, y, 0), (x, y, z), 0.05, metal, "Lamp pole")
    ball((x, y, z + 0.05), 0.2, emit("Lamp bulb", (0.85, 0.92, 1.0), 9.0), "Lamp head", scale=(1, 1, 0.6))
    light("SPOT", (x, y, z - 0.05), 650 if y > -12 else 900, (0.74, 0.84, 1.0), "Lamp light", spot=100, size=0.25)
light("POINT", (5.4, 26.0, 4.6), 380, (0.7, 0.8, 1.0), "Hill lamp", size=0.2)
rod((6.2, 26.6, 1.8), (6.2, 26.6, 5.0), 0.05, metal, "Hill lamp pole")
ball((6.2, 26.6, 5.05), 0.2, emit("Lamp bulb", (0.85, 0.92, 1.0), 9.0), "Hill lamp head", scale=(1, 1, 0.6))


def bench(x, y, rz, name):
    root = bpy.data.objects.new(name, None)
    sc.collection.objects.link(root)
    parts = [box((0, 0, 0.45), (1.7, 0.42, 0.06), wood, name + " seat"),
             box((0, 0.2, 0.75), (1.7, 0.05, 0.36), wood, name + " back")]
    for sx in (-0.75, 0.75):
        parts.append(box((sx, 0, 0.22), (0.06, 0.42, 0.44), metal, name + " leg"))
    for o in parts:
        o.parent = root
    root.location = (x, y, 0)
    root.rotation_euler = (0, 0, math.radians(rz))
    return root


BENCH = Vector((1.9, -16.8, 0))
bench(BENCH.x, BENCH.y, 180, "Library bench")              # its back to the park, facing the library door
bench(-2.6, 8.0, -90, "Park bench")

# ------------------------------------------------------------------ the library
wall_m = M("Library wall", (0.5, 0.48, 0.46), 0.03)
inner_m = M("Library inner wall", (0.62, 0.6, 0.55), 0.06)
floor_m = M("Library floor", (0.3, 0.26, 0.22), 0.04)
frame_m = M("Window frame", (0.16, 0.17, 0.19), 0.04)
glass = glass_mat()
FY = -20.15                                                # the glass front
for (x0, x1, z0, z1) in ((-8, -4.6, 0, 6), (4.6, 8, 0, 6), (-4.6, -1.2, 0, 0.4), (1.2, 4.6, 0, 0.4),
                         (-4.6, 4.6, 2.6, 6), (-0.95, 0.95, 2.3, 2.6), (-1.2, -0.95, 0, 2.6), (0.95, 1.2, 0, 2.6)):
    box(((x0 + x1) / 2, FY - 0.12, (z0 + z1) / 2), (x1 - x0, 0.24, z1 - z0), wall_m, "Facade")
for (x0, x1) in ((-4.6, -1.2), (1.2, 4.6)):
    box(((x0 + x1) / 2, FY, 1.5), (x1 - x0, 0.03, 2.2), glass, "Window glass")
    for xx in (x0 + 0.04, x1 - 0.04, (x0 + x1) / 2):
        box((xx, FY, 1.5), (0.06, 0.06, 2.2), frame_m, "Window mullion")
door = box((0, FY + 0.05, 1.15), (1.9, 0.04, 2.3), glass, "Door glass")
door_frame = []
for xx in (-0.92, 0.92):
    door_frame.append(box((xx, FY + 0.05, 1.15), (0.06, 0.06, 2.3), frame_m, "Door frame"))
door_frame.append(box((0, FY + 0.05, 1.03), (1.8, 0.05, 0.06), frame_m, "Door bar"))
door_root = bpy.data.objects.new("Door slide", None)
sc.collection.objects.link(door_root)
for o in [door] + door_frame:
    o.parent = door_root
for t, x in ((0, 0), (T_OPEN, 0), (T_OPEN + 0.45, 1.9), (T_CLOSE, 1.9), (T_CLOSE + 0.4, 0)):
    door_root.location = (x, 0, 0)
    door_root.keyframe_insert("location", frame=fr(t))
plane((0, FY + 0.15, 3.05), (3.4, 0.76), img_mat("Library sign", os.path.join(TEX, "library_sign.png"), 1.6),
      "Library sign", rot=(math.radians(90), 0, math.radians(180)))
light("AREA", (0, FY + 1.2, 3.6), 60, (0.85, 0.9, 1.0), "Door light", rot=(math.radians(35), 0, 0), size=1.5)
# shell
box((-8.1, -26.3, 3.0), (0.2, 12.4, 6.0), wall_m, "Library side")
box((8.1, -26.3, 3.0), (0.2, 12.4, 6.0), wall_m, "Library side")
box((0, -32.5, 3.0), (16.4, 0.2, 6.0), wall_m, "Library back")
box((0, -26.3, 6.05), (16.4, 12.6, 0.2), wall_m, "Library roof")
box((0, -26.3, 0.02), (16, 12.2, 0.04), floor_m, "Library floor")
box((0, -26.3, 3.6), (16, 12.2, 0.08), inner_m, "Library ceiling")
for x in (-7.9, 7.9):
    box((x, -26.3, 1.8), (0.05, 12.0, 3.6), inner_m, "Inner wall")
books = img_mat("Books", os.path.join(TEX, "books.png"), 0.35)
for (x, y, rz) in ((-7.6, -24.0, 90), (-7.6, -28.5, 90), (7.6, -24.0, -90), (7.6, -28.5, -90), (-3.0, -32.2, 0),
                   (3.0, -32.2, 0), (-3.5, -27.0, 0), (3.5, -27.0, 0)):
    s = bpy.data.objects.new("Shelf", None)
    sc.collection.objects.link(s)
    b = box((0, 0, 1.1), (3.2, 0.5, 2.2), M("Shelf wood", (0.3, 0.2, 0.13), 0.03), "Shelf body")
    f = plane((0, -0.26, 1.1), (3.0, 2.0), books, "Shelf books", rot=(math.radians(90), 0, 0))
    b.parent = s
    f.parent = s
    s.location = (x, y, 0)
    s.rotation_euler = (0, 0, math.radians(rz))
for (x, y) in ((-3.2, -23.6), (3.2, -23.6)):
    box((x, y, 0.74), (1.8, 0.9, 0.06), M("Table", (0.42, 0.3, 0.2), 0.04), "Reading table")
    for sx in (-0.8, 0.8):
        for sy in (-0.38, 0.38):
            box((x + sx, y + sy, 0.37), (0.05, 0.05, 0.74), metal, "Table leg")
plane((0, -32.35, 2.9), (0.9, 0.36), img_mat("Exit sign", os.path.join(TEX, "exit_sign.png"), 2.5), "Exit sign",
      rot=(math.radians(90), 0, 0))
for (x, y) in ((-3.5, -23.0), (3.5, -23.0), (0, -27.5)):
    light("AREA", (x, y, 3.5), 70, (0.95, 0.9, 0.8), "Library light", rot=(0, 0, 0), size=2.0)

# ------------------------------------------------------------------ fog (soft cards drifting across the park)
FOG = fog_mat("Fog")
for k, (y, w) in enumerate(((5, 50), (11, 60), (17, 70), (23, 80), (31, 90), (40, 100), (-7, 40), (-11, 40),
                            (-2, 40))):
    o = plane((rnd.uniform(-3, 3), y, 2.8), (w, 6.5), FOG, "Fog card", rot=(math.radians(90), 0, 0))
    for t in (0, END):
        o.location.x = rnd.uniform(-4, 4) + (0.25 * t if k % 2 else -0.25 * t) * 0.6
        o.keyframe_insert("location", index=0, frame=fr(t))
    interp(o, "LINEAR")
for k in range(5):                                         # side cards when the camera looks along the plaza
    plane((rnd.choice((-9, 9)), -14 + k * 3.0, 2.5), (14, 6), FOG, "Fog side",
          rot=(math.radians(90), 0, math.radians(90)))

# ------------------------------------------------------------------ the cast
NC = {
    "lena": dict(fa="لنا", desc="20s, brown hair in a low bun, burgundy knit sweater, dark jeans, white sneakers",
                 gender=0.0, age=0.45, height=0.5, weight=0.42, skin=(0.93, 0.76, 0.64), hair=("bun", (0.3, 0.17, 0.1)),
                 clothes={"mindfront_knitted_sweater_02": (0.55, 0.12, 0.17),
                          "punkduck_female_tight_jeans": (0.12, 0.14, 0.24), "culturalibre_sneakers": (0.94, 0.94, 0.92)}),
    "guard": dict(fa="نگهبان", desc="50s, short grey hair, orange safety jacket, dark trousers, boots",
                  gender=1.0, age=0.7, height=0.64, weight=0.66, skin=(0.84, 0.64, 0.5), hair=("short", (0.42, 0.4, 0.38)),
                  clothes={"elvs_hooded_sweat_jacket1": (0.98, 0.45, 0.05), "elvs_male_trouser": (0.1, 0.11, 0.14),
                           "culturalibre_male_boots": (0.08, 0.07, 0.06)}),
    "e1": dict(fa="زن", desc="woman, black bob, grey cardigan", gender=0.0, age=0.6, height=0.44, weight=0.5,
               skin=(0.9, 0.7, 0.56), hair=("bob", (0.06, 0.05, 0.05)),
               clothes={"mindfront_knitted_sweater_02": (0.5, 0.5, 0.52), "toigo_wool_pants": (0.18, 0.18, 0.22),
                        "elvs_flatshoe_plain1": (0.2, 0.15, 0.1)}),
    "e2": dict(fa="مرد", desc="old man, white hair, brown jacket", gender=1.0, age=0.85, height=0.55, weight=0.6,
               skin=(0.86, 0.66, 0.52), hair=("short", (0.85, 0.85, 0.83)),
               clothes={"male_casualsuit04": (0.4, 0.28, 0.18), "culturalibre_male_boots": (0.15, 0.1, 0.08)}),
    "e3": dict(fa="پسر", desc="teen boy, black hair, blue hoodie", gender=1.0, age=0.32, height=0.5, weight=0.45,
               skin=(0.88, 0.68, 0.54), hair=("messy", (0.05, 0.04, 0.04)),
               clothes={"elvs_hooded_sweat_jacket1": (0.15, 0.3, 0.65), "punkduck_male_classic_jeans": (0.12, 0.12, 0.15),
                        "culturalibre_sneakers": (0.9, 0.9, 0.9)}),
}
MON_SKIN = (0.78, 0.79, 0.8)
for k in range(6):
    NC[f"m{k}"] = dict(fa="هیولا", desc="tall pale faceless creature, no eyes, huge ears, long arms",
                       gender=0.5, age=0.5, height=0.95 + 0.05 * (k % 2), weight=0.05, skin=MON_SKIN,
                       hair=("short", MON_SKIN), clothes={})
for k, d in NC.items():
    PP.CAST["os_" + k] = d
    C.SHEET["pp_os_" + k] = d
CH = {"arian": HC.spawn("arian")}
for k in NC:
    CH[k] = PP.spawn("os_" + k, name=k.capitalize())
MONS = [f"m{k}" for k in range(6)]

# the monsters: no face at all, a longer skull, two huge ears, longer forearms and fingers
ear_m = M("Monster ear", (0.86, 0.72, 0.72), 0.06)
for k in MONS:
    ch = CH[k]
    for o in ch.objects:
        if o.type == "MESH" and any(s in o.name.lower() for s in ("eye", "pupil", "glint", "lid", "brow", "mouth",
                                                                  "nose", "ear", "hair", "teeth", "tongue")):
            o.hide_render = True
            o.hide_viewport = True
        if o.type == "MESH" and o.name.endswith(" head"):
            mw = o.matrix_world
            inv = mw.inverted()
            c = ch.head_center
            for v in o.data.vertices:
                w = mw @ v.co
                if w.z > c.z:
                    w.z = c.z + (w.z - c.z) * 1.45
                v.co = inv @ w
    hc, R = ch.head_center, 0.13
    for s in (1, -1):
        HC._blob(f"{ch.name} big ear {s}", hc + Vector((s * R * 1.05, 0.02, R * 0.35)), (R * 0.16, R * 0.55, R * 1.15),
                 ear_m, ch.rig)
for k in MONS:
    rig = CH[k].rig
    for b in ("lowerarm_l", "lowerarm_r"):
        rig.pose.bones[b].scale = (1.0, 1.35, 1.0)
        rig.pose.bones[b].keyframe_insert("scale", frame=1)
    for b in ("hand_l", "hand_r"):
        rig.pose.bones[b].scale = (0.85, 1.5, 0.85)
        rig.pose.bones[b].keyframe_insert("scale", frame=1)

CLIP = {}


def clip(n):
    if n not in CLIP:
        CLIP[n] = mocap.load(os.path.join(MOC, n + ".fbx"))
    return CLIP[n]


def hold(who, name, t0, t1, pos, facing, **kw):
    mocap.apply(CH[who], clip(name), start=fr(t0), length=max(1, fr(t1) - fr(t0)), offset=pos, facing=facing, **kw)


def heading(a, b):
    return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))


def go(who, clipname, t0, t1, a, b, z=0.0, speed=1.0, blend=4, face=None):
    a, b = Vector(a), Vector(b)
    head = face if face is not None else heading(a, b)
    dur = t1 - t0

    def place(i):
        u = min(1.0, (i / FPS) / dur)
        u = u * u * (3 - 2 * u)
        p = a.lerp(b, u)
        return (p.x, p.y, z), head
    mocap.apply(CH[who], clip(clipname), start=fr(t0), length=fr(t1) - fr(t0), in_place=True, loop=True,
                place=place, blend=blend, speed=speed)


def turn_hold(who, name, t0, t1, pos, f0, f1, tt=0.6, **kw):
    """stand (looping clip) while turning from f0 to f1 over tt seconds"""
    def place(i):
        return (pos[0], pos[1], 0.0), f0 + (f1 - f0) * seg(t0 + i / FPS, t0, t0 + tt)
    mocap.apply(CH[who], clip(name), start=fr(t0), length=fr(t1) - fr(t0), in_place=True, place=place, loop=True, **kw)


# ---- positions
AR0, LE0 = (0.0, 0.0), (-0.9, 0.35)
AR1, LE1 = (0.0, -1.9), (-0.9, -1.5)                  # after backing away
AR2 = (-0.4, -15.6)                                  # where I stop in the plaza
LE2 = (1.05, -16.0)                                  # Lena at the bench, pulling the leash
AR_IN = (-0.35, -21.55)                              # inside, behind the glass
LE_IN = (0.55, -20.75)                               # Lena at the glass
GU_DOOR = (0.15, -20.85)
GU_IN = (-1.05, -20.95)
HILL = (5.5, 26.6)

# ---- Arin (me)
END2 = END + 0.3
hold("arian", "breathing_idle", 0.0, T_BACK, (*AR0, 0), 0, loop=True, speed=0.8)
go("arian", "walking_backwards", T_BACK, T_RUN, AR0, AR1, face=0, speed=0.7, blend=6)
go("arian", "walking", T_RUN, T_SLIP + 0.3, AR1, AR2, speed=2.3, blend=3)
hold("arian", "breathing_idle", T_SLIP + 0.3, T_IN, (*AR2, 0), heading(AR2, LE2), loop=True, blend=4)
go("arian", "walking", T_IN, T_IN + 1.1, AR2, AR_IN, speed=2.2, blend=3)
turn_hold("arian", "breathing_idle", T_IN + 1.1, END2, AR_IN, 180, 0, tt=0.7, blend=5)

# ---- Lena
hold("lena", "breathing_idle", 0.0, T_PICK, (*LE0, 0), heading(LE0, (-1.2, 1.9)), loop=True)
hold("lena", "picking_up", T_PICK, T_PICK + 2.2, (*LE0, 0), heading(LE0, (-1.2, 1.9)), src_from=0.6, speed=1.6, blend=4)
hold("lena", "pistol_walk", T_PICK + 2.2, T_BACK, (*LE0, 0), 0, loop=True, speed=0.12, blend=6)
go("lena", "walking_backwards", T_BACK, T_RUN, LE0, LE1, face=0, speed=0.7, blend=4)
go("lena", "pistol_walk", T_RUN, T_SLIP, LE1, LE2, speed=2.3, blend=3)
hold("lena", "picking_up", T_SLIP, T_PULL, (*LE2, 0), heading(LE2, BENCH), src_from=1.0, speed=0.8, blend=3)
go("lena", "walking", T_PULL, T_PULL + 1.0, LE2, LE_IN, speed=2.0, blend=3)
turn_hold("lena", "terrified", T_PULL + 1.0, T_KNEEL, LE_IN, 180, 0, tt=0.6, blend=5)
hold("lena", "kneeling_idle", T_KNEEL, T_TURN, (LE_IN[0], LE_IN[1] + 0.1, 0), 5, loop=True, blend=8)
LE_T = (0.5, -20.95)
turn_hold("lena", "breathing_idle", T_TURN, L(20) - 0.2, LE_T, 0, heading(LE_T, AR_IN), tt=0.8, blend=8)
hold("lena", "crying", L(20) - 0.2, L(22) - 0.2, (*LE_T, 0), heading(LE_T, AR_IN), blend=6)
turn_hold("lena", "breathing_idle", L(22) - 0.2, L(24) - 0.3, LE_T, heading(LE_T, AR_IN), heading(LE_T, AR_IN), blend=6)
turn_hold("lena", "breathing_idle", L(24) - 0.3, L(25) - 0.2, LE_T, heading(LE_T, AR_IN), 15, tt=0.8, blend=4)
turn_hold("lena", "breathing_idle", L(25) - 0.2, END2, LE_T, 15, heading(LE_T, AR_IN) - 10, tt=1.2, blend=4)

# ---- the guard
hold("guard", "breathing_idle", 0.0, T_OPEN, (*GU_DOOR, 0), 0, loop=True)
hold("guard", "hands_forward_gesture", T_OPEN, T_PULL + 0.2, (GU_DOOR[0], GU_DOOR[1] + 0.25, 0), 0, speed=1.3, blend=4)
go("guard", "walking", T_PULL + 0.2, T_CLOSE - 0.2, GU_DOOR, GU_IN, speed=1.3, blend=4)
hold("guard", "pistol_walk", T_CLOSE - 0.2, T_CLOSE + 0.6, (*GU_IN, 0), 0, speed=0.3, blend=3)
turn_hold("guard", "breathing_idle", T_CLOSE + 0.6, L(14) - 0.4, GU_IN, 0, 10, blend=6)
turn_hold("guard", "breathing_idle", L(14) - 0.4, L(21) - 0.4, GU_IN, 10, heading(GU_IN, AR_IN), tt=0.7, blend=6)
turn_hold("guard", "breathing_idle", L(21) - 0.4, END2, GU_IN, heading(GU_IN, AR_IN), heading(GU_IN, AR_IN), blend=6)

# ---- the people hiding inside
hold("e1", "kneeling_idle", 0.0, END2, (-2.6, -24.4, 0), 10, loop=True, speed=0.6)
hold("e2", "terrified", 0.0, END2, (2.6, -24.8, 0), -15, loop=True, speed=0.7)
hold("e3", "nervously_look_around", 0.0, END2, (-0.9, -26.2, 0), 5, loop=True, speed=0.5)

# ---- the monsters
SPOTS = [((0.4, -15.4), (-6.0, -7.0)), ((3.5, -15.9), (9.0, -8.0)), ((2.8, -18.0), (10.0, -17.5)),
         ((0.7, -17.9), (-9.0, -16.0)), ((4.1, -17.3), (11.0, -12.0)), ((1.8, -14.7), (2.0, -4.0))]
DOG = Vector((BENCH.x, BENCH.y + 0.02, 0.0))
for k, who in enumerate(MONS):
    (sx, sy), (ax, ay) = SPOTS[k]
    ta = M_ARRIVE[k]
    walk = 4.5 + 0.5 * (k % 3)
    face_dog = heading((sx, sy), DOG)
    if who == "m5":                                   # the one on the hill at the start
        hold(who, "breathing_idle", 0.0, T_IN, (*HILL, 1.85), 185, loop=True, speed=0.25)
        hold(who, "breathing_idle", T_IN, ta - walk, (ax, ay, 0), heading((ax, ay), (sx, sy)), loop=True, speed=0.25)
    else:                                             # out of sight (below the ground) until it walks out of the fog
        hold(who, "breathing_idle", 0.0, ta - walk, (ax, ay, -40), heading((ax, ay), (sx, sy)), loop=True, speed=0.25)
    go(who, "walking_2", ta - walk, ta, (ax, ay), (sx, sy), speed=0.55, blend=6)
    turn_hold(who, "breathing_idle", ta, T_WHIMPER + 0.3 + 0.15 * k, (sx, sy),
              heading((ax, ay), (sx, sy)), heading((sx, sy), (0.0, -20.2)) if k % 2 else face_dog, tt=1.5,
              speed=0.25, blend=8)
    hold(who, "zombie_idle", T_WHIMPER + 0.3 + 0.15 * k, END2, (sx, sy, 0), face_dog, loop=True, speed=0.35, blend=12)

# ------------------------------------------------------------------ Flocke (a small white fluffy dog)
fur = M("Flocke fur", (0.96, 0.95, 0.93), 0.12)
dark = M("Flocke eye", (0.02, 0.02, 0.03), 0.3)
pink = M("Flocke tongue", (0.9, 0.45, 0.5), 0.1)
dog = bpy.data.objects.new("Flocke", None)
sc.collection.objects.link(dog)
dog_head = bpy.data.objects.new("Flocke head pivot", None)
sc.collection.objects.link(dog_head)
dog_head.parent = dog
dog_head.location = (0, 0.17, 0.2)
parts = []
body = ball((0, 0, 0.17), 0.13, fur, "Flocke body", scale=(0.85, 1.35, 0.85), seg_=24)
for o in [body]:
    o.parent = dog
for (x, y) in ((-0.07, 0.11), (0.07, 0.11), (-0.07, -0.11), (0.07, -0.11)):
    leg = ball((x, y, 0.06), 0.045, fur, "Flocke leg", scale=(1, 1, 1.5), seg_=12)
    leg.parent = dog
tail = ball((0, -0.2, 0.26), 0.06, fur, "Flocke tail", scale=(0.8, 1.0, 1.2), seg_=12)
tail.parent = dog
hd = ball((0, 0.0, 0.0), 0.1, fur, "Flocke skull", scale=(1, 1.05, 0.95), seg_=24)
sn = ball((0, 0.09, -0.025), 0.05, fur, "Flocke snout", scale=(0.9, 1.1, 0.8), seg_=16)
nose = ball((0, 0.145, -0.01), 0.018, dark, "Flocke nose", seg_=10)
ears = [ball((s * 0.075, -0.01, 0.06), 0.045, fur, "Flocke ear", scale=(0.6, 0.8, 1.3), seg_=12) for s in (1, -1)]
eyes = [ball((s * 0.042, 0.075, 0.025), 0.016, dark, "Flocke eye", seg_=10) for s in (1, -1)]
glints = [ball((s * 0.045, 0.088, 0.032), 0.005, emit("Flocke glint", (1, 1, 1), 2.0), "Flocke glint", seg_=8)
          for s in (1, -1)]
for o in [hd, sn, nose] + ears + eyes + glints:
    o.parent = dog_head
for o in [body, hd, sn, tail] + ears:
    outline(o, 0.006)
leash_m = M("Leash", (0.85, 0.1, 0.12), 0.25)
leash_a = rod((0, 0, 0), (0, 0, 1), 0.008, leash_m, "Leash A")
leash_b = rod((0, 0, 0), (0, 0, 1), 0.008, leash_m, "Leash B")
BENCH_LEG = Vector((BENCH.x + 0.75, BENCH.y, 0.18))

# ------------------------------------------------------------------ the phone in my hand (the alert)
cam = bpy.data.objects.new("Cam POV", bpy.data.cameras.new("Cam POV"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_start = 0.03
cam.data.clip_end = 400
cam.data.sensor_width = 36
cam.rotation_mode = "QUATERNION"
phone = bpy.data.objects.new("Phone", None)
sc.collection.objects.link(phone)
phone.parent = cam
pb = box((0, 0, 0), (0.075, 0.155, 0.009), M("Phone body", (0.04, 0.04, 0.05), 0.05), "Phone body")
ps = plane((0, 0, 0.0052), (0.068, 0.142), img_mat("Phone alert", os.path.join(TEX, "phone_alert.png"), 1.2),
           "Phone screen")
handm = M("My hand", (0.86, 0.64, 0.48), 0.12)
for o in (pb, ps):
    o.parent = phone
outline(pb, 0.003)
a0, a1 = T_ALERT
for t, y, vis in ((0, -0.4, False), (a0, -0.4, True), (a0 + 0.35, 0.0, True), (a1 - 0.35, 0.0, True),
                  (a1, -0.4, True), (a1 + 0.05, -0.4, False)):
    phone.location = (0.012, -0.045 + y, -0.24)
    phone.rotation_euler = (math.radians(8), 0, math.radians(-2))
    s = 1.0 if vis else 0.001
    phone.scale = (s, s, s)
    phone.keyframe_insert("location", frame=fr(t))
    phone.keyframe_insert("rotation_euler", frame=fr(t))
    phone.keyframe_insert("scale", frame=fr(t))

# ------------------------------------------------------------------ hide my head: the camera sits there
ar = CH["arian"]
arig = ar.rig
hb = arig.pose.bones["head"]
hb.scale = (0.001, 0.001, 0.001)
hb.keyframe_insert("scale", frame=1)
nb = arig.pose.bones["neck_01"]
nb.scale = (0.2, 0.2, 0.2)
nb.keyframe_insert("scale", frame=1)
for o in ar.objects:                                       # POV: my own body never gets in the way of the lens
    if o.type == "MESH":
        o.hide_render = True


def head_of(who, dz=0.1):
    rig = CH[who].rig
    return lambda: (rig.matrix_world @ rig.pose.bones["head"].matrix).translation + Vector((0, 0, dz))


def bone_pt(who, bone, off=(0, 0, 0)):
    rig = CH[who].rig
    return lambda: (rig.matrix_world @ rig.pose.bones[bone].matrix) @ Vector(off)


DOG_PT = lambda: dog.matrix_world.translation + Vector((0, 0, 0.18))   # noqa: E731
LIB_DOOR = Vector((0, -20.2, 1.4))
MON_CROWD = Vector((2.0, -16.6, 1.6))
LOOK = [
    (0.0, head_of("lena"), 0.0),
    (0.4, DOG_PT, 0.5),                        # «فلوکه، هیس!»
    (L(2) - 0.1, head_of("lena"), 0.5),        # «لنا، همین الان بغلش کن.»
    (T_PICK + 0.2, DOG_PT, 0.6),
    (T_ALERT[0], Vector((0.3, 12, 1.2)), 0.5),  # the phone comes up (it hangs in front of me)
    (L(3) - 0.2, head_of("lena"), 0.4),        # «آرین، اون بالا یکی وایساده.»
    (L(3) + 0.9, head_of("m5", 0.25), 1.0),    # the faceless thing on the hill
    (L(5) + 0.3, head_of("lena"), 0.6),
    (L(6) + 0.6, head_of("m5", 0.25), 0.7),
    (T_RUN + 0.1, LIB_DOOR, 0.45),             # run!
    (T_SLIP - 0.1, DOG_PT, 0.35),              # Flocke drops, the leash catches
    (T_OPEN, head_of("guard"), 0.4),           # «سریع بیا تو!»
    (T_IN + 0.2, LIB_DOOR + Vector((0, -2, 0)), 0.4),
    (T_IN + 1.0, Vector((1.4, -16.8, 0.5)), 0.6),   # turned round: the bench through the glass
    (L(11) - 0.1, head_of("lena"), 0.5),       # «اون هنوز بیرونه!»
    (L(12) + 0.2, DOG_PT, 0.6),
    (L(13) + 1.6, DOG_PT, 0.6),
    (L(14) - 0.2, head_of("guard"), 0.6),      # the rule
    (L(14) + 3.4, MON_CROWD, 0.8),
    (L(15) - 0.1, MON_CROWD + Vector((0, 0.5, 0.2)), 0.6),   # «دقیقاً کنارشن!»
    (L(16) - 0.2, head_of("lena"), 0.6),
    (L(16) + 2.4, DOG_PT, 0.6),
    (T_WHIMPER - 0.4, DOG_PT, 0.3),            # the whimper
    (L(17), MON_CROWD + Vector((0, 0, 0.4)), 0.4),  # «اونا شنیدنش!»
    (L(18) - 0.3, head_of("lena"), 0.6),       # «باید بریم بیاریمش!»
    (L(21) - 0.3, head_of("guard"), 0.6),
    (L(22) - 0.2, head_of("lena"), 0.5),
    (L(23) - 0.1, MON_CROWD, 0.6),
    (L(24) - 0.1, DOG_PT, 0.6),                # «داره به ما نگاه می‌کنه.»
    (L(25) - 0.2, head_of("guard"), 0.6),
    (L(25) + 2.4, head_of("lena", 0.07), 0.8),   # her face — the freeze
]
ZOOM = [(0.0, 17.0), (L(3) + 0.9, 17.0), (L(3) + 2.6, 30.0), (L(5) + 0.3, 30.0), (L(5) + 0.9, 17.0),
        (L(25) + 2.4, 17.0), (END, 24.0)]


def lens_at(t):
    for (a, la), (b, lb) in zip(ZOOM, ZOOM[1:]):
        if a <= t <= b:
            return la + (lb - la) * seg(t, a, b)
    return ZOOM[-1][1]


def shake(t):
    a = 0.0
    if T_RUN <= t < T_IN + 1.2:
        a = 0.03
    elif t >= L(15) - 0.5:
        a = 0.006
    return a


# ------------------------------------------------------------------ one pass over the frames: dog, leash, camera
rq = random.Random(7)
eye_s = d_prev = None
EYE = {}
DOG_FLOOR = Vector((BENCH.x - 0.1, BENCH.y + 0.05, 0.0))
for f in range(1, N + 1):
    t = (f - 1) / FPS
    sc.frame_set(f)
    # Flocke
    lh = bone_pt("lena", "hand_l")()
    rh = bone_pt("lena", "hand_r")()
    if t < T_PICK + 0.9:                                   # on the ground, barking, then lifted
        lr = CH["lena"].rig.matrix_world.translation
        p = Vector((-1.2, 1.9, 0.0))
        rz = math.radians(160)
        if t > T_PICK + 0.5:
            p = p.lerp((lh + rh) / 2 + Vector((0, 0, -0.12)), seg(t, T_PICK + 0.5, T_PICK + 0.9))
        bark = 0.06 * max(0.0, math.sin(t * 18)) if t < 0.7 else 0.0
        pitch = -bark * 4
    elif t < T_SLIP:                                       # in her arms
        p = (lh + rh) / 2 + Vector((0, 0, -0.12))
        rz = CH["lena"].rig.rotation_euler.z + math.pi
        pitch = 0.0
    else:                                                  # out of her arms, under the bench
        q0 = (lh + rh) / 2 + Vector((0, 0, -0.12)) if t < T_SLIP + 0.05 else None
        u = seg(t, T_SLIP, T_SLIP + 0.5)
        start = Vector((LE2[0], LE2[1], 0.9))
        p = start.lerp(DOG_FLOOR, u) + Vector((0, 0, 0.35 * math.sin(math.pi * u)))
        rz = math.radians(0)                               # facing the library (+y is the park, so 0 = towards +y)
        rz = math.radians(180) if t > L(24) - 0.5 else math.radians(160)
        pitch = 0.0
    shiver = 0.0
    if t > T_SLIP + 0.6:
        shiver = 0.012 + (0.02 if T_WHIMPER < t < T_WHIMPER + 1.2 else 0.0)
    dog.location = p + Vector((shiver * math.sin(70 * t), 0, 0))
    dog.rotation_euler = (pitch, 0, rz + shiver * 3 * math.sin(53 * t))
    sq = 0.85 if t > T_SLIP + 0.6 else 1.0                 # curled up small
    dog.scale = (1, 1, sq)
    dog.keyframe_insert("location", frame=f)
    dog.keyframe_insert("rotation_euler", frame=f)
    dog.keyframe_insert("scale", frame=f)
    dog_head.rotation_euler = (-0.25 * (1 - sq) * 4 + (0.3 if T_WHIMPER < t < T_WHIMPER + 1.0 else 0.0), 0,
                               0.15 * math.sin(t * 1.3))
    dog_head.keyframe_insert("rotation_euler", frame=f)
    # leash: collar -> Lena's left hand; after the slip collar -> bench leg -> her hand / the ground
    bpy.context.view_layer.update()
    collar = dog.matrix_world @ Vector((0, 0.12, 0.2))
    if t < T_SLIP + 0.3:
        a1, b1, a2, b2 = collar, lh, lh, lh
    elif t < T_PULL:
        a1, b1, a2, b2 = collar, BENCH_LEG, BENCH_LEG, lh
    else:
        a1, b1 = collar, BENCH_LEG
        a2, b2 = BENCH_LEG, BENCH_LEG + Vector((-0.6, 0.5, -0.17))
    for o, a, b in ((leash_a, a1, b1), (leash_b, a2, b2)):
        d = b - a
        o.location = (a + b) / 2
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d) if d.length > 1e-4 else o.rotation_quaternion
        o.scale = (1, 1, max(1e-3, d.length))
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_quaternion", frame=f)
        o.keyframe_insert("scale", frame=f)
    # camera = my head
    hw = (arig.matrix_world @ hb.matrix).translation
    k = max(i for i, l in enumerate(LOOK) if l[0] <= t)

    def target(i):
        v = LOOK[i][1]
        return v() if callable(v) else v
    eye = hw + Vector((0, 0, 0.1))
    d1 = target(k) - eye
    fwd = Vector((d1.x, d1.y, 0)).normalized()
    eye = eye + fwd * (0.1 + 0.12 * max(0.0, -d1.normalized().z))
    eye_s = eye if eye_s is None else eye_s.lerp(eye, 0.45)
    d1 = (target(k) - eye_s).normalized()
    if k > 0:
        d0 = (target(k - 1) - eye_s).normalized()
        d = d0.lerp(d1, seg(t, LOOK[k][0], LOOK[k][0] + LOOK[k][2])).normalized()
    else:
        d = d1
    d_prev = d if d_prev is None else d_prev.lerp(d, 0.5).normalized()
    dz = max(min(d_prev.z, 0.6), -0.6)
    hz = Vector((d_prev.x, d_prev.y, 0)).normalized() * math.sqrt(1 - dz * dz)
    q = Vector((hz.x, hz.y, dz)).to_track_quat("-Z", "Y")
    a = shake(t)
    q.rotate(Matrix.Rotation(a * math.sin(31 * t) + 0.0015 * rq.uniform(-1, 1), 4, "X"))
    q.rotate(Matrix.Rotation(a * 0.7 * math.sin(23 * t + 1.3), 4, "Z"))
    if t >= T_FREEZE:                                      # the freeze: hold the last view
        q = cam.rotation_quaternion.copy()
        eye_s = cam.location.copy()
    cam.location = eye_s
    cam.rotation_quaternion = q
    cam.data.lens = lens_at(t)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
    EYE[f] = eye_s.copy()
for o in (cam, dog, dog_head, leash_a, leash_b):
    interp(o, "LINEAR")

# ------------------------------------------------------------------ faces: blinks, brows, lids, mouths, eyes
LS = lipsync.Voices(fps=FPS)
SPK = {"Lena": "lena", "Guard": "guard"}
for i, (a, b, who, text, _tag) in enumerate(LINES, 1):
    if who in SPK:
        LS.add(SPK[who], os.path.join(HERE, "voice", f"l{i:02d}.wav"), PL[i][0])


def look_target(who, f, t):
    me = EYE[f]
    if who == "lena":
        if t < T_PICK + 0.6:
            return DOG_PT()
        if L(3) - 0.3 < t < L(5):
            return head_of("m5")()
        if T_SLIP - 0.2 < t < T_PULL:
            return DOG_PT()
        if T_KNEEL - 1.5 < t < T_TURN or (L(24) - 0.3 < t < L(25) - 0.2):
            return DOG_PT()
        return me
    if who == "guard":
        if T_CLOSE < t < L(14) - 0.4:
            return Vector((1.6, -16.5, 0.8))
        return me
    if who in ("e1", "e2", "e3"):
        return LIB_DOOR + Vector((0.5, 0, -0.3)) if t > T_CLOSE else me
    return None


for who in ("lena", "guard", "e1", "e2", "e3"):
    ch = CH[who]
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        lv = LS.level(who, t) if who in SPK.values() else 0.0
        st = dict(t=t, seed=ch.seed, talking=lv if lv > 0.03 else False, worry=0.7)
        la = look_target(who, f, t)
        if la is not None:
            st["look_at"] = la
        if who == "lena":
            st["brows"] = "worried"
            if t > T_SLIP:
                st["mouth"] = {"frown": 0.6} if lv < 0.03 else {}
            if t > L(18) - 0.5:
                st["worry"] = 1.0
        elif who == "guard":
            st["brows"] = "angry" if t > T_CLOSE else "worried"
        else:
            st["brows"] = "worried"
            st["mouth"] = {"frown": 0.4}
        ch.face_pose(f, t, st)
    ch.flush()
sc.frame_set(1)
for who, ch in CH.items():
    HC.finish(ch, outline=0.0016 if who == "arian" else (0.006 if who in MONS else 0.004), smile=0,
              keep_head=(who == "arian" or who in MONS))

# ------------------------------------------------------------------ render
world = bpy.data.worlds.new("Night")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.012, 0.017, 0.032, 1)
bg.inputs["Strength"].default_value = 1.0
moon = light("SUN", (0, 0, 10), 0.35, (0.55, 0.65, 0.95), "Moon", rot=(math.radians(55), 0, math.radians(30)), size=0.5)
sc.render.engine = "CYCLES"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.transparent_max_bounces = 24
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = float(os.environ.get("EXPO", "0.6"))
sc.render.resolution_x, sc.render.resolution_y = 720, 1280

args = sys.argv
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "os.blend"))
