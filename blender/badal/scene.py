"""
«بدل» — dark vertical toon POV short in the «واگن آخر» style.

A  night, at the living-room window: in the street below, under a flickering lamp, a grey thing crouches over Mr Rahim
   and eats; the lamp dies for a blink and the thing stands up as Rahim — and looks up at our window.
B  knocking: "Rahim" at the door.  Mom hurries to open, Lena: he died an hour ago.  Through the peephole: he doesn't
   blink, blood on his collar, he tilts his head.  Mom sends us to the bedroom.
C  (dip) the bedroom, the power dies: red standby light, moonlight.  "Mom" in the doorway: come out, it's gone.
   Mom's whisper from the wardrobe: don't, I'm here.  The bunny's name?  The wardrobe: «هویج».  The doorway: come
   out... — and its face splits open.
D  out of the window, onto the balcony, a jump to the neighbour's balcony; the thing reaches out of our window.
E  Mom and Lena hug in front of me.  Behind me, from the neighbour's dark door, Lena's voice: "I'm here."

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
from captions import END, KEY_OF, DIPS, PEEP  # noqa: E402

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

# ================================================================== story times
CUT_C = DIPS[0]                               # -> the bedroom
T_SWAP = at("n2", 1) - 1.0                    # the lamp dies; the thing is Rahim now
T_TURN = at("rahim1") - 1.0                   # knock: I turn from the window to the door
T_RUN = at("mom2") + 0.8                      # we run to the bedroom
T_OUT = at("n4") + 0.9                        # the power dies
T_FAKE = at("fake1") - 1.2                    # "Mom" appears in the doorway
T_CRACK = at("mom3") - 0.4                    # the wardrobe door opens a crack
T_REV = at("fake2", 1) + 0.15                 # its face splits open
T_WIN, T_BALC, T_JUMP, T_LAND = T_REV + 1.0, T_REV + 1.6, T_REV + 2.0, T_REV + 2.7
T_E = at("me2") - 0.9                         # on the neighbour's balcony
T_L2 = at("lena3") - 0.15                     # the second Lena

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
         [(1.8, 3.2, 0.9, 2.2), (7.8, 9.2, 0.05, 2.25), (10.7, 11.7, 0.0, 2.15)])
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


# ================================================================== build
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, N
    scene.frame_step = 2
    print("build: set", flush=True)
    S = build_set()
    print("build: people", flush=True)
    mom, lena = mom_like("Mom"), lena_like("Lena")
    fake = mom_like("FakeMom")
    fake_parts = monster_parts(fake)
    lena2 = lena_like("Lena2")
    lena2_parts = monster_parts(lena2, maw=False)
    rahim = rahim_like("Rahim")
    rahim_blood = blood_collar(rahim)
    body = rahim_like("RahimBody")
    beast, beast_parts = make_beast()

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
    living = light("POINT", (5.4, 0.5, 1.55), 55, (1.0, 0.72, 0.45), 0.25, name="Living lamp")
    ceil = light("POINT", (3.0, 2.5, 2.5), 25, (1.0, 0.85, 0.7), 0.5, name="Living ceiling")
    street = light("POINT", LAMP_P + Vector((-0.9, 0, 3.9)), 900, (1.0, 0.55, 0.22), 0.3, name="Street lamp")
    bulb = light("POINT", (-1.5, 2.5, 2.4), 40, (0.95, 1.0, 0.6), 0.1, name="Landing bulb")
    standby = light("POINT", (9.45, 4.3, 0.65), 12, (1.0, 0.05, 0.03), 0.05, name="Standby")
    moonwin = light("AREA", (8.5, 6.6, 2.6), 160, (0.5, 0.6, 1.0), 2.0, rot=(D(-60), 0, D(180)), name="Moon window")
    balc = light("AREA", (11.5, 8.5, 5), 260, (0.45, 0.55, 1.0), 4.0, rot=(D(-50), 0, D(180)), name="Moon balcony")
    hall_back = light("AREA", (4.8, 1.2, 2.3), 40, (0.55, 0.6, 0.9), 1.0, rot=(D(30), D(-60), 0), name="Doorway back")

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
    flick = [rnd.random() for _ in range(N + 2)]

    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS
        A, B, C = t < T_TURN, T_TURN <= t < CUT_C, t >= CUT_C

        # ---------------- the thing + Rahim's body in the street
        swap = t >= T_SWAP
        beast.pose(f, t, BODY + Vector((-0.6, -0.2, 0)) if not swap else AWAY, -70, crouch=1.0, lean=-35,
                   look=(0, -35 + 12 * math.sin(t * 7)), talk=False, worry=0.0, reach=(40 + 20 * math.sin(t * 6), -10),
                   reach2=(40 + 20 * math.sin(t * 6 + 1.5), 10))
        show(beast_parts, f, True)
        body.pose(f, t, BODY if not swap else AWAY, 90, talk=False, worry=0.0)
        body.p["root"].rotation_euler = (D(-90), 0, D(90))      # lying on his back
        body.p["root"].keyframe_insert("rotation_euler", frame=f)
        show([S["blood_pool"]], f, t > 0)

        # ---------------- Rahim (the thing wearing him)
        if T_SWAP <= t < at("n2", 1) + 2.0:                       # stands up in the street, looks up at us
            rp = BODY + Vector((-0.3, 0, 0))
            rahim.pose(f, t, rp, 180, look=(0, 48 * seg(t, T_SWAP + 0.3, T_SWAP + 1.4)), talk=False, worry=0.0)
        elif T_TURN - 0.5 <= t < CUT_C:                          # at our door on the landing
            lean_in = seg(t, at("rahim2"), at("rahim2", 1))
            rahim.pose(f, t, Vector((-1.25 + 0.35 * lean_in, 2.5, 0)), 270,
                       look=(18 * math.sin(t * 0.9) * seg(t, at("n3"), at("n3") + 1) + 25 * lean_in, 4), worry=-0.6,
                       reach=(90, 8) if t < at("lena1") else None)
        else:
            rahim.pose(f, t, AWAY, 0, talk=False)
        show(rahim_blood, f, True)

        # ---------------- Mom
        mom_pts = [(0, (2.95, 0.55)), (at("mom1") - 0.2, (2.95, 0.55)), (at("mom1") + 1.3, (0.75, 2.6)),
                   (at("n3") - 0.2, (0.75, 2.6)), (at("n3") + 0.6, (0.9, 1.6)), (T_RUN, (0.9, 1.6)), (T_RUN + 0.8, (0.8, 2.4))]
        if t < CUT_C:
            mp = path(t, mom_pts)
            seated = 1 - seg(t, at("mom1") - 0.3, at("mom1"))
            if t < at("mom1"):
                fac = lerp_yaw(0, yaw_to(DOOR - Vector((mp.x, mp.y, 0))), seg(t, T_TURN - 0.4, T_TURN + 0.3))
            elif t < at("lena1"):
                fac = yaw_to(Vector((-1, 0, 0)))
            elif t < at("n3"):
                fac = yaw_to(Vector((4.0, 0.6, 0)) - mp)
            elif t < at("mom2"):
                fac = yaw_to(DOOR - mp)
            else:
                fac = yaw_to(Vector((1.6, 2.6, 0)) - mp)
            mom.pose(f, t, mp, fac, run=0.6 * moving(t, mom_pts), sit=seated, seat_h=0.45,
                     reach=(80, -10) if at("mom1") + 1.3 < t < at("lena1") + 0.6 else None,
                     reach2=(70, 30) if at("mom2") - 0.2 < t < T_RUN + 0.5 else None, worry=1.6 if t > at("lena1") else 0.6)
        elif t < T_REV:                                           # in the wardrobe (seen through the crack)
            mom.pose(f, t, WARD + Vector((0.12, -0.25, 0)), 90, look=(-25, -5), worry=2.0)
        else:                                                     # out, through the window, the jump, the balcony
            mpts = [(T_REV, WARD + Vector((-0.3, 0.3, 0))), (T_WIN - 0.1, (8.9, 4.5, 0)), (T_BALC - 0.1, (8.9, 5.8, 0)),
                    (T_JUMP - 0.15, (9.6, 5.8, 0)), (T_LAND - 0.2, (12.4, 5.85, 0)), (T_E - 0.5, (13.25, 5.75, 0))]
            mp = path(t, mpts)
            hop = 0.5 * math.sin(math.pi * seg(t, T_JUMP - 0.15, T_LAND - 0.2)) if T_JUMP - 0.15 < t < T_LAND - 0.2 else 0
            fac = yaw_to(Vector((12.0, 6.05, 0)) - mp) if t > T_E - 0.5 else yaw_to(V3(mpts[-1][1]) - mp) if moving(t, mpts) else 90
            mom.pose(f, t, mp + Vector((0, 0, hop)), fac, run=0.9 * moving(t, mpts), worry=1.4,
                     hug=win(t, at("me2") - 0.3, END, 0.6) * 0.6)

        # ---------------- Lena
        lena_pts = [(T_RUN - 0.2, (4.0, 0.6)), (T_RUN + 1.1, (5.4, 1.2)), (CUT_C - 0.2, (6.9, 1.6))]
        if t < CUT_C:
            lp = path(t, [(0, (4.0, 0.6))] + lena_pts)
            seated = 1 - seg(t, T_RUN - 0.3, T_RUN)
            fac = 0 if t < T_TURN else yaw_to(Vector((0.4, 2.5, 0)) - lp)
            if t > T_RUN:
                fac = yaw_to(Vector((7, 2, 0)) - lp)
            lena.pose(f, t, lp, fac, sit=seated, seat_h=0.45, run=moving(t, lena_pts), worry=1.8 if t > at("rahim1") else 0.5,
                      hug=0.7 * win(t, at("rahim1"), at("mom2"), 0.5))
        elif t < T_REV:
            lp = Vector((7.8, 2.55, 0))
            lena.pose(f, t, lp, yaw_to(BED_DOOR - lp), crouch=1.0, worry=2.0, hug=0.8)
        else:
            lpts = [(T_REV, (7.8, 2.55, 0)), (T_WIN - 0.2, (8.2, 4.6, 0)), (T_BALC - 0.2, (8.2, 5.8, 0)),
                    (T_JUMP - 0.25, (9.5, 5.95, 0)), (T_LAND - 0.3, (12.5, 6.15, 0)), (T_E - 0.6, (13.05, 6.2, 0))]
            lp = path(t, lpts)
            hop = 0.5 * math.sin(math.pi * seg(t, T_JUMP - 0.25, T_LAND - 0.3)) if T_JUMP - 0.25 < t < T_LAND - 0.3 else 0
            fac = yaw_to(Vector((13.25, 5.75, 0)) - lp) if t > T_E - 0.6 else (yaw_to(V3(lpts[-1][1]) - lp) if moving(t, lpts) else 0)
            if t > at("lena2") - 0.3:
                fac = lerp_yaw(fac, yaw_to(Vector((12.0, 6.05, 0)) - lp), seg(t, at("lena2") - 0.3, at("lena2")))
            lena.pose(f, t, lp + Vector((0, 0, hop)), fac, run=moving(t, lpts), worry=1.6, hug=win(t, at("me2") - 0.3, END, 0.6))

        # ---------------- "Mom" (the thing) in the doorway, then the reveal, then at our window
        if t < T_FAKE:
            fake.pose(f, t, AWAY, 0, talk=False)
            show(fake_parts, f, False)
        elif t < T_REV:
            fp = BED_DOOR + Vector((-0.35, 0, 0))
            fake.pose(f, t, fp, 270, worry=-0.4, look=(8 * math.sin(t * 0.7), -4), reach2=(30, 20) if t > at("me1") else None)
            show(fake_parts, f, False)
        else:
            u = seg(t, T_REV + 0.15, T_REV + 1.0)
            fp = (BED_DOOR + Vector((-0.35, 0, 0))).lerp(Vector((7.6, 3.0, 0)), u)
            if t > T_WIN + 0.3:                                   # leans out of our window, reaching for us
                fp = Vector((7.6, 3.0, 0)).lerp(Vector((8.5, 4.75, 0)), seg(t, T_WIN + 0.3, T_JUMP + 0.4))
            fac = yaw_to(Vector((8.5, 6.0, 0)) - fp) if t > T_WIN else 300
            fake.pose(f, t, fp, fac, run=0.9 * (0 < u < 1), lean=-25, worry=-1.0, talk=False,
                      reach=(110 + 20 * math.sin(t * 9), -15), reach2=(110 + 20 * math.sin(t * 9 + 1), 15))
            fake.p["jaw"].rotation_euler = (D(-55 - 10 * math.sin(t * 6)), 0, 0)
            fake.p["jaw"].keyframe_insert("rotation_euler", frame=f)
            show(fake_parts, f, True)
        if t >= T_E and t > at("n5", 1):                          # gone from the window at the end
            fake.pose(f, t, AWAY, 0, talk=False)

        # ---------------- the second Lena in the neighbour's door
        if t >= T_L2:
            l2 = NB_DOOR + Vector((0, 0.25, 0))
            lena2.pose(f, t, l2, yaw_to(Vector((12.3, 6.05, 0)) - l2), worry=-0.5, talk=None)
        else:
            lena2.pose(f, t, AWAY, 0, talk=False)
        show(lena2_parts, f, True)

        # ---------------- doors, lights, flicker
        show(S["door"], f, not (PEEP[0] <= t <= PEEP[1]))
        S["leaf_hinge"].rotation_euler = (0, 0, D(28) * win(t, T_CRACK, T_REV - 0.1, 0.5) + D(80) * seg(t, T_REV, T_REV + 0.5))
        key(S["leaf_hinge"], f, "rotation_euler")
        fl = flick[f]
        on = not (T_SWAP - 0.05 <= t < T_SWAP + 0.35) and fl > 0.06
        street.data.energy = 900 * (1.0 if on else 0.0) * (0.75 + 0.25 * fl)
        key(street.data, f, "energy")
        bulb.data.energy = 40 * (1 if fl > 0.15 else 0.05)
        key(bulb.data, f, "energy")
        power = 0.0 if t >= T_OUT else (1.0 if fl > 0.04 or t < at("rahim1") else 0.2)
        living.data.energy = 55 * power
        ceil.data.energy = 25 * power
        key(living.data, f, "energy")
        key(ceil.data, f, "energy")

        # ---------------- my eyes + hands
        cam_pose(cam, arms, f, t, sh[f], dict(mom=mom, lena=lena, fake=fake, rahim=rahim, lena2=lena2))

    for mat_name, strength_on in (("Lamp shade", 6.0),):
        m = bpy.data.materials[mat_name]
        em = m.node_tree.nodes["Emission"]
        for f, v in ((1, strength_on), (int(T_OUT * FPS), strength_on), (int(T_OUT * FPS) + 2, 0.0)):
            em.inputs["Strength"].default_value = v
            em.inputs["Strength"].keyframe_insert("default_value", frame=f)
    scene.frame_set(1)
    return scene


EYE = 1.45


def cam_pose(cam, arms, f, t, shk, P):
    amp, hands, lens = 0.05, "low", 13
    if t < T_TURN:                                            # A: at the living-room window, looking down
        pos = Vector((2.5, 5.12, 1.6))                         # leaning out of the open window
        yaw, pitch = look(pos, BODY + Vector((0, 0, 0.6)))
        zoom = seg(t, at("n1"), at("n1") + 3.0) * (1 - seg(t, T_TURN - 0.6, T_TURN))
        lens = 13 + 15 * zoom
        if t > T_SWAP + 0.4:                                  # he looks up at me: jolt back
            pos = pos + Vector((0, -0.3, 0)) * seg(t, T_SWAP + 1.0, T_SWAP + 1.3)
            amp += 0.5 * win(t, T_SWAP + 1.0, T_SWAP + 1.6, 0.15)
        hands = "sill"
    elif t < CUT_C:                                           # B: the door, the peephole, the run
        pos = Vector((2.3, 3.6, EYE))
        yaw, pitch = look(pos, DOOR + Vector((0, 0, 1.3)))
        if t < at("lena1") - 0.2:
            pass
        elif t < at("n3"):
            y_, p_ = look(pos, P["lena"].p["root"].location + Vector((0, 0, 0.6)))
            k = win(t, at("lena1"), at("lena1", 1), 0.4)
            yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
        walk = seg(t, at("n3"), at("n3") + 0.6)
        pos = pos.lerp(Vector((0.3, 2.5, 1.55)), walk)
        if PEEP[0] <= t <= PEEP[1]:                           # through the peephole: just outside the door, fisheye
            pos = Vector((-0.12, 2.5, 1.55))
            yaw, pitch = 90, -4
            lens = 8.5
            hands = "none"
        if t > PEEP[1]:
            back = seg(t, PEEP[1], at("mom2"))
            pos = Vector((0.45, 2.5, 1.5)).lerp(Vector((1.2, 2.3, EYE)), back)
            y_, p_ = look(pos, P["mom"].p["root"].location + Vector((0, 0, 1.45)))
            yaw, pitch = y_, p_
            run = seg(t, T_RUN, CUT_C - 0.2)
            if run > 0:
                pos = path(t, [(T_RUN, (1.2, 2.3, EYE)), (T_RUN + 0.8, (5.3, 1.25, EYE)), (CUT_C, (6.9, 1.4, EYE))])
                yaw, pitch = look(pos, Vector((9.0, 2.5, 1.0)))
                amp += 0.4
                pos = pos + Vector((0, 0, 0.04 * math.sin(t * 2 * math.pi * 2.4)))
        amp += 0.35 * win(t, at("rahim1"), at("rahim1", 1), 0.2)
        hands = hands if hands == "none" else ("door" if PEEP[0] - 0.6 < t < PEEP[0] else "low")
    else:                                                     # C..E
        hide = Vector((7.25, 2.95, 0.95))
        if t < T_REV:
            pos = path(t, [(CUT_C, (6.9, 1.4, EYE)), (CUT_C + 0.7, (7.2, 2.6, 1.2)), (CUT_C + 1.3, tuple(hide))])
            yaw, pitch = look(pos, BED_DOOR + Vector((0, 0, 1.2)))
            k = win(t, at("n4") + 1.6, at("n4", 1), 0.5)       # look at Lena next to me
            y_, p_ = look(pos, P["lena"].p["root"].location + Vector((0, 0, 0.55)))
            yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
            for a_, b_ in ((T_CRACK, at("mom3", 1) + 0.3), (at("mom4") - 0.3, at("mom4", 1) + 0.4)):
                k = win(t, a_, b_, 0.45)                       # turn to the wardrobe crack
                y_, p_ = look(pos, WARD + Vector((-0.2, 0.25, 1.5)))
                yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
            lens = 13 + 6 * win(t, at("fake1"), at("fake1", 1), 0.6) + 8 * win(t, at("fake2"), T_REV, 0.4)
            amp += 0.12
        else:                                                 # the face splits: run, window, balcony, jump
            pts = [(T_REV + 0.2, tuple(hide)), (T_REV + 0.5, (7.6, 3.6, EYE)), (T_WIN, (8.5, 4.6, EYE)),
                   (T_BALC, (8.6, 5.8, EYE)), (T_JUMP, (9.6, 5.9, EYE)), (T_LAND, (11.5, 5.95, EYE)),
                   (T_E, (11.55, 6.0, EYE))]
            pos = path(t, pts)
            if T_JUMP < t < T_LAND:
                pos = pos + Vector((0, 0, 0.55 * math.sin(math.pi * seg(t, T_JUMP, T_LAND))))
            if t < T_REV + 0.25:
                yaw, pitch = look(pos, P["fake"].p["root"].location + Vector((0, 0, 1.5)))
                lens = 21
            elif t < T_LAND:
                yaw, pitch = look(pos, Vector((10.5, 7.5, 1.0)) if t > T_WIN else Vector((8.5, 5.5, 1.3)))
            else:
                yaw, pitch = look(pos, B_WIN + Vector((0, 0.2, 1.4)))     # look back: it reaches out of our window
            amp += 0.9 * seg(t, T_REV, T_REV + 0.2) * (1 - seg(t, T_LAND + 0.3, T_LAND + 1.2))
            if t > T_E - 0.6:
                k = seg(t, T_E - 0.6, T_E + 0.4)
                y_, p_ = look(pos, Vector((13.15, 5.95, 1.0)))
                yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
            if t > at("lena3") - 0.1:                         # the voice behind me: slow turn to the dark door
                k = seg(t, at("lena3") - 0.1, at("lena3") + 1.6)
                y_, p_ = look(pos, NB_DOOR + Vector((0, 0.25, 0.7)))
                yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
                lens = 13 + 9 * seg(t, at("lena3") + 1.6, END)
            hands = "run" if t < T_LAND else "low"
    cam.data.lens = lens
    cam.data.keyframe_insert("lens", frame=f)
    cam.location = pos
    cam.rotation_euler = (D(90 + pitch + shk[0] * amp * 3), D(shk[1] * amp * 2), D(yaw + shk[2] * amp * 3))
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    if hands == "sill":
        R_, L_ = (0.3, -0.45, -0.5), (-0.3, -0.45, -0.5)
    elif hands == "door":
        R_, L_ = (0.12, -0.2, -0.6), (-0.3, -0.5, -0.45)
    elif hands == "run":
        s_ = math.sin(t * 2 * math.pi * 2.4)
        R_, L_ = (0.3, -0.35 + 0.1 * s_, -0.45), (-0.3, -0.35 - 0.1 * s_, -0.45)
    elif hands == "none":
        R_, L_ = (0.3, -0.5, 0.6), (-0.3, -0.5, 0.6)
    else:
        R_, L_ = (0.28, -0.5, -0.45), (-0.3, -0.5, -0.45)
    arms.set(f, "R", R_)
    arms.set(f, "L", L_)


if __name__ == "__main__":
    sc = build()
    if arg("--save"):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "scene.blend"))
    if arg("--still"):
        os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
        for fr_ in str(arg("--still")).split(","):
            sc.frame_set(int(fr_))
            sc.render.filepath = os.path.join(HERE, "test", f"s_{int(fr_):04d}.png")
            bpy.ops.render.render(write_still=True)
    print("SCENE_OK", N)
