"""
«واگن آخر ۸ — سه ضربه» — straight on from episode 7.  Lena and I are in the middle of the bare rails over the
broken span, roped together.  The shadow on the far deck limps towards us with a lantern — then taps the rail with
her stick three times: Grandma.  The train horn behind us (Rahim's warning): dark figures step onto the rails at the
near end.  A sleeper breaks under Lena; she drops and hangs on the rope; I pull, Grandma pulls.  The rails behind us
tear loose and fall into the river; the figures are left on the other side.  On the far bank, by the fallen
helicopter, Mom sits with her leg under the skid: "I said I'd be waiting".  The hug.  Then the horn stops — and
across the river the train's lights go out one by one.  "Uncle Rahim...?"  Black.

    ../cast/vendor/venv/bin/python part8.py --save
    ../cast/vendor/venv/bin/python part8.py --still 49,361
"""

import math
import os
import random
import sys

import bpy
from mathutils import Euler, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: F401,F403,E402
from captions import END, KEY_OF  # noqa: E402
from lib5 import build_fog, build_helicopter  # noqa: E402

random.seed(88)
T = KEY_OF
FPS = 24
GROUND = -1.3
EYE = 1.42
BR0 = 24.5
GAP0, GAP1 = BR0 + 5, BR0 + 35
BR1 = BR0 + 62
RIVER_Z = GROUND - 5
SKID = 1.6 * 2.4
HELI_PAD = Vector((-24.0, BR1 + 8, GROUND + SKID))
HANG = []                                   # the hanging rails + sleepers (the near half falls into the river)


def at(key, k=0):
    return T[key][k]


def yaw_to(d):
    return math.degrees(math.atan2(-d.x, d.y)) % 360


def pitch_to(d):
    return math.degrees(math.atan2(d.z, d.xy.length))


def lerp_yaw(a, b, u):
    d = (b - a + 180) % 360 - 180
    return a + d * u


def rail_z(y):
    if y <= GAP0 or y >= GAP1:
        return GROUND
    u = (y - GAP0) / (GAP1 - GAP0)
    return GROUND - 0.7 * math.sin(math.pi * u)


# ---------------------------------------------------------------- story beats (seconds)
KNOCK0 = at("lena2") - 3.4                  # three taps of her stick on the rail (+0.4, +1.4, +2.4)
KNOCKS = [KNOCK0 + d for d in (0.4, 1.4, 2.4)]
WALK_A0, WALK_A1 = at("gran1", 1) + 0.2, at("lena3") - 2.2      # we go on along the rails
HORN0 = at("lena3") - 2.2                   # the horn starts (and goes on, again and again)
HORN1 = at("gran5") - 2.6                   # ...and stops
FIG0 = at("n3") - 0.4                       # the figures step onto the rails at the near end
BREAK_T = at("lena4") - 2.2                 # the sleeper under Lena breaks; she drops
PULL0, PULL1 = at("gran3") + 0.2, at("n4") - 0.6
FALL_T = at("n4") - 0.4                     # the rails behind us tear loose and fall
WALK_B0, WALK_B1 = at("n4", 1) - 1.2, at("gran4") - 2.2        # on to the far deck
CUT_FAR = at("gran4") - 2.0                 # cut: the far bank, by the fallen helicopter
RUN0 = at("lena5") - 0.4                    # Lena runs to Mom
HUG0, HUG1 = at("n5") - 0.8, HORN1 + 0.4
LIGHTS = [HORN1 + 0.9 + 0.7 * k for k in range(4)]             # the train's lights go out one by one
BLACK_T = at("n6", 1) + 0.4
MOM_AT = HELI_PAD + Vector((7.0, -8.0, -SKID))


# ================================================================ sets


