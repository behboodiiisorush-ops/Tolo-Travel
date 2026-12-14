"""«۳۰ ثانیه» — vertical Short, «واگن آخر» toon POV look, natural lens. A German U-Bahn station (made-up names).
    ../cast/vendor/venv/bin/python film.py --still 1,241   |  --save  (render.py renders sec30.blend)"""
import math, os, sys, random
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
import common as C                                                    # noqa: E402
from common import toon, glow_mat, glass_mat, box, ball, rod, empty, parent_keep, D, seg, lerp  # noqa: E402
from captions import T, E, END, CAPTIONS                              # noqa: E402
sc = bpy.context.scene
FPS = 24
NF = int(END * FPS) + 1
TX = os.path.join(HERE, "tex")
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
FRAMES = range(1, NF + 1, 2)
if "--frames" in sys.argv:
    want = [int(v) for v in sys.argv[sys.argv.index("--frames") + 1].split(",")]
    FRAMES = sorted({f for w in want for f in range(max(1, w - 4), min(NF, w + 4) + 1)})


def img_mat(name, path, glow=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path)
    t = nt.nodes.new("ShaderNodeBsdfToon")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Strength"].default_value = glow
    add = nt.nodes.new("ShaderNodeAddShader")
    for a, b in ((tx.outputs["Color"], t.inputs["Color"]), (tx.outputs["Color"], e.inputs["Color"]),
                 (t.outputs[0], add.inputs[0]), (e.outputs[0], add.inputs[1]), (add.outputs[0], out.inputs["Surface"])):
        nt.links.new(a, b)
    return m


def sign(loc, size, m, facing, name="sign"):
    rot = {"-y": (D(90), 0, 0), "+y": (D(90), 0, D(180)), "+x": (D(90), 0, D(90)), "-x": (D(90), 0, D(-90))}[facing]
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    o.name = name
    o.data.materials.append(m)
    return o


M = dict(tile=toon("Wall tile", (0.86, 0.9, 0.92), 0.2), band=toon("Tile band", (0.15, 0.35, 0.7), 0.2),
         plat=toon("Platform", (0.55, 0.55, 0.57), 0.15), edge=toon("Edge white", (0.95, 0.95, 0.92), 0.35),
         tact=toon("Tactile yellow", (0.95, 0.78, 0.15), 0.3), gravel=toon("Gravel", (0.32, 0.29, 0.27), 0.08),
         sleeper=toon("Sleeper", (0.3, 0.27, 0.25), 0.05), rail=toon("Rail", (0.6, 0.6, 0.64), 0.25),
         dark=toon("Tunnel", (0.03, 0.03, 0.04), 0.0), ceil=toon("Ceiling", (0.75, 0.77, 0.8), 0.2),
         strip=glow_mat("Tube light", (0.92, 0.97, 1.0), 4.0), pillar=toon("Pillar", (0.2, 0.35, 0.65), 0.2),
         bench=toon("Bench", (0.75, 0.45, 0.15), 0.2), metal=toon("Steel", (0.6, 0.62, 0.66), 0.25),
         train=toon("Train", (0.92, 0.82, 0.15), 0.3), trainb=toon("Train grey", (0.3, 0.32, 0.36), 0.1),
         win=toon("Train glass", (0.06, 0.08, 0.12), 0.05), head=glow_mat("Headlight", (1.0, 0.97, 0.85), 30.0),
         ghost=toon("Pale hand", (0.82, 0.84, 0.86), 0.35),
         station=img_mat("Station", os.path.join(TX, "station.png"), 0.8), display=img_mat("Display", os.path.join(TX, "display.png"), 1.6),
         line=img_mat("Line sign", os.path.join(TX, "line_sign.png"), 0.5), exit=img_mat("Exit", os.path.join(TX, "exit.png"), 1.0),
         u=img_mat("U", os.path.join(TX, "u.png"), 0.8), dest=img_mat("Dest", os.path.join(TX, "train_dest.png"), 1.5),
         gleis=img_mat("Gleis", os.path.join(TX, "gleis.png"), 0.6))


