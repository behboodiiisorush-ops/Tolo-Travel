"""«دوباره» — round look (flat colours, thick ink, big round heads, big white eyes), POV: the camera is «من».
A night at home (studio house). I live the same two minutes again: Mom calls, the TV says tomorrow will rain,
the power goes, Nina goes to light a candle at the stove where the gas is on — I stop her, the clock passes
21:49. Mom rings the bell... and Nina's phone rings: "Mom".
Bodies from Mixamo capture through cast/motion.py (cross-fades + foot_lock + check), faces from the studio rig.

    ../cast/bpy.sh scene.py --check                 -> motion_report.txt (must be CLEAN)
    ../cast/bpy.sh scene.py --still 40,300,...      -> test/s_XXXX.png
    ../cast/bpy.sh scene.py --save                  -> again.blend (render.py renders from it)
    ../cast/bpy.sh scene.py --preview a b step      -> preview/p_XXXX.png (half size)
House plan (studio/house.py): hall x -0.7..0.7 (front door at y=0), kitchen x -4.2..-0.7 y 0..4 (opening at
x=-0.7, y 1.15..2.25), living room x 0.7..5.7 y 0..5 (door at x=0.7, y 1.55..2.45, window on the east wall).
"""
import bpy, sys, os, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, os.path.join(HERE, "..", "studio"))
sys.path.insert(0, HERE)                     # our captions.py must win over studio/captions.py
bpy.ops.wm.read_factory_settings(use_empty=True)
import motion as MO               # noqa: E402
import props as P                 # noqa: E402
import house as H                 # noqa: E402
import characters as C            # noqa: E402
import toon_look as T             # noqa: E402
from captions import LINES, END, BEATS, speaking  # noqa: E402

FPS = 24
N = int(END * FPS)
CLIPS = MO.load(["walking", "breathing_idle", "thinking", "nervously_look_around", "hands_forward_gesture",
                 "terrified", "reloading", "opening_door_inwards", "head_nod_yes", "shaking_head_no"])
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
sc.frame_step = 2
B = dict(BEATS, to_kitchen=37.8)            # she sets off while she still talks


def fr(t):
    return int(round(t * FPS)) + 1


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def mat(name, rgb, emit=0.0):
    return P.mat(name, rgb, 0.9, emit=rgb if emit else None, strength=emit)


# ------------------------------------------------------------------ set: the studio house + what this story needs
h = H.build()
SET = []
for o in list(bpy.data.objects):
    if o.name.startswith(("Window sky", "Window glass")):   # the street at night shows through open panes
        bpy.data.objects.remove(o)
WARM = {"wall": (0.95, 0.87, 0.66), "wall_k": (0.78, 0.86, 0.68), "ceiling": (0.97, 0.94, 0.84), "wood": (0.78, 0.47, 0.24),
        "tiles": (0.86, 0.84, 0.76), "fabric": (0.2, 0.5, 0.55), "fabric2": (0.85, 0.55, 0.3), "furn": (0.72, 0.46, 0.26),
        "rug": (0.85, 0.45, 0.4), "cabinet": (0.93, 0.92, 0.86), "counter": (0.55, 0.62, 0.68), "trim": (0.98, 0.97, 0.94),
        "runner": (0.7, 0.3, 0.3), "fridge": (0.93, 0.93, 0.95), "door": (0.95, 0.94, 0.9)}
