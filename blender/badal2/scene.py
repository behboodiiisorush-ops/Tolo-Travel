"""
«بدل ۲» — dark vertical toon POV short, part two of «بدل».

A  the neighbour's balcony, night: Lena in Mom's arms, a second Lena in the neighbour's dark balcony door.  Both cry
   "brother".  It knows everything its victims knew - but only from before it ate them.  "What did Mom draw on your
   palm in the wardrobe?"  Both open a palm: a heart on one, nothing on the other.  Its face splits open, it lunges;
   Mom shoves it back through the door and slams it - it bites her hand.
B  (dip) through the neighbour's kitchen door: their flat is full of blood, a sheet over a body, the family photo.
C  (dip) the stairwell at dawn.  We sit on the steps.  "From now on we only trust each other."  My eyes go down to her
   hand: a fresh bite.  "Mom... your hand?"  "Nothing, love."  She smiles, and does not blink.

    ../cast/bpy.sh scene.py --save          -> scene.blend
    ../cast/bpy.sh scene.py --still 101,901 -> test/s_XXXX.png
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pcommon import *  # noqa: F401,F403,E402
from pcommon import LOOKS  # noqa: E402
from captions import END, KEY_OF, DIPS  # noqa: E402

FPS = 24
N = int(END * FPS)
random.seed(7)


def at(k, i=0):
    return KEY_OF[k][i]


def yaw_to(d):
    return math.degrees(math.atan2(-d.x, d.y)) % 360


def look(pos, target):
    d = Vector(target) - Vector(pos)
    return yaw_to(d), math.degrees(math.atan2(d.z, d.xy.length))


def lerp_yaw(a, b, u):
    return a + ((b - a + 180) % 360 - 180) * u


def win(t, a, b, ramp=0.4):
    return seg(t, a - ramp, a) * (1 - seg(t, b, b + ramp))


def key(o, f, *paths):
    for p in paths:
        o.keyframe_insert(p, frame=f)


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


def V3(p):
    p = tuple(p)
    return Vector(p if len(p) == 3 else (*p, 0.0))


def path(t, pts):
    """[(t, (x, y[, z])), ...] -> eased 3D position"""
    if t <= pts[0][0]:
        return V3(pts[0][1])
    for (t0, p0), (t1, p1) in zip(pts, pts[1:]):
        if t <= t1:
            return V3(p0).lerp(V3(p1), seg(t, t0, t1))
    return V3(pts[-1][1])


def moving(t, pts):
    return any(t0 < t < t1 and (V3(p0) - V3(p1)).length > 0.05 for (t0, p0), (t1, p1) in zip(pts, pts[1:]))


AWAY = Vector((0, 0, -80))

# ================================================================== the apartment (z = 0 floor, 3rd floor)
H_W = 2.7
STREET_Z = -9.0
DOOR = Vector((0.0, 2.5, 0))                  # front door (west wall), opening y 2..3
BED_DOOR = Vector((6.0, 1.2, 0))              # living room -> bedroom
WARD = Vector((9.6, 1.2, 0))                  # wardrobe (bedroom east wall)
L_WIN = Vector((2.5, 5.0, 0))                 # living-room window (street)
B_WIN = Vector((8.5, 5.0, 0))                 # bedroom french window -> balcony
FACADE_Y = 5.15
NB_DOOR = Vector((11.2, FACADE_Y, 0))         # the neighbour's dark balcony door
BODY = Vector((2.3, 12.2, STREET_Z))          # where Rahim lies in the street
LAMP_P = Vector((3.6, 10.7, STREET_Z))


def wall(x0, y0, x1, y1, z0, z1, m, name, holes=()):
    """axis-aligned wall from (x0,y0) to (x1,y1) with rectangular holes [(a, b, za, zb)] along its length"""
    horiz = abs(y1 - y0) < 1e-6
    L0, L1 = (x0, x1) if horiz else (y0, y1)
    th = 0.15
    cuts = sorted(holes)
    pos = L0
    parts = []

    def piece(a, b, za, zb):
        if b - a < 1e-3 or zb - za < 1e-3:
            return
        c = (a + b) / 2
        loc = (c, y0, (za + zb) / 2) if horiz else (x0, c, (za + zb) / 2)
        size = (b - a, th, zb - za) if horiz else (th, b - a, zb - za)
        parts.append(box(loc, size, m, name))
    for a, b, za, zb in cuts:
        piece(pos, a, z0, z1)
        piece(a, b, z0, za)
        piece(a, b, zb, z1)
        pos = b
    piece(pos, L1, z0, z1)
    return parts


def frame_rect(cx, cy, horiz, w, za, zb, m, name):
    """a window/door frame (4 thin bars) in a wall"""
    out = []
    t = 0.06
    if horiz:
        out += [box((cx - w / 2, cy, (za + zb) / 2), (t, 0.22, zb - za), m, name),
                box((cx + w / 2, cy, (za + zb) / 2), (t, 0.22, zb - za), m, name),
                box((cx, cy, za), (w, 0.22, t), m, name), box((cx, cy, zb), (w, 0.22, t), m, name)]
    else:
        out += [box((cx, cy - w / 2, (za + zb) / 2), (0.22, t, zb - za), m, name),
                box((cx, cy + w / 2, (za + zb) / 2), (0.22, t, zb - za), m, name),
                box((cx, cy, za), (0.22, w, t), m, name), box((cx, cy, zb), (0.22, w, t), m, name)]
    return out


def build_set():
    S = {}
    plaster = toon("Wall paint", (0.58, 0.55, 0.5), 0.06)
    plaster_b = toon("Bedroom paint", (0.42, 0.48, 0.55), 0.06)
    floor_m = toon("Floor wood", (0.36, 0.25, 0.17), 0.05)
    ceil_m = toon("Ceiling", (0.5, 0.49, 0.46), 0.04)
    wood = toon("Dark wood", (0.28, 0.18, 0.12), 0.05)
    frame_m = toon("Frame white", (0.75, 0.73, 0.68), 0.08)
    # floors / ceilings
    box((5, 2.5, -0.05), (10.3, 5.3, 0.1), floor_m, "Floor")
    box((5, 2.5, H_W + 0.05), (10.3, 5.3, 0.1), ceil_m, "Ceiling")
    box((3.0, 2.2, 0.005), (2.6, 1.8, 0.01), toon("Rug", (0.45, 0.12, 0.12), 0.06), "Rug")
    # walls
    wall(0, 0, 0, 5, 0, H_W, plaster, "Wall W", [(2.0, 3.0, 0.0, 2.1)])
    wall(0, 0, 10, 0, 0, H_W, plaster, "Wall S")
    wall(0, 5, 6, 5, 0, H_W, plaster, "Wall N", [(1.8, 3.2, 0.9, 2.2)])
    wall(6, 5, 10, 5, 0, H_W, plaster_b, "Wall N bed", [(7.8, 9.2, 0.05, 2.25)])
    wall(10, 0, 10, 5, 0, H_W, plaster_b, "Wall E")
    wall(6, 0, 6, 5, 0, H_W, plaster, "Wall mid", [(0.7, 1.7, 0.0, 2.1)])
    frame_rect(2.5, 5.0, True, 1.4, 0.9, 2.2, frame_m, "Window frame")
    frame_rect(8.5, 5.0, True, 1.4, 0.05, 2.25, frame_m, "Balcony window frame")
    frame_rect(0.0, 2.5, False, 1.0, 0.0, 2.1, wood, "Door frame")
    # the front door (hidden while we look through the peephole) + the peephole + chain
    S["door"] = [box((0.0, 2.5, 1.05), (0.07, 0.96, 2.08), toon("Front door", (0.32, 0.2, 0.13), 0.05), "Front door"),
                 ball((0.04, 2.5, 1.55), 0.025, glow_mat("Peephole", (0.9, 0.85, 0.6), 1.5), "Peephole"),
                 ball((0.06, 2.88, 1.0), 0.04, toon("Door knob", (0.75, 0.65, 0.3), 0.3), "Door knob")]
    # living room: sofa, table, floor lamp, TV, picture
    sofa_m = toon("Sofa", (0.25, 0.3, 0.42), 0.06)
    box((3.5, 0.5, 0.22), (2.2, 0.8, 0.44), sofa_m, "Sofa seat", 0.05)
    box((3.5, 0.15, 0.6), (2.2, 0.25, 0.8), sofa_m, "Sofa back", 0.05)
    for sx in (-1, 1):
        box((3.5 + sx * 1.15, 0.5, 0.35), (0.25, 0.8, 0.7), sofa_m, "Sofa arm", 0.05)
    box((3.5, 1.7, 0.22), (1.1, 0.6, 0.06), wood, "Table top")
    for dx in (-0.45, 0.45):
        for dy in (-0.22, 0.22):
            box((3.5 + dx, 1.7 + dy, 0.1), (0.05, 0.05, 0.2), wood, "Table leg")
    rod((5.4, 0.5, 0), (5.4, 0.5, 1.5), 0.02, toon("Lamp pole", (0.2, 0.2, 0.2)), "Lamp pole")
    S["lamp_shade"] = ball((5.4, 0.5, 1.6), 0.2, glow_mat("Lamp shade", (1.0, 0.8, 0.5), 6.0), "Lamp shade",
                           scale=(1, 1, 0.8))
    box((5.9, 3.4, 0.35), (0.25, 1.5, 0.7), wood, "TV stand")
    box((5.85, 3.4, 1.15), (0.06, 1.3, 0.75), toon("TV black", (0.03, 0.03, 0.04), 0.0), "TV")
    box((0.08, 4.0, 1.6), (0.03, 0.6, 0.45), frame_m, "Picture")
    box((0.1, 4.0, 1.6), (0.02, 0.5, 0.35), toon("Picture art", (0.5, 0.35, 0.25), 0.1), "Picture art")
    # bedroom: bed, nightstand with the red standby light, the wardrobe (two leaves, the left one opens)
    box((8.6, 3.8, 0.22), (1.4, 2.0, 0.44), wood, "Bed frame", 0.04)
    box((8.6, 3.8, 0.5), (1.3, 1.9, 0.14), toon("Blanket", (0.55, 0.2, 0.25), 0.06), "Blanket", 0.06)
    box((8.6, 4.55, 0.62), (0.9, 0.35, 0.12), toon("Pillow", (0.85, 0.85, 0.82), 0.1), "Pillow", 0.05)
    box((9.6, 4.6, 0.3), (0.5, 0.45, 0.6), wood, "Nightstand", 0.02)
    S["standby"] = ball((9.45, 4.4, 0.62), 0.025, glow_mat("Standby red", (1.0, 0.05, 0.03), 25.0), "Standby light")
    wd = toon("Wardrobe", (0.38, 0.27, 0.2), 0.05)
    box((9.97, 1.2, 1.1), (0.05, 1.6, 2.2), toon("Wardrobe inside", (0.05, 0.04, 0.035), 0.0), "Wardrobe back")
    box((9.75, 1.2, 2.18), (0.48, 1.62, 0.05), wd, "Wardrobe top")
    box((9.75, 1.2, 0.03), (0.48, 1.62, 0.06), wd, "Wardrobe bottom")
    for y_ in (0.42, 1.98):
        box((9.75, y_, 1.1), (0.48, 0.05, 2.2), wd, "Wardrobe side")
    S["leaf_hinge"] = empty("Wardrobe hinge", (9.5, 0.45, 0))
    leaf = box((9.5, 0.83, 1.1), (0.05, 0.76, 2.1), wd, "Wardrobe leaf")
    parent_keep(leaf, S["leaf_hinge"])
    box((9.5, 1.58, 1.1), (0.05, 0.76, 2.1), wd, "Wardrobe leaf 2")
    for y in (1.15, 1.25):
        ball((9.46, y, 1.1), 0.025, toon("Knob", (0.7, 0.6, 0.3), 0.3), "Wardrobe knob")
    # the landing outside the front door (dim flickering bulb, stair rail)
    land = toon("Landing paint", (0.35, 0.4, 0.33), 0.05)
    box((-1.6, 2.5, -0.05), (3.2, 3.6, 0.1), toon("Landing floor", (0.3, 0.3, 0.3), 0.04), "Landing floor")
    box((-1.6, 2.5, H_W + 0.05), (3.2, 3.6, 0.1), ceil_m, "Landing ceiling")
    box((-3.2, 2.5, H_W / 2), (0.15, 3.6, H_W), land, "Landing wall W")
    box((-1.6, 0.7, H_W / 2), (3.2, 0.15, H_W), land, "Landing wall S")
    for k in range(6):
        rod((-2.9 + k * 0.25, 4.1, 0), (-2.9 + k * 0.25, 4.1, 0.95), 0.015, toon("Rail", (0.15, 0.15, 0.15)), "Rail bar")
    rod((-3.0, 4.1, 0.95), (-1.6, 4.1, 0.95), 0.03, toon("Rail", (0.15, 0.15, 0.15)), "Rail top")
    S["bulb"] = ball((-1.5, 2.5, 2.55), 0.06, glow_mat("Bulb", (1.0, 0.95, 0.6), 8.0), "Landing bulb")
    for i in range(4):     # blood smears on the landing wall
        ball((-3.12, 1.6 + 0.3 * i, 1.0 + 0.25 * math.sin(i * 2.1)), 0.12 - 0.02 * i, toon("Blood", (0.35, 0.02, 0.03), 0.1),
             "Blood smear", scale=(0.2, 1.0, 1.6 - 0.3 * i))
    # the outside: our facade, balconies, the street, the buildings across
    fac = toon("Facade", (0.3, 0.3, 0.33), 0.04)
    box((5, FACADE_Y + 0.05, (STREET_Z + H_W + 1) / 2), (40, 0.1, H_W + 1 - STREET_Z), fac, "Facade")   # hidden behind walls
    for o in [o for o in bpy.data.objects if o.name.startswith("Facade")]:
        pass
    # cut the window holes out of the facade: rebuild it as pieces instead
    bpy.data.objects.remove(bpy.data.objects["Facade"])
    wall(-15, FACADE_Y + 0.05, 25, FACADE_Y + 0.05, STREET_Z, H_W + 1, fac, "Facade",
         [(1.8, 3.2, 0.9, 2.2), (7.8, 9.2, 0.05, 2.25), (10.7, 11.7, 0.0, 2.15), (12.8, 13.7, 0.0, 2.15)])
    S["nb_dark"] = box((11.2, FACADE_Y - 0.6, 1.05), (1.1, 1.0, 2.2), toon("Pitch dark", (0.0, 0.0, 0.0), 0.0), "Neighbour dark room")
    for x in (-8, -4, 14.5, 19):
        for z in (-6.5, -3.5, 1.0):
            box((x, FACADE_Y + 0.1, z), (1.1, 0.05, 1.2), toon("Dark window", (0.05, 0.06, 0.08), 0.0), "Dark window")
    slab = toon("Balcony slab", (0.38, 0.38, 0.4), 0.05)
    rail_m = toon("Balcony rail", (0.12, 0.12, 0.13), 0.05)
    for x0, x1 in ((7.4, 9.9), (10.5, 13.9)):
        box(((x0 + x1) / 2, FACADE_Y + 0.75, -0.07), (x1 - x0, 1.5, 0.14), slab, "Balcony slab")
        y_r = FACADE_Y + 1.48
        rod((x0, y_r, 1.0), (x1, y_r, 1.0), 0.03, rail_m, "Balcony rail top")
        for xx in [x0 + 0.02 + i * 0.18 for i in range(int((x1 - x0) / 0.18))]:
            rod((xx, y_r, 0), (xx, y_r, 1.0), 0.012, rail_m, "Balcony rail bar")
        for xs in (x0, x1):
            rod((xs, FACADE_Y + 0.1, 1.0), (xs, y_r, 1.0), 0.03, rail_m, "Balcony rail side")
    street = toon("Street", (0.16, 0.16, 0.18), 0.03)
    box((5, 16, STREET_Z - 0.05), (80, 22, 0.1), street, "Street")
    box((5, 7.0, STREET_Z + 0.07), (80, 3.6, 0.14), toon("Sidewalk", (0.3, 0.3, 0.31), 0.03), "Sidewalk")
    for x in range(-20, 30, 6):
        box((x, 16, STREET_Z + 0.005), (2.8, 0.14, 0.01), toon("Road line", (0.6, 0.58, 0.45), 0.1), "Road line")
    across = toon("Across", (0.22, 0.22, 0.26), 0.03)
    box((5, 27.5, STREET_Z + 12), (60, 1.0, 24), across, "Buildings across")
    rnd = random.Random(3)
    for k in range(22):
        lit = rnd.random() < 0.25
        box((rnd.uniform(-20, 30), 26.95, STREET_Z + rnd.uniform(2, 20)), (1.0, 0.05, 1.2),
            glow_mat("Lit window", (1.0, 0.75, 0.4), 2.5) if lit else toon("Dark window", (0.05, 0.06, 0.08), 0.0), "Window across")
    # the street lamp + the body + blood
    rod(LAMP_P, LAMP_P + Vector((0, 0, 4.2)), 0.07, toon("Lamp post", (0.12, 0.12, 0.13)), "Lamp post")
    rod(LAMP_P + Vector((0, 0, 4.2)), LAMP_P + Vector((-0.9, 0, 4.2)), 0.05, toon("Lamp post", (0.12, 0.12, 0.13)), "Lamp arm")
    S["lamp_head"] = ball(LAMP_P + Vector((-0.9, 0, 4.12)), 0.18, glow_mat("Street lamp", (1.0, 0.6, 0.25), 10.0), "Street lamp head",
                          scale=(1.4, 1, 0.6))
    S["blood_pool"] = ball(BODY + Vector((0.2, 0.1, 0.02)), 0.9, toon("Blood pool", (0.3, 0.01, 0.02), 0.15), "Blood pool",
                           scale=(1.3, 0.9, 0.02))
    for i in range(7):
        a = i * 0.9
        ball(BODY + Vector((1.4 * math.cos(a), 1.0 * math.sin(a), 0.02)), 0.12, toon("Blood pool", (0.3, 0.01, 0.02), 0.15),
             "Blood drop", scale=(1.3, 1.0, 0.03))
    return S


# ================================================================== people
def mom_like(name):
    p = Person(name, 0.98, 0.2, LOOKS["Mom"])
    R, hc, head = p.R, p.head_c, p.p["head"]
    hair = LOOKS["Mom"]["hair"]
    hair_cap(p, hair, off=(0, -0.14, 0.14))
    p.add(ball(hc + Vector((0, -0.95 * R, 0.2 * R)), 0.45 * R, toon("Mom hair", hair), "bun"), head)
    for sx in (-1, 1):
        p.add(ball(hc + Vector((sx * 0.88 * R, 0.1 * R, -0.25 * R)), 0.22 * R, toon("Mom hair", hair), "lock",
                   scale=(0.5, 0.7, 1.6)), head)
    scarf_wrap(p, (0.05, 0.55, 0.6))
    bpy.ops.mesh.primitive_cone_add(radius1=0.3, radius2=0.22, depth=0.45, location=(0, 0, 0.66), vertices=24)
    p.add(finish(bpy.context.object, toon("Mom top", LOOKS["Mom"]["top"]), "coat skirt", True), p.p["hips"])
    return p


def lena_like(name):
    if name == "Lena":
        return make_lena()
    LOOKS[name] = LOOKS["Lena"]
    p = Person(name, 0.62, 0.17, LOOKS["Lena"])
    R, hc, head = p.R, p.head_c, p.p["head"]
    hair = LOOKS["Lena"]["hair"]
    hair_cap(p, hair)
    for sx in (-1, 1):
        p.add(ball(hc + Vector((sx * 1.0 * R, -0.25 * R, -0.25 * R)), 0.38 * R, toon("Lena hair", hair), "pigtail",
                   scale=(0.8, 0.8, 1.3)), head)
    p.add(ball(hc + Vector((0, -0.08 * R, 0.55 * R)), 1.06 * R, toon("Lena beanie", (0.85, 0.15, 0.15)), "beanie",
               scale=(1, 1, 0.66)), head)
    p.add(ball(hc + Vector((0, -0.05 * R, 1.3 * R)), 0.28 * R, toon("Beanie rim", (0.97, 0.95, 0.88)), "pompom"), head)
    scarf_wrap(p, (0.98, 0.5, 0.65))
    bunny(p.hand_world("R") + Vector((0.02, 0.06, 0.0)), p.p["elbowR"], f"{name} bunny")
    return p


def rahim_like(name):
    LOOKS[name] = LOOKS["Rahim"]
    p = Person(name, 1.05, 0.21, LOOKS["Rahim"])
    R, hc, head = p.R, p.head_c, p.p["head"]
    ink = toon("Rahim hair", (0.1, 0.08, 0.07))
    p.add(ball(hc + Vector((0, 0.95 * R, -0.33 * R)), 0.3 * R, ink, "mustache", scale=(1.8, 0.6, 0.6)), head)
    for sx in (-1, 1):
        p.add(ball(hc + Vector((sx * 0.85 * R, 0.2 * R, -0.1 * R)), 0.2 * R, ink, "sideburn", scale=(0.5, 0.8, 1.6)), head)
    hair_cap(p, (0.1, 0.08, 0.07), off=(0, -0.15, 0.2))
    vest = toon("Rahim cardigan", (0.32, 0.3, 0.26))
    z = 0.86 * p.s + 0.29 * p.s
    p.add(box((0, 0.02, z), (0.5, 0.36, 0.5), vest, "cardigan", bevel=0.06), p.p["torso"])
    return p


def monster_parts(p, maw=True, eyes=True):
    """the thing under the face: black eyes with a red glint, a split open maw with teeth, blood.  Hidden by scale."""
    R, hc, head = p.R, p.head_c, p.p["head"]
    black = toon("Void black", (0.0, 0.0, 0.0), 0.0)
    red = glow_mat("Red glint", (1.0, 0.05, 0.02), 8.0)
    out = []
    eye_sz = 1.15 * (1.2 if p.name.startswith("Lena") else 1.0)
    if eyes:
        for sx in (-1, 1):
            ec = hc + Vector((sx * 0.37 * R, 0.8 * R, 0.08 * R))
            out.append(p.add(ball(ec + Vector((0, 0.03 * R, 0)), 0.3 * R * eye_sz, black, "void eye", scale=(1, 0.55, 1.15)), head))
            out.append(p.add(ball(ec + Vector((0, 0.2 * R, 0.05 * R)), 0.04 * R, red, "red glint", seg=8), head))
    if maw:
        maw_m = toon("Maw", (0.25, 0.0, 0.02), 0.2)
        tooth = toon("Tooth", (0.92, 0.9, 0.8), 0.3)
        mc = hc + Vector((0, 0.82 * R, -0.75 * R))
        out.append(p.add(ball(mc, 0.55 * R, maw_m, "maw", scale=(1.1, 0.45, 1.5)), head))
        for row, dz in ((1, 0.62), (-1, -0.7)):
            for k in range(9):
                a = (k - 4) / 4.0
                tp = mc + Vector((a * 0.5 * R, 0.2 * R, dz * R * (1 - 0.25 * a * a)))
                bpy.ops.mesh.primitive_cone_add(radius1=0.06 * R, radius2=0.0, depth=0.22 * R, location=tp, vertices=6,
                                                rotation=(0 if row < 0 else math.pi, 0, 0))
                out.append(p.add(finish(bpy.context.object, tooth, "tooth"), head))
        blood = toon("Blood", (0.35, 0.02, 0.03), 0.1)
        for k in range(4):
            out.append(p.add(ball(hc + Vector(((k - 1.5) * 0.25 * R, 0.85 * R, -1.25 * R - 0.15 * R * (k % 2))), 0.09 * R,
                                  blood, "blood drip", scale=(0.7, 0.4, 2.2)), head))
    return out


def make_beast():
    L = dict(skin=(0.45, 0.5, 0.45), top=(0.22, 0.22, 0.2), pants=(0.15, 0.15, 0.14), shoes=(0.1, 0.1, 0.1),
             hair=(0.1, 0.1, 0.1), iris=(0.0, 0.0, 0.0), width=0.85, brow=0.6, lid=0.0)
    LOOKS["Beast"] = L
    p = Person("Beast", 1.05, 0.2, L)
    parts = monster_parts(p)
    return p, parts


def blood_collar(p):
    blood = toon("Blood", (0.35, 0.02, 0.03), 0.1)
    z = 0.86 * p.s + 0.5 * p.s
    out = []
    for k, (x, dz, r) in enumerate(((0.06, 0.0, 0.07), (-0.05, -0.08, 0.05), (0.1, -0.15, 0.04), (-0.1, 0.03, 0.05))):
        out.append(p.add(ball((x, 0.2 * p.s, z + dz), r, blood, "blood", scale=(1.0, 0.35, 1.5)), p.p["torso"]))
    return out




# ================================================================== story times
CUT_B, CUT_C = DIPS                            # -> the neighbour's flat, -> the stairwell at dawn
T_PALM = at("lenaB2") - 1.0                    # both raise a palm
T_REV = at("lenaA2", 1) + 0.4                  # the false Lena's face splits
T_SHOVE = at("mom2") + 0.2                     # Mom steps in and shoves it back
T_BITE = at("momah") - 0.05                    # it bites her right hand
T_SLAM = at("momah", 1) + 0.25                 # the balcony door slams
T_RUN = at("mom2") + 0.5                       # we run to the kitchen door
T_HAND = at("n6") + 0.2                        # my eyes go down to her hand
T_UP = at("mom4") - 0.3                        # ...and back up to her face
T_EYES = at("mom4", 1) + 0.6                   # a red glint in her eyes
KITCH = Vector((13.25, FACADE_Y, 0))           # the neighbour's kitchen (balcony) door
NB_X0, NB_X1 = 10.25, 16.0                     # the neighbour's flat
NB_FRONT = Vector((16.0, 1.5, 0))              # its front door -> the stairwell
STEP_W, STEP_H, STEP_X0 = 0.24, 0.17, 17.4     # stairs go down along +x from the stairwell landing
SEAT_STEP = 2                                  # Mom and Lena sit on this step (counted from 1)


def build_set2(S):
    """The neighbour's flat (dark, blood) and the stairwell (dawn through a small window)."""
    plaster = toon("Neighbour paint", (0.5, 0.47, 0.4), 0.06)
    floor_m = toon("Neighbour floor", (0.33, 0.27, 0.22), 0.05)
    ceil_m = toon("Ceiling", (0.5, 0.49, 0.46), 0.04)
    blood = toon("Blood", (0.35, 0.02, 0.03), 0.1)
    pool = toon("Blood pool", (0.3, 0.01, 0.02), 0.15)
    wood = toon("Dark wood", (0.28, 0.18, 0.12), 0.05)
    cx = (NB_X0 + NB_X1) / 2
    box((cx, 2.7, -0.05), (NB_X1 - NB_X0, 4.9, 0.1), floor_m, "NB floor")
    box((cx, 2.7, H_W + 0.05), (NB_X1 - NB_X0, 4.9, 0.1), ceil_m, "NB ceiling")
    wall(NB_X0, 0.25, NB_X0, 5.1, 0, H_W, plaster, "NB wall W")
    wall(NB_X0, 0.25, NB_X1, 0.25, 0, H_W, plaster, "NB wall S")
    wall(NB_X1, 0.25, NB_X1, 5.1, 0, H_W, plaster, "NB wall E", [(1.0, 2.0, 0.0, 2.1)])
    # the closed little room behind the balcony door at 11.2 (where the thing was shoved back in)
    wall(NB_X0, 3.9, 11.9, 3.9, 0, H_W, plaster, "NB room wall S")
    wall(11.9, 3.9, 11.9, 5.1, 0, H_W, plaster, "NB room wall E")
    frame_rect(NB_X1, 1.5, False, 1.0, 0.0, 2.1, wood, "NB front door frame")
    # the balcony door leaf at 11.2 (hinge at x 10.7), open at first, slammed shut
    S["nb_hinge"] = empty("NB door hinge", (10.72, FACADE_Y + 0.02, 0))
    leaf = box((11.2, FACADE_Y + 0.02, 1.07), (0.96, 0.05, 2.1), toon("NB door", (0.3, 0.22, 0.16), 0.05), "NB door leaf")
    parent_keep(leaf, S["nb_hinge"])
    # dining table, overturned chair, the sheet over a body, blood everywhere
    box((14.3, 2.9, 0.75), (1.3, 0.8, 0.06), wood, "NB table top")
    for dx in (-0.55, 0.55):
        for dy in (-0.32, 0.32):
            box((14.3 + dx, 2.9 + dy, 0.37), (0.05, 0.05, 0.74), wood, "NB table leg")
    ch = empty("NB chair", (13.4, 2.3, 0.0))
    for o in (box((13.4, 2.3, 0.45), (0.45, 0.45, 0.05), wood, "chair seat"),
              box((13.4, 2.08, 0.75), (0.45, 0.05, 0.6), wood, "chair back")):
        parent_keep(o, ch)
    ch.rotation_euler = (D(-82), 0, D(25))
    ch.location = (13.2, 2.4, 0.25)
    sheet = toon("Sheet", (0.85, 0.84, 0.8), 0.1)
    box((12.2, 1.3, 0.14), (1.7, 0.55, 0.28), sheet, "Sheet body", 0.12)
    ball((11.45, 1.3, 0.2), 0.2, sheet, "Sheet head", scale=(1.0, 1.2, 0.8))
    ball((12.3, 1.35, 0.01), 0.8, pool, "NB blood pool", scale=(1.5, 0.8, 0.015))
    for k in range(9):        # drag marks to the kitchen door + smears on the walls
        ball((12.4 + 0.12 * k, 1.8 + 0.35 * k, 0.012), 0.12, pool, "drag mark", scale=(1.4, 0.7, 0.015))
    for k, (x, z) in enumerate(((13.0, 1.2), (13.6, 0.9), (14.9, 1.5), (15.4, 1.0))):
        ball((x, 0.33, z), 0.16 - 0.02 * k, blood, "NB smear", scale=(1.2, 0.2, 1.8))
    for k, (y, z) in enumerate(((1.0, 1.1), (2.4, 1.6))):
        ball((NB_X1 - 0.08, y + 0.1 * k, z), 0.13, blood, "hand smear", scale=(0.2, 1.0, 1.3))
    # the family photo: three faces
    box((14.2, 0.32, 1.7), (0.8, 0.03, 0.55), toon("Frame white", (0.75, 0.73, 0.68), 0.08), "Photo frame")
    box((14.2, 0.34, 1.7), (0.7, 0.02, 0.45), toon("Photo back", (0.45, 0.55, 0.6), 0.1), "Photo back")
    for k, (dx, r) in enumerate(((-0.2, 0.07), (0.0, 0.08), (0.2, 0.06))):
        ball((14.2 + dx, 0.36, 1.68 + 0.02 * k), r, toon("Photo face", (0.9, 0.7, 0.55), 0.1), "photo face",
             scale=(1, 0.2, 1.1))
    # ---- the stairwell: landing (z 0) x 16..STEP_X0, then steps down along +x, small window at the bottom
    sw = toon("Stairwell paint", (0.42, 0.44, 0.4), 0.05)
    conc = toon("Concrete", (0.4, 0.4, 0.4), 0.04)
    box(((NB_X1 + STEP_X0) / 2 + 0.05, 1.5, -0.05), (STEP_X0 - NB_X1 + 0.1, 2.6, 0.1), conc, "SW landing")
    n_steps = 10
    for k in range(1, n_steps + 1):
        x = STEP_X0 + (k - 0.5) * STEP_W
        box((x, 1.5, -k * STEP_H / 2 - 0.05), (STEP_W, 2.6, k * STEP_H + 0.1), conc, "SW step")
    x_end = STEP_X0 + n_steps * STEP_W
    box((x_end + 0.8, 1.5, -n_steps * STEP_H - 0.05), (1.6, 2.6, 0.1), conc, "SW bottom landing")
    for y_ in (0.2, 2.8):
        box(((NB_X1 + x_end + 1.6) / 2, y_, 0.6), (x_end + 1.6 - NB_X1, 0.1, H_W + 2.4), sw, "SW wall")
    box((x_end + 1.6, 1.5, 0.6), (0.1, 2.7, H_W + 2.4), sw, "SW wall end")
    box(((NB_X1 + x_end + 1.6) / 2, 1.5, H_W + 0.05), (x_end + 1.6 - NB_X1, 2.7, 0.1), ceil_m, "SW ceiling")
    rail = toon("Rail", (0.15, 0.15, 0.15))
    rod((STEP_X0, 0.45, 0.95), (x_end, 0.45, 0.95 - n_steps * STEP_H), 0.03, rail, "SW rail")
    win_c = Vector((x_end + 1.55, 1.5, -n_steps * STEP_H + 1.9))
    S["sw_window"] = box(win_c, (0.05, 0.9, 0.7), glow_mat("Dawn window", (1.0, 0.7, 0.55), 1.2), "Dawn window")
    frame_rect(x_end + 1.55, 1.5, False, 0.9, win_c.z - 0.35, win_c.z + 0.35, toon("Frame white", (0.75, 0.73, 0.68), 0.08),
               "Dawn window frame")
    S["sw_win_c"] = win_c
    for k in range(3):        # bloody hand prints on the stairwell wall (someone went down)
        ball((STEP_X0 + 0.6 + 0.5 * k, 2.74, 0.9 - 0.25 * k), 0.08, blood, "SW print", scale=(1.0, 0.2, 1.2))