def build_outside():
    parts = []
    rr = random.Random(4)
    ground_m = toon("Ash ground", (0.44, 0.45, 0.41), 0.1)
    cliff = toon("Cliff", (0.36, 0.34, 0.32), 0.08)
    parts.append(box((0, (BR0 - 2 - 150) / 2, GROUND - 0.05), (500, BR0 - 2 + 150, 0.1), ground_m, "Ground"))
    parts.append(box((0, BR0 - 2, (GROUND + RIVER_Z) / 2), (500, 0.6, GROUND - RIVER_Z), cliff, "Near bank"))
    parts.append(box((0, BR1 + 2 + 250, GROUND - 0.05), (500, 500, 0.1), ground_m, "Far ground"))
    parts.append(box((0, BR1 + 2, (GROUND + RIVER_Z) / 2), (500, 0.6, GROUND - RIVER_Z), cliff, "Far bank"))
    parts.append(box((0, (BR0 + BR1) / 2, RIVER_Z), (500, BR1 - BR0 + 4, 0.2), toon("River", (0.16, 0.3, 0.44), 0.3), "River"))
    for p in rails(0, -150, GAP0, GROUND, "Track"):
        parts.append(p)
    for p in rails(0, GAP1, BR1 + 200, GROUND, "Far track"):
        parts.append(p)
    # dead trees and poles on the fields
    bark = toon("Dead tree", (0.22, 0.19, 0.17), 0.05)
    for k in range(40):
        y = rr.uniform(-120, BR0 - 10)
        x = rr.choice((-1, 1)) * rr.uniform(9, 70)
        h = rr.uniform(3, 7)
        parts.append(rod((x, y, GROUND), (x, y, GROUND + h), 0.12, bark, "Tree"))
        for b in range(3):
            a = rr.uniform(0, 6.28)
            z0 = GROUND + h * rr.uniform(0.5, 0.9)
            parts.append(rod((x, y, z0), (x + math.cos(a) * 1.4, y + math.sin(a) * 1.4, z0 + 1.2), 0.05, bark, "Branch"))
    for k in range(18):
        y = rr.uniform(BR1 + 30, BR1 + 120)
        x = rr.choice((-1, 1)) * rr.uniform(14, 70)
        h = rr.uniform(3, 7)
        parts.append(rod((x, y, GROUND), (x, y, GROUND + h), 0.12, bark, "Far tree"))
    # the bridge: deck, piers, truss girders; the middle span is gone
    iron = toon("Bridge iron", (0.42, 0.18, 0.1), 0.15)
    rust = toon("Bridge rust", (0.55, 0.26, 0.12), 0.15)
    deck_m = toon("Bridge deck", (0.4, 0.38, 0.36), 0.08)
    for a, b in ((BR0 - 2, GAP0), (GAP1, BR1 + 2)):
        parts.append(box((0, (a + b) / 2, GROUND - 0.7), (6.0, b - a, 1.2), deck_m, "Deck"))
        for sx in (-3.2, 3.2):
            parts.append(box((sx, (a + b) / 2, GROUND + 9.0), (0.7, b - a, 0.8), iron, "Top chord"))
            parts.append(box((sx, (a + b) / 2, GROUND + 0.2), (0.7, b - a, 0.8), iron, "Bottom chord"))
            y = a
            while y <= b - 0.1:
                parts.append(rod((sx, y, GROUND), (sx, y, GROUND + 9.0), 0.3, iron, "Vertical"))
                if y + 7 <= b:
                    parts.append(rod((sx, y, GROUND), (sx, y + 7, GROUND + 9.0), 0.22, rust, "Diagonal"))
                y += 7
    pier = toon("Pier", (0.5, 0.48, 0.45), 0.1)
    for py in (BR0 + 3, GAP1 + 8, GAP1 + 30, GAP1 + 52):
        parts.append(box((0, py, (GROUND - 1.3 + RIVER_Z) / 2), (4.0, 3.0, GROUND - 1.3 - RIVER_Z), pier, "Pier"))
    slab = box((0, GAP0 + 5, GROUND - 4.5), (5.4, 11, 0.9), deck_m, "Fallen slab")
    slab.rotation_euler = (D(-42), D(6), 0)
    parts.append(slab)
    slab2 = box((0.5, GAP1 - 4, GROUND - 3.2), (5.4, 8, 0.9), deck_m, "Fallen slab 2")
    slab2.rotation_euler = (D(36), D(-8), 0)
    parts.append(slab2)
    for sx in (-3.2, 3.2):
        parts.append(rod((sx, GAP0, GROUND + 9.0), (sx * 1.15, GAP0 + 8, GROUND + 3.0), 0.3, rust, "Bent girder"))
        parts.append(rod((sx, GAP1, GROUND + 9.0), (sx * 0.9, GAP1 - 7, GROUND + 4.0), 0.3, rust, "Bent girder"))
    # the two rails still hanging over the gap, a few sleepers left on them
    steel = toon("Rail steel", (0.55, 0.55, 0.6), 0.25)
    wood = toon("Sleeper", (0.42, 0.3, 0.2), 0.08)
    n = 40
    for sx in (-0.72, 0.72):
        for k in range(n):
            y0 = GAP0 + (GAP1 - GAP0) * k / n
            y1 = GAP0 + (GAP1 - GAP0) * (k + 1) / n
            r_ = rod((sx, y0, rail_z(y0) + 0.08), (sx, y1, rail_z(y1) + 0.08), 0.045, steel, "Hanging rail")
            parts.append(r_)
            HANG.append(r_)
    sleepers = []
    y = GAP0 + 0.4
    while y < GAP1 - 0.3:
        if rr.random() < 0.55 or abs(y - 34.6) < 0.31:
            s = box((0, y, rail_z(y) + 0.02), (2.0, 0.24, 0.12), wood, "Sleeper")
            s.rotation_euler = (0, D(rr.uniform(-6, 6)), D(rr.uniform(-4, 4)))
            sleepers.append(s)
            HANG.append(s)
        y += 0.6
    # the camp on the far bank: tents and warm lamps in the fog
    tent_m = [toon("Tent a", (0.95, 0.55, 0.15), 0.3), toon("Tent b", (0.92, 0.9, 0.85), 0.3)]
    lamp = glow_mat("Camp lamp", (1.0, 0.75, 0.35), 25.0)
    for k in range(12):
        x = -45 + k * 5.5 + rr.uniform(-1, 1)
        yy = BR1 + 35 + rr.uniform(0, 30)
        bpy.ops.mesh.primitive_cone_add(radius1=2.0, depth=2.6, location=(x, yy, GROUND + 1.3), vertices=6)
        parts.append(finish(bpy.context.object, tent_m[k % 2], "Tent"))
        if k % 3 == 0:
            parts.append(ball((x + 1.5, yy - 2, GROUND + 2.6), 0.8, lamp, "Camp light", seg=10))
    foam_m = toon("Foam", (0.85, 0.9, 0.92), 0.4)
    foam = []
    for k in range(34):
        fo = box((rr.uniform(-120, 120), rr.uniform(BR0 + 2, BR1 - 2), RIVER_Z + 0.12), (rr.uniform(4, 12), 0.25, 0.05),
                 foam_m, "Foam")
        foam.append((fo, fo.location.x))
    return foam, sleepers