for k_, col in WARM.items():
    m_ = h.M.get(k_)
    if m_ is None or not m_.use_nodes:
        continue
    b_ = next((x for x in m_.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
    if b_:
        for l_ in list(b_.inputs["Base Color"].links):
            m_.node_tree.links.remove(l_)
        b_.inputs["Base Color"].default_value = (*col, 1)
h.doors["living"].swing(1, 2, 95, 95)                 # the living-room door stays open
# the block across the street (seen through the living-room window, east) and the kitchen window (south)
LIT, DARKW = mat("Lit window", (1.0, 0.8, 0.35), emit=2.2), mat("Dark window", (0.05, 0.06, 0.13))
FAC = [mat("Facade plum", (0.36, 0.2, 0.24)), mat("Facade navy", (0.2, 0.23, 0.38)), mat("Facade rust", (0.5, 0.28, 0.2))]
night = mat("Night sky", (0.03, 0.04, 0.1), emit=1.0)


def block(c, size, m, face_axis, face_sign, seed):
    """A building with rows of lit / dark windows on the face that looks at us."""
    import random
    r = random.Random(seed)
    SET.append(P.box(c, size, m, "Facade"))
    w_ = size[1] if face_axis == "x" else size[0]
    fpos = c[0] + face_sign * size[0] / 2 if face_axis == "x" else c[1] + face_sign * size[1] / 2
    for z in [0.9 + 1.4 * k for k in range(int(size[2] / 1.4))]:
        for u in [-w_ / 2 + 0.8 + 1.25 * k for k in range(int((w_ - 0.8) / 1.25))]:
            mm = LIT if r.random() < 0.55 else DARKW
            if face_axis == "x":
                SET.append(P.box((fpos + face_sign * 0.02, c[1] + u, z), (0.04, 0.6, 0.85), mm, "Far window"))
            else:
                SET.append(P.box((c[0] + u, fpos + face_sign * 0.02, z), (0.6, 0.04, 0.85), mm, "Far window"))


block((15.0, 1.0, 5.0), (6.0, 9.0, 14.0), FAC[0], "x", -1, 1)
block((14.0, 9.5, 5.0), (6.0, 7.0, 14.0), FAC[1], "x", -1, 2)
block((-2.5, -12.0, 5.0), (9.0, 6.0, 14.0), FAC[2], "y", 1, 3)
SET.append(P.plane((40, 2.5, 8), (80, 40), night, (math.pi / 2, 0, math.pi / 2), "Night sky E"))
SET.append(P.plane((-2.5, -40, 8), (80, 40), night, (math.pi / 2, 0, 0), "Night sky S"))
# ground floor seen from the 3rd floor: drop everything outside 9 m down (the house stays at z=0)
# curtains at the living-room window
CURT = mat("Curtain teal", (0.06, 0.4, 0.42))
for y in (1.45, 3.55):
    SET.append(P.box((5.6, y, 1.4), (0.06, 0.28, 2.4), CURT, "Curtain"))
SET.append(P.box((5.52, 2.5, 0.83), (0.3, 1.9, 0.05), mat("Sill", (0.95, 0.93, 0.86)), "Sill"))
SET.append(P.cyl((5.52, 3.1, 0.86), (5.52, 3.1, 1.06), 0.09, mat("Pot blue", (0.3, 0.58, 0.72)), "Pot"))
SET.append(P.sphere((5.52, 3.1, 1.2), 0.16, mat("Plant", (0.22, 0.45, 0.22)), "Plant", (1, 1, 1.3)))
# landing outside the front door (dim stairwell light), where Mom will stand
SET.append(P.box((0, -1.1, -0.05), (2.2, 2.0, 0.1), mat("Landing tiles", (0.72, 0.7, 0.62)), "Landing"))
for x in (-1.1, 1.1):
    SET.append(P.box((x, -1.1, 1.35), (0.1, 2.0, 2.7), mat("Landing wall", (0.7, 0.78, 0.66)), "Landing wall"))
SET.append(P.box((0, -2.1, 1.35), (2.2, 0.1, 2.7), mat("Landing wall", (0.7, 0.78, 0.66)), "Landing wall"))
land_light = P.area_light((0, -1.1, 2.6), (0, -1.1, 0), 40, 0.6, (1.0, 0.95, 0.8), name="Landing light")
SET.append(P.box((0, -1.1, 2.75), (2.3, 2.1, 0.1), mat("Landing ceiling", (0.6, 0.62, 0.58)), "Landing ceiling"))
for k in range(5):                                               # the banister of the stairs going down
    SET.append(P.box((0.8, -0.4 - k * 0.3, 0.5), (0.04, 0.04, 1.0), mat("Banister", (0.35, 0.25, 0.18)), "Banister bar"))
SET.append(P.box((0.8, -1.0, 1.0), (0.07, 1.4, 0.06), mat("Banister", (0.35, 0.25, 0.18)), "Banister rail"))
for t_, v in ((0, 40), (64.6, 40), (64.65, 0), (84, 0)):        # the stairwell is dark too
    land_light.data.energy = v
    land_light.data.keyframe_insert("energy", frame=int(round(t_ * 24)) + 1)
# the stove on the kitchen counter (right of the sink), knobs on the front
STOVE = (-1.3, 0.32)
SET.append(P.box((STOVE[0], STOVE[1], 0.955), (0.6, 0.52, 0.03), mat("Hob", (0.12, 0.12, 0.14)), "Hob"))
for dx in (-0.14, 0.14):
    for dy in (-0.12, 0.12):
        SET.append(P.cyl((STOVE[0] + dx, STOVE[1] + dy, 0.97), (STOVE[0] + dx, STOVE[1] + dy, 0.99), 0.07,
                         mat("Burner", (0.3, 0.3, 0.32)), "Burner"))
knobs = []
for k, dx in enumerate((-0.2, -0.07, 0.07, 0.2)):
    kn = P.cyl((STOVE[0] + dx, 0.63, 0.84), (STOVE[0] + dx, 0.67, 0.84), 0.025, mat("Knob", (0.9, 0.9, 0.88)), "Knob")
    SET.append(kn)
    knobs.append(kn)
SET.append(P.cyl((STOVE[0] - 0.14, STOVE[1] - 0.12, 0.99), (STOVE[0] - 0.14, STOVE[1] - 0.12, 1.12), 0.09,
                 mat("Kettle", (0.85, 0.3, 0.25)), "Kettle"))
# the gas knob (front left) is on: it turns off at B["knob"]
gas = knobs[3]                     # front right: the side I come from
gas.rotation_mode = "XYZ"
for t_, a in ((0, 90), (B["knob"], 90), (B["knob"] + 0.4, 0), (END, 0)):
    gas.rotation_euler = (0, math.radians(a), 0)
    gas.keyframe_insert("rotation_euler", index=1, frame=fr(t_))
# a wall clock in the living room (its hands are not readable; the corner clock tells the time)
SET.append(P.cyl((0.78, 3.6, 2.0), (0.8, 3.6, 2.0), 0.18, mat("Clock face", (0.97, 0.96, 0.9)), "Clock", 24))

# TV screen: the evening news, then the weather (rain tomorrow); off when the power goes
TEX = os.path.join(HERE, "textures")


def screen_mat(name, img, strength=1.3):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(TEX, img))
    nt.links.new(tx.outputs[0], em.inputs[0])
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    return m


def show(o, spans):
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=1)
    for a, b in spans:
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=fr(a))
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=fr(b))


tv_news = P.plane((3.2, 0.35, 1.05), (1.22, 0.68), screen_mat("TV news", "tv_news.png"), (math.pi / 2, 0, math.pi), "TV screen news")
tv_rain = P.plane((3.2, 0.351, 1.05), (1.22, 0.68), screen_mat("TV rain", "tv_rain.png"), (math.pi / 2, 0, math.pi), "TV screen rain")
SET += [tv_news, tv_rain]
show(tv_news, [(0, B["tv"] - 0.4)])
show(tv_rain, [(B["tv"] - 0.4, B["dark"])])

