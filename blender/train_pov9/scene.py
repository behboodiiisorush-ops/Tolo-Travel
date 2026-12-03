"""
«واگن آخر ۹ — قایق» — straight on from episode 8.  The bridge is gone; Mom sits by the fallen helicopter on the far
bank; across the river the train stands dark.  Then a torch blinks in the locomotive's window: Rahim is alive.
Grandma knows of an old fishermen's boat down the bank.  Lena and I row across, climb the ramp to the locomotive,
force the jammed cab door — Rahim, hurt but alive.  Shadows come out from between the cars; we run for the boat and
push off; they stop at the water's edge.  We row back to Mom and Grandma: «مامان! آوردیمش!»

Shots (one POV, cut between them):  A far bank by Mom (hook: the torch)  B rowing out  C the near bank, the cab,
the shadows, the run  D rowing away (I face back: the shadows at the water, Rahim and Lena in front of me)
E home: the far bank, Grandma's lantern.
Every beat follows times.py.  Rendered on twos.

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


# ================================================================== story beats
SHOT_B = at("n2") - 0.5                   # cut: pushing the boat out
SHOT_C = at("n3") - 0.4                   # cut: arriving at the near bank
SHOT_D = at("n6") - 0.5                   # cut: rowing away
SHOT_E = at("n7") - 0.3                   # cut: nearly home
SOS_END = at("n1") + 2.4                  # the torch blinks in the loco window (the hook) ...
TORCH_CAB = (at("rahim1") - 1.0, at("n4") + 0.5)   # ... and again inside the cab when Lena calls
STEP_OUT = SHOT_C + 2.6                   # out of the boat, up the ramp
AT_DOOR = at("n4") - 0.2
DOOR_OPEN = at("n4") + 2.4                # the jammed door gives
RAHIM_UP = (at("rahim2") + 0.3, at("rahim2") + 1.8)
FIG0 = at("n5") - 0.6                     # the shadows step out from between the cars
RUN0 = at("lena4") + 0.1                  # run for the boat
PUSH_D = SHOT_D + 0.2
LANTERN_HANDOFF = at("lena1") - 0.4       # Grandma gives Lena her lantern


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


# ================================================================== motion
def boat_state(t):
    """(position xy, yaw of the bow, rocking) of the boat"""
    if t < SHOT_B:
        return P_FAR, 180.0, 0.0                                         # bow up on the far ramp
    if t < SHOT_C:
        u = seg(t, SHOT_B + 0.6, SHOT_C + 1.0)                          # pushed off, then rowing
        p = P_FAR.lerp(P_MID, u * u * (1.6 - 0.6 * u))
        yaw = lerp(180.0, 0.0, ease(seg(t, SHOT_B + 0.4, SHOT_B + 2.6))) + 6 * math.sin(t * 0.4)
        return p, yaw % 360, 1.0                                         # turned round: bow to the near bank
    if t < SHOT_D:
        u = ease(seg(t, SHOT_C, SHOT_C + 2.4))                          # gliding in, bow onto the ramp
        p = (P_NEAR + Vector((-1.4, 4.0))).lerp(P_NEAR, u)
        return p, 0.0, 1.0 - 0.7 * u
    if t < SHOT_E:
        u = seg(t, PUSH_D, PUSH_D + 10.0)                               # stern first off the ramp, then away
        p = P_NEAR.lerp(Vector((1.0, 50.0)), u * u * (1.6 - 0.6 * u))
        yaw = lerp(0.0, 180.0, ease(seg(t, PUSH_D + 0.6, PUSH_D + 3.0)))   # swings round: bow to the far bank
        return p, yaw % 360, 1.0
    u = ease(seg(t, SHOT_E, SHOT_E + 5.5))
    p = Vector((-7.0, 70.0)).lerp(P_FAR + Vector((0, -0.4)), u)
    return p, 180.0, 1.0 - 0.6 * u


def boat_matrix(t):
    p, yaw, rock = boat_state(t)
    z = WATER - 0.2 + 0.03 * math.sin(t * 2.1) * rock
    roll = D(2.2 * math.sin(t * 1.7) * rock)
    pitch = D(1.5 * math.sin(t * 1.3 + 1) * rock)
    return Vector((p.x, p.y, z)), (pitch, roll, D(yaw))


def boat_local(t, local):
    """a point given in boat space (x right, y towards the bow... bow is -y) -> world"""
    loc, rot = boat_matrix(t)
    from mathutils import Euler
    return loc + Euler(rot, "XYZ").to_matrix() @ Vector(local)


def run_path(points, t0, speed, t):
    """walk/run along a polyline from time t0 at speed m/s; returns (pos, heading yaw, moving)"""
    d = max(0.0, (t - t0) * speed)
    for a, b in zip(points, points[1:]):
        seg_len = (b - a).length
        if d <= seg_len:
            p = a.lerp(b, d / seg_len if seg_len else 1)
            return p, yaw_to(b - a), t >= t0
        d -= seg_len
    return points[-1], yaw_to(points[-1] - points[-2]), False


TOP_NEAR = Vector((NEAR_RAMP[0], NEAR_BANK - 0.5))
BOT_NEAR = Vector((NEAR_RAMP[0], NEAR_RAMP[2] - 0.3))
DOOR_SPOT = Vector((CAB_DOOR.x + 1.9, CAB_DOOR.y - 0.6))


def cam_pos(t):
    if t < SHOT_B:
        return CAM_A.copy()
    if t < SHOT_C:
        return boat_local(t, (0.0, 1.15, 0.42 + 0.85))                 # on the stern seat
    if t < SHOT_D:
        if t < STEP_OUT:
            return boat_local(t, (0.0, 1.15, 0.42 + 0.85))
        pts = [boat_local(STEP_OUT, (0, -1.4, 0)).xy, BOT_NEAR, TOP_NEAR, DOOR_SPOT]
        if t < RUN0:
            p, _, _ = run_path(pts, STEP_OUT, 1.6, t)
        else:
            back = [DOOR_SPOT + Vector((0.4, 0.6)), TOP_NEAR + Vector((0.5, 0)), BOT_NEAR + Vector((0.3, 0.6))]
            p, _, _ = run_path(back, RUN0 + 0.9, 3.6, t)
        return Vector((p.x, p.y, ground_z(Vector((p.x, p.y, 0))) + EYE))
    return boat_local(t, (0.0, 0.0, 0.42 + 0.85))                     # on the middle seat, rowing


def lena_pos(t):
    if t < SHOT_B:
        return LENA_A.copy()
    if t < STEP_OUT + 0.3 or t >= SHOT_D:
        if t >= SHOT_D:
            return boat_local(t, (0.25, 1.15, 0.12))                     # stern seat (facing me)
        return boat_local(t, (0.0, -1.15, 0.12))                         # bow seat, lantern up
    pts = [boat_local(STEP_OUT, (0, -1.6, 0)).xy, BOT_NEAR + Vector((-0.6, -0.8)), TOP_NEAR + Vector((-0.6, -0.4)),
           DOOR_SPOT + Vector((-0.2, 0.9))]
    if t < RUN0:
        p, _, _ = run_path(pts, STEP_OUT - 0.3, 1.8, t)
    else:
        back = [DOOR_SPOT + Vector((-0.2, 0.9)), TOP_NEAR + Vector((-0.6, 0)), BOT_NEAR + Vector((-0.5, 0.4))]
        p, _, _ = run_path(back, RUN0, 3.8, t)
    return on_ground(p.x, p.y)


def rahim_pos(t):
    if t < SHOT_C:
        return Vector((0, -400, 0))
    if t >= SHOT_D:
        return boat_local(t, (-0.3, 1.15, 0.12))
    if t < RAHIM_UP[0]:
        return RAHIM_IN.copy()
    if t < RAHIM_UP[1]:
        u = ease(seg(t, *RAHIM_UP))
        return RAHIM_IN.lerp(Vector((CAB_DOOR.x + 0.6, CAB_DOOR.y - 0.1, GROUND)), u)
    back = [Vector((CAB_DOOR.x + 0.6, CAB_DOOR.y - 0.1)), TOP_NEAR + Vector((0.1, -0.3)), BOT_NEAR + Vector((0.0, 0.2))]
    p, _, _ = run_path(back, RUN0 + 0.5, 2.6, t)
    return on_ground(p.x, p.y)


def gran_pos(t):
    if t < SHOT_E:
        return GRAN_A.copy()
    return on_ground(FAR_RAMP[0] + 0.6, FAR_BANK - 4.0)                  # half way down the ramp, waving


def mom_pos(t):
    if t < SHOT_E:
        return MOM_A.copy()
    return on_ground(FAR_RAMP[0] - 2.4, FAR_BANK + 0.6)                  # sitting at the top of the ramp


def figure_pos(k, t):
    """out from between the car and the loco, along the train, down the ramp; they stop at the water"""
    x0 = 2.1 + 0.5 * (k % 2)
    start = Vector((x0, 13.1 - 0.9 * k))
    pts = [start, Vector((6.2 + 0.6 * k, 15.0 - 0.5 * k)), TOP_NEAR + Vector((-0.9 + 0.5 * k, -1.0 - 0.6 * k)),
           Vector((NEAR_RAMP[0] - 1.2 + 0.6 * k, NEAR_RAMP[2] - 0.6 - 0.5 * (k % 3)))]
    p, yaw, moving = run_path(pts, FIG0 + 0.45 * k, 0.85 + 0.1 * (k % 3), t)
    return on_ground(p.x, p.y), yaw, moving


def look_dir(src, dst):
    d = dst - src
    return yaw_to(d), max(-70, min(40, pitch_to(d)))


def cam_beats(heads):
    def look(target):
        return lambda t: look_dir(cam_pos(t), target(t) if callable(target) else target)

    loco_win = Vector((0, 23.2, GROUND + 3.1))
    boat_far = Vector((P_FAR.x, P_FAR.y, WATER + 0.4))
    ahead_b = lambda t: (lerp_yaw(boat_state(t)[1] + 180, look_dir(cam_pos(t), loco_win)[0], 0.55), -4.0)   # noqa: E731
    cab = Vector((0.6, CAB_DOOR.y, GROUND + 2.0))
    door = Vector((CAB_DOOR.x, CAB_DOOR.y, GROUND + 2.0))
    gap = Vector((2.3, 13.2, GROUND + 1.2))
    back_d = look(Vector((NEAR_RAMP[0], NEAR_RAMP[2] - 1.5, WATER + 1.2)))   # the shadows at the water
    home = Vector((FAR_RAMP[0], FAR_BANK + 1.0, GROUND + 1.0))
    return [
        (0.0, 0.0, look(loco_win)),
        (at("n1") + 2.6, 1.2, look(heads["gran"])),
        (at("gran1") + 1.0, 0.8, look(boat_far)),
        (at("gran1", 1) - 0.4, 0.6, look(heads["gran"])),
        (at("mom1") - 0.3, 0.6, look(heads["mom"])),
        (at("lena1") - 0.2, 0.5, look(heads["lena"])),
        (SHOT_B, 0.0, look(heads["lena"])),
        (SHOT_B + 1.4, 1.0, ahead_b),
        (at("lena2") - 0.2, 0.6, look(heads["lena"])),
        (at("lena2", 1) + 0.2, 0.8, ahead_b),
        (SHOT_C, 0.0, look(cab)),
        (STEP_OUT + 0.4, 0.8, look(cab)),
        (at("lena3") - 0.2, 0.5, look(heads["lena"])),
        (at("rahim1") - 1.0, 0.6, look(door)),
        (DOOR_OPEN + 0.2, 0.4, look(heads["rahim"])),
        (at("rahim2", 1) + 0.1, 0.6, look(gap)),
        (FIG0 + 0.3, 0.3, look(gap)),
        (at("lena4") - 0.1, 0.4, look(heads["lena"])),
        (RUN0 + 0.9, 0.5, look(Vector((NEAR_RAMP[0], NEAR_RAMP[2] + 2, WATER + 0.5)))),
        (SHOT_D, 0.0, back_d),
        (at("rahim3") - 0.3, 0.6, look(heads["rahim"])),
        (at("rahim3", 1) + 0.2, 0.8, back_d),
        (SHOT_E, 0.0, look(home)),
        (at("lena5") - 0.4, 0.5, look(heads["lena"])),
        (at("lena5", 1) + 0.2, 0.8, look(home)),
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


SOS = [0.25, 0.25, 0.25, 0.25, 0.25, 0.6, 0.7, 0.25, 0.7, 0.25, 0.7, 0.6, 0.25, 0.25, 0.25, 0.25, 0.25, 1.2]


def sos_on(t, t0):
    """· · ·  — — —  · · ·  (on/off times)"""
    u = (t - t0) % sum(SOS)
    on = True
    for d in SOS:
        if u < d:
            return on
        u -= d
        on = not on
    return False


# ================================================================== build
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
    fog_col = build_fog()
    for v in list(fog_col.objects):                    # no veils: we cross the river through them
        bpy.data.objects.remove(v, do_unlink=True)
    boat, oars = build_boat()
    lantern = build_lantern()
    lena, gran, mom, rahim = make_lena(), make_grandma(), make_mom(), make_rahim()
    bandage = box(REST[mom.p["kneeL"].name] + Vector((0, 0.03, -0.22)), (0.16, 0.16, 0.24),
                  toon("Bandage", (0.95, 0.95, 0.92), 0.4), "Mom bandage")
    parent_keep(bandage, mom.p["kneeL"])
    figs = []
    for k in range(5):
        fg = make_extra(k + 2, 1.05 + 0.05 * (k % 2))
        blacken(fg)
        figs.append(fg)
    cam = make_camera(scene)
    cam.data.lens = 16
    arms = POVArms(cam)
    heads = {"lena": lambda t: lena_pos(t) + Vector((0, 0, 1.05 if t < SHOT_B or (STEP_OUT < t < SHOT_D) else 0.85)),
             "gran": lambda t: gran_pos(t) + Vector((0, 0, 1.55)),
             "mom": lambda t: mom_pos(t) + Vector((0, 0, 0.95)),
             "rahim": lambda t: rahim_pos(t) + Vector((0, 0, 1.2 if t < RAHIM_UP[0] else 1.75))}
    beats = cam_beats(heads)
    rs = random.Random(5)
    shake = [(rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1)) for _ in range(N + 3)]
    events = dict(shots=[SHOT_B, SHOT_C, SHOT_D, SHOT_E], sos=[1.0, SOS_END], torch_cab=TORCH_CAB,
                  step_out=STEP_OUT, door=[AT_DOOR, DOOR_OPEN], rahim_up=RAHIM_UP, figs=FIG0, run=RUN0,
                  push=PUSH_D, strokes=[], boat_bump=SHOT_C + 2.3, lantern=LANTERN_HANDOFF)

    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS
        for fo, x0 in foam:
            fo.location.x = x0 + ((t * 1.2) % 20) - 10
            fo.keyframe_insert("location", frame=f)
        show([beacon], f, int(t * 1.6) % 2 == 0)
        # ---------------- the torch: SOS in the windscreen at the start; in the cab when Lena calls
        sos = 1.0 <= t < SOS_END and sos_on(t, 1.0)
        cab_t = TORCH_CAB[0] <= t < TORCH_CAB[1] and (math.sin(t * 9) > -0.3)
        torch_m.node_tree.nodes["Emission"].inputs["Strength"].default_value = 16.0 if sos else (3.0 if cab_t else 0.0)
        torch_m.node_tree.nodes["Emission"].inputs["Strength"].keyframe_insert("default_value", frame=f)
        torch_l.data.energy = 120 if (sos or cab_t) else 0.0
        torch_l.data.keyframe_insert("energy", frame=f)
        # ---------------- the cab door: tugged, jammed, then it gives
        tug = seg(t, AT_DOOR + 0.6, DOOR_OPEN)
        ang = 3 * math.sin(t * 13) * tug if t < DOOR_OPEN else 95 * ease(seg(t, DOOR_OPEN, DOOR_OPEN + 0.5))
        hinge.rotation_euler = (0, 0, D(ang))
        hinge.keyframe_insert("rotation_euler", frame=f)
        # ---------------- the boat and the oars
        loc, rot = boat_matrix(t)
        boat.location, boat.rotation_euler = loc, rot
        boat.keyframe_insert("location", frame=f)
        boat.keyframe_insert("rotation_euler", frame=f)
        rowing = (SHOT_B + 1.0 <= t < SHOT_C + 1.6) or (PUSH_D + 0.8 <= t < END)
        ph = 2 * math.pi * t * 0.75
        # ---------------- camera
        yaw, pitch = cam_at(t, beats)
        pos = cam_pos(t)
        walking = STEP_OUT <= t < AT_DOOR or RUN0 <= t < SHOT_D
        running = RUN0 + 0.9 <= t < SHOT_D
        amp = 0.15 + (0.5 if walking else 0.0) + (1.0 if running else 0.0) + (0.3 if rowing else 0.0)
        if AT_DOOR + 0.6 <= t < DOOR_OPEN + 0.3:
            amp += 0.6
        sx_, sy_, sz_ = shake[f]
        bob = 0.03 * math.sin(2 * math.pi * t * (2.6 if running else 1.6)) if walking else 0.0
        bob += 0.03 * math.sin(ph) if rowing else 0.0
        lens = 16.0
        lens += 70 * (1 - seg(t, at("n1") + 1.6, at("n1") + 3.0))
        lens += 22 * win(t, at("gran1") + 1.4, at("gran1", 1) - 0.4, 0.6)      # the old boat at the ramp       # the hook: close on the blinking torch
        lens += 6 * seg(t, SHOT_C + 0.2, SHOT_C + 2.0) * (1 - seg(t, STEP_OUT, STEP_OUT + 0.8))
        lens += 8 * seg(t, FIG0 + 0.2, FIG0 + 1.0) * (1 - seg(t, at("lena4") - 0.2, at("lena4")))
        lens += 8 * seg(t, SHOT_D + 1.0, SHOT_D + 3.0) * (1 - seg(t, at("rahim3") - 0.4, at("rahim3")))
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
        cam.location = pos + Vector((0, 0, bob))
        cam.rotation_euler = (D(90 + pitch + sx_ * amp), D(sy_ * amp * 0.6), D(yaw + sz_ * amp))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        bpy.context.view_layer.update()
        # ---------------- my hands: oars when rowing, the door when pulling, out when running
        L, R = (-0.3, -0.42, -0.46), (0.28, -0.42, -0.46)
        if rowing:
            c, s_ = math.cos(ph), math.sin(ph)
            L = (-0.32, -0.36 + 0.06 * s_, -0.42 - 0.16 * c)
            R = (0.32, -0.36 + 0.06 * s_, -0.42 - 0.16 * c)
        if AT_DOOR + 0.3 <= t < DOOR_OPEN + 0.4:
            tug2 = 0.05 * math.sin(t * 13)
            L = (-0.12, -0.12, -0.5 + tug2)
            R = (0.06, -0.12, -0.52 + tug2)
        if running:
            k = math.sin(2 * math.pi * t * 2.6)
            L = (-0.35, -0.4 + 0.1 * k, -0.4)
            R = (0.35, -0.4 - 0.1 * k, -0.4)
        arms.set(f, "L", L)
        arms.set(f, "R", R)
        cmw = cam.matrix_world
        hw = [cmw @ Vector(L), cmw @ Vector(R)]
        for (shaft, blade), side in zip(oars, (-1, 1)):
            lock = boat_local(t, (side * 0.7, 0.0, 0.66))
            if rowing and t >= SHOT_B:
                hand = min(hw, key=lambda h: (h - lock).length)          # the hand on this side of the boat
                d = (lock - hand).normalized()
                tip = lock + d * 1.9
            else:                                                   # shipped: lying along the boat
                hand = boat_local(t, (side * 0.45, 1.3, 0.5))
                tip = boat_local(t, (side * 0.5, -1.3, 0.5))
                if t < SHOT_B:
                    hand, tip = Vector((0, -400, 0)), Vector((0, -400.5, 0))
            place_rod(shaft, hand, tip)
            shaft.scale = (1, 1, max(0.01, (tip - hand).length))
            blade.location = tip
            blade.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(tip - hand)
            for o in (shaft, blade):
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_quaternion", frame=f)
            shaft.keyframe_insert("scale", frame=f)
        if rowing and abs(math.sin(ph)) < 0.13 and math.cos(ph) > 0:
            events["strokes"].append(round(t, 2))

        # ---------------- Lena
        lp = lena_pos(t)
        in_boat = SHOT_B <= t < STEP_OUT + 0.3 or t >= SHOT_D
        lena_run = (STEP_OUT - 0.3 <= t < AT_DOOR) or (RUN0 <= t < SHOT_D)
        if t < SHOT_B:
            l_face = yaw_to(MOM_A - lp)
        elif in_boat:
            l_face = (boat_state(t)[1] + 180) % 360                       # facing the bow
        elif t < RUN0:
            l_face = yaw_to(Vector((CAB_DOOR.x, CAB_DOOR.y, 0)) - lp) if t > STEP_OUT + 2.0 else 180
        else:
            l_face = yaw_to(Vector((NEAR_RAMP[0], NEAR_RAMP[2], 0)) - lp)
        if t >= SHOT_E and t >= at("lena5") - 0.8:
            l_face = yaw_to(Vector((FAR_RAMP[0], FAR_BANK, 0)) - lp)
        fear = seg(t, FIG0, FIG0 + 0.4) * (1 - seg(t, SHOT_D + 2, SHOT_D + 3))
        joy = seg(t, at("lena5") - 0.8, at("lena5"))
        lena.pose(f, t, lp, facing=l_face, run=0.6 if lena_run and t >= RUN0 else (0.3 if lena_run else 0.0),
                  run_rate=1.7, lean=-4, sit=1.0 if in_boat and t < at("lena5") - 0.8 else 0.0, seat_h=0.32,
                  look=(0, 6), worry=lerp(lerp(1.2, 2.4, fear), 0.0, joy),
                  reach=(150, 20) if (in_boat and t < SHOT_C + 2.0 and t > SHOT_B) or joy > 0.5 else None,
                  wave=joy)
        bpy.context.view_layer.update()
        # ---------------- Grandma: holds the lantern, gives it to Lena; at the end waves from the ramp
        gp = gran_pos(t)
        g_face = yaw_to(CAM_A - gp) if t < SHOT_E else yaw_to(cam_pos(t) - gp)
        point = win(t, at("gran1") + 0.4, at("gran1", 1) + 0.6, 0.4)
        gran.pose(f, t, gp, facing=g_face if not point else lerp_yaw(g_face, yaw_to(Vector((FAR_RAMP[0], FAR_RAMP[2], 0)) - gp), point),
                  lean=6, look=(0, -6), worry=1.4 if t < SHOT_E else 0.2,
                  reach=(lerp(40, 95, point), -10) if t < SHOT_E else None, wave=1.0 if t >= SHOT_E else 0.0)
        bpy.context.view_layer.update()
        # the lantern: Grandma's left hand, then Lena's right hand
        if t < LANTERN_HANDOFF:
            lantern.location = gran.hand_world("L") + Vector((0, 0, -0.32))
        else:
            lantern.location = lena.hand_world("R") + Vector((0, 0, -0.30))
        lantern.keyframe_insert("location", frame=f)
        # ---------------- Mom: sitting, the bandaged leg out
        mp = mom_pos(t)
        hugwave = seg(t, at("lena5"), at("lena5") + 0.6)
        mom.pose(f, t, mp, facing=yaw_to(CAM_A - mp) if t < SHOT_E else yaw_to(cam_pos(t) - mp), sit=1.0, seat_h=0.25,
                 lean=0, look=(0, -4), worry=lerp(1.8, 0.2, hugwave), reach=(lerp(20, 140, hugwave), 15))
        # ---------------- Rahim: sitting in the cab, hurt; gets up, runs (limping) to the boat; sits in the boat
        rp = rahim_pos(t)
        r_in_boat = t >= SHOT_D
        if r_in_boat:
            r_face = (boat_state(t)[1] + 180) % 360
        elif t < RAHIM_UP[0]:
            r_face = 90 + 180                                            # facing the door (+x)
        else:
            r_face = yaw_to(Vector((NEAR_RAMP[0], NEAR_RAMP[2], 0)) - rp) if t >= RUN0 else 270
        r_run = RUN0 + 0.5 <= t < SHOT_D
        rahim.pose(f, t, rp, facing=r_face % 360, sit=1.0 if (t < RAHIM_UP[0] or r_in_boat) else 0.0, seat_h=0.3,
                   run=0.45 if r_run else 0.0, run_rate=1.3, lean=-6, look=(0, -4), worry=2.0 if t < SHOT_D + 3 else 0.6,
                   reach2=(40, 40) if t < SHOT_D else None,           # his hand on his hurt side
                   crouch=0.2 if r_run else 0.0)
        # ---------------- the shadows
        for k, fg in enumerate(figs):
            fp, fyaw, moving = figure_pos(k, t)
            vis = FIG0 + 0.45 * k <= t
            stuck = not moving and vis
            fg.pose(f, t, fp if vis else Vector((0, -400, 0)), facing=fyaw if moving else 0, run=0.3 if moving else 0.0,
                    run_rate=0.9, lean=10, look=(0, -5), worry=0, talk=False,
                    reach=(85, 10) if stuck else None, reach2=(85, -10) if stuck else None)

    bpy.ops.object.light_add(type="SUN", rotation=(D(60), D(10), D(70)))
    sun = bpy.context.object
    sun.data.energy = 0.5
    sun.data.color = (0.75, 0.8, 0.92)
    setup_render(scene, sky=(0.36, 0.4, 0.52), sky_strength=0.55)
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