def heart(parent_obj, loc, name):
    """a red heart drawn on the palm: on the fingertip side of the ball hand (it faces me when the arm is raised
    forward), lobes left/right, point toward the body's back (= down in the raised pose)"""
    red = toon("Heart ink", (0.85, 0.05, 0.08), 0.2)
    out = []
    for sx in (-1, 1):
        out.append(ball(loc + Vector((sx * 0.017, 0.012, 0)), 0.019, red, name + " lobe", scale=(1, 1, 0.3)))
    bpy.ops.mesh.primitive_cone_add(radius1=0.03, radius2=0.0, depth=0.04, location=loc + Vector((0, -0.012, 0)),
                                    vertices=8, rotation=(math.pi / 2, 0, 0))
    o = finish(bpy.context.object, red, name + " point")
    o.scale = (1, 1, 0.3)
    out.append(o)
    for o in out:
        parent_keep(o, parent_obj)
    return out


def bite(person, name):
    """a fresh bite on the back of the right hand: dark wound, tooth marks, blood running down"""
    hp = person.hand_world("R")
    blood = toon("Blood", (0.35, 0.02, 0.03), 0.1)
    dark = toon("Wound dark", (0.18, 0.0, 0.01), 0.1)
    out = [ball(hp + Vector((0, 0.045, 0)), 0.05, dark, name + " wound", scale=(1.3, 0.4, 1.3))]
    for k in range(6):
        a = k / 6 * 2 * math.pi
        out.append(ball(hp + Vector((0.05 * math.cos(a), 0.05, 0.05 * math.sin(a))), 0.011, blood, name + " tooth mark"))
    for k in range(3):
        out.append(ball(hp + Vector((-0.02 + 0.02 * k, 0.05, -0.04 - 0.02 * k)), 0.012, blood, name + " drip",
                        scale=(0.8, 0.8, 2.4)))
    for o in out:
        parent_keep(o, person.p["elbowR"])
    return out


