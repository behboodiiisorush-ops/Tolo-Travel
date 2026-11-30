"""
«شهر در آتش» — vertical POV short (Shelter-series puppet look, Cycles).  «من» (30) is the camera.

  A  our flat (3rd floor): phone alert, the explosion over the roofs, the radio, the armed street below, Rezaei at
     the door.                                                                      0 .. CUT_STAIRS
  B  the stairs down to the basement; Rezaei gives us his father's hunting rifle (in OUR hands from then on);
     armed men come down with flashlights; we run out of the back door.           CUT_STAIRS .. CUT_ALLEY
  C  the back alley: a stranger running right beside us is shot and falls.       CUT_ALLEY .. (continuous)
  D  the alley opens onto a street fight: Rezaei is hit in the leg, we fire back, a fighter falls by the car and
     his rifle slides to Arian's feet; Arian picks it up.                          .. END

    ../cast/bpy.sh scene.py --save              -> scene.blend
    ../cast/bpy.sh scene.py --still 101,1201    -> test/s_XXXX.png
Writes shots.json (every muzzle flash: time, shooter, world position) for the sound mix.
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pcommon import *  # noqa: F401,F403,E402
from captions import END, KEY_OF  # noqa: E402

N = int(END * FPS)
random.seed(7)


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
    return seg(t, a - ramp, a) * (1 - seg(t, b, b + ramp))


def path(t, keys):
    """piecewise eased path through [(t, Vector), ...]"""
    if t <= keys[0][0]:
        return Vector(keys[0][1])
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t <= t1:
            return Vector(p0).lerp(Vector(p1), seg(t, t0, t1))
    return Vector(keys[-1][1])


def moving(t, keys):
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t0 <= t <= t1 and (Vector(p1) - Vector(p0)).length > 0.2:
            return True, yaw_to(Vector(p1) - Vector(p0))
    return False, None


def odd(t):
    """time of the rendered (odd) frame nearest to t"""
    f = int(round(t * FPS))
    f = f if f % 2 == 1 else f + 1
    return (f - 1) / FPS


AWAY = Vector((0, 0, -60))

# ================================================================== story times
T_BOOM = 4.5
T_PHONE_DOWN = 5.2
T_KNOCK = at("rez1") - 0.5
T_DOOR = at("rez1", 1) - 0.2
CUT_STAIRS = at("rez3", 1) + 0.25
T_RIFLE = at("rez4", 1) - 0.3           # Rezaei's rifle passes into our hands
T_ARMED = at("arm1") - 0.9              # flashlights at the top of the stairs
T_HIDE0, T_HIDE1 = at("me4", 1) + 0.1, at("arm1") - 0.2
T_FOUND = at("arm2") - 0.25
T_BDOOR = at("me6") + 0.6               # the back door swings open
CUT_ALLEY = at("me6", 1) + 0.35
T_SHOT = odd(at("str1", 1) + 0.25)      # the stranger beside us is shot
T_RUN2 = at("me8") - 1.0                # run on to the street
T_STREET = at("me8") + 1.9              # out of the alley mouth
T_REZ = odd(at("rez5") - 0.3)           # Rezaei hit in the leg
T_COVER = T_REZ + 0.9                   # we reach the burnt car
T_F0_DOWN = odd(at("me9", 1) - 0.25)    # the charging fighter falls
T_DRAG0, T_DRAG1 = at("me10") + 1.0, at("rez6") + 0.2
T_PICK0, T_PICK1 = at("rez6", 1) + 0.4, at("arian6") - 0.4
POV_SHOTS = [odd(at("me9") + d) for d in (0.45, 1.0, 1.5, 1.95)]

# ================================================================== places
AZ = 7.0                                  # our flat's floor height
EXPLO = Vector((25.0, 230.0, 8.0))        # the blast, beyond the roofs
STAIR_X0, STAIR_X1, STAIR_H = 300.0, 305.6, 3.6
BX1 = 317.0                               # basement back wall (back door)
AL_X0, AL_X1 = 428.0, 460.0               # the alley
CAR1 = Vector((466.5, 2.7, 0))            # the burnt car we hide behind (on the street, along X)


def stair_z(x):
    return STAIR_H * (1 - max(0.0, min(1.0, (x - STAIR_X0) / (STAIR_X1 - STAIR_X0))))


# ================================================================== materials
def recolor(mat_name, col):
    m = bpy.data.materials.get(mat_name)
    if not m:
        return
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Base Color"].default_value = (*col, 1)
        if n.type == "EMISSION":
            n.inputs["Color"].default_value = (*col, 1)


def emit(m):
    return m.node_tree.nodes["Emission"].inputs["Strength"]


def key_emit(m, f, v):
    s = emit(m)
    s.default_value = v
    s.keyframe_insert("default_value", frame=f)


# ================================================================== people
def make_arian():
    L = dict(skin=(0.9, 0.68, 0.52), top=(0.16, 0.36, 0.42), pants=(0.22, 0.3, 0.48), shoes=(0.95, 0.95, 0.95),
             hair=(0.1, 0.07, 0.05), iris=(0.3, 0.2, 0.1), lid=0.1, cuff=(0.12, 0.28, 0.33),
             head_shape=(0.98, 0.95, 1.06))
    p = Person("Arian", 0.92, 0.19, L)
    R, hc, head = p.R, p.head_c, p.p["head"]
    hair_cap(p, L["hair"], off=(0, -0.1, 0.14))
    hm = toon("Arian hair", L["hair"])
    for dx in (-0.45, 0.0, 0.42):                    # a messy fringe
        p.add(ball(hc + Vector((dx * R, 0.55 * R, 0.62 * R)), 0.38 * R, hm, "fringe", scale=(1.1, 0.8, 0.6)), head)
    s = p.s                                         # hoodie: a hood bunched at the back of the neck
    p.add(ball((0, -0.12 * s, 0.86 * s + 0.58 * s), 0.17 * s, toon("Arian top", L["top"]), "hood",
               scale=(1.4, 0.8, 0.7)), p.p["torso"])
    return p


def make_rezaei():
    L = dict(skin=(0.86, 0.64, 0.5), top=(0.42, 0.3, 0.2), pants=(0.32, 0.32, 0.34), shoes=(0.2, 0.13, 0.08),
             hair=(0.72, 0.72, 0.7), brow=1.4, brow_col=(0.75, 0.75, 0.72), iris=(0.3, 0.22, 0.12), lid=0.45,
             buttons=(0.8, 0.7, 0.45), nose=(1.25, 1.2, 1.2), belly=0.8, width=1.06, collar=(0.85, 0.82, 0.72))
    p = Person("Rezaei", 1.0, 0.21, L)
    R, hc, head = p.R, p.head_c, p.p["head"]
    grey = toon("Rezaei hair", L["hair"])
    for sx in (-1, 1):
        p.add(ball(hc + Vector((sx * 0.82 * R, -0.25 * R, 0.05 * R)), 0.4 * R, grey, "side hair"), head)
    p.add(ball(hc + Vector((0, -0.6 * R, 0.25 * R)), 0.6 * R, grey, "back hair", scale=(1.2, 0.7, 1.0)), head)
    p.add(ball(hc + Vector((0, 0.94 * R, -0.33 * R)), 0.28 * R, grey, "mustache", scale=(1.9, 0.6, 0.55)), head)
    glasses(p, (0.25, 0.2, 0.15))
    radio = toon("Pocket radio", (0.15, 0.15, 0.16), 0.05)
    hp = p.hand_world("R")
    p.add(box(hp + Vector((0, 0.05, -0.02)), (0.07, 0.03, 0.12), radio, "pocket radio"), p.p["elbowR"])
    return p


def make_stranger():
    L = dict(skin=(0.8, 0.58, 0.44), top=(0.3, 0.34, 0.22), pants=(0.25, 0.22, 0.2), shoes=(0.15, 0.12, 0.1),
             hair=(0.08, 0.06, 0.05), iris=(0.25, 0.18, 0.1), lid=0.3, brow=1.2)
    p = Person("Stranger", 1.03, 0.2, L)
    hair_cap(p, L["hair"], scale=(1, 0.95, 0.9), off=(0, -0.15, 0.18), r=1.03)
    p.add(ball(p.head_c + Vector((0, 0.55 * p.R, -0.55 * p.R)), 0.55 * p.R, toon("Stranger beard", (0.1, 0.07, 0.05)),
               "stubble", scale=(1.2, 0.9, 0.7)), p.p["head"])
    blood = toon("Blood", (0.45, 0.02, 0.03), 0.05)
    s = p.s
    p.blood = p.add(ball((0.04, -0.13 * s, 0.86 * s + 0.36 * s), 0.09 * s, blood, "blood back", scale=(1.3, 0.25, 1.2)),
                    p.p["torso"])
    return p


FIGHTER_LOOKS = [
    dict(top=(0.18, 0.18, 0.2), pants=(0.28, 0.26, 0.22), mask=(0.12, 0.12, 0.13), cap=(0.1, 0.1, 0.1)),
    dict(top=(0.36, 0.3, 0.22), pants=(0.2, 0.2, 0.24), mask=(0.5, 0.12, 0.1), cap=None),
    dict(top=(0.25, 0.3, 0.2), pants=(0.25, 0.22, 0.2), mask=(0.15, 0.15, 0.15), cap=(0.3, 0.28, 0.2)),
    dict(top=(0.4, 0.15, 0.12), pants=(0.15, 0.15, 0.17), mask=(0.12, 0.12, 0.12), cap=None),
    dict(top=(0.22, 0.24, 0.3), pants=(0.3, 0.28, 0.24), mask=(0.32, 0.3, 0.26), cap=(0.12, 0.12, 0.14)),
    dict(top=(0.3, 0.28, 0.26), pants=(0.18, 0.18, 0.2), mask=(0.1, 0.1, 0.1), cap=(0.4, 0.15, 0.1)),
]


def make_fighter(i):
    """an armed rioter: plain dark clothes, a cloth over nose and mouth (no insignia of any kind)."""
    F = FIGHTER_LOOKS[i]
    L = dict(skin=(0.82 - 0.04 * (i % 3), 0.6, 0.46), top=F["top"], pants=F["pants"], shoes=(0.1, 0.1, 0.1),
             hair=(0.08, 0.06, 0.05), iris=(0.2, 0.15, 0.1), lid=0.5, brow=1.5, gloves=(0.08, 0.08, 0.08))
    name = "Armed man" if i == 0 else f"Fighter{i}"
    p = Person(name, 1.02 + 0.03 * (i % 2), 0.2, L)
    R, hc, head = p.R, p.head_c, p.p["head"]
    hair_cap(p, L["hair"], scale=(1, 0.95, 0.9), off=(0, -0.15, 0.18), r=1.03)
    p.add(ball(hc + Vector((0, 0.42 * R, -0.42 * R)), 0.8 * R, toon(f"{name} mask", F["mask"]), "face cloth",
               scale=(1.18, 0.95, 0.75)), head)
    if F["cap"]:
        p.add(ball(hc + Vector((0, -0.05 * R, 0.5 * R)), 1.05 * R, toon(f"{name} cap", F["cap"]), "beanie",
                   scale=(1, 1, 0.62)), head)
    gun = rifle(f"{name} rifle", hunting=False)
    attach_rifle(p, gun)
    return p, gun


# ================================================================== rifles
def rifle(name, hunting=True):
    """built along +Y with its origin at the pistol grip; returns dict(root, flash, parts)."""
    wood = toon("Rifle wood", (0.36, 0.2, 0.1), 0.05) if hunting else toon("Rifle polymer", (0.08, 0.08, 0.085), 0.02)
    metal = toon("Rifle metal", (0.06, 0.06, 0.065), 0.02)
    root = empty(name)
    parts = [box((0, -0.36, 0.0), (0.045, 0.3, 0.1 if hunting else 0.08), wood, f"{name} stock", bevel=0.012),
             box((0, -0.06, -0.06), (0.035, 0.05, 0.1), wood, f"{name} grip", bevel=0.01),
             box((0, 0.05, 0.02), (0.05, 0.3, 0.065), metal, f"{name} receiver", bevel=0.008),
             box((0, 0.36, 0.0), (0.05, 0.32 if hunting else 0.24, 0.055), wood, f"{name} forend", bevel=0.01),
             rod((0, 0.18, 0.025), (0, 0.86 if hunting else 0.7, 0.025), 0.012, metal, f"{name} barrel", verts=10)]
    if hunting:
        parts += [rod((0, -0.08, 0.085), (0, 0.24, 0.085), 0.022, metal, f"{name} scope", verts=14),
                  rod((0, -0.1, 0.085), (0, -0.07, 0.085), 0.03, metal, f"{name} scope eye", verts=14),
                  rod((0, 0.21, 0.085), (0, 0.25, 0.085), 0.032, metal, f"{name} scope front", verts=14)]
    else:
        parts += [box((0, 0.1, -0.08), (0.03, 0.06, 0.16), metal, f"{name} magazine", bevel=0.006),
                  box((0, 0.0, 0.07), (0.02, 0.08, 0.03), metal, f"{name} sight")]
    tip = 0.9 if hunting else 0.74
    fm = glow_mat(f"{name} flash", (1.0, 0.75, 0.3), 60.0)
    flash = ball((0, tip + 0.08, 0.025), 0.07, fm, f"{name} muzzle flash", scale=(1.0, 2.4, 1.0), seg=10)
    flash.visible_shadow = False
    parts.append(flash)
    for o in parts:
        parent_keep(o, root)
    root.rotation_mode = "XYZ"
    return dict(root=root, flash=flash, parts=parts, tip=Vector((0, tip + 0.1, 0.025)))


def attach_rifle(p, gun, pose="aim"):
    """put a rifle in a puppet's hands (parented to its torso; the arms are posed with reach in pose())."""
    s, r = p.s, gun["root"]
    hip = 0.86 * s
    if pose == "aim":
        r.location = (0.12 * s, 0.38 * s, hip + 0.47 * s)
        r.rotation_euler = (D(2), 0, D(4))
    elif pose == "low":
        r.location = (0.08 * s, 0.3 * s, hip + 0.22 * s)
        r.rotation_euler = (D(-28), 0, D(18))
    elif pose == "offer":                         # held out across the body in both hands
        r.location = (-0.25 * s, 0.5 * s, hip + 0.25 * s)
        r.rotation_euler = (0, 0, D(-90))
    REST[r.name] = r.location.copy()
    bpy.context.view_layer.update()
    r.parent = p.p["torso"]
    r.matrix_parent_inverse = Matrix.Translation(-REST[p.p["torso"].name])


