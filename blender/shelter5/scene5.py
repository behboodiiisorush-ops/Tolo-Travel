"""
«پناهگاه ۵ — پناهگاه بزرگ» — vertical POV short, straight on from the end of episode 4.

A  night, the forest road: eyes close in from all round, the strangers' car drives off with Lena.  The rescuer gets
   one headlight of the broken bus working; in its beam the beast and the dogs back off into the trees.
B  (dip) dawn: the bus limps up the road to a huge concrete wall with a steel gate.
C  (dip) on foot in front of the wall: a loudspeaker, the rescuer stays with the bus, the gate opens onto a safe
   little city (lamps, lit windows, food, calm people in grey, no children).  Stranger 1 meets us; children this
   way, adults that way; Mom is led to the blue door, a blue band on her wrist; a white band «۴۶» on mine.
D  (dip) night, the children's hall: rows of beds, silent children, Lena.  At the window at the end: beyond the second
   wall, cages with the creatures in floodlight; one has a blue band on its wrist.  The loudspeaker calls «۴۷».

    ../cast/bpy.sh scene5.py --save            -> scene5.blend
    ../cast/bpy.sh scene5.py --still 101,1201   -> test/s5_XXXX.png
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from world import *  # noqa: F401,F403,E402
from world import X_STOP, X_WALL, ROAD_Y, BUS_Y, BUS_HW, FLOOR, N, FPS  # noqa: E402
from pcommon import *  # noqa: F401,F403,E402
from captions import END, KEY_OF, DIPS  # noqa: E402

random.seed(5)
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")


def at(k, i=0):
    return KEY_OF[k][i]


def yaw_to(d):
    return math.degrees(math.atan2(-d.x, d.y)) % 360


def look(pos, target):
    d = Vector(target) - pos
    return yaw_to(d), math.degrees(math.atan2(d.z, d.xy.length))


def lerp_yaw(a, b, u):
    return a + ((b - a + 180) % 360 - 180) * u


def win(t, a, b, ramp=0.4):
    """0..1 envelope: up over `ramp` before a, down over `ramp` after b"""
    return seg(t, a - ramp, a) * (1 - seg(t, b, b + ramp))


def key(o, f, *paths):
    for p in paths:
        o.keyframe_insert(p, frame=f)


def kval(sock, v, f):
    sock.default_value = v
    sock.keyframe_insert("default_value", frame=f)


AWAY = Vector((0, 0, -60))


def fcurves_of(owner):
    ad = owner.animation_data
    if not ad or not ad.action:
        return []
    act_ = ad.action
    if hasattr(act_, "fcurves") and len(act_.fcurves):
        return list(act_.fcurves)
    out = []
    for layer in getattr(act_, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                out += list(cb.fcurves)
    return out

# ================================================================== story times
C1, C2, C3 = DIPS                       # dips: -> dawn on the road to the wall / on foot at the wall / night hall
T_CAR_GO = 0.4                          # the strangers' car turns and drives off
T_LAMP = at("n2") - 0.9                 # the one headlight sputters on
T_BUS_GO = at("mom1", 1) - 0.3          # the bus starts rolling after the car
T_GATE0, T_GATE1 = at("n4") + 0.2, at("n4") + 3.6    # the gate swings open
T_WALK0, T_WALK1 = at("n4") + 0.9, at("me1", 1) + 0.6  # we walk in
T_MOM_GO = at("n5") - 0.4               # the guard leads Mom (and the old man) to the blue door
T_CALL = at("str2b") - 0.8              # the lamp over the hall door turns red
T_COME = T_CALL + 1.6                # two white suits come in at the far door

# ---- set A/B: the bus
X_BUS_B0, X_BUS_B1 = X_WALL + 70.0, X_WALL + 15.0   # where the bus is at dawn (B) and where it stops
X_STAND = X_WALL + 11.0                 # where we stand on foot in front of the gate (C)
X_MEET = X_WALL - 5.0                   # where we stop inside; stranger 1 comes to meet us
X_DESK = X_WALL - 17.0
X_DOORS = X_WALL - 23.0                 # front of the building with the two doors


def bus_x(t):
    if t < C1:
        return X_STOP - 4.0 * seg(t, T_BUS_GO, C1 + 1.0) ** 2
    return lerp(X_BUS_B0, X_BUS_B1, seg(t, C1, at("n3", 1) + 0.2))


def Wb(t, u, v, z):
    """bus-local -> world at time t (front at bus_x(t), u = metres back = +X, v = +Y)"""
    return Vector((bus_x(t) + u, BUS_Y + v, z))


ROW = lambda k: 3.0 + 1.05 * k               # noqa: E731
S_MOM, S_OLD = (ROW(1), -0.55), (ROW(1), 0.6)
S_PAX = [(ROW(3), 0.6), (ROW(3), -0.6), (ROW(4), 0.6), (ROW(5), -0.6), (ROW(2), -0.6)]

# ---- set D: the children's hall (far away, upstairs, along -X: we come in at HX, the window is at HX - HL)
HX, HY, HZ = 420.0, 0.0, 7.0
HL, HW2, HH = 28.0, 4.2, 3.4
BED_U = [3.0 + 2.0 * k for k in range(12)]
LENA_BED = (BED_U[7], -1)                # (u, side): Lena sits on the 8th bed on the left
YARD_CAGE_X = HX - HL - 12.0


def H(u, v, z):
    """hall-local -> world (u = metres in from the door, v = +Y, z = above the hall floor)"""
    return Vector((HX - u, HY + v, HZ + z))


# ================================================================== helpers / new pieces
def text_obj(body, size, mat, name, loc=(0, 0, 0), rot=(0, 0, 0)):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = size
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.extrude = 0.002
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(mat)
    return o


def torus(loc, R, r, mat, name, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rot, major_radius=R, minor_radius=r, major_segments=24,
                                     minor_segments=8)
    return finish(bpy.context.object, mat, name, True)


def wrist_band(person, side, color, glow=0.3, number=None):
    """a band round the wrist of a Person (parented to the elbow pivot, so it follows the hand)."""
    el = person.p[f"elbow{side}"]
    hp = person.hand_world(side)
    s = person.s
    m = toon(f"Band {color}", color, glow)
    b = person.add(torus(hp + Vector((0, 0, 0.07 * s)), 0.042 * s, 0.014 * s, m, "wrist band"), el)
    out = [b]
    if number:
        tag = person.add(box(hp + Vector((0, 0.045 * s, 0.07 * s)), (0.05 * s, 0.01 * s, 0.035 * s), m, "band tag"),
                         el)
        tx = text_obj(number, 0.03 * s, toon("Ink", (0.03, 0.03, 0.03), 0.0), "band number",
                      hp + Vector((0, 0.051 * s, 0.07 * s)), (D(90), 0, D(180)))
        person.add(tx, el)
        out += [tag, tx]
    return out


def make_stranger(name, s=1.05):
    """white protective suit, white gloves and boots, a round white helmet with a dark glass visor: no face."""
    p = Person(name, s, 0.21, dict(skin=(0.85, 0.65, 0.5), top=(0.93, 0.94, 0.95), pants=(0.93, 0.94, 0.95),
                                   shoes=(0.85, 0.86, 0.88), hair=(0.9, 0.9, 0.9), iris=(0.2, 0.2, 0.2), brow=1.0,
                                   lid=0.3, gloves=(0.97, 0.97, 0.98), belt=(0.6, 0.62, 0.65), width=1.08))
    R, hc, head = p.R, p.head_c, p.p["head"]
    helm = toon(f"{name} helmet", (0.95, 0.95, 0.96), 0.15)
    visor = bpy.data.materials.new(f"{name} visor")
    visor.use_nodes = True
    bsdf = visor.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.01, 0.012, 0.02, 1)
    bsdf.inputs["Roughness"].default_value = 0.05
    for k in ("Specular IOR Level", "Specular"):
        if k in bsdf.inputs:
            bsdf.inputs[k].default_value = 1.0
    p.add(ball(hc + Vector((0, -0.05 * R, 0.08 * R)), 1.32 * R, helm, "helmet", scale=(1.02, 1.02, 1.05)), head)
    p.add(ball(hc + Vector((0, 0.66 * R, -0.02 * R)), 1.0 * R, visor, "visor", scale=(1.0, 0.75, 0.8)), head)
    p.add(box((0, 0.17, 0.86 * p.s + 0.29 * p.s), (0.5, 0.02, 0.06), toon("Reflective", (0.7, 0.72, 0.75), 0.4),
              "suit stripe"), p.p["torso"])
    return p


def make_car():
    """the strangers' car from episode 4 (dark, roof rack, floodlight bar, the cage) + red tail lights."""
    heads, sp, root = far_car()
    x0, y0 = root.location.x, root.location.y
    dark = toon("Rack", (0.08, 0.08, 0.09), 0.02)
    parts = [box((x0 - 0.3, y0, 2.0), (2.0, 1.6, 0.06), dark, "Roof rack"),
             box((x0 + 0.55, y0, 2.18), (0.08, 1.4, 0.34), dark, "Floodlight bar")]
    bars = toon("Cage bars", (0.35, 0.36, 0.38), 0.1)
    cx, cz = x0 - 0.9, 2.03
    for dx in (-0.45, 0.45):
        for dy in (-0.55, 0.55):
            parts.append(rod((cx + dx, y0 + dy, cz), (cx + dx, y0 + dy, cz + 1), 0.03, bars, "Cage post"))
    parts.append(box((cx, y0, cz + 1), (0.95, 1.15, 0.04), bars, "Cage top"))
    tail = glow_mat("Tail lights", (1.0, 0.05, 0.03), 60.0)
    for dy in (-0.7, 0.7):
        parts.append(ball((x0 - 2.22, y0 + dy, 0.85), 0.14, tail, "Tail light", scale=(0.4, 1.2, 0.7)))
    bpy.ops.object.light_add(type="POINT", location=(x0 - 2.6, y0, 0.9))
    tl = no_cam(bpy.context.object)
    tl.data.energy = 40
    tl.data.color = (1.0, 0.1, 0.05)
    parts.append(tl)
    for o in parts:
        parent_keep(o, root)
    root.rotation_mode = "XYZ"
    sp.data.energy = 0
    return root, heads


