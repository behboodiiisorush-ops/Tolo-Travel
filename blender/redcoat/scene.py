"""«مرد کاپشن قرمز» (lines.py): POV through «من», in the «سایه‌ها» look (wagon puppets, Cycles toon, fisheye in post).
Six places built side by side along x; the camera cuts between them:
  airport gate (x 0) · café (x 60) · street (x 120) · hotel front (x 180) · [phone screen: post] · hotel corridor (x 240)
The man in the red jacket: walks past me at the gate; sits opposite in the café looking at his phone; in the street he
is ONLY in the shop window (camera rays cannot see him, reflections can); later a photo of me from behind (--photo).
    ../cast/bpy.sh scene.py --still 100,300     -> test/s_XXXX.png
    ../cast/bpy.sh scene.py --save              -> redcoat.blend   (render.py renders from it)
    ../cast/bpy.sh scene.py --photo             -> out/photo.png   (the picture that appears in my gallery)
"""
import bpy, sys, os, math, random, json, time
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
for p in (HERE, os.path.join(ROOT, "hostage_school"), os.path.join(ROOT, "hostage_school", "ep3"),
          os.path.join(ROOT, "cast"), os.path.join(ROOT, "studio"), os.path.join(ROOT, "puppets")):
    sys.path.insert(0, p)
bpy.ops.wm.read_factory_settings(use_empty=True)
import hs_cast as HC      # noqa: E402
import puppets as PP      # noqa: E402
import characters as C    # noqa: E402
import mocap              # noqa: E402
import props as P         # noqa: E402
import cast               # noqa: E402
from lines import LINES, END, FPS, fr, T_AIR, T_CAFE, T_STREET, T_HOTEL, T_PHONE, T_HALL  # noqa: E402

cast.STYLE = cast.CARTOON
N = int(END * FPS)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
MOC = os.path.join(ROOT, "mocap")
rnd = random.Random(3)
_T0 = time.time()
AX, CX, SX, HX, KX = 0.0, 60.0, 120.0, 180.0, 240.0       # the places


def stamp(w):
    print(f"[{(time.time() - _T0) / 60:5.1f} min] {w}", flush=True)


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def fcurves(o):
    ad = o.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "layers") and act.layers:
        return [fc for st in act.layers[0].strips for cb in st.channelbags for fc in cb.fcurves]
    return list(act.fcurves)


def interp(o, kind):
    for fc in fcurves(o):
        for kp in fc.keyframe_points:
            kp.interpolation = kind


def visible(o, keys):
    for t, v in keys:
        o.hide_render = not v
        o.keyframe_insert("hide_render", frame=max(1, fr(t)))
    interp(o, "CONSTANT")


_M = {}


def M(name, rgb, glow=0.12):
    if name not in _M:
        _M[name] = PP.toon_mat("set " + name, rgb, glow)
    return _M[name]


def box(loc, size, rgb, name="Set", glow=0.1, rot=(0, 0, 0)):
    return P.box(loc, size, M(name, rgb, glow) if isinstance(rgb, tuple) else rgb, name, rot=rot)


def emit_mat(name, rgb, strength, image=None):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*rgb, 1)
    e.inputs["Strength"].default_value = strength
    if image:
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(image)
        nt.links.new(tx.outputs["Color"], e.inputs["Color"])
    nt.links.new(e.outputs[0], o.inputs[0])
    return m, e