def build_train():
    """our car and the locomotive, standing before the bridge"""
    wagon_exterior("Our car", 0, -13.0, 13.0, GROUND, -1, [8.0], burnt=0.2)
    wagon_exterior("Loco", 0, 13.3, 23.0, GROUND, 1, [], burnt=0.3)
    red = toon("Train red", (0.78, 0.1, 0.08), 0.3)
    box((0, 23.1, GROUND + 2.2), (3.1, 0.12, 1.6), red, "Loco nose")
    head = glow_mat("Headlight", (1.0, 0.95, 0.8), 6.0)
    for sx in (-0.9, 0.9):
        ball((sx, 23.2, GROUND + 1.9), 0.18, head, "Headlight", seg=12)
    bpy.ops.object.light_add(type="SPOT", location=(0, 23.4, GROUND + 1.9), rotation=(D(-84), 0, 0))
    hl = no_cam(bpy.context.object)
    hl.data.energy = 900
    hl.data.spot_size = D(40)
    hl.data.color = (1.0, 0.95, 0.85)




def build_rope():
    m = toon("Rope", (0.85, 0.8, 0.6), 0.2)
    return [rod((0, 0, 0), (0, 0, 1), 0.018, m, f"Rope {k}") for k in range(3)]


def blacken(person):
    ink = toon("Shadow figure", (0.05, 0.05, 0.06), 0.0)
    for o in bpy.data.objects:
        if o.name.startswith(person.name + " ") and o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(ink)




def blacken(person):
    ink = toon("Shadow figure", (0.05, 0.05, 0.06), 0.0)
    for o in bpy.data.objects:
        if o.name.startswith(person.name + " ") and o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(ink)




def my_y(t):
    if t >= CUT_FAR:
        return BR1 + 3.0
    y = 44.0 + (49.6 - 44.0) * seg(t, WALK_A0, WALK_A1)
    y += (GAP1 + 3.5 - 49.6) * seg(t, WALK_B0, WALK_B1)
    return y


def cam_pos(t):
    if t >= CUT_FAR:
        p = MOM_AT + Vector((1.2, -2.6, 0))
        p = p.lerp(MOM_AT + Vector((0.55, -1.25, 0)), seg(t, HUG0 - 1.2, HUG0 + 0.6))
        z = GROUND + lerp(EYE, 0.95, seg(t, at("mom1") - 1.0, at("mom1") + 0.4))       # down on my knees by her
        z = lerp(z, GROUND + EYE, seg(t, HORN1 + 0.3, HORN1 + 1.4))                      # up again: the train
        return Vector((p.x, p.y, z))
    y = my_y(t)
    return Vector((0.35 if t < WALK_A0 else 0.4, y, rail_z(y) + EYE))


