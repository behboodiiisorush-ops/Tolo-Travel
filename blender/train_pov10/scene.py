"""
«واگن آخر ۱۰ — رادیو» — straight on from episode 9.  Night on the far bank by the fallen helicopter: Mom (her leg
bandaged), Grandma, Lena with the lantern, Rahim (hurt) and me, sitting round the lantern.  The helicopter's radio comes
alive: «کمپ امنه... بیاید سمت دکل» — in Rahim's own voice, while Rahim sits right here.  Then «لنا... بیا پیشم»;
Lena gets up, Mom holds her back; behind the helicopter a shadow stands watching.  Grandma: «فانوس رو خاموش کن».
One place, one POV (I sit by the lantern).  Every beat follows times.py.  Rendered on twos.
    ../cast/vendor/venv/bin/python scene.py --still 25,500
    ../cast/vendor/venv/bin/python scene.py --save
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: F401,F403,E402
from captions import END, KEY_OF  # noqa: E402
from lib5 import build_fog, build_helicopter  # noqa: E402
from captions import TIMES  # noqa: E402,F401

random.seed(99)
FPS = 24
N = int(END * FPS)
GROUND = -1.3
EYE = 1.42
BR0 = 24.5
GAP0, GAP1 = BR0 + 5, BR0 + 35
BR1 = BR0 + 62
RIVER_Z = GROUND - 5
WATER = RIVER_Z + 0.1
NEAR_BANK, FAR_BANK = BR0 - 2, BR1 + 2          # 22.5 / 88.5
NEAR_RAMP = (8.0, NEAR_BANK, NEAR_BANK + 10.0)    # x, top y, bottom y (water)
FAR_RAMP = (-10.0, FAR_BANK, FAR_BANK - 10.0)
RAMP_W = 3.4
HELI = Vector((-22.0, 101.0, GROUND + 1.6 * 2.4))
MOM_A = Vector((-13.6, 93.4, GROUND))             # sitting, her leg bandaged
LENA_A = Vector((-15.0, 92.0, GROUND))
GRAN_A = Vector((-12.0, 92.2, GROUND))
CAM_A = Vector((-13.2, 90.3, GROUND + EYE))
CAB_DOOR = Vector((1.6, 18.9, GROUND))           # the loco's cab door (right side), hinge at its +y edge
RAHIM_IN = Vector((0.55, 18.9, GROUND + 1.3))    # sitting on the cab floor
P_FAR = Vector((-10.0, 77.6))                     # boat at the bottom of the far ramp
P_MID = Vector((-12.0, 55.0))
P_NEAR = Vector((8.0, 33.9))                      # boat with its bow on the near ramp


def at(key, k=0):
    return KEY_OF[key][k]


def yaw_to(d):
    return math.degrees(math.atan2(-d.x, d.y)) % 360


def pitch_to(d):
    return math.degrees(math.atan2(d.z, d.xy.length))


def lerp_yaw(a, b, u):
    return a + ((b - a + 180) % 360 - 180) * u


def win(t, a, b, ramp=0.4):
    return seg(t, a - ramp, a) * (1 - seg(t, b, b + ramp))


def lerpv(a, b, u):
    return a.lerp(b, u)


def ramp_z(ramp, y):
    x, y_top, y_bot = ramp
    u = (y - y_top) / (y_bot - y_top)
    return GROUND + (WATER - 0.05 - GROUND) * max(0.0, min(1.0, u))


def ground_z(p):
    x, y = p.x, p.y
    if abs(x - NEAR_RAMP[0]) < RAMP_W / 2 and NEAR_BANK <= y <= NEAR_RAMP[2]:
        return ramp_z(NEAR_RAMP, y)
    if abs(x - FAR_RAMP[0]) < RAMP_W / 2 and FAR_RAMP[2] <= y <= FAR_BANK:
        return ramp_z(FAR_RAMP, y)
    if y <= NEAR_BANK or y >= FAR_BANK:
        return GROUND
    return WATER


def on_ground(x, y):
    return Vector((x, y, ground_z(Vector((x, y, 0)))))


# ================================================================== sets
def ramp_box(ramp, m, name):
    x, y_top, y_bot = ramp
    a = Vector((x, y_top, GROUND))
    b = Vector((x, y_bot, WATER - 0.05))
    d = b - a
    o = box(((a + b) / 2) + Vector((0, 0, -0.2)), (RAMP_W, d.length + 0.6, 0.4), m, name)
    o.rotation_euler = (math.atan2(d.z, d.y) if d.y > 0 else math.atan2(-d.z, -d.y), 0, 0)
    # planks across it
    plank = toon("Ramp plank", (0.5, 0.38, 0.26), 0.1)
    k = 0.0
    while k <= 1.0:
        p = a.lerp(b, k)
        box(p + Vector((0, 0, 0.02)), (RAMP_W - 0.2, 0.12, 0.05), plank, "Plank").rotation_euler = o.rotation_euler
        k += 0.06
    for sx in (-1, 1):                    # mooring posts at the water
        rod(b + Vector((sx * (RAMP_W / 2 + 0.2), 0, -1.0)), b + Vector((sx * (RAMP_W / 2 + 0.2), 0, 1.2)), 0.1,
            toon("Post", (0.3, 0.22, 0.15), 0.08), "Post")


def build_outside():
    rr = random.Random(4)
    ground_m = toon("Ash ground", (0.44, 0.45, 0.41), 0.1)
    cliff = toon("Cliff", (0.36, 0.34, 0.32), 0.08)
    box((0, (NEAR_BANK - 150) / 2, GROUND - 0.05), (500, NEAR_BANK + 150, 0.1), ground_m, "Ground")
    box((0, NEAR_BANK, (GROUND + RIVER_Z) / 2), (500, 0.6, GROUND - RIVER_Z), cliff, "Near bank")
    box((0, FAR_BANK + 250, GROUND - 0.05), (500, 500, 0.1), ground_m, "Far ground")
    box((0, FAR_BANK, (GROUND + RIVER_Z) / 2), (500, 0.6, GROUND - RIVER_Z), cliff, "Far bank")
    box((0, (BR0 + BR1) / 2, RIVER_Z), (500, BR1 - BR0 + 4, 0.2), toon("River", (0.14, 0.27, 0.4), 0.3), "River")
    wood_m = toon("Ramp wood", (0.4, 0.3, 0.2), 0.08)
    ramp_box(NEAR_RAMP, wood_m, "Near ramp")
    ramp_box(FAR_RAMP, wood_m, "Far ramp")
    for p in rails(0, -150, GAP0, GROUND, "Track"):
        pass
    for p in rails(0, GAP1, BR1 + 200, GROUND, "Far track"):
        pass
    bark = toon("Dead tree", (0.22, 0.19, 0.17), 0.05)
    for k in range(40):
        y = rr.uniform(-120, NEAR_BANK - 8)
        x = rr.choice((-1, 1)) * rr.uniform(9, 70)
        if abs(x - NEAR_RAMP[0]) < 6 and y > 5:
            continue
        h = rr.uniform(3, 7)
        rod((x, y, GROUND), (x, y, GROUND + h), 0.12, bark, "Tree")
        for b in range(3):
            a = rr.uniform(0, 6.28)
            z0 = GROUND + h * rr.uniform(0.5, 0.9)
            rod((x, y, z0), (x + math.cos(a) * 1.4, y + math.sin(a) * 1.4, z0 + 1.2), 0.05, bark, "Branch")
    for k in range(18):
        y = rr.uniform(FAR_BANK + 30, FAR_BANK + 120)
        x = rr.choice((-1, 1)) * rr.uniform(14, 70)
        h = rr.uniform(3, 7)
        rod((x, y, GROUND), (x, y, GROUND + h), 0.12, bark, "Far tree")
    # the broken bridge (as episode 8 left it: only the far half of the rails still hangs)
    iron = toon("Bridge iron", (0.42, 0.18, 0.1), 0.15)
    rust = toon("Bridge rust", (0.55, 0.26, 0.12), 0.15)
    deck_m = toon("Bridge deck", (0.4, 0.38, 0.36), 0.08)
    for a, b in ((BR0 - 2, GAP0), (GAP1, BR1 + 2)):
        box((0, (a + b) / 2, GROUND - 0.7), (6.0, b - a, 1.2), deck_m, "Deck")
        for sx in (-3.2, 3.2):
            box((sx, (a + b) / 2, GROUND + 9.0), (0.7, b - a, 0.8), iron, "Top chord")
            box((sx, (a + b) / 2, GROUND + 0.2), (0.7, b - a, 0.8), iron, "Bottom chord")
            y = a
            while y <= b - 0.1:
                rod((sx, y, GROUND), (sx, y, GROUND + 9.0), 0.3, iron, "Vertical")
                if y + 7 <= b:
                    rod((sx, y, GROUND), (sx, y + 7, GROUND + 9.0), 0.22, rust, "Diagonal")
                y += 7
    pier = toon("Pier", (0.5, 0.48, 0.45), 0.1)
    for py in (BR0 + 3, GAP1 + 8, GAP1 + 30, GAP1 + 52):
        box((0, py, (GROUND - 1.3 + RIVER_Z) / 2), (4.0, 3.0, GROUND - 1.3 - RIVER_Z), pier, "Pier")
    slab = box((0, GAP0 + 5, GROUND - 4.5), (5.4, 11, 0.9), deck_m, "Fallen slab")
    slab.rotation_euler = (D(-42), D(6), 0)
    steel = toon("Rail steel", (0.55, 0.55, 0.6), 0.25)
    for sx in (-0.72, 0.72):                                   # the far half of the rails, hanging
        y0 = 42.0
        pts = [(y0 + (GAP1 - y0) * k / 12) for k in range(13)]
        for a_, b_ in zip(pts, pts[1:]):
            za = GROUND - 0.7 * math.sin(math.pi * (a_ - GAP0) / (GAP1 - GAP0)) - 2.5 * max(0, (46 - a_)) / 4
            zb = GROUND - 0.7 * math.sin(math.pi * (b_ - GAP0) / (GAP1 - GAP0)) - 2.5 * max(0, (46 - b_)) / 4
            rod((sx, a_, za), (sx, b_, zb), 0.045, steel, "Hanging rail")
    # the camp on the far bank: tents and warm lamps in the haze
    tent_m = [toon("Tent a", (0.95, 0.55, 0.15), 0.3), toon("Tent b", (0.92, 0.9, 0.85), 0.3)]
    lamp = glow_mat("Camp lamp", (1.0, 0.75, 0.35), 25.0)
    for k in range(12):
        x = -45 + k * 5.5 + rr.uniform(-1, 1)
        yy = FAR_BANK + 35 + rr.uniform(0, 30)
        bpy.ops.mesh.primitive_cone_add(radius1=2.0, depth=2.6, location=(x, yy, GROUND + 1.3), vertices=6)
        finish(bpy.context.object, tent_m[k % 2], "Tent")
        if k % 3 == 0:
            ball((x + 1.5, yy - 2, GROUND + 2.6), 0.8, lamp, "Camp light", seg=10)
    foam_m = toon("Foam", (0.85, 0.9, 0.92), 0.4)
    foam = []
    for k in range(40):
        fo = box((rr.uniform(-60, 60), rr.uniform(BR0 + 2, BR1 - 2), WATER + 0.02), (rr.uniform(3, 9), 0.2, 0.04),
                 foam_m, "Foam")
        foam.append((fo, fo.location.x))
    # reeds by Mom and along the far bank
    reeds = toon("Reeds", (0.55, 0.5, 0.3), 0.15)
    for k in range(170):
        x = rr.uniform(-30, 0)
        y = rr.uniform(FAR_BANK + 0.5, FAR_BANK + 14)
        if (Vector((x, y)) - MOM_A.xy).length < 3.0 or (Vector((x, y)) - CAM_A.xy).length < 2.0 \
                or abs(x - FAR_RAMP[0]) < 2.4 or (Vector((x, y)) - LENA_A.xy).length < 1.0:
            continue
        h = rr.uniform(0.7, 1.5)
        rod((x, y, GROUND), (x + rr.uniform(-0.15, 0.15), y + rr.uniform(-0.15, 0.15), GROUND + h), 0.025, reeds,
            "Reed")
    return foam


def build_train():
    """our car and the locomotive, dark; a torch blinks in the cab; the cab door on the right side"""
    wagon_exterior("Our car", 0, -13.0, 13.0, GROUND, -1, [8.0], burnt=0.2)
    wagon_exterior("Loco", 0, 13.3, 23.0, GROUND, 1, [], burnt=0.3)
    red = toon("Train red", (0.78, 0.1, 0.08), 0.3)
    box((0, 23.1, GROUND + 2.2), (3.1, 0.12, 1.6), red, "Loco nose")
    dark = toon("Dead lamp", (0.25, 0.25, 0.22), 0.05)
    for sx in (-0.9, 0.9):
        ball((sx, 23.2, GROUND + 1.9), 0.18, dark, "Headlight off", seg=12)
    torch_m = glow_mat("Torch in window", (1.0, 0.92, 0.7), 0.0)
    win = box((0, 23.17, GROUND + 3.15), (1.9, 0.04, 0.6), torch_m, "Loco windscreen glow")
    side = box((1.58, 17.9, GROUND + 2.9), (0.04, 0.8, 0.5), torch_m, "Cab side window glow")
    bpy.ops.object.light_add(type="POINT", location=(0.3, 19.5, GROUND + 2.9))
    torch_l = no_cam(bpy.context.object)
    torch_l.data.color = (1.0, 0.9, 0.7)
    torch_l.data.shadow_soft_size = 0.05
    # the cab door (hinge at its +y edge), a step under it
    hinge = empty("Cab door hinge", (CAB_DOOR.x + 0.02, CAB_DOOR.y + 0.45, GROUND + 1.3))
    door_m = toon("Cab door", (0.85, 0.84, 0.8), 0.25)
    d = box((CAB_DOOR.x + 0.03, CAB_DOOR.y, GROUND + 2.25), (0.07, 0.88, 1.85), door_m, "Cab door", bevel=0.02)
    box((CAB_DOOR.x + 0.07, CAB_DOOR.y - 0.3, GROUND + 2.1), (0.04, 0.05, 0.25), toon("Door grip", (0.2, 0.2, 0.2), 0.1),
        "Cab door grip")
    parent_keep(d, hinge)
    parent_keep(bpy.data.objects["Cab door grip"], hinge)
    hinge.rotation_mode = "XYZ"
    box((CAB_DOOR.x + 0.25, CAB_DOOR.y, GROUND + 0.65), (0.4, 0.8, 0.08), toon("Step", (0.2, 0.2, 0.22), 0.05), "Cab step")
    box((0.6, 18.9, GROUND + 1.28), (2.6, 3.0, 0.06), toon("Cab floor", (0.3, 0.3, 0.33), 0.05), "Cab floor")
    return torch_m, torch_l, hinge


def build_boat():
    root = empty("Boat")
    hull_m = toon("Boat hull", (0.45, 0.3, 0.18), 0.1)
    paint = toon("Boat paint", (0.2, 0.45, 0.5), 0.15)
    inner = toon("Boat inside", (0.32, 0.22, 0.14), 0.05)
    seat_m = toon("Boat seat", (0.55, 0.42, 0.28), 0.1)
    parts = [box((0, 0, 0.27), (1.36, 3.5, 0.5), hull_m, "Hull", bevel=0.12),
             box((0, 0, 0.12), (1.38, 3.52, 0.14), paint, "Hull stripe", bevel=0.05),
             box((0, 0, 0.33), (1.12, 3.2, 0.42), inner, "Hull inside", bevel=0.05)]
    for y in (-1.15, 0.0, 1.15):
        parts.append(box((0, y, 0.44), (1.2, 0.28, 0.06), seat_m, "Thwart"))
    for sx in (-1, 1):
        parts.append(rod((sx * 0.7, 0.0, 0.52), (sx * 0.7, 0.0, 0.66), 0.025, toon("Oarlock", (0.3, 0.3, 0.32), 0.1),
                         "Oarlock"))
    bow = box((0, -1.82, 0.3), (0.8, 0.4, 0.46), hull_m, "Bow", bevel=0.15)
    parts.append(bow)
    for p in parts:
        parent_keep(p, root)
    root.rotation_mode = "XYZ"
    oar_m = toon("Oar", (0.62, 0.48, 0.3), 0.1)
    oars = []
    for sx in (-1, 1):
        shaft = rod((0, 0, 0), (0, 0, 1), 0.025, oar_m, f"Oar shaft {sx}")
        blade = box((0, 0, 0), (0.05, 0.16, 0.5), oar_m, f"Oar blade {sx}")
        blade.rotation_mode = "QUATERNION"
        oars.append((shaft, blade))
    return root, oars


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
    return root


def blacken(person):
    ink = toon("Shadow figure", (0.05, 0.05, 0.06), 0.0)
    for o in bpy.data.objects:
        if o.name.startswith(person.name + " ") and o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(ink)


# ================================================================== people and beats
EYE_SIT = 1.0
CAM_S = Vector((-13.4, 90.6, GROUND + EYE_SIT))          # me, sitting by the lantern
LENA_S = Vector((-14.6, 92.3, GROUND))
MOM_S = Vector((-13.0, 93.6, GROUND))
GRAN_S = Vector((-11.6, 92.0, GROUND))
RAHIM_S = Vector((-15.3, 90.4, GROUND))
LANTERN_P = Vector((-13.6, 92.0, GROUND + 0.02))
SHADOW_P = Vector((-17.8, 108.4, GROUND))
LENA_GO = Vector((-16.2, 94.0, GROUND))                   # where Lena gets to before Mom holds her

CRACKLE1 = at("lena1") - 1.3                              # the radio crackles before Lena asks
RADIO1 = (at("radio1"), at("radio1", 1))
RADIO2 = (at("radio2") - 1.0, at("radio2", 1))
LENA_UP = at("radio2", 1) - 0.4                           # she gets up and goes towards the voice
MOM_HOLD = LENA_UP + 1.6
SHADOW_IN = at("n4") - 0.8
LAMP_OFF = at("gran2", 1) + 0.4


def lena_pos(t):
    if t < LENA_UP:
        return LENA_S.copy()
    return LENA_S.lerp(LENA_GO, ease(seg(t, LENA_UP + 0.4, MOM_HOLD)))


def radio_on(t):
    crack = CRACKLE1 <= t < CRACKLE1 + 1.0 or RADIO2[0] <= t < RADIO2[0] + 1.0
    talk = RADIO1[0] <= t <= RADIO1[1] or at("radio2") <= t <= RADIO2[1]
    if crack:
        return 0.4 + 0.6 * (math.sin(t * 37) > 0)
    return 1.0 if talk else 0.15


def look_dir(src, dst):
    d = dst - src
    return yaw_to(d), max(-70, min(40, pitch_to(d)))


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


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, N
    scene.frame_step = 2
    foam = build_outside()
    torch_m, torch_l, hinge = build_train()
    heli, rotor = build_helicopter()
    heli.scale = (2.4, 2.4, 2.4)
    heli.location = HELI + Vector((0, 0, -0.9))
    heli.rotation_euler = (D(-6), D(14), D(-120))
    rotor.rotation_euler = (0, 0, D(23))
    for o in heli.children:
        if o.type == "LIGHT" or o.name.startswith("Searchlight"):
            o.hide_render = True
    beacon = ball((0, -6.4, 2.0), 0.22, glow_mat("Beacon", (1.0, 0.1, 0.05), 40.0), "Heli beacon")
    parent_keep(beacon, heli)
    radio_m = glow_mat("Radio light", (0.35, 1.0, 0.55), 0.0)
    radio = box((0, 0, 0), (0.22, 0.08, 0.12), radio_m, "Radio panel")
    radio.parent = heli
    radio.location = (0.35, 1.55, -0.15)
    bpy.ops.object.light_add(type="POINT")
    radio_l = no_cam(bpy.context.object)
    radio_l.parent = heli
    radio_l.location = (0.35, 1.9, -0.1)
    radio_l.data.color = (0.4, 1.0, 0.6)
    radio_l.data.shadow_soft_size = 0.2
    fog_col = build_fog()
    for v in list(fog_col.objects):
        bpy.data.objects.remove(v, do_unlink=True)
    lantern = build_lantern()
    lantern.location = LANTERN_P
    flame = bpy.data.materials["Lantern flame"].node_tree.nodes["Emission"].inputs["Strength"]
    lamp_l = [o for o in bpy.data.objects if o.type == "LIGHT" and o.parent == lantern][0]
    lena, gran, mom, rahim = make_lena(), make_grandma(), make_mom(), make_rahim()
    bandage = box(REST[mom.p["kneeL"].name] + Vector((0, 0.03, -0.22)), (0.16, 0.16, 0.24),
                  toon("Bandage", (0.95, 0.95, 0.92), 0.4), "Mom bandage")
    parent_keep(bandage, mom.p["kneeL"])
    shadow = make_extra(3, 1.12)
    blacken(shadow)
    cam = make_camera(scene)
    cam.data.lens = 16
    arms = POVArms(cam)
    heads = {"lena": lambda t: lena_pos(t) + Vector((0, 0, 0.85 if t < LENA_UP + 0.4 else 1.15)),
             "gran": lambda t: GRAN_S + Vector((0, 0, 0.95)),
             "mom": lambda t: MOM_S + Vector((0, 0, 0.9)),
             "rahim": lambda t: RAHIM_S + Vector((0, 0, 0.95))}
    radio_w = lambda t: heli.matrix_world @ Vector((0.35, 1.55, -0.15))   # noqa: E731

    def look(target):
        return lambda t: look_dir(CAM_S, target(t) if callable(target) else target)
    train = Vector((0, 23.2, GROUND + 3.0))
    shadow_head = SHADOW_P + Vector((0, 0, 1.6))
    beats = [
        (0.0, 0.0, look(train)),
        (at("n1") + 2.4, 1.4, look(heads["rahim"])),
        (at("gran1") - 0.3, 0.6, look(heads["gran"])),
        (at("rahim1") - 0.3, 0.6, look(heads["rahim"])),
        (CRACKLE1 + 0.2, 0.6, look(radio_w)),
        (at("lena1") - 0.1, 0.5, look(heads["lena"])),
        (at("n2"), 0.8, look(radio_w)),
        (at("mom1") - 0.2, 0.5, look(heads["mom"])),
        (at("rahim2") - 0.2, 0.5, look(heads["rahim"])),
        (at("lena2") - 0.2, 0.5, look(heads["lena"])),
        (RADIO2[0] + 0.1, 0.6, look(radio_w)),
        (LENA_UP + 0.2, 0.5, look(heads["lena"])),
        (MOM_HOLD, 0.5, look(heads["mom"])),
        (SHADOW_IN + 0.2, 0.9, look(shadow_head)),
        (at("gran2") - 0.1, 0.5, look(heads["gran"])),
        (LAMP_OFF - 0.2, 0.6, look(shadow_head)),
    ]
    rs = random.Random(5)
    shake = [(rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1)) for _ in range(N + 3)]
    events = dict(crackle=[CRACKLE1, RADIO2[0]], radio1=RADIO1, radio2=RADIO2, lena_up=LENA_UP, mom_hold=MOM_HOLD,
                  shadow=SHADOW_IN, lamp_off=LAMP_OFF)
    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS
        for fo, x0 in foam:
            fo.location.x = x0 + ((t * 1.2) % 20) - 10
            fo.keyframe_insert("location", frame=f)
        show([beacon], f, int(t * 1.6) % 2 == 0)
        torch_m.node_tree.nodes["Emission"].inputs["Strength"].default_value = 0.0
        torch_m.node_tree.nodes["Emission"].inputs["Strength"].keyframe_insert("default_value", frame=f)
        torch_l.data.energy = 0.0
        torch_l.data.keyframe_insert("energy", frame=f)
        r = radio_on(t)
        radio_m.node_tree.nodes["Emission"].inputs["Strength"].default_value = 8.0 * r
        radio_m.node_tree.nodes["Emission"].inputs["Strength"].keyframe_insert("default_value", frame=f)
        radio_l.data.energy = 40.0 * r
        radio_l.data.keyframe_insert("energy", frame=f)
        lit = 1.0 - seg(t, LAMP_OFF, LAMP_OFF + 0.25)
        flick = 0.9 + 0.1 * math.sin(t * 17) * math.sin(t * 5.3)
        flame.default_value = 30.0 * lit * flick
        flame.keyframe_insert("default_value", frame=f)
        lamp_l.data.energy = 70.0 * lit * flick
        lamp_l.data.keyframe_insert("energy", frame=f)
        # ---------------- camera (sitting: only small breathing moves; a jolt when the radio speaks)
        yaw, pitch = cam_at(t, beats)
        sx_, sy_, sz_ = shake[f]
        amp = 0.12 + 0.5 * win(t, MOM_HOLD - 1.5, MOM_HOLD + 0.8, 0.3)
        lens = 16.0 + 60 * (1 - seg(t, at("n1") + 1.0, at("n1") + 2.6))
        lens += 12 * win(t, at("n2") + 0.6, RADIO1[1], 0.6)
        lens += 22 * win(t, SHADOW_IN + 1.0, LAMP_OFF + 3.0, 1.0)
        lens -= 12 * win(t, at("gran2") - 0.1, LAMP_OFF - 0.2, 0.4)
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
        cam.location = CAM_S + Vector((0, 0, 0.01 * math.sin(t * 1.4)))
        cam.rotation_euler = (D(90 + pitch + sx_ * amp), D(sy_ * amp * 0.6), D(yaw + sz_ * amp))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        bpy.context.view_layer.update()
        L, R = (-0.3, -0.42, -0.5), (0.28, -0.42, -0.5)          # resting on my knees
        if MOM_HOLD - 1.4 <= t:
            R = (0.25, -0.6, -0.3)                                # reaching after Lena too
        arms.set(f, "L", L)
        arms.set(f, "R", R)
        # ---------------- Lena: sits with the lantern by her; gets up and steps towards the radio's voice
        lp = lena_pos(t)
        up = t >= LENA_UP
        l_face = yaw_to(CAM_S - lp) if not up else yaw_to(HELI - lp)
        if at("radio1") - 0.3 <= t < at("mom1"):
            l_face = yaw_to(HELI - lp)
        fear = seg(t, at("rahim3"), at("rahim3") + 0.6)
        lena.pose(f, t, lp, facing=l_face, sit=0.0 if up and t > LENA_UP + 0.3 else 1.0, seat_h=0.25,
                  run=0.25 if LENA_UP + 0.4 <= t < MOM_HOLD else 0.0, run_rate=1.2, lean=4 if up else -2,
                  look=(0, 4), worry=lerp(0.8, 2.2, fear),
                  reach=(110, 10) if LENA_UP + 0.4 <= t < MOM_HOLD + 1.0 else None)
        # ---------------- Grandma: sitting on her heels; at the end reaches for the lantern
        g_face = yaw_to(CAM_S - GRAN_S) if t < at("radio2") else yaw_to(HELI - GRAN_S)
        if t >= at("gran2") - 0.3:
            g_face = yaw_to(LANTERN_P - GRAN_S)
        gran.pose(f, t, GRAN_S, facing=g_face, sit=1.0, seat_h=0.25, lean=8, look=(0, -8),
                  worry=1.2 if t < at("rahim3") else 2.2, reach=(60, -20) if t >= at("gran2") else None)
        # ---------------- Mom: sitting, bandaged leg; grabs Lena's hand
        hold = seg(t, MOM_HOLD - 0.6, MOM_HOLD)
        m_face = yaw_to(CAM_S - MOM_S) if t < at("radio1") else yaw_to(HELI - MOM_S)
        if t >= MOM_HOLD - 0.8:
            m_face = yaw_to(lena_pos(t) - MOM_S)
        joy = win(t, at("mom1") - 0.2, at("rahim2"), 0.4)
        mom.pose(f, t, MOM_S, facing=m_face, sit=1.0, seat_h=0.25, lean=lerp(0, 18, hold), look=(0, -4),
                 worry=lerp(lerp(1.6, 0.2, joy), 2.4, max(hold, fear)), reach=(lerp(20, 100, max(hold, joy)), 10))
        # ---------------- Rahim: sitting against a crate, his hand on his hurt side
        r_face = yaw_to(CAM_S - RAHIM_S) if t < at("radio1") else yaw_to(HELI - RAHIM_S)
        if at("rahim2") - 0.2 <= t < at("radio2"):
            r_face = yaw_to(CAM_S - RAHIM_S)
        rahim.pose(f, t, RAHIM_S, facing=r_face, sit=1.0, seat_h=0.3, lean=-6, look=(0, -4),
                   worry=2.0 if t >= at("rahim2") else 1.4, reach2=(40, 40))
        # ---------------- the shadow behind the helicopter
        vis = t >= SHADOW_IN
        sh_p = SHADOW_P + Vector((0.6 * seg(t, SHADOW_IN, SHADOW_IN + 3.0), 0, 0)) if vis else Vector((0, -400, 0))
        shadow.pose(f, t, sh_p, facing=yaw_to(CAM_S - SHADOW_P), lean=6, look=(0, -6), worry=0, talk=False)
    crate = box(RAHIM_S + Vector((-0.4, -0.5, 0.35)), (0.8, 0.6, 0.7), toon("Crate", (0.45, 0.35, 0.22), 0.1), "Crate")
    bpy.ops.object.light_add(type="SUN", rotation=(D(60), D(10), D(70)))
    sun = bpy.context.object
    sun.data.energy = 0.22
    sun.data.color = (0.6, 0.68, 0.95)
    setup_render(scene, sky=(0.12, 0.14, 0.24), sky_strength=0.22)
    # when the lantern goes out the night closes in
    bg = [n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND"]
    for tt, k in ((0.0, 1.0), (LAMP_OFF, 1.0), (LAMP_OFF + 0.3, 0.45)):
        fr_ = int(tt * FPS) + 1
        sun.data.energy = 0.22 * k
        sun.data.keyframe_insert("energy", frame=fr_)
        for n in bg:
            n.inputs["Strength"].default_value = 0.22 * k
            n.inputs["Strength"].keyframe_insert("default_value", frame=fr_)
    ls = scene.view_layers[0].freestyle_settings.linesets[0]
    ls.select_by_collection = True
    ls.collection = fog_col
    ls.collection_negation = "EXCLUSIVE"
    fade = ls.linestyle.alpha_modifiers.new("Fog fade", "DISTANCE_FROM_CAMERA")
    fade.range_min, fade.range_max = 6.0, 90.0
    fade.invert = True
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "events.json"), "w") as fh:
        json.dump(events, fh, indent=1)
    scene.frame_set(1)
    return scene


if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "test"), exist_ok=True)
    run_cli(build(), "scene.blend")
