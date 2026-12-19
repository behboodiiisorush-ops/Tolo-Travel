"""
«صدای طبقه‌ی بالا» — vertical POV short, Iran (a Tehran apartment block), ~2 minutes.

1  night 1: I lie in bed staring at the ceiling; «آخ... اوخ...» from upstairs, the pendant lamp sways with every
   thump.  My phone: 00:13.  «What kind of couple ARE they?» — the pillow over my head.
2  night 3: I sit up, the bedside lamp on.  «One more... pull harder?» «No! wait... AAAH!»  Enough.  I go up.
3  the stairwell: the timer light clicks off half way, I find the glowing button; I rehearse «politely...»;
   «واحد ۴», slippers on the shoe rack; I knock.  Nasrin opens, a strip of tape in her hand.
4  she steps aside: Majid on the sofa in a vest and shorts, hairy legs on a پشتی, white wax strips and blue physio
   tape all over them, a wax heater steaming.  «Waxing?!»  Since the accident he can't feel his legs; the physio
   tape must stick on smooth skin.  «Since you're here — you pull this one!»  I rip it: «AAAAAH!» ... «I felt it!»
5  Nasrin cries; Majid wants to stand: we lift him to the walker; one step.  «Shout louder from now on!»
6  next night: «آخ... اوخ...» through the ceiling — and I smile.

    ../cast/bpy.sh scene.py --still 30,700        -> test/u_XXXX.png
    ../cast/bpy.sh scene.py --save                -> scene.blend (render.py / chain.sh)
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pcommon import *  # noqa: F401,F403,E402
from pcommon import REST  # noqa: E402
from captions import END, KEY_OF  # noqa: E402

random.seed(11)
TEX = os.path.join(HERE, "textures")
N = int(round(END * FPS))
AWAY = Vector((0, -500, -50))
UP = 3.0                                   # floor of the upstairs flat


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
    if t <= keys[0][0]:
        return keys[0][1].copy()
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t < t1:
            return p0.lerp(p1, ease((t - t0) / max(1e-6, t1 - t0)))
    return keys[-1][1].copy()


def moving(t, keys):
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t0 <= t < t1 and (p1 - p0).length > 0.05:
            return (p1 - p0)
    return None


def rel_look(root, facing, eye_z, target):
    """head (yaw, pitch) relative to the body for a person at root facing `facing` looking at target"""
    y, p = look(Vector((root.x, root.y, root.z + eye_z)), target)
    return max(-70, min(70, ((y - facing + 180) % 360) - 180)), max(-40, min(40, p))


# ================================================================== story beats
T_N1 = 0.0
T_PHONE = at("me1") - 0.6
T_PILLOW = at("me2") + 1.4
T_DIP = at("me2", 1) + 0.5            # black dip -> «شب سوم» (post)
T_N3 = T_DIP + 2.0                    # night 3: sitting up, the bedside lamp on
T_UP = at("me3") + 0.7                # out of bed
T_CUT1 = at("me3", 1) + 1.7           # -> the stairwell
T_LOFF = T_CUT1 + 1.7                 # the timer light clicks off
T_LON = T_LOFF + 1.3                  # I press the button
T_TOP = at("me4", 1) + 0.5            # at the door
T_KNOCK = T_TOP + 0.3
T_OPEN = at("n3") - 0.9               # the door opens
T_ASIDE = at("me5", 1) + 0.15         # Nasrin steps aside: Majid
T_ENTER = at("m4") + 0.4
T_NKNEEL = T_ENTER + 3.0
T_KNEEL = at("me7") - 0.1             # I kneel by his legs
T_RIP = at("m5") - 0.15               # I rip the strip
T_LIFT = at("m7", 1) + 0.2            # we lift him
T_STOOD = T_LIFT + 3.2
T_STEP = T_STOOD + 2.0                # one step with the walker
T_CUT2 = at("me9", 1) + 0.8           # -> the bedroom, next night
THUMPS = [at("m1") + 0.05, at("m1") + 1.05, at("m1") + 2.0, at("m1") + 2.4, at("m2") + 0.3, at("m2", 1) - 0.4,
          at("m3", 1) - 0.6, at("m9") + 0.05, at("m9") + 1.0]


def scene_of(t):
    if t < T_CUT1:
        return "bed1" if t < T_DIP + 0.9 else "bed3"
    if t < T_CUT2:
        return "stairs" if t < T_ASIDE + 1.2 else "living"
    return "bed4"


# ================================================================== materials / helpers

_img = {}


def img_mat(name, png, emit=0.0, rough=0.7, scale=None):
    key = (name, png, emit)
    if key in _img:
        return _img[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(TEX, png), check_existing=True)
    if scale:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale[0], scale[1], 1)
        nt.links.new(tc.outputs["UV"], mp.inputs[0])
        nt.links.new(mp.outputs[0], tx.inputs[0])
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = rough
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
    if emit:
        nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value = emit
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    _img[key] = m
    return m


def plane(loc, w, h, m, name, rot=(D(90), 0, 0)):
    """an upright picture plane facing -Y (before rot[2]); UVs fill the plane"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, name)


