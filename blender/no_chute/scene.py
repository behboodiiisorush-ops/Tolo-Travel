"""
«بدون چتر» — the whole film in one scene (story 0..46 s, frames 1..1104).

Arin (POV) and his cousin Kian fly in their private jet to skydive; Arin's big bodyguard is with them, two
pilots up front.  The door opens over the clouds; before Arin has buckled his parachute, Kian pushes him out.
Free fall: the jet flies away above, the parachute pack tumbles out of reach, the clouds rush up.

The jet stands at the origin (+Y forward); the sky world (clouds, ground) slides -Y.  After the push the
camera falls away from the jet (relative motion of a skydiver leaving a 55 m/s plane).

    python scene.py --still 100,400    (test stills into test/)
    python scene.py --save --render [--range a b]
"""

import math
import os
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: F401,F403,E402
from captions import END  # noqa: E402

F0, F1 = 1, int(END * FPS)
TEX = os.path.join(HERE, "textures")
V = 55.0                 # jet speed (m/s)
DOOR_OPEN = 18.4
PUSH = 30.7              # Kian's hands hit Arin
EXIT = 31.0              # Arin leaves the door
DOOR = Vector((-1.0, -2.6, 0.0))     # door centre on the left wall (floor level)
random.seed(4)


# ================================================================ helpers


def keep_scale(o, f, visible, size=1.0):
    o.scale = (size, size, size) if visible else (0.001, 0.001, 0.001)
    o.keyframe_insert("scale", frame=f)


def img_mat(name, path, strength=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Strength"].default_value = strength
    nt.links.new(tex.outputs["Color"], e.inputs["Color"])
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    return m


def plane(loc, size, rot, m, name):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, name)


def track(keys, t):
    if t <= keys[0][0]:
        return Vector(keys[0][1])
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if t <= tb:
            u = ease((t - ta) / (tb - ta)) if tb > ta else 1.0
            return Vector(va).lerp(Vector(vb), u)
    return Vector(keys[-1][1])


def grab(objs_before):
    return [o for o in bpy.data.objects if o not in objs_before and o.parent is None]


def look_angles(src, dst):
    """camera (yaw, pitch) in degrees to look from src at dst (yaw 0 = +Y, +90 = -X)."""
    d = Vector(dst) - Vector(src)
    yaw = math.degrees(math.atan2(-d.x, d.y))
    pitch = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
    return yaw, pitch


def fall(tau):
    """skydiver relative to the jet, tau seconds after leaving it: (dx, dy, dz)"""
    tau = max(0.0, tau)
    dy = -V * tau + V * 3.0 * (1 - math.exp(-tau / 3.0))
    dz = -V * tau + V * 5.6 * (1 - math.exp(-tau / 5.6))
    dx = -1.6 * (1 - math.exp(-tau / 0.4)) - 0.8 * tau
    return Vector((dx, dy, dz))


# ================================================================ the jet


CEIL = 1.95