# lights: the flat goes dark at B["dark"] (a flicker first) and comes back at B["power_back"]
ROOM_LIGHTS = [li for room in h.lights.values() for li, e, _ in room]
for li in ROOM_LIGHTS:
    e = li.data.energy
    for t_, v in ((0, 1), (B["flicker"], 1), (B["flicker"] + 0.08, 0.2), (B["flicker"] + 0.2, 1), (B["flicker"] + 0.45, 0.1),
                  (B["flicker"] + 0.55, 0.9), (B["dark"], 0.9), (B["dark"] + 0.04, 0.0), (B["power_back"], 0.0),
                  (B["power_back"] + 0.08, 0.6), (B["power_back"] + 0.2, 0.1), (B["power_back"] + 0.35, 1.0),
                  (B["dark2"] - 0.5, 1.0), (B["dark2"] - 0.4, 0.3), (B["dark2"] - 0.25, 1.0), (B["dark2"], 0.8),
                  (B["dark2"] + 0.04, 0.0), (END, 0.0)):
        li.data.energy = e * v
        li.data.keyframe_insert("energy", frame=fr(t_))
    if li.data.animation_data and li.data.animation_data.action:
        for fc in getattr(li.data.animation_data.action, "fcurves", []):
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"
for o in bpy.data.objects:
    if "ceiling lamp" in o.name:
        show(o, [(0, B["dark"]), (B["power_back"] + 0.2, B["dark2"])])
# moonlight / street light through the windows: enough to see in the dark (cool), plus the warm room key
moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
sc.collection.objects.link(moon)
moon.data.energy, moon.data.color = 0.5, (0.55, 0.65, 1.0)
moon.rotation_euler = (math.radians(60), 0, math.radians(100))
key = bpy.data.objects.new("Key", bpy.data.lights.new("Key", "SUN"))   # clean light bands on the bodies
sc.collection.objects.link(key)
key.data.energy, key.data.color = 1.6, (1.0, 0.9, 0.78)
key.rotation_euler = (math.radians(55), 0, math.radians(-35))
for li in ROOM_LIGHTS:                                # soft ceiling lights: no grainy shadows, no bright blotches
    li.data.use_shadow = False
    if li.data.animation_data and li.data.animation_data.action:
        for fc in getattr(li.data.animation_data.action, "fcurves", []):
            for k in fc.keyframe_points:
                k.co.y *= 0.45

# ------------------------------------------------------------------ cast: big round heads, big white eyes, blush
LIGHT_CLOTHES = {"nina": {"sweater": (0.55, 0.72, 0.9), "pants": (0.86, 0.5, 0.58)},
                 "mom": {"sweater": (0.85, 0.55, 0.35), "pants": (0.25, 0.28, 0.4)},
                 "me": {"jacket": (0.45, 0.62, 0.45), "jeans": (0.3, 0.36, 0.55)}}
SKIN = (1.0, 0.86, 0.74)
CH = {}
for key in ("me", "nina", "mom"):
    ch = C.spawn(key)
    CH[key] = ch
    rig = ch.rig
    if key != "me":
        rig.pose.bones["head"].scale = (1.3, 1.3, 1.3)
        for s_ in "lr":
            rig.pose.bones[f"eye_{s_}"].scale = (1.2, 1.2, 1.2)
    for o in ch.objects:
        if o.name.startswith((f"{ch.name} pupil", f"{ch.name} glint")):
            o.scale = (0.7, 1.0, 0.7)
        for sl in getattr(o, "material_slots", []):
            m = sl.material
            if not m or not m.use_nodes:
                continue
            n = m.name.lower()
            col = next((v for k_, v in LIGHT_CLOTHES[key].items() if k_ in n), None)
            if col is None and ("skin" in n or n.endswith((".body", ".ears", ".lips"))):
                col = SKIN
            b = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
            if col and b:
                for l_ in list(b.inputs["Base Color"].links):
                    m.node_tree.links.remove(l_)
                b.inputs["Base Color"].default_value = (*col, 1)
for key in ("nina", "mom"):
    hair = bpy.data.objects.get(f"{CH[key].name} hair")
    if hair:
        hair.location.z += 0.025
# no glossy knit: drop the normal maps of the clothes (they give white specks in the flat look)
for ch in CH.values():
    for o in ch.objects:
        for sl in getattr(o, "material_slots", []):
            m = sl.material
            if m and m.use_nodes:
                for b in m.node_tree.nodes:
                    if b.type == "BSDF_PRINCIPLED":
                        for l_ in list(b.inputs["Normal"].links):
                            m.node_tree.links.remove(l_)
                        b.inputs["Roughness"].default_value = 1.0
                        for l_ in list(b.inputs["Roughness"].links):
                            m.node_tree.links.remove(l_)
                        # cloth shaders end in a mix (alpha cut-out): wire the BSDF straight out so the cel look
                        # applies (otherwise the knit stays glossy)
                        outn = next((x for x in m.node_tree.nodes if x.type == "OUTPUT_MATERIAL"), None)
                        if outn and outn.inputs["Surface"].is_linked and \
                                outn.inputs["Surface"].links[0].from_node.type == "MIX_SHADER" and "hair" not in m.name.lower():
                            m.node_tree.links.new(b.outputs[0], outn.inputs["Surface"])
# pink cheeks
sc.frame_set(1)
BLUSH = mat("Blush", (1.0, 0.55, 0.6))
for key in ("nina", "mom"):
    ch = CH[key]
    head_c = bpy.data.objects[f"{ch.name} head"].matrix_world.translation
    for s_ in "lr":
        p = bpy.data.objects[f"{ch.name} eye {s_}"].matrix_world.translation.copy()
        out = p - head_c
        out.z = 0
        out.normalize()
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, location=p + Vector((0, 0, -0.055)) + out * 0.02,
                                             segments=16, ring_count=8)
        bl = bpy.context.object
        bl.name = f"{ch.name} blush {s_}"
        bl.scale = (1.0, 0.35, 0.65)
        bl.rotation_euler = (0, 0, math.atan2(out.y, out.x) + math.pi / 2)
        bl.data.materials.append(BLUSH)
        mw = bl.matrix_world.copy()
        bl.parent, bl.parent_type, bl.parent_bone = ch.rig, "BONE", "head"
        bl.matrix_world = mw
        ch.objects.append(bl)

WALK_V = 1.73