ARMS_AIM = dict(reach=(84, -12), reach2=(80, 30))
ARMS_LOW = dict(reach=(50, -14), reach2=(55, 28))


# ================================================================== sets
def flat():
    """our living room (floor z = AZ): window in the north wall, the door in the east wall."""
    wall = toon("Flat wall", (0.86, 0.8, 0.68), 0.12)
    floor = toon("Flat floor", (0.55, 0.38, 0.24), 0.08)
    x0, x1, y0, y1, h = 0.0, 6.0, 0.0, 4.5, 2.8
    box((3, 2.25, AZ - 0.1), (6.4, 4.9, 0.2), floor, "Flat floor")
    box((3, 2.25, AZ + h + 0.1), (6.4, 4.9, 0.2), wall, "Flat ceiling")
    box((x0 - 0.1, 2.25, AZ + h / 2), (0.2, 4.9, h), wall, "Flat wall W")
    box((3, y0 - 0.1, AZ + h / 2), (6.4, 0.2, h), wall, "Flat wall S")
    # north wall with the window x 1.8..4.2, z +0.85..+2.35
    wx0, wx1, wz0, wz1 = 1.8, 4.2, 0.85, 2.35
    box(((x0 + wx0) / 2, y1 + 0.1, AZ + h / 2), (wx0 - x0 + 0.2, 0.2, h), wall, "Flat wall N")
    box(((wx1 + x1) / 2 + 0.05, y1 + 0.1, AZ + h / 2), (x1 - wx1 + 0.3, 0.2, h), wall, "Flat wall N")
    box((3, y1 + 0.1, AZ + wz0 / 2), (wx1 - wx0, 0.2, wz0), wall, "Flat wall N sill")
    box((3, y1 + 0.1, AZ + (wz1 + h) / 2), (wx1 - wx0, 0.2, h - wz1), wall, "Flat wall N top")
    frame = toon("Window frame", (0.95, 0.95, 0.93), 0.2)
    box((3, y1 + 0.02, AZ + wz0 - 0.03), (wx1 - wx0 + 0.1, 0.3, 0.06), frame, "Sill")
    box((3, y1 + 0.18, AZ + (wz0 + wz1) / 2), (0.05, 0.05, wz1 - wz0), frame, "Window mullion")
    curtain = toon("Curtain", (0.62, 0.2, 0.18), 0.12)
    for cx in (wx0 - 0.25, wx1 + 0.25):
        box((cx, y1 - 0.08, AZ + 1.4), (0.5, 0.08, 2.6), curtain, "Curtain")
    # east wall with the door y 0.85..1.75
    box((x1 + 0.1, 0.4, AZ + h / 2), (0.2, 1.0, h), wall, "Flat wall E")
    box((x1 + 0.1, 3.15, AZ + h / 2), (0.2, 2.9, h), wall, "Flat wall E")
    box((x1 + 0.1, 1.3, AZ + 2.45), (0.2, 0.9, 0.7), wall, "Flat wall E top")
    hinge = empty("Flat door hinge", (x1 + 0.02, 1.75, AZ))
    leaf = box((x1 + 0.02, 1.3, AZ + 1.05), (0.06, 0.88, 2.1), toon("Flat door", (0.45, 0.27, 0.15), 0.08), "Flat door")
    parent_keep(leaf, hinge)
    parent_keep(ball((x1 - 0.03, 0.95, AZ + 1.0), 0.04, toon("Brass", (0.85, 0.65, 0.25), 0.3), "Door knob"), hinge)
    hinge.rotation_mode = "XYZ"
    # the hallway outside the door
    hall = toon("Hall wall", (0.7, 0.72, 0.68), 0.1)
    box((7.6, 1.3, AZ - 0.1), (3.2, 3.0, 0.2), toon("Hall floor", (0.5, 0.5, 0.48), 0.08), "Hall floor")
    box((7.6, 1.3, AZ + h + 0.1), (3.2, 3.0, 0.2), hall, "Hall ceiling")
    box((9.2, 1.3, AZ + h / 2), (0.2, 3.0, h), hall, "Hall wall")
    box((7.6, -0.2, AZ + h / 2), (3.2, 0.2, h), hall, "Hall wall")
    box((7.6, 2.8, AZ + h / 2), (3.2, 0.2, h), hall, "Hall wall")
    # furniture
    sofa = toon("Sofa", (0.3, 0.38, 0.5), 0.1)
    box((3.0, 0.75, AZ + 0.25), (2.2, 0.9, 0.5), sofa, "Sofa seat", bevel=0.08)
    box((3.0, 0.35, AZ + 0.65), (2.2, 0.25, 0.8), sofa, "Sofa back", bevel=0.08)
    for sx in (1.85, 4.15):
        box((sx, 0.75, AZ + 0.4), (0.25, 0.9, 0.6), sofa, "Sofa arm", bevel=0.06)
    wood = toon("Table wood", (0.5, 0.32, 0.18), 0.08)
    box((3.0, 2.0, AZ + 0.42), (1.2, 0.6, 0.06), wood, "Coffee table")
    for dx in (-0.5, 0.5):
        for dy in (-0.22, 0.22):
            box((3 + dx, 2 + dy, AZ + 0.2), (0.05, 0.05, 0.4), wood, "Table leg")
    box((5.2, 3.9, AZ + 0.4), (0.8, 0.5, 0.8), wood, "Side table")
    rad = toon("Radio body", (0.55, 0.12, 0.1), 0.15)
    box((5.2, 3.9, AZ + 0.95), (0.4, 0.18, 0.26), rad, "Radio", bevel=0.03)
    box((5.12, 3.8, AZ + 0.95), (0.16, 0.02, 0.16), toon("Radio grille", (0.85, 0.8, 0.65), 0.2), "Radio grille")
    rled = glow_mat("Radio dial", (1.0, 0.7, 0.3), 0.0)
    box((5.32, 3.8, AZ + 0.98), (0.1, 0.02, 0.05), rled, "Radio dial")
    parent_keep(rod((5.35, 3.95, AZ + 1.05), (5.5, 4.05, AZ + 1.45), 0.006, toon("Chrome", (0.8, 0.8, 0.8), 0.2),
                    "Radio antenna"), bpy.data.objects["Radio"])
    box((0.4, 2.6, AZ + 0.9), (0.4, 1.6, 1.8), wood, "Bookshelf")
    for k in range(4):
        box((0.62, 2.6, AZ + 0.3 + 0.42 * k), (0.06, 1.4, 0.3), toon(f"Books {k}", ((0.7, 0.2, 0.2), (0.2, 0.4, 0.6),
                                                                                   (0.8, 0.7, 0.3), (0.3, 0.5, 0.3))[k],
                                                                    0.15), "Books")
    box((3.0, 0.02, AZ + 1.6), (1.0, 0.04, 0.7), toon("Picture", (0.35, 0.55, 0.65), 0.2), "Picture")
    bpy.ops.object.light_add(type="AREA", location=(3, 2.2, AZ + 2.7))
    a = bpy.context.object
    a.data.energy = 140
    a.data.size = 3.0
    a.data.color = (1.0, 0.88, 0.75)
    no_cam(a)
    return hinge, rled