def build_station():
    L0, L1 = -30.0, 40.0
    box((0, -40, -0.05), (3.6, 160, 0.1), M["gravel"], "Track bed")
    for x in (-0.72, 0.72):
        box((x, -40, 0.12), (0.08, 160, 0.14), M["rail"], "Rail")
    y = -119.5
    while y < L1:
        box((0, y, 0.05), (2.4, 0.22, 0.08), M["sleeper"], "Sleeper")
        y += 0.8
    # platform (+x side) with the white line and yellow tactile strip
    box((3.75, 5, 0.5), (4.5, L1 - L0, 1.0), M["plat"], "Platform")
    box((1.62, 5, 1.005), (0.24, L1 - L0, 0.02), M["edge"], "Edge stone")
    box((1.95, 5, 1.006), (0.3, L1 - L0, 0.02), M["tact"], "Tactile strip")
    box((2.3, 5, 1.004), (0.05, L1 - L0, 0.02), M["edge"], "White line")
    box((1.5, 5, 0.5), (0.04, L1 - L0, 1.0), M["dark"], "Platform face")
    # walls, ceiling, tunnel mouth
    box((6.05, 5, 2.6), (0.1, L1 - L0, 5.2), M["tile"], "Back wall")
    box((6.0, 5, 2.0), (0.05, L1 - L0, 0.35), M["band"], "Wall band")
    box((-2.3, 5, 2.6), (0.1, L1 - L0, 5.2), M["tile"], "Track wall")
    box((-2.25, 5, 2.0), (0.05, L1 - L0, 0.35), M["band"], "Track wall band")
    box((1.9, 5, 5.15), (8.6, L1 - L0, 0.1), M["ceil"], "Ceiling")
    for sx in (-1, 1):
        box((1.9 + sx * 3.1, L0, 2.6), (2.5, 0.4, 5.2), M["tile"], "Tunnel face")
    box((0, L0, 4.4), (3.8, 0.4, 1.6), M["tile"], "Tunnel lintel")
    box((0, L0 - 50, 2.0), (3.8, 100, 0.1), M["dark"], "Tunnel inside")
    for sx in (-1, 1):
        box((sx * 2.0, L0 - 50, 2.0), (0.1, 100, 4.0), M["dark"], "Tunnel wall")
    box((0, L0 - 50, 3.9), (4.0, 100, 0.1), M["dark"], "Tunnel roof")
    for y in range(-26, 40, 4):
        box((1.9, y, 5.05), (0.15, 2.6, 0.05), M["strip"], "Tube")
    for y in (-18, -6, 6, 18, 30):
        box((3.6, y, 3.1), (0.45, 0.45, 4.2), M["pillar"], "Pillar")
        sign((3.36, y, 2.4), (0.36, 0.36), M["u"], "-x", "U sign")
    for y in (-12, 12):
        box((4.8, y, 1.45), (0.5, 2.0, 0.08), M["bench"], "Bench")
        for dy in (-0.8, 0.8):
            box((4.8, y + dy, 1.2), (0.08, 0.08, 0.4), M["metal"], "Bench leg")
    sign((6.0, 0, 3.3), (3.0, 0.75), M["station"], "-x", "Station name")
    sign((-2.24, 0, 3.0), (4.0, 1.0), M["station"], "+x", "Station name far")
    sign((-2.24, 10, 3.0), (4.0, 1.0), M["station"], "+x", "Station name far 2")
    sign((5.99, 8, 1.6), (2.4, 0.38), M["line"], "-x", "Line sign")
    sign((5.99, -8, 2.9), (1.0, 0.5), M["exit"], "-x", "Exit")
    sign((5.99, 14, 2.6), (0.8, 0.4), M["gleis"], "-x", "Gleis")
    box((3.0, -3, 3.9), (0.12, 2.0, 0.42), M["dark"], "Display box")
    sign((2.93, -3, 3.9), (1.9, 0.36), M["display"], "-x", "Display")
    sign((3.07, -3, 3.9), (1.9, 0.36), M["display"], "+x", "Display back")