class Path:
    def __init__(self, pts):
        self.pts = pts

    def at(self, t):
        p = self.pts
        if t <= p[0][0]:
            return Vector(p[0][1]), p[0][2]
        for (t0, a, fa), (t1, b, fb) in zip(p, p[1:]):
            if t0 <= t <= t1:
                u = (t - t0) / max(1e-6, t1 - t0)
                return Vector(a).lerp(Vector(b), u), fa + (fb - fa) * u
        return Vector(p[-1][1]), p[-1][2]

    def place(self, f0):
        return lambda j: (tuple(self.at((f0 + j - 1) / FPS)[0]), self.at((f0 + j - 1) / FPS)[1])


def walk_speed(path, t0, t1):
    a, _ = path.at(t0)
    b, _ = path.at(t1)
    pts = [p for p in path.pts if t0 <= p[0] <= t1]
    d = sum((Vector(q[1]) - Vector(p[1])).length for p, q in zip(pts, pts[1:])) or (b - a).length
    return max(0.55, min(1.2, d / (t1 - t0) / WALK_V))


TL = {k: MO.Timeline(CH[k], FPS) for k in CH}


def act(who, clip, t0, t1, path, blend=12, **kw):
    c = CLIPS[clip]
    sp = kw.get("speed", 1.0)
    src0 = kw.pop("src_from", 0.0)
    walking = kw.get("in_place") and kw.get("loop")
    avail = (c.seconds - src0) / sp
    pieces = [(t0, t1, src0)]
    if not walking and t1 - t0 > avail - 0.3:
        kw.pop("loop", None)
        piece = max(1.5, min(7.0, (c.seconds - 0.6) / sp))
        pieces, t, k = [], t0, 0
        while t < t1 - 0.05:
            s0 = src0 if k == 0 else (0.3 + 0.37 * k) % max(0.31, c.seconds - piece * sp - 0.1)
            pieces.append((t, min(t1, t + piece), s0))
            t += piece - 20 / FPS
            k += 1
    for k, (a, b, s0) in enumerate(pieces):
        f0, f1 = fr(a), fr(b) + (20 if k < len(pieces) - 1 else 0)
        kk = dict(kw)
        kk["place"] = path.place(f0)
        bl = (blend if k == 0 else 20) if TL[who].segs else 0
        TL[who].add(c, f0, f1 - f0, blend=bl, match=0.5 if bl else 0, src_from=s0, **kk)


# facing: 0 = +Y, 90 = -X, 180 = -Y, -90 = +X
ME = Path([(0, (2.5, 1.45, 0), -68), (B["vision"] + 0.2, (2.5, 1.45, 0), -68), (42.4, (1.1, 1.85, 0), 67),
           (43.6, (-0.25, 1.95, 0), 94), (44.6, (-0.25, 1.95, 0), 142), (45.6, (-0.7, 1.35, 0), 150),
           (B["knock1"], (-0.7, 1.35, 0), 150), (B["knock1"] + 1.0, (-0.4, 1.55, 0), 300), (B["knock1"] + 1.8, (-0.3, 1.6, 0), 205),
           (B["to_door"], (-0.3, 1.6, 0), 205), (B["to_door"] + 0.8, (-0.25, 1.25, 0), 190),
           (B["to_door"] + 2.0, (-0.15, 0.92, 0), 180), (B["close"] + 0.6, (-0.15, 0.92, 0), 180),
           (B["close"] + 1.8, (-0.15, 1.4, 0), 64), (END, (-0.15, 1.4, 0), 64)])
NI = Path([(0, (5.05, 2.5, 0), 90), (B["to_kitchen"] - 0.3, (5.05, 2.5, 0), 90), (B["to_kitchen"] + 0.3, (4.75, 2.4, 0), 95),
           (B["to_kitchen"] + 2.3, (2.0, 2.7, 0), 84), (B["to_kitchen"] + 3.2, (1.0, 2.15, 0), 115),
           (B["to_kitchen"] + 4.0, (0.0, 1.8, 0), 108), (B["to_kitchen"] + 4.8, (-1.0, 1.6, 0), 130),
           (B["to_kitchen"] + 5.4, (-1.15, 1.05, 0), 175),
           (B["grab"] + 2.2, (-1.15, 1.05, 0), 175), (B["grab"] + 3.0, (-1.6, 1.5, 0), 260), (68.6, (-1.6, 1.5, 0), 260),
           (69.4, (-1.5, 1.85, 0), 348), (70.2, (-1.45, 2.15, 0), 360), (71.0, (-1.45, 2.2, 0), 213),
           (END, (-1.45, 2.2, 0), 213)])
MOM = Path([(0, (0.0, -0.7, 0), 0), (END, (0.0, -0.7, 0), 0)])