def make_eyes(n=34):
    """pairs of glowing eyes in the dark round the bus; each pair on its own empty so it can creep closer."""
    rnd = random.Random(44)
    m = glow_mat("Forest eyes", (1.0, 0.85, 0.3), 0.0)
    pairs = []
    for k in range(n):
        side = 1 if k % 2 else -1
        if k % 5 == 0:                                # on the road ahead
            far = Vector((X_STOP - 14 - rnd.uniform(0, 16), ROAD_Y + rnd.uniform(-3, 3), rnd.uniform(0.6, 1.4)))
        else:
            far = Vector((X_STOP - 10 + rnd.uniform(-8, 24), ROAD_Y + side * rnd.uniform(7, 14), rnd.uniform(0.4, 1.3)))
        near = far.lerp(Vector((X_STOP + 3, BUS_Y, far.z)), 0.45)
        e = empty("Eye pair", far)
        for dx in (-0.11, 0.11):
            parent_keep(ball(far + Vector((0, dx, 0)), 0.075, m, "Forest eye", seg=8), e)
        e.rotation_mode = "XYZ"
        pairs.append((e, far, near, rnd.uniform(0, 6.28)))
    return m, pairs


def gate_wall():
    """the wall of «پناهگاه بزرگ» across the road at X_WALL: concrete slabs, wire on top, floodlight towers,
    a steel double gate that swings inwards, a loudspeaker with a red lamp above it; the dead strip in front."""
    con = toon("Wall concrete", (0.55, 0.54, 0.5), 0.06)
    con2 = toon("Wall concrete dark", (0.45, 0.44, 0.41), 0.05)
    steel = toon("Gate steel", (0.3, 0.32, 0.33), 0.06)
    rust = toon("Rust", (0.42, 0.24, 0.14), 0.04)
    wire = toon("Wire", (0.2, 0.2, 0.2), 0.0)
    WH, GW, GH = 15.0, 7.0, 9.0
    x = X_WALL
    for k in range(-24, 25):                          # slabs, gap for the gate
        y = ROAD_Y + k * 3.0
        if abs(y - ROAD_Y) < GW / 2 + 1.4:
            continue
        box((x, y, WH / 2), (1.6, 2.96, WH), con if k % 3 else con2, "Wall slab")
        box((x + 0.82, y, WH * 0.35), (0.04, 0.3, 2.5), toon("Wall stain", (0.36, 0.33, 0.3), 0.03), "Wall stain")
    for sy in (-1, 1):                                # gate pillars + lintel
        box((x, ROAD_Y + sy * (GW / 2 + 0.7), WH / 2 + 0.5), (2.2, 1.4, WH + 1.0), con2, "Gate pillar")
    box((x, ROAD_Y, GH + (WH - GH) / 2), (2.0, GW + 0.2, WH - GH), con, "Gate lintel")
    leaves = []
    for sy in (-1, 1):                                # the leaves: hinged at the pillars, open inwards (-X)
        hinge = Vector((x - 0.2, ROAD_Y + sy * GW / 2, 0))
        piv = empty("Gate hinge", hinge)
        c = hinge + Vector((0, -sy * GW / 4, GH / 2))
        parts = [box(c, (0.25, GW / 2 - 0.05, GH), steel, "Gate leaf", bevel=0.03)]
        for zz in (1.5, 4.5, 7.5):
            parts.append(box(c + Vector((0.16, 0, zz - GH / 2)), (0.08, GW / 2 - 0.2, 0.25), rust, "Gate rib"))
        for o in parts:
            parent_keep(o, piv)
        piv.rotation_mode = "XYZ"
        leaves.append((piv, sy))
    # wire coils along the top + floodlight towers
    for k in range(-36, 37):
        torus((x + 0.2, ROAD_Y + k * 2.0, WH + 0.45), 0.45, 0.025, wire, "Wire coil", (0, D(90), 0))
    lamp = glow_mat("Wall floodlight", (1.0, 0.97, 0.9), 30.0)
    for y in (ROAD_Y - 24, ROAD_Y + 24, ROAD_Y - 60, ROAD_Y + 60):
        box((x, y, WH + 2.5), (0.3, 0.3, 5.0), steel, "Tower post")
        box((x + 0.3, y, WH + 5.0), (0.5, 1.6, 0.6), steel, "Tower lamp box")
        box((x + 0.57, y, WH + 5.0), (0.04, 1.4, 0.45), lamp, "Tower lamp")
    # loudspeaker + red lamp on a bracket over the gate
    box((x + 1.2, ROAD_Y, GH + 2.0), (0.6, 0.3, 0.3), steel, "Speaker bracket")
    horns = []
    for dy in (-0.45, 0.45):
        bpy.ops.mesh.primitive_cone_add(radius1=0.42, radius2=0.1, depth=0.8, vertices=16,
                                        location=(x + 1.7, ROAD_Y + dy, GH + 2.1), rotation=(0, D(-75), D(dy * 30)))
        horns.append(finish(bpy.context.object, toon("Speaker horn", (0.75, 0.74, 0.68), 0.1), "Speaker horn", True))
    red = glow_mat("Gate red lamp", (1.0, 0.08, 0.05), 0.0)
    ball((x + 1.25, ROAD_Y, GH + 2.6), 0.16, red, "Gate red lamp")
    # the dead strip: tank traps and a wire fence line in front
    for k in range(8):
        y = ROAD_Y + (-1 if k % 2 else 1) * (6.0 + 3.2 * (k // 2))
        c = Vector((x + 6.0 + 1.2 * (k % 3), y, 0.6))
        for rot in ((D(45), 0, 0), (0, D(45), 0), (0, 0, D(45))):
            o = box(c, (0.18, 0.18, 1.6), steel, "Tank trap")
            o.rotation_euler = rot
    return leaves, red, WH


def house(x, y, w, d, h, wall_c, roof_c, facing, warm, rnd):
    """a small flat-roofed house; windows lit warm; facing: +1 door towards +Y, -1 towards -Y."""
    box((x, y, h / 2), (w, d, h), toon(f"House {wall_c}", wall_c, 0.12), "House")
    box((x, y, h + 0.12), (w + 0.3, d + 0.3, 0.24), toon(f"Roof {roof_c}", roof_c, 0.08), "House roof")
    fy = y + facing * (d / 2 + 0.02)
    for fl in range(int(h // 2.8)):
        for k in range(max(1, int(w // 2.2))):
            wx = x - w / 2 + 1.1 + k * 2.2
            if wx > x + w / 2 - 0.6:
                break
            box((wx, fy, 1.6 + fl * 2.8), (0.9, 0.06, 1.0), warm if rnd.random() < 0.8 else
                toon("Window dark", (0.12, 0.13, 0.16), 0.02), "House window")
    box((x, fy, 1.05), (1.0, 0.07, 2.1), toon("House door", (0.4, 0.26, 0.16), 0.05), "House door")


def city():
    """inside the wall: the road goes on as a clean street between houses with lit windows, street lamps, a string
    of bulbs, a food stall; at its end a low building with two doors (white = children, blue = adults) and a desk."""
    rnd = random.Random(12)
    warm = glow_mat("Warm window", (1.0, 0.78, 0.45), 4.0)
    pav = toon("Pavement", (0.62, 0.6, 0.56), 0.08)
    box((X_WALL - 25, ROAD_Y, 0.02), (50, 9, 0.04), toon("Clean street", (0.36, 0.36, 0.38), 0.07), "Street")
    for sy in (-1, 1):
        box((X_WALL - 25, ROAD_Y + sy * 5.8, 0.08), (50, 2.6, 0.16), pav, "Inner sidewalk")
    cols = [(0.86, 0.8, 0.68), (0.78, 0.82, 0.8), (0.9, 0.86, 0.74), (0.8, 0.74, 0.66)]
    roofs = [(0.45, 0.3, 0.25), (0.3, 0.33, 0.38)]
    for sy in (-1, 1):
        x = X_WALL - 3.5
        i = 0
        while x > X_DOORS + 1:
            w = rnd.uniform(4.5, 6.5)
            house(x - w / 2, ROAD_Y + sy * 10.5, w, 6.0, rnd.choice([5.6, 8.4]), cols[i % 4], roofs[i % 2], -sy,
                  warm, rnd)
            x -= w + 0.6
            i += 1
    lamp_m = glow_mat("Street lamp", (1.0, 0.9, 0.7), 25.0)
    post = toon("Lamp post", (0.2, 0.22, 0.22), 0.04)
    for x in (X_WALL - 4, X_WALL - 12, X_WALL - 20):
        for sy in (-1, 1):
            y = ROAD_Y + sy * 5.0
            rod((x, y, 0), (x, y, 4.2), 0.07, post, "Lamp post")
            ball((x, y - sy * 0.35, 4.15), 0.22, lamp_m, "Lamp bulb")
    bulb = glow_mat("String bulb", (1.0, 0.85, 0.55), 18.0)
    for x in (X_WALL - 8, X_WALL - 16):               # strings of bulbs across the street
        for k in range(15):
            u = k / 14
            y = ROAD_Y - 6.8 + 13.6 * u
            ball((x, y, 5.2 - 1.2 * math.sin(math.pi * u)), 0.08, bulb, "String bulb", seg=8)
    # the food stall on the right side
    sx_, sy_ = X_WALL - 10.0, ROAD_Y + 5.2
    wood = toon("Stall wood", (0.55, 0.38, 0.22), 0.08)
    box((sx_, sy_, 0.85), (3.0, 1.1, 0.1), wood, "Stall table")
    for dx in (-1.4, 1.4):
        for dy in (-0.5, 0.5):
            rod((sx_ + dx, sy_ + dy, 0), (sx_ + dx, sy_ + dy, 2.4), 0.04, wood, "Stall post")
    box((sx_, sy_, 2.45), (3.3, 1.5, 0.06), toon("Awning", (0.85, 0.3, 0.25), 0.15), "Stall awning")
    fruit = [toon("Apples", (0.85, 0.15, 0.12), 0.2), toon("Oranges", (0.98, 0.55, 0.1), 0.2),
             toon("Pears", (0.75, 0.8, 0.25), 0.2), toon("Bread", (0.8, 0.55, 0.28), 0.15)]
    for c in range(4):
        cx = sx_ - 1.1 + 0.73 * c
        box((cx, sy_, 1.0), (0.62, 0.8, 0.22), wood, "Crate")
        for k in range(9):
            if c == 3:
                ball((cx + rnd.uniform(-0.2, 0.2), sy_ + rnd.uniform(-0.28, 0.28), 1.16), 0.07, fruit[3], "Bread",
                     scale=(1.8, 1.0, 0.8), seg=10)
            else:
                ball((cx + rnd.uniform(-0.22, 0.22), sy_ + rnd.uniform(-0.3, 0.3), 1.16 + rnd.uniform(0, 0.05)),
                     0.07, fruit[c], "Fruit", seg=10)
    # the building with the two doors, and the desk
    bx = X_DOORS - 4.0
    box((bx, ROAD_Y, 3.0), (8.0, 20.0, 6.0), toon("Office", (0.88, 0.88, 0.86), 0.15), "Office")
    box((bx, ROAD_Y, 6.1), (8.3, 20.3, 0.25), toon("Office roof", (0.3, 0.32, 0.35), 0.05), "Office roof")
    doors = {}
    for sy, name, col in ((-1, "white", (0.96, 0.96, 0.96)), (1, "blue", (0.15, 0.35, 0.85))):
        y = ROAD_Y + sy * 3.2
        box((X_DOORS + 0.03, y, 1.35), (0.1, 1.9, 2.7), toon(f"Door frame {name}", col, 0.3), "Door frame")
        box((X_DOORS + 0.08, y, 1.3), (0.06, 1.5, 2.5), toon(f"Door {name}", tuple(c * 0.8 for c in col), 0.15),
            "Door")
        lamp = glow_mat(f"Door lamp {name}", col if name == "blue" else (1, 1, 1), 12.0)
        box((X_DOORS + 0.15, y, 3.05), (0.15, 1.2, 0.18), lamp, "Door lamp")
        doors[name] = Vector((X_DOORS + 0.5, y, 0))
    wood2 = toon("Desk", (0.85, 0.85, 0.83), 0.1)
    box((X_DESK, ROAD_Y + 0.6, 0.8), (1.0, 2.4, 0.08), wood2, "Desk top")
    box((X_DESK, ROAD_Y + 0.6, 0.4), (0.9, 2.2, 0.8), wood2, "Desk front")
    box((X_DESK + 0.1, ROAD_Y + 1.2, 0.9), (0.25, 0.3, 0.1), toon("Band box", (0.95, 0.95, 0.95), 0.2), "Band box")
    box((X_DESK + 0.1, ROAD_Y + 0.0, 0.9), (0.25, 0.3, 0.1), toon("Band box blue", (0.15, 0.35, 0.85), 0.2),
        "Band box")
    rod((X_DESK, ROAD_Y + 0.6, 0.84), (X_DESK + 0.15, ROAD_Y + 0.6, 1.2), 0.012, toon("Mic", (0.1, 0.1, 0.1), 0.0),
        "Desk mic")
    return doors


def hall():
    """the children's hall upstairs: long room, two rows of white beds, dim blue night lamps, a loudspeaker and a
    lamp over the door that turns red; a barred window at the end looks out over the yard: the second wall, and
    beyond it four cages in floodlight."""
    wall_m = toon("Hall wall", (0.78, 0.8, 0.82), 0.08)
    floor_m = toon("Hall floor", (0.5, 0.52, 0.55), 0.06)
    ceil_m = toon("Hall ceiling", (0.85, 0.86, 0.88), 0.08)
    cx = HX - HL / 2
    box((cx, HY, HZ - 0.15), (HL + 0.4, 2 * HW2 + 0.4, 0.3), floor_m, "Hall floor")
    box((cx, HY, HZ + HH + 0.1), (HL + 0.4, 2 * HW2 + 0.4, 0.2), ceil_m, "Hall ceiling")
    for sy in (-1, 1):
        box((cx, HY + sy * (HW2 + 0.1), HZ + HH / 2), (HL + 0.4, 0.2, HH), wall_m, "Hall side wall")
    box((HX + 0.1, HY, HZ + HH / 2), (0.2, 2 * HW2, HH), wall_m, "Hall door wall")
    box((HX - 0.02, HY, HZ + 1.1), (0.08, 1.4, 2.2), toon("Hall door", (0.92, 0.92, 0.9), 0.2), "Hall door")
    # the end wall with a barred window (3 x 1.6 m)
    ex, WY, WZ0, WZ1 = HX - HL - 0.1, 1.5, 0.9, 2.5
    box((ex, HY, HZ + WZ0 / 2), (0.2, 2 * HW2, WZ0), wall_m, "End wall low")
    box((ex, HY, HZ + (WZ1 + HH) / 2), (0.2, 2 * HW2, HH - WZ1), wall_m, "End wall high")
    for sy in (-1, 1):
        box((ex, HY + sy * (WY + (HW2 - WY) / 2), HZ + (WZ0 + WZ1) / 2), (0.2, HW2 - WY, WZ1 - WZ0), wall_m,
            "End wall side")
    bars = toon("Window bars", (0.2, 0.21, 0.22), 0.03)
    for k in range(7):
        y = HY - WY + 0.375 + k * 0.375
        rod((ex - 0.02, y, HZ + WZ0), (ex - 0.02, y, HZ + WZ1), 0.02, bars, "Window bar")
    box((ex + 0.04, HY, HZ + (WZ0 + WZ1) / 2), (0.02, 2 * WY, WZ1 - WZ0), glass_mat(), "Window glass")
    # beds + blankets + sleeping children (lumps with a head on the pillow) and sitting children (Persons)
    rnd = random.Random(8)
    frame_m = toon("Bed frame", (0.9, 0.9, 0.92), 0.15)
    sheet = toon("Blanket", (0.82, 0.84, 0.88), 0.12)
    pillow = toon("Pillow", (0.97, 0.97, 0.97), 0.25)
    skin = [toon("Kid skin a", (0.95, 0.75, 0.6), 0.25), toon("Kid skin b", (0.75, 0.52, 0.38), 0.25)]
    hair = [toon("Kid hair a", (0.12, 0.08, 0.05), 0.05), toon("Kid hair b", (0.35, 0.2, 0.1), 0.05)]
    sitting = []
    for i, u in enumerate(BED_U):
        for side in (-1, 1):
            v = side * (HW2 - 1.15)
            c = H(u, v, 0)
            box(c + Vector((0, 0, 0.45)), (0.9, 1.9, 0.12), frame_m, "Bed")
            for dx in (-0.42, 0.42):
                for dy in (-0.9, 0.9):
                    rod(c + Vector((dx, dy, 0)), c + Vector((dx, dy, 0.45)), 0.03, frame_m, "Bed leg")
            box(c + Vector((0, side * 0.92, 0.75)), (0.9, 0.06, 0.6), frame_m, "Bed head")
            if (u, side) == LENA_BED:
                box(c + Vector((0, 0, 0.56)), (0.85, 1.8, 0.1), sheet, "Blanket flat")
                ball(c + Vector((0, side * 0.7, 0.62)), 0.16, pillow, "Pillow", scale=(1.6, 0.9, 0.5))
                continue
            kind = rnd.random()
            if kind < 0.22 and len(sitting) < 7 and u < 20:
                sitting.append((u, side))
                box(c + Vector((0, 0, 0.56)), (0.85, 1.8, 0.1), sheet, "Blanket flat")
                ball(c + Vector((0, side * 0.7, 0.62)), 0.16, pillow, "Pillow", scale=(1.6, 0.9, 0.5))
            elif kind < 0.85:
                ball(c + Vector((0, side * 0.7, 0.62)), 0.16, pillow, "Pillow", scale=(1.6, 0.9, 0.5))
                ball(c + Vector((0, -side * 0.1, 0.62)), 0.32, sheet, "Blanket lump", scale=(1.15, 2.3, 0.55))
                k = rnd.randrange(2)
                hd = c + Vector((0, side * 0.62, 0.78))
                ball(hd, 0.12, skin[k], "Kid head")
                ball(hd + Vector((0, side * 0.04, 0.04)), 0.125, hair[rnd.randrange(2)], "Kid hair",
                     scale=(1.0, 1.0, 0.85))
            else:
                box(c + Vector((0, 0, 0.56)), (0.85, 1.8, 0.1), sheet, "Blanket flat")
                ball(c + Vector((0, side * 0.7, 0.62)), 0.16, pillow, "Pillow", scale=(1.6, 0.9, 0.5))
    # night lamps (dim, blue) + the loudspeaker + the door lamp that turns red
    night = glow_mat("Night lamp", (0.5, 0.65, 1.0), 6.0)
    lights = []
    for u in (4.0, 12.0, 20.0, 26.0):
        box(H(u, 0, HH - 0.03), (0.5, 0.5, 0.04), night, "Night lamp")
        bpy.ops.object.light_add(type="POINT", location=H(u, 0, HH - 0.4))
        lt = no_cam(bpy.context.object)
        lt.data.energy = 25
        lt.data.color = (0.55, 0.65, 1.0)
        lt.data.shadow_soft_size = 0.6
        lights.append(lt)
    box(H(0.2, -1.4, HH - 0.5), (0.3, 0.5, 0.35), toon("Hall speaker", (0.25, 0.25, 0.27), 0.05), "Hall speaker")
    red_m = glow_mat("Hall red lamp", (1.0, 0.06, 0.04), 0.0)
    ball(H(0.12, 0, 2.6), 0.13, red_m, "Hall red lamp")
    bpy.ops.object.light_add(type="POINT", location=H(0.5, 0, 2.5))
    red_l = no_cam(bpy.context.object)
    red_l.data.energy = 0
    red_l.data.color = (1.0, 0.08, 0.05)
    red_l.data.shadow_soft_size = 0.3
    return sitting, red_m, red_l, lights


def yard():
    """outside the hall window (night): the yard far below, a second wall, and beyond it the cages in floodlight."""
    gx = HX - HL
    box((gx - 30, HY, -0.05), (60, 60, 0.1), toon("Yard ground", (0.32, 0.31, 0.3), 0.04), "Yard ground")
    box((gx - 0.1, HY, HZ / 2), (0.3, 2 * HW2 + 0.4, HZ), toon("Hall wall", (0.78, 0.8, 0.82), 0.08),
        "Hall outer wall")
    con = toon("Inner wall", (0.5, 0.5, 0.48), 0.05)
    box((gx - 6, HY, 1.5), (0.8, 40, 3.0), con, "Second wall")
    for k in range(-10, 11):
        torus((gx - 6, HY + k * 2.0, 3.35), 0.35, 0.02, toon("Wire", (0.2, 0.2, 0.2), 0.0), "Wire coil",
              (0, D(90), 0))
    bars = toon("Cage bars dark", (0.28, 0.29, 0.3), 0.05)
    cages = []
    for k, y in enumerate((-6.0, -2.0, 2.0, 6.0)):
        c = Vector((YARD_CAGE_X, HY + y, 0))
        box(c + Vector((0, 0, 0.05)), (3.2, 3.4, 0.1), bars, "Cage floor")
        box(c + Vector((0, 0, 3.3)), (3.2, 3.4, 0.1), bars, "Cage roof")
        for dx in (-1.6, 1.6):
            for j in range(12):
                yy = y - 1.65 + j * 0.3
                rod((c.x + dx, HY + yy, 0), (c.x + dx, HY + yy, 3.3), 0.03, bars, "Cage bar")
        for dy in (-1.7, 1.7):
            for j in range(11):
                xx = c.x - 1.5 + j * 0.3
                rod((xx, c.y + dy, 0), (xx, c.y + dy, 3.3), 0.03, bars, "Cage bar")
        cages.append(c)
    for y in (-12.0, 12.0):                           # floodlight poles over the cages
        p = Vector((YARD_CAGE_X + 4.0, HY + y, 0))
        rod(p, p + Vector((0, 0, 9.0)), 0.12, toon("Lamp post", (0.2, 0.22, 0.22), 0.04), "Flood pole")
        box(p + Vector((0, 0, 9.0)), (0.6, 0.6, 0.4), glow_mat("Yard flood", (1, 0.98, 0.92), 40.0), "Flood lamp")
        bpy.ops.object.light_add(type="SPOT", location=p + Vector((0, 0, 9.0)))
        sp = bpy.context.object
        d = Vector((YARD_CAGE_X, HY + y * 0.35, 1.0)) - sp.location
        sp.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sp.data.energy = 9000
        sp.data.spot_size = D(70)
        sp.data.spot_blend = 0.5
        sp.data.color = (0.92, 0.95, 1.0)
    return cages


def grey_citizen(i):
    tones = [(0.55, 0.56, 0.58), (0.62, 0.62, 0.6), (0.48, 0.5, 0.52)]
    skins = [(0.9, 0.7, 0.55), (0.75, 0.55, 0.42), (0.95, 0.78, 0.65), (0.65, 0.47, 0.35)]
    hairs = [(0.1, 0.07, 0.05), (0.3, 0.22, 0.15), (0.6, 0.6, 0.6), (0.15, 0.1, 0.07)]
    L = dict(skin=skins[i % 4], top=tones[i % 3], pants=tones[(i + 1) % 3], shoes=(0.2, 0.2, 0.2),
             hair=hairs[i % 4], iris=(0.25, 0.2, 0.15), lid=0.45, brow=1.1, width=1.0 + 0.05 * (i % 2))
    p = Person(f"Citizen{i}", 0.95 + 0.05 * (i % 3), 0.2, L)
    hair_cap(p, L["hair"], scale=(1, 0.95, 0.9), off=(0, -0.15, 0.18), r=1.03)
    wrist_band(p, "R", (0.15, 0.35, 0.85), 0.4)
    return p


def make_kid(i):
    skins = [(0.95, 0.76, 0.62), (0.72, 0.5, 0.36), (0.9, 0.7, 0.55)]
    hairs = [(0.12, 0.08, 0.05), (0.35, 0.2, 0.1), (0.05, 0.04, 0.03)]
    L = dict(skin=skins[i % 3], top=(0.92, 0.93, 0.95), pants=(0.85, 0.86, 0.88), shoes=(0.8, 0.8, 0.82),
             hair=hairs[i % 3], iris=(0.25, 0.2, 0.15), eye=1.15, lid=0.3, head_shape=(1.0, 0.95, 1.0))
    p = Person(f"Kid{i}", 0.6 + 0.03 * (i % 3), 0.17, L)
    hair_cap(p, L["hair"], scale=(1, 0.95, 0.95), off=(0, -0.12, 0.15), r=1.04)
    wrist_band(p, "R", (0.96, 0.96, 0.96), 0.3)
    return p


# ================================================================== build
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, N
    scene.frame_step = 2

    print("build: people", flush=True)
    lena, mom = make_lena(), make_mom()
    resc, old = make_rescuer(), make_oldman()
    s1, s2, guard = make_stranger("Stranger 1", 1.06), make_stranger("Stranger 2", 1.0), make_stranger("Guard", 1.04)
    pax = [make_extra(i, 0.95) for i in (0, 1, 4, 6, 2)]
    for pp in (mom, old):
        puppet_mask(pp)
    for i, pp in enumerate(pax):
        puppet_mask(pp, "dust" if i % 2 else "resp")
    lena_band = wrist_band(lena, "L", (0.96, 0.96, 0.96), 0.35, "۴۷")
    patch_m = toon("Plaster", (0.95, 0.9, 0.82), 0.3)
    hp = lena.hand_world("L")
    lena.add(ball(hp + Vector((0, 0.02, 0.2 * lena.s)), 0.028, patch_m, "plaster", scale=(1.2, 0.7, 1.0)),
             lena.p["elbowL"])
    mom_band = wrist_band(mom, "R", (0.15, 0.35, 0.85), 0.5)
    old_band = wrist_band(old, "R", (0.15, 0.35, 0.85), 0.5)
    citizens = [grey_citizen(i) for i in range(8)]
    print("build: bus + forest + car", flush=True)
    BUSR, leaves, bus_lights, beam = bus()
    hl_mats = []
    for o in [o for o in BUSR.children if o.name.startswith("Bus headlight")]:
        m = glow_mat(f"Headlight {len(hl_mats)}", (1.0, 0.95, 0.8), 0.0)
        o.data.materials.clear()
        o.data.materials.append(m)
        hl_mats.append(m)
    ground_and_road()
    forest()
    car, car_heads = make_car()
    eye_m, eye_pairs = make_eyes()
    beast = make_beast()
    dogs = [make_dog(i) for i in range(5)]
    print("build: wall + city + hall + yard", flush=True)
    gate_leaves, gate_red, WH = gate_wall()
    doors = city()
    sitting, hall_red_m, hall_red_l, hall_lights = hall()
    kids = [make_kid(i) for i in range(len(sitting))]
    cages = yard()
    caged = []
    for k, c in enumerate(cages):                     # the creatures in the cages, facing the hall (+X)
        b = make_beast()
        root, hpiv, limbs, glow = b
        root.scale = (0.95, 0.95, 0.95)
        caged.append((b, c, k))
    # the blue band on the second creature's raised right arm (gripping the bars)
    bb, bc, _ = caged[1]
    sh_up = [sh for sh, hip, side in bb[2] if side > 0][0]
    beast_band = torus((0.83, 0.75, 0.42), 0.15, 0.05, toon("Beast band", (0.15, 0.35, 0.85), 0.9), "Beast band",
                       (0, D(-12), 0))
    parent_keep(beast_band, sh_up)
    bb[0].location = (bc.x - 0.4, bc.y, 0.05)
    bb[0].rotation_euler = (0, 0, 0)
    sh_up.rotation_euler = (0, D(-45), 0)
    bpy.context.view_layer.update()
    band_world = beast_band.matrix_world.translation.copy()

    print("build: animation", flush=True)
    cam = make_camera(scene)
    cam.data.lens = 13
    arms = POVArms(cam)
    arms.reach = 1.1
    band_m = toon("My band", (1.0, 1.0, 1.0), 0.9)
    my_band = rod((0, 0, 0), (0, 0, 0.05), 0.084, band_m, "POV band")
    my_band.rotation_mode = "QUATERNION"
    parent_local(my_band, cam)
    my_tag = text_obj("۴۶", 0.055, toon("Ink", (0.03, 0.03, 0.03), 0.0), "POV band number")
    parent_local(my_tag, cam)
    flt = toon("Respirator filter", (0.42, 0.48, 0.32), 0.12)
    mask_parts = []
    for sx in (-1, 1):                      # our own mask's filters low in the view (outside only)
        o = rod((sx * 0.2, -0.55, -0.3), (sx * 0.27, -0.62, -0.26), 0.07, flt, "POV mask filter")
        parent_local(o, cam)
        mask_parts.append(o)
    show_at(mask_parts, [(0, at("n4", 1))])
    show_at([my_band], [(at("n5") + 1.2, END + 2)])
    show_at([my_tag], [(at("n5") + 1.6, at("n5", 1) + 0.6)])
    show_at(mom_band, [(at("n5") - 1.0, END + 2)])
    show_at(old_band, [(at("n5") - 1.0, END + 2)])
    show_at(lena_band[2:], [(at("lena3") - 0.6, END + 2)])        # the number only for the close-up

    rnd = random.Random(3)
    shake = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) for _ in range(N + 3)]
    broot, bhead, blimbs, bglow = beast
    sky_bg = None

    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS
        A, B = t < C1, C1 <= t < C2
        C, Dd = C2 <= t < C3, t >= C3
        bxx = bus_x(t)
        BUSR.location = (bxx, BUS_Y, 0)
        key(BUSR, f, "location")
        # ---------------- the strangers' car: turns round and drives off with Lena (A only)
        u = seg(t, T_CAR_GO, at("n1", 1) + 1.0)
        cx = X_STOP - 12.5 - 70.0 * u ** 1.6
        car.location = (cx, ROAD_Y - 2.0 + 1.5 * math.sin(math.pi * min(1, 3 * u)), 0) if A else AWAY
        car.rotation_euler = (0, 0, D(180) * seg(t, T_CAR_GO, T_CAR_GO + 2.4))
        key(car, f, "location", "rotation_euler")
        show(car_heads, f, A)
        # ---------------- eyes in the dark creep closer, back off from the light, fade at the end of A
        lamp = seg(t, T_LAMP, T_LAMP + 0.15) * (0.55 + 0.45 * (math.sin(t * 37) > -0.6 or t > T_LAMP + 0.9))
        creep = seg(t, 0.0, T_LAMP)
        back = seg(t, T_LAMP, T_LAMP + 2.5)
        for e, far, near, ph in eye_pairs:
            p = far.lerp(near, creep * 0.9).lerp(far + (far - near) * 0.6, back)
            p.z += 0.06 * math.sin(t * 2.1 + ph)
            e.location = p
            key(e, f, "location")
        kval(eye_m.node_tree.nodes["Emission"].inputs["Strength"],
             (90 * (1 - 0.7 * back) * (1 - seg(t, at("mom1"), C1))) if A else 0.0, f)
        for j, m in enumerate(hl_mats):                # only one headlight works
            kval(m.node_tree.nodes["Emission"].inputs["Strength"], (60 * lamp if j == 0 else 0.0) if A else
                 (25.0 if (B or C) and j == 0 else 0.0), f)
        beam.data.energy = 1400 * lamp if A else (300 if B else 0)
        beam.location = (-0.1, -0.85 if False else 0.85, 0.9)
        key(beam.data, f, "energy")
        for lt in bus_lights:
            lt.data.energy = (0 if "spill" in lt.name else 12) if (A or B or C) else 0
            key(lt.data, f, "energy")
        # ---------------- the beast + dogs in the beam (A): stand on the road, flinch, back off into the trees
        rear = seg(t, T_LAMP + 0.1, T_LAMP + 0.5)
        flee = seg(t, T_LAMP + 1.9, T_LAMP + 4.2)
        bx_, by_ = X_STOP - 10.5 - 4.0 * flee, ROAD_Y + 0.8 + 12.0 * flee
        gone = not A or flee >= 0.99 or t < T_LAMP - 0.15
        broot.location = (bx_, by_, 0.05 * abs(math.sin(t * 7))) if not gone else AWAY
        broot.rotation_euler = (0, D(-25) * rear * (1 - flee), D(110) * seg(t, T_LAMP + 1.9, T_LAMP + 2.4))
        key(broot, f, "location", "rotation_euler")
        for sh, hip, side in blimbs:
            ph = t * 2.6 * (1 + 1.4 * flee) * math.pi + (0 if side < 0 else math.pi)
            sh.rotation_euler = (0, D(25) * math.sin(ph) * (0.3 + flee) - D(60) * rear * (1 - flee), 0)
            hip.rotation_euler = (0, D(-22) * math.sin(ph + math.pi) * (0.2 + flee), 0)
            key(sh, f, "rotation_euler")
            key(hip, f, "rotation_euler")
        bhead.rotation_euler = (D(8) * math.sin(t * 1.7), D(-10) - D(35) * rear * (1 - flee), 0)
        key(bhead, f, "rotation_euler")
        bglow.data.energy = 0 if gone else 40 + 120 * rear
        key(bglow.data, f, "energy")
        for i, (root, legs, ph0) in enumerate(dogs):
            home = Vector((X_STOP - 7.5 - 1.3 * i, ROAD_Y + (-1 if i % 2 else 1) * (1.2 + 0.8 * i), 0))
            fl = seg(t, T_LAMP + 1.6 + 0.12 * i, T_LAMP + 3.7 + 0.12 * i)
            away = home + Vector((-6 - 2 * i, (1 if i % 2 else -1) * 14, 0))
            p = home.lerp(away, fl)
            root.location = p if (A and fl < 0.98 and t > T_LAMP - 0.2) else AWAY
            root.rotation_euler = (0, 0, D(-90 + (60 if i % 2 else -60) * seg(t, T_LAMP + 1.6, T_LAMP + 2.1)))
            key(root, f, "location", "rotation_euler")
            for piv, lx, ly in legs:
                piv.rotation_euler = (0, D(35) * math.sin(t * 14 + ph0 + (lx > 0) * math.pi + (ly > 0)) * (fl > 0),
                                      0)
                key(piv, f, "rotation_euler")
        # ---------------- the bus door: open on the wall side so the rescuer can stand in it (C)
        door_open = seg(t, C2, C2 + 0.1) if C else 0.0
        for piv, j in leaves:
            piv.rotation_euler = (0, 0, (-1 if j == 0 else 1) * D(80) * door_open)
            key(piv, f, "rotation_euler")
        # ---------------- the gate
        g = seg(t, T_GATE0, T_GATE1)
        for piv, sy in gate_leaves:
            piv.rotation_euler = (0, 0, D(sy * 95) * g)      # inward
            key(piv, f, "rotation_euler")
        talk_sp = (at("str2a") <= t <= at("str2a", 1))
        kval(gate_red.node_tree.nodes["Emission"].inputs["Strength"],
             (40 if talk_sp or (math.sin(t * 6) > 0.3 and at("old1") < t < at("resc2", 1)) else 3) if C else 0, f)

        # ---------------- people
        # Rescuer: driver's seat (A, B), standing in the open bus door (C, until we are inside)
        tr = win(t, at("resc1"), at("resc1", 1), 0.3)
        if A or B:
            resc.pose(f, t, Wb(t, 1.3, -0.65, FLOOR - 0.05), facing=90 + 100 * tr, sit=1, seat_h=0.45, lean=0,
                      reach=(70, -5) if tr < 0.5 else (90, 20), reach2=(60, 5), look=(lerp(0, 20, tr), 0),
                      worry=1.4)
        elif C:
            resc.pose(f, t, Wb(t, 0.9, BUS_HW + 0.35, 0.0), facing=270 - 25 * win(t, at("resc2"), at("resc2", 1)),
                      reach2=(40, 10), look=(0, 12 * (t < at("n4"))), worry=1.2)
        else:
            resc.pose(f, t, AWAY, facing=0, talk=False)
        # Mom: A standing behind us in the aisle (begs us to follow); B sitting in the front row; C at our left;
        #      led to the blue door from n5 (her blue band shows as she looks back)
        if A:
            beg = win(t, at("mom1"), at("mom1", 1), 0.3)
            mom.pose(f, t, Wb(t, 2.1, -0.2, FLOOR - 0.05), facing=lerp_yaw(270, 300, beg), worry=2.2 + beg,
                     reach=(lerp(30, 95, beg), 10), reach2=(60, -10), look=(0, 10 * beg), crouch=0.15)
        elif B:
            mom.pose(f, t, Wb(t, S_MOM[0], S_MOM[1], FLOOR - 0.05), facing=270, sit=1, seat_h=0.5, lean=0,
                     hug=0.5, look=(0, -15), worry=2.0, talk=False)
        elif C:
            mom_c(mom, f, t, doors)
        else:
            mom.pose(f, t, AWAY, facing=0, talk=False)
        # Old man: front row (A, B); at our right (C), led away with Mom
        if A or B:
            tt = win(t, at("old1"), at("old1", 1))
            old.pose(f, t, Wb(t, S_OLD[0], S_OLD[1], FLOOR - 0.05), facing=270, sit=1, seat_h=0.5, lean=0,
                     look=(0, 10), worry=1.4)
        elif C:
            old_c(old, f, t, doors)
        else:
            old.pose(f, t, AWAY, facing=0, talk=False)
        for i, (pp, s) in enumerate(zip(pax, S_PAX)):
            if A or B or C:
                pp.pose(f, t, Wb(t, s[0], s[1], FLOOR - 0.05), facing=270 + 12 * math.sin(i + t * 0.3), sit=1,
                        seat_h=0.5, lean=0, hug=0.5 if A else 0.2, look=(20 * math.sin(i * 2 + t * 0.4), -5),
                        worry=1.6, talk=False)
            else:
                pp.pose(f, t, AWAY, facing=0, talk=False)
        # Strangers (C: stranger 1 meets us, stranger 2 at the desk, the guard by the doors; D: at the hall door)
        strangers_pose(s1, s2, guard, f, t, C, Dd, doors)
        # citizens: slow walks along the street, all with blue bands (C)
        for i, cz in enumerate(citizens):
            if C:
                lane = ROAD_Y + (-1 if i % 2 else 1) * (2.2 + 1.3 * (i % 3) + (2.9 if i in (2, 5) else 0))
                span = 24.0
                x0 = X_WALL - 2 - (i * 3.1) % span
                sgn = 1 if i % 2 else -1
                xx = X_WALL - 2 - ((x0 - (X_WALL - 2) + sgn * 0.9 * (t - C2)) % span)
                if i in (2, 5):                             # two stand at the stall
                    cz.pose(f, t, Vector((X_WALL - 9.5 - 0.9 * (i == 5), ROAD_Y + 4.0, 0)), facing=0,
                            reach=(50 + 10 * math.sin(t + i), 0), look=(10 * math.sin(t * 0.5 + i), -15), worry=0.4,
                            talk=False)
                else:
                    cz.pose(f, t, Vector((xx, lane, 0)), facing=90 if sgn > 0 else 270, run=0.32, run_rate=0.9,
                            lean=-2, look=(25 * math.sin(t * 0.4 + i), 0), worry=0.3, talk=False)
            else:
                cz.pose(f, t, AWAY, facing=0, talk=False)
        # children sitting on their beds, hugging their knees, staring at the floor; at the call they turn
        call = seg(t, T_CALL, T_CALL + 1.2)
        for kd, (u_, side) in zip(kids, sitting):
            if Dd:
                kd.pose(f, t, H(u_, side * (HW2 - 1.95), 0), facing=0 if side < 0 else 180, sit=1, seat_h=0.5,
                        lean=0, hug=0.8, look=(lerp(0, -70 * side, call), lerp(-25, 0, call)), worry=1.6,
                        talk=False)
            else:
                kd.pose(f, t, AWAY, facing=0, talk=False)
        # Lena (D): on her bed; then holds our hand at the window; shows her band
        lena_d(lena, f, t, Dd)
        # the creatures in the cages (always there): rock, the one with the band grips the bars
        for (b, c, k) in caged:
            root, hpiv, limbs, glow = b
            if k != 1:
                root.location = (c.x - 0.2 + 0.15 * math.sin(t * 0.7 + k), c.y + 0.3 * math.sin(t * 0.4 + k), 0.05)
                root.rotation_euler = (0, D(12), D(20 * math.sin(t * 0.3 + k * 2)))
                key(root, f, "location", "rotation_euler")
                for sh, hip, side in limbs:
                    sh.rotation_euler = (0, D(10) * math.sin(t * 1.3 + side + k), 0)
                    key(sh, f, "rotation_euler")
            else:
                for sh, hip, side in limbs:
                    sh.rotation_euler = (0, D(-45) + D(2) * math.sin(t * 3.0) if side > 0 else
                                         D(8) * math.sin(t * 1.1), 0)
                    key(sh, f, "rotation_euler")
            hpiv.rotation_euler = (D(6) * math.sin(t * 0.9 + k), D(-5), D(15) * math.sin(t * 0.5 + k))
            key(hpiv, f, "rotation_euler")
            glow.data.energy = 25 + 10 * math.sin(t * 3 + k) if Dd else 0
            key(glow.data, f, "energy")
        # hall: the lamp over the door turns red and blinks at the call
        red = seg(t, T_CALL, T_CALL + 0.2) * (0.5 + 0.5 * (math.sin(t * 5) > -0.2))
        kval(hall_red_m.node_tree.nodes["Emission"].inputs["Strength"], 60 * red, f)
        hall_red_l.data.energy = 220 * red if Dd else 0
        key(hall_red_l.data, f, "energy")
        for lt in hall_lights:
            lt.data.energy = (22 * (1 - 0.5 * red)) if Dd else 0
            key(lt.data, f, "energy")

        # ---------------- camera (my eyes) + hands
        cam_pose(cam, arms, my_band, my_tag, f, t, shake, dict(mom=mom, old=old, resc=resc, s1=s1, s2=s2,
                                                               guard=guard, lena=lena, car=car, broot=broot,
                                                               doors=doors, band_world=band_world))

    # ---------------- light: night -> dawn -> day -> night; sky + sun keyed
    bpy.ops.object.light_add(type="SUN", rotation=(D(55), D(15), D(-30)))
    sun = bpy.context.object
    sun.data.angle = D(8)
    NIGHT, DAWN, DAY = (0.03, 0.04, 0.08), (0.95, 0.62, 0.45), (0.62, 0.74, 0.9)
    setup_render(scene, samples=int(os.environ.get("SAMPLES", "12")), res=(540, 960), sky=NIGHT, sky_strength=1.0)
    scene.cycles.max_bounces = 3
    scene.cycles.transparent_max_bounces = 16
    bg = scene.world.node_tree.nodes["Background"]
    fog_m = bpy.data.materials.new("Fog veil")
    fog_m.use_nodes = True
    nt = fog_m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mxs = nt.nodes.new("ShaderNodeMixShader")
    tr_ = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(tr_.outputs[0], mxs.inputs[1])
    nt.links.new(em.outputs[0], mxs.inputs[2])
    nt.links.new(mxs.outputs[0], out.inputs["Surface"])
    for f in sorted({1, N} | {int(c * FPS) + 2 for c in DIPS} | {int(c * FPS) for c in DIPS}):
        t = (f - 1) / FPS
        if t < C1 or t >= C3:
            sky, se, sc_, srot, fog = NIGHT, 0.06, (0.55, 0.6, 0.9), (D(55), D(15), D(-30)), 0.06
        elif t < C2:
            sky, se, sc_, srot, fog = DAWN, 1.6, (1.0, 0.62, 0.4), (D(80), D(0), D(-90)), 0.05
        else:
            sky, se, sc_, srot, fog = DAY, 2.6, (1.0, 0.95, 0.88), (D(45), D(10), D(-70)), 0.035
        kval(bg.inputs["Color"], (*sky, 1), f)
        sun.data.energy = se
        sun.data.color = sc_
        sun.rotation_euler = srot
        key(sun.data, f, "energy", "color")
        key(sun, f, "rotation_euler")
        kval(em.inputs["Color"], (*sky, 1), f)
        kval(mxs.inputs[0], fog if t < C3 else 0.0, f)
    for fc in [*fcurves_of(scene.world.node_tree), *fcurves_of(sun), *fcurves_of(sun.data),
               *fcurves_of(fog_m.node_tree)]:
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    for k in range(10):
        d = 9.0 + k * 5.0
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -d))
        v = bpy.context.object
        v.scale = (d * 2.2, d * 3.6, 1)
        v.name = "Fog veil"
        v.data.materials.append(fog_m)
        v.visible_shadow = False
        v.visible_diffuse = False
        v.visible_glossy = False
        parent_local(v, cam)
    scene.frame_set(1)
    return scene


# ================================================================== per-character staging
STAND = Vector((X_STAND, ROAD_Y - 0.3, 0))         # where I stand in front of the gate (C)
MEET = Vector((X_MEET, ROAD_Y + 0.2, 0))           # where I stop inside


def my_ground(t):
    """my feet on the ground in set C"""
    u = seg(t, T_WALK0, T_WALK1)
    return STAND.lerp(MEET, u)


def mom_c(mom, f, t, doors):
    me = my_ground(t)
    side = me + Vector((-0.4, -1.0, 0))
    if t < T_MOM_GO:
        walking = T_WALK0 < t < T_WALK1
        grab = win(t, at("mom2"), at("str1c", 1), 0.3)
        tgt = me + Vector((-0.2, -0.45, 0))
        p = side.lerp(tgt, 0.3 * grab)
        face = 270 if walking else lerp_yaw(270, yaw_to(me - side) % 360, grab)
        mom.pose(f, t, p, facing=face, run=0.35 * walking, run_rate=1.1, lean=-3, worry=1.5 + 1.5 * grab,
                 reach=(lerp(10, 75, grab), lerp(0, 25, grab)), reach2=(lerp(10, 60, grab), -10),
                 look=(0, 8 * (t < at("n4", 1))))
    else:
        u = seg(t, T_MOM_GO, T_MOM_GO + 4.5)
        start = me + Vector((-0.4, -1.0, 0)) if False else MEET + Vector((-0.4, -1.0, 0))
        dst = doors["blue"]
        p = start.lerp(dst, u)
        hide = t > T_MOM_GO + 5.0
        mom.pose(f, t, p if not hide else AWAY, facing=yaw_to(dst - start), run=0.35 * (u < 0.99), run_rate=1.0,
                 lean=-3, look=(lerp(0, 150, win(t, T_MOM_GO + 0.6, T_MOM_GO + 3.2, 0.5)), 0), worry=2.6,
                 reach=(lerp(20, 110, win(t, T_MOM_GO + 0.6, T_MOM_GO + 3.2, 0.5)), -30), talk=False)


def old_c(old, f, t, doors):
    me = my_ground(t)
    side = me + Vector((-0.3, 1.0, 0))
    if t < T_MOM_GO + 0.4:
        walking = T_WALK0 < t < T_WALK1
        whisper = win(t, at("old2"), at("old2", 1), 0.3)
        p = side.lerp(me + Vector((-0.1, 0.55, 0)), 0.6 * whisper)
        face = lerp_yaw(270, yaw_to(me - side), whisper)
        old.pose(f, t, p, facing=face, run=0.3 * walking, run_rate=1.0, lean=-4, look=(0, 12 * (t < at("n4", 1))),
                 worry=1.5)
    else:
        u = seg(t, T_MOM_GO + 0.4, T_MOM_GO + 5.0)
        start = MEET + Vector((-0.3, 1.0, 0))
        dst = doors["blue"] + Vector((0.3, 0.5, 0))
        hide = t > T_MOM_GO + 5.4
        old.pose(f, t, start.lerp(dst, u) if not hide else AWAY, facing=yaw_to(dst - start), run=0.3 * (u < 0.99),
                 run_rate=0.9, lean=-3, worry=1.6, talk=False)


def strangers_pose(s1, s2, guard, f, t, C, Dd, doors):
    if C:
        desk = Vector((X_DESK + 1.0, ROAD_Y - 0.4, 0))
        meet = MEET + Vector((-2.0, -0.1, 0))
        u = seg(t, at("me1") - 0.5, at("str1a") - 0.3)
        p = desk.lerp(meet, u)
        point_l = win(t, at("str1b"), at("str1b") + 1.4, 0.3)
        point_r = win(t, at("str1b") + 1.7, at("str1b", 1) + 0.3, 0.3)
        if t > T_MOM_GO:                                     # he walks Mom to her door, then back to the desk
            p = meet.lerp(doors["blue"] + Vector((1.2, -0.8, 0)), seg(t, T_MOM_GO, T_MOM_GO + 4.0))
        walking = (0 < u < 1) or (T_MOM_GO < t < T_MOM_GO + 4.0)
        face = yaw_to(meet - desk) if 0 < u < 1 else (yaw_to(doors["blue"] - meet) if t > T_MOM_GO else 270)
        s1.pose(f, t, p, facing=face, run=0.35 * walking, run_rate=1.1, lean=-3,
                reach=(lerp(lerp(10, 92, point_r), 90, point_l), lerp(lerp(0, -0, point_r), 0, point_l)),
                reach2=(lerp(10, 90, point_r), 0) if point_r > 0.01 else (8, 0),
                look=(lerp(lerp(0, -55, point_l), 55, point_r), 5))
        if point_l > 0.01:                                   # his right arm (on our left) points at the white door
            s1.p["shoulderR"].rotation_euler = (D(90 * point_l), 0, D(-70 * point_l))
            s1.p["shoulderR"].keyframe_insert("rotation_euler", frame=f)
        if point_r > 0.01:                                   # his left arm (on our right) at the blue door
            s1.p["shoulderL"].rotation_euler = (D(90 * point_r), 0, D(70 * point_r))
            s1.p["shoulderL"].keyframe_insert("rotation_euler", frame=f)
        s2.pose(f, t, Vector((X_DESK - 0.75, ROAD_Y + 0.6, 0)), facing=270, sit=1, seat_h=0.55, lean=0,
                reach=(55, 0), reach2=(50, 0), look=(0, -5 + 10 * (at("str2a") <= t)))
        gp = doors["blue"] + Vector((1.0, 0.9, 0))
        step = win(t, at("str1c"), at("old2", 1), 0.4)
        guard.pose(f, t, gp.lerp(MEET + Vector((-1.6, -1.3, 0)), 0.75 * step) if t < T_MOM_GO else
                   (MEET + Vector((-1.6, -1.3, 0))).lerp(doors["blue"] + Vector((0.8, 0.0, 0)),
                                                       seg(t, T_MOM_GO, T_MOM_GO + 4.5)),
                   facing=yaw_to(MEET - gp) if t < T_MOM_GO else yaw_to(doors["blue"] - MEET),
                   run=0.35 * ((0.02 < step < 0.98) or (T_MOM_GO < t < T_MOM_GO + 4.5)), run_rate=1.1, lean=-3,
                   talk=False)
    elif Dd:
        come = seg(t, T_COME, T_COME + 6.0)
        door = H(0.6, 0, 0)
        for who, st in enumerate((s1, guard)):
            p = (door + Vector((0, -0.45 + 0.9 * who, 0))).lerp(H(5.5, -0.45 + 0.9 * who, 0), come)
            vis = t > T_CALL + 0.4
            st.pose(f, t, p if vis else AWAY, facing=90, run=0.35 * (0 < come < 1), run_rate=1.0, lean=-3,
                    talk=False)
        s2.pose(f, t, AWAY, facing=0, talk=False)
    else:
        for st in (s1, s2, guard):
            st.pose(f, t, AWAY, facing=0, talk=False)


LENA_SEAT = None


def lena_d(lena, f, t, Dd):
    if not Dd:
        lena.pose(f, t, AWAY, facing=0, talk=False)
        return
    u_, side = LENA_BED
    seat = H(u_, side * (HW2 - 1.95), 0)
    # with us to the window (n7), then the call: she lifts her wrist (lena3)
    go = seg(t, at("n7") + 0.2, at("n7", 1) - 0.4)
    win_spot = H(HL - 1.1, -0.55, 0)
    if go <= 0:
        hug = 0.6 * (1 - win(t, at("lena1"), at("lena1", 1), 0.3))
        lena.pose(f, t, seat, facing=0, sit=1, seat_h=0.5, lean=0, hug=hug, worry=2.2,
                  reach2=(lerp(30, 75, win(t, at("lena1") + 0.8, at("lena1", 1), 0.3)), 15)
                  if win(t, at("lena1") + 0.8, at("lena1", 1), 0.3) > 0.05 else None,
                  look=(lerp(0, 40, win(t, at("lena2"), at("lena2", 1), 0.4)), 10))
    else:
        p = (seat + Vector((0, 0.35, 0))).lerp(win_spot, go)
        front = H(HL - 1.95, 0.25, 0)
        turn = seg(t, T_CALL, T_CALL + 0.9)
        p = p.lerp(front, turn)
        show_band = win(t, at("lena3") - 0.3, END, 0.5)
        lena.pose(f, t, p, facing=lerp_yaw(yaw_to(win_spot - seat) if go < 1 else 90, 90, turn),
                  run=0.4 * ((go < 0.99) or (0.02 < turn < 0.98)), run_rate=1.6, worry=2.4,
                  reach=(40, 10) if go < 1 else None,
                  reach2=(lerp(10, 95, show_band), lerp(0, 20, show_band)) if show_band > 0.02 else None,
                  look=(0, lerp(10, -30, show_band)))


def cam_pose(cam, arms, my_band, my_tag, f, t, shake, P):
    A, B, C, Dd = t < C1, C1 <= t < C2, C2 <= t < C3, t >= C3
    EYE_ = 1.45
    amp = 0.05
    hands = "low"
    if A or B:
        front = Wb(t, 1.6, 0.35, FLOOR + EYE_ + 0.05)
        pos = front
        car_p = P["car"].location.copy() + Vector((0, 0, 1.0))
        yaw, pitch = look(pos, car_p if A and t < at("n1", 1) + 0.5 else Wb(t, -20, 0, 1.2))
        shots = [("resc1", Wb(t, 1.9, 0.1, FLOOR + EYE_), Wb(t, 1.3, -0.65, FLOOR + 1.3)),
                 ((at("n2"), at("n2", 1) - 0.8), front, Vector((X_STOP - 10.5, ROAD_Y + 2.5, 1.6))),
                 ("mom1", Wb(t, 1.3, 0.3, FLOOR + EYE_), Wb(t, 2.1, -0.2, FLOOR + 1.55))]
        for key_, p0, tgt in shots:
            a, b = (at(key_), at(key_, 1)) if isinstance(key_, str) else key_
            k = win(t, a, b, 0.45)
            if k <= 0 or not A:
                continue
            pos = pos.lerp(p0, k)
            y_, p_ = look(pos, tgt)
            yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
        if B:                                   # dawn: the wall grows in the windshield, then look up at it
            yaw, pitch = look(pos, Vector((X_WALL, ROAD_Y + 0.5, 2.5 + 5.0 * seg(t, at("n3") + 2.0, C2))))
        amp += 0.6 * win(t, at("resc1"), at("resc1", 1), 0.2) + 0.5 * win(t, T_LAMP, T_LAMP + 1.0, 0.1) \
            + (0.12 if B else 0) + 0.25 * win(t, T_BUS_GO, C1, 0.3)
        hands = "dash" if A and t < at("resc1") else "low"
    elif C:
        g = my_ground(t)
        pos = g + Vector((0, 0, EYE_))
        wall_top = Vector((X_WALL, ROAD_Y, 9.0))
        yaw, pitch = look(pos, wall_top if t < T_WALK0 else Vector((X_WALL - 25, ROAD_Y, 1.8)))
        shots = [("str2a", None, Vector((X_WALL + 1.7, ROAD_Y, 11.1))),
                 ("resc2", None, P["resc"].p["root"].location + Vector((0, 0, 1.6))),
                 ((at("n4"), T_WALK0 + 1.0), None, Vector((X_WALL - 10, ROAD_Y, 2.2))),
                 ((T_WALK0 + 1.0, at("me1")), None, Vector((X_WALL - 25, ROAD_Y, 1.8))),
                 ((at("me1"), at("me1", 1)), None, None),       # look round the street
                 ("str1a", None, P["s1"].p["root"].location + Vector((0, 0, 1.75))),
                 ((at("str1b"), at("str1b") + 1.5), None, P["doors"]["white"] + Vector((0, 0, 1.6))),
                 ((at("str1b") + 1.6, at("str1b", 1) + 0.2), None, P["doors"]["blue"] + Vector((0, 0, 1.6))),
                 ("mom2", None, P["mom"].p["root"].location + Vector((0, 0, 1.45))),
                 ("str1c", None, P["s1"].p["root"].location + Vector((0, 0, 1.75))),
                 ("old2", None, P["old"].p["root"].location + Vector((0, 0, 1.35))),
                 ((at("n5") - 0.3, at("n5") + 1.0), None, P["mom"].p["root"].location + Vector((0, 0, 1.5))),
                 ((at("n5") + 1.3, C3), None, "wrist")]
        for key_, p0, tgt in shots:
            a, b = (at(key_), at(key_, 1)) if isinstance(key_, str) else key_
            k = win(t, a, b, 0.5)
            if k <= 0:
                continue
            if tgt is None:
                sweep = seg(t, a, b)
                y_, p_ = look(pos, Vector((X_WALL - 12, ROAD_Y + 9.0 * math.sin(math.pi * (sweep * 1.5 - 0.5)),
                                           2.6)))
            elif tgt == "wrist":
                y_, p_ = yaw, -30
            else:
                y_, p_ = look(pos, tgt)
            yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
        walking = T_WALK0 < t < T_WALK1
        pos = pos + Vector((0, 0, 0.03 * math.sin(t * 2 * math.pi * 1.6) * walking))
        amp += 0.25 * win(t, at("mom2"), at("mom2", 1), 0.2)
        hands = "wrist" if t > at("n5") + 1.2 else ("hold" if win(t, at("mom2"), at("str1c", 1), 0.3) > 0.5 else "low")
    else:
        # the hall: walk in along the aisle, to Lena, kneel, then the window, then turn round at the call
        u_, side = LENA_BED
        lena_p = P["lena"].p["root"].location + Vector((0, 0, 0.75))
        walk_in = seg(t, C3 + 0.3, at("me2") + 0.4)
        p_aisle = H(lerp(0.8, u_ - 0.2, walk_in), 0.0, EYE_)
        pos = p_aisle
        yaw, pitch = look(pos, H(u_ + 6, 0.0, 1.2))
        sweep = seg(t, at("n6"), at("n6", 1))
        yaw = lerp_yaw(yaw, look(pos, H(u_, 2.4 * math.sin(sweep * 2 * math.pi), 0.8))[0],
                       win(t, at("n6"), at("n6", 1), 0.5))
        kneel = win(t, at("me2") + 0.5, at("lena2", 1), 0.6)
        pos = pos.lerp(H(u_, side * (HW2 - 2.55), 0.95), kneel)
        if kneel > 0:
            y_, p_ = look(pos, lena_p + Vector((0, 0, 0.15)))
            yaw, pitch = lerp_yaw(yaw, y_, kneel), lerp(pitch, p_, kneel)
        go = seg(t, at("n7") + 0.2, at("n7", 1) - 0.4)
        win_spot = H(HL - 1.0, 0.3, EYE_)
        if go > 0:
            pos = H(u_, side * (HW2 - 2.55), 0.95).lerp(win_spot, go)
            y_, p_ = look(pos, Vector((YARD_CAGE_X, HY, 1.8)))
            yaw, pitch = y_, p_
        if t >= at("n7", 1) - 0.4:
            pos = win_spot
            yaw, pitch = look(pos, Vector((YARD_CAGE_X, HY, 1.8)))
            zoom = win(t, at("n8"), at("n8", 1) + 0.3, 0.8)
            y_, p_ = look(pos, P["band_world"])
            yaw, pitch = lerp_yaw(yaw, y_, zoom), lerp(pitch, p_, zoom)
            turn = seg(t, T_CALL, T_CALL + 0.9)
            y_, p_ = look(pos, H(0.2, 0, 2.3))
            yaw, pitch = lerp_yaw(yaw, y_, turn), lerp(pitch, p_, turn)
            band = win(t, at("lena3") - 0.2, at("lena3", 1) + 0.3, 0.5)
            y_, p_ = look(pos, P["lena"].hand_world("L"))
            yaw, pitch = lerp_yaw(yaw, y_, band), lerp(pitch, p_, band)
            back = seg(t, at("me5") - 0.2, at("me5") + 0.8)
            y_, p_ = look(pos, H(4.5, 0, 1.5))
            yaw, pitch = lerp_yaw(yaw, y_, back), lerp(pitch, p_, back)
        cam.data.lens = 13 + 12 * win(t, at("me4") - 0.3, at("me4", 1), 0.6) * (1 - win(t, at("n8"), at("n8", 1) + 0.3, 0.8)) + 47 * win(t, at("n8"), at("n8", 1) + 0.3, 0.8) + 10 * win(
            t, at("lena3") - 0.2, at("lena3", 1) + 0.3, 0.5)
        amp += 0.3 * win(t, at("me4"), at("me4", 1), 0.2) + 0.35 * seg(t, T_CALL, T_CALL + 0.4)
        hands = "lena" if (kneel > 0.5 and win(t, at("me3"), at("me3", 1), 0.3) > 0.5) else (
            "low")
    if not Dd:
        cam.data.lens = 13
    cam.data.keyframe_insert("lens", frame=f)
    sx_, sy_, sz_ = shake[f]
    cam.location = pos
    cam.rotation_euler = (D(90 + pitch + sx_ * amp), D(sy_ * amp * 0.6), D(yaw + sz_ * amp))
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    if hands == "dash":
        R_, L_ = (0.3, -0.55, -0.5), (-0.32, -0.55, -0.5)
    elif hands == "wrist":                                  # my left wrist held up in front of my eyes
        R_, L_ = (0.32, -0.6, -0.5), (-0.06, -0.12, -0.42)
    elif hands == "hold":                                   # reaching out to someone
        R_, L_ = (0.28, -0.5, -0.45), (-0.25, -0.25, -0.75)
    elif hands == "lena":                                   # my hand on Lena's shoulder
        R_, L_ = (0.12, -0.18, -0.8), (-0.3, -0.5, -0.45)
    else:
        R_, L_ = (0.28, -0.5, -0.45), (-0.3, -0.5, -0.45)
    arms.set(f, "R", R_)
    arms.set(f, "L", L_)
    # my white band on the left wrist
    shoulder = Vector((-0.22, -0.5, 0.15))
    hand = Vector(L_)
    d = hand - shoulder
    if d.length > arms.reach:
        hand = shoulder + d.normalized() * arms.reach
        d = hand - shoulder
    uu = d.normalized()
    wrist = hand - uu * 0.07
    place_rod(my_band, wrist - uu * 0.085, wrist - uu * 0.035)
    my_band.keyframe_insert("location", frame=f)
    my_band.keyframe_insert("rotation_quaternion", frame=f)
    my_band.keyframe_insert("scale", frame=f)
    nrm = (Vector((0, 0, 1)) - uu * uu.z).normalized()
    my_tag.location = wrist - uu * 0.06 + nrm * 0.087
    my_tag.rotation_euler = (0, 0, 0)
    my_tag.keyframe_insert("location", frame=f)


if __name__ == "__main__":
    sc = build()
    if arg("--save"):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "scene5.blend"))
    if arg("--still"):
        os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
        for fr_ in str(arg("--still")).split(","):
            sc.frame_set(int(fr_))
            sc.render.filepath = os.path.join(HERE, "test", f"s5_{int(fr_):04d}.png")
            bpy.ops.render.render(write_still=True)