def cyl(loc, r, depth, m, name, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    return finish(bpy.context.object, m, name, True)


def wall_x(x, y0, y1, z0, z1, m, holes=(), th=0.12, name="wall"):
    """a wall in the plane x=const from y0..y1, z0..z1 with rectangular holes [(ya, yb, za, zb)]"""
    cuts = sorted(holes)
    ys = [y0] + [v for h in cuts for v in (h[0], h[1])] + [y1]
    for k in range(0, len(ys), 2):
        if ys[k + 1] - ys[k] > 0.01:
            box((x, (ys[k] + ys[k + 1]) / 2, (z0 + z1) / 2), (th, ys[k + 1] - ys[k], z1 - z0), m, name)
    for ya, yb, za, zb in cuts:
        if za > z0:
            box((x, (ya + yb) / 2, (z0 + za) / 2), (th, yb - ya, za - z0), m, name)
        if zb < z1:
            box((x, (ya + yb) / 2, (zb + z1) / 2), (th, yb - ya, z1 - zb), m, name)


def wall_y(y, x0, x1, z0, z1, m, holes=(), th=0.12, name="wall"):
    cuts = sorted(holes)
    xs = [x0] + [v for h in cuts for v in (h[0], h[1])] + [x1]
    for k in range(0, len(xs), 2):
        if xs[k + 1] - xs[k] > 0.01:
            box(((xs[k] + xs[k + 1]) / 2, y, (z0 + z1) / 2), (xs[k + 1] - xs[k], th, z1 - z0), m, name)
    for xa, xb, za, zb in cuts:
        if za > z0:
            box(((xa + xb) / 2, y, (z0 + za) / 2), (xb - xa, th, za - z0), m, name)
        if zb < z1:
            box(((xa + xb) / 2, y, (zb + z1) / 2), (xb - xa, th, z1 - zb), m, name)


def light(kind, loc, energy, color, size=0.3, rot=(0, 0, 0), name="Light"):
    bpy.ops.object.light_add(type=kind, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.energy = energy
    o.data.color = color
    if kind == "AREA":
        o.data.size = size
    else:
        o.data.shadow_soft_size = size
    o.visible_camera = False
    return o


def key_energy(o, f, e):
    o.data.energy = e
    o.data.keyframe_insert("energy", frame=f)


def door_leaf(hinge, w, h, m, name, handle_side=1, face=-1):
    """a door hinged at `hinge` (bottom corner), lying along +X from it; returns the pivot empty (rotate Z)"""
    piv = empty(f"{name} hinge", tuple(hinge))
    hz = Vector(hinge)
    leaf = box(hz + Vector((w / 2, 0, h / 2)), (w, 0.045, h), m, f"{name} leaf", bevel=0.01)
    parent_keep(leaf, piv)
    for k in range(2):                                  # two raised panels
        pn = box(hz + Vector((w / 2, face * 0.03, 0.55 + k * 0.95)), (w * 0.7, 0.02, 0.75), m, f"{name} panel",
                 bevel=0.01)
        parent_keep(pn, piv)
    brass = toon("Brass", (0.85, 0.65, 0.25), 0.3)
    for sgn in (-1, 1):
        kn = box(hz + Vector((w - 0.09, sgn * 0.06, 1.0)), (0.12, 0.03, 0.03), brass, f"{name} handle", bevel=0.008)
        parent_keep(kn, piv)
    piv.rotation_mode = "XYZ"
    return piv


# ================================================================== the bedroom (night)

def bedroom():
    wallm = toon("Bedroom wall", (0.82, 0.78, 0.68), 0.05)
    floor = toon("Parquet", (0.55, 0.38, 0.22), 0.05)
    ceil = toon("Ceiling", (0.9, 0.9, 0.88), 0.05)
    wood = toon("Bed wood", (0.38, 0.24, 0.13), 0.05)
    X0, X1, Y0, Y1, H = -1.8, 1.8, -2.2, 2.2, 2.75
    box((0, 0, -0.05), (3.8, 4.6, 0.1), floor, "bedroom floor")
    box((0, 0, H + 0.05), (3.8, 4.6, 0.1), ceil, "bedroom ceiling")
    wall_x(X0, Y0, Y1, 0, H, wallm, holes=[(-1.2, 0.2, 0.9, 2.2)])
    wall_x(X1, Y0, Y1, 0, H, wallm)
    wall_y(Y0, X0, X1, 0, H, wallm)
    wall_y(Y1, X0, X1, 0, H, wallm, holes=[(0.45, 1.35, 0, 2.1)])
    # window: frame, glass, curtains, the city
    alu = toon("Window frame", (0.85, 0.85, 0.85), 0.1)
    for z in (0.9, 2.2):
        box((X0 + 0.02, -0.5, z), (0.1, 1.45, 0.06), alu, "window frame")
    for y in (-1.2, -0.5, 0.2):
        box((X0 + 0.02, y, 1.55), (0.1, 0.06, 1.35), alu, "window frame")
    plane((-12, -0.5, 1.6), 22, 11, img_mat("City night", "city.png", emit=1.2), "city", rot=(D(90), 0, D(-90)))
    curt = toon("Curtain", (0.55, 0.42, 0.62), 0.05)
    for y, w in ((-1.45, 0.45), (0.55, 0.45)):
        for k in range(4):
            cyl((X0 + 0.15, y - w / 2 + k * w / 4 + 0.05, 1.3), 0.07, 2.6, curt, "curtain fold")
    box((X0 + 0.12, -0.5, 2.62), (0.05, 2.8, 0.04), alu, "curtain rail")
    # bed: frame, mattress, sheet, pillow, blanket (a lump where my legs are)
    box((1.05, -1.2, 0.2), (1.1, 2.1, 0.3), wood, "bed frame", bevel=0.02)
    box((1.05, -2.15, 0.6), (1.1, 0.08, 0.9), wood, "headboard", bevel=0.03)
    box((1.05, -1.2, 0.45), (1.02, 2.0, 0.2), toon("Sheet", (0.92, 0.9, 0.86), 0.1), "mattress", bevel=0.05)
    ball((1.05, -1.85, 0.6), 0.25, toon("Pillow", (0.95, 0.94, 0.9), 0.15), "pillow", scale=(1.7, 0.9, 0.45))
    blanket = img_mat("Blanket", "blanket.png", rough=0.9)
    bl = box((1.05, -0.75, 0.58), (1.08, 1.3, 0.12), blanket, "blanket", bevel=0.05)
    lump = ball((1.05, -0.6, 0.62), 0.3, blanket, "blanket lump", scale=(1.3, 2.0, 0.45))
    # nightstand + lamp, glass of water, phone charger
    box((0.25, -1.9, 0.27), (0.45, 0.4, 0.54), wood, "nightstand", bevel=0.02)
    cyl((0.25, -1.95, 0.6), 0.06, 0.12, toon("Lamp base", (0.7, 0.6, 0.45)), "lamp base")
    bpy.ops.mesh.primitive_cone_add(radius1=0.15, radius2=0.09, depth=0.18, location=(0.25, -1.95, 0.76), vertices=24)
    finish(bpy.context.object, toon("Lamp shade", (0.95, 0.88, 0.7), 0.3), "lamp shade", True)
    cyl((0.12, -1.8, 0.6), 0.03, 0.12, glass_mat(), "water glass")
    # wardrobe, desk + chair, a rug, the door
    box((-1.2, 1.9, 1.05), (1.1, 0.55, 2.1), toon("Wardrobe", (0.62, 0.5, 0.36), 0.05), "wardrobe", bevel=0.02)
    box((-1.5, 0.9, 0.74), (0.55, 1.0, 0.05), wood, "desk top")
    box((-1.5, 0.9, 0.37), (0.5, 0.05, 0.7), wood, "desk leg")
    box((-1.45, 0.9, 0.8), (0.3, 0.38, 0.02), toon("Laptop", (0.2, 0.2, 0.22)), "laptop")
    box((0.0, 0.3, 0.005), (1.6, 2.0, 0.01), toon("Bedroom rug", (0.45, 0.2, 0.18), 0.05), "rug")
    plane((-0.2, 2.13, 1.6), 0.55, 0.75, img_mat("Calendar", "calendar.png"), "calendar", rot=(D(90), 0, D(180)))
    door = door_leaf((0.45, 2.2, 0), 0.9, 2.08, toon("Door wood", (0.5, 0.33, 0.18), 0.05), "Bedroom door", face=-1)
    # the pendant lamp (sways with every thump from upstairs)
    piv = empty("Pendant pivot", (0.55, -0.9, H))
    cord = rod((0.55, -0.9, H), (0.55, -0.9, H - 0.45), 0.008, toon("Cord", (0.1, 0.1, 0.1)), "pendant cord")
    bpy.ops.mesh.primitive_cone_add(radius1=0.22, radius2=0.05, depth=0.2, location=(0.55, -0.9, H - 0.52),
                                    vertices=32)
    shade = finish(bpy.context.object, toon("Pendant shade", (0.85, 0.82, 0.75), 0.15), "pendant shade", True)
    bulb = ball((0.55, -0.9, H - 0.6), 0.05, toon("Bulb off", (0.9, 0.9, 0.85), 0.2), "bulb")
    for o in (cord, shade, bulb):
        parent_keep(o, piv)
    piv.rotation_mode = "XYZ"
    # light: moonlight + city glow through the window, the bedside lamp (night 3)
    light("SPOT", (X0 - 1.2, -0.5, 0.2), 550, (1.0, 0.62, 0.32), size=0.05, rot=(0, D(-130), 0), name="Street lamp")
    bpy.context.object.data.spot_size = D(28)
    moon = light("AREA", (X0 + 0.3, -0.5, 1.6), 5, (0.55, 0.65, 1.0), size=1.4, rot=(0, D(-90), 0), name="Moon")
    fill = light("AREA", (0.5, -0.5, H - 0.1), 0.8, (0.5, 0.55, 0.8), size=2.5, name="Bedroom fill")
    lamp = light("POINT", (0.25, -1.95, 0.8), 0, (1.0, 0.72, 0.42), size=0.08, name="Bedside lamp")
    return dict(door=door, pendant=piv, lamp=lamp, lump=lump, blanket=bl, moon=moon, fill=fill)


# ================================================================== the stairwell

STAIR_Y0, STAIR_Y1, NSTEP = 1.4, 7.0, 20
SX0, SX1 = 20.4, 21.6          # the flight's width
DOOR_X = 21.0                  # the middle of the neighbours' door
DOOR_Y = 8.6


def stair_z(y):
    return max(0.0, min(UP, (y - STAIR_Y0) / (STAIR_Y1 - STAIR_Y0) * UP))


def stairwell():
    stone = toon("Stair stone", (0.78, 0.74, 0.68), 0.06)
    wallm = toon("Stair wall", (0.86, 0.84, 0.76), 0.05)
    tiles = img_mat("Stair tiles", "tiles.png", scale=(3, 2))
    metal = toon("Railing", (0.12, 0.12, 0.13), 0.05)
    hand = toon("Handrail", (0.4, 0.22, 0.1), 0.08)
    run = (STAIR_Y1 - STAIR_Y0) / NSTEP
    rise = UP / NSTEP
    box(((SX0 + 22.6) / 2, 0.7, -0.05), (2.2, 1.4, 0.1), stone, "lower landing")
    box(((SX0 + 22.6) / 2, (STAIR_Y1 + DOOR_Y) / 2, UP - 0.05), (2.2, DOOR_Y - STAIR_Y1, 0.1), stone, "upper landing")
    for k in range(NSTEP):
        y = STAIR_Y0 + (k + 0.5) * run
        box(((SX0 + SX1) / 2, y, (k + 1) * rise / 2), (SX1 - SX0, run, (k + 1) * rise), stone, "step")
        box(((SX0 + SX1) / 2, y - run / 2 + 0.015, (k + 1) * rise + 0.005), (SX1 - SX0, 0.03, 0.012),
            toon("Step nosing", (0.4, 0.38, 0.35)), "nosing")
    box((22.1, 4.0, -3.05), (1.0, 8.0, 0.1), stone, "well floor")       # the shaft beside the flight
    wall_x(20.4 - 0.06, -0.2, DOOR_Y, -0.1, 5.8, wallm)
    wall_x(22.6 + 0.06, -0.2, DOOR_Y, -3.1, 5.8, wallm, holes=[(3.0, 4.4, 2.6, 4.2)])
    wall_y(-0.06, 20.4, 22.6, -0.1, 5.8, wallm, holes=[(20.6, 21.5, 0, 2.1)])
    box((21.5, 4.2, 5.85), (2.4, 9.0, 0.1), wallm, "stair ceiling")
    plane((22.6, 3.7, 3.4), 1.4, 1.6, img_mat("Stair window city", "city.png", emit=0.6), "stair window",
          rot=(D(90), 0, D(90)))
    # tiles on the landings (dado) and along the flight
    plane((SX0 + 0.005, 0.7, 0.6), 1.4, 1.2, tiles, "dado", rot=(D(90), 0, D(-90)))
    plane((SX0 + 0.005, 7.8, UP + 0.6), 1.6, 1.2, tiles, "dado", rot=(D(90), 0, D(-90)))
    # railing along the open side of the flight
    a = Vector((SX1, STAIR_Y0, 0.95))
    b = Vector((SX1, STAIR_Y1, UP + 0.95))
    rod(a, b, 0.035, hand, "handrail")
    rod(Vector((SX1, STAIR_Y1, UP + 0.95)), Vector((SX1, STAIR_Y1 + 0.9, UP + 0.95)), 0.035, hand, "handrail")
    for k in range(NSTEP + 1):
        y = STAIR_Y0 + k * run
        z = stair_z(y)
        rod((SX1, y, z), (SX1, y, z + 0.95), 0.012, metal, "baluster")
    rod((SX1, STAIR_Y0, 0.45), (SX1, STAIR_Y1, UP + 0.45), 0.012, metal, "rail bar")
    # the neighbours' door, frame, plate, shoe rack with slippers, doormat
    wall_y(DOOR_Y, 20.4, 22.6, UP - 0.1, UP + 2.75, wallm, holes=[(DOOR_X - 0.45, DOOR_X + 0.45, UP, UP + 2.1)])
    frame = toon("Door frame", (0.32, 0.2, 0.1), 0.05)
    for x in (DOOR_X - 0.48, DOOR_X + 0.48):
        box((x, DOOR_Y - 0.05, UP + 1.06), (0.07, 0.1, 2.12), frame, "door frame")
    box((DOOR_X, DOOR_Y - 0.05, UP + 2.13), (1.03, 0.1, 0.07), frame, "door frame")
    ndoor = door_leaf((DOOR_X - 0.45, DOOR_Y + 0.02, UP), 0.9, 2.08, toon("Front door", (0.42, 0.26, 0.13), 0.05),
                      "Upstairs door", face=-1)
    pl = plane((DOOR_X, DOOR_Y - 0.03, UP + 1.65), 0.24, 0.16, img_mat("Plate 4", "plate_4.png"), "plate 4")
    parent_keep(pl, ndoor)
    box((DOOR_X, DOOR_Y - 0.4, UP + 0.005), (0.7, 0.45, 0.01), toon("Doormat", (0.45, 0.3, 0.18)), "doormat")
    rack = toon("Shoe rack", (0.7, 0.55, 0.4), 0.05)
    box((22.15, DOOR_Y - 0.25, UP + 0.4), (0.7, 0.32, 0.8), rack, "shoe rack", bevel=0.02)
    for k, c in enumerate([(0.2, 0.45, 0.75), (0.85, 0.35, 0.45), (0.3, 0.3, 0.3)]):
        for dx in (-0.05, 0.05):
            box((21.95 + k * 0.22 + dx, DOOR_Y - 0.28, UP + 0.83), (0.08, 0.24, 0.03), toon(f"Slipper {k}", c),
                f"slipper {k}", bevel=0.012)
    # my own door below (closed behind me), the notice, the timer button, lamps
    door_leaf((20.6, -0.04, 0), 0.9, 2.08, toon("Front door", (0.42, 0.26, 0.13), 0.05), "My door", face=1)
    plane((21.05, 0.0, 1.65), 0.24, 0.16, img_mat("Plate 2", "plate_2.png"), "plate 2", rot=(D(90), 0, D(180)))
    plane((SX0 + 0.01, 4.3, stair_z(4.3) + 1.55), 0.7, 0.5, img_mat("Notice", "notice.png"), "notice",
          rot=(D(90), 0, D(-90)))
    btn_y = 2.6
    BTN = Vector((SX0 + 0.02, btn_y, stair_z(btn_y) + 1.15))
    box(BTN + Vector((0.01, 0, 0)), (0.03, 0.09, 0.12), toon("Switch plate", (0.92, 0.92, 0.88), 0.1), "switch")
    glow = box(BTN + Vector((0.03, 0, 0)), (0.012, 0.045, 0.045), glow_mat("Switch glow", (1.0, 0.45, 0.1), 3.0),
               "switch glow")
    fixt = toon("Fixture", (0.95, 0.95, 0.92), 0.6)
    ball((21.5, 0.8, 5.72), 0.2, fixt, "lamp globe", scale=(1, 1, 0.4))
    ball((21.5, 7.8, 5.72), 0.2, fixt, "lamp globe", scale=(1, 1, 0.4))
    l1 = light("AREA", (21.5, 1.5, 5.6), 40, (1.0, 0.95, 0.85), size=1.2, rot=(0, 0, 0), name="Stair lamp low")
    l2 = light("AREA", (21.5, 6.8, 5.6), 48, (1.0, 0.95, 0.85), size=1.2, name="Stair lamp high")
    under = light("AREA", (DOOR_X, DOOR_Y + 0.3, UP + 0.05), 3, (1.0, 0.7, 0.4), size=0.8, name="Under door")
    return dict(ndoor=ndoor, lamps=(l1, l2), BTN=BTN, under=under)


# ================================================================== the neighbours' living room

LX0, LX1, LY0, LY1 = 19.0, 25.0, DOOR_Y, 13.6
SOFA = Vector((22.5, 13.02, UP))           # Majid's seat (his hips)
OTTO = Vector((22.5, 12.2, UP))


def living():
    wallm = toon("Living wall", (0.88, 0.82, 0.7), 0.05)
    floor = toon("Living floor", (0.75, 0.68, 0.58), 0.05)
    H = 2.75
    box(((LX0 + LX1) / 2, (LY0 + LY1) / 2, UP - 0.05), (LX1 - LX0, LY1 - LY0, 0.1), floor, "living floor")
    box(((LX0 + LX1) / 2, (LY0 + LY1) / 2, UP + H + 0.05), (LX1 - LX0, LY1 - LY0, 0.1),
        toon("Living ceiling", (0.92, 0.9, 0.86), 0.05), "living ceiling")
    wall_x(LX0, LY0, LY1, UP, UP + H, wallm)
    wall_x(LX1, LY0, LY1, UP, UP + H, wallm)
    wall_y(LY1, LX0, LX1, UP, UP + H, wallm, holes=[(23.6, 24.8, UP + 0.9, UP + 2.3)])
    wall_y(DOOR_Y + 0.12, LX0, 20.4, UP, UP + H, wallm)
    wall_y(DOOR_Y + 0.12, 22.6, LX1, UP, UP + H, wallm)
    # window + curtains + city
    alu = toon("Window frame", (0.85, 0.85, 0.85), 0.1)
    for z in (UP + 0.9, UP + 2.3):
        box((24.2, LY1, z), (1.25, 0.1, 0.06), alu, "window frame")
    for x in (23.6, 24.2, 24.8):
        box((x, LY1, UP + 1.6), (0.06, 0.1, 1.45), alu, "window frame")
    plane((24.2, 24.0, UP + 1.0), 30, 15, img_mat("City night", "city.png", emit=1.2), "city 2", rot=(D(90), 0, D(180)))
    curt = toon("Living curtain", (0.82, 0.72, 0.5), 0.08)
    for x0 in (23.25, 25.0 - 0.15):
        for k in range(3):
            cyl((x0 - 0.12 + k * 0.12, LY1 - 0.15, UP + 1.35), 0.06, 2.6, curt, "curtain fold")
    # rug, sofa, پشتی, ottoman, side table with tea, TV, floor lamp, pictures, exercise sheet, wheelchair
    plane((22.2, 11.2, UP + 0.006), 2.6, 3.6, img_mat("Rug", "rug.png", rough=0.95), "persian rug", rot=(0, 0, 0))
    sofa = toon("Sofa", (0.45, 0.32, 0.5), 0.05)
    box((22.5, 13.3, UP + 0.22), (2.2, 0.75, 0.44), sofa, "sofa base", bevel=0.06)
    box((22.5, 13.58, UP + 0.65), (2.2, 0.2, 0.75), sofa, "sofa back", bevel=0.07)
    for x in (21.35, 23.65):
        box((x, 13.3, UP + 0.5), (0.18, 0.75, 0.55), sofa, "sofa arm", bevel=0.06)
    cush = img_mat("Cushion", "cushion.png")
    box((22.5, 13.38, UP + 0.68), (0.55, 0.18, 0.42), cush, "back cushion", bevel=0.06)
    otto = [box(OTTO + Vector((0, 0, 0.17)), (0.6, 0.55, 0.34), cush, "پشتی ottoman", bevel=0.08)]
    otto.append(box(OTTO + Vector((0, 0, 0.36)), (0.5, 0.45, 0.04), toon("Towel", (0.95, 0.95, 0.95), 0.2), "towel"))
    wood = toon("Living wood", (0.4, 0.25, 0.14), 0.05)
    box((21.0, 13.2, UP + 0.25), (0.45, 0.45, 0.5), wood, "side table", bevel=0.02)
    tray = toon("Tray", (0.8, 0.65, 0.3), 0.2)
    cyl((21.0, 13.2, UP + 0.51), 0.17, 0.02, tray, "tea tray")
    tea = toon("Tea", (0.55, 0.12, 0.05), 0.3)
    for dx in (-0.06, 0.06):
        cyl((21.0 + dx, 13.2, UP + 0.56), 0.025, 0.08, glass_mat(), "tea glass")
        cyl((21.0 + dx, 13.2, UP + 0.55), 0.022, 0.05, tea, "tea")
    box((LX0 + 0.25, 11.2, UP + 0.25), (0.45, 1.6, 0.5), wood, "tv stand", bevel=0.02)
    box((LX0 + 0.25, 11.2, UP + 0.95), (0.06, 1.3, 0.75), toon("TV", (0.04, 0.04, 0.05), 0.0), "tv")
    cyl((24.6, 13.15, UP + 0.8), 0.02, 1.6, toon("Lamp pole", (0.2, 0.2, 0.2)), "floor lamp pole")
    bpy.ops.mesh.primitive_cone_add(radius1=0.22, radius2=0.14, depth=0.3, location=(24.6, 13.15, UP + 1.65),
                                    vertices=24)
    finish(bpy.context.object, toon("Floor lamp shade", (0.98, 0.9, 0.7), 0.6), "floor lamp shade", True)
    plane((22.5, LY1 - 0.07, UP + 1.75), 0.9, 0.63, img_mat("Painting", "painting.png"), "painting",
          rot=(D(90), 0, D(180)))
    box((22.5, LY1 - 0.04, UP + 1.75), (1.0, 0.03, 0.73), toon("Frame", (0.75, 0.55, 0.2), 0.2), "painting frame")
    plane((LX1 - 0.07, 12.6, UP + 1.5), 0.55, 0.76, img_mat("Exercise sheet", "exercise.png"), "exercise sheet",
          rot=(D(90), 0, D(-90)))
    plane((LX0 + 0.07, 9.6, UP + 1.6), 0.4, 0.56, img_mat("Calendar", "calendar.png"), "calendar 2",
          rot=(D(90), 0, D(90)))
    wheelchair((24.4, 9.4, UP))
    # the wax heater on a tray on the floor, a roll of tape, scissors
    cyl((23.35, 11.75, UP + 0.01), 0.22, 0.02, tray, "wax tray")
    cyl((23.3, 11.75, UP + 0.09), 0.09, 0.16, toon("Wax heater", (0.85, 0.85, 0.9), 0.2), "wax heater")
    cyl((23.3, 11.75, UP + 0.165), 0.08, 0.01, toon("Wax", (0.85, 0.55, 0.15), 0.5), "wax")
    for k in range(3):
        rod((23.3 + 0.02 * k, 11.72, UP + 0.15), (23.32 + 0.05 * k, 11.62, UP + 0.32), 0.008,
            toon("Spatula", (0.85, 0.7, 0.5)), "spatula")
    cyl((23.5, 11.9, UP + 0.03), 0.04, 0.05, toon("Kinesio roll", (0.2, 0.45, 0.85), 0.2), "tape roll",
        rot=(D(90), 0, 0))
    for k in range(5):                                       # used strips on the tray
        s = box((23.42 + 0.03 * k, 11.65 + 0.02 * k, UP + 0.025 + 0.002 * k), (0.06, 0.2, 0.003),
                toon("Used strip", (0.96, 0.95, 0.9), 0.2), "used strip")
        s.rotation_euler = (0, 0, D(20 * k - 30))
    # light: warm ceiling lamp + the floor lamp
    light("AREA", (22.0, 11.2, UP + 2.65), 40, (1.0, 0.82, 0.6), size=2.2, name="Living ceiling light")
    light("POINT", (24.6, 13.15, UP + 1.6), 14, (1.0, 0.75, 0.45), size=0.15, name="Floor lamp")
    return dict(otto=otto)


def wheelchair(loc):
    m = toon("Wheelchair", (0.15, 0.15, 0.17), 0.05)
    c = toon("Wheelchair seat", (0.1, 0.25, 0.5), 0.05)
    x, y, z = loc
    for dx in (-0.12, 0.12):
        bpy.ops.mesh.primitive_torus_add(location=(x + dx, y, z + 0.3), rotation=(0, D(90), 0), major_radius=0.3,
                                         minor_radius=0.02, major_segments=32, minor_segments=8)
        finish(bpy.context.object, m, "wheel", True)
    box((x, y - 0.05, z + 0.55), (0.24, 0.06, 0.4), c, "folded seat")
    rod((x - 0.1, y + 0.2, z + 0.3), (x - 0.1, y + 0.25, z + 0.95), 0.015, m, "push handle")
    rod((x + 0.1, y + 0.2, z + 0.3), (x + 0.1, y + 0.25, z + 0.95), 0.015, m, "push handle")


def walker():
    """a folding walking frame: four legs, two grips; built around (0,0,0), moved by its root"""
    root = empty("Walker")
    m = toon("Walker alu", (0.75, 0.76, 0.8), 0.15)
    g = toon("Walker grip", (0.1, 0.1, 0.1))
    parts = []
    for sx in (-0.26, 0.26):
        parts.append(rod((sx, -0.2, 0), (sx, -0.2, 0.95), 0.014, m, "walker leg"))
        parts.append(rod((sx, 0.2, 0), (sx, 0.12, 0.95), 0.014, m, "walker leg"))
        parts.append(rod((sx, -0.2, 0.95), (sx, 0.12, 0.95), 0.014, m, "walker top"))
        parts.append(rod((sx, -0.05, 0.94), (sx, 0.08, 0.94), 0.022, g, "walker grip"))
        for y in (-0.2, 0.2):
            parts.append(ball((sx, y, 0.02), 0.03, g, "walker foot"))
    parts.append(rod((-0.26, -0.2, 0.6), (0.26, -0.2, 0.6), 0.014, m, "walker bar"))
    for p in parts:
        parent_keep(p, root)
    root.rotation_mode = "XYZ"
    return root


# ================================================================== people

def hairy(obj, count, length=0.022, seed=0):
    """short dark body hair on a limb (particle hair)"""
    m = HAIR_M
    if m.name not in obj.data.materials:
        obj.data.materials.append(m)
    mod = obj.modifiers.new("hair", "PARTICLE_SYSTEM")
    ps = mod.particle_system
    ps.seed = seed
    s = ps.settings
    s.type = "HAIR"
    s.count = count
    s.hair_length = length
    s.use_advanced_hair = False
    s.material_slot = m.name
    s.render_type = "PATH"
    s.display_step = 2
    s.render_step = 3
    s.root_radius = 0.0016
    s.tip_radius = 0.0004
    s.radius_scale = 1.0
    s.use_close_tip = True
    return mod


def make_majid():
    L = dict(skin=(0.84, 0.6, 0.45), top=(0.96, 0.95, 0.92), sleeve=(0.84, 0.6, 0.45), pants=(0.84, 0.6, 0.45),
             shoes=(0.84, 0.6, 0.45), hair=(0.09, 0.07, 0.06), iris=(0.25, 0.15, 0.08), brow=1.5, belly=1.25,
             width=1.15, nose=(1.3, 1.25, 1.2), lid=0.25)
    p = Person("Majid", 1.0, 0.21, L)
    R, hc, head = p.R, p.head_c, p.p["head"]
    ink = toon("Majid hair", L["hair"])
    p.add(ball(hc + Vector((0, 0.97 * R, -0.27 * R)), 0.3 * R, ink, "mustache", scale=(1.8, 0.55, 0.42)), head)
    for sx in (-1, 1):                          # balding: hair only round the sides and back
        p.add(ball(hc + Vector((sx * 0.78 * R, -0.3 * R, 0.05 * R)), 0.4 * R, ink, "side hair",
                   scale=(0.6, 1.1, 0.9)), head)
    p.add(ball(hc + Vector((0, -0.75 * R, 0.1 * R)), 0.6 * R, ink, "back hair", scale=(1.3, 0.6, 0.9)), head)
    p.add(ball(hc + Vector((0, 0.45 * R, -0.65 * R)), 0.55 * R, toon("Majid stubble", (0.68, 0.5, 0.41)),
               "stubble", scale=(1.15, 0.7, 0.45)), head)
    yell = p.add(ball(hc + Vector((0, 0.9 * R, -0.52 * R)), 0.2 * R, toon("Yell mouth", (0.1, 0.015, 0.02), 0.0),
                      "yell mouth", scale=(1.3, 0.35, 1.25)), head)
    p.yell = yell
    shorts = toon("Majid shorts", (0.18, 0.24, 0.38), 0.05)
    s = p.s
    hip_z = 0.86 * s
    for side, sx in (("L", -1), ("R", 1)):     # shorts over the upper thighs
        th = p.p[f"thigh{side}"]
        p.add(rod((sx * 0.11 * s * 1.15, 0, hip_z + 0.02), (sx * 0.11 * s * 1.15, 0, hip_z - 0.24 * s), 0.1 * s,
                  shorts, f"shorts leg {side}"), th)
    p.add(ball((0, 0, hip_z + 0.03), 0.23 * s * 1.15, shorts, "shorts seat", scale=(1.1, 0.8, 0.6)), p.p["hips"])
    for n in ("shin L", "shin R"):
        hairy(bpy.data.objects[f"Majid {n}"], 1600, 0.017, seed=len(n))
    for n in ("thigh L", "thigh R"):
        hairy(bpy.data.objects[f"Majid {n}"], 700, 0.012, seed=3 + len(n))
    for n in ("forearm L", "forearm R"):
        hairy(bpy.data.objects[f"Majid {n}"], 300, 0.011, seed=7 + len(n))
    # the strips on his legs (rest pose: standing; front = +Y).  White wax strips + blue/pink physio tape.
    strips = {}
    lim = 0.065 * s ** 0.5
    wax = toon("Wax strip", (0.97, 0.96, 0.92), 0.2)
    blue = toon("Kinesio blue", (0.15, 0.4, 0.85), 0.25)
    pink = toon("Kinesio pink", (0.95, 0.35, 0.55), 0.25)
    for side, sx in (("L", -1), ("R", 1)):
        kp = Vector((sx * 0.11 * s * 1.15, 0, hip_z - 0.42 * s))
        kn = p.p[f"knee{side}"]
        r = lim * 1.1
        # shin: two wax strips on the right shin, kinesio tape on the left one
        if side == "R":
            for k, dz in enumerate((-0.1, -0.24)):
                o = box(kp + Vector((0, r + 0.004, dz)), (0.06, 0.006, 0.12), wax, f"wax strip {side}{k}", bevel=0.002)
                strips[f"R{k}"] = p.add(o, kn)
        else:
            for k, (dz, m) in enumerate(((-0.14, blue), (-0.2, pink))):
                o = box(kp + Vector((0.015 * (k * 2 - 1), r + 0.004, dz)), (0.04, 0.006, 0.26), m,
                        f"kinesio {side}{k}", bevel=0.002)
                o.rotation_euler = (0, D(8 * (k * 2 - 1)), 0)
                p.add(o, kn)
        # just above the knee: a wax strip on each thigh
        o = box(kp + Vector((0, lim * 1.25 + 0.004, 0.08)), (0.07, 0.006, 0.1), wax, f"wax thigh {side}", bevel=0.002)
        p.add(o, p.p[f"thigh{side}"])
    return p, strips


def make_nasrin():
    L = dict(skin=(0.93, 0.72, 0.58), top=(0.55, 0.14, 0.22), sleeve=(0.55, 0.14, 0.22), pants=(0.12, 0.12, 0.16),
             shoes=(0.95, 0.55, 0.6), hair=(0.16, 0.09, 0.05), iris=(0.3, 0.18, 0.08), lashes=True,
             lips=(0.78, 0.3, 0.33), width=0.92, head_shape=(0.95, 0.95, 1.08), lid=0.0)
    p = Person("Nasrin", 0.94, 0.2, L)
    R, hc, head = p.R, p.head_c, p.p["head"]
    hair = toon("Nasrin hair", L["hair"])
    hair_cap(p, L["hair"], off=(0, -0.12, 0.12))
    p.add(ball(hc + Vector((0, -0.9 * R, 0.55 * R)), 0.48 * R, hair, "bun"), head)
    p.add(ball(hc + Vector((0, -0.75 * R, 0.7 * R)), 0.15 * R, toon("Hair band", (0.95, 0.75, 0.2), 0.3), "hair band",
               scale=(2.2, 0.8, 0.6)), head)
    for sx in (-1, 1):
        p.add(ball(hc + Vector((sx * 0.86 * R, 0.15 * R, -0.2 * R)), 0.2 * R, hair, "lock", scale=(0.5, 0.7, 1.6)),
              head)
    s = p.s
    for k in range(9):                                       # small white flowers on her top
        a = k * 1.9
        p.add(ball((0.13 * math.cos(a) * s, 0.14 * s, 0.86 * s + (0.12 + 0.05 * k) * s), 0.018 * s,
                   toon("Top flower", (0.98, 0.95, 0.9), 0.4), "flower", seg=8), p.p["torso"])
    # the strip she holds at the door (in her right hand)
    hp = p.hand_world("R")
    held = p.add(box(hp + Vector((0, 0.05, -0.08)), (0.06, 0.005, 0.12), toon("Wax strip", (0.97, 0.96, 0.92), 0.2),
                     "held strip", bevel=0.002), p.p["elbowR"])
    return p, held


HAIR_M = None


# ================================================================== build

def build():
    global HAIR_M
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, N
    HAIR_M = bpy.data.materials.new("Body hair")
    HAIR_M.use_nodes = True
    bs = HAIR_M.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.05, 0.035, 0.025, 1)
    bs.inputs["Roughness"].default_value = 0.6

    B = bedroom()
    S = stairwell()
    Lv = living()
    majid, strips = make_majid()
    nasrin, held = make_nasrin()
    walk = walker()
    cam = make_camera(scene)
    arms = POVArms(cam)
    phone = phone_in_hand(cam, os.path.join(TEX, "phone_lock.png"))
    phone.location = Vector(PHONE_HAND_POS) * 1.6 + Vector((-0.06, 0.02, 0))
    pillow = ball((0, 0, 0), 0.3, toon("Pillow", (0.95, 0.94, 0.9), 0.15), "POV pillow", scale=(1.6, 0.9, 0.5))
    parent_local(pillow, cam)
    pillow.rotation_mode = "XYZ"
    pillow.rotation_euler = (D(90), 0, 0)
    torn = box((0, 0, 0), (0.06, 0.12, 0.006), toon("Wax strip", (0.97, 0.96, 0.92), 0.2), "torn strip", bevel=0.002)
    for k in range(40):                                     # the ripped strip: hair stuck to the wax
        hb = box((random.uniform(-0.025, 0.025), random.uniform(-0.05, 0.05), 0.004), (0.002, 0.012, 0.002),
                 HAIR_M, "torn hair")
        hb.rotation_euler = (0, 0, random.uniform(0, 3.14))
        parent_local(hb, torn)
    parent_local(torn, cam)
    torn.rotation_mode = "XYZ"

    rnd = random.Random(5)
    shake = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) for _ in range(N + 2)]
    events = {"thumps": THUMPS, "phone": T_PHONE, "pillow": T_PILLOW, "dip": T_DIP, "n3": T_N3, "up": T_UP,
              "cut1": T_CUT1, "loff": T_LOFF, "lon": T_LON, "top": T_TOP, "knock": T_KNOCK, "open": T_OPEN,
              "aside": T_ASIDE, "enter": T_ENTER, "kneel": T_KNEEL, "rip": T_RIP, "lift": T_LIFT, "stood": T_STOOD,
              "step": T_STEP, "cut2": T_CUT2, "end": END}

    # ---------------- static-ish keys
    for f in range(1, N + 1, 2 if False else 1):
        t = (f - 1) / FPS
        sc = scene_of(t)

        # -------- the pendant lamp sways after every thump
        sw = 0.0
        for th in THUMPS:
            if t >= th:
                dt = t - th
                sw += 7.0 * math.exp(-dt * 0.9) * math.sin(dt * 2 * math.pi * 0.7)
        B["pendant"].rotation_euler = (D(sw), D(0.4 * sw), 0)
        B["pendant"].keyframe_insert("rotation_euler", frame=f)
        if f == 1 or abs(t - T_DIP) < 0.5 / FPS or abs(t - T_N3) < 0.5 / FPS:
            pass
        key_energy(B["lamp"], f, 15.0 if T_DIP + 0.9 <= t < T_CUT2 else 0.0)

        # -------- the bedroom door (I open it on my way out)
        B["door"].rotation_euler = (0, 0, D(80) * seg(t, T_CUT1 - 1.2, T_CUT1 - 0.2))
        B["door"].keyframe_insert("rotation_euler", frame=f)

        # -------- the stair timer light
        on = not (T_LOFF <= t < T_LON)
        for l, e in zip(S["lamps"], (40, 48)):
            key_energy(l, f, e if on else 0.0)

        # -------- the neighbours' door: opens inward
        S["ndoor"].rotation_euler = (0, 0, D(95) * seg(t, T_OPEN, T_OPEN + 0.8) + D(10) * seg(t, T_ASIDE,
                                                                                              T_ASIDE + 0.6))
        S["ndoor"].keyframe_insert("rotation_euler", frame=f)
        key_energy(S["under"], f, 3.0 if t < T_OPEN else 0.0)

        # -------- Majid
        lift = seg(t, T_LIFT + 0.6, T_STOOD)                   # 0 seated .. 1 standing
        bend = seg(t, T_LIFT - 0.2, T_LIFT + 0.6)              # legs come off the ottoman
        steps = [(T_STEP + 0.7, T_STEP + 1.9), (T_STEP + 2.6, T_STEP + 3.8)]
        sy = SOFA.y - 0.38 * lift - sum(0.3 * seg(t, a, b) for a, b in steps)
        mpos = Vector((SOFA.x, sy, UP))
        walking = any(a <= t < b for a, b in steps)
        me_pos_for_look = None
        if t < T_ASIDE + 1.2:
            mlook_t = Vector((DOOR_X, DOOR_Y - 0.5, UP + 1.6))
        elif t < T_KNEEL:
            mlook_t = Vector((21.35, 11.0, UP + 1.6)) if t < at("n4") else (nasrin.p["root"].location +
                                                                         Vector((0, 0, 0.9)))
        elif t < T_RIP:
            mlook_t = Vector((22.4, 12.3, UP + 0.4))           # his leg
        elif t < at("m6", 1) - 0.8:
            mlook_t = Vector((21.85, 12.3, UP + 1.12))         # me: «I felt it!»
        elif t < at("n6"):
            mlook_t = nasrin.p["root"].location + Vector((0, 0, 0.9))
        elif t < T_LIFT:
            mlook_t = Vector((21.95, 12.4, UP + 0.95))
        elif t < T_STEP + 0.3:
            mlook_t = Vector((22.1, 11.8, UP + 1.6))            # at me while we lift him
        elif t < at("m8"):
            mlook_t = Vector((SOFA.x, sy - 1.0, UP + 0.1))      # his feet
        else:
            mlook_t = Vector((21.7, 12.0, UP + 1.55))           # me
        ly, lp = rel_look(mpos, 180, 1.05 + 0.5 * lift, mlook_t)
        scream = win(t, at("m5"), at("m5", 1), 0.15)
        hands_walker = seg(t, T_STOOD - 1.0, T_STOOD)
        majid.pose(f, t, mpos, 180, run=0.25 if walking else 0.0, run_rate=0.8, sit=1 - lift, seat_h=0.47,
                   look=(ly, lp), worry=1.0 + 1.5 * scream + 0.8 * win(t, at("m6"), at("n6", 1), 0.4),
                   reach=(lerp(lerp(30, 95, scream), 40, hands_walker), lerp(lerp(-10, -65, scream), 0, hands_walker)),
                   reach2=(lerp(lerp(30, 95, scream), 40, hands_walker), lerp(lerp(10, 65, scream), 0, hands_walker)))
        P = majid.p
        straight = (1 - bend) * (1 - lift)
        for side in ("L", "R"):
            k = P[f"knee{side}"]
            k.rotation_euler.x = -D(88) * (1 - lift) * (1 - straight)
            k.keyframe_insert("rotation_euler", frame=f)
            th = P[f"thigh{side}"]
            th.rotation_euler.x = D(88) * (1 - lift) - D(6) * straight
            th.keyframe_insert("rotation_euler", frame=f)
        show([majid.yell], f, scream > 0.3)
        if scream > 0.01:
            P["jaw"].rotation_euler.x = -D(4) - D(36) * scream
            P["jaw"].keyframe_insert("rotation_euler", frame=f)
        P["torso"].rotation_euler.x = D(12) * (1 - lift) - D(8) * lift + D(-15) * scream
        P["torso"].keyframe_insert("rotation_euler", frame=f)
        # his strips: the one I rip leaves his leg at T_RIP
        show([strips["R0"]], f, t < T_RIP)
        # the walker: beside the sofa, Nasrin brings it in front of him, it moves with his steps
        wk = [(0, Vector((24.0, 12.75, UP))), (T_LIFT + 0.4, Vector((24.0, 12.75, UP))),
              (T_LIFT + 1.6, Vector((SOFA.x, 12.26, UP))), (T_STEP, Vector((SOFA.x, 12.26, UP))),
              (T_STEP + 0.6, Vector((SOFA.x, 11.96, UP))), (T_STEP + 2.0, Vector((SOFA.x, 11.96, UP))),
              (T_STEP + 2.5, Vector((SOFA.x, 11.66, UP)))]
        walk.location = path(t, wk)
        walk.rotation_euler = (0, 0, D(180))
        walk.keyframe_insert("location", frame=f)
        walk.keyframe_insert("rotation_euler", frame=f)
        # the ottoman slides out of the way when he stands
        o_off = Vector((0.9 * seg(t, T_LIFT - 0.3, T_LIFT + 0.5), -0.4 * seg(t, T_LIFT - 0.3, T_LIFT + 0.5), 0))
        for o in Lv["otto"]:
            o.location = REST.get(o.name, o.location) if False else o.location
        if f == 1:
            for o in Lv["otto"]:
                o["base"] = list(o.location)
        for o in Lv["otto"]:
            o.location = Vector(o["base"]) + o_off
            o.keyframe_insert("location", frame=f)

        # -------- Nasrin
        door_spot = Vector((DOOR_X + 0.05, DOOR_Y + 0.55, UP))
        aside = Vector((21.85, 9.4, UP))
        kneel_spot = Vector((23.0, 12.5, UP))
        lift_spot = Vector((23.05, 12.7, UP))
        hug_spot = Vector((22.95, 12.0, UP))
        nks = [(0, Vector((23.2, 12.45, UP))), (T_KNOCK + 0.6, Vector((23.2, 12.45, UP))),
               (T_OPEN, door_spot), (T_ASIDE, door_spot), (T_ASIDE + 1.0, aside), (T_ENTER, aside),
               (T_NKNEEL, kneel_spot), (T_LIFT - 0.2, kneel_spot), (T_LIFT + 0.6, lift_spot),
               (T_STEP + 1.0, lift_spot), (at("n7") - 0.2, hug_spot)]
        npos = path(t, nks)
        d = moving(t, nks)
        kneel = seg(t, T_NKNEEL - 0.6, T_NKNEEL) * (1 - seg(t, T_LIFT - 0.3, T_LIFT + 0.3))
        if t < T_KNOCK + 0.6:
            kneel = 1.0
        if d is not None:
            nface = yaw_to(d)
        elif t < T_ASIDE + 0.5:
            nface = 180 if t > T_OPEN - 0.1 else 90
        elif t < T_ENTER:
            nface = 210
        elif t < T_LIFT:
            nface = 90
        else:
            nface = 120 if t < at("n7") - 0.2 else 100
        if t < T_KNEEL:
            ntarget = Vector((DOOR_X, DOOR_Y - 0.5, UP + 1.6)) if t < T_ENTER + 1.0 else Vector((21.35, 11.0, UP + 1.6))
            if T_NKNEEL < t < at("n5") - 0.3:
                ntarget = Vector((22.45, 12.3, UP + 0.45))
        elif t < at("m6", 1):
            ntarget = Vector((22.4, 12.3, UP + 0.45))
        elif t < T_LIFT:
            ntarget = majid.p["root"].location + Vector((0, 0, 1.1))
        else:
            ntarget = majid.p["root"].location + Vector((0, 0, 1.4))
        nly, nlp = rel_look(npos, nface, 1.5 - 0.6 * kneel, ntarget)
        cry = win(t, at("n6"), at("n6", 1) + 1.0, 0.5) + win(t, at("n7"), at("n7", 1) + 1.0, 0.4)
        offer = win(t, at("n5"), at("me7", 1) + 0.3, 0.3)
        pull_her = win(t, T_NKNEEL + 0.5, T_KNEEL - 0.4, 0.4)
        held_vis = T_OPEN - 0.5 < t < T_ENTER
        nreach = None
        nreach2 = None
        if t < T_ASIDE + 0.2 and t > T_OPEN - 0.3:
            nreach = (40, -5)                                   # the strip in her hand
            nreach2 = (70, 30)                                  # holding the door
        if pull_her > 0.01:
            pk = 0.5 + 0.5 * math.sin(t * 2.0)
            nreach = (lerp(30, 60 + 20 * pk, pull_her), 0)
            nreach2 = (lerp(30, 60, pull_her), 0)
        if offer > 0.01:
            nreach = (lerp(30, 70, offer), -20 * offer)         # pointing at the strip for me
        if cry > 0.01:
            nreach = (lerp(30, 150, min(1, cry)), -38)
            nreach2 = (lerp(30, 150, min(1, cry)), 38)
        if t >= T_LIFT and cry < 0.01:
            nreach = (60, -30)
            nreach2 = (60, -10)
        nasrin.pose(f, t, npos, nface, run=0.0 if d is None else 0.6, run_rate=1.6, look=(nly, nlp), worry=1.2 + cry,
                    reach=nreach, reach2=nreach2, crouch=0.35 * kneel,
                    hug=0.35 * win(t, at("n7") - 0.2, at("m8"), 0.4))
        if cry > 0.01:                                          # hands to her face, crying
            NP = nasrin.p
            cc = min(1.0, cry)
            for side, sg in (("R", -1), ("L", 1)):
                NP[f"shoulder{side}"].rotation_euler = (D(55) * cc + D(30) * (1 - cc), 0, D(sg * 12) * cc)
                NP[f"elbow{side}"].rotation_euler = (D(120) * cc + D(10) * (1 - cc), 0, 0)
                NP[f"shoulder{side}"].keyframe_insert("rotation_euler", frame=f)
                NP[f"elbow{side}"].keyframe_insert("rotation_euler", frame=f)
        if kneel > 0.001:                                       # a real kneel: thighs upright, shins on the floor
            NP, ns = nasrin.p, nasrin.s
            NP["hips"].location.z = lerp(NP["hips"].location.z, 0.5 * ns, kneel)
            NP["hips"].keyframe_insert("location", frame=f)
            for side in ("L", "R"):
                NP[f"thigh{side}"].rotation_euler.x = lerp(NP[f"thigh{side}"].rotation_euler.x, D(8), kneel)
                NP[f"knee{side}"].rotation_euler.x = lerp(NP[f"knee{side}"].rotation_euler.x, -D(95), kneel)
                NP[f"thigh{side}"].keyframe_insert("rotation_euler", frame=f)
                NP[f"knee{side}"].keyframe_insert("rotation_euler", frame=f)
        show([held], f, held_vis)

        # -------- the camera (my eyes)
        if sc in ("bed1", "bed4"):
            pos = Vector((1.05, -1.82, 0.74))
            ceil = Vector((0.75, -0.6, 2.75))
            yaw, pitch = look(pos, ceil)
            if sc == "bed1":
                ph = win(t, T_PHONE, at("me1", 1) + 0.3, 0.6)
                yaw = lerp_yaw(yaw, look(pos, Vector((0.3, -1.6, 0.9)))[0], ph)
                pitch = lerp(pitch, 0.0, ph)
                pil = seg(t, T_PILLOW - 0.5, T_PILLOW)
                pitch = lerp(pitch, 60, pil)
            else:
                smile = seg(t, at("me10"), at("me10") + 1.5)
                pitch = lerp(pitch, pitch - 6, smile)
            lens = 24 + 4 * win(t, THUMPS[0], at("m2", 1), 1.0)
        elif sc == "bed3":
            sit = Vector((1.05, -1.45, 1.22))
            stand = Vector((0.5, -0.7, 1.6))
            dr = Vector((0.9, 1.35, 1.6))
            pos = path(t, [(T_UP, sit), (T_UP + 1.0, stand), (T_CUT1 - 1.4, dr)])
            if t < T_UP:
                yaw, pitch = look(pos, Vector((0.6, -0.6, 2.75)))
                yaw = lerp_yaw(yaw, look(pos, Vector((0.9, 2.2, 1.2)))[0], win(t, at("me3"), T_UP, 0.4))
                pitch = lerp(pitch, 0, win(t, at("me3"), T_UP + 2, 0.4))
            else:
                yaw, pitch = look(pos, Vector((0.9, 2.2, 1.1)))
                pitch = lerp(pitch, -8, 0.5)
            lens = 24
        elif sc == "stairs":
            if t < T_TOP:
                u = seg(t, T_CUT1 + 0.4, T_TOP)
                y = lerp(0.5, DOOR_Y - 0.55, u)
                x = lerp(21.0, DOOR_X, u)
                bob = 0.025 * math.sin(t * 2 * math.pi * 1.6) * (0.05 < u < 0.97)
                pos = Vector((x, y, stair_z(y) + 1.58 + bob))
                tgt = Vector((DOOR_X, DOOR_Y, UP + 1.5))
                yaw, pitch = look(pos, tgt)
                # look at the dead light / the glowing button, and at the notice
                b = win(t, T_LOFF + 0.2, T_LON + 0.3, 0.3)
                yaw = lerp_yaw(yaw, look(pos, S["BTN"])[0], b)
                pitch = lerp(pitch, look(pos, S["BTN"])[1], b)
                nt = win(t, at("me4") - 0.2, at("me4") + 1.6, 0.5)
                yaw = lerp_yaw(yaw, 60, 0.5 * nt)
            else:
                pos = Vector((DOOR_X, DOOR_Y - 0.55, UP + 1.58))
                tgt = Vector((DOOR_X, DOOR_Y, UP + 1.45))
                if t > T_OPEN:
                    tgt = nasrin.p["root"].location + Vector((0, 0, 1.45))
                    down = win(t, at("me5"), at("me5", 1), 0.4)       # I can't look at her
                    tgt = tgt + Vector((0, 0, -0.9 * down))
                if t > T_ASIDE:
                    tgt = tgt.lerp(Vector((22.5, 12.6, UP + 0.6)), seg(t, T_ASIDE, T_ASIDE + 0.8))
                yaw, pitch = look(pos, tgt)
            lens = 26 + 22 * win(t, T_ASIDE + 0.6, T_ASIDE + 1.6, 0.5)
        else:  # living room
            stand1 = Vector((21.35, 11.0, UP + 1.6))
            kneel_p = Vector((21.85, 12.3, UP + 1.12))
            lift_p = Vector((22.1, 11.8, UP + 1.6))
            step_p = Vector((21.45, 10.95, UP + 1.6))
            ks = [(T_ASIDE + 1.2, Vector((DOOR_X, DOOR_Y - 0.55, UP + 1.58))), (T_ENTER, Vector((DOOR_X, DOOR_Y + 0.2, UP + 1.6))),
                  (T_ENTER + 2.5, stand1), (T_KNEEL, stand1), (T_KNEEL + 1.0, kneel_p), (T_LIFT, kneel_p),
                  (T_LIFT + 1.0, lift_p), (T_STEP, lift_p), (T_STEP + 1.5, step_p)]
            pos = path(t, ks)
            mh = majid.p["root"].location + Vector((0, 0, 1.05 + 0.5 * lift + 0.25))
            leg = Vector((22.42, 12.4, UP + 0.47))
            nh = nasrin.p["root"].location + Vector((0, 0, 1.45 - 0.6 * kneel))
            beats = [(-1, Vector((22.5, 12.6, UP + 0.6)), 0.0), (at("m4") - 0.2, mh, 0.6),
                     (at("n4") - 0.2, (nh + mh) / 2, 0.6), (at("n4") + 2.6, leg, 0.6), (at("n5") - 0.2, nh, 0.5),
                     (T_KNEEL + 0.2, leg, 0.6), (T_RIP + 0.4, mh, 0.25), (at("n6") - 0.2, nh, 0.5),
                     (at("m7") - 0.2, mh, 0.5), (T_STOOD + 0.4, mh, 0.6),
                     (T_STEP + 0.4, Vector((SOFA.x, 11.9, UP + 0.1)), 0.6), (T_STEP + 3.0, mh, 0.6),
                     (at("n7") + 0.3, nh, 0.5), (at("m8") - 0.2, mh, 0.5)]
            yaw, pitch = look(pos, beats[0][1])
            for a, tgt, ramp in beats[1:]:
                if t >= a:
                    y_, p_ = look(pos, tgt)
                    k = seg(t, a, a + ramp) if ramp > 0 else 1.0
                    yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
            lens = 26 + 14 * win(t, T_KNEEL + 0.6, T_RIP - 0.2, 0.4) + 10 * win(t, at("m6"), at("m6", 1), 0.6)
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
        amp = 0.1 + 0.9 * win(t, T_RIP - 0.05, T_RIP + 0.5, 0.1) + 0.4 * win(t, THUMPS[0], THUMPS[0] + 0.3, 0.1)
        if sc == "stairs" and t < T_TOP:
            amp += 0.25
        sx_, sy_, sz_ = shake[f]
        cam.location = pos
        cam.rotation_euler = (D(90 + pitch + sx_ * amp), D(sy_ * amp * 0.6), D(yaw + sz_ * amp))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)

        # -------- my hands
        ph_on = sc == "bed1" and win(t, T_PHONE, at("me1", 1) + 0.3, 0.3) > 0.5
        phone.scale = (PHONE_SCALE,) * 3 if ph_on else (0.001,) * 3
        phone.keyframe_insert("scale", frame=f)
        pil_on = sc == "bed1" and t >= T_PILLOW - 0.5
        pz = lerp(-0.6, -0.3, seg(t, T_PILLOW - 0.5, T_PILLOW))
        pillow.location = (0, lerp(0.6, 0.16, seg(t, T_PILLOW - 0.5, T_PILLOW)), pz)
        pillow.scale = (1, 1, 1) if pil_on else (0.001,) * 3
        pillow.keyframe_insert("location", frame=f)
        pillow.keyframe_insert("scale", frame=f)
        torn_on = sc == "living" and T_RIP <= t < T_LIFT - 0.5
        down = (-0.35, -0.9, -0.3)
        hl, hr = (-0.3, -0.85, -0.35), down
        if ph_on:
            hr = tuple(phone_palm() * 1.6 + Vector((-0.06, 0.02, 0)))
        elif pil_on:
            hl, hr = (-0.42, 0.0, pz + 0.05), (0.42, 0.0, pz + 0.05)
        elif sc == "bed3" and T_UP - 0.3 < t < T_UP + 0.6:
            hl, hr = (-0.3, -0.35, -0.45), (0.3, -0.35, -0.45)           # throwing the blanket off
        elif sc == "bed3" and t > T_CUT1 - 1.6:
            bpy.context.view_layer.update()
            hr = tuple(world_to_cam(cam, Vector((1.25, 2.12, 1.0))))      # the door handle
        elif sc == "stairs":
            if t < T_TOP:
                b = win(t, T_LOFF + 0.4, T_LON + 0.2, 0.25)
                if b > 0.01:
                    bpy.context.view_layer.update()
                    tl = world_to_cam(cam, S["BTN"] + Vector((0.04, 0, 0)))
                    hl = tuple(Vector((-0.3, -0.85, -0.35)).lerp(tl, b))
            elif T_KNOCK <= t < T_KNOCK + 1.4:
                kk = abs(math.sin((t - T_KNOCK) * math.pi * 3.2))
                hr = (0.08, 0.05, -0.38 - 0.1 * kk)
        elif sc == "living":
            if T_KNEEL + 0.6 <= t < T_RIP + 0.05:
                bpy.context.view_layer.update()
                o = strips["R0"]
                c = o.matrix_world @ (sum((Vector(v) for v in o.bound_box), Vector()) / 8)
                tgt = world_to_cam(cam, c + Vector((0.0, -0.05, 0.01)))
                hr = tuple(Vector(down).lerp(tgt, seg(t, T_KNEEL + 0.6, T_KNEEL + 1.4)))
            elif torn_on:
                yank = seg(t, T_RIP, T_RIP + 0.2)
                hold = seg(t, T_RIP + 0.25, T_RIP + 0.7)
                hr = tuple(Vector((0.12, -0.3, -0.5)).lerp(Vector((0.25, 0.08, -0.5)), yank)
                           .lerp(Vector((0.12, -0.17, -0.42)), hold))
            elif T_LIFT + 0.4 <= t < T_STEP + 1.4:
                bpy.context.view_layer.update()
                e = majid.p["elbowR"]
                c = e.matrix_world.translation
                hr = tuple(world_to_cam(cam, c + Vector((0.03, 0, 0.12))))
                hl = tuple(world_to_cam(cam, c + Vector((0.0, 0.05, -0.12))))
        torn.scale = (1, 1, 1) if torn_on else (0.001,) * 3
        torn.location = Vector(hr) + Vector((0, 0.06, -0.02))
        torn.rotation_euler = (D(15), 0, D(10))
        torn.keyframe_insert("scale", frame=f)
        torn.keyframe_insert("location", frame=f)
        torn.keyframe_insert("rotation_euler", frame=f)
        arms.set(f, "L", hl)
        arms.set(f, "R", hr)

    # ---------------- world + render
    setup_render(scene, samples=int(os.environ.get("SAMPLES", "12")), res=(540, 960), sky=(0.01, 0.012, 0.025),
                 sky_strength=1.0)
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 93
    with open(os.path.join(HERE, "events.json"), "w") as fh:
        json.dump(events, fh, indent=1)
    scene.frame_set(1)
    return scene


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    sc = build()
    if arg("--save"):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "scene.blend"))
    if arg("--still"):
        for fr_ in str(arg("--still")).split(","):
            sc.frame_set(int(fr_))
            sc.render.filepath = os.path.join(HERE, "test", f"u_{int(fr_):04d}.jpg")
            bpy.ops.render.render(write_still=True)