def build_train():
    tr = empty("Train", (0, 0, 0))
    parts = [box((0, -30, 2.1), (2.8, 60, 3.4), M["train"], "Train body"),
             box((0, -0.05, 2.6), (2.4, 0.1, 1.2), M["win"], "Windscreen"),
             box((0, -0.05, 1.2), (2.8, 0.1, 0.25), M["trainb"], "Front skirt"),
             box((0, 0.0, 3.5), (1.4, 0.06, 0.28), M["dest"], "Destination")]
    lamps = []
    for sx in (-1, 1):
        lamps.append(ball((sx * 0.95, 0.06, 1.55), 0.24, M["head"], "Headlight"))
    for o in parts + lamps:
        parent_keep(o, tr)
    spots = []
    for sx in (-1, 1):
        bpy.ops.object.light_add(type="SPOT", location=(sx * 0.95, 0.3, 1.55))
        l = bpy.context.object
        l.rotation_euler = (D(-90), 0, 0)
        l.data.spot_size = D(70)
        l.data.energy = 300
        l.data.shadow_soft_size = 0.2
        parent_keep(l, tr)
        spots.append(l)
    return tr, spots


def ghost_hand():
    """a pale hand in a black sleeve reaching down over the platform edge — nobody is attached to it"""
    root = empty("Ghost hand root", (0, 0, 0))
    sh, wr = Vector((2.45, 0.35, 2.35)), Vector((1.62, 0.3, 1.78))
    parts = [rod(tuple(sh), tuple(wr), 0.075, toon("Black sleeve", (0.05, 0.05, 0.06), 0.0), "Ghost arm"),
             ball(tuple(wr + Vector((-0.08, 0, -0.06))), 0.1, M["ghost"], "Ghost palm", scale=(1.3, 0.6, 1.0))]
    for k in range(5):
        y = 0.3 + (k - 2) * 0.035
        parts.append(rod((wr.x - 0.14, y, wr.z - 0.08), (wr.x - 0.3, y, wr.z - 0.2 - 0.02 * abs(k - 2)), 0.02,
                         M["ghost"], "Ghost finger"))
    for o in parts:
        parent_keep(o, root)
    return root, parts


build_station()
train, spots = build_train()
ghost, ghost_parts = ghost_hand()
lena = C.make_lena()
man = C.make_extra(3)
for y in (-20, -8, 4, 16, 28):
    bpy.ops.object.light_add(type="AREA", location=(2.0, y, 4.9))
    l = C.no_cam(bpy.context.object)
    l.data.energy, l.data.size = 110, 2.0


def talk_of(person, t):
    return any(a <= t <= b for a, b, w, x in CAPTIONS if w == person)


TRAIN = [(0.0, -118.0), (2.0, -118.0), (11.0, -72.0), (18.0, -15.0), (22.0, -7.0), (END, -1.4)]


def train_y(t):
    for (ta, ya), (tb, yb) in zip(TRAIN, TRAIN[1:]):
        if ta <= t <= tb:
            return lerp(ya, yb, (t - ta) / (tb - ta))
    return TRAIN[-1][1]


LENA_LIFT = (13.6, 15.0)
PUSH = 19.2