def build_cabin():
    cream = toon("Leather", (0.9, 0.8, 0.62), 0.08)
    wood = toon("Walnut", (0.42, 0.24, 0.12), 0.12)
    gold = toon("Gold trim", (0.95, 0.75, 0.25), 0.35)
    wall = toon("Cabin wall", (0.9, 0.87, 0.8), 0.06)
    carpet = toon("Cabin carpet", (0.35, 0.22, 0.3), 0.1)
    dark = toon("Cockpit dark", (0.12, 0.12, 0.14), 0.1)
    glass = glass_mat()
    box((0, 0.5, -0.05), (2.1, 10.5, 0.1), carpet, "Cabin floor")
    box((0, 0.5, CEIL), (2.1, 10.5, 0.1), wall, "Cabin ceiling")
    box((0, 0.5, CEIL - 0.07), (0.5, 9.0, 0.03), glow_mat("Ceiling light", (1.0, 0.92, 0.75), 0.9), "Ceiling light")
    for sx in (-1, 1):
        x = sx * 1.02
        box((x, 0.5, 0.35), (0.06, 10.5, 0.7), wall, "Lower wall")
        box((x - sx * 0.03, 0.5, 0.72), (0.04, 10.5, 0.04), gold, "Gold line")
        box((x, 0.5, (1.45 + CEIL) / 2), (0.06, 10.5, CEIL - 1.45), wall, "Upper wall")
        for y in [v * 0.9 - 3.6 for v in range(9)]:
            if sx < 0 and -3.2 < y < -2.0:
                continue                               # the door
            box((x, y, 1.05), (0.07, 0.42, 0.7), wall, "Window pillar")
            box((x - sx * 0.04, y + 0.45, 1.05), (0.03, 0.42, 0.62), glass, "Window")
        box((x - sx * 0.25, -0.4, 0.62), (0.35, 0.6, 0.05), wood, "Side table")
    # door frame on the left; the door plug itself (moves out and back)
    for yy in (-3.08, -2.12):
        box((-1.02, yy, 0.95), (0.1, 0.06, 1.9), gold, "Door frame")
    door = box((-1.02, -2.6, 0.95), (0.08, 0.9, 1.85), wall, "Door plug")
    box((-0.98, -2.6, 1.0), (0.02, 0.1, 0.25), gold, "Door handle")
    # club seats: Arin (0.45,-0.75) facing +Y, Kian (0.45,0.85) facing -Y, a table between
    seats = []
    for (x, y, back) in ((0.45, -0.75, -1), (0.45, 0.85, 1), (-0.45, -0.75, -1), (-0.45, 0.85, 1),
                         (0.5, -2.35, 0)):
        if back == 0:   # side bench of the bodyguard, facing the door (-X)
            box((x + 0.05, y, 0.42), (0.55, 0.9, 0.14), cream, "Bench")
            box((x + 0.32, y, 0.75), (0.1, 0.9, 0.6), cream, "Bench back")
            continue
        box((x, y, 0.42), (0.55, 0.55, 0.16), cream, "Seat")
        box((x, y + back * 0.3, 0.8), (0.55, 0.12, 0.7), cream, "Seat back")
        for sx in (-1, 1):
            box((x + sx * 0.3, y, 0.55), (0.08, 0.5, 0.2), wood, "Arm rest")
        seats.append((x, y))
    for x in (0.45, -0.45):
        box((x, 0.05, 0.68), (0.5, 0.6, 0.05), wood, "Club table")
        rod((x, 0.05, 0.1), (x, 0.05, 0.66), 0.04, gold, "Table leg")
    # glasses of juice on the table
    for k, x in enumerate((0.3, 0.6)):
        rod((x, 0.0 + k * 0.15, 0.71), (x, 0.0 + k * 0.15, 0.84), 0.03, toon("Juice", (0.98, 0.6, 0.1), 0.4),
            "Juice")
    # bulkhead to the cockpit with an open door
    for sx in (-1, 1):
        box((sx * 0.7, 3.6, 0.95), (0.6, 0.08, 1.9), wall, "Bulkhead")
    box((0, 3.6, (1.65 + CEIL) / 2), (0.8, 0.08, CEIL - 1.65), wall, "Bulkhead top")
    for sx in (-1, 1):
        box((sx * 0.7, 3.6, (1.9 + CEIL) / 2), (0.6, 0.08, max(0.01, CEIL - 1.9)), wall, "Bulkhead high")
    # cockpit: dark panel, windshield with sky
    box((0, 5.3, 0.7), (1.8, 0.6, 0.5), dark, "Instrument panel")
    for k in range(10):
        ball((-0.7 + k * 0.15, 5.0, 0.98), 0.03, glow_mat(f"Gauge {k % 3}", [(0.2, 1, 0.4), (1, 0.7, 0.2),
                                                                             (0.3, 0.6, 1)][k % 3], 3), "Gauge")
    box((0, 5.6, 1.35), (1.8, 0.05, 0.8), glass, "Windshield")
    for sx in (-1, 1):
        box((sx * 0.35, 4.6, 0.45), (0.5, 0.5, 0.12), dark, "Pilot seat")
        box((sx * 0.35, 4.35, 0.85), (0.5, 0.1, 0.8), dark, "Pilot seat back")
    box((0.1, 3.5, CEIL - 0.1), (0.22, 0.05, 0.12), dark, "Cabin speaker")
    bpy.ops.object.light_add(type="AREA", location=(0, 0.5, CEIL - 0.1))
    lt = bpy.context.object
    lt.data.size, lt.data.size_y = 1.6, 8.0
    lt.data.shape = "RECTANGLE"
    lt.data.energy = 45
    lt.data.color = (1.0, 0.92, 0.8)
    return dict(door=door, seats=seats)