# me (the camera): stand, follow Nina into the hall, run into the kitchen, later to the front door
act("me", "breathing_idle", 0.0, B["vision"] + 0.2, ME)
act("me", "walking", B["vision"] + 0.2, 43.6, ME, in_place=True, loop=True, speed=walk_speed(ME, B["vision"] + 0.2, 43.6), blend=12)
act("me", "breathing_idle", 43.6, 44.6, ME, blend=12)
act("me", "walking", 44.6, 45.8, ME, in_place=True, loop=True, speed=0.7, blend=8)
act("me", "breathing_idle", 45.8, B["knock1"], ME, blend=14)
act("me", "walking", B["knock1"], B["knock1"] + 1.8, ME, in_place=True, loop=True, speed=0.45, blend=10)
act("me", "breathing_idle", B["knock1"] + 1.8, B["to_door"], ME, blend=14)
act("me", "walking", B["to_door"], B["to_door"] + 2.0, ME, in_place=True, loop=True, speed=walk_speed(ME, B["to_door"], B["to_door"] + 2.0), blend=12)
act("me", "opening_door_inwards", B["to_door"] + 2.0, B["close"] - 0.2, ME, in_place=True, blend=12, speed=0.9)
act("me", "breathing_idle", B["close"] - 0.2, B["close"] + 0.6, ME, blend=16)
act("me", "walking", B["close"] + 0.6, B["close"] + 1.9, ME, in_place=True, loop=True, speed=0.5, blend=12)
act("me", "breathing_idle", B["close"] + 1.9, END, ME, blend=16)
# Nina: at the window on her phone, the TV, the dark, to the stove, the grab, the talk, the door, the phone
tk = B["to_kitchen"]
act("nina", "breathing_idle", 0.0, 18.4, NI)
act("nina", "thinking", 18.4, 21.6, NI, blend=20, speed=0.85)
act("nina", "breathing_idle", 21.6, 30.4, NI, blend=20)
act("nina", "nervously_look_around", 30.4, 33.2, NI, blend=14, speed=0.85)
act("nina", "breathing_idle", 33.2, B["dark"] + 0.2, NI, blend=16)
act("nina", "nervously_look_around", B["dark"] + 0.2, tk - 0.3, NI, blend=10)
act("nina", "walking", tk - 0.3, tk + 5.5, NI, in_place=True, loop=True, speed=walk_speed(NI, tk + 0.3, tk + 5.4), blend=12)
act("nina", "reloading", tk + 5.5, B["grab"], NI, blend=14, speed=0.7)
act("nina", "terrified", B["grab"], B["grab"] + 2.2, NI, blend=6, src_from=0.2)
act("nina", "walking", B["grab"] + 2.2, B["grab"] + 3.0, NI, in_place=True, loop=True, speed=0.5, blend=10)
act("nina", "hands_forward_gesture", B["grab"] + 3.0, 51.6, NI, blend=14, speed=0.8)
act("nina", "breathing_idle", 51.6, 58.8, NI, blend=20)
act("nina", "thinking", 58.8, 62.4, NI, blend=20, speed=0.85)
act("nina", "breathing_idle", 62.4, B["dark2"], NI, blend=20)
act("nina", "nervously_look_around", B["dark2"], 68.6, NI, blend=12, in_place=True)
act("nina", "walking", 68.6, 71.0, NI, in_place=True, loop=True, speed=walk_speed(NI, 68.6, 70.2), blend=12)
act("nina", "breathing_idle", 71.0, B["knock2"], NI, blend=16, speed=0.8)      # frozen, listening
act("nina", "terrified", B["knock2"], END, NI, blend=8, src_from=0.2)
# Mom on the landing
act("mom", "breathing_idle", 0.0, 69.4, MOM)
act("mom", "head_nod_yes", 69.4, 72.2, MOM, blend=26, speed=0.75)
act("mom", "breathing_idle", 72.2, END, MOM, blend=18, src_from=2.0)

for k, tl in TL.items():
    tl.build()
if "--probe" in sys.argv:
    for f in (1700, 1745, 1760, 1780, 1800):
        sc.frame_set(f)
        print("PROBE", f, round(math.degrees(CH["nina"].rig.rotation_euler.z) - 180, 1), tuple(round(v, 2) for v in CH["nina"].rig.location),
              NI.at((f - 1) / FPS))
    sys.exit(0)
STAND = {"me": [(0.4, B["vision"] - 0.2), (46.4, B["knock1"] - 0.4), (B["knock1"] + 2.4, B["to_door"] - 0.4), (B["close"] + 2.9, END)],
         "nina": [(0.4, 29.9), (30.9, B["dark"] - 0.1), (52.6, 58.6), (71.8, B["knock2"] - 0.6)],
         "mom": [(0.4, END)]}
LOCKS = {}
for k, spans in STAND.items():
    for a, b in spans:
        fa, fb = fr(a), min(N, fr(b))
        MO.foot_lock(CH[k], fa, fb, free=[(x, y) for x, y in TL[k].transitions if fa <= x and y <= fb])
        rg = CH[k].rig
        LOCKS.setdefault(k, []).append(dict(fa=fa, fb=fb, ra=0 if fa <= 1 else 16, rb=0 if fb >= N else 16,
                                            tg={}, pole={}, angle={}))
        for s_ in "lr":
            ikc = rg.pose.bones[f"calf_{s_}"].constraints[-1]
            LOCKS[k][-1]["tg"][s_], LOCKS[k][-1]["pole"][s_] = ikc.target, ikc.pole_target
            LOCKS[k][-1]["angle"][s_] = ikc.pole_angle
            rg.pose.bones[f"calf_{s_}"].constraints.remove(ikc)
            rg.pose.bones[f"foot_{s_}"].constraints.remove(rg.pose.bones[f"foot_{s_}"].constraints[-1])


def lock_weight(wn, f):
    if not (wn["fa"] <= f <= wn["fb"]):
        return 0.0
    u = 1.0
    if wn["ra"]:
        u = min(u, (f - wn["fa"]) / wn["ra"])
    if wn["rb"]:
        u = min(u, (wn["fb"] - f) / wn["rb"])
    return MO.smooth(u)


REC = {(k, s_): {"loc": [], "rot": [], "pole": []} for k in LOCKS for s_ in "lr"}
for f in range(1, N + 1):
    sc.frame_set(f)
    for k, wins in LOCKS.items():
        wn = next((wn for wn in wins if wn["fa"] <= f <= wn["fb"]), None)
        if wn is None:
            continue
        for s_ in "lr":
            mw = wn["tg"][s_].matrix_world
            REC[(k, s_)]["loc"].append((f, mw.translation.copy()))
            REC[(k, s_)]["rot"].append((f, mw.to_quaternion()))
            REC[(k, s_)]["pole"].append((f, wn["pole"][s_].matrix_world.translation.copy()))
