"""
«ایستگاه آخر» — the whole film in one scene (story 0..52 s, frames 1..1248).

A night city bus, seen through Arin's eyes from the front row behind the driver; Nina sits at the window.
The bus stands at the origin while the world slides past (world empty).  Everyone falls asleep, the driver
too; the bus smashes through the closed sliding door of the bus terminal, rolls in and stops by itself.
A woman's voice on the loudspeaker: last stop, only two get off.  On the next bus's fogged window: آرین, نینا.
A bus at the far end flashes its lights and comes at them; in front of them an oil-change pit.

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
FLOOR = 0.35            # bus floor height
CRASH = 25.5            # bus front hits the terminal door
STOP = 30.6             # bus stops inside
random.seed(7)


# ================================================================ motion of the world


def speed(t):
    if t < 15.0:
        return 8.0
    if t < CRASH:
        return lerp(8.0, 7.0, seg(t, 15.0, 18.0))
    u = (t - CRASH) / (STOP - CRASH)
    return 6.0 * max(0.0, 1 - u) ** 1.3


_S = [0.0]
for _i in range(1, int(60 * FPS) + 2):
    _t = (_i - 0.5) / FPS
    _S.append(_S[-1] + speed(_t) / FPS)


def travelled(t):
    i = max(0.0, t * FPS)
    k = int(i)
    return lerp(_S[k], _S[k + 1], i - k)


S_STOP = travelled(STOP + 1)
Y_DOOR = 6.15 - (S_STOP - travelled(CRASH))      # door position in depot coordinates (bus frame at stop)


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
    """keys: [(time, value tuple)], eased between neighbours, held outside."""
    if t <= keys[0][0]:
        return Vector(keys[0][1])
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if t <= tb:
            u = ease((t - ta) / (tb - ta)) if tb > ta else 1.0
            return Vector(va).lerp(Vector(vb), u)
    return Vector(keys[-1][1])


def parent_all(objs, parent):
    for o in objs:
        if o.parent is None:
            parent_keep(o, parent)


# ================================================================ buses


BODY = {"ours": (0.95, 0.55, 0.1), "teal": (0.1, 0.55, 0.55), "red": (0.8, 0.15, 0.15), "blue": (0.2, 0.35, 0.7)}


def bus_shell(color, name, names_window=False, lights=False):
    """Closed bus (12 x 2.5 m) built at the origin facing +Y; returns (root, headlight objects)."""
    before = set(bpy.data.objects)
    body = toon(f"{name} body", BODY[color], 0.12)
    dark = toon(f"{name} glass", (0.08, 0.12, 0.16), 0.25)
    black = toon("Tyre", (0.05, 0.05, 0.05), 0.0)
    rim = toon("Rim", (0.7, 0.7, 0.72), 0.2)
    stripe = toon("Bus stripe", (0.95, 0.95, 0.92), 0.25)
    box((0, 0, 1.05 + FLOOR / 2), (2.5, 12, 1.6), body, f"{name} lower", bevel=0.08)
    box((0, 0, 2.55), (2.5, 12, 0.3), body, f"{name} roof", bevel=0.08)
    box((0, 0, 1.95), (2.46, 11.96, 0.95), dark, f"{name} window band")
    box((0, 0, 1.0), (2.52, 12.02, 0.12), stripe, f"{name} stripe")
    for y in range(-5, 6, 2):
        for sx in (-1, 1):
            box((sx * 1.24, y + 0.95, 1.95), (0.06, 0.12, 0.95), body, f"{name} pillar")
    box((0, 6.0, 1.95), (2.3, 0.05, 1.0), dark, f"{name} windshield")
    box((0, 6.04, 2.62), (1.8, 0.04, 0.22), toon("LED dark", (0.1, 0.06, 0.02), 0.8), f"{name} sign")
    heads = []
    for sx in (-1, 1):
        heads.append(ball((sx * 0.85, 6.02, 0.95), 0.16, glow_mat(f"{name} headlight", (1.0, 0.95, 0.8), 3.0),
                          f"{name} headlight", scale=(1, 0.4, 0.8)))
        ball((sx * 0.85, -6.02, 1.0), 0.12, glow_mat("Tail light", (0.9, 0.08, 0.05), 2.0), f"{name} tail",
             scale=(1, 0.4, 1))
        for y in (-3.8, 3.8):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=0.32, location=(sx * 1.12, y, 0.5),
                                                rotation=(0, D(90), 0), vertices=24)
            finish(bpy.context.object, black, f"{name} wheel", True)
            bpy.ops.mesh.primitive_cylinder_add(radius=0.26, depth=0.34, location=(sx * 1.12, y, 0.5),
                                                rotation=(0, D(90), 0), vertices=16)
            finish(bpy.context.object, rim, f"{name} rim", True)
    if names_window:
        plane((-1.29, 1.6, 1.95), (3.4, 0.85), (D(90), 0, D(-90)), img_mat("Fogged names", os.path.join(
            TEX, "fog_names.png"), 0.9), f"{name} names")
    root = empty(f"{name} root")
    for o in set(bpy.data.objects) - before:
        if o is not root and o.parent is None:
            parent_keep(o, root)
    return root, heads


def build_our_bus():
    """Interior of our bus (front at +Y).  Returns things that change over time."""
    body = toon("Our body", BODY["ours"], 0.12)
    wall = toon("Bus wall", (0.92, 0.88, 0.78), 0.15)
    floor_m = toon("Bus floor", (0.32, 0.34, 0.38), 0.1)
    seat_m = toon("Bus seat", (0.12, 0.3, 0.6), 0.15)
    seat2 = toon("Bus seat pattern", (0.95, 0.75, 0.15), 0.2)
    pole_m = toon("Yellow pole", (0.98, 0.8, 0.1), 0.25)
    metal = toon("Bus metal", (0.55, 0.58, 0.62), 0.15)
    dash = toon("Dashboard", (0.15, 0.15, 0.17), 0.1)
    glass = glass_mat()

    box((0, 0, FLOOR - 0.05), (2.5, 12.2, 0.1), floor_m, "Bus floor")
    box((0, 0, 0.17), (2.5, 12.2, 0.34), body, "Bus underbody")
    box((0, 0, 2.5), (2.5, 12.2, 0.12), wall, "Bus ceiling")
    box((0, 0, 2.6), (2.5, 12.2, 0.1), body, "Bus roof")
    for sx in (-1, 1):
        x = sx * 1.25
        # lower wall; the front door opening on the right (x>0) between y 4.4 and 5.7
        if sx < 0:
            box((x, 0, FLOOR + 0.42), (0.08, 12.2, 0.84), body, "Lower wall")
        else:
            box((x, -1.0, FLOOR + 0.42), (0.08, 10.2, 0.84), body, "Lower wall")
            box((x, 5.95, FLOOR + 0.42), (0.08, 0.5, 0.84), body, "Lower wall front")
        box((x - sx * 0.05, 0, FLOOR + 0.45), (0.02, 12.2, 0.7), wall, "Inner panel")
        box((x, 0, 2.38), (0.08, 12.2, 0.22), body, "Upper wall")
        for y in range(-6, 7, 2):
            if sx > 0 and 4.0 < y < 6.0:
                continue
            box((x, y, 1.75), (0.09, 0.14, 1.1), body, "Window pillar")
        box((x - sx * 0.02, 0 if sx < 0 else -1.0, FLOOR + 0.86), (0.1, 12.2 if sx < 0 else 10.2, 0.06), metal,
            "Window sill")
        box((x, 0 if sx < 0 else -1.0, 1.75), (0.02, 12.2 if sx < 0 else 10.2, 1.1), glass, "Side glass")
        box((sx * 1.1, 0, 2.2), (0.04, 11.5, 0.04), metal, "Hand rail")
    # front: dashboard, windshield, sign, back wall
    box((0, 6.05, FLOOR + 0.45), (2.5, 0.25, 0.9), dash, "Dashboard")
    box((0, 6.12, 1.75), (2.5, 0.03, 1.4), glass, "Windshield")
    for sx in (-1, 1):
        box((sx * 1.22, 6.1, 1.75), (0.1, 0.12, 1.45), body, "A pillar")
    box((0, 6.02, 2.42), (1.7, 0.05, 0.3), dash, "LED housing")
    plane((0, 5.99, 2.42), (1.6, 0.25), (D(90), 0, 0), img_mat("LED next", os.path.join(TEX, "led_next.png"), 1.6),
          "LED next")
    led_last = plane((0, 5.98, 2.42), (1.6, 0.25), (D(90), 0, 0), img_mat("LED last", os.path.join(TEX, "led_last.png"),
                     1.8), "LED last")
    box((0, -6.1, 1.4), (2.5, 0.1, 2.2), wall, "Back wall")
    box((0, -6.12, 1.8), (1.6, 0.03, 0.7), glass, "Back window")
    # driver: seat, partition, wheel
    box((-0.75, 5.05, FLOOR + 0.45), (0.55, 0.5, 0.12), seat_m, "Driver seat")
    box((-0.75, 4.82, FLOOR + 0.85), (0.55, 0.1, 0.75), seat_m, "Driver back")
    box((-0.7, 4.42, FLOOR + 0.48), (1.1, 0.05, 0.95), metal, "Partition")
    box((-0.7, 4.42, FLOOR + 0.97), (1.1, 0.06, 0.06), pole_m, "Partition bar")
    bpy.ops.mesh.primitive_torus_add(location=(-0.75, 5.62, FLOOR + 1.0), rotation=(D(55), 0, 0),
                                     major_radius=0.22, minor_radius=0.025, major_segments=32, minor_segments=8)
    finish(bpy.context.object, dash, "Steering wheel", True)
    rod((-0.75, 5.62, FLOOR + 1.0), (-0.75, 5.95, FLOOR + 0.62), 0.03, dash, "Steering column")
    for k in range(3):
        ball((-0.3 + k * 0.12, 6.0, FLOOR + 0.92), 0.025, glow_mat(f"Dash lamp {k}", [(0.2, 1, 0.3), (1, 0.6, 0.1),
                                                                                     (0.2, 0.5, 1)][k], 3), "Dash lamp")
    # poles
    for y in (1.5, -1.5, 4.3):
        rod((0.32, y, FLOOR), (0.32, y, 2.45), 0.025, pole_m, "Pole")
    rod((0.2, 1.6, FLOOR), (0.2, 1.6, 2.45), 0.025, pole_m, "Pole")
    # seats: forward facing pairs
    seats = []
    for y in (3.85, 2.9, 1.95, 1.0, 0.05, -0.9, -1.85, -2.8, -3.75, -4.7):
        for sx, xs in ((-1, (-1.0, -0.55)), (1, (0.55, 1.0))):
            if sx > 0 and y > 3.5:
                continue
            for x in xs:
                box((x, y, FLOOR + 0.45), (0.42, 0.45, 0.1), seat_m, "Seat")
                box((x, y - 0.22, FLOOR + 0.8), (0.42, 0.08, 0.6), seat_m, "Seat back")
                box((x, y - 0.17, FLOOR + 0.8), (0.3, 0.01, 0.4), seat2, "Seat patch")
                seats.append((x, y))
            box((sum(xs) / 2, y - 0.22, FLOOR + 1.14), (0.9, 0.06, 0.06), pole_m, "Seat grip")
    # ceiling lights (white strips) + speaker with a small lamp
    for y in range(-5, 6, 2):
        for sx in (-1, 1):
            box((sx * 0.55, y, 2.43), (0.18, 1.4, 0.03), glow_mat("Ceiling strip", (1.0, 0.96, 0.88), 1.2),
                "Ceiling strip")
    box((0.1, 4.75, 2.41), (0.28, 0.22, 0.08), dash, "Speaker")
    for k in range(4):
        box((0.1, 4.75 - 0.08 + k * 0.05, 2.365), (0.22, 0.015, 0.01), metal, "Speaker grille")
    spk_lamp = ball((0.27, 4.75, 2.37), 0.025, glow_mat("Speaker lamp", (0.2, 1.0, 0.3), 6.0), "Speaker lamp")
    # front door: two leaves that swing in
    leaves = []
    for k, (y0, y1) in enumerate(((4.45, 5.05), (5.05, 5.65))):
        hinge = empty(f"Door hinge {k}", (1.22, y0 if k == 0 else y1, FLOOR))
        leaf = box((1.22, (y0 + y1) / 2, FLOOR + 1.0), (0.05, 0.58, 2.0), glass, f"Door leaf {k}")
        box((1.22, (y0 + y1) / 2, FLOOR + 1.0), (0.06, 0.6, 0.08), body, f"Door rail {k}")
        for o in list(bpy.data.objects):
            if o.name.startswith(f"Door leaf {k}") or o.name.startswith(f"Door rail {k}"):
                parent_keep(o, hinge)
        leaves.append(hinge)
    box((1.0, 5.05, FLOOR - 0.15), (0.5, 1.2, 0.04), metal, "Door step")
    # windshield crack (appears at the crash)
    crack = empty("Crack", (-0.2, 6.1, 1.8))
    rnd = random.Random(3)
    for k in range(11):
        a = D(k * 33 + rnd.uniform(-10, 10))
        ln = rnd.uniform(0.25, 0.7)
        r = rod((-0.2, 6.09, 1.8), (-0.2 + math.cos(a) * ln, 6.09, 1.8 + math.sin(a) * ln * 0.7), 0.006,
                toon("Crack", (0.95, 0.97, 1.0), 1.5), "Crack line")
        parent_keep(r, crack)
    # interior light
    bpy.ops.object.light_add(type="AREA", location=(0, 0, 2.3))
    lamp = bpy.context.object
    lamp.data.size, lamp.data.size_y = 2.0, 11.0
    lamp.data.shape = "RECTANGLE"
    lamp.data.energy = 160
    lamp.data.color = (1.0, 0.95, 0.85)
    return dict(led_last=led_last, spk_lamp=spk_lamp, leaves=leaves, crack=crack, seats=seats)


# ================================================================ city and terminal


def build_city(world):
    before = set(bpy.data.objects)
    road = toon("Asphalt", (0.12, 0.12, 0.14), 0.08)
    line_m = toon("Road line", (0.95, 0.95, 0.9), 0.6)
    walk = toon("Sidewalk", (0.4, 0.4, 0.42), 0.1)
    length = travelled(CRASH) + 20
    box((0, length / 2 - 10, -0.02), (12, length + 40, 0.04), road, "Road")
    for sx in (-1, 1):
        box((sx * 7.5, length / 2 - 10, 0.08), (3, length + 40, 0.16), walk, "Sidewalk")
    for y in range(-20, int(length), 6):
        box((2.0, y, 0.005), (0.15, 3, 0.01), line_m, "Lane dash")
    rnd = random.Random(11)
    win_cols = [(1.0, 0.85, 0.5), (0.9, 0.95, 1.0), (1.0, 0.7, 0.35)]
    wins = [glow_mat(f"City window {i}", c, 2.2) for i, c in enumerate(win_cols)]
    bmats = [toon(f"Building {i}", c, 0.06) for i, c in enumerate(
        [(0.25, 0.22, 0.3), (0.35, 0.25, 0.2), (0.2, 0.28, 0.32), (0.3, 0.3, 0.3), (0.4, 0.3, 0.35)])]
    lamp_glow = glow_mat("Street lamp", (1.0, 0.8, 0.45), 6.0)
    pole = toon("Lamp pole", (0.25, 0.25, 0.28), 0.05)
    for sx in (-1, 1):
        y = -25.0
        while y < length - 25:
            w = rnd.uniform(8, 14)
            h = rnd.uniform(7, 22)
            x = sx * (9 + 3)
            box((x, y + w / 2, h / 2), (6, w - 0.6, h), rnd.choice(bmats), "Building")
            for fz in range(1, int(h // 3)):
                for k in range(int(w // 2.5)):
                    if rnd.random() < 0.55:
                        box((x - sx * 3.02, y + 1.2 + k * 2.5, fz * 3.0), (0.04, 1.0, 1.3), rnd.choice(wins),
                            "Lit window")
            y += w
        for y in range(-20, int(length) - 20, 22):
            rod((sx * 6.4, y, 0), (sx * 6.4, y, 5.5), 0.08, pole, "Lamp pole")
            rod((sx * 6.4, y, 5.5), (sx * 5.2, y, 5.6), 0.06, pole, "Lamp arm")
            ball((sx * 5.1, y, 5.5), 0.25, lamp_glow, "Lamp head", scale=(1.4, 1, 0.5))
    parent_all(set(bpy.data.objects) - before, world)


def build_terminal(world):
    """Terminal hall in depot coordinates (= bus coordinates once the bus has stopped)."""
    depot = empty("Depot", (0, S_STOP, 0))
    parent_local(depot, world)
    before = set(bpy.data.objects)
    conc = toon("Concrete", (0.42, 0.42, 0.44), 0.06)
    wall = toon("Hall wall", (0.5, 0.48, 0.45), 0.06)
    facade = toon("Facade", (0.3, 0.32, 0.36), 0.06)
    door_m = toon("Sliding door", (0.85, 0.5, 0.12), 0.2)
    rib = toon("Door rib", (0.65, 0.35, 0.08), 0.15)
    yb = toon("Hazard yellow", (0.98, 0.8, 0.05), 0.3)
    blk = toon("Hazard black", (0.05, 0.05, 0.05), 0.0)
    y0 = Y_DOOR
    L = 70
    box((0, y0 + L / 2, -0.03), (30, L, 0.06), conc, "Hall floor")
    box((0, y0 + L / 2, 8.0), (30, L, 0.2), wall, "Hall roof")
    for sx in (-1, 1):
        box((sx * 15, y0 + L / 2, 4), (0.3, L, 8), wall, "Hall side wall")
    box((0, y0 + L, 4), (30, 0.3, 8), wall, "Hall back wall")
    # facade with the opening and the closed sliding door
    box((-9.5, y0 - 0.15, 4.5), (11, 0.3, 9), facade, "Facade left")
    box((9.5, y0 - 0.15, 4.5), (11, 0.3, 9), facade, "Facade right")
    box((0, y0 - 0.15, 7.0), (8, 0.3, 4), facade, "Facade top")
    for k in range(12):
        box((-4 + k * 0.7 + 0.35, y0 - 0.32, 5.2), (0.35, 0.04, 0.2), yb if k % 2 else blk, "Door header")
    for sx in (-1, 1):
        box((sx * 4.0, y0 - 0.5, 2.5), (0.2, 0.6, 5), facade, "Door post")
        box((sx * 4.1, y0 - 0.5, 0.25), (0.25, 0.65, 0.5), yb, "Bollard")
        ball((sx * 3.2, y0 - 0.6, 5.6), 0.22, glow_mat("Facade lamp", (1.0, 0.85, 0.55), 8.0), "Facade lamp",
             scale=(1.3, 0.6, 0.6))
    hinge = empty("Door hinge", (0, y0, 0))
    bpy.ops.object.light_add(type="POINT", location=(0, y0 - 4, 6.5))
    fl = bpy.context.object
    fl.data.energy = 6000
    fl.data.color = (1.0, 0.85, 0.6)
    fl.data.shadow_soft_size = 1.0
    door_objs = [box((0, y0 - 0.05, 2.5), (8.0, 0.12, 5.0), door_m, "Sliding door")]
    for k in range(10):
        door_objs.append(box((0, y0 - 0.13, 0.25 + k * 0.5), (8.0, 0.04, 0.08), rib, "Door rib"))
    door_objs.append(box((3.6, y0 - 0.14, 1.2), (0.08, 0.06, 0.6), blk, "Door handle"))
    for o in door_objs:
        parent_keep(o, hinge)
    debris = []
    rnd = random.Random(9)
    for k in range(9):
        d = box((rnd.uniform(-3, 3), y0 - 0.1, rnd.uniform(0.6, 4.5)),
                (rnd.uniform(0.2, 0.6), 0.05, rnd.uniform(0.1, 0.4)), rib, "Debris")
        d.rotation_mode = "XYZ"
        debris.append((d, d.location.copy(), Vector((rnd.uniform(-3, 3), rnd.uniform(3, 7), rnd.uniform(1, 4))),
                       Vector((rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-9, 9)))))
    # lamps
    for y in range(int(y0) + 5, int(y0 + L), 9):
        for x in (-8, 0, 8):
            box((x, y, 7.85), (3.0, 0.4, 0.08), glow_mat("Hall lamp", (0.85, 0.95, 1.0), 3.0), "Hall lamp")
    for y in range(int(y0) + 8, int(y0 + L), 18):
        bpy.ops.object.light_add(type="AREA", location=(0, y, 7.6))
        lt = bpy.context.object
        lt.data.size, lt.data.size_y = 20, 6
        lt.data.shape = "RECTANGLE"
        lt.data.energy = 5000
        lt.data.color = (0.8, 0.9, 1.0)
    # oil-change pit in front of the stopped bus (right lane), with hazard edge and a ladder
    px0, px1, py0, py1 = 1.25, 2.55, 7.2, 11.2
    box(((px0 + px1) / 2, (py0 + py1) / 2, -0.75), (px1 - px0, py1 - py0, 0.05), toon("Pit floor", (0.08, 0.07, 0.06)),
        "Pit floor")
    for sx in (0, 1):
        box((px0 if sx == 0 else px1, (py0 + py1) / 2, -0.4), (0.04, py1 - py0, 0.8), toon("Pit wall", (0.3, 0.3,
                                                                                                         0.3)), "Pit wall")
    for yy in (py0, py1):
        box(((px0 + px1) / 2, yy, -0.4), (px1 - px0, 0.04, 0.8), toon("Pit wall", (0.3, 0.3, 0.3)), "Pit wall")
    box(((px0 + px1) / 2, (py0 + py1) / 2, -0.06), (px1 - px0 - 0.08, py1 - py0 - 0.08, 0.05),
        toon("Pit dark", (0.02, 0.02, 0.02), 0.0), "Pit mouth")
    n = 14
    for k in range(n):
        yy = py0 + (py1 - py0) * (k + 0.5) / n
        for xx in (px0 - 0.12, px1 + 0.12):
            box((xx, yy, 0.005), (0.2, (py1 - py0) / n, 0.012), yb if k % 2 else blk, "Pit edge")
    for xx in (px0 - 0.12, px1 + 0.12):
        pass
    for yy in (py0 - 0.12, py1 + 0.12):
        for k in range(5):
            xx = px0 + (px1 - px0) * (k + 0.5) / 5
            box((xx, yy, 0.005), ((px1 - px0) / 5, 0.2, 0.012), yb if k % 2 else blk, "Pit edge")
    for xx in (px0 + 0.3, px0 + 0.7):
        rod((xx, py0 + 0.05, -0.75), (xx, py0 + 0.05, 0.05), 0.02, toon("Ladder", (0.6, 0.6, 0.62)), "Ladder")
    for k in range(5):
        rod((px0 + 0.3, py0 + 0.05, -0.65 + k * 0.17), (px0 + 0.7, py0 + 0.05, -0.65 + k * 0.17), 0.015,
            toon("Ladder", (0.6, 0.6, 0.62)), "Ladder rung")
    box((px1 + 0.5, py0 + 0.6, 0.25), (0.35, 0.35, 0.5), toon("Oil drum", (0.15, 0.35, 0.6), 0.1), "Oil drum")
    box((-4.2, -5, 0.05), (1.2, 3, 0.02), toon("Oil stain", (0.12, 0.12, 0.13), 0.0), "Oil stain")
    for o in set(bpy.data.objects) - before:
        if o.parent is None and o is not depot:
            parent_local(o, depot)
    # parked buses: one right next to us (with the names), more along the walls
    parked = []
    for (x, y, col, names) in ((3.95, 4.0, "teal", True), (-4.3, 2.0, "blue", False), (-4.3, 16.0, "red", False),
                               (7.6, 6.0, "red", False), (-8.0, 5.0, "teal", False), (7.6, 22.0, "blue", False)):
        root, _ = bus_shell(col, f"Parked {len(parked)}", names_window=names)
        root.location = (x, y, 0)
        parent_local(root, depot)
        parked.append(root)
    # the bus that comes at us from the far end (facing -Y)
    rb, heads = bus_shell("red", "Oncoming")
    rb.rotation_euler = (0, 0, D(180))
    parent_local(rb, depot)
    beams = []
    for sx in (-1, 1):
        bpy.ops.object.light_add(type="SPOT", location=(0, 0, 0))
        sp = bpy.context.object
        sp.data.energy = 0
        sp.data.spot_size = D(55)
        sp.data.color = (1.0, 0.95, 0.8)
        sp.rotation_euler = (D(90), 0, D(180))
        sp.location = (sx * 0.85, 6.3, 1.0)
        parent_keep(sp, rb)
        beams.append(sp)
    return dict(depot=depot, hinge=hinge, debris=debris, oncoming=rb, heads=heads, beams=beams)


# ================================================================ characters


def make_nina():
    look = dict(skin=(0.95, 0.75, 0.6), top=(0.85, 0.25, 0.4), pants=(0.15, 0.2, 0.35), shoes=(0.95, 0.95, 0.95),
                hair=(0.12, 0.07, 0.05), iris=(0.35, 0.22, 0.12), eye=1.15, lashes=True, blush=(0.98, 0.55, 0.55),
                lips=(0.85, 0.35, 0.4), collar=(0.98, 0.9, 0.9), cuff=(0.98, 0.9, 0.9), head_shape=(1.0, 0.95, 1.02))
    p = Person("Nina", 0.82, 0.18, look)
    R, hc, head = p.R, p.head_c, p.p["head"]
    hair = look["hair"]
    hair_cap(p, hair, off=(0, -0.1, 0.12))
    p.add(ball(hc + Vector((0, -0.55 * R, -0.55 * R)), 0.85 * R, toon("Nina hair", hair), "long hair",
               scale=(1.05, 0.6, 1.5)), head)
    p.add(ball(hc + Vector((0, -0.95 * R, 0.25 * R)), 0.35 * R, toon("Nina hair", hair), "ponytail root"), head)
    p.add(ball(hc + Vector((0, -1.05 * R, -0.6 * R)), 0.32 * R, toon("Nina hair", hair), "ponytail",
               scale=(0.8, 0.8, 2.2)), head)
    p.add(ball(hc + Vector((0, -0.95 * R, 0.25 * R)), 0.14 * R, toon("Hair tie", (0.98, 0.85, 0.3)), "hair tie"),
          head)
    p.add(box((0, -0.18, 0.86 * p.s + 0.35 * p.s), (0.3, 0.12, 0.38), toon("Nina bag", (0.2, 0.55, 0.35)),
              "backpack", bevel=0.04), p.p["torso"])
    return p


LOOKS["Driver"] = dict(LOOKS["Rahim"])


def make_driver():
    p = make_rahim()
    return p


def phone_in_hand(person, side="R"):
    hp = person.p[f"hand{side}"].matrix_world.translation.copy()
    ph = box(hp + Vector((0, 0.06, 0.05)), (0.07, 0.015, 0.13), toon("Phone", (0.08, 0.08, 0.1)), "Phone")
    scr = box(hp + Vector((0, 0.07, 0.05)), (0.06, 0.003, 0.11), glow_mat("Phone screen", (0.5, 0.75, 1.0), 3.0),
              "Phone screen")
    person.add(ph, person.p[f"elbow{side}"])
    person.add(scr, person.p[f"elbow{side}"])


# ================================================================ build + animate


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = F0, F1

    bus = build_our_bus()
    world = empty("World")
    build_city(world)
    term = build_terminal(world)

    nina = make_nina()
    driver = make_driver()
    # passengers: (look index, seat x, seat y, idle, sleep time, standing)
    pas = []
    specs = [(0, 1.0, 2.9, "window", 9.4), (1, 0.55, 2.9, "phone", 8.6), (3, -1.0, 2.9, "chat", 11.0),
             (6, -0.55, 2.9, "chat2", 11.4), (2, 0.55, 1.95, "music", 10.2), (4, 1.0, 0.05, "window", 12.4),
             (5, -0.55, 1.0, "phone", 10.8)]
    for i, (li, x, y, idle, ts) in enumerate(specs):
        p = make_extra(li)
        p.name_override = f"Passenger{li}"
        if idle == "phone":
            phone_in_hand(p)
        pas.append((p, Vector((x, y, FLOOR)), idle, ts, False))
    stander = make_extra(1, 1.0)
    pas.append((stander, Vector((0.05, 1.6, FLOOR)), "stand", 12.0, True))

    cam = make_camera(scene)
    arms = POVArms(cam)
    rnd = random.Random(5)
    shake = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) for _ in range(F1 + 3)]

    seat_eye = (-0.55, 3.8, FLOOR + 1.25)
    stand_eye = (-0.5, 4.12, FLOOR + 1.55)
    CAM_POS = [(0, seat_eye), (19.2, seat_eye), (19.9, stand_eye), (24.4, stand_eye),
               (24.9, (-0.5, 4.05, FLOOR + 1.35)), (STOP + 0.4, (-0.5, 4.05, FLOOR + 1.35)),
               (STOP + 1.0, stand_eye), (34.9, stand_eye), (35.9, (0.25, 4.75, FLOOR + 1.55)),
               (36.6, (0.9, 5.05, FLOOR + 1.45)), (37.4, (1.5, 5.35, 1.55)), (38.2, (1.4, 5.45, 1.55)),
               (42.9, (1.4, 5.45, 1.55)), (43.6, (1.85, 5.6, 1.55)), (49.0, (1.85, 5.6, 1.55)), (50.2, (1.85, 5.25, 1.5))]
    CAM_YP = [(0, (0, -6)), (1.3, (0, -6)), (1.8, (42, -8)), (3.6, (42, -8)), (4.1, (0, -4)), (5.8, (0, -4)),
              (6.3, (-55, -2)), (7.4, (-55, -2)), (8.2, (-158, -8)), (13.6, (-158, -8)), (14.2, (0, -6)),
              (15.5, (0, -12)), (15.9, (38, -8)), (16.9, (38, -8)), (17.3, (0, -8)), (17.7, (35, -6)),
              (19.0, (35, -6)), (19.5, (5, -38)), (22.0, (5, -38)), (22.5, (0, -2)), (23.1, (45, -6)),
              (23.7, (45, -6)), (24.1, (0, 0)), (CRASH, (0, 0)), (27.5, (-15, 2)), (29.5, (10, 0)),
              (STOP, (0, -2)), (30.9, (-30, 55)), (33.2, (-30, 55)), (33.7, (65, -10)), (34.7, (65, -10)),
              (35.2, (-40, -12)), (36.4, (-70, -25)), (37.2, (-82, -5)), (38.2, (-82, 6)), (40.6, (-82, 6)),
              (41.1, (30, -4)), (42.8, (30, -4)), (43.4, (0, 2)), (47.2, (0, 2)), (47.7, (0, -42)),
              (48.9, (0, -42)), (49.4, (0, 4)), (END, (0, 6))]

    NINA = [(0, (-1.0, 3.9, FLOOR)), (34.2, (-1.0, 3.9, FLOOR)), (35.0, (-0.25, 4.1, FLOOR)),
            (36.2, (0.55, 4.8, FLOOR)), (37.2, (1.15, 5.1, FLOOR - 0.15)), (38.2, (1.3, 6.15, 0)),
            (END, (1.3, 6.15, 0))]
    NINA_FACE = [(0, (0, 0)), (34.2, (0, 0)), (34.8, (-50, 0)), (36.2, (-80, 0)), (37.6, (-20, 0)), (38.4, (-90, 0)),
                 (43.2, (-90, 0)), (43.6, (0, 0)), (END, (0, 0))]

    for f in range(F0, F1 + 1):
        t = (f - 1) / FPS
        s = travelled(t)
        world.location.y = -s
        world.keyframe_insert("location", frame=f)
        moving = speed(t) > 0.05

        # ---- bus parts
        keep_scale(bus["led_last"], f, t >= STOP)
        keep_scale(bus["crack"], f, t >= CRASH)
        spk_on = 30.3 <= t <= 33.6 and int(t * 6) % 2 == 0
        keep_scale(bus["spk_lamp"], f, spk_on or t < 30.3)
        o = seg(t, 32.6, 33.6)
        bus["leaves"][0].rotation_euler = (0, 0, D(85) * o)
        bus["leaves"][1].rotation_euler = (0, 0, D(-85) * o)
        for lv in bus["leaves"]:
            lv.keyframe_insert("rotation_euler", frame=f)

        # ---- terminal door, debris, oncoming bus
        fall = seg(t, CRASH, CRASH + 0.55)
        term["hinge"].rotation_euler = (D(-86) * fall, 0, 0)
        term["hinge"].keyframe_insert("rotation_euler", frame=f)
        for d, p0, v, w in term["debris"]:
            dt = max(0.0, t - CRASH)
            if dt == 0:
                d.location = p0
                d.rotation_euler = (0, 0, 0)
            else:
                dt = min(dt, 1.2)
                pz = p0.z + v.z * dt - 4.9 * dt * dt
                d.location = (p0.x + v.x * dt, p0.y + v.y * dt, max(0.03, pz))
                d.rotation_euler = tuple(w * dt)
            d.keyframe_insert("location", frame=f)
            d.keyframe_insert("rotation_euler", frame=f)
        # oncoming: waits at the far end, flashes (43.8-45.4), then comes (45.6-)
        go = max(0.0, t - 45.6)
        oy = 48.0 - (2.0 * go * go + 1.5 * go)
        term["oncoming"].location = (1.6, max(oy, 17.6), 0)
        term["oncoming"].keyframe_insert("location", frame=f)
        flash = 43.8 <= t <= 45.4 and int((t - 43.8) * 5) % 2 == 0
        lit = flash or t > 45.4
        for h in term["heads"]:
            keep_scale(h, f, lit)
        for b in term["beams"]:
            b.data.energy = 4000 if lit else 0
            b.data.keyframe_insert("energy", frame=f)

        # ---- camera
        pos = track(CAM_POS, t)
        yaw, pitch = track(CAM_YP, t)
        if 37.0 < t < 38.3 or 34.9 < t < 36.7:  # steps
            pos.z += 0.03 * math.sin(2 * math.pi * t * 2.0)
        amp = 0.15 if moving else 0.05
        if 19.9 < t < 22.0:
            amp += 0.5
        if CRASH <= t < CRASH + 0.9:
            amp += 6.0 * (1 - (t - CRASH) / 0.9)
            pos.y += 0.25 * math.sin(min(1.0, (t - CRASH) / 0.25) * math.pi)
        if STOP - 0.2 <= t < STOP + 0.5:
            pos.y += 0.1 * math.sin((t - STOP + 0.2) / 0.7 * math.pi)
        if t > 45.6:
            amp += 0.4 + 1.2 * seg(t, 47.0, END)
        sx_, sy_, sz_ = shake[f]
        cam.location = pos
        cam.rotation_euler = (D(90 + pitch + sx_ * amp), D(sy_ * amp * 0.6), D(yaw + sz_ * amp))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)

        # ---- POV hands
        bpy.context.view_layer.update()
        if 19.6 < t < 22.1:  # shaking the driver's shoulder
            sh = driver.p["shoulderL"].matrix_world.translation + Vector((0.05, -0.05, 0.02 * math.sin(t * 25)))
            arms.set(f, "R", world_to_cam(cam, sh))
            arms.set(f, "L", world_to_cam(cam, (-0.85, 4.38, FLOOR + 0.97)))
        elif 24.4 < t < STOP + 0.8:  # holding the partition bar
            arms.set(f, "R", world_to_cam(cam, (-0.25, 4.38, FLOOR + 0.97)))
            arms.set(f, "L", world_to_cam(cam, (-0.95, 4.38, FLOOR + 0.97)))
        elif t > 49.2:  # hands up against the lights
            arms.set(f, "L", (-0.24, -0.3, -0.45))
            arms.set(f, "R", (0.22, -0.33, -0.45))
        else:
            sw = 0.04 * math.sin(2 * math.pi * t * 1.0) if (34.9 < t < 38.3) else 0.0
            arms.set(f, "L", (-0.3, -0.5 + sw, -0.4))
            arms.set(f, "R", (0.3, -0.5 - sw, -0.4))

        # ---- Nina
        npos = track(NINA, t)
        nface = track(NINA_FACE, t).x
        sitting = 1.0 - seg(t, 33.9, 34.6)
        walking = 1.0 if 34.6 < t < 38.2 else 0.0
        nlook = (0, 0)
        if 1.4 < t < 3.6 or 4.0 < t < 5.8:
            nlook = (-55, -5)
        elif 8.2 < t < 13.8:
            nlook = (-110, 0)
        elif 15.3 < t < 19.6:
            nlook = (-50, 0)
        elif 22.4 < t < 24.6:
            nlook = (0, 8)
        elif 30.4 < t < 33.4:
            nlook = (-30, 40)
        elif 38.4 < t < 43.2:
            nlook = (0, 8)
        elif t > 45.0:
            nlook = (60, 5)
        brace = 24.4 < t < STOP + 0.6
        nina.pose(f, t, npos, nface, run=0.45 * walking, run_rate=1.8, sit=sitting, seat_h=FLOOR * 0 + 0.47,
                  look=nlook, worry=0.3 if t < 8 else 1.2,
                  reach=(70, -15) if brace else ((60, 10) if t > 45.5 else None),
                  reach2=(70, 15) if brace else ((60, -10) if t > 45.5 else None))

        # ---- driver: hands on the wheel, falls asleep at 14.6
        sl = seg(t, 14.4, 15.4)
        dlook = (lerp(0, 25, sl), lerp(-4, -55, sl))
        if 19.6 < t < 22.1:
            dlook = (25 + 6 * math.sin(t * 25), -55)
        if CRASH < t < CRASH + 0.6:
            dlook = (25, -20)
        driver.pose(f, t, Vector((-0.75, 5.0, FLOOR)), 0, sit=1, seat_h=0.55, look=dlook, worry=0, talk=False,
                    reach=(lerp(65, 20, sl), lerp(10, 0, sl)), reach2=(lerp(65, 20, sl), lerp(-10, 0, sl)))

        # ---- passengers
        for k, (p, ppos, idle, ts, standing) in enumerate(pas):
            zz = seg(t, ts, ts + 0.8)
            ph = t + k * 1.3
            lk = (0.0, 0.0)
            talk = False
            reach = reach2 = None
            if idle == "window":
                lk = (-60 if ppos.x > 0 else 60, 0)
            elif idle == "phone":
                lk = (0, -35)
                reach, reach2 = (55, 5), (50, -5)
            elif idle == "chat":
                lk = (-45, 0)
                talk = int(ph * 0.8) % 2 == 0
            elif idle == "chat2":
                lk = (45, 0)
                talk = int(ph * 0.8) % 2 == 1
            elif idle == "music":
                lk = (0, -5 + 8 * math.sin(2 * math.pi * t * 1.6))
            elif idle == "stand":
                lk = (20 * math.sin(t * 0.5), -5)
                reach = (170, -8)
            sleep_look = (25 if k % 2 else -25, -55)
            look = (lerp(lk[0], sleep_look[0], zz), lerp(lk[1], sleep_look[1], zz))
            if CRASH < t < CRASH + 0.7:
                look = (look[0], look[1] + 30 * (1 - (t - CRASH) / 0.7))
            talk = talk and zz < 0.1
            if zz > 0.5:
                reach = reach2 = (15, 0) if not standing else None
            if standing:
                face = 90
                sway = 0.04 * math.sin(2 * math.pi * t * 0.6) * (1 - zz)
                p.pose(f, t, ppos + Vector((sway, 0, 0)), face, look=look, worry=0, talk=talk,
                       reach=reach if zz < 0.5 else (60, -10), crouch=0.9 * zz)
            else:
                p.pose(f, t, ppos, 0, sit=1, seat_h=0.5, look=look, worry=0, talk=talk, reach=reach, reach2=reach2)

    setup_render(scene, samples=8, sky=(0.02, 0.03, 0.08), sky_strength=1.0)
    bpy.ops.object.light_add(type="SUN", rotation=(D(50), D(10), D(30)))
    moon = bpy.context.object
    moon.data.energy = 0.3
    moon.data.color = (0.6, 0.7, 1.0)
    scene.frame_set(F0)
    return scene


if __name__ == "__main__":
    run_cli(build(), "last_bus.blend")