def lena_pos(t):
    if t >= CUT_FAR:
        a = MOM_AT + Vector((-1.0, -3.4, 0))
        b = MOM_AT + Vector((-0.45, -0.5, 0))
        return a.lerp(b, seg(t, RUN0, RUN0 + 2.0))
    y = my_y(t - 1.0) - 1.4
    if BREAK_T <= t < PULL1 + 0.6:
        y = my_y(BREAK_T - 1.0) - 1.4
    p = Vector((-0.72, y, rail_z(y)))
    if BREAK_T <= t:                                              # she drops, hangs on the rope, is pulled up
        drop = seg(t, BREAK_T, BREAK_T + 0.35) * (1 - seg(t, PULL0, PULL1))
        p.z -= 1.15 * drop
        p.x += 0.35 * drop
    return p


def gran_pos(t):
    if t >= CUT_FAR:
        return MOM_AT + Vector((2.0, -2.2, 0))
    y = lerp(GAP1 + 3.0, 53.5, seg(t, at("n1") - 0.6, KNOCK0 - 0.2))          # out onto the rails towards us
    y = lerp(y, GAP1 + 0.6, seg(t, at("gran2", 1), at("gran3") - 0.4))        # back to the solid deck to pull
    return Vector((-0.3, y, rail_z(y)))


def figure_pos(k, t):
    """dark figures out of the dark on the near deck, onto the rails, then stuck at the torn end"""
    x = (-0.7, 0.7, -0.2, 0.9, -1.1)[k]
    y0 = GAP0 - 1.0 - 1.6 * k
    stop = GAP0 + 3.0 - 1.1 * k if t >= FALL_T else 99
    y = y0 + 1.6 * max(0.0, t - HORN0 - 0.4 * k)
    y = min(y, stop, GAP0 + 9.0 - 1.2 * k)
    if t >= FALL_T + 0.3:                                         # the rails went: back to the deck edge
        y = min(y, GAP0 - 0.6 - 0.9 * k)
    return Vector((x, y, rail_z(y)))


def cam_beats(lena_head, gran_head, mom_head):
    def look(p, t):
        d = p - cam_pos(t)
        return yaw_to(d), max(-70, min(35, pitch_to(d)))

    gran = lambda t: look(gran_head(t), t)                                 # noqa: E731
    lena = lambda t: look(lena_head(t), t)                                 # noqa: E731
    back = lambda t: (180.0 + 4 * math.sin(t * 0.5), -6.0)                 # noqa: E731
    figs = lambda t: look(Vector((0, GAP0 + 1.0, GROUND + 1.0)), t)        # noqa: E731
    ahead = lambda t: (2.0 + 1.5 * math.sin(t * 0.5), -10.0)               # noqa: E731
    down_l = lambda t: look(lena_head(t) + Vector((0, 0, -0.2)), t)        # noqa: E731
    falling = lambda t: look(Vector((0, GAP0 + 6.0, RIVER_Z + 3.0)), t)    # noqa: E731
    mom = lambda t: look(mom_head(t), t)                                   # noqa: E731
    heli = lambda t: look(HELI_PAD + Vector((0, 0, -SKID + 1.2)), t)       # noqa: E731
    train = lambda t: look(Vector((-1.6, 3.0, GROUND + 2.6)), t)             # noqa: E731
    return [
        (0.0, 0.0, gran),
        (at("lena1") - 0.15, 0.4, lena),
        (at("n2") - 0.1, 0.9, back),
        (KNOCK0 - 0.4, 0.7, gran),
        (at("lena2") + 0.1, 0.4, lena),
        (at("gran1") - 0.2, 0.5, gran),
        (WALK_A0 + 0.3, 0.7, ahead),
        (HORN0 + 0.2, 0.8, lena),
        (at("n3") - 0.2, 0.9, figs),
        (at("gran2") - 0.1, 0.7, gran),
        (BREAK_T + 0.05, 0.25, down_l),
        (at("gran3") - 0.1, 0.5, gran),
        (PULL0 + 0.4, 0.5, down_l),
        (FALL_T - 0.1, 0.5, falling),
        (at("n4", 1) - 0.6, 0.8, figs),
        (WALK_B0 + 0.6, 0.7, ahead),
        (CUT_FAR, 0.0, heli),
        (at("gran4") + 0.3, 0.5, gran),
        (RUN0, 0.6, lena),
        (at("mom1") - 0.8, 0.8, mom),
        (at("lena6") - 0.1, 0.5, lambda t: look(MOM_AT + Vector((-0.6, 0.6, 0.2)), t)),
        (at("mom2") - 0.1, 0.5, mom),
        (HORN1 + 0.2, 1.2, train),
        (at("gran5") + 0.1, 0.5, gran),
        (at("lena7") - 0.1, 0.5, lena),
        (at("n6") - 0.3, 0.9, train),
    ]