for k, wins in LOCKS.items():
    rg = CH[k].rig
    for s_ in "lr":
        R_ = REC[(k, s_)]
        e_ = P.empty(f"{rg.name}_lock_foot_{s_}")
        e_.rotation_mode = "QUATERNION"
        pe_ = P.empty(f"{rg.name}_lock_knee_{s_}")
        for ob, chans in ((e_, (("location", 3, R_["loc"]), ("rotation_quaternion", 4, R_["rot"]))),
                          (pe_, (("location", 3, R_["pole"]),))):
            ob.animation_data_create()
            act_ = bpy.data.actions.new(ob.name + "Action")
            ob.animation_data.action = act_
            for path_, nc, pts in chans:
                for c in range(nc):
                    MO._fc(ob, act_, path_, c, [(f, v[c]) for f, v in pts])
        ik = rg.pose.bones[f"calf_{s_}"].constraints.new("IK")
        ik.target, ik.chain_count, ik.use_tail, ik.use_rotation = e_, 2, True, False
        ik.pole_target, ik.pole_angle = pe_, wins[0]["angle"][s_]
        cr = rg.pose.bones[f"foot_{s_}"].constraints.new("COPY_ROTATION")
        cr.target = e_
        keys = sorted({f for wn in wins for f in (wn["fa"] - 1, wn["fa"], wn["fa"] + wn["ra"], wn["fb"] - wn["rb"], wn["fb"],
                                                 wn["fb"] + 1) if 1 <= f <= N} |
                      {f for wn in wins for f in range(wn["fa"], wn["fa"] + wn["ra"])} |
                      {f for wn in wins for f in range(wn["fb"] - wn["rb"], wn["fb"] + 1)})
        for c_ in (ik, cr):
            for f in keys:
                c_.influence = max(lock_weight(wn, f) for wn in wins)
                c_.keyframe_insert("influence", frame=f)

# ------------------------------------------------------------------ props in hands (before the faces: arm IKs)
PH = P.mat("Phone body", (0.08, 0.08, 0.1), 0.3)


def in_hand(name, who, t_ref, size, local=(0, 0.09, -0.02), hand="hand_l", m=PH):
    rig = CH[who].rig
    sc.frame_set(fr(t_ref))
    hm = rig.matrix_world @ rig.pose.bones[hand].matrix
    o = P.box(tuple(hm.translation + hm.to_3x3() @ Vector(local)), size, m, name)
    o.rotation_euler = hm.to_euler()
    mw = o.matrix_world.copy()                  # bone parenting (CHILD_OF on a pose bone put the phone metres away)
    o.parent, o.parent_type, o.parent_bone = rig, "BONE", hand
    o.matrix_world = mw
    SET.append(o)
    return o


def arm_ik(who, side, keys, target_fn, pole_off, name):
    """The forearm reaches a target (IK, chain 2) with eased influence keys [(t, w)]."""
    rig = CH[who].rig
    tg = P.empty(f"{name} target")
    pl = P.empty(f"{name} pole")
    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS
        if not any(w > 0 for _, w in keys if abs(_ - t) < 3.0):
            continue
        sc.frame_set(f)
        p = target_fn(t)
        for i in range(3):
            tg.location[i] = p[i]
        tg.keyframe_insert("location", frame=f)
        hm = rig.matrix_world @ rig.pose.bones["head"].head
        q = rig.matrix_world.to_3x3() @ Vector(pole_off)
        pl.location = hm + q
        pl.keyframe_insert("location", frame=f)
    ik = rig.pose.bones[f"lowerarm_{side}"].constraints.new("IK")
    ik.target, ik.chain_count, ik.use_tail, ik.pole_target = tg, 2, True, pl
    ik.pole_angle = math.radians(-90 if side == "r" else 90)
    for t_, w in keys:
        ik.influence = w
        ik.keyframe_insert("influence", frame=max(1, fr(t_)))
    return ik


def head_w(who):
    rig = CH[who].rig
    return rig.matrix_world @ rig.pose.bones["head"].head


# Nina's phone: at her ear for the call; at the end she holds it up in front of her chest, screen towards me
r1, r2 = B["ring1"], B["knock2"]
screen_call = screen_mat("Phone call mom", "call_mom.png", 1.6)


def phone_obj(name):
    o = P.box((0, 0, 0), (0.08, 0.16, 0.012), PH, name)
    sc_ = P.plane((0, 0, 0), (0.072, 0.15), screen_call, name=name + " screen")
    sc_.parent = o
    sc_.location = (0, 0, 0.0065)            # screen on the phone's +Z face
    SET.extend([o, sc_])
    return o, sc_


# the call: the phone rides on her HEAD at the left ear (always visible, never inside the big head);
# her left hand reaches it by IK and holds its lower half
sc.frame_set(fr(16.0))
rgN = CH["nina"].rig
hbm = rgN.matrix_world @ rgN.pose.bones["head"].matrix
R3 = rgN.matrix_world.to_3x3().normalized()
ear = head_w("nina") + R3 @ Vector((0.2, 0.0, 0.13))            # +X = her left, +Z up (big head, ear high)
nina_phone = P.box((0, 0, 0), (0.08, 0.16, 0.014), PH, "Nina phone")
SET.append(nina_phone)
z_ = (R3 @ Vector((1, 0, 0))).normalized()                        # screen faces out to her left
y_ = Vector((0, 0, 1))
x_ = y_.cross(z_).normalized()
y_ = z_.cross(x_).normalized()
Mp = Matrix((x_, y_, z_)).transposed().to_4x4()
Mp.translation = ear
nina_phone.matrix_world = Mp
nina_phone.parent, nina_phone.parent_type, nina_phone.parent_bone = rgN, "BONE", "head"
nina_phone.matrix_world = Mp
show(nina_phone, [(B["ring1"] + 0.9, 17.9)])
arm_ik("nina", "l", [(0, 0), (r1 + 0.4, 0), (r1 + 1.5, 1), (17.4, 1), (18.3, 0), (END, 0)],
       lambda t: nina_phone.matrix_world @ Vector((0.0, -0.1, 0.03)),       # wrist just below the phone
       (0.25, 0.1, -0.8), "Nina phone arm")
lighter = in_hand("Lighter", "nina", B["lighter"] + 0.5, (0.03, 0.07, 0.02), hand="hand_r",
                  m=P.mat("Lighter red", (0.85, 0.15, 0.12), 0.4))
show(lighter, [(tk + 4.6, B["grab"] + 1.0)])