def anim_people():
    for f in FRAMES:
        t = (f - 1) / FPS
        cry = 2.0
        if t < 9.0:
            lena.pose(f, t, (0.4, 0.05, 0), -90, reach=(128, -28), reach2=(122, 28) if t > 3.4 else (130, 25),
                      worry=cry, look=(0, 25), lean=-5 + 6 * math.sin(t * 9) * (5.0 <= t < 8.5))
        elif t < LENA_LIFT[0]:
            lena.pose(f, t, (0.4, 0.05, 0), -90, reach=(120, -10), reach2=(60, 20), worry=cry, look=(25, -10),
                      crouch=0.15 * math.sin(t * 7) ** 2)
        elif t < LENA_LIFT[1]:
            u = seg(t, *LENA_LIFT)
            lena.pose(f, t, (lerp(0.6, 2.0, u), lerp(-0.4, -0.5, u), lerp(0.0, 1.0, u)), lerp(-90, -90, u),
                      reach=(160, -10), reach2=(160, 10), worry=cry, z=0.35 * math.sin(math.pi * u))
        elif t < PUSH:
            lena.pose(f, t, (2.6, -0.6, 1.0), 120, worry=cry, look=(0, -10), reach=(60, 10))
        elif t < PUSH + 0.9:
            u = seg(t, PUSH, PUSH + 0.9)
            lena.pose(f, t, (lerp(2.6, 0.5, u), lerp(-0.6, -0.9, u), lerp(1.0, 0.0, u) + 0.5 * math.sin(math.pi * u)),
                      120, worry=cry, reach=(150, -40), reach2=(150, 40), lean=30 * u)
        else:
            lena.pose(f, t, (0.5, -0.9, 0), 160, crouch=1.0, worry=cry, reach=(110, -20), reach2=(110, 20),
                      look=(0, 10))
        # the man on the platform
        if t < 12.6:
            man.pose(f, t, (3.2, 2.5, 1.0), -110, worry=1.5, look=(0, -10), reach=(70, 0) if t > 4 else None,
                     talk=False)
        elif t < 16.0:
            man.pose(f, t, (2.25, -0.3, 1.0), -90, crouch=0.8, worry=1.8, reach=(150 if t < LENA_LIFT[1] else 60, -10),
                     reach2=(150 if t < LENA_LIFT[1] else 60, 10), talk=talk_of("Man", t), lean=-20)
        elif t < 17.6:
            man.pose(f, t, (2.0, 0.35, 1.0), 90, crouch=0.8, worry=1.2, reach=(150, -10), reach2=(150, 10), lean=-20,
                     talk=False)                                     # pulls me up
        elif t < PUSH - 0.4:
            man.pose(f, t, (2.95, 0.3, 1.0), 90, worry=0.6, look=(0, -5), talk=False)
        elif t < PUSH + 0.6:
            u = seg(t, PUSH - 0.4, PUSH + 0.2)
            man.pose(f, t, (lerp(2.95, 2.3, u), 0.1, 1.0), 90, worry=-1.0, reach=(95, -15), reach2=(95, 15),
                     lean=-25 * u, talk=False)                       # the push
        else:
            man.pose(f, t, (1.85, 0.1, 1.0), 90, worry=-1.0, look=(0, -45), talk=False)   # looks down at us, calm
        train.location = (0, train_y(t), 0)
        train.keyframe_insert("location", frame=f)
        k = 2.0 + 14.0 * seg(t, 10, END)
        for s in spots:
            s.data.energy = 300 * k
            s.data.keyframe_insert("energy", frame=f)
        gy = seg(t, 21.8, 23.4)
        ghost.location = (lerp(0.6, 0.0, gy), 0.0, lerp(0.7, 0.0, gy))
        ghost.keyframe_insert("location", frame=f)
        C.show(ghost_parts, f, False)


# ---------------------------------------------------------- camera
K = []


def k(t, pos, yaw, pitch):
    K.append((t, pos[0], pos[1], pos[2], yaw, pitch))


KNEEL = (1.95, 0.55, 2.0)
k(0.0, KNEEL, 92, -38); k(1.9, KNEEL, 92, -36)
k(2.4, KNEEL, 168, -4); k(3.3, KNEEL, 168, -4)
k(3.8, KNEEL, 92, -38); k(8.3, (1.85, 0.5, 1.95), 92, -40)
k(8.9, (1.2, 0.4, 1.7), 92, -30); k(9.3, (0.95, 0.3, 1.35), 100, -20)
k(9.9, (0.8, 0.2, 0.8), 95, -55); k(11.0, (0.8, 0.2, 0.8), 95, -55)
k(11.4, (1.1, 0.4, 1.0), 168, -2); k(12.2, (1.1, 0.4, 1.0), 168, -2)
k(12.6, (0.8, 0.2, 0.8), 95, -50); k(13.2, (0.9, 0.5, 1.4), 240, -12)
k(14.3, (0.9, 0.5, 1.42), 242, 8)
k(15.2, (0.9, 0.5, 1.45), 250, 25); k(16.0, (0.95, 0.35, 1.45), 270, 30)
k(17.4, (2.1, 0.3, 2.55), 270, -5); k(17.9, (2.1, 0.3, 2.55), 209, -18); k(18.8, (2.1, 0.3, 2.55), 209, -18)
k(19.2, (2.1, 0.3, 2.55), 268, 0); k(19.5, (1.8, 0.3, 2.3), 268, 25); k(20.2, (0.6, 0.2, 0.45), 270, 55)
k(21.9, (0.6, 0.2, 0.45), 272, 48); k(22.6, (0.6, 0.2, 0.55), 176, 4); k(END, (0.6, 0.2, 0.55), 178, 6)