def cam_at(t, beats):
    cur = 0
    for i, b in enumerate(beats):
        if b[0] <= t:
            cur = i
    y1, p1 = beats[cur][2](t)
    if cur == 0 or beats[cur][1] <= 0:
        return y1, p1
    y0, p0 = beats[cur - 1][2](t)
    u = seg(t, beats[cur][0], beats[cur][0] + beats[cur][1])
    return lerp_yaw(y0, y1, u), lerp(p0, p1, u)


def build_lantern():
    root = empty("Lantern root")
    metal = toon("Lantern metal", (0.18, 0.16, 0.14), 0.1)
    for o in (box((0, 0, 0), (0.14, 0.14, 0.03), metal, "Lantern base"),
              box((0, 0, 0.22), (0.15, 0.15, 0.03), metal, "Lantern top"),
              ball((0, 0, 0.11), 0.07, glow_mat("Lantern flame", (1.0, 0.7, 0.3), 30.0), "Lantern glow",
                   scale=(1, 1, 1.4)),
              rod((0, 0, 0.23), (0, 0, 0.34), 0.008, metal, "Lantern handle")):
        parent_keep(o, root)
    bpy.ops.object.light_add(type="POINT", location=(0, 0, 0.12))
    lt = no_cam(bpy.context.object)
    lt.data.energy = 60
    lt.data.color = (1.0, 0.65, 0.3)
    lt.data.shadow_soft_size = 0.1
    parent_keep(lt, root)
    root.rotation_mode = "XYZ"
    return root


