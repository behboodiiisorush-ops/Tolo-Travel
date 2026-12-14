# Ash in the city: clothes (t-shirt, jeans, sneakers), a daytime street, three shots:
#   front  - walking toward the camera (camera tracks backwards in front of him)
#   back   - walking away, camera follows behind
#   top    - running, camera straight above
# usage: bpy.sh ash_city.py <shot> still <t>...     -> test/<shot>_<t>.png
#        bpy.sh ash_city.py <shot> anim <f0> <f1>   -> frames/<shot>/f_####.png  (24 fps, 4 s = 96 frames)
import bpy, sys, os, math, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
shot, mode = sys.argv[1], sys.argv[2]
args = [float(a) for a in sys.argv[3:]]
FPS, CLIP_FPS = 24, 30
CLIP, SPEED = ("goofy_running", 3.6) if shot == "top" else ("walking", 1.25)
random.seed(4)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, "..", "mocap", CLIP + ".fbx"))
arm = next(o for o in sc.objects if o.type == "ARMATURE")
for o in list(sc.objects):
    if o.type == "MESH": bpy.data.objects.remove(o)
c0, c1 = arm.animation_data.action.frame_range
CLEN = c1 - c0            # loop length in clip frames (last frame == first)

def material(name, col, rough=0.35, coat=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    return m
BODY = material("body", (0.9, 0.16, 0.01, 1))
SHIRT = material("shirt", (0.05, 0.22, 0.6, 1), 0.85, 0)
JEANS = material("jeans", (0.05, 0.07, 0.12, 1), 0.9, 0)
SHOE = material("shoe", (0.93, 0.93, 0.93, 1), 0.5, 0.2)
SOLE = material("sole", (0.75, 0.05, 0.03, 1), 0.5, 0.2)
WHITE = material("eye", (0.95, 0.95, 0.95, 1), 0.15, 0.6)
BLACK = material("pupil", (0.01, 0.01, 0.012, 1), 0.1, 0.8)
MOUTH = material("mouth", (0.12, 0.01, 0.01, 1), 0.5, 0)
LIP = material("lip", (0.55, 0.05, 0.02, 1), 0.3, 0.4)

def bone(n):
    for pb in arm.pose.bones:
        if pb.name.split(":")[-1] == n: return pb
def wp(n): return arm.matrix_world @ bone(n).head

R = 0.07
def family(name, mat_):
    mb = bpy.data.metaballs.new(name); mb.resolution = 0.014; mb.render_resolution = 0.009; mb.threshold = 0.5
    ob = bpy.data.objects.new(name, mb); sc.collection.objects.link(ob); mb.materials.append(mat_)
    return mb
FAM = {"body": family("ashbody", BODY), "shirt": family("ashshirt", SHIRT), "jeans": family("ashjeans", JEANS),
       "shoe": family("ashshoe", SHOE)}
PARTS = []   # (element, family, a, b, radius, t0, t1)  segment a->b from fraction t0 to t1
def seg(fam, a_, b_, r, t0=0.0, t1=1.0):
    e = FAM[fam].elements.new(); e.type = "CAPSULE"; e.stiffness = 2.0
    PARTS.append((e, a_, b_, R * r, t0, t1))
def ball(fam, a_, r):
    e = FAM[fam].elements.new(); e.type = "BALL"; e.stiffness = 2.0
    PARTS.append((e, a_, None, R * r, 0, 0))
# body (skin shows on forearms, hands, neck, head)
for side in ("Left", "Right"):
    seg("body", side + "Arm", side + "ForeArm", 1.15); seg("body", side + "ForeArm", side + "Hand", 0.95)
    ball("body", side + "Hand", 1.35)
    seg("body", side + "UpLeg", side + "Leg", 1.3); seg("body", side + "Leg", side + "Foot", 1.0)
    seg("body", side + "Shoulder", side + "Arm", 1.35); seg("body", "Hips", side + "UpLeg", 1.42)
for a_, b_, r in [("Hips", "Spine1", 1.6), ("Spine1", "Spine2", 1.9), ("Spine2", "Neck", 1.55), ("Neck", "Head", 1.6)]:
    seg("body", a_, b_, r)
# t-shirt: torso + short sleeves (a bit bigger than the body, so it covers it)
for a_, b_, r in [("Hips", "Spine1", 1.85), ("Spine1", "Spine2", 2.12), ("Spine2", "Neck", 1.85)]:
    seg("shirt", a_, b_, r, 0.0, 0.8 if b_ == "Neck" else 1.0)
for side in ("Left", "Right"):
    seg("shirt", side + "Shoulder", side + "Arm", 1.6); seg("shirt", side + "Arm", side + "ForeArm", 1.42, 0.0, 0.55)
    # jeans: hips + legs to the ankle
    seg("jeans", "Hips", side + "UpLeg", 1.68); seg("jeans", side + "UpLeg", side + "Leg", 1.52)
    seg("jeans", side + "Leg", side + "Foot", 1.25, 0.0, 1.02)
    # sneakers
    seg("shoe", side + "Foot", side + "ToeBase", 1.2, 0.45, 1.45)
seg("jeans", "Hips", "Spine1", 1.95, 0.0, 0.45)

def sphere(r, mat_, name):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=48, ring_count=24)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth(); o.data.materials.append(mat_); return o
HEAD = sphere(0.16, BODY, "head")
face = []
def on_head(o, loc, scale=(1, 1, 1)):
    o.parent = HEAD; o.location = loc; o.scale = scale; face.append(o); return o