# ================================================================== build
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, N
    scene.frame_step = 2
    print("build: set", flush=True)
    S = build_set()
    build_set2(S)
    print("build: people", flush=True)
    mom, lena = mom_like("Mom"), lena_like("Lena")
    lena2 = lena_like("Lena2")
    lena2_maw = monster_parts(lena2)
    heart_root = empty("Heart root", (0, 0, 0))
    hearts = heart(heart_root, Vector((0, 0, 0)), "Lena heart")
    heart_root.rotation_mode = "XYZ"
    wound = bite(mom, "Mom bite")
    R, hc = mom.R, mom.head_c
    glints = [mom.add(ball(hc + Vector((sx * 0.37 * R, 1.02 * R, 0.12 * R)), 0.035 * R,
                           glow_mat("Red glint", (1.0, 0.05, 0.02), 8.0), "red glint", seg=8), mom.p["head"])
              for sx in (-1, 1)]

    print("build: lights", flush=True)
    setup_render(scene, samples=int(os.environ.get("SAMPLES", "12")), res=(540, 960), sky=(0.01, 0.012, 0.025),
                 sky_strength=1.0)
    scene.cycles.max_bounces = 3
    scene.cycles.transparent_max_bounces = 8

    def light(kind, loc, energy, color, size=0.2, rot=(0, 0, 0), name="Light"):
        bpy.ops.object.light_add(type=kind, location=loc, rotation=rot)
        o = bpy.context.object
        o.name = name
        o.data.energy = energy
        o.data.color = color
        if kind in ("POINT", "SPOT"):
            o.data.shadow_soft_size = size
        if kind == "AREA":
            o.data.size = size
        return o
    moon = light("SUN", (0, 0, 10), 0.35, (0.55, 0.65, 1.0), rot=(D(50), 0, D(200)), name="Moon")
    moon.data.angle = D(4)
    balc = light("AREA", (12.0, 8.5, 5), 280, (0.45, 0.55, 1.0), 4.0, rot=(D(-50), 0, D(180)), name="Moon balcony")
    nb_moon = light("AREA", (13.25, 4.6, 2.5), 28, (0.5, 0.6, 1.0), 1.2, rot=(D(-50), 0, 0), name="NB moon in")
    nb_glow = light("POINT", (15.2, 3.8, 2.2), 3, (0.6, 0.7, 1.0), 0.6, name="NB fill")
    win_c = S["sw_win_c"]
    dawn = light("AREA", win_c + Vector((-0.15, 0, 0)), 55, (1.0, 0.72, 0.55), 0.9, rot=(0, D(90), 0), name="Dawn")
    dawn_fill = light("POINT", (17.0, 1.5, 2.2), 4, (0.75, 0.8, 1.0), 0.8, name="Stairwell fill")
    for nm in ("Lamp shade",):
        if nm in bpy.data.materials:
            bpy.data.materials[nm].node_tree.nodes["Emission"].inputs["Strength"].default_value = 0.0

    print("build: animation", flush=True)
    cam = make_camera(scene)
    cam.data.lens = 13
    arms = POVArms(cam)
    arms.reach = 1.1
    fill = light("POINT", (0, 0, 0), 6, (0.7, 0.75, 1.0), 0.5, name="Cam fill")
    parent_local(fill, cam)
    fill.location = (0, 0.3, 0.2)

    rnd = random.Random(11)
    sh = [(0, 0, 0)]
    for f in range(1, N + 2):
        a = sh[-1]
        sh.append(tuple(0.8 * a[i] + 0.2 * rnd.uniform(-1, 1) for i in range(3)))

    seat_z = -SEAT_STEP * STEP_H
    seat_x = STEP_X0 + (SEAT_STEP - 0.5) * STEP_W + 0.05
    MOM_SEAT, LENA_SEAT = Vector((seat_x, 1.85, seat_z)), Vector((seat_x, 2.4, seat_z))
    ME_C = Vector((16.75, 1.75, 0.0))
    L2_HOME = NB_DOOR + Vector((0, 0.25, 0))
    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS
        palm = win(t, T_PALM, T_REV - 0.1, 0.5)

        # ---------------- the second Lena (the thing)
        if t < T_REV:
            lena2.pose(f, t, L2_HOME, yaw_to(Vector((12.1, 6.05, 0)) - L2_HOME), worry=-0.4 if t > at("lenaB1") else 1.2,
                       reach2=(85, 25) if palm > 0.5 else None, hug=0.3 * (1 - palm))
            show(lena2_maw, f, False)
        elif t < T_SLAM + 0.3:
            u = seg(t, T_REV + 0.1, T_REV + 0.7)
            back = seg(t, T_SHOVE, T_SLAM - 0.1)
            lp = L2_HOME.lerp(Vector((11.75, 5.85, 0)), u).lerp(Vector((11.2, 4.6, 0)), back)
            lena2.pose(f, t, lp, yaw_to(Vector((12.1, 6.05, 0)) - lp), lean=-30, run=0.6 * (0 < u < 1), worry=-1.0, talk=False,
                       reach=(110 + 20 * math.sin(t * 9), -15), reach2=(110 + 20 * math.sin(t * 9 + 1), 15))
            lena2.p["jaw"].rotation_euler = (D(-55 - 10 * math.sin(t * 6)), 0, 0)
            lena2.p["jaw"].keyframe_insert("rotation_euler", frame=f)
            show(lena2_maw, f, True)
        else:
            lena2.pose(f, t, AWAY, 0, talk=False)
            show(lena2_maw, f, False)
        S["nb_hinge"].rotation_euler = (0, 0, D(100) * (1 - seg(t, T_SLAM - 0.25, T_SLAM)))
        key(S["nb_hinge"], f, "rotation_euler")

        # ---------------- Mom
        if t < CUT_B:
            hold = (13.25, 5.75, 0)
            mpts = [(0, hold), (T_SHOVE - 0.3, hold), (T_SHOVE + 0.4, (12.05, 5.75, 0)), (T_SLAM + 0.2, (11.75, 5.6, 0)),
                    (T_SLAM + 0.6, (12.3, 5.7, 0)), (CUT_B, (13.25, 5.0, 0))]
            mp = path(t, mpts)
            if t < T_SHOVE - 0.3:
                fac = yaw_to(Vector((12.1, 6.05, 0)) - mp)
                if at("mom1") - 0.3 < t < at("mom1", 1) + 0.3:
                    fac = yaw_to(L2_HOME - mp)
            elif t < T_SLAM + 0.3:
                fac = yaw_to(Vector((11.2, 5.0, 0)) - mp)
            else:
                fac = yaw_to(KITCH - mp)
            pushing = T_SHOVE - 0.2 < t < T_SLAM + 0.1
            yank = win(t, T_BITE, T_BITE + 0.9, 0.15)
            mom.pose(f, t, mp, fac, run=0.8 * moving(t, mpts), worry=1.8, lean=-20 if pushing else -12,
                     hug=0.6 * (1 - seg(t, T_SHOVE - 0.5, T_SHOVE - 0.2)),
                     reach=((95, -5) if not yank else (35, -40)) if pushing else None,
                     reach2=(95, 5) if pushing else None)
        elif t < CUT_C:                                  # leads us through the dark flat to the front door
            mpts = [(CUT_B, (13.6, 3.6, 0)), (CUT_B + 1.2, (14.3, 3.1, 0)), (at("n4", 1) - 0.3, (15.2, 1.9, 0)),
                    (at("n5") - 0.9, (16.6, 1.5, 0)), (CUT_C, (17.3, 1.5, 0))]
            mp = path(t, mpts)
            mom.pose(f, t, mp, yaw_to(V3(mpts[-1][1]) - mp) if moving(t, mpts) else 90 + 90, run=0.5 * moving(t, mpts),
                     worry=1.8, reach=(40, -30))
        else:                                            # sitting on the stairs, her bitten hand on her knee
            calm = seg(t, at("mom4") - 0.2, at("mom4") + 0.6)
            mom.pose(f, t, MOM_SEAT, 90, sit=1.0, seat_h=0.42, worry=1.4 * (1 - calm) - 0.6 * calm,
                     look=(-8 * (1 - calm), -6 + 4 * calm), reach=(38, -8), reach2=(30, 30))
        show(wound, f, t >= T_BITE + 0.05)
        show(glints, f, t >= T_EYES)

        # ---------------- Lena (the real one)
        if t < CUT_B:
            lpts = [(0, (13.05, 6.2, 0)), (T_RUN, (13.05, 6.2, 0)), (T_RUN + 1.2, (13.3, 5.4, 0)), (CUT_B, (13.3, 4.9, 0))]
            lp = path(t, lpts)
            fac = yaw_to(Vector((12.1, 6.05, 0)) - lp) if t < T_RUN else yaw_to(KITCH - lp)
            lena.pose(f, t, lp, fac, run=moving(t, lpts), worry=2.0, hug=0.6 * (1 - palm) * (t < T_RUN),
                      reach2=(85, -25) if palm > 0.5 else None)
        elif t < CUT_C:
            lpts = [(CUT_B, (14.0, 4.2, 0)), (CUT_B + 1.4, (14.6, 3.8, 0)), (at("n4", 1), (15.3, 2.1, 0)),
                    (at("n5") - 0.7, (16.3, 1.9, 0)), (CUT_C, (17.0, 1.9, 0))]
            lp = path(t, lpts)
            lena.pose(f, t, lp, yaw_to(V3(lpts[-1][1]) - lp) if moving(t, lpts) else 180, run=moving(t, lpts), worry=2.0)
        else:
            look_hand = win(t, at("lena3") - 0.4, at("mom4", 1), 0.4)
            lena.pose(f, t, LENA_SEAT, 90, sit=1.0, seat_h=0.3, worry=1.8, hug=0.35 * (1 - look_hand),
                      look=(-40 * look_hand, -25 * look_hand))
        P = dict(mom=mom, lena=lena, lena2=lena2, ME_C=ME_C, L2=L2_HOME)
        if T_PALM - 0.3 < t < T_REV or T_HAND - 0.2 < t < T_UP + 1.5:
            scene.frame_set(f)                       # evaluate the poses keyed so far: real hand positions
            P["ln_palm"], P["l2_palm"], P["mom_hand"] = lena.hand_world("L"), lena2.hand_world("L"), mom.hand_world("R")
            cam_eye = Vector((12.1, 6.05, EYE))
            d = (cam_eye - P["ln_palm"]).normalized()
            heart_root.location = P["ln_palm"] + d * 0.055
            heart_root.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        heart_root.scale = (1.7, 1.7, 1.7) if T_PALM + 0.2 < t < T_REV else (0.001, 0.001, 0.001)
        key(heart_root, f, "location", "rotation_euler", "scale")

        # ---------------- my eyes + hands
        cam_pose(cam, arms, f, t, sh[f], P)

    scene.frame_set(1)
    return scene