def build_exterior():
    """outside of the jet, shown only once Arin is out (it would block the windows from inside)."""
    before = set(bpy.data.objects)
    white = toon("Jet white", (0.96, 0.96, 0.98), 0.2)
    gold = toon("Jet gold", (0.95, 0.72, 0.2), 0.3)
    dark = toon("Jet windows", (0.1, 0.12, 0.18), 0.2)
    box((0, 0.5, -0.25), (2.4, 11.0, 0.5), white, "Jet belly", bevel=0.2)
    box((0, 0.5, 2.15), (2.4, 11.0, 0.45), white, "Jet roof", bevel=0.2)
    box((1.15, 0.5, 0.95), (0.12, 11.0, 2.0), white, "Jet right side")
    box((-1.15, 2.2, 0.95), (0.12, 7.6, 2.0), white, "Jet left front")
    box((-1.15, -4.15, 0.95), (0.12, 2.1, 2.0), white, "Jet left back")
    box((-1.15, -2.6, 1.95), (0.12, 0.96, 0.15), white, "Jet over door")
    for sx in (-1, 1):
        box((sx * 1.22, 0.5, 0.75), (0.02, 11.0, 0.08), gold, "Jet stripe")
        for y in [v * 0.9 - 3.6 for v in range(9)]:
            if sx < 0 and -3.2 < y < -2.0:
                continue
            ball((sx * 1.22, y + 0.45, 1.1), 0.18, dark, "Jet window", scale=(0.2, 0.8, 1.1))
    ball((0, 6.3, 0.95), 1.25, white, "Jet nose", scale=(1.0, 1.6, 1.0))
    ball((0, 5.95, 1.35), 0.8, dark, "Jet cockpit glass", scale=(1.25, 1.3, 0.55))
    ball((0, -5.6, 1.1), 1.2, white, "Jet tail cone", scale=(0.9, 2.2, 0.85))
    box((0, -6.8, 2.8), (0.12, 2.0, 2.4), white, "Tail fin")
    box((0, -7.2, 3.9), (3.2, 1.2, 0.1), white, "Tail plane")
    for sx in (-1, 1):
        box((sx * 4.6, 0.2, 0.0), (7.0, 2.6, 0.14), white, "Wing")
        box((sx * 8.0, 0.0, 0.5), (0.1, 1.2, 1.0), gold, "Winglet")
        bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=2.2, location=(sx * 1.9, -4.4, 1.6),
                                            rotation=(D(90), 0, 0), vertices=24)
        finish(bpy.context.object, white, "Engine", True)
    root = empty("Jet exterior")
    for o in grab(before):
        if o is not root:
            parent_keep(o, root)
    return root


# ================================================================ sky world