for sx in (-1, 1):
    on_head(sphere(0.045, WHITE, "eye"), (sx * 0.058, 0.035, 0.135), (1, 1.25, 0.55))
    on_head(sphere(0.022, BLACK, "pupil"), (sx * 0.056, 0.03, 0.16), (1, 1.2, 0.5))
    on_head(sphere(0.006, WHITE, "glint"), (sx * 0.05, 0.042, 0.171))
    br = on_head(sphere(0.035, BLACK, "brow"), (sx * 0.06, 0.1, 0.135), (1.4, 0.22, 0.4)); br.rotation_euler = (0, 0, sx * -0.1)
MOUTH_O = on_head(sphere(0.045, MOUTH, "mouth"), (0, -0.062, 0.135), (1.15, 0.3, 0.45))
bpy.ops.mesh.primitive_torus_add(major_radius=0.05, minor_radius=0.012, major_segments=48, minor_segments=12)
LIPS = bpy.context.object; bpy.ops.object.shade_smooth(); LIPS.data.materials.append(LIP)
on_head(LIPS, (0, -0.06, 0.142), (1.1, 0.4, 1)); LIPS.rotation_euler = (math.radians(90), 0, 0)
# a small sole stripe under each shoe follows the toe
SOLES = []
for side in ("Left", "Right"):
    bpy.ops.mesh.primitive_cube_add(size=1); s_ = bpy.context.object; s_.data.materials.append(SOLE); SOLES.append((s_, side))

def place(t, travel):
    """pose at film time t, body shifted by travel (Vector)"""
    cf = c0 + (t * CLIP_FPS) % CLEN
    sc.frame_set(int(cf), subframe=cf - int(cf))
    low = getattr(place, "low", None)
    if low is None:
        place.low = low = min(min(wp(n).z for n in ("LeftToeBase", "RightToeBase")) for _ in [0]) - R * 1.3
    off = travel + Vector((-wp("Hips").x, -wp("Hips").y, -low))   # cancel in-place drift, keep the clip's bounce
    for e, a_, b_, r, t0, t1 in PARTS:
        e.radius = r
        if b_ is None:
            p = wp(a_) + off; d = (wp(a_) - wp(a_.replace("Hand", "ForeArm"))).normalized()
            e.co = p + d * 0.05; continue
        p0, p1 = wp(a_) + off, wp(b_) + off
        if b_ == "Head": p1 = p1 + (wp("HeadTop_End") - wp("Head")) * 0.3
        q0, q1 = p0.lerp(p1, t0), p0.lerp(p1, t1)
        d = q1 - q0
        e.co = (q0 + q1) / 2; e.size_x = max(d.length / 2, 1e-3); e.rotation = d.to_track_quat("X", "Z")
    hd = wp("Head") + off; top = wp("HeadTop_End") + off
    up = (top - hd).normalized(); side = (wp("RightArm") - wp("LeftArm")).normalized()
    fwd = up.cross(side).normalized(); xa = up.cross(fwd).normalized()
    HEAD.matrix_world = Matrix.Translation(hd + (top - hd) * 0.5) @ Matrix((xa, up, fwd)).transposed().to_4x4()
    for s_, sd in SOLES:
        a, b = wp(sd + "Foot") + off, wp(sd + "ToeBase") + off
        m = a.lerp(b, 0.75); m.z = b.z - R * 1.05
        s_.location = m; d = (b - a); d.z = 0
        s_.rotation_euler = (0, 0, math.atan2(d.y, d.x)); s_.scale = (max(d.length * 1.45, 0.16), R * 2.0, 0.03)
    o = 0.25 + (0.15 * math.sin(t * 7) if shot != "top" else 0.5)      # mouth: relaxed, open when running
    MOUTH_O.scale = (1.15, 0.2 + 0.55 * o, 0.45); LIPS.scale = (1.1, 0.3 + 0.7 * o, 1)
    blink = 0.12 if (t % 3.1) < 0.1 else 1.0
    for ob in face:
        if ob.name.startswith("eye"): ob.scale.y = 1.25 * blink
        elif ob.name.startswith("pupil"): ob.scale.y = 1.2 * blink
    return off