def city(rnd):
    """the street under our window and the town beyond it, low roofs, a few far fires."""
    asphalt = toon("Asphalt", (0.27, 0.27, 0.28), 0.06)
    box((20, 11, -0.05), (400, 10, 0.1), asphalt, "Street")
    side = toon("Sidewalk", (0.55, 0.53, 0.5), 0.08)
    for y in (5.0, 17.0):
        box((20, y, 0.06), (400, 2, 0.12), side, "Sidewalk")
    for x in range(-60, 90, 7):
        box((x, 11, 0.005), (3.0, 0.15, 0.01), toon("Road line", (0.85, 0.82, 0.62), 0.25), "Road line")
    box((0, 100, -0.15), (800, 400, 0.1), toon("Ground", (0.38, 0.36, 0.33), 0.05), "Ground")
    # our own building's facade (seen when we look down) below the window
    box((3, 4.75, AZ / 2), (60, 0.3, AZ), toon("Our facade", (0.76, 0.66, 0.52), 0.1), "Our facade")
    cols = [(0.74, 0.62, 0.48), (0.62, 0.55, 0.5), (0.8, 0.72, 0.6), (0.55, 0.48, 0.42), (0.7, 0.66, 0.6)]
    winm = toon("Dark window", (0.08, 0.09, 0.11), 0.05)
    x = -50.0
    while x < 70:                                     # the row across the street: 2-3 storeys, below our eyes
        w = rnd.uniform(7, 12)
        h = rnd.choice((5.8, 6.5, 7.2, 8.0))
        box((x + w / 2, 21.5, h / 2), (w - 0.3, 8, h), toon(f"House {len(cols)}", rnd.choice(cols), 0.1), "House")
        for fl in range(int(h // 3)):
            for k in range(int(w // 2.4)):
                box((x + 1.2 + k * 2.4, 17.45, 1.6 + fl * 3), (1.0, 0.1, 1.3), winm, "House window")
        x += w
    for k in range(70):                               # the town beyond
        bx, by = rnd.uniform(-140, 190), rnd.uniform(45, 260)
        if abs(bx - EXPLO.x) < 30 and abs(by - EXPLO.y) < 30:
            continue
        h = rnd.uniform(8, 26) * (0.6 if by < 80 else 1.0)
        w = rnd.uniform(10, 22)
        box((bx, by, h / 2), (w, rnd.uniform(10, 18), h), toon(f"Tower {k % 5}", cols[k % 5], 0.1), "Town block")
    fire = glow_mat("Far fires", (1.0, 0.45, 0.1), 25.0)
    smoke = toon("Smoke", (0.1, 0.095, 0.09), 0.02)
    plumes = []
    for (px, py) in ((-70, 120), (110, 160), (-20, 190), (150, 95)):
        ball((px, py, 6), 5, fire, "Far fire", scale=(1.4, 1.0, 0.6), seg=12)
        plumes.append(plume(Vector((px, py, 8)), 9, 55, smoke, rnd, 5.5))
    return plumes


def plume(base, n, height, m, rnd, r0):
    """a column of smoke balls (animated: they drift up and swell)."""
    balls = []
    for k in range(n):
        o = ball(base, r0 * (1 + 0.15 * k), m, "Smoke ball", seg=14,
                 scale=(rnd.uniform(0.8, 1.3), rnd.uniform(0.8, 1.3), rnd.uniform(0.7, 1.1)))
        o.visible_shadow = False
        balls.append((o, k, rnd.uniform(0, 6.28)))
    return dict(base=base, balls=balls, n=n, height=height, r0=r0)


def animate_plume(pl, f, t, t0=-100.0, grow=1.0):
    n, h = pl["n"], pl["height"]
    r = pl["r0"] * 3
    for o, k, ph in pl["balls"]:
        u = ((k + t * 0.18) % n) / n                         # each ball rises, then starts again at the bottom
        alive = t > t0 + 0.25 * k
        age = max(0.0, t - t0)
        hh = h * min(1.0, grow * age / 6.0) if t0 > -50 else h
        o.location = pl["base"] + Vector((math.sin(ph + t * 0.3) * 0.15 * r + u * 0.25 * hh, math.cos(ph) * 0.15 * r, u * hh))
        sc = (0.5 + u) * (1.0 if alive else 0.001) * min(1.0, 0.2 + age / 3.0 if t0 > -50 else 1.0)
        o.scale = (sc, sc, sc)
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("scale", frame=f)


def street_props(rnd, origin, burning=True):
    """parked / burnt cars round a point; returns the fire materials."""
    char = toon("Burnt car", (0.07, 0.065, 0.06), 0.02)
    rust = toon("Rust", (0.3, 0.15, 0.08), 0.05)
    glass = toon("Black glass", (0.02, 0.02, 0.03), 0.0)
    tyre = toon("Tyre", (0.03, 0.03, 0.03), 0.0)
    fires = []
    return char, rust, glass, tyre, fires


def car(loc, yaw, body_m, glass, tyre, name="Car", fire=None):
    root = empty(name, loc)
    parts = [box(Vector(loc) + Vector((0, 0, 0.62)), (4.2, 1.75, 0.65), body_m, f"{name} body", bevel=0.12),
             box(Vector(loc) + Vector((-0.2, 0, 1.18)), (2.2, 1.6, 0.55), body_m, f"{name} cabin", bevel=0.12),
             box(Vector(loc) + Vector((-0.2, 0, 1.2)), (2.25, 1.5, 0.42), glass, f"{name} windows")]
    for dx in (-1.35, 1.35):
        for dy in (-0.85, 0.85):
            parts.append(rod(Vector(loc) + Vector((dx, dy - 0.12, 0.34)), Vector(loc) + Vector((dx, dy + 0.12, 0.34)),
                             0.34, tyre, f"{name} wheel", verts=16))
    if fire:
        parts.append(ball(Vector(loc) + Vector((0.8, 0, 1.05)), 0.55, fire, f"{name} flames", scale=(1.2, 1.0, 1.4),
                          seg=12))
    for o in parts:
        parent_keep(o, root)
    root.rotation_euler = (0, 0, D(yaw))
    return root


def stairs_and_basement():
    concrete = toon("Concrete", (0.5, 0.5, 0.48), 0.06)
    dark = toon("Basement wall", (0.4, 0.4, 0.38), 0.05)
    step_m = toon("Stair", (0.58, 0.56, 0.52), 0.08)
    n = 20
    run = (STAIR_X1 - STAIR_X0) / n
    rise = STAIR_H / n
    for k in range(n):
        x = STAIR_X0 + (k + 0.5) * run
        z = STAIR_H - (k + 1) * rise
        box((x, 0, z / 2), (run, 2.0, max(0.02, z)), step_m, "Stair step")
    box((STAIR_X0 - 1.5, 0, STAIR_H - 0.1), (3.0, 2.2, 0.2), concrete, "Stair landing")
    for sy in (-1.1, 1.1):
        box(((STAIR_X0 - 3 + STAIR_X1) / 2, sy, 3.0), (STAIR_X1 - STAIR_X0 + 3, 0.2, 6.0), dark, "Stair wall")
    box(((STAIR_X0 - 3 + STAIR_X1) / 2, 0, 6.1), (STAIR_X1 - STAIR_X0 + 3, 2.4, 0.2), dark, "Stair ceiling")
    box((STAIR_X0 - 3.0, 0, STAIR_H + 1.3), (0.2, 2.2, 2.6), dark, "Lobby wall")
    lob = glow_mat("Lobby light", (0.95, 0.9, 0.8), 1.6)
    box((STAIR_X0 - 2.88, 0, STAIR_H + 1.05), (0.02, 0.95, 2.05), lob, "Lobby doorway")
    rail = toon("Rail", (0.2, 0.2, 0.22), 0.05)
    parent = None
    for sy in (-0.95,):
        rod((STAIR_X0 - 2.5, sy, STAIR_H + 0.95), (STAIR_X0, sy, STAIR_H + 0.95), 0.025, rail, "Rail")
        rod((STAIR_X0, sy, STAIR_H + 0.95), (STAIR_X1, sy, 0.95), 0.025, rail, "Rail")
    # the basement room
    xm = (STAIR_X1 + BX1) / 2
    box((xm, 0, -0.1), (BX1 - STAIR_X1, 6.2, 0.2), concrete, "Basement floor")
    box((xm, 0, 2.7), (BX1 - STAIR_X1, 6.2, 0.2), dark, "Basement ceiling")
    for sy in (-3.1, 3.1):
        box((xm, sy, 1.3), (BX1 - STAIR_X1, 0.2, 2.6), dark, "Basement wall")
    for sy in (-2.05, 2.05):
        box((STAIR_X1 - 0.1, sy, 1.3), (0.2, 1.9, 2.6), dark, "Basement wall W")
    box((STAIR_X1 - 0.1, 0, 4.4), (0.2, 2.2, 3.4), dark, "Stair header")
    # back wall with the back door (y -0.45..0.45)
    for (y, w) in ((-1.8, 2.6), (1.8, 2.6)):
        box((BX1 + 0.1, y, 1.3), (0.2, w, 2.6), dark, "Basement wall E")
    box((BX1 + 0.1, 0, 2.35), (0.2, 1.0, 0.5), dark, "Back door top")
    day = glow_mat("Back door daylight", (1.0, 0.95, 0.85), 3.5)
    box((BX1 + 0.45, 0, 1.05), (0.02, 1.0, 2.1), day, "Back door light")
    hinge = empty("Back door hinge", (BX1 + 0.04, 0.45, 0))
    parent_keep(box((BX1 + 0.04, 0.0, 1.05), (0.06, 0.9, 2.1), toon("Steel door", (0.3, 0.33, 0.35), 0.05),
                    "Back door"), hinge)
    parent_keep(box((BX1 - 0.03, -0.3, 1.0), (0.04, 0.12, 0.04), toon("Chrome", (0.8, 0.8, 0.8), 0.2), "Bar"), hinge)
    hinge.rotation_mode = "XYZ"
    crate = toon("Crate", (0.5, 0.36, 0.2), 0.08)
    for (x, y, s) in ((311.6, -0.6, 0.9), (311.6, 0.45, 0.8), (311.5, 1.4, 0.7), (311.9, 0.0, 0.6),
                      (314.5, -2.5, 0.9), (315.6, -2.4, 0.8), (308.0, 2.6, 0.7), (309.0, -2.6, 0.75)):
        box((x, y, s / 2), (s, s, s), crate, "Crate", bevel=0.02)
    box((311.6, -0.6, 1.08), (0.5, 0.5, 0.36), crate, "Crate top", bevel=0.02)
    pipe = toon("Pipe", (0.3, 0.32, 0.3), 0.05)
    for y in (-2.6, -2.3, 2.5):
        rod((STAIR_X1, y, 2.45), (BX1, y, 2.45), 0.06, pipe, "Pipe")
    cab = toon("Cabinet", (0.35, 0.4, 0.38), 0.06)
    box((314.6, 2.75, 1.0), (1.2, 0.5, 2.0), cab, "Cabinet")
    shelf = toon("Shelf", (0.42, 0.3, 0.2), 0.06)
    for z in (0.5, 1.1, 1.7):
        box((309.5, 2.8, z), (2.2, 0.45, 0.05), shelf, "Shelf")
        for k in range(4):
            box((308.7 + k * 0.5, 2.8, z + 0.15), (0.3, 0.3, 0.25), toon(f"Jar {k}", ((0.7, 0.5, 0.2), (0.6, 0.2, 0.15),
                                                                                    (0.3, 0.5, 0.3), (0.8, 0.75, 0.6))[k],
                                                                         0.1), "Jar")
    # a camping lantern on a crate (the power is cut) + a cold glow from the lobby
    lm = glow_mat("Lantern", (1.0, 0.75, 0.4), 6.0)
    ball((309.0, -2.6, 0.95), 0.1, lm, "Lantern", scale=(1, 1, 1.4), seg=12)
    bpy.ops.object.light_add(type="POINT", location=(309.0, -2.4, 1.25))
    lan = no_cam(bpy.context.object)
    lan.data.energy = 45
    lan.data.color = (1.0, 0.7, 0.4)
    bpy.ops.object.light_add(type="POINT", location=(STAIR_X0 - 1.5, 0, STAIR_H + 2.2))
    top = no_cam(bpy.context.object)
    top.data.energy = 90
    top.data.color = (0.85, 0.9, 1.0)
    bpy.ops.object.light_add(type="POINT", location=(303.0, 0, 3.2))
    mid = no_cam(bpy.context.object)
    mid.data.energy = 30
    mid.data.color = (0.85, 0.9, 1.0)
    return hinge


def alley_and_street(rnd):
    wallc = [(0.62, 0.52, 0.42), (0.55, 0.5, 0.46), (0.7, 0.6, 0.5), (0.5, 0.42, 0.36)]
    ground = toon("Alley ground", (0.36, 0.34, 0.32), 0.06)
    box(((AL_X0 + 520) / 2, 0, -0.06), (520 - AL_X0 + 10, 120, 0.1), ground, "Alley ground")
    asphalt = toon("Asphalt", (0.27, 0.27, 0.28), 0.06)
    box((467, 0, -0.005), (14, 120, 0.02), asphalt, "Main street")
    for y in range(-55, 60, 7):
        box((467, y, 0.01), (0.15, 3.0, 0.01), toon("Road line", (0.85, 0.82, 0.62), 0.25), "Road line")
    winm = toon("Dark window", (0.08, 0.09, 0.11), 0.05)
    # alley walls (y = +-1.7), buildings 7-11 m
    for sy in (-1, 1):
        x = AL_X0 - 1
        while x < AL_X1:
            w = min(rnd.uniform(6, 10), AL_X1 - x)
            h = rnd.uniform(7, 11)
            box((x + w / 2, sy * (1.7 + 5), h / 2), (w, 10, h), toon(f"Alley house {int(x) % 4}",
                                                                      wallc[int(x) % 4], 0.08), "Alley house")
            for k in range(int(w // 2.6)):
                box((x + 1.3 + k * 2.6, sy * 1.66, 4.0), (0.9, 0.1, 1.1), winm, "Alley window")
                if rnd.random() < 0.4:
                    box((x + 1.3 + k * 2.6, sy * 1.5, 2.6), (0.7, 0.4, 0.45), toon("AC unit", (0.85, 0.85, 0.82), 0.1),
                        "AC unit")
            x += w
    box((AL_X0 - 1.1, 0, 5), (0.2, 3.4, 10), toon("Alley end", (0.55, 0.48, 0.4), 0.08), "Alley end wall")
    day = glow_mat("Alley door light", (0.3, 0.28, 0.25), 0.4)
    box((AL_X0 - 0.95, 0, 1.05), (0.04, 0.95, 2.1), toon("Steel door", (0.3, 0.33, 0.35), 0.05), "Alley back door")
    bins = toon("Bin", (0.2, 0.35, 0.25), 0.08)
    for (x, y) in ((432, 1.2), (437.5, -1.25), (449, 1.2), (455, -1.2)):
        box((x, y, 0.6), (0.9, 0.6, 1.2), bins, "Bin", bevel=0.04)
    trash = toon("Trash bag", (0.08, 0.08, 0.09), 0.02)
    for k in range(10):
        ball((rnd.uniform(AL_X0 + 2, AL_X1 - 1), rnd.choice((-1.35, 1.35)), 0.2), rnd.uniform(0.2, 0.32), trash,
             "Trash bag", scale=(1.2, 1, 0.8), seg=10)
    # across the main street + the sides of the alley mouth
    for k in range(9):
        y0 = -60 + k * 14
        h = rnd.uniform(8, 15)
        box((482, y0 + 6, h / 2), (16, 12.5, h), toon(f"Far house {k % 4}", wallc[k % 4], 0.08), "Street house")
        for fl in range(int(h // 3.2)):
            for j in range(4):
                box((473.95, y0 + 1.5 + j * 3, 1.8 + fl * 3.2), (0.1, 1.2, 1.4), winm, "Street window")
    for sy, ys in ((-1, (-60, -1.7)), (1, (1.7, 60))):
        h = 10
        box((452, (ys[0] + ys[1]) / 2, h / 2), (16, abs(ys[1] - ys[0]), h), toon("Corner house", wallc[1], 0.08),
            "Corner house")
    side = toon("Sidewalk", (0.55, 0.53, 0.5), 0.08)
    for x in (459.5, 474.5):
        box((x, 0, 0.06), (1.6, 120, 0.12), side, "Sidewalk")
    # cars, barricades, fires, smoke
    char = toon("Burnt car", (0.07, 0.065, 0.06), 0.02)
    glass = toon("Black glass", (0.02, 0.02, 0.03), 0.0)
    tyre = toon("Tyre", (0.03, 0.03, 0.03), 0.0)
    fire = glow_mat("Car fire", (1.0, 0.45, 0.12), 20.0)
    car(CAR1, 0, char, glass, tyre, "Car 1")
    car((470.0, 14.0, 0), 25, char, glass, tyre, "Car 2", fire)
    car((463.5, -12.0, 0), -10, toon("Old car blue", (0.2, 0.3, 0.45), 0.06), glass, tyre, "Car 3")
    car((469.0, -20.0, 0), 80, char, glass, tyre, "Car 4", fire)
    junk = toon("Barricade", (0.3, 0.28, 0.25), 0.05)
    for y, ox in ((23.0, 0), (-29.0, 1)):
        for k in range(9):
            box((461.5 + k * 1.4 + ox * 0.5, y + rnd.uniform(-0.5, 0.5), 0.5 + 0.3 * (k % 2)),
                (1.3, 0.8, 1.0 + 0.6 * (k % 2)), junk, "Barricade", bevel=0.05)
            if k % 3 == 0:
                rod((461.5 + k * 1.4, y + 0.6, 0.4), (461.5 + k * 1.4, y + 1.0, 0.4), 0.4, tyre, "Barricade tyre")
    smoke = toon("Smoke", (0.1, 0.095, 0.09), 0.02)
    pls = [plume(Vector((470.0, 14.0, 1.5)), 14, 30, smoke, rnd, 0.6),
           plume(Vector((469.0, -20.0, 1.5)), 14, 30, smoke, rnd, 0.6),
           plume(Vector((490.0, 40.0, 10.0)), 10, 50, smoke, rnd, 3.5)]
    debris = toon("Debris", (0.45, 0.42, 0.38), 0.05)
    for k in range(30):
        box((rnd.uniform(459, 475), rnd.uniform(-25, 28), 0.05), (rnd.uniform(0.1, 0.5),) * 2 + (0.1,), debris,
            "Debris")
    return fire, pls


# ================================================================== build
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, N
    scene.frame_step = 2
    rnd = random.Random(11)

    print("build: people", flush=True)
    arian, rez, stranger = make_arian(), make_rezaei(), make_stranger()
    fighters = [make_fighter(i) for i in range(6)]
    rez_gun = rifle("Rezaei rifle", hunting=True)
    attach_rifle(rez, rez_gun, "offer")
    arian_gun = rifle("Arian rifle", hunting=False)
    attach_rifle(arian, arian_gun, "low")
    dropped = rifle("Dropped rifle", hunting=False)          # F0's rifle lying on the street
    show(dropped["parts"], 1, False)
    rez_blood = rez.add(ball((0.11, 0.0, 0.62), 0.08, toon("Blood", (0.45, 0.02, 0.03), 0.05), "blood leg",
                             scale=(1.1, 1.3, 1.0)), rez.p["thighR"])

    print("build: sets", flush=True)
    door_hinge, radio_dial = flat()
    far_plumes = city(rnd)
    expl_m = glow_mat("Explosion", (1.0, 0.42, 0.1), 0.0)
    fireball = ball(EXPLO, 22, expl_m, "Fireball", seg=24)
    fireball.visible_shadow = False
    blast_smoke = plume(EXPLO + Vector((0, 0, 10)), 24, 110, toon("Smoke", (0.1, 0.095, 0.09), 0.02), rnd, 12)
    st_char = toon("Burnt car", (0.07, 0.065, 0.06), 0.02)
    st_glass = toon("Black glass", (0.02, 0.02, 0.03), 0.0)
    st_tyre = toon("Tyre", (0.03, 0.03, 0.03), 0.0)
    st_fire = glow_mat("Street fire", (1.0, 0.45, 0.12), 20.0)
    car((14.0, 9.0, 0), 10, st_char, st_glass, st_tyre, "Street car 1", st_fire)
    car((-6.0, 14.0, 0), -5, toon("Old car red", (0.55, 0.12, 0.1), 0.08), st_glass, st_tyre, "Street car 2")
    car((26.0, 13.5, 0), 0, toon("Old car white", (0.85, 0.85, 0.82), 0.08), st_glass, st_tyre, "Street car 3")
    street_smoke = plume(Vector((14.0, 9.0, 1.5)), 10, 30, toon("Smoke", (0.1, 0.095, 0.09), 0.02), rnd, 1.2)
    back_hinge = stairs_and_basement()
    car_fire, street_plumes = alley_and_street(rnd)
    flashlights = []
    for p, g in fighters[:3]:
        bpy.ops.object.light_add(type="SPOT", location=g["root"].matrix_world.translation + Vector((0, 0.7, 0.05)),
                                 rotation=(D(90), 0, 0))
        sl = no_cam(bpy.context.object)
        sl.data.energy = 0
        sl.data.spot_size = D(28)
        sl.data.spot_blend = 0.4
        sl.data.color = (0.95, 0.95, 1.0)
        parent_keep(sl, g["root"])
        flashlights.append(sl)

    print("build: animation", flush=True)
    cam = make_camera(scene)
    cam.data.lens = 13
    arms = POVArms(cam)
    arms.reach = 1.15
    recolor("POV sleeve", (0.2, 0.22, 0.25))
    recolor("POV cuff", (0.14, 0.15, 0.17))
    phone = phone_in_hand(cam, os.path.join(HERE, "tex", "phone_alert.png"))
    phone.scale = (PHONE_SCALE,) * 3
    pov_gun = rifle("POV rifle", hunting=True)
    parent_local(pov_gun["root"], cam)
    for o in pov_gun["parts"]:
        o.visible_shadow = False

    shots = []                      # (t, shooter, x, y, z)
    shake = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) for _ in range(N + 3)]

    def fire_gun(g, f, t, on, who, pos):
        show([g["flash"]], f, on)
        if on:
            shots.append((round(t, 3), who, round(pos.x, 2), round(pos.y, 2), round(pos.z, 2)))

    def fall(p, f, t, t0, pos, facing, back=False, dur=0.6):
        """after Person.pose(): tip the body over (forward or onto its back) round its feet."""
        u = seg(t, t0, t0 + dur)
        if u <= 0:
            return
        r = p.p["root"]
        r.rotation_euler = (D(80 if back else -86) * u, 0, D(facing))
        r.location = (pos.x, pos.y, pos.z + 0.12 * u)
        r.keyframe_insert("rotation_euler", frame=f)
        r.keyframe_insert("location", frame=f)

    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS
        place = "A" if t < CUT_STAIRS else ("B" if t < CUT_ALLEY else "C")
        stand_fire = 0.0

        # ------------------------------------------------ the blast + smoke + fires (always animated, cheap)
        u = seg(t, T_BOOM, T_BOOM + 0.5)
        fireball.scale = (0.05 + u,) * 3
        fireball.location = EXPLO + Vector((0, 0, 30 * seg(t, T_BOOM, T_BOOM + 8)))
        fireball.keyframe_insert("scale", frame=f)
        fireball.keyframe_insert("location", frame=f)
        key_emit(expl_m, f, 0 if t < T_BOOM else 60 * (1 - seg(t, T_BOOM + 0.3, T_BOOM + 6)) + 6)
        if place == "A":
            animate_plume(blast_smoke, f, t, T_BOOM, grow=1.0)
            for pl in far_plumes:
                animate_plume(pl, f, t)
            animate_plume(street_smoke, f, t)
        else:
            for pl in street_plumes:
                animate_plume(pl, f, t)
        flick = 0.75 + 0.25 * math.sin(t * 23) * math.sin(t * 7.3)
        key_emit(car_fire, f, 20 * flick)
        key_emit(st_fire, f, 20 * flick)
        key_emit(radio_dial, f, 3.0 if at("news1") - 0.5 < t < at("news2", 1) + 1.5 else 0.0)

        # ------------------------------------------------ doors
        door_hinge.rotation_euler = (0, 0, D(-100) * seg(t, T_DOOR, T_DOOR + 0.6))
        door_hinge.keyframe_insert("rotation_euler", frame=f)
        back_hinge.rotation_euler = (0, 0, D(95) * seg(t, T_BDOOR, T_BDOOR + 0.35))
        back_hinge.keyframe_insert("rotation_euler", frame=f)

        # ------------------------------------------------ fighters
        for i, (p, g) in enumerate(fighters):
            flash = False
            fpos = AWAY
            if place == "A":                       # on the street under our window
                if i < 3:
                    keys = [(19.0 + i * 0.4, (-30.0 - 3 * i, 8.0 + 1.2 * i, 0)), (34.0, (25.0 - 2 * i, 9.0 + 1.5 * i, 0))]
                    pos = path(t, keys)
                    mv, yw = moving(t, keys)
                    p.pose(f, t, pos, facing=yw if mv else 270, run=0.9 if mv else 0, run_rate=2.2, lean=-10,
                           talk=False, **ARMS_LOW)
                    flash = 27.0 < t < 30 and (f // 2 + i * 3) % 7 == 0
                else:
                    pos = Vector((20.0 + 2.2 * (i - 3), 15.6 + 0.6 * (i % 2), 0))
                    p.pose(f, t, pos, facing=100 + 10 * i, talk=False, **ARMS_AIM)
                    flash = t > T_BOOM + 8 and (f // 2 + i * 5) % 9 == 0
            elif place == "B" and i < 3 and t > T_ARMED - 0.5:   # down the basement stairs
                x0 = STAIR_X0 - 2.6 + 0.0
                xe = [STAIR_X1 + 0.3, STAIR_X0 + 3.0, STAIR_X0 + 1.2][i]
                ta = T_ARMED + 0.8 * i
                keys = [(ta, (x0, 0.4 - 0.4 * i, 0)), (ta + 2.0, (STAIR_X0 - 0.3, 0.3 - 0.3 * i, 0)),
                        (T_FOUND - 0.4 + 0.5 * i, (xe, 0.2 - 0.3 * i, 0))]
                pos = path(t, keys)
                pos.z = stair_z(pos.x) if pos.x > STAIR_X0 - 0.5 else STAIR_H
                if t < ta:
                    pos = AWAY
                mv, yw = moving(t, keys)
                p.pose(f, t, pos, facing=270 if (mv or t < T_FOUND) else 260, run=0.35 if mv else 0,
                       run_rate=1.2, lean=-4, **ARMS_AIM)
                flash = i == 0 and at("me6") < t < CUT_ALLEY and (f // 2) % 4 == 0
            elif place == "C" and t > T_STREET - 3:              # the street fight
                if i == 0:                         # charges down the street at us; shot by us
                    keys = [(at("me9") - 1.4, (467.6, 24.0, 0)), (T_F0_DOWN, (467.8, 5.4, 0))]
                    pos = path(t, keys)
                    p.pose(f, t, pos, facing=180, run=1.0 if t < T_F0_DOWN else 0, run_rate=2.4, lean=-12,
                           **ARMS_AIM)
                    fall(p, f, t, T_F0_DOWN, pos, 180, back=True, dur=0.5)
                    flash = at("me9") - 0.8 < t < T_F0_DOWN - 0.3 and (f // 2) % 5 == 0
                    if t < at("me9") - 1.4:
                        p.pose(f, t, AWAY, facing=0, talk=False)
                elif i < 4:                        # north barricade
                    pos = Vector((462.5 + 3.2 * i, 22.0, 0))
                    pop = 0.5 + 0.5 * math.sin(t * 1.3 + i * 2)
                    p.pose(f, t, pos, facing=180 + 8 * math.sin(t + i), crouch=0.6 * (1 - pop), talk=False,
                           **ARMS_AIM)
                    flash = pop > 0.6 and (f // 2 + i * 3) % 6 == 0
                else:                              # south barricade
                    pos = Vector((463.0 + 4.0 * (i - 4), -28.0, 0))
                    pop = 0.5 + 0.5 * math.sin(t * 1.1 + i)
                    p.pose(f, t, pos, facing=8 * math.sin(t + i), crouch=0.6 * (1 - pop), talk=False, **ARMS_AIM)
                    flash = pop > 0.6 and (f // 2 + i * 2) % 6 == 0
            else:
                p.pose(f, t, AWAY, facing=0, talk=False)
            if flash:
                bpy.context.view_layer.update()
                fpos = g["root"].matrix_world @ g["tip"]
            fire_gun(g, f, t, flash, f"F{i}", fpos)
        for k, sl in enumerate(flashlights):
            sl.data.energy = 600 if (place == "B" and t > T_ARMED + 0.8 * k) else 0
            sl.data.keyframe_insert("energy", frame=f)
        # F0's rifle: in his hands until he falls, then it slides to Arian's feet, then Arian has it
        gone0 = t >= T_F0_DOWN + 0.1 and place == "C"
        show(fighters[0][1]["parts"][:-1], f, not gone0)
        slide = seg(t, T_F0_DOWN + 0.1, T_F0_DOWN + 0.8)
        dpos = Vector((467.6, 4.7, 0.05)).lerp(Vector((468.7, 0.55, 0.05)), slide)
        dropped["root"].location = dpos
        dropped["root"].rotation_euler = (0, D(90), D(60 + 50 * slide))
        dropped["root"].keyframe_insert("location", frame=f)
        dropped["root"].keyframe_insert("rotation_euler", frame=f)
        show(dropped["parts"][:-1], f, gone0 and t < T_PICK1 - 0.5)
        show([dropped["flash"]], f, False)
        show(arian_gun["parts"][:-1], f, place == "C" and t >= T_PICK1 - 0.5)
        show([arian_gun["flash"]], f, False)

        # ------------------------------------------------ Rezaei
        rez_has = place == "B" and at("rez4") - 0.6 < t < T_RIFLE
        show(rez_gun["parts"][:-1], f, rez_has)
        show([rez_gun["flash"]], f, False)
        show([rez_blood], f, place == "C" and t > T_REZ)
        if place == "A":
            if t > T_KNOCK - 1:
                look_down_hall = win(t, at("n2"), at("n2", 1), 0.5)
                rez.pose(f, t, Vector((7.0, 1.3, AZ)), facing=90 + 70 * look_down_hall, worry=1.6,
                         wave=win(t, at("rez3"), at("rez3", 1), 0.2), look=(0, -5),
                         reach=(60, -10) if t < T_DOOR else None)
            else:
                rez.pose(f, t, AWAY, facing=0, talk=False)
        elif place == "B":
            # leads us down; fetches the rifle from the cabinet; offers it; hides with us; runs for the door
            keys = [(CUT_STAIRS, (STAIR_X0 + 1.6, 0.3, 0)), (CUT_STAIRS + 4.0, (STAIR_X1 + 1.0, 0.4, 0)),
                    (at("rez4") - 1.0, (314.3, 2.1, 0)), (at("rez4") + 0.4, (310.6, 0.5, 0)),
                    (T_HIDE0 + 0.8, (310.6, 0.5, 0)), (T_HIDE1, (312.4, 1.6, 0)), (T_FOUND + 1.6, (312.4, 1.6, 0)),
                    (CUT_ALLEY, (BX1 + 0.5, 0.0, 0))]
            pos = path(t, keys)
            pos.z = stair_z(pos.x) if pos.x < STAIR_X1 else 0.0
            mv, yw = moving(t, keys)
            offer = win(t, at("rez4") + 0.2, T_RIFLE, 0.3)
            hide = win(t, T_HIDE1, T_FOUND + 1.4, 0.4)
            rez.pose(f, t, pos, facing=yw if mv else 90, run=0.5 if mv else 0,
                     run_rate=1.4 + (t > T_BDOOR - 1.5), lean=-6, crouch=0.9 * hide, worry=1.5,
                     reach=(lerp(10, 72, offer), -5) if offer > 0.01 else None,
                     reach2=(lerp(10, 72, offer), 5) if offer > 0.01 else None)
        else:
            # runs behind us down the alley; shot in the leg on the street; dragged behind the car
            keys = [(CUT_ALLEY, (AL_X0 + 0.0, 0.5, 0)), (T_SHOT, (AL_X0 + 14.5, 0.6, 0)),
                    (T_RUN2 + 0.3, (AL_X0 + 15.0, 0.6, 0)), (T_STREET, (AL_X1 + 0.2, 0.4, 0)),
                    (T_REZ, (463.4, 0.3, 0))]
            pos = path(t, keys)
            mv, yw = moving(t, keys)
            if t < T_REZ:
                rez.pose(f, t, pos, facing=yw if mv else 270, run=0.8 if mv else 0, run_rate=2.0, lean=-10,
                         worry=1.8, look=(0, -20) if T_SHOT < t < T_RUN2 else (0, 0))
            else:
                drag = seg(t, T_DRAG0, T_DRAG1)
                lie = Vector((463.4, 0.3, 0)).lerp(Vector((465.1, 1.55, 0)), drag)
                rez.pose(f, t, lie, facing=lerp_yaw(270, 180, drag), sit=seg(t, T_REZ, T_REZ + 0.5), seat_h=0.15,
                         lean=0, worry=2.2, look=(0, 10), reach=(lerp(30, 95, win(t, at("me10"), T_DRAG1, 0.3)), 10),
                         reach2=(30, 20))
                fall(rez, f, t, T_REZ + 0.3, lie, lerp_yaw(270, 180, drag), back=True, dur=0.5) \
                    if drag < 0.98 else None
                if drag >= 0.98:                   # sits against the car
                    pass

        # ------------------------------------------------ Arian
        if place == "A":
            keys = [(0.3, (0.8, 1.6, AZ)), (1.3, (2.1, 2.55, AZ)), (at("arian2") - 0.3, (2.1, 2.55, AZ)),
                    (at("arian2") + 0.8, (2.6, 3.85, AZ)), (at("me2") + 0.6, (2.6, 3.85, AZ)),
                    (at("me2", 1), (2.3, 3.2, AZ)), (at("arian3") - 0.5, (2.2, 3.4, AZ)),
                    (T_DOOR + 1.5, (2.2, 3.4, AZ)), (CUT_STAIRS, (4.6, 2.1, AZ))]
            pos = path(t, keys)
            mv, yw = moving(t, keys)
            at_win = at("arian2") + 0.8 < t < at("me2") + 0.6
            lean_out = win(t, at("me2") - 1.2, at("me2") + 0.4, 0.4)
            scared = win(t, at("arian3") - 0.5, T_DOOR + 1.0, 0.5)
            if mv:
                fac = yw
            elif t < at("arian2"):
                fac = 180 + 30 * win(t, T_BOOM, at("arian2"), 0.3)
            elif at_win:
                fac = lerp_yaw(0, 200, win(t, at("news1"), at("news2", 1), 0.6))
            elif t < T_KNOCK:
                fac = 200
            else:
                fac = lerp_yaw(200, 270, seg(t, T_KNOCK, T_KNOCK + 0.6))
            arian.pose(f, t, pos, facing=fac, run=0.6 if mv else 0, run_rate=2.0, lean=-8 - 30 * lean_out,
                       crouch=0.7 * scared, hug=0.5 * scared, worry=1.4 + scared,
                       reach=(85, -20) if (win(t, at("arian1"), at("arian1", 1), 0.2) > 0.5 or
                                           win(t, at("arian2"), at("arian2", 1) + 0.4, 0.2) > 0.5) else None,
                       look=(0, 10 if at_win else 0))
        elif place == "B":
            keys = [(CUT_STAIRS, (STAIR_X0 + 0.8, -0.3, 0)), (CUT_STAIRS + 4.3, (STAIR_X1 + 0.6, -0.4, 0)),
                    (at("rez4") - 0.5, (309.2, -1.2, 0)), (T_HIDE0 + 0.5, (309.2, -1.2, 0)),
                    (T_HIDE1, (312.5, 0.55, 0)), (T_FOUND + 1.2, (312.5, 0.55, 0)), (CUT_ALLEY - 0.4, (BX1 + 0.4, 0.3, 0))]
            pos = path(t, keys)
            pos.z = stair_z(pos.x) if pos.x < STAIR_X1 else 0.0
            mv, yw = moving(t, keys)
            hide = win(t, T_HIDE1, T_FOUND + 1.0, 0.4)
            arian.pose(f, t, pos, facing=yw if mv else (300 if t < T_HIDE1 else 80), run=0.5 if mv else 0,
                       run_rate=1.6 + (t > T_BDOOR - 1.5), crouch=0.9 * hide, hug=0.4 * hide, worry=2.0,
                       look=(30 if hide > 0.5 else 0, 0))
        else:
            keys = [(CUT_ALLEY, (AL_X0 + 0.7, -0.6, 0)), (T_SHOT, (AL_X0 + 15.2, -0.6, 0)),
                    (at("arian5") + 0.4, (AL_X0 + 17.4, -0.7, 0)), (T_RUN2 + 0.3, (AL_X0 + 17.4, -0.7, 0)),
                    (T_STREET - 0.2, (AL_X1 + 0.8, -0.4, 0)), (T_COVER - 0.1, (468.3, 1.1, 0))]
            pos = path(t, keys)
            mv, yw = moving(t, keys)
            pick = win(t, T_PICK0, T_PICK1, 0.4)
            rise = seg(t, at("arian6") - 0.2, at("arian6") + 1.2)
            cover = seg(t, T_COVER - 0.2, T_COVER + 0.4) * (1 - 0.55 * rise)
            if mv:
                fac = yw
            elif t < T_COVER:
                fac = 90
            elif t < T_PICK0:
                fac = lerp_yaw(0, 150, win(t, at("me10"), at("rez6", 1), 0.5))
            else:
                fac = lerp_yaw(150, 115, rise) + lerp(0, -105, win(t, at("arian7") + 0.6, at("n4") - 0.5, 0.6))
            armed = t >= T_PICK1 - 0.5
            arian.pose(f, t, pos, facing=fac, run=1.0 if mv else 0, run_rate=2.3, lean=-10,
                       crouch=max(0.95 * cover, 1.0 * pick), worry=lerp(2.0, 0.6, rise),
                       look=(0, lerp(0, -45, pick)) if not armed else (0, 4),
                       reach=((lerp(10, 40, pick), -10) if not armed else ARMS_LOW["reach"]),
                       reach2=((lerp(10, 40, pick), 10) if not armed else ARMS_LOW["reach2"]))

        # ------------------------------------------------ the stranger in the alley
        if place == "C" and t < T_STREET + 2:
            keys = [(CUT_ALLEY, (AL_X0 + 1.4, 0.75, 0)), (T_SHOT, (AL_X0 + 16.6, 0.75, 0))]
            pos = path(t, keys) if t < T_SHOT else Vector((AL_X0 + 16.6 + 1.0 * seg(t, T_SHOT, T_SHOT + 0.5), 0.75, 0))
            point = win(t, at("str1"), at("str1", 1), 0.3)
            stranger.pose(f, t, pos, facing=270 + 18 * point, run=0.8 if t < T_SHOT + 0.5 else 0, run_rate=2.0,
                          lean=-10, worry=1.6, reach=(95, -10) if point > 0.5 else None,
                          look=(25 * point, 0))
            fall(stranger, f, t, T_SHOT + 0.1, pos, 270, back=False, dur=0.55)
            show([stranger.blood], f, t > T_SHOT)
        else:
            stranger.pose(f, t, AWAY, facing=0, talk=False)
            show([stranger.blood], f, False)

        # ------------------------------------------------ camera (my eyes)
        if place == "A":
            sofa = Vector((3.0, 1.0, AZ + 1.15))
            win_eye = Vector((3.35, 3.8, AZ + 1.62))
            keys = [(0, sofa), (T_PHONE_DOWN + 0.3, sofa), (at("arian2") + 0.2, Vector((3.0, 2.6, AZ + 1.62))),
                    (at("arian2") + 1.2, win_eye), (at("news1") - 0.3, win_eye),
                    (at("news1") + 0.6, Vector((4.4, 3.4, AZ + 1.6))), (at("news2", 1) - 1.5, Vector((4.4, 3.4, AZ + 1.6))),
                    (at("news2", 1) - 0.2, win_eye), (at("me3") + 0.2, Vector((3.6, 4.45, AZ + 1.45))),
                    (at("arian3") - 0.3, Vector((3.6, 3.7, AZ + 1.4))), (T_KNOCK + 0.6, Vector((3.6, 3.7, AZ + 1.5))),
                    (T_DOOR - 0.3, Vector((5.2, 1.3, AZ + 1.62))), (CUT_STAIRS, Vector((5.3, 1.3, AZ + 1.62)))]
            pos = path(t, keys)
            arian_head = arian.p["root"].location + Vector((0, 0, 1.35))
            phone_v = Vector((3.05, 1.6, AZ + 0.7))
            tgt_list = [  # (t0, t1, target)
                (-1, T_BOOM + 0.25, phone_v),
                (T_BOOM + 0.25, at("arian2"), EXPLO + Vector((0, 0, 30))),
                (at("arian2"), at("arian2", 1) + 0.6, arian_head + Vector((0, 0, -0.1))),
                (at("arian2", 1) + 0.6, at("news1") + 0.2, EXPLO + Vector((0, 0, 35 * seg(t, T_BOOM, T_BOOM + 9)))),
                (at("news1") + 0.2, at("news1", 1) + 0.6, Vector((5.2, 3.9, AZ + 0.95))),
                (at("news1", 1) + 0.6, at("news2", 1) - 0.8, Vector((-60, 150, 10))),
                (at("news2", 1) - 0.8, at("me2", 1) + 0.3, arian_head),
                (at("me2", 1) + 0.3, at("arian3") - 0.2, Vector((6.0, 10.0, 0.0))),
                (at("arian3") - 0.2, T_KNOCK + 0.2, arian_head),
                (T_KNOCK + 0.2, CUT_STAIRS + 1, Vector((7.0, 1.3, AZ + 1.45))),
            ]
        elif place == "B":
            keys = [(CUT_STAIRS, Vector((STAIR_X0 - 0.4, 0.0, 0))), (CUT_STAIRS + 4.6, Vector((STAIR_X1 + 0.2, -0.1, 0))),
                    (at("rez4") - 0.3, Vector((309.4, -0.1, 0))), (T_HIDE0, Vector((309.4, -0.1, 0))),
                    (T_HIDE1 - 0.2, Vector((312.4, -0.4, 0))), (T_FOUND + 1.6, Vector((312.4, -0.4, 0))),
                    (CUT_ALLEY, Vector((BX1 + 0.4, 0.0, 0)))]
            pos = path(t, keys)
            hide = win(t, T_HIDE1 - 0.2, T_FOUND + 1.5, 0.4)
            pos.z = (stair_z(pos.x) if pos.x < STAIR_X1 else 0.0) + 1.62 - 0.75 * hide + 0.55 * win(t, at("me5", 1) + 0.2, at("me6"), 0.4)
            rez_head = rez.p["root"].location + Vector((0, 0, 1.5))
            stair_top = Vector((STAIR_X0 - 1.0, 0, STAIR_H + 1.3))
            tgt_list = [
                (-1, at("rez4") - 1.2, Vector((pos.x + 4, 0.2, pos.z - 1.4))),
                (at("rez4") - 1.2, at("rez4") + 1.6, rez_head),
                (at("rez4") + 1.6, T_RIFLE + 0.2, rez_head + Vector((0, 0, -0.5))),
                (T_RIFLE + 0.2, at("me4", 1) + 0.2, pos + Vector((1.0, 0.1, -0.6))),
                (at("me4", 1) + 0.2, T_HIDE1 - 0.3, stair_top),
                (T_HIDE1 - 0.3, at("arian4") - 0.1, stair_top + Vector((2, 0, -1.6))),
                (at("arian4") - 0.1, at("me5", 1) - 0.1, arian.p["root"].location + Vector((0, 0, 0.9))),
                (at("me5", 1) - 0.1, at("me6") - 0.1, fighters[0][0].p["root"].location + Vector((0, 0, 1.5))),
                (at("me6") - 0.1, CUT_ALLEY + 1, Vector((BX1 + 3, 0.0, 1.4))),
            ]
        else:
            keys = [(CUT_ALLEY, Vector((AL_X0 + 0.6, 0.0, 0))), (T_SHOT, Vector((AL_X0 + 16.0, -0.05, 0))),
                    (T_SHOT + 0.5, Vector((AL_X0 + 16.6, -0.05, 0))), (T_RUN2, Vector((AL_X0 + 16.9, -0.1, 0))),
                    (T_STREET, Vector((AL_X1 + 0.5, 0.0, 0))), (T_COVER, Vector((466.6, 1.1, 0))),
                    (T_DRAG0 - 0.6, Vector((466.6, 1.1, 0))), (T_DRAG1, Vector((466.2, 1.0, 0))),
                    (T_PICK0, Vector((466.6, 1.0, 0)))]
            pos = path(t, keys)
            mv, _ = moving(t, keys)
            crouch_c = seg(t, T_COVER - 0.3, T_COVER + 0.2)
            stand_fire = win(t, at("me9") - 0.1, at("me9", 1) + 0.15, 0.35)
            low = crouch_c * (1 - stand_fire) * (1 - seg(t, at("n5") - 0.5, at("n5") + 0.8))
            pos.z = 1.62 - 0.72 * low + 0.05 * abs(math.sin(t * 9)) * mv
            stranger_body = stranger.p["root"].location + Vector((0.6, 0, 0.25))
            rez_head = rez.p["root"].location + Vector((0, 0, 0.6))
            arian_head = arian.p["root"].location + Vector((0, 0, 0.55 + 0.6 * seg(t, at("arian6"), at("arian6") + 1)))
            tgt_list = [
                (-1, at("str1") + 0.3, pos + Vector((10, 0, -0.3))),
                (at("str1") + 0.3, T_SHOT - 0.1, stranger.p["root"].location + Vector((0.3, 0, 1.5))),
                (T_SHOT - 0.1, at("arian5"), stranger_body + Vector((1.0, 0, 0.5))),
                (at("arian5"), at("arian5", 1) + 0.2, arian.p["root"].location + Vector((0, 0, 1.45))),
                (at("arian5", 1) + 0.2, at("n3", 1), stranger_body),
                (at("n3", 1), T_RUN2 + 0.4, Vector((AL_X1 + 6, 4.0, 2.5))),
                (T_RUN2 + 0.4, T_STREET + 0.2, Vector((AL_X1 + 8, 0.0, 1.5))),
                (T_STREET + 0.2, T_REZ + 0.1, Vector((475.0, 8.0, 1.6))),
                (T_REZ + 0.1, at("rez5", 1) + 0.6, rez.p["root"].location + Vector((0, 0, 0.6))),
                (at("rez5", 1) + 0.6, at("me9") - 0.2, Vector((467.0, 12.0, 1.3))),
                (at("me9") - 0.2, at("me9", 1) + 0.3, fighters[0][0].p["root"].location + Vector((0, 0, 1.0))),
                (at("me9", 1) + 0.3, at("rez6", 1) + 0.2, rez_head),
                (at("rez6", 1) + 0.2, T_PICK1, Vector((468.65, 0.55, 0.1))),
                (T_PICK1, at("n4"), arian_head),
                (at("n4"), at("n5"), arian_head + Vector((0, 0, -0.35))),
                (at("n5"), END + 2, Vector((467.0, 40.0, 4.0))),
            ]
        yaw, pitch = 0.0, 0.0
        first = True
        for a, b, tgt in tgt_list:
            k = 1.0 if first else win(t, a, b, 0.45)
            if first:
                k = 1.0
                first = False
            if k <= 0:
                continue
            y_, p_ = look(pos, tgt)
            yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
        amp = 0.05 + 1.6 * win(t, T_BOOM, T_BOOM + 0.6, 0.05) + 0.35 * win(t, T_KNOCK, T_DOOR, 0.1) \
            + (0.35 if place == "C" and (T_SHOT - 0.3 < t < T_SHOT + 0.8) else 0) \
            + (0.25 if place == "C" and t > T_STREET - 1 and t < T_COVER else 0) \
            + 0.1 * (place == "C" and t > T_COVER)
        recoil = max([seg(t, s, s + 0.04) * (1 - seg(t, s + 0.06, s + 0.35)) for s in POV_SHOTS])
        sx_, sy_, sz_ = shake[f]
        cam.location = pos
        cam.rotation_euler = (D(90 + pitch + sx_ * amp + 4 * recoil), D(sy_ * amp * 0.6), D(yaw + sz_ * amp))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)

        # ------------------------------------------------ what is in my hands
        phone_on = t < T_PHONE_DOWN
        phone.scale = (PHONE_SCALE,) * 3 if phone_on else (0.001,) * 3
        phone.keyframe_insert("scale", frame=f)
        has_gun = T_RIFLE <= t
        show(pov_gun["parts"][:-1], f, has_gun)
        g = pov_gun["root"]
        if has_gun:
            if t < at("me4", 1) + 0.2:                            # looking the rifle over
                loc, rot = (0.02, -0.2, -0.46), (8, 55, -12)
            elif place == "C" and stand_fire > 0.5:               # aiming over the car
                loc, rot = (0.06, -0.17, -0.36), (1.5, 3.0, 0)
            else:                                                 # low ready
                loc, rot = (0.17, -0.3, -0.42), (-16, 14, -8)
            if place == "C" and win(t, at("me10"), T_DRAG1, 0.3) > 0.5:
                loc, rot = (0.24, -0.38, -0.38), (-35, 20, -15)
            g.location = Vector(loc) + Vector((0, 0, 0.05 * recoil))
            g.rotation_euler = (D(-90 + rot[0] + 5 * recoil), D(rot[1]), D(rot[2]))
            g.keyframe_insert("location", frame=f)
            g.keyframe_insert("rotation_euler", frame=f)
            M = Matrix.Translation(g.location) @ g.rotation_euler.to_matrix().to_4x4()
            grip = M @ Vector((0.0, -0.05, -0.1))
            fore = M @ Vector((0.0, 0.36, -0.05))
        on_shot = any(abs(t - s) < 0.02 for s in POV_SHOTS)
        if on_shot:
            bpy.context.view_layer.update()
        fire_gun(pov_gun, f, t, on_shot, "POV", cam.matrix_world.translation if on_shot else AWAY)
        if phone_on:
            arms.set(f, "R", phone_palm())
            arms.set(f, "L", (-0.3, -0.62, -0.4))
        elif has_gun:
            arms.set(f, "R", grip)
            if place == "C" and win(t, at("me10"), T_DRAG1, 0.3) > 0.5:
                arms.set(f, "L", (-0.15, -0.35, -0.85))           # reaching for Rezaei's hand
            else:
                arms.set(f, "L", fore)
        elif place == "A" and win(t, at("me2") - 0.2, at("me2", 1), 0.2) > 0.5:
            arms.set(f, "L", (-0.1, -0.1, -0.8))                  # pulling Arian back from the window
            arms.set(f, "R", (0.3, -0.55, -0.45))
        elif place == "A" and win(t, T_DOOR - 0.6, T_DOOR + 0.3, 0.2) > 0.5:
            arms.set(f, "R", (0.15, -0.25, -0.75))                # opening the door
            arms.set(f, "L", (-0.3, -0.6, -0.45))
        elif place == "B" and win(t, at("rez4") + 1.0, T_RIFLE, 0.2) > 0.5:
            arms.set(f, "R", (0.15, -0.3, -0.75))                 # taking the rifle
            arms.set(f, "L", (-0.15, -0.3, -0.75))
        else:
            arms.set(f, "R", (0.3, -0.62, -0.42))
            arms.set(f, "L", (-0.3, -0.62, -0.42))

    # ---------------- daylight through smoke
    bpy.ops.object.light_add(type="SUN", rotation=(D(50), D(10), D(-35)))
    sun = bpy.context.object
    sun.data.angle = D(8)
    sun.data.color = (1.0, 0.82, 0.62)
    for f, e in ((1, 3.2), (int(T_BOOM * FPS) - 1, 3.2), (int(T_BOOM * FPS) + 1, 9.0), (int((T_BOOM + 1.2) * FPS), 2.6),
                 (N, 2.6)):
        sun.data.energy = e
        sun.data.keyframe_insert("energy", frame=f)
    HAZE = (0.58, 0.5, 0.44)
    setup_render(scene, samples=int(os.environ.get("SAMPLES", "12")), res=(540, 960), sky=HAZE, sky_strength=0.9)
    scene.cycles.max_bounces = 3
    scene.cycles.transparent_max_bounces = 16
    fog_m = bpy.data.materials.new("Haze veil")
    fog_m.use_nodes = True
    nt = fog_m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mxs = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(tr.outputs[0], mxs.inputs[1])
    nt.links.new(em.outputs[0], mxs.inputs[2])
    nt.links.new(mxs.outputs[0], out.inputs["Surface"])
    mxs.inputs[0].default_value = 0.07
    em.inputs["Color"].default_value = (*HAZE, 1)
    em.inputs["Strength"].default_value = 0.8
    for k in range(10):
        d = 12.0 + k * 14.0
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -d))
        v = bpy.context.object
        v.scale = (d * 2.2, d * 3.6, 1)
        v.name = "Haze veil"
        v.data.materials.append(fog_m)
        v.visible_shadow = False
        v.visible_diffuse = False
        v.visible_glossy = False
        parent_local(v, cam)
    shots.sort()
    with open(os.path.join(HERE, "shots.json"), "w") as fh:
        json.dump(dict(shots=shots, boom=T_BOOM, knock=T_KNOCK, door=T_DOOR, back_door=T_BDOOR, shot=T_SHOT,
                       rez=T_REZ, f0_down=T_F0_DOWN, pov=POV_SHOTS, cut_stairs=CUT_STAIRS, cut_alley=CUT_ALLEY,
                       street=T_STREET, rifle=T_RIFLE, pick=[T_PICK0, T_PICK1], drag=[T_DRAG0, T_DRAG1],
                       armed=T_ARMED, found=T_FOUND, phone_down=T_PHONE_DOWN), fh, indent=1)
    scene.frame_set(1)
    return scene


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