# ------------------------------------------------------------------ faces, heads, eyes
PRESENT = {"me": [(0, END)], "nina": [(0, END)], "mom": []}          # nobody is behind the door
WORRY = {"me": [(0, 0.2)], "nina": [(0, 0.0), (18.4, 0.8), (26.8, 1.2), (33.0, 1.0), (B["dark"], 1.8), (tk + 0.5, 0.8),
                                    (B["grab"], 2.0), (52, 1.0), (57.8, 0.4), (63.4, 0.3), (B["dark2"], 1.8), (r2, 2.2)],
         "mom": [(0, 0.0)]}
SMILE = {"nina": [(0, 0.5), (12.0, 0.4), (18.4, 0.0), (62.6, 0.4), (B["dark2"], 0.0)], "mom": [(0, 0.8)]}
BROWS = {"nina": [(0, "neutral"), (18.4, "worried"), (25.6, "surprised"), (29.2, "worried"), (B["dark"], "surprised"),
                  (tk, "worried"), (B["grab"], "surprised"), (51.0, "worried"), (62.6, "neutral"), (B["dark2"], "surprised"), (67.0, "worried"), (r2, "surprised")],
         "mom": [(0, "neutral")]}


def curve(pts, t):
    v = pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:] + [(999, pts[-1][1])]):
        if a <= t < b:
            v = va + (vb - va) * ease((t - a) / 0.8)
    return v


def step(pts, t):
    v = pts[0][1]
    for a, va in pts:
        if t >= a:
            v = va
    return v


LOOKE = {}
for who in ("nina", "mom"):
    e_ = P.empty(f"Look {who}")
    LOOKE[who] = e_
    for bn, inf in (("head", 0.6), ("neck_01", 0.3)):
        c_ = CH[who].rig.pose.bones[bn].constraints.new("DAMPED_TRACK")
        c_.target, c_.track_axis, c_.influence = e_, "TRACK_Z", inf
        if who == "nina":       # the clips own her head while she cowers and opens the door
            for t_, k_ in ((0, 1), (B["grab"] - 0.1, 1), (B["grab"] + 0.3, 0), (B["grab"] + 2.0, 0), (B["grab"] + 2.8, 1),
                           (67.6, 1), (68.0, 0.3), (69.6, 0.3), (70.2, 1)):
                c_.influence = inf * k_
                c_.keyframe_insert("influence", frame=max(1, fr(t_)))
HEAD = {}
for f in range(1, N + 1):
    sc.frame_set(f)
    HEAD[f] = {w_: (c.rig.matrix_world @ c.rig.pose.bones["head"].head).copy() for w_, c in CH.items()}
    HEAD[f]["nina_hand"] = (CH["nina"].rig.matrix_world @ CH["nina"].rig.pose.bones["hand_l"].tail).copy()
_ls = CH["me"].rig.pose.bones["head"].constraints.new("LIMIT_SCALE")     # my head never fills the lens
_ls.use_max_x = _ls.use_max_y = _ls.use_max_z = True
_ls.max_x = _ls.max_y = _ls.max_z = 0.001
_ls.owner_space = "LOCAL"
for o in CH["me"].objects:
    if o.name.startswith("Me ") and o.type == "MESH" and any(k in o.name for k in ("hair", "head", "eye", "pupil", "glint",
                                                                                   "lid", "brow", "mouth", "nose", "ear")):
        o.hide_render = True


def head(who, t):
    return HEAD[max(1, min(N, fr(t)))][who]


def nina_look(t):
    if r1 <= t < 18.4:
        return head("nina", t) + Vector((-1.5, 0.2, -0.4))           # listening to the phone
    if 26.4 <= t < 30.4:
        return Vector((3.2, 0.35, 1.05))                             # the TV
    if tk - 0.3 <= t < tk + 5.4:
        p, _ = NI.at(t + 0.8)
        return p + Vector((0, 0, 1.2))                               # where she walks
    if tk + 5.4 <= t < B["grab"]:
        return Vector((STOVE[0], STOVE[1], 0.95))
    if B["knock1"] <= t < 71.4 or 72.8 <= t < B["close"] + 0.6 or t >= r2:
        return Vector((0.0, -0.3, 1.45))                             # the front door
    return head("me", t)


def mom_look(t):
    return head("nina", t) if t < 72.4 else head("me", t)


PREV_T = {}
for f in range(1, N + 1):
    t = (f - 1) / FPS
    for who, e_ in LOOKE.items():
        hh = HEAD[f][who]
        tgt = nina_look(t) if who == "nina" else mom_look(t)
        d_ = (tgt - hh).normalized()
        if who in PREV_T:
            d_ = PREV_T[who].lerp(d_, 0.14).normalized()
        PREV_T[who] = d_.copy()
        e_.location = hh + d_ * 2.0
        e_.keyframe_insert("location", frame=f)
for who, ch in CH.items():
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        talk = speaking(who, t)
        st = dict(t=t, seed=ch.seed, worry=curve(WORRY[who], t), talking=talk, zombie=0.0,
                  brows=step(BROWS.get(who, [(0, "neutral")]), t))
        if who in SMILE:
            st["smile"] = curve(SMILE[who], t)
        if who in LOOKE:
            st["look_at"] = LOOKE[who].location.copy() if False else (nina_look(t) if who == "nina" else mom_look(t))
        ch.face_pose(f, t, st)
        if f == 1 or any(a <= t < b for a, b in PRESENT[who]) != any(a <= t - 1 / FPS < b for a, b in PRESENT[who]):
            ch.hide(f, not any(a <= t < b for a, b in PRESENT[who]))
    ch.flush()
# I open the front door (nobody), and close it again
door = h.doors["front"]
door.press_handle(fr(B["open"] - 0.25), hold=8)
door.swing(fr(B["open"]), fr(B["open"] + 0.9), 0, 95)
door.swing(fr(B["close"]), fr(B["close"] + 0.5), 95, 0)