# ------------------------------------------------------------------ the city (daytime, no signs / flags / logos)
def box(loc, size, mat_, name="box"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object
    o.scale = size; o.name = name; o.data.materials.append(mat_)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return o
def facade(col, glass=(0.08, 0.12, 0.18, 1)):
    m = bpy.data.materials.new("facade"); m.use_nodes = True; nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.8
    tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0; br.inputs["Scale"].default_value = 1.0
    br.inputs["Color1"].default_value = glass; br.inputs["Color2"].default_value = glass
    br.inputs["Mortar"].default_value = col; br.inputs["Mortar Size"].default_value = 0.32
    br.inputs["Brick Width"].default_value = 2.4; br.inputs["Row Height"].default_value = 3.2
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    # walls face +-X: map the window grid onto (y, z)
    mp.inputs["Rotation"].default_value = (0, math.radians(90), 0)
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(br.outputs["Fac"], bs.inputs["Roughness"])
    return m
ROAD = material("asphalt", (0.07, 0.07, 0.075, 1), 0.9, 0)
def tiles():
    m = bpy.data.materials.new("pavement"); m.use_nodes = True; nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 0.6; br.inputs["Row Height"].default_value = 0.6
    br.inputs["Color1"].default_value = (0.58, 0.56, 0.52, 1); br.inputs["Color2"].default_value = (0.5, 0.48, 0.45, 1)
    br.inputs["Mortar"].default_value = (0.3, 0.29, 0.27, 1); br.inputs["Mortar Size"].default_value = 0.012
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], bs.inputs["Base Color"])
    return m
WALK = tiles()
KERB = material("kerb", (0.7, 0.7, 0.68, 1), 0.8, 0)
LINE = material("line", (0.9, 0.9, 0.85, 1), 0.6, 0)
POLE = material("pole", (0.15, 0.16, 0.17, 1), 0.4, 0)
LEAF = material("leaf", (0.12, 0.35, 0.08, 1), 0.8, 0)
BARK = material("bark", (0.2, 0.12, 0.06, 1), 0.9, 0)
Y0, Y1 = -60, 25
box((0, (Y0 + Y1) / 2, -0.06), (6, Y1 - Y0, 0.12), WALK)                 # sidewalk  x -3..3 (Ash at x=0)
box((3.1, (Y0 + Y1) / 2, -0.03), (0.25, Y1 - Y0, 0.18), KERB)
box((10.2, (Y0 + Y1) / 2, -0.1), (14, Y1 - Y0, 0.08), ROAD)               # road x 3.2..17.2
for y in range(Y0, Y1, 6): box((10.2, y, -0.055), (0.18, 3, 0.01), LINE)
box((17.4, (Y0 + Y1) / 2, -0.03), (0.25, Y1 - Y0, 0.18), KERB)
box((20.5, (Y0 + Y1) / 2, -0.06), (6, Y1 - Y0, 0.12), WALK)
COLS = [(0.75, 0.62, 0.48, 1), (0.62, 0.42, 0.33, 1), (0.82, 0.8, 0.74, 1), (0.55, 0.6, 0.62, 1), (0.7, 0.55, 0.42, 1)]
for xs, sgn in ((-3.0, -1), (23.5, 1)):
    y = Y0
    while y < Y1:
        w_ = random.uniform(7, 12); h = random.choice([9, 12, 15, 18, 21])
        b = box((xs + sgn * 6, y + w_ / 2, h / 2), (12, w_ - 0.3, h), facade(random.choice(COLS)), "bldg")
        box((xs + sgn * 0.05, y + w_ / 2, 1.6), (0.25, w_ - 1.2, 3.2), material("shop", (0.1, 0.12, 0.14, 1), 0.15, 0.4))
        y += w_