def glass_mat(name, tint=(0.55, 0.62, 0.7), mirror=0.55):
    """shop glass: dark, see-through a little, and a clear mirror (the reflection is the whole point)"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    g = nt.nodes.new("ShaderNodeBsdfGlossy")
    g.inputs["Roughness"].default_value = 0.02
    g.inputs["Color"].default_value = (*tint, 1)
    d = nt.nodes.new("ShaderNodeBsdfDiffuse")
    d.inputs["Color"].default_value = (0.03, 0.035, 0.05, 1)
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = mirror
    nt.links.new(d.outputs[0], mx.inputs[1])
    nt.links.new(g.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs[0])
    return m


TEX = os.path.join(HERE, "tex")                  # made by tex.py (system python, Pillow): run it first


def text_png(name, *a, **k):
    return os.path.join(TEX, name + ".png")


def phone_png(name, *a, **k):
    return os.path.join(TEX, name + ".png")


def plane(loc, size, mat, rot=(0, 0, 0), name="Plane"):
    bpy.ops.mesh.primitive_plane_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, 1)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat)
    return o


def point(loc, energy, col=(1.0, 0.85, 0.65), r=0.3, name="Lamp"):
    lt = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT"))
    sc.collection.objects.link(lt)
    lt.location = loc
    lt.data.energy, lt.data.color, lt.data.shadow_soft_size = energy, col, r
    return lt


# ================================================================== the places
# --- airport gate (x 0): rows of seats, a glass wall onto the apron, the gate desk
box((AX, 0, -0.05), (30, 30, 0.1), (0.78, 0.78, 0.8), "Gate floor", 0.14)
box((AX, 0, 4.0), (30, 30, 0.1), (0.92, 0.92, 0.94), "Gate ceiling", 0.3)
sky_m, _ = emit_mat("Apron sky", (0.62, 0.78, 0.95), 1.4)
plane((AX, 9.0, 2.0), (30, 4.0), sky_m, rot=(math.pi / 2, 0, 0), name="Glass wall view")
for x in range(-14, 15, 3):
    box((AX + x, 8.95, 2.0), (0.12, 0.12, 4.0), (0.3, 0.32, 0.36), "Mullion")
box((AX, 8.95, 0.25), (30, 0.12, 0.5), (0.3, 0.32, 0.36), "Mullion")
box((AX + 6, 18, 1.2), (14, 1, 2.4), (0.78, 0.8, 0.82), "Plane body far", 0.25)     # a plane outside, white
for row_y in (-1.0, 2.4):                                                         # seat rows (blue)
    for i in range(12):
        x = AX - 6 + i * 0.62
        box((x, row_y, 0.42), (0.52, 0.5, 0.08), (0.18, 0.32, 0.7), "Seat", 0.12)
        box((x, row_y + (0.24 if row_y < 0 else -0.24), 0.68), (0.52, 0.06, 0.5), (0.18, 0.32, 0.7), "Seat back", 0.12)
    box((AX - 2.6, row_y, 0.2), (7.6, 0.08, 0.06), (0.4, 0.4, 0.44), "Seat rail")
box((AX + 4.0, 6.0, 0.55), (2.4, 0.7, 1.1), (0.25, 0.3, 0.42), "Gate desk", 0.12)
gm, _ = emit_mat("Gate sign", (1, 1, 1), 1.6, text_png("gate", "گیت ۱۲", bg=(250, 200, 40), fg=(20, 20, 20)))
plane((AX + 4.0, 5.63, 2.4), (1.5, 0.5), gm, rot=(math.pi / 2, 0, 0), name="Gate sign")
for x in (-6, 0, 6):
    point((AX + x, 1.0, 3.6), 400, (1.0, 0.95, 0.88), 1.0, "Gate light")
# --- café (x 60): small round tables, a counter, warm lamps, a window onto the street
box((CX, 0, -0.05), (20, 20, 0.1), (0.55, 0.38, 0.24), "Cafe floor", 0.12)
box((CX, 6.0, 1.6), (20, 0.2, 3.2), (0.86, 0.78, 0.62), "Cafe wall", 0.14)
box((CX - 6.0, 0, 1.6), (0.2, 20, 3.2), (0.86, 0.78, 0.62), "Cafe wall", 0.14)
box((CX + 4.0, 0, 1.6), (0.2, 20, 3.2), (0.86, 0.78, 0.62), "Cafe wall", 0.14)
box((CX, 0, 3.25), (20, 20, 0.1), (0.4, 0.3, 0.22), "Cafe ceiling", 0.1)
win_m, _ = emit_mat("Cafe window", (0.95, 0.75, 0.5), 0.9)
plane((CX - 1.0, 5.88, 1.6), (4.0, 1.6), win_m, rot=(math.pi / 2, 0, 0), name="Cafe window")
box((CX + 2.6, 3.2, 0.55), (0.7, 3.2, 1.1), (0.35, 0.22, 0.14), "Counter", 0.12)
for (tx, ty) in ((0.0, 0.6), (0.0, 2.2), (-2.2, 1.4), (-2.4, 3.8), (1.4, 4.4)):
    P.cyl((CX + tx, ty, 0), (CX + tx, ty, 0.74), 0.05, M("table leg", (0.15, 0.15, 0.16)), "Table leg")
    P.cyl((CX + tx, ty, 0.74), (CX + tx, ty, 0.77), 0.42, M("table top", (0.92, 0.9, 0.86), 0.2), "Table top")
for x in (-2, 0.5, 2.5):
    P.cyl((CX + x, 2.2, 3.2), (CX + x, 2.2, 2.6), 0.01, M("cord", (0.1, 0.1, 0.1)), "Lamp cord")
    P.sphere((CX + x, 2.2, 2.55), 0.14, M("bulb", (1.0, 0.85, 0.55), 3.0), "Cafe bulb")
    point((CX + x, 2.2, 2.4), 90, (1.0, 0.78, 0.5), 0.2, "Cafe lamp")
cup = P.cyl((CX + 0.15, 0.45, 0.77), (CX + 0.15, 0.45, 0.87), 0.04, M("cup", (0.95, 0.95, 0.95), 0.3), "My cup")
# --- street (x 120): a sidewalk along +y, shop fronts at +x with big glass windows, the road at -x
box((SX, 10, -0.05), (24, 70, 0.1), (0.3, 0.3, 0.33), "Road", 0.08)
box((SX + 1.0, 10, 0.06), (4.0, 70, 0.12), (0.56, 0.55, 0.55), "Sidewalk", 0.12)
SHOP_X = SX + 3.0
GLASS = glass_mat("Shop glass", mirror=0.72)
for k, y0 in enumerate(range(-20, 42, 6)):
    col = [(0.62, 0.32, 0.25), (0.3, 0.42, 0.55), (0.55, 0.5, 0.3), (0.35, 0.5, 0.38)][k % 4]
    box((SHOP_X + 0.6, y0 + 3, 2.5), (1.0, 6, 5.0), col, "Shop front", 0.12)
    box((SHOP_X + 0.05, y0 + 3, 2.9), (0.12, 5.8, 0.4), (0.15, 0.15, 0.17), "Shop sign band", 0.1)
    box((SHOP_X + 0.02, y0 + 3, 0.3), (0.1, 5.8, 0.6), (0.2, 0.2, 0.22), "Shop base")
    g = plane((SHOP_X + 0.03, y0 + 3, 1.6), (5.2, 2.0), GLASS, rot=(math.pi / 2, 0, -math.pi / 2), name="Shop window")
for y in range(-18, 42, 12):
    P.cyl((SX - 0.8, y, 0), (SX - 0.8, y, 4.2), 0.06, M("pole", (0.2, 0.2, 0.22)), "Street pole")
    box((SX - 0.55, y, 4.2), (0.6, 0.25, 0.12), (1.0, 0.86, 0.6), "Street lamp head", 2.0)
    point((SX - 0.4, y, 4.0), 500, (1.0, 0.8, 0.55), 0.3, "Street lamp")
box((SX - 8, 10, 4), (0.5, 70, 8), (0.25, 0.26, 0.33), "Far side", 0.1)
# --- hotel front (x 180): the entrance with a canopy, a grey car parked at the curb
box((HX, 5, -0.05), (30, 30, 0.1), (0.32, 0.32, 0.35), "Hotel road", 0.08)
box((HX + 2, 5, 0.06), (5, 30, 0.12), (0.58, 0.56, 0.54), "Hotel walk", 0.12)
box((HX + 6.0, 5, 6), (2, 30, 12), (0.78, 0.7, 0.58), "Hotel wall", 0.14)
hm, _ = emit_mat("Hotel doors", (1.0, 0.85, 0.6), 1.5)
plane((HX + 4.95, 8.0, 1.3), (2.6, 2.6), hm, rot=(math.pi / 2, 0, -math.pi / 2), name="Hotel doors")
box((HX + 3.8, 8.0, 3.0), (2.4, 4.0, 0.15), (0.2, 0.2, 0.25), "Canopy", 0.1)
hs, _ = emit_mat("Hotel sign", (1, 1, 1), 1.8, text_png("hotel", "هتل", bg=(30, 30, 40), fg=(255, 210, 120)))
plane((HX + 4.95, 8.0, 3.6), (1.6, 0.55), hs, rot=(math.pi / 2, 0, -math.pi / 2), name="Hotel sign")
point((HX + 3.6, 8.0, 2.8), 250, (1.0, 0.8, 0.55), 0.5, "Canopy light")
CAR = Vector((HX - 0.6, 5.2, 0))
GREY = (0.48, 0.5, 0.53)
car = [box(CAR + Vector((0, 0, 0.62)), (1.8, 4.3, 0.7), GREY, "Car body", 0.16),
       box(CAR + Vector((0, -0.2, 1.2)), (1.6, 2.2, 0.55), GREY, "Car cabin", 0.16),
       box(CAR + Vector((0, -0.2, 1.2)), (1.62, 2.0, 0.4), (0.12, 0.15, 0.2), "Car glass", 0.2)]
for sx in (-0.85, 0.85):
    for sy in (-1.35, 1.35):
        car.append(P.cyl(CAR + Vector((sx - 0.08, sy, 0.33)), CAR + Vector((sx + 0.08, sy, 0.33)), 0.33,
                         M("tyre", (0.06, 0.06, 0.07)), "Car wheel"))
tail_m, TAIL_E = emit_mat("Car lights", (1.0, 0.25, 0.1), 0.15)
for sx in (-0.65, 0.65):
    box(CAR + Vector((sx, -2.16, 0.78)), (0.35, 0.04, 0.14), tail_m, "Car tail light")
    box(CAR + Vector((sx, 2.16, 0.78)), (0.35, 0.04, 0.14), tail_m, "Car head light")
# --- hotel corridor (x 240): along +y, doors both sides, carpet, sconces; my room on the right at y = 9
box((KX, 6, -0.05), (3.0, 20, 0.1), (0.45, 0.12, 0.14), "Carpet", 0.12)
box((KX, 6, 2.7), (3.0, 20, 0.1), (0.85, 0.82, 0.76), "Corridor ceiling", 0.2)
box((KX - 1.5, 6, 1.35), (0.1, 20, 2.7), (0.86, 0.8, 0.66), "Corridor wall", 0.14)
for y0, y1 in ((-4.0, 8.5), (9.5, 16.0)):          # the right wall, open where my door is
    box((KX + 1.5, (y0 + y1) / 2, 1.35), (0.1, y1 - y0, 2.7), (0.86, 0.8, 0.66), "Corridor wall", 0.14)
box((KX + 1.5, 9.0, 2.4), (0.1, 1.0, 0.6), (0.86, 0.8, 0.66), "Door lintel", 0.14)
DOORS = []
for y in (1.0, 5.0, 9.0, 13.0):
    for sxw in (-1.44, 1.44):
        if sxw > 0 and y == 9.0:
            continue
        box((KX + sxw, y, 1.05), (0.04, 0.95, 2.1), (0.42, 0.26, 0.15), "Room door", 0.12)
        box((KX + sxw * 0.985, y - 0.35, 1.0), (0.05, 0.05, 0.12), (0.85, 0.7, 0.3), "Door handle", 0.3)
    for sxw in (-1.44, 1.44):
        point((KX + sxw * 0.9, y + 2.0, 2.0), 35, (1.0, 0.8, 0.55), 0.15, "Sconce")
# my door (hinged at its far edge), the dark room behind it, my phone ringing on the bed
door = box((0, 0, 0), (0.04, 0.95, 2.1), (0.42, 0.26, 0.15), "My door", 0.12)
door.data.transform(Matrix.Translation(Vector((0, -0.475, 1.05))))
door.location = (KX + 1.44, 9.475, 0)
num, _ = emit_mat("Room number", (1, 1, 1), 1.2, text_png("room", "۲۰۷", (300, 150), (40, 30, 20), (230, 190, 110), 90))
plate = plane((0, 0, 0), (0.24, 0.12), num, rot=(math.pi / 2, 0, -math.pi / 2), name="Room plate")
plate.location = (KX + 1.415, 9.0, 1.55)
plate.parent = door
plate.matrix_parent_inverse = door.matrix_world.inverted()
box((KX + 3.5, 9.0, -0.05), (4.0, 4.0, 0.1), (0.25, 0.22, 0.2), "Room floor", 0.05)
box((KX + 3.6, 7.0, 1.35), (4.0, 0.1, 2.7), (0.3, 0.3, 0.34), "Room wall", 0.05)
box((KX + 3.6, 11.0, 1.35), (4.0, 0.1, 2.7), (0.3, 0.3, 0.34), "Room wall", 0.05)
box((KX + 5.5, 9.0, 1.35), (0.1, 4.0, 2.7), (0.3, 0.3, 0.34), "Room wall", 0.05)
box((KX + 4.2, 9.4, 0.25), (2.0, 1.6, 0.5), (0.85, 0.85, 0.88), "Bed", 0.05)
ring_png = phone_png("ringing", [(220, "شماره ناشناس", 46, (255, 255, 255)), (300, "در حال تماس...", 30, (170, 180, 200)),
                                 (600, "●", 90, (80, 220, 110))])
BEDPHONE_M, BEDPHONE_E = emit_mat("Bed phone screen", (1, 1, 1), 2.0, ring_png)
bedphone = box((KX + 4.0, 9.2, 0.52), (0.08, 0.16, 0.012), (0.05, 0.05, 0.06), "Bed phone")
scr = plane((KX + 4.0, 9.2, 0.528), (0.07, 0.14), BEDPHONE_M, rot=(0, 0, math.pi / 2), name="Bed phone screen")
glow = point((KX + 4.0, 9.2, 0.7), 0.0, (0.75, 0.85, 1.0), 0.05, "Bed phone glow")
# the world: evening sky
w = bpy.data.worlds.new("Evening")
sc.world = w
bg = w.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.08, 0.09, 0.16, 1)
bg.inputs["Strength"].default_value = 0.8
moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
sc.collection.objects.link(moon)
moon.data.energy, moon.data.color = 1.2, (0.7, 0.78, 1.0)
moon.rotation_euler = (math.radians(50), 0, math.radians(160))
stamp("places built")

# ================================================================== people
PP.CAST["redcoat"] = dict(fa="مرد کاپشن قرمز", desc="~35, short black hair, red puffer jacket, dark jeans, black boots",
                          gender=1.0, age=0.6, height=0.66, weight=0.55, skin=(0.84, 0.64, 0.5), hair=("short", (0.05, 0.04, 0.04)),
                          clothes={"elvs_hooded_sweat_jacket1": (0.86, 0.1, 0.1), "punkduck_male_classic_jeans": (0.1, 0.12, 0.18),
                                   "culturalibre_male_boots": (0.08, 0.07, 0.06)})
C.SHEET["pp_redcoat"] = PP.CAST["redcoat"]
CH = {"red": PP.spawn("redcoat", name="Red cafe"), "red_gate": PP.spawn("redcoat", name="Red gate"),
      "red_glass": PP.spawn("redcoat", name="Red glass"), "me": PP.spawn("me", name="Me"),
      "x1": PP.spawn("kazemi", name="Traveller 1"), "x2": PP.spawn("mom", name="Traveller 2"),
      "x3": PP.spawn("mahsa", name="Cafe girl")}
SLEEP = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_viewport and not o.animation_data]
for o in SLEEP:
    o.hide_viewport = True
CLIP = {}


def clip(n):
    if n not in CLIP:
        CLIP[n] = mocap.load(os.path.join(MOC, n + ".fbx"))
    return CLIP[n]


def hold(who, name, t0, t1, pos, facing, **kw):
    mocap.apply(CH[who], clip(name), start=fr(t0), length=max(1, fr(t1) - fr(t0)), offset=tuple(pos), facing=facing, **kw)
    r = CH[who].rig                         # keep the rig's place to the segment's end (mocap keys it only on the first frame)
    r.keyframe_insert("location", frame=max(fr(t0), fr(t1) - 1))
    r.keyframe_insert("rotation_euler", frame=max(fr(t0), fr(t1) - 1))


def move(who, clipname, t0, t1, a, b, z=0.0, speed=1.0, blend=4):
    a, b = Vector(a[:2]), Vector(b[:2])
    hd = math.degrees(math.atan2(-(b - a).x, (b - a).y))
    dur = t1 - t0

    def place(i):
        u = min(1.0, (i / FPS) / dur)
        p = a.lerp(b, u)
        return (p.x, p.y, z), hd
    mocap.apply(CH[who], clip(clipname), start=fr(t0), length=max(1, fr(t1) - fr(t0)), in_place=True, loop=True,
                place=place, blend=blend, speed=speed)


PARK = (500, 500, 0)
# the gate: he walks past right in front of me (right to left)
hold("red_gate", "breathing_idle", 0.0, 5.4, PARK, 0.0, loop=True)
move("red_gate", "walking", 5.4, 9.6, (AX + 3.4, 0.9), (AX - 3.6, 0.9), speed=1.0)
hold("red_gate", "breathing_idle", 9.6, END, PARK, 0.0, loop=True)
hold("x1", "sitting_idle", 0.0, END, (AX - 3.3, 2.4, 0.0), 180.0, loop=True)
hold("x2", "nervously_look_around", 0.0, END, (AX + 4.6, 5.4, 0.0), 160.0, loop=True)
# the café: he sits at the next table, facing me, looking at his phone the way I look at mine
hold("red", "sitting_idle", 0.0, END, (CX + 0.0, 2.75, 0.0), 180.0, loop=True)
hold("x3", "sitting_idle", 0.0, END, (CX - 2.4, 4.3, 0.0), 160.0, loop=True, src_from=1.5)
# the street: he stands right behind me — only the shop window shows him
GLASS_SPOT = (SX + 0.2, 3.2, 0.0)
hold("red_glass", "breathing_idle", 0.0, END, GLASS_SPOT, 0.0, loop=True)
# me: only for the photo from behind, in the corridor
ME_PHOTO = (KX + 0.2, 6.6, 0.0)
hold("me", "breathing_idle", 0.0, END, ME_PHOTO, 0.0, loop=True)
for k in ("red", "red_gate", "red_glass"):          # he looks down at a phone in his right hand
    pass
stamp("people placed")

# his phone (café): a dark slab with a lit screen in his hands, in front of his chest
his_phone = box((0, 0, 0), (0.08, 0.16, 0.012), (0.05, 0.05, 0.06), "His phone")
hs_scr, _ = emit_mat("His phone screen", (0.75, 0.85, 1.0), 1.5)
hscr = plane((0, 0, 0.007), (0.07, 0.14), hs_scr, name="His phone screen")
hscr.parent = his_phone
sc.frame_set(fr(12.0))
_r = CH["red"].rig
_hl = _r.matrix_world @ _r.pose.bones["hand_l"].head
_hr = _r.matrix_world @ _r.pose.bones["hand_r"].head
his_phone.location = (_hl + _hr) / 2 + Vector((0, -0.04, 0.06))      # in his hands, above the table
his_phone.rotation_euler = (math.radians(-50), 0, 0)
gl_phone = his_phone.copy()
sc.collection.objects.link(gl_phone)
sc.frame_set(fr(26.0))
_r = CH["red_glass"].rig
_c = (_r.matrix_world @ _r.pose.bones["spine_03"].head) if "spine_03" in _r.pose.bones else _r.matrix_world.translation
gl_phone.location = _c + Vector((0, 0.3, -0.1))

# ================================================================== my hands and my phone (fixed in front of the camera)
cam = bpy.data.objects.new("Cam POV", bpy.data.cameras.new("Cam POV"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_start = 0.02
cam.data.clip_end = 400
cam.data.sensor_width = 36
cam.rotation_mode = "QUATERNION"
SKIN = M("my skin", (0.93, 0.74, 0.58), 0.3)
SLEEVE = M("my sleeve", (0.95, 0.62, 0.15), 0.15)
hand_rig = P.empty("My hands")
hand_rig.parent = cam
# phone in my right hand, low in the frame
my_phone = box((0, 0, 0), (0.075, 0.15, 0.01), (0.05, 0.05, 0.06), "My phone")
my_phone.parent = hand_rig
home_png = phone_png("home", [(90, "۲۱:۴۷", 60, (255, 255, 255)), (180, "پیام‌ها", 30, (170, 180, 200))], (30, 40, 70))
call_png = phone_png("call", [(220, "شماره ناشناس", 46, (255, 255, 255)), (300, "در حال تماس...", 30, (170, 180, 200)),
                              (600, "●", 90, (80, 220, 110))], (12, 14, 20))
MY_SCR_M, MY_SCR_E = emit_mat("My phone screen", (1, 1, 1), 1.6, home_png)
my_scr = plane((0, 0, 0.006), (0.066, 0.138), MY_SCR_M, name="My phone screen")
my_scr.parent = my_phone
CALL_M, CALL_E = emit_mat("My phone call", (1, 1, 1), 1.8, call_png)
my_call = plane((0, 0, 0.007), (0.066, 0.138), CALL_M, name="My phone call")
my_call.parent = my_phone
palm = P.sphere((0, -0.035, -0.022), 0.034, SKIN, "My palm", scale=(1.1, 1.3, 0.5))
palm.parent = my_phone
thumb = P.sphere((-0.045, -0.02, 0.0), 0.018, SKIN, "My thumb", scale=(1, 2.2, 1))
thumb.parent = my_phone
for k in range(3):
    fng = P.sphere((0.045, -0.03 + k * 0.03, -0.005), 0.014, SKIN, "My finger", scale=(1, 1.6, 1))
    fng.parent = my_phone
sleeve = P.cyl((0, -0.1, -0.06), (0, -0.4, -0.16), 0.05, SLEEVE, "My sleeve")
sleeve.parent = my_phone
fob = box((0, 0, 0), (0.035, 0.06, 0.015), (0.08, 0.08, 0.1), "Key fob")
fob_led_m, FOB_E = emit_mat("Fob LED", (1.0, 0.15, 0.1), 0.0)
fob_led = P.sphere((0, 0.022, 0.01), 0.005, fob_led_m, "Fob LED")
fob_led.parent = fob
fob_palm = P.sphere((0, -0.01, -0.025), 0.045, SKIN, "Fob palm", scale=(1.0, 1.4, 0.6))
fob_palm.parent = fob
fob_sleeve = P.cyl((0, -0.09, -0.05), (0, -0.38, -0.15), 0.05, SLEEVE, "Fob sleeve")
fob_sleeve.parent = fob
fob.parent = hand_rig


def key_local(o, t, loc, rot):
    o.location = loc
    o.rotation_euler = rot
    o.keyframe_insert("location", frame=fr(t))
    o.keyframe_insert("rotation_euler", frame=fr(t))


LOW = Vector((0.06, -0.9, -0.25))      # out of view (well below the frame)
UP = Vector((0.05, -0.11, -0.36))      # in the lower part of the frame, tilted to me
TILT = (math.radians(-58), 0, math.radians(8))     # the screen faces me, its top away from me
for t, pos in ((0.0, LOW), (T_CAFE - 0.01, LOW), (T_CAFE, UP), (T_STREET - 0.01, UP), (T_STREET, LOW), (25.0, LOW),
               (26.2, UP), (T_HOTEL - 0.01, UP), (T_HOTEL, LOW), (T_HALL + 4.6, LOW), (T_HALL + 5.4, UP + Vector((0, 0.03, 0.04)))):
    key_local(my_phone, t, pos, TILT)
FOB_UP = Vector((0.08, -0.06, -0.3))
for t, pos in ((0.0, LOW), (T_HOTEL + 2.6, LOW), (T_HOTEL + 3.2, FOB_UP), (T_PHONE - 0.01, FOB_UP), (T_PHONE, LOW)):
    key_local(fob, t, pos, (math.radians(-55), 0, math.radians(12)))
interp(my_phone, "CONSTANT")
interp(fob, "BEZIER")
# the call on my phone, the dead fob, the phone on the bed
visible(my_call, [(0, False), (T_HALL + 4.8, True)])
T_PRESS = T_HOTEL + 4.4
for t, v in ((0, 0.0), (T_PRESS - 0.01, 0.0), (T_PRESS, 3.0), (T_PRESS + 0.15, 0.0), (T_PRESS + 0.6, 0.0), (T_PRESS + 0.62, 3.0),
             (T_PRESS + 0.77, 0.0)):
    FOB_E.inputs["Strength"].default_value = v
    FOB_E.inputs["Strength"].keyframe_insert("default_value", frame=fr(t))
T_DOOR = T_HALL + 2.4
for t, a in ((0, 0.0), (T_DOOR, 0.0), (T_DOOR + 1.2, 72.0)):
    door.rotation_euler = (0, 0, math.radians(a))
    door.keyframe_insert("rotation_euler", frame=fr(t))
for f in range(fr(T_HALL), N + 1, 2):                 # ringing: both screens pulse
    t = (f - 1) / FPS
    on = 1.0 if (t - T_HALL) % 1.2 < 0.8 else 0.35
    BEDPHONE_E.inputs["Strength"].default_value = 2.4 * on
    BEDPHONE_E.inputs["Strength"].keyframe_insert("default_value", frame=f)
    glow.data.energy = 3.0 * on
    glow.data.keyframe_insert("energy", frame=f)
    CALL_E.inputs["Strength"].default_value = 1.9 * (0.75 + 0.25 * on)
    CALL_E.inputs["Strength"].keyframe_insert("default_value", frame=f)
stamp("props animated")

# ================================================================== the camera: my eyes, place by place
SHOTS = []   # (t0, t1, [(t, eye, target, lens)])


def eye_path(keys):
    """keys: [(t, eye, target, lens)] -> per-frame keys (smooth), with a gentle walk / breath bob"""
    for (ta, ea, ga, la), (tb, eb, gb, lb) in zip(keys, keys[1:]):
        for f in range(fr(ta), fr(tb)):
            t = (f - 1) / FPS
            u = seg(t, ta, tb)
            e = Vector(ea).lerp(Vector(eb), u)
            g = Vector(ga).lerp(Vector(gb), u)
            e.z += 0.006 * math.sin(t * 2.4)
            d = (g - e).normalized()
            q = d.to_track_quat("-Z", "Y")
            cam.location = e
            cam.rotation_quaternion = q
            cam.data.lens = la + (lb - la) * u
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_quaternion", frame=f)
            cam.data.keyframe_insert("lens", frame=f)


def walk(e0, e1, t0, t1):
    """eye positions while walking: a step bob"""
    return lambda t: Vector(e0).lerp(Vector(e1), (t - t0) / (t1 - t0)) + Vector((0, 0, 0.025 * abs(math.sin((t - t0) * 5.6))))


def gate_head(f):
    sc.frame_set(f)
    r = CH["red_gate"].rig
    return (r.matrix_world @ r.pose.bones["head"].matrix).translation.copy()


# gate: I sit in the second row, he passes right in front of me
E_GATE = (AX + 0.0, -1.6, 1.12)
eye_path([(T_AIR, E_GATE, (AX + 4.0, 8.0, 1.5), 24), (5.0, E_GATE, (AX + 2.5, 3.0, 1.3), 24),
          (7.6, E_GATE, (AX - 1.0, 3.0, 1.35), 24), (9.6, E_GATE, (AX - 3.5, 3.0, 1.4), 24), (T_CAFE, E_GATE, (AX - 3.8, 3.0, 1.4), 24)])
# café: I sit at my table; he is at the next one, facing me
E_CAFE = (CX + 0.05, 0.0, 1.12)
eye_path([(T_CAFE, E_CAFE, (CX + 0.0, 1.6, 0.85), 24), (12.4, E_CAFE, (CX + 0.0, 2.6, 1.05), 24),
          (15.5, E_CAFE, (CX + 0.0, 2.6, 1.05), 30), (17.8, E_CAFE, (CX + 0.0, 2.7, 1.1), 34), (T_STREET, E_CAFE, (CX + 0.0, 2.7, 1.1), 36)])
# street: walking, the steps behind me — I turn: nobody — the shop window: him, behind me, looking at my phone
S0, S1 = (SX + 0.8, -2.0, 1.6), (SX + 0.8, 5.6, 1.6)
eye_path([(T_STREET, S0, (SX + 0.8, 20.0, 1.5), 24), (22.4, S1, (SX + 0.6, 22.0, 1.5), 24),
          (23.4, S1, (SX + 0.4, -10.0, 1.4), 24), (24.7, S1, (SX + 0.4, -10.0, 1.4), 24),       # I turn: the street is empty
          (25.6, S1, (SHOP_X, S1[1] - 1.1, 1.45), 24), (28.0, S1, (SHOP_X, S1[1] - 1.0, 1.5), 34),   # the window
          (30.5, S1, (SHOP_X, S1[1] - 0.95, 1.5), 40), (T_HOTEL, S1, (SHOP_X, S1[1] - 0.95, 1.5), 40)])
# hotel front: walking up to the grey car, the fob — nothing
H0, H1 = (HX + 2.2, -3.0, 1.6), (HX + 1.4, 1.8, 1.6)
eye_path([(T_HOTEL, H0, (HX + 1.0, 10.0, 1.4), 24), (T_HOTEL + 2.4, H1, (HX - 0.4, 6.0, 0.9), 24),
          (T_PRESS + 0.3, H1, (HX - 0.5, 5.0, 0.8), 26), (T_PHONE, H1, (HX - 0.5, 5.0, 0.85), 30)])
# (T_PHONE..T_HALL: my phone screen, full frame — done in post; the camera rests in the corridor)
# corridor: to my door, it swings open, the dark room — my own phone ringing on the bed
K0, K1 = (KX + 0.0, 1.0, 1.6), (KX + 0.4, 8.2, 1.6)
eye_path([(T_PHONE, K0, (KX + 0.0, 12.0, 1.5), 24), (T_HALL, K0, (KX + 0.0, 12.0, 1.5), 24),
          (T_HALL + 2.2, K1, (KX + 1.5, 9.3, 1.3), 24), (T_HALL + 3.8, K1, (KX + 3.6, 9.3, 0.8), 24),
          (T_HALL + 6.0, K1, (KX + 3.95, 9.2, 0.6), 34), (T_HALL + 8.0, K1, (KX + 4.0, 9.2, 0.55), 40),
          (END, K1, (KX + 4.0, 9.2, 0.55), 44)])
interp(cam, "LINEAR")
interp(cam.data, "LINEAR")
stamp("camera done")

# ================================================================== visibility per place, the reflection trick
for o in CH["red_glass"].objects:
    if o.type == "MESH":
        o.visible_camera = False                 # not there when I turn round — only in the glass
for o in CH["me"].objects:
    if o.type == "MESH":
        o.visible_camera = False                 # (my own body: only in the photo)
        o.visible_shadow = False
gl_phone.visible_camera = False
for o in gl_phone.children:
    o.visible_camera = False
for o in SLEEP:
    o.hide_viewport = False
sc.frame_set(1)
for k, ch in CH.items():
    PP.finish(ch, outline=0.004, smile=0)
for c in CLIP.values():
    bpy.data.objects.remove(c.arm)
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type == "SUBSURF" and m.levels == 0 and m.render_levels > 0:
            m.render_levels = 0
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
json.dump({"gate_pass": 6.0, "cafe": T_CAFE, "street": T_STREET, "turn": 22.6, "window": 25.4, "hotel": T_HOTEL,
           "press": T_PRESS, "phone": T_PHONE, "hall": T_HALL, "door": T_DOOR, "end": END},
          open(os.path.join(HERE, "out", "events.json"), "w"), indent=1)
sc.render.engine = "CYCLES"
sc.cycles.samples = int(os.environ.get("SAMPLES", "14"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.glossy_bounces = 2
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = -0.1
sc.render.resolution_x, sc.render.resolution_y = 1280, 720

args = sys.argv
if "--photo" in args:                             # the photo in my gallery: me, from behind, in the corridor, now
    for o in CH["me"].objects:
        if o.type == "MESH":
            o.visible_camera = True
    pc = bpy.data.objects.new("Photo cam", bpy.data.cameras.new("Photo cam"))
    sc.collection.objects.link(pc)
    pc.data.lens = 26
    pc.location = (KX - 0.3, 3.4, 1.75)
    pc.rotation_euler = (Vector((KX + 0.25, 8.0, 1.3)) - pc.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = pc
    sc.frame_set(fr(T_PHONE + 2.0))
    sc.render.resolution_x, sc.render.resolution_y = 720, 960
    sc.render.filepath = os.path.join(HERE, "out", "photo.png")
    bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "redcoat.blend"))
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
stamp("done")