def build_sky(world):
    before = set(bpy.data.objects)
    g = plane((0, 4000, -4000), (40000, 40000), (0, 0, 0), img_mat("Fields", os.path.join(TEX, "fields.png"), 0.9),
              "Ground")
    rnd = random.Random(8)
    cloud_m = toon("Cloud", (0.98, 0.98, 1.0), 0.9)
    shade_m = toon("Cloud shade", (0.85, 0.88, 0.95), 0.7)
    # a broken cloud layer 250-450 m below the jet, along the whole flight + far around
    for k in range(260):
        cx = rnd.uniform(-900, 900)
        cy = rnd.uniform(-1500, 3500)
        if abs(cx) < 60 and k % 3:      # keep the column under the door fairly busy but not solid
            cx += rnd.choice((-1, 1)) * 80
        cz = rnd.uniform(-450, -260)
        s = rnd.uniform(25, 70)
        for j in range(5):
            ball((cx + rnd.uniform(-s, s), cy + rnd.uniform(-s, s), cz + rnd.uniform(-s * 0.2, s * 0.25)),
                 s * rnd.uniform(0.5, 0.9), cloud_m if j % 2 == 0 else shade_m, "Cloud",
                 scale=(1.3, 1.2, 0.55), seg=12)
    # a few clouds right in the fall path, so they rush past the camera
    for k in range(14):
        cz = -230 - k * 22
        cy = 165 * 0 + 0      # the fall happens near the door column in world coords, see fall()
        ball((rnd.uniform(-60, 60), rnd.uniform(-40, 40), cz), rnd.uniform(18, 35), cloud_m, "Close cloud",
             scale=(1.4, 1.2, 0.5), seg=12)
    for o in grab(before):
        parent_keep(o, world)
    return g


# ================================================================ characters


def make_kian():
    look = dict(skin=(0.94, 0.74, 0.58), top=(0.12, 0.12, 0.16), sleeve=(0.12, 0.12, 0.16), pants=(0.85, 0.82, 0.75),
                shoes=(0.98, 0.98, 0.98), hair=(0.08, 0.05, 0.04), iris=(0.25, 0.18, 0.1), brow=1.25,
                collar=(0.95, 0.75, 0.25), cuff=(0.95, 0.75, 0.25), lid=0.25)
    p = Person("Kian", 0.95, 0.19, look)
    R, hc, head = p.R, p.head_c, p.p["head"]
    hair = toon("Kian hair", look["hair"])
    hair_cap(p, look["hair"], off=(0, -0.1, 0.18), scale=(1.02, 0.98, 0.95))
    p.add(ball(hc + Vector((0.25 * R, 0.55 * R, 0.85 * R)), 0.45 * R, hair, "quiff", scale=(1.3, 0.9, 0.7)), head)
    # gold watch
    hp = p.p["handL"].matrix_world.translation
    p.add(rod(hp + Vector((0, 0, 0.07)), hp + Vector((0, 0, 0.1)), 0.05, toon("Gold watch", (0.95, 0.75, 0.25), 0.5),
              "watch"), p.p["elbowL"])
    return p


def make_guard():
    look = dict(skin=(0.72, 0.52, 0.4), top=(0.06, 0.06, 0.08), pants=(0.06, 0.06, 0.08), shoes=(0.02, 0.02, 0.02),
                hair=(0.06, 0.05, 0.05), iris=(0.2, 0.15, 0.1), brow=1.5, width=1.65, belly=0.8,
                collar=(0.95, 0.95, 0.95), nose=(1.3, 1.2, 1.2), lid=0.4)
    p = Person("Guard", 1.0, 0.2, look)
    R, hc, head = p.R, p.head_c, p.p["head"]
    # sunglasses + earpiece, bald head, beard shadow
    lens = toon("Sunglasses", (0.02, 0.02, 0.03), 0.3)
    for sx in (-1, 1):
        p.add(ball(hc + Vector((sx * 0.37 * R, 0.95 * R, 0.1 * R)), 0.27 * R, lens, "sunglass",
                   scale=(1.2, 0.35, 0.8)), head)
    p.add(box(hc + Vector((0, 1.0 * R, 0.16 * R)), (0.3 * R, 0.04 * R, 0.05 * R), lens, "sunglass bridge"), head)
    p.add(ball(hc + Vector((0.97 * R, 0.0, -0.1 * R)), 0.09 * R, toon("Earpiece", (0.1, 0.1, 0.1)), "earpiece"),
          head)
    p.add(ball(hc + Vector((0, 0.45 * R, -0.62 * R)), 0.62 * R, toon("Beard shadow", (0.55, 0.38, 0.3)), "stubble",
               scale=(1.25, 1.0, 0.55)), head)
    p.add(box((0, 0.17 * p.s * 1.2, 0.86 * p.s + 0.42 * p.s), (0.08, 0.02, 0.4), toon("Tie", (0.4, 0.05, 0.08)),
              "tie"), p.p["torso"])
    return p