# ------------------------------------------------------------------ POV camera on my head
def gaze(t):
    if t < 3.0:
        return head("nina", t) + Vector((0, 0, -0.1))
    if 3.0 <= t < 8.6:
        return Vector((5.7, 2.7, 1.45))                                    # the window, the lit flats across
    if 23.0 <= t < 30.4:
        return Vector((3.2, 0.35, 1.05))                                  # the TV
    if B["flicker"] <= t < B["dark"] + 0.6:
        return Vector((3.2, 2.5, 2.6))                                    # the ceiling lamp
    if tk - 0.3 <= t < B["vision"] + 0.6:
        return head("nina", t)
    if B["vision"] + 0.6 <= t < 44.6:
        return Vector((STOVE[0], 0.6, 1.0)) if t > 43.0 else head("nina", t) + Vector((0, 0, -0.3))
    if 44.6 <= t < B["knob"] + 0.6:
        return Vector((STOVE[0] + 0.05, 0.62, 0.9))                      # her hand, the lighter, the knob
    if 52.8 <= t < 55.0:
        return Vector((0.78, 3.6, 2.0)) if False else head("nina", t)
    if B["dark2"] <= t < B["dark2"] + 0.8:
        return Vector((-2.45, 1.8, 2.6))                                  # the lamp goes out again
    if B["knock1"] <= t < 71.4 or B["to_door"] <= t < B["open"] or B["close"] <= t < B["close"] + 0.8 or t >= r2:
        return Vector((0.0, 0.0, 1.35))                                   # the front door
    if B["open"] <= t < B["close"]:
        return Vector((0.0, -1.5, 1.25))                                  # the empty, dark landing
    return head("nina", t)


cam = bpy.data.objects.new("POV", bpy.data.cameras.new("POV"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 26
cam.data.clip_start = 0.06
yaw = pitch = None
prev_h = None
for f in range(1, N + 1):
    t = (f - 1) / FPS
    hh = HEAD[f]["me"]
    hh = hh if prev_h is None else prev_h.lerp(hh, 0.45)
    prev_h = hh.copy()
    g = gaze(t) - hh
    ty = math.atan2(-g.x, g.y)
    tp = math.atan2(g.z, Vector((g.x, g.y)).length)
    if yaw is None:
        yaw, pitch = ty, tp
    k = 0.3 if (44.4 <= t < 46.5 or B["knock2"] <= t < B["knock2"] + 0.8) else 0.14
    dyaw = (ty - yaw + math.pi) % (2 * math.pi) - math.pi
    yaw += dyaw * k
    pitch += (tp - pitch) * k
    fwd = Vector((-math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
    cam.location = hh + Vector((0, 0, 0.04)) + Vector((fwd.x, fwd.y, 0)).normalized() * 0.1
    cam.rotation_euler = (math.pi / 2 + pitch, 0, yaw)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)

# my right hand: grabs Nina's wrist (lighter), then turns the gas knob off
sc.frame_set(1)
op, cl = B["open"], B["close"]
arm_ik("me", "r", [(0, 0), (B["grab"] - 0.5, 0), (B["grab"], 1), (B["knob"] + 0.6, 1), (B["knob"] + 1.2, 0),
                   (op - 0.9, 0), (op - 0.3, 1), (op + 0.6, 1), (op + 1.1, 0), (cl - 0.5, 0), (cl - 0.1, 1), (cl + 0.4, 1),
                   (cl + 0.9, 0), (END, 0)],
       lambda t: ((CH["nina"].rig.matrix_world @ CH["nina"].rig.pose.bones["hand_r"].head).lerp(
           Vector((STOVE[0] + 0.2, 0.7, 0.84)), ease((t - (B["knob"] - 1.0)) / 0.8)) if t < 60 else
           door.handle.matrix_world.translation.copy()),          # one IK for all reaches (stacked IKs fight)
       (-0.5, 0.2, -0.5), "My grab arm")

# ------------------------------------------------------------------ look
sc.frame_set(1)
for m in bpy.data.materials:                     # toon_look gives anything named "*sweat*" a wet shine: not the jumpers
    if "sweater" in m.name:
        m.name = m.name.replace("sweater", "jumper")
T.toonify(sc, samples=int(os.environ.get("SAMPLES", "8")))
for m in bpy.data.materials:                     # eye whites and blush stay flat
    if " eye white" in m.name or m.name.startswith("Blush"):
        nt = m.node_tree
        nt.nodes.clear()
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (1, 1, 1, 1) if "eye" in m.name else (1.0, 0.5, 0.55, 1)
        nt.links.new(em.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
w = sc.world
w.use_nodes = True
_bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
_bg.inputs["Color"].default_value = (0.03, 0.04, 0.1, 1)
for attr, v in (("use_raytracing", False), ("shadow_ray_count", 1), ("shadow_step_count", 2)):
    if hasattr(sc.eevee, attr):
        setattr(sc.eevee, attr, v)
sc.view_settings.view_transform = "Standard"
sc.render.dither_intensity = 0.0
inked = [o for o in bpy.data.objects if o.type == "MESH" and not any(
    k in o.name.lower() for k in ("lash", "brow", "teeth", "tongue", "screen", "glass", "far window", "night sky",
                                   "pupil", "glint", "lid", "mouth", "blush", "rim cut"))]
T.ink(inked, 0.006)
sc.render.resolution_x, sc.render.resolution_y = 540, 960

args = sys.argv
if "--check" in args:
    rep = []
    for k, spans in STAND.items():
        r_ = []
        for a, b in spans:
            r_ += MO.check(CH[k], fr(a), min(N, fr(b)))
        rep.append(f"== {k}: {len(r_)} findings")
        rep += [str(x) for x in r_[:40]]
    open(os.path.join(HERE, "motion_report.txt"), "w").write("\n".join(rep) + "\n")
    print("\n".join(rep[:60]))
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "again.blend"))
if "--preview" in args:
    i = args.index("--preview")
    a, b, st_ = int(args[i + 1]), int(args[i + 2]), int(args[i + 3])
    sc.render.resolution_percentage = 50
    os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
    for f in range(a, b + 1, st_):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "preview", f"p_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