for y in range(Y0 + 4, Y1, 12):                                           # lamps and trees on Ash's side
    box((2.6, y, 2.5), (0.12, 0.12, 5), POLE); box((2.2, y, 5.0), (0.9, 0.12, 0.1), POLE)
    box((1.8, y, 4.93), (0.4, 0.25, 0.08), material("lamp", (1, 0.95, 0.8, 1), 0.3, 0))
    ty = y + 6
    box((2.4, ty, 1.3), (0.2, 0.2, 2.6), BARK)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1.3, subdivisions=3, location=(2.4, ty, 3.4)); t_ = bpy.context.object
    t_.data.materials.append(LEAF); bpy.ops.object.shade_smooth()
CARCOL = [(0.6, 0.05, 0.05, 1), (0.85, 0.85, 0.85, 1), (0.1, 0.25, 0.45, 1), (0.15, 0.15, 0.15, 1)]
TYRE = material("tyre", (0.02, 0.02, 0.02, 1), 0.8, 0)
GLASS = material("glass", (0.05, 0.08, 0.1, 1), 0.05, 1.0)
def car(x, y, col):
    cm = material("car", col, 0.25, 1.0)
    box((x, y, 0.7), (1.8, 4.3, 0.75), cm); box((x, y - 0.2, 1.3), (1.6, 2.3, 0.6), GLASS)
    for dx in (-0.85, 0.85):
        for dy in (-1.35, 1.35):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.36, depth=0.25, location=(x + dx, y + dy, 0.36), rotation=(0, math.pi / 2, 0))
            bpy.context.object.data.materials.append(TYRE)
for y in range(Y0 + 7, Y1, 13): car(4.4, y + random.uniform(-2, 2), random.choice(CARCOL))
for y in range(Y0 + 2, Y1, 17): car(16.0, y, random.choice(CARCOL))

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.72, 0.95, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
bpy.ops.object.light_add(type="SUN"); sun = bpy.context.object
sun.data.energy = 4.0; sun.data.angle = math.radians(3); sun.rotation_euler = (math.radians(40), math.radians(15), math.radians(-60))

bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt)
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.cycles.samples = 24 if mode == "still" else 16
sc.cycles.max_bounces = 4

def frame_at(t):
    y = 8.0 - SPEED * t                         # Ash walks toward -Y along the sidewalk (x = 0)
    off = place(t, Vector((0, y, 0)))
    hip = Vector((0, y, 0.95))
    if shot == "front":
        cam.data.lens = 35
        cam.location = hip + Vector((0.35, -3.4, 0.55)); tgt.location = hip + Vector((0, 0, 0.35))
    elif shot == "back":
        cam.data.lens = 35
        cam.location = hip + Vector((-0.3, 3.6, 0.75)); tgt.location = hip + Vector((0, -2.0, 0.25))
    else:  # top: straight down, a little ahead, slow twist
        cam.data.lens = 24
        cam.location = hip + Vector((1.1, 1.2, 3.8)); tgt.location = hip + Vector((0.0, -0.35, -0.45))
        c.up_axis = "UP_Y"

if mode == "still":
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for t in args:
        frame_at(t); sc.render.filepath = os.path.join(HERE, "test", f"{shot}_{t:.1f}.png")
        bpy.ops.render.render(write_still=True); print("wrote", sc.render.filepath)
else:
    od = os.path.join(HERE, "frames", shot); os.makedirs(od, exist_ok=True)
    for f in range(int(args[0]), int(args[1]) + 1):
        out = os.path.join(od, f"f_{f:04d}.png")
        if os.path.exists(out): continue
        frame_at((f - 1) / FPS); sc.render.filepath = out
        bpy.ops.render.render(write_still=True); print("wrote", out)