def make_pilot(i):
    p = Person(f"Pilot{i}", 1.0, 0.2, dict(skin=(0.9, 0.68, 0.52), top=(0.96, 0.96, 0.98), pants=(0.1, 0.12, 0.2),
                                           shoes=(0.05, 0.05, 0.05), hair=(0.2, 0.15, 0.1)))
    R, hc, head = p.R, p.head_c, p.p["head"]
    cap = toon("Pilot cap", (0.08, 0.1, 0.2))
    bpy.ops.mesh.primitive_cylinder_add(radius=1.02 * R, depth=0.4 * R, location=hc + Vector((0, 0, 0.75 * R)),
                                        vertices=28)
    p.add(finish(bpy.context.object, cap, "cap", smooth=True), head)
    p.add(ball(hc + Vector((0.9 * R, 0.1 * R, 0.05 * R)), 0.35 * R, toon("Headset", (0.1, 0.1, 0.1)), "headset"),
          head)
    return p


def chute_pack(name):
    before = set(bpy.data.objects)
    m = toon(f"{name} pack", (0.1, 0.25, 0.55), 0.2)
    o = toon(f"{name} orange", (0.98, 0.45, 0.08), 0.35)
    box((0, 0, 0), (0.34, 0.18, 0.46), m, f"{name} pack", bevel=0.05)
    box((0, 0.095, 0.05), (0.26, 0.02, 0.3), o, f"{name} flap")
    for sx in (-1, 1):
        rod((sx * 0.12, 0.1, 0.22), (sx * 0.12, 0.1, -0.22), 0.015, o, f"{name} strap")
    ball((0.13, 0.11, -0.15), 0.035, o, f"{name} handle")
    root = empty(name)
    for x in grab(before):
        if x is not root:
            parent_keep(x, root)
    root.rotation_mode = "XYZ"
    return root