EYE = 1.45
SIT_EYE = 0.95


def cam_pose(cam, arms, f, t, shk, P):
    amp, hands, lens = 0.05, "low", 13
    if t < CUT_B:                                            # A: the neighbour's balcony
        pos = Vector((12.1, 6.05, EYE))
        lena_head = P["lena"].p["root"].location + Vector((0, 0, 0.85))
        l2_head = P["L2"] + Vector((0, 0, 0.85))
        mom_head = P["mom"].p["root"].location + Vector((0, 0, 1.5))
        # who I look at, by line
        targets = [(0, l2_head), (at("lenaA1") - 0.3, lena_head), (at("lenaB1") - 0.3, l2_head), (at("mom1") - 0.2, mom_head),
                   (at("n2"), l2_head), (at("n3"), lena_head), (at("me1") - 0.2, lena_head), (T_PALM - 0.2, l2_head)]
        tgt = targets[0][1]
        for t0, p in targets:
            if t >= t0:
                tgt = p
        yaw, pitch = look(pos, tgt)
        if T_PALM <= t < T_REV:                              # the palms: the false one first, then the heart
            l2_palm, ln_palm = P["l2_palm"], P["ln_palm"]
            k = seg(t, at("lenaA2") - 0.6, at("lenaA2"))
            y1, p1 = look(pos, l2_palm)
            y2, p2 = look(pos, ln_palm)
            yaw, pitch = lerp_yaw(y1, y2, k), lerp(p1, p2, k)
            lens = 13 + 9 * seg(t, T_PALM, T_PALM + 0.8)
        if T_REV <= t < T_RUN:                               # its face splits: jolt back
            yaw, pitch = look(pos, P["lena2"].p["root"].location + Vector((0, 0, 0.8)))
            pos = pos + Vector((0.45, 0.1, -0.05)) * seg(t, T_REV, T_REV + 0.4)
            lens = 16
            amp += 0.7 * seg(t, T_REV, T_REV + 0.2)
        if t >= T_RUN:                                       # run to the kitchen door
            pts = [(T_RUN, (12.55, 6.15, EYE)), (T_SLAM, (12.9, 5.9, EYE)), (CUT_B, (13.25, 5.3, EYE))]
            pos = path(t, pts)
            if t < T_SLAM + 0.2:
                yaw, pitch = look(pos, P["mom"].p["root"].location + Vector((0, 0, 1.1)))
                lens = 13
            else:
                yaw, pitch = look(pos, KITCH + Vector((0, -1.0, 1.2)))
            amp += 0.45
        hands = "low" if t < T_REV else "run"
    elif t < CUT_C:                                          # B: the neighbour's flat
        pts = [(CUT_B, (13.25, 4.5, EYE)), (CUT_B + 1.6, (13.6, 3.6, EYE)), (at("n4", 1) - 0.2, (14.6, 2.0, EYE)),
               (at("n5") - 0.6, (15.9, 1.6, EYE)), (CUT_C, (16.6, 1.6, EYE))]
        pos = path(t, pts)
        pos = pos + Vector((0, 0, 0.03 * math.sin(t * 2 * math.pi * 1.6)))
        look_pts = [(CUT_B, Vector((12.2, 1.3, 0.2))), (CUT_B + 2.4, Vector((12.2, 1.3, 0.2))),
                    (CUT_B + 3.4, Vector((14.2, 0.34, 1.7))), (at("n4", 1) - 0.1, Vector((14.2, 0.34, 1.7))),
                    (at("n4", 1) + 0.6, NB_FRONT + Vector((0, 0, 1.2))), (CUT_C, NB_FRONT + Vector((2.0, 0, 0.6)))]
        yaw, pitch = look(pos, path(t, look_pts))
        amp += 0.15
    else:                                                    # C: the stairwell at dawn, sitting
        pos = P["ME_C"] + Vector((0, 0, SIT_EYE))
        mom = P["mom"]
        face = mom.p["root"].location + Vector((0, 0, 0.42 + 0.75))
        win_c = Vector((STEP_X0 + 10 * STEP_W + 1.55, 1.5, -10 * STEP_H + 1.9))
        if t < at("n5", 1) + 0.6:                            # the dawn window, then down to them
            k = seg(t, at("n5"), at("n5", 1) + 0.6)
            y1, p1 = look(pos, win_c)
            y2, p2 = look(pos, face)
            yaw, pitch = lerp_yaw(y1, y2, k), lerp(p1, p2, k)
        else:
            yaw, pitch = look(pos, face)
        if t >= T_HAND and "mom_hand" in P:                  # down to her hand
            hand = P["mom_hand"]
            k = seg(t, T_HAND, T_HAND + 1.2) * (1 - seg(t, T_UP, T_UP + 1.4))
            y2, p2 = look(pos, hand)
            yaw, pitch = lerp_yaw(yaw, y2, k), lerp(pitch, p2, k)
            lens = 13 + 12 * k
        if t >= T_UP + 0.6:                                  # her face: slow push in, she doesn't blink
            lens = 13 + 17 * seg(t, T_UP + 0.6, END)
            pos = pos + Vector((0.25, 0, 0.05)) * seg(t, T_UP + 0.6, END)
        amp = 0.03
        hands = "low"
    cam.data.lens = lens
    cam.data.keyframe_insert("lens", frame=f)
    cam.location = pos
    cam.rotation_euler = (D(90 + pitch + shk[0] * amp * 3), D(shk[1] * amp * 2), D(yaw + shk[2] * amp * 3))
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    if hands == "run":
        s_ = math.sin(t * 2 * math.pi * 2.4)
        R_, L_ = (0.3, -0.35 + 0.1 * s_, -0.45), (-0.3, -0.35 - 0.1 * s_, -0.45)
    else:
        R_, L_ = (0.28, -0.5, -0.45), (-0.3, -0.5, -0.45)
    arms.set(f, "R", R_)
    arms.set(f, "L", L_)


if __name__ == "__main__":
    sc = build()
    print("SCENE_OK", N, flush=True)
    if arg("--save"):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "scene.blend"))
    if arg("--still"):
        os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
        for fr_ in str(arg("--still")).split(","):
            sc.frame_set(int(fr_))
            sc.render.filepath = os.path.join(HERE, "test", f"s_{int(fr_):04d}.png")
            bpy.ops.render.render(write_still=True)