def build_train_lights():
    """warm lamps in the windows of our car + the loco headlight: they go out one by one at the end"""
    warm = glow_mat("Window lamp", (1.0, 0.8, 0.45), 6.0)
    lamps = []
    for k, y in enumerate((-9.0, -3.0, 3.0)):
        b = box((-1.6, y, GROUND + 2.65), (0.06, 4.0, 0.7), warm, "Lit window")
        lamps.append([b])
    head = glow_mat("Headlight", (1.0, 0.95, 0.8), 6.0)
    hl = [ball((sx, 23.2, GROUND + 1.9), 0.2, head, "Headlight", seg=12) for sx in (-0.9, 0.9)]
    bpy.ops.object.light_add(type="SPOT", location=(0, 23.4, GROUND + 1.9), rotation=(D(-84), 0, 0))
    spot = no_cam(bpy.context.object)
    spot.data.energy = 900
    spot.data.spot_size = D(40)
    lamps.append(hl)
    return lamps, spot


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    n_frames = int(END * FPS)
    scene.frame_start, scene.frame_end = 1, n_frames
    scene.frame_step = 2

    foam, sleepers = build_outside()
    wagon_exterior("Our car", 0, -13.0, 13.0, GROUND, -1, [8.0], burnt=0.2)
    wagon_exterior("Loco", 0, 13.3, 23.0, GROUND, 1, [], burnt=0.3)
    box((0, 23.1, GROUND + 2.2), (3.1, 0.12, 1.6), toon("Train red", (0.78, 0.1, 0.08), 0.3), "Loco nose")
    lamps, head_spot = build_train_lights()
    heli, rotor = build_helicopter()
    heli.scale = (2.4, 2.4, 2.4)
    heli.location = HELI_PAD + Vector((0, 0, -0.9))
    heli.rotation_euler = (D(-6), D(14), D(-120))            # landed hard, leaning on one skid
    rotor.rotation_euler = (0, 0, D(23))
    for o in heli.children:
        if o.type == "LIGHT" or o.name.startswith("Searchlight"):
            o.hide_render = True
    beacon = ball((0, -6.4, 2.0), 0.22, glow_mat("Beacon", (1.0, 0.1, 0.05), 40.0), "Heli beacon")
    parent_keep(beacon, heli)
    bent = box((0, 0, 0), (0.28, 1.5, 0.06), toon("Heli dark", (0.08, 0.08, 0.09), 0.05), "Broken blade")
    dleg = (Vector((1.2, -2.6, 0))).normalized()                # her legs point at where I stand
    bent.location = MOM_AT + dleg * 0.5 + Vector((0, 0, 0.12))   # a broken blade lies across her legs
    bent.rotation_euler = (D(4), 0, D(yaw_to(dleg) + 90))
    reeds = toon("Reeds", (0.55, 0.5, 0.3), 0.15)
    rr = random.Random(8)
    for k in range(160):
        x = HELI_PAD.x + rr.uniform(-14, 14)
        y = HELI_PAD.y + rr.uniform(-9, 10)
        if (Vector((x, y, 0)) - Vector((MOM_AT.x, MOM_AT.y, 0))).length < 3.2:
            continue
        h = rr.uniform(0.7, 1.6)
        rod((x, y, GROUND), (x + rr.uniform(-0.15, 0.15), y + rr.uniform(-0.15, 0.15), GROUND + h), 0.025, reeds, "Reed")
    fog_col = build_fog()
    for v in list(fog_col.objects):
        if abs(v.location.x) < 9:
            bpy.data.objects.remove(v, do_unlink=True)
        elif v.location.x < 0:                          # keep the far bank (Mom, the helicopter) out of the veils
            v.location.y = -25.0
            v.scale = (9, 130, 1)
    lena, gran, mom = make_lena(), make_grandma(), make_mom()
    figs = []
    for k in range(5):
        fg = make_extra(k + 2, 1.05 + 0.05 * (k % 2))
        blacken(fg)
        figs.append(fg)
    lantern = build_lantern()
    stick_m = toon("Walking stick", (0.35, 0.22, 0.12), 0.1)
    stick = rod((0, 0, 0), (0, 0, 1.0), 0.02, stick_m, "Stick")
    stick.rotation_mode = "QUATERNION"
    ropes = build_rope()
    cam = make_camera(scene)
    cam.data.lens = 16
    arms = POVArms(cam)

    def lena_head(t):
        return lena_pos(t) + Vector((0, 0, 1.05))

    def gran_head(t):
        return gran_pos(t) + Vector((0, 0, 1.55))

    def mom_head(t):
        return MOM_AT + Vector((0, 0, 1.05))

    beats = cam_beats(lena_head, gran_head, mom_head)
    rs = random.Random(5)
    shake = [(rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1)) for _ in range(n_frames + 3)]
    breaker = min(sleepers, key=lambda s: abs(s.location.y - (my_y(BREAK_T - 1.0) - 1.4)) + (0 if s.location.y < 49 else 1))
    b_rest = breaker.location.copy()
    near = [o for o in HANG if o.location.y < 41.0 and o is not breaker]
    rest = {o.name: (o.location.copy(), o.rotation_euler.copy()) for o in near}
    rd = random.Random(9)
    spin = {o.name: (rd.uniform(-1, 1), rd.uniform(-1, 1), rd.uniform(0.6, 1.3)) for o in near}

    for tt, ln in ((0.0, 16), (HORN1 + 0.2, 16), (HORN1 + 1.4, 34), (at("gran5") - 0.1, 34), (at("gran5") + 0.5, 16),
                   (at("n6") - 0.1, 16), (at("n6") + 1.2, 40)):
        cam.data.lens = ln
        cam.data.keyframe_insert("lens", frame=int(tt * FPS) + 1)
    for f in range(1, n_frames + 1):
        t = (f - 1) / FPS
        for fo, x0 in foam:
            fo.location.x = x0 + ((t * 3.0) % 20) - 10
            fo.keyframe_insert("location", frame=f)
        show([beacon], f, int(t * 1.6) % 2 == 0)

        # ---------------- the sleeper under Lena
        if t < BREAK_T:
            breaker.location = b_rest
            breaker.rotation_euler = (0, 0, 0)
        else:
            dt = t - BREAK_T
            breaker.location = b_rest + Vector((-0.2 * dt, 0.3 * dt, -4.9 * dt * dt))
            breaker.location.z = max(breaker.location.z, RIVER_Z + 0.1)
            breaker.rotation_euler = (D(80 * dt), D(120 * dt), 0)
        breaker.keyframe_insert("location", frame=f)
        breaker.keyframe_insert("rotation_euler", frame=f)
        # ---------------- the near half of the rails tears loose and falls
        if f % 2 == 1:
            for o in near:
                l0, r0 = rest[o.name]
                if t < FALL_T:
                    o.location, o.rotation_euler = l0, r0
                else:
                    dt = t - FALL_T - 0.25 * (41.0 - l0.y) / 11.0
                    dt = max(0.0, dt)
                    a, b, k = spin[o.name]
                    o.location = l0 + Vector((0.3 * a * dt, 0, -4.9 * k * dt * dt))
                    o.location.z = max(o.location.z, RIVER_Z - 1.0)
                    o.rotation_euler = (r0.x + D(40 * a * dt), r0.y + D(40 * b * dt), r0.z)
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_euler", frame=f)

        # ---------------- train lights (the horn stops; then the lights go out one by one)
        for k, grp in enumerate(lamps):
            show(grp, f, t < LIGHTS[k])
        head_spot.data.energy = 900 if t < LIGHTS[-1] else 0.0
        head_spot.data.keyframe_insert("energy", frame=f)

        # ---------------- camera
        yaw, pitch = cam_at(t, beats)
        pos = cam_pos(t)
        walking = (WALK_A0 + 0.3 <= t < WALK_A1) or (WALK_B0 + 0.3 <= t < WALK_B1)
        amp = 0.15 + (0.6 if walking else 0.0)
        if BREAK_T <= t < BREAK_T + 0.7:
            amp += 2.4 * (1 - (t - BREAK_T) / 0.7)
        if FALL_T <= t < FALL_T + 1.4:
            amp += 1.6 * (1 - (t - FALL_T) / 1.4)
        if PULL0 <= t < PULL1:
            amp += 0.6
        sx_, sy_, sz_ = shake[f]
        bob = 0.03 * math.sin(2 * math.pi * t * 1.6) if walking else 0.0
        cam.location = pos + Vector((0, 0, bob))
        cam.rotation_euler = (D(90 + pitch + sx_ * amp), D(sy_ * amp * 0.6), D(yaw + sz_ * amp))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)

        # ---------------- my hands
        L, R = (-0.3, -0.42, -0.46), (0.28, -0.42, -0.46)
        if t < CUT_FAR:                                          # arms out for balance on the rail
            wob = 0.05 * math.sin(t * 2.3)
            L, R = (-0.55, -0.25 + wob, -0.55), (0.55, -0.25 - wob, -0.55)
        if BREAK_T + 0.3 <= t < PULL1 + 0.3:                     # both hands down on the rope, pulling
            k = math.sin(t * 6.0) * seg(t, PULL0, PULL0 + 0.3)
            L = (-0.12, -0.55 + 0.06 * k, -0.62)
            R = (0.12, -0.55 + 0.06 * k, -0.62)
        if t >= HUG0 and t < HUG1:                               # round Mom and Lena
            L, R = (-0.35, -0.1, -0.65), (0.35, -0.05, -0.65)
        arms.set(f, "L", L)
        arms.set(f, "R", R)

        # ---------------- Lena
        lp = lena_pos(t)
        hang = BREAK_T <= t < PULL1 + 0.2
        fear = max(seg(t, HORN0, HORN0 + 0.4) * (1 - seg(t, CUT_FAR - 0.5, CUT_FAR)), 1.0 if hang else 0.0)
        joy = seg(t, KNOCKS[0], KNOCKS[0] + 0.4) * (1 - seg(t, HORN0, HORN0 + 0.4))
        cry = seg(t, RUN0, RUN0 + 0.3)
        hug = seg(t, HUG0, HUG0 + 0.6) * (1 - seg(t, HUG1, HUG1 + 0.6))
        far = t >= CUT_FAR
        running = far and RUN0 <= t < RUN0 + 2.0
        if far:
            face = yaw_to(MOM_AT - lp) if t < HORN1 + 0.6 else lerp_yaw(yaw_to(MOM_AT - lp), 180, seg(t, HORN1 + 0.6, HORN1 + 1.6))
        else:
            face = 0 if not (at("lena1") - 0.3 <= t < at("lena1", 1) + 0.3) else 170
        lena.pose(f, t, lp, facing=face, run=0.55 if running else (0.25 if walking and not hang else 0.0), run_rate=1.6,
                  lean=-4, look=(0, lerp(lerp(6, 10, joy), 25, 1.0 if hang else 0.0)),
                  hug=max(0.5 * fear * (0 if hang else 1), hug), crouch=0.5 * hug,
                  worry=lerp(lerp(1.3, 2.4, max(fear, cry)), 0.2, joy),
                  reach=(170, 10) if hang else ((120, 40) if (not far and not hang) else None),
                  reach2=(170, -10) if hang else ((120, -40) if (not far and not hang) else None))

        # ---------------- Grandma: lantern in her left hand, stick in her right; taps the rail
        gp = gran_pos(t)
        limping = (at("n1") - 0.6 <= t < KNOCK0 - 0.2) or (far and False)
        tap = max([math.exp(-((t - k_) / 0.12) ** 2) for k_ in KNOCKS] + [0.0])
        pulling = PULL0 - 0.6 <= t < PULL1
        g_face = 180 if not far else yaw_to(MOM_AT - gp)
        gran.pose(f, t, gp + Vector((0, 0, 0.03 * abs(math.sin(t * 4.0)) if limping else 0)), facing=g_face,
                  run=0.12 if limping else 0.0, run_rate=0.9, lean=6,
                  look=(0, -8 if not far else -20), worry=1.6,
                  reach=(lerp(40, 75, tap) if not pulling else 80, -8),
                  reach2=(60, 10) if not pulling else (80, 10), crouch=0.25 * (1 if pulling else 0))
        bpy.context.view_layer.update()
        hw = gran.hand_world("L")
        lantern.location = hw + Vector((0, 0, -0.32))
        lantern.keyframe_insert("location", frame=f)
        hr = gran.hand_world("R")
        tip = Vector((hr.x + 0.05, hr.y - 0.35, (rail_z(hr.y - 0.35) + 0.18) if not far else GROUND))
        place_rod(stick, tip, hr + Vector((0, 0, 0.05)))
        stick.scale = (1, 1, max(0.05, (hr - tip).length))
        stick.keyframe_insert("location", frame=f)
        stick.keyframe_insert("rotation_quaternion", frame=f)
        stick.keyframe_insert("scale", frame=f)

        # ---------------- Mom: sitting against the helicopter, her leg under the skid
        mom.pose(f, t, MOM_AT if far else Vector((0, -400, 0)), facing=yaw_to(cam_pos(max(t, CUT_FAR)) - MOM_AT) - 10,
                 sit=1.0, seat_h=0.25, lean=0, look=(0, -6), worry=2.0 * (1 - 0.6 * hug),
                 reach=(lerp(20, 95, hug), 15), reach2=(lerp(10, 95, hug), -15))

        # ---------------- the figures on the near deck
        for k, fg in enumerate(figs):
            fp = figure_pos(k, t)
            vis = HORN0 - 0.5 <= t < CUT_FAR
            moving = vis and t < FALL_T + 0.3
            fg.pose(f, t, fp if vis else Vector((0, -400, 0)), facing=0, run=0.25 if (moving and t > HORN0 + 0.4 * k) else 0.0, run_rate=0.8,
                    lean=10, look=(0, -5), worry=0, talk=False,
                    reach=(80, 10) if t >= FALL_T else None, reach2=(80, -10) if t >= FALL_T else None)

        # ---------------- the rope: Grandma's hands -> Lena's waist -> my waist
        my_waist = pos + Vector((0, 0, -0.62 - EYE + 1.42))
        lw = lp + Vector((0, 0, 0.55))
        anchor = gran.hand_world("R") if pulling else my_waist + Vector((0, 0.01, -0.3))
        tied = t < CUT_FAR
        for rope, (a, b) in zip(ropes, ((lw, my_waist), (my_waist, anchor), (anchor, anchor + Vector((0, 0.01, -0.2))))):
            place_rod(rope, a, b)
            rope.scale = (1, 1, max(0.001, (b - a).length)) if tied else (0.001, 0.001, 0.001)
            rope.keyframe_insert("location", frame=f)
            rope.keyframe_insert("rotation_quaternion", frame=f)
            rope.keyframe_insert("scale", frame=f)

    bpy.ops.object.light_add(type="SUN", rotation=(D(60), D(10), D(70)))
    sun = bpy.context.object
    sun.data.energy = 0.9
    sun.data.color = (0.78, 0.8, 0.9)
    setup_render(scene, sky=(0.5, 0.52, 0.58), sky_strength=0.9)
    bg = scene.world.node_tree.nodes["Background"]
    for tt, k in ((0.0, 0.9), (BLACK_T - 0.05, 0.9), (BLACK_T + 0.6, 0.0)):
        bg.inputs["Strength"].default_value = k
        bg.inputs["Strength"].keyframe_insert("default_value", frame=int(tt * FPS) + 1)
    for tt, ev in ((0.0, 0.0), (BLACK_T - 0.05, 0.0), (BLACK_T + 0.6, -10.0)):
        scene.view_settings.exposure = ev
        scene.view_settings.keyframe_insert("exposure", frame=int(tt * FPS) + 1)
    ls = scene.view_layers[0].freestyle_settings.linesets[0]
    ls.select_by_collection = True
    ls.collection = fog_col
    ls.collection_negation = "EXCLUSIVE"
    fade = ls.linestyle.alpha_modifiers.new("Fog fade", "DISTANCE_FROM_CAMERA")
    fade.range_min, fade.range_max = 6.0, 90.0
    fade.invert = True
    scene.frame_set(1)
    return scene


if __name__ == "__main__":
    run_cli(build(), "train_bridge8.blend")