# ================================================================ build + animate


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = F0, F1

    cab = build_cabin()
    ext = build_exterior()
    world = empty("World")
    build_sky(world)

    kian, guard = make_kian(), make_guard()
    pilots = [make_pilot(0), make_pilot(1)]
    my_pack = chute_pack("Arin chute")
    kian_pack = chute_pack("Kian chute")
    guard_pack = chute_pack("Guard chute")      # spare on the bench

    cam = make_camera(scene)
    cam.data.clip_end = 30000
    arms = POVArms(cam)
    rnd = random.Random(5)
    shake = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) for _ in range(F1 + 3)]

    seat_eye = (0.45, -0.85, 1.15)
    CAM_POS = [(0, seat_eye), (10.4, seat_eye), (11.0, (0.35, -0.8, 1.42)), (14.8, (0.35, -0.8, 1.42)),
               (15.4, seat_eye), (16.3, seat_eye), (17.2, (0.3, -0.95, 1.55)), (21.0, (0.3, -0.95, 1.55)),
               (22.2, (-0.05, -2.0, 1.55)), (23.3, (-0.55, -2.6, 1.55)), (24.2, (-0.7, -2.6, 1.5)),
               (PUSH, (-0.7, -2.6, 1.5))]
    CAM_YP = [(0, (0, -6)), (6.4, (0, -6)), (7.0, (6, 4)), (10.2, (6, 4)), (10.8, (178, -4)),
              (12.6, (160, 6)), (13.6, (160, -2)), (14.3, (150, -30)), (15.0, (20, -48)), (16.3, (0, -40)), (17.6, (100, -4)),
              (19.5, (115, 0)), (21.0, (115, 0)), (22.2, (110, -6)), (23.3, (90, -10)), (24.2, (88, -52)),
              (26.2, (85, -55)), (26.8, (40, -35)), (27.6, (10, -6)), (PUSH, (8, -4))]
    KIAN = [(0, (0.45, 0.85, 0)), (17.0, (0.45, 0.85, 0)), (17.6, (0.05, 0.6, 0)), (19.0, (-0.45, -1.7, 0)), (PUSH, (-0.55, -1.95, 0)),
            (EXIT + 0.6, (-0.75, -2.45, 0)), (END, (-0.75, -2.45, 0))]
    GUARD = [(0, (0.5, -2.35, 0)), (11.0, (0.5, -2.35, 0)), (11.6, (0.1, -2.0, 0)), (12.8, (0.0, -1.65, 0)),
             (15.0, (0.0, -1.65, 0)), (16.2, (0.6, -1.55, 0)), (29.6, (0.6, -1.55, 0)), (30.9, (-0.15, -1.55, 0)),
             (END, (-0.25, -1.75, 0))]

    for f in range(F0, F1 + 1):
        t = (f - 1) / FPS
        world.location.y = -V * t
        world.keyframe_insert("location", frame=f)
        keep_scale(ext, f, t >= EXIT + 0.25)

        # ---- cabin door: out 8 cm, then slides back along the fuselage
        u1, u2 = seg(t, DOOR_OPEN, DOOR_OPEN + 0.4), seg(t, DOOR_OPEN + 0.4, DOOR_OPEN + 1.3)
        cab["door"].location = (-1.02 - 0.12 * u1, -2.6 - 1.0 * u2, 0.95)
        cab["door"].keyframe_insert("location", frame=f)

        # ---- camera
        tau = t - EXIT
        if t < PUSH:
            pos = track(CAM_POS, t)
            yaw, pitch = track(CAM_YP, t)
            roll = 0.0
            amp = 0.12 + (0.8 if t > DOOR_OPEN else 0.0)      # the wind at the open door
        elif t < EXIT:
            u = (t - PUSH) / (EXIT - PUSH)
            pos = Vector((-0.7 - 0.6 * u, -2.6, 1.5 - 0.1 * u))
            yaw, pitch, roll = 8 - 6 * u, -4 + 6 * u, 18 * u      # thrown back, eyes still on Kian
            amp = 3.0
        else:   # out of the door: falling back, still looking at Kian in the doorway (the push stays clear)
            p0 = Vector((-1.3, -2.6, 1.4))
            pos = p0 + fall(tau * 0.7)
            yaw, pitch = look_angles(pos, kian.p["head"].matrix_world.translation)
            roll = 18 - 10 * tau
            amp = 1.4
            pp = p0 + fall(tau) + Vector((0.6, -0.4, 0.5 + 0.8 * tau))    # the pack, slipping out of his hand
        sx_, sy_, sz_ = shake[f]
        cam.location = pos
        cam.rotation_euler = (D(90 + pitch + sx_ * amp), D(roll + sy_ * amp * 0.6), D(yaw + sz_ * amp))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        bpy.context.view_layer.update()

        # ---- characters
        kpos = track(KIAN, t)
        kface = -180 if t < 17.0 else (lerp(-180, 90, seg(t, 17.0, 18.0)) if t < 28.4 else lerp(90, 180, seg(
            t, 28.4, 28.9)))
        walking = 1.0 if 17.4 < t < 19.0 else 0.0
        klook = (0, -8)
        if 19.4 < t < 21.2:
            klook = (-70, 0)
        elif 21.2 < t < 28.4:
            klook = (-20, -20)
        push = seg(t, PUSH - 0.35, PUSH)
        if t >= EXIT:
            kface, klook = 120, (-10, -30)     # in the doorway, looking down after him
        kian.pose(f, t, kpos, kface, run=0.45 * walking, run_rate=1.8, sit=1.0 - seg(t, 16.8, 17.4), seat_h=0.5,
                  look=klook, worry=-0.6 if t > 28.4 else 0.2, wave=1.0 if 19.6 < t < 20.8 else 0.0,
                  reach=(lerp(10, 85, push), 0) if t > 28.4 and t < EXIT + 0.6 else None,
                  reach2=(lerp(10, 85, push), 0) if t > 28.4 and t < EXIT + 0.6 else None)
        gpos = track(GUARD, t)
        gface = -90 if t < 11.0 else (0 if t < 15.0 else (90 if t < 29.5 else 150))
        gwalk = 1.0 if (11.0 < t < 12.8 or 15.0 < t < 16.2 or 29.6 < t < 30.9) else 0.0
        glook = (0, -10) if t < 10.5 else ((0, -30) if t < 15.0 else (0, -5))
        gsit = 1.0 - seg(t, 10.8, 11.3)
        lunge = seg(t, 30.4, 31.0)
        guard.pose(f, t, gpos, gface, run=0.6 * gwalk + 0.4 * lunge * (t < 31.2), run_rate=2.0, sit=gsit, seat_h=0.55,
                   look=glook, worry=1.3 if t > 30.3 else 0.3, crouch=0.12 * (1 - gsit),
                   reach=(lerp(40, 100, lunge), -10) if 12.0 < t < 14.0 or t > 30.3 else None,
                   reach2=(100 * lunge, 10) if t > 30.3 else None)
        for i, pl in enumerate(pilots):
            pl.pose(f, t, Vector(((-1 if i == 0 else 1) * 0.35, 4.55, 0)), 0, sit=1, seat_h=0.55,
                    look=(10 * math.sin(t * 0.3 + i), -5), worry=0, talk=False, reach=(70, 5), reach2=(70, -5))

        # ---- packs
        bpy.context.view_layer.update()
        kian_pack.location = kian.p["torso"].matrix_world @ Vector((0, -0.24, 0.32 * kian.s))
        kian_pack.rotation_euler = kian.p["root"].rotation_euler
        guard_pack.location = (0.75, -2.0, 0.6) if t < 11.0 else (0.75, -2.0, 0.6)
        if t < 13.8:
            my_pack.location = (0.55, -2.6, 0.62) if t < 11.2 else guard.hand_world("R") + Vector((0, 0.05, -0.15))
            my_pack.rotation_euler = (0, 0, D(-90))
        elif t < EXIT:
            my_pack.location = cam.matrix_world @ Vector((-0.12, -0.42, -0.5))
            my_pack.rotation_euler = cam.rotation_euler.copy()
            my_pack.rotation_euler.x -= D(90)
        else:
            my_pack.location = pp
            my_pack.rotation_euler = (tau * 4.0, tau * 2.5, tau * 3.0)
        for o in (kian_pack, my_pack, guard_pack):
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)

        # ---- POV hands
        if 13.6 < t < EXIT:      # holding the pack (left), right hand free
            arms.set(f, "L", (-0.14, -0.38, -0.46))
            if 23.3 < t < PUSH:
                arms.set(f, "R", world_to_cam(cam, (-1.0, -2.15, 1.25)))     # gripping the door frame
            else:
                arms.set(f, "R", (0.3, -0.5, -0.42))
        elif t >= EXIT:          # arms flailing in the wind / reaching for the pack
            w = math.sin(t * 7.0)
            arms.set(f, "L", (-0.42, -0.05 + 0.1 * w, -0.38))
            arms.set(f, "R", (0.42, -0.05 - 0.1 * w, -0.38))
        else:
            arms.set(f, "L", (-0.3, -0.5, -0.4))
            arms.set(f, "R", (0.3, -0.5, -0.4))

    setup_render(scene, samples=8, sky=(0.45, 0.68, 0.98), sky_strength=1.0)
    bpy.ops.object.light_add(type="SUN", rotation=(D(40), D(15), D(-30)))
    sun = bpy.context.object
    sun.data.energy = 3.0
    sun.data.color = (1.0, 0.96, 0.88)
    scene.frame_set(F0)
    return scene


if __name__ == "__main__":
    run_cli(build(), "no_chute.blend")