def cam_state(t):
    for a, b in zip(K, K[1:]):
        if a[0] <= t <= b[0]:
            u = seg(t, a[0], b[0])
            ya, yb = a[4], b[4]
            if yb - ya > 180:
                ya += 360
            elif ya - yb > 180:
                yb += 360
            lin = (t - a[0]) / max(1e-6, b[0] - a[0])
            return Vector([lerp(a[i], b[i], u) for i in (1, 2, 3)]), lerp(ya, yb, u), lerp(a[5], b[5], u)
    return Vector(K[-1][1:4]), K[-1][4], K[-1][5]


cd = bpy.data.cameras.new("POV")
cd.lens = 26
cd.sensor_fit = "VERTICAL"
cd.sensor_height = 36
cd.clip_start = 0.04
cam = bpy.data.objects.new("POV camera", cd)
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "XYZ"
arms = C.POVArms(cam)
OUT_L, OUT_R = (-0.3, -0.95, -0.2), (0.3, -0.95, -0.2)


def anim_camera():
    for f in FRAMES:
        t = (f - 1) / FPS
        pos, yaw, pitch = cam_state(t)
        amp = 0.6 + 3.0 * seg(t, 8, END) + (2.5 if 5.0 <= t < 8.4 else 0)
        n = lambda s: math.sin(t * 13 + s) * 0.5 + math.sin(t * 7.1 + 2 * s) * 0.35 + math.sin(t * 23 + s) * 0.15
        land = 4.0 * math.exp(-(t - 9.3) * 8) * (t >= 9.3) + 6.0 * math.exp(-(t - 20.2) * 8) * (t >= 20.2)
        cam.location = pos
        cam.rotation_euler = (D(90 + pitch + amp * n(1) - land), D(amp * 0.5 * n(4)), D(yaw + amp * n(7)))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        L, R = OUT_L, OUT_R
        if t < 3.6:
            R = (0.08, -0.18, -0.55)                                    # reaching down to her
        elif t < 8.6:
            pull = 0.04 * math.sin(t * 9)
            R, L = (0.05, -0.12 + pull, -0.5), (-0.1, -0.2, -0.55)       # holding her hand, pulling
        elif 9.9 <= t < 12.6 and not (11.3 <= t < 12.3):
            w = 0.03 * math.sin(t * 14)
            R, L = (0.07, -0.2 + w, -0.45), (-0.07, -0.2 - w, -0.45)     # pulling the shoe out of the rail
        elif 13.2 <= t < 15.2:
            R, L = (0.12, 0.08, -0.5), (-0.12, 0.08, -0.5)               # lifting her up
        elif 15.2 <= t < 17.2:
            R, L = (0.1, 0.15, -0.5), (-0.08, 0.1, -0.55)                # grabbing his hands
        elif 19.3 <= t < 20.2:
            R, L = (0.25, 0.2, -0.4), (-0.25, 0.2, -0.4)                 # thrown back, arms flung out
        elif t >= 22.4:
            R = (0.12, -0.1, -0.5)                                      # reaching for Lena
        arms.set(f, "L", L)
        arms.set(f, "R", R)


anim_people()
anim_camera()
C.setup_render(sc, samples=6, res=(720, 1280), sky=(0.01, 0.01, 0.015), sky_strength=1.0)
sc.view_settings.exposure = -0.4
sc.render.fps = FPS
sc.frame_start, sc.frame_end, sc.frame_step = 1, NF, 2
if "--save" in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "sec30.blend"))
if "--still" in sys.argv:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for fr in sys.argv[sys.argv.index("--still") + 1].split(","):
        sc.frame_set(int(fr))
        sc.render.filepath = os.path.join(HERE, "test", f"still_{int(fr):04d}.png")
        bpy.ops.render.render(write_still=True)
