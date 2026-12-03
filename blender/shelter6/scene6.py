"""
«پناهگاه ۶ — دستبند آبی» — vertical POV short, straight on from the end of episode 5.

D  night, the children's hall: the lamp over the door blinks red, two white suits walk in.  I take Lena's hand and
   we slip out through the back door by the window.
E  (dip) a dim corridor; at its end the blue door.
F  (dip) the adults' hall: beds, everyone sits staring at the wall, a blue band on every wrist.  Mom: dark veins on
   her hand, her eyes going pale.  The loudspeaker, the siren, red light, a search beam sweeping the doorway.  She
   gives Lena her band, stands up between us and the two white suits in the doorway, and turns.  We run for the
   vent behind the kitchen corner.
G  (dip) crawling through the vent towards the light.
H  (dip) outside the wall at night: the bus with its one headlight, the rescuer at the door.
I  (dip) inside the bus: Lena opens her fist -- Mom's blue band.

    ../cast/bpy.sh scene6.py --save              -> scene6.blend
    ../cast/bpy.sh scene6.py --still 101,1201     -> test/s6_XXXX.png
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
from world import X_WALL, ROAD_Y, BUS_Y, BUS_HW, FLOOR, N, FPS  # noqa: E402
from pcommon import *  # noqa: F401,F403,E402
from captions import END, KEY_OF, DIPS  # noqa: E402

random.seed(6)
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
EYE_ = 1.45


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
C1, C2, C3, C4, C5 = DIPS          # -> corridor / adults' hall / vent / outside / inside the bus
T_TURN = at("n1") + 2.4            # I turn from the door to Lena
T_GO = at("n1") + 3.6              # we go for the back door
T_BLUE = at("n2", 1) - 0.6         # the blue door swings open
T_RUN = at("lena2") - 0.1          # Lena runs to Mom
T_SIREN = at("spk1") - 0.6         # red light + siren
T_BAND = at("mom4") + 0.3          # Mom pulls off her band and puts it in Lena's hand
T_UP = at("me3") + 0.2             # Mom gets up and walks to the doorway
T_SUITS = at("n6") - 0.3           # two white suits in the doorway
T_TURNS = at("n7") + 0.2           # Mom turns
T_FLEE = at("n7") + 1.6            # we run for the vent
T_OUT = C4 + 0.3                   # out of the hatch, onto our feet
T_FIST = at("n9") + 0.6            # Lena opens her fist

# ---- D: the children's hall (as in episode 5; we come in at HX, the window is at HX - HL)
HX, HY, HZ = 420.0, 0.0, 7.0
HL, HW2, HH = 28.0, 4.2, 3.4
BED_U = [3.0 + 2.0 * k for k in range(12)]
LENA_BED = (BED_U[7], -1)
BACK_U = HL - 3.0                   # the back door, in the +Y wall


def H(u, v, z):
    return Vector((HX - u, HY + v, HZ + z))


# ---- E: the corridor (along -X)
EX, EY, EL, EW2, EH = 600.0, 0.0, 22.0, 1.25, 2.8


def E(u, v, z):
    return Vector((EX - u, EY + v, z))


# ---- F: the adults' hall (along -X: the blue door at FX, the kitchen corner + vent at FX - FL)
FX, FY, FL, FW2, FH = 800.0, 0.0, 20.0, 4.2, 3.2
F_BED_U = [3.0 + 2.0 * k for k in range(8)]
MOM_BED = (F_BED_U[1], -1)          # (u, side)


def F(u, v, z):
    return Vector((FX - u, FY + v, z))


# ---- G: the vent (along -X)
GX, GS = 1000.0, 0.8


def G(u, v, z):
    return Vector((GX - u, v, z))


# ---- H: outside the wall (episode 5 world: the wall at X_WALL, outside is +X)
HATCH = Vector((X_WALL + 0.85, ROAD_Y + 9.0, 0.0))
BUS_X = X_WALL + 13.0


def Wb(u, v, z):
    """bus-local -> world (front at BUS_X, u = metres back = +X)"""
    return Vector((BUS_X + u, BUS_Y + v, z))


# ================================================================== helpers / pieces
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
    # a torch in the right hand (the search beams)
    hp = p.hand_world("R")
    p.add(rod(hp + Vector((0, 0.02, -0.02)), hp + Vector((0, 0.22, -0.02)), 0.035,
              toon("Torch", (0.15, 0.15, 0.16), 0.05), "torch"), p.p["elbowR"])
    return p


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
    SPY = ROAD_Y + GW / 2 + 0.7
    box((x + 1.3, SPY, 5.6), (0.9, 0.3, 0.3), steel, "Speaker bracket")
    horns = []
    for dy in (-0.4, 0.4):
        bpy.ops.mesh.primitive_cone_add(radius1=0.42, radius2=0.1, depth=0.8, vertices=16,
                                        location=(x + 1.9, SPY + dy, 5.6), rotation=(0, D(-80), D(dy * 40)))
        horns.append(finish(bpy.context.object, toon("Speaker horn", (0.75, 0.74, 0.68), 0.1), "Speaker horn", True))
    red = glow_mat("Gate red lamp", (1.0, 0.08, 0.05), 0.0)
    ball((x + 1.25, SPY, 6.3), 0.16, red, "Gate red lamp")
    # the dead strip: tank traps and a wire fence line in front
    for k in range(8):
        y = ROAD_Y + (-1 if k % 2 else 1) * (6.0 + 3.2 * (k // 2))
        c = Vector((x + 6.0 + 1.2 * (k % 3), y, 0.6))
        for rot in ((D(45), 0, 0), (0, D(45), 0), (0, 0, D(45))):
            o = box(c, (0.18, 0.18, 1.6), steel, "Tank trap")
            o.rotation_euler = rot
    return leaves, red, WH


def bed(c, side, frame_m, sheet, pillow, flat=True):
    box(c + Vector((0, 0, 0.45)), (0.9, 1.9, 0.12), frame_m, "Bed")
    for dx in (-0.42, 0.42):
        for dy in (-0.9, 0.9):
            rod(c + Vector((dx, dy, 0)), c + Vector((dx, dy, 0.45)), 0.03, frame_m, "Bed leg")
    box(c + Vector((0, side * 0.92, 0.75)), (0.9, 0.06, 0.6), frame_m, "Bed head")
    box(c + Vector((0, 0, 0.56)), (0.85, 1.8, 0.1), sheet, "Blanket flat")
    ball(c + Vector((0, side * 0.7, 0.62)), 0.16, pillow, "Pillow", scale=(1.6, 0.9, 0.5))


def kid_hall():
    """the children's hall from episode 5 + the back door in the +Y wall near the window."""
    wall_m = toon("Hall wall", (0.78, 0.8, 0.82), 0.08)
    floor_m = toon("Hall floor", (0.5, 0.52, 0.55), 0.06)
    ceil_m = toon("Hall ceiling", (0.85, 0.86, 0.88), 0.08)
    cx = HX - HL / 2
    box((cx, HY, HZ - 0.15), (HL + 0.4, 2 * HW2 + 0.4, 0.3), floor_m, "Hall floor")
    box((cx, HY, HZ + HH + 0.1), (HL + 0.4, 2 * HW2 + 0.4, 0.2), ceil_m, "Hall ceiling")
    box((cx, HY - (HW2 + 0.1), HZ + HH / 2), (HL + 0.4, 0.2, HH), wall_m, "Hall side wall")
    # +Y wall with the back door opening (1.1 m wide) at BACK_U
    a, b = BACK_U - 0.55, BACK_U + 0.55
    box((HX - a / 2, HY + HW2 + 0.1, HZ + HH / 2), (a, 0.2, HH), wall_m, "Hall side wall")
    box((HX - (b + HL) / 2, HY + HW2 + 0.1, HZ + HH / 2), (HL - b + 0.2, 0.2, HH), wall_m, "Hall side wall")
    box((HX - BACK_U, HY + HW2 + 0.1, HZ + 2.2 + (HH - 2.2) / 2), (1.1, 0.2, HH - 2.2), wall_m, "Back door lintel")
    box((HX - BACK_U, HY + HW2 + 1.4, HZ + 1.1), (1.6, 0.2, 2.2), toon("Back stair dark", (0.05, 0.05, 0.06), 0.0),
        "Back door dark")
    piv = empty("Back door hinge", H(b, HW2 + 0.1, 0))
    parent_keep(box(H(BACK_U, HW2 + 0.12, 1.05), (1.04, 0.05, 2.1), toon("Back door", (0.6, 0.62, 0.6), 0.1),
                    "Back door leaf"), piv)
    piv.rotation_mode = "XYZ"
    box((HX + 0.1, HY, HZ + HH / 2), (0.2, 2 * HW2, HH), wall_m, "Hall door wall")
    box((HX - 0.02, HY, HZ + 1.1), (0.08, 1.4, 2.2), toon("Hall door", (0.92, 0.92, 0.9), 0.2), "Hall door")
    ex = HX - HL - 0.1
    box((ex, HY, HZ + HH / 2), (0.2, 2 * HW2, HH), wall_m, "End wall")
    box((ex + 0.11, HY, HZ + 1.6), (0.02, 3.0, 1.8), toon("Night window", (0.04, 0.05, 0.09), 0.1), "Night window")
    frame_m = toon("Bed frame", (0.9, 0.9, 0.92), 0.15)
    sheet = toon("Blanket", (0.82, 0.84, 0.88), 0.12)
    pillow = toon("Pillow", (0.97, 0.97, 0.97), 0.25)
    skin = [toon("Kid skin a", (0.95, 0.75, 0.6), 0.25), toon("Kid skin b", (0.75, 0.52, 0.38), 0.25)]
    hair = [toon("Kid hair a", (0.12, 0.08, 0.05), 0.05), toon("Kid hair b", (0.35, 0.2, 0.1), 0.05)]
    rnd = random.Random(8)
    sitting = []
    for u in BED_U:
        for side in (-1, 1):
            c = H(u, side * (HW2 - 1.15), 0)
            bed(c, side, frame_m, sheet, pillow)
            if (u, side) == LENA_BED:
                continue
            kind = rnd.random()
            if kind < 0.22 and len(sitting) < 7 and u < 20:
                sitting.append((u, side))
            elif kind < 0.85:
                ball(c + Vector((0, -side * 0.1, 0.66)), 0.32, sheet, "Blanket lump", scale=(1.15, 2.3, 0.45))
                hd = c + Vector((0, side * 0.62, 0.78))
                ball(hd, 0.12, skin[rnd.randrange(2)], "Kid head")
                ball(hd + Vector((0, side * 0.04, 0.04)), 0.125, hair[rnd.randrange(2)], "Kid hair",
                     scale=(1.0, 1.0, 0.85))
    lights = []
    for u in (4.0, 12.0, 20.0, 26.0):
        box(H(u, 0, HH - 0.03), (0.5, 0.5, 0.04), glow_mat("Night lamp", (0.5, 0.65, 1.0), 6.0), "Night lamp")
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
    return sitting, red_m, red_l, lights, piv


def corridor():
    """a long dim service corridor: grey-green walls, a dado stripe, side doors, pipes under the ceiling,
    lamps (one dead, one flickering), the blue door at the end."""
    wall_m = toon("Corr wall", (0.6, 0.66, 0.62), 0.06)
    stripe = toon("Corr stripe", (0.35, 0.42, 0.4), 0.05)
    floor_m = toon("Corr floor", (0.3, 0.3, 0.32), 0.04)
    ceil_m = toon("Corr ceiling", (0.7, 0.72, 0.72), 0.05)
    door_m = toon("Corr door", (0.42, 0.4, 0.38), 0.05)
    pipe_m = toon("Pipe", (0.45, 0.42, 0.38), 0.05)
    cx = EX - EL / 2
    box((cx, EY, -0.05), (EL + 1, 2 * EW2 + 0.4, 0.1), floor_m, "Corr floor")
    box((cx, EY, EH + 0.05), (EL + 1, 2 * EW2 + 0.4, 0.1), ceil_m, "Corr ceiling")
    for sy in (-1, 1):
        box((cx, EY + sy * (EW2 + 0.1), EH / 2), (EL + 1, 0.2, EH), wall_m, "Corr wall")
        box((cx, EY + sy * (EW2 - 0.005), 0.9), (EL + 1, 0.02, 0.12), stripe, "Corr stripe")
        for k in range(4):
            u = 3.0 + 4.5 * k + (1.2 if sy > 0 else 0)
            box(E(u, sy * (EW2 - 0.01), 1.0), (0.95, 0.04, 2.0), door_m, "Corr door")
            ball(E(u - 0.35, sy * (EW2 - 0.05), 1.0), 0.04, toon("Knob", (0.75, 0.7, 0.5), 0.2), "Knob")
        rod(E(-0.5, sy * (EW2 - 0.18), EH - 0.2), E(EL + 0.5, sy * (EW2 - 0.18), EH - 0.2), 0.06, pipe_m, "Pipe")
    box((EX + 0.5, EY, EH / 2), (0.2, 2 * EW2 + 0.4, EH), wall_m, "Corr start wall")
    ew = EX - EL - 0.1
    box((ew, EY, EH / 2), (0.2, 2 * EW2 + 0.4, EH), wall_m, "Corr end wall")
    blue = toon("Blue door", (0.12, 0.3, 0.75), 0.25)
    piv = empty("Blue door hinge", E(EL - 0.05, -0.55, 0))
    parent_keep(box(E(EL - 0.05, 0.0, 1.05), (0.06, 1.1, 2.1), blue, "Blue door leaf"), piv)
    parent_keep(ball(E(EL - 0.12, 0.42, 1.0), 0.045, toon("Knob", (0.75, 0.7, 0.5), 0.2), "Blue knob"), piv)
    piv.rotation_mode = "XYZ"
    box(E(EL + 0.02, 0, 1.05) + Vector((-0.05, 0, 0)), (0.04, 1.12, 2.12), toon("Blue beyond", (0.08, 0.1, 0.14), 0.4),
        "Blue door dark")
    lamps = []
    for k, u in enumerate((2.0, 6.5, 11.0, 15.5, 20.0)):
        m = glow_mat(f"Corr lamp {k}", (0.85, 0.95, 0.9), 0.0 if k == 2 else 5.0)
        box(E(u, 0, EH - 0.03), (0.9, 0.18, 0.04), m, "Corr lamp")
        bpy.ops.object.light_add(type="POINT", location=E(u, 0, EH - 0.35))
        lt = no_cam(bpy.context.object)
        lt.data.energy = 0 if k == 2 else 22
        lt.data.color = (0.8, 0.95, 0.88)
        lt.data.shadow_soft_size = 0.4
        lamps.append((k, m, lt))
    return piv, lamps


def adult_hall():
    """the adults' hall: like the children's hall, darker, with a kitchen corner and the vent at the far end."""
    wall_m = toon("Adult wall", (0.66, 0.68, 0.7), 0.06)
    floor_m = toon("Adult floor", (0.42, 0.43, 0.45), 0.05)
    ceil_m = toon("Adult ceiling", (0.75, 0.76, 0.78), 0.06)
    cx = FX - FL / 2
    box((cx, FY, -0.15), (FL + 0.4, 2 * FW2 + 0.4, 0.3), floor_m, "Adult floor")
    box((cx, FY, FH + 0.1), (FL + 0.4, 2 * FW2 + 0.4, 0.2), ceil_m, "Adult ceiling")
    for sy in (-1, 1):
        box((cx, FY + sy * (FW2 + 0.1), FH / 2), (FL + 0.4, 0.2, FH), wall_m, "Adult side wall")
    # the door wall with the open doorway (the corridor beyond, where the red light and the beams come from)
    for sy in (-1, 1):
        box((FX + 0.1, FY + sy * (0.6 + (FW2 - 0.6) / 2), FH / 2), (0.2, FW2 - 0.6, FH), wall_m, "Adult door wall")
    box((FX + 0.1, FY, 2.2 + (FH - 2.2) / 2), (0.2, 1.2, FH - 2.2), wall_m, "Adult door lintel")
    box((FX + 1.6, FY, FH / 2), (0.2, 6.0, FH), toon("Corr wall", (0.6, 0.66, 0.62), 0.06), "Beyond wall")
    box((FX + 0.8, FY, -0.05), (1.6, 6.0, 0.1), toon("Corr floor", (0.3, 0.3, 0.32), 0.04), "Beyond floor")
    box((FX + 0.8, FY, FH + 0.05), (1.6, 6.0, 0.1), toon("Corr ceiling", (0.7, 0.72, 0.72), 0.05), "Beyond ceil")
    piv = empty("Adult door hinge", F(0.0, -0.6, 0))
    parent_keep(box(F(-0.03, 0.0, 1.05), (0.06, 1.15, 2.1), toon("Blue door", (0.12, 0.3, 0.75), 0.25),
                    "Adult door leaf"), piv)
    piv.rotation_mode = "XYZ"
    piv.rotation_euler = (0, 0, D(-100))                   # stands open into the corridor
    ex = FX - FL - 0.1
    box((ex, FY, FH / 2), (0.2, 2 * FW2, FH), wall_m, "Adult end wall")
    # kitchen corner at the far end, +Y side: steel counter, shelves, pots; the vent grille low in the end wall
    steel = toon("Kitchen steel", (0.7, 0.72, 0.74), 0.15)
    box(F(FL - 0.45, 2.6, 0.45), (0.85, 3.0, 0.9), steel, "Counter")
    box(F(FL - 0.1, 2.6, 1.6), (0.3, 3.0, 0.04), steel, "Shelf")
    for k in range(4):
        rod(F(FL - 0.1, 1.5 + 0.6 * k, 1.62), F(FL - 0.1, 1.5 + 0.6 * k, 1.82), 0.12,
            toon("Pot", (0.5, 0.52, 0.55), 0.1), "Pot")
    grille = toon("Grille", (0.35, 0.36, 0.38), 0.05)
    VY = -1.6
    box(F(FL - 0.02, VY, 0.45), (0.04, 0.85, 0.85), toon("Vent dark", (0.02, 0.02, 0.03), 0.0), "Vent hole")
    gpiv = empty("Grille hinge", F(FL - 0.05, VY - 0.42, 0.45))
    for k in range(6):
        parent_keep(box(F(FL - 0.07, VY - 0.3 + 0.12 * k, 0.45), (0.02, 0.03, 0.8), grille, "Grille slat"), gpiv)
    gpiv.rotation_mode = "XYZ"
    frame_m = toon("Bed frame", (0.9, 0.9, 0.92), 0.15)
    sheet = toon("Adult blanket", (0.6, 0.64, 0.7), 0.1)
    pillow = toon("Pillow", (0.97, 0.97, 0.97), 0.25)
    spots = []
    for u in F_BED_U:
        for side in (-1, 1):
            if u > FL - 3.5 and side > 0:
                continue                                   # the kitchen corner
            bed(F(u, side * (FW2 - 1.15), 0), side, frame_m, sheet, pillow)
            if (u, side) != MOM_BED:
                spots.append((u, side))
    lights = []
    for u in (3.0, 9.0, 15.0):
        box(F(u, 0, FH - 0.03), (0.5, 0.5, 0.04), glow_mat("Adult lamp", (0.75, 0.85, 1.0), 4.0), "Adult lamp")
        bpy.ops.object.light_add(type="POINT", location=F(u, 0, FH - 0.4))
        lt = no_cam(bpy.context.object)
        lt.data.energy = 20
        lt.data.color = (0.65, 0.75, 1.0)
        lt.data.shadow_soft_size = 0.6
        lights.append(lt)
    box(F(0.2, 1.5, FH - 0.45), (0.3, 0.5, 0.35), toon("Hall speaker", (0.25, 0.25, 0.27), 0.05), "Adult speaker")
    red_m = glow_mat("Adult red lamp", (1.0, 0.06, 0.04), 0.0)
    ball(F(0.12, 0, 2.55), 0.13, red_m, "Adult red lamp")
    bpy.ops.object.light_add(type="POINT", location=F(0.6, 0, 2.4))
    red_l = no_cam(bpy.context.object)
    red_l.data.energy = 0
    red_l.data.color = (1.0, 0.08, 0.05)
    red_l.data.shadow_soft_size = 0.3
    bpy.ops.object.light_add(type="SPOT", location=F(-1.2, 0, 2.2))     # the search beam out in the corridor
    beam = bpy.context.object
    beam.data.energy = 0
    beam.data.spot_size = D(22)
    beam.data.spot_blend = 0.3
    beam.data.color = (0.95, 0.97, 1.0)
    beam.rotation_mode = "XYZ"
    return spots, red_m, red_l, lights, beam, gpiv, VY


def vent():
    """a square steel duct along -X, the grille at its end, cold light outside."""
    m = toon("Duct steel", (0.55, 0.57, 0.6), 0.08)
    m2 = toon("Duct seam", (0.4, 0.42, 0.45), 0.05)
    L = 9.0
    h = GS / 2
    box((GX - L / 2, 0, -0.03), (L, GS + 0.1, 0.06), m, "Duct floor")
    box((GX - L / 2, 0, GS + 0.03), (L, GS + 0.1, 0.06), m, "Duct top")
    for sy in (-1, 1):
        box((GX - L / 2, sy * (h + 0.03), h), (L, 0.06, GS), m, "Duct side")
    for k in range(9):
        x = GX - 0.5 - k * 1.0
        box((x, 0, 0.005), (0.04, GS, 0.02), m2, "Duct seam")
        for sy in (-1, 1):
            box((x, sy * h, h), (0.04, 0.02, GS), m2, "Duct seam")
    box((GX + 0.3, 0, h), (0.06, GS + 0.1, GS + 0.1), toon("Duct back", (0.02, 0.02, 0.02), 0.0), "Duct back")
    gx = GX - L
    for k in range(7):
        box((gx, -h + 0.06 + k * 0.113, h), (0.03, 0.025, GS), toon("Grille", (0.35, 0.36, 0.38), 0.05),
            "Duct grille")
    box((gx - 0.3, 0, h), (0.05, 3, 3), glow_mat("Duct outside", (0.75, 0.82, 1.0), 3.0), "Duct light")
    bpy.ops.object.light_add(type="POINT", location=(gx + 0.4, 0, h))
    lt = no_cam(bpy.context.object)
    lt.data.energy = 8
    lt.data.color = (0.75, 0.82, 1.0)


def make_infected_veins(mom):
    """dark branching veins on Mom's right hand + forearm and up her neck (shown from the adults' hall on)."""
    m = toon("Veins", (0.12, 0.05, 0.12), 0.0)
    out = []
    el = mom.p["elbowR"]
    hp = mom.hand_world("R")
    s = mom.s
    rnd = random.Random(31)
    for k in range(6):
        a = hp + Vector((rnd.uniform(-0.03, 0.03), 0.055 * s, (0.03 + 0.05 * k) * s))
        b = a + Vector((rnd.uniform(-0.03, 0.03), 0.004, 0.06 * s))
        out.append(mom.add(rod(a, b, 0.006, m, "vein"), el))
    for k in range(5):
        a = hp + Vector((rnd.uniform(-0.04, 0.04), 0.06 * s, -0.04 * s + 0.02 * k))
        b = a + Vector((rnd.uniform(-0.04, 0.04), 0.004, 0.03))
        out.append(mom.add(rod(a, b, 0.005, m, "vein"), el))
    hc, R = mom.head_c, mom.R
    for sx in (-1, 1):                                       # up the neck and under the eyes
        a = hc + Vector((sx * 0.45 * R, 0.55 * R, -1.15 * R))
        out.append(mom.add(rod(a, a + Vector((sx * 0.08 * R, 0.1 * R, 0.55 * R)), 0.012 * R * 1.6, m, "vein neck"),
                           mom.p["head"]))
        e = hc + Vector((sx * 0.37 * R, 0.86 * R, -0.25 * R))
        out.append(mom.add(ball(e, 0.2 * R, toon("Dark eye ring", (0.62, 0.5, 0.55), 0.1), "eye ring",
                                scale=(1.1, 0.25, 0.45)), mom.p["head"]))
    return out


def grey_adult(i):
    tones = [(0.55, 0.56, 0.58), (0.62, 0.62, 0.6), (0.48, 0.5, 0.52)]
    skins = [(0.82, 0.68, 0.58), (0.7, 0.56, 0.46), (0.86, 0.74, 0.66), (0.62, 0.5, 0.42)]
    hairs = [(0.1, 0.07, 0.05), (0.3, 0.22, 0.15), (0.6, 0.6, 0.6), (0.15, 0.1, 0.07)]
    L = dict(skin=skins[i % 4], top=tones[i % 3], pants=tones[(i + 1) % 3], shoes=(0.2, 0.2, 0.2),
             hair=hairs[i % 4], iris=(0.6, 0.62, 0.62), lid=0.55, brow=1.1, width=1.0 + 0.05 * (i % 2))
    p = Person(f"Adult{i}", 0.95 + 0.05 * (i % 3), 0.2, L)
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


def mat_nodes(name):
    m = bpy.data.materials[name]
    nt = m.node_tree
    pr = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]
    em = [n for n in nt.nodes if n.type == "EMISSION"][0]
    return pr, em


# ================================================================== build
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, N
    scene.frame_step = 2

    print("build: people", flush=True)
    lena, mom, resc = make_lena(), make_mom(), make_rescuer()
    s1, s2 = make_stranger("Stranger 1", 1.06), make_stranger("Stranger 2", 1.0)
    lena_band = wrist_band(lena, "L", (0.96, 0.96, 0.96), 0.35, "۴۷")
    mom_band = wrist_band(mom, "R", (0.15, 0.35, 0.85), 0.5)
    veins = make_infected_veins(mom)
    # Mom's band in Lena's left hand (from T_BAND on)
    hp = lena.hand_world("L")
    held = lena.add(torus(hp + Vector((0, 0.05, -0.03)), 0.035, 0.012, toon("Band (0.15, 0.35, 0.85)",
                                                                             (0.15, 0.35, 0.85), 0.5), "held band",
                          (D(70), 0, 0)), lena.p["elbowL"])
    print("build: sets", flush=True)
    sitting, kid_red_m, kid_red_l, kid_lights, back_door = kid_hall()
    kids = [make_kid(i) for i in range(len(sitting))]
    blue_door, corr_lamps = corridor()
    spots, ad_red_m, ad_red_l, ad_lights, beam, grille, VY = adult_hall()
    rnd = random.Random(12)
    rnd.shuffle(spots)
    adult_spots = spots[:10]
    adults = [grey_adult(i) for i in range(len(adult_spots))]
    vent()
    BUSR, leaves, bus_lights, bus_beam = bus()
    hl_mats = []
    for o in [o for o in BUSR.children if o.name.startswith("Bus headlight")]:
        m = glow_mat(f"Headlight {len(hl_mats)}", (1.0, 0.95, 0.8), 0.0)
        o.data.materials.clear()
        o.data.materials.append(m)
        hl_mats.append(m)
    BUSR.location = (BUS_X, BUS_Y, 0)
    ground_and_road()
    gate_leaves, gate_red, WH = gate_wall()
    box(HATCH + Vector((0, 0, 0.4)), (0.1, 0.9, 0.8), toon("Hatch dark", (0.02, 0.02, 0.03), 0.0), "Hatch hole")
    hatch_lid = box(HATCH + Vector((0.45, 0.55, 0.05)), (0.8, 0.85, 0.04), toon("Grille", (0.35, 0.36, 0.38), 0.05),
                    "Hatch grille on the ground")
    hatch_lid.rotation_euler = (0, 0, D(20))
    for k in range(14):                                # a few dark pines beyond the road
        x = BUS_X + 8 + 4.5 * k
        for sy in (-1, 1):
            p = Vector((x + random.uniform(-1, 1), ROAD_Y + sy * random.uniform(9, 15), 0))
            rod(p, p + Vector((0, 0, 2.5)), 0.2, toon("Trunk", (0.22, 0.16, 0.12), 0.05), "Trunk")
            bpy.ops.mesh.primitive_cone_add(radius1=2.2, depth=6.0, location=p + Vector((0, 0, 5.0)), vertices=10)
            finish(bpy.context.object, toon("Pine a", (0.1, 0.2, 0.15), 0.06), "Pine")

    print("build: animation", flush=True)
    cam = make_camera(scene)
    cam.data.lens = 13
    arms = POVArms(cam)
    arms.reach = 1.1
    band_m = toon("My band", (1.0, 1.0, 1.0), 0.9)
    my_band = rod((0, 0, 0), (0, 0, 0.05), 0.084, band_m, "POV band")
    my_band.rotation_mode = "QUATERNION"
    parent_local(my_band, cam)

    show_at(lena_band[2:], [(T_FIST - 2.0, END + 2)])
    show_at(mom_band, [(0, T_BAND + 0.4)])
    show_at([held], [(T_BAND + 0.4, END + 2)])
    show_at(veins, [(C2, END + 2)])
    skin_pr, skin_em = mat_nodes("Mom skin")
    iris_pr, iris_em = mat_nodes("Mom iris")

    rnd = random.Random(3)
    shake = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) for _ in range(N + 3)]
    P = dict(lena=lena, mom=mom, s1=s1, s2=s2, resc=resc, VY=VY)

    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS
        Dd, Ee, Ff = t < C1, C1 <= t < C2, C2 <= t < C3
        Gg, Hh, Ii = C3 <= t < C4, C4 <= t < C5, t >= C5
        # ---------------- Mom turning: skin greys, irises go pale, then glow at the turn
        ill = seg(t, C2, T_TURNS)
        turn = seg(t, T_TURNS, T_TURNS + 1.2)
        sk = Vector((0.9, 0.66, 0.5)).lerp(Vector((0.66, 0.64, 0.6)), 0.75 * ill)
        kval(skin_pr.inputs["Base Color"], (*sk, 1), f)
        kval(skin_em.inputs["Color"], (*sk, 1), f)
        ir = Vector((0.35, 0.2, 0.1)).lerp(Vector((0.78, 0.82, 0.82)), min(1, 1.3 * ill))
        kval(iris_pr.inputs["Base Color"], (*ir, 1), f)
        kval(iris_em.inputs["Color"], (*ir, 1), f)
        kval(iris_em.inputs["Strength"], 0.13 + 25 * turn, f)
        # ---------------- the doors
        back_door.rotation_euler = (0, 0, D(-95) * seg(t, T_GO + 0.8, T_GO + 1.6))
        key(back_door, f, "rotation_euler")
        blue_door.rotation_euler = (0, 0, D(-100) * seg(t, T_BLUE, T_BLUE + 1.2))
        key(blue_door, f, "rotation_euler")
        grille.rotation_euler = (0, 0, D(80) * seg(t, T_FLEE + 1.6, T_FLEE + 2.2))
        key(grille, f, "rotation_euler")
        # ---------------- lights: children's hall red lamp; corridor flicker; adults' hall siren + beam
        red = 0.5 + 0.5 * (math.sin(t * 5) > -0.2)
        kval(kid_red_m.node_tree.nodes["Emission"].inputs["Strength"], 60 * red if Dd else 0, f)
        kid_red_l.data.energy = 220 * red if Dd else 0
        key(kid_red_l.data, f, "energy")
        for lt in kid_lights:
            lt.data.energy = 18 if Dd else 0
            key(lt.data, f, "energy")
        for k, m, lt in corr_lamps:
            on = 0.0 if k == 2 else (1.0 if k != 3 else (0.25 if math.sin(t * 23) + math.sin(t * 7.3) > 0.9 else 1.0))
            kval(m.node_tree.nodes["Emission"].inputs["Strength"], 5.0 * on if Ee else 0.0, f)
            lt.data.energy = 22 * on if Ee else 0
            key(lt.data, f, "energy")
        siren = seg(t, T_SIREN, T_SIREN + 0.2) * (0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.1))
        kval(ad_red_m.node_tree.nodes["Emission"].inputs["Strength"], 70 * siren if Ff else 0, f)
        ad_red_l.data.energy = 380 * siren if Ff else 0
        key(ad_red_l.data, f, "energy")
        for lt in ad_lights:
            lt.data.energy = (18 * (1 - 0.6 * seg(t, T_SIREN, T_SIREN + 0.3))) if Ff else 0
            key(lt.data, f, "energy")
        sweep = win(t, at("n5") - 0.3, T_TURNS + 2.0, 0.3)
        beam.data.energy = 2500 * sweep if Ff else 0
        ang = math.sin((t - at("n5")) * 1.3)
        tgt = F(3.0 + 2.0 * (1 + ang), 3.2 * ang, 0.4)
        d = tgt - beam.location
        beam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        key(beam.data, f, "energy")
        key(beam, f, "rotation_euler")
        # ---------------- the bus outside: one headlight, lamps inside
        for j, m in enumerate(hl_mats):
            kval(m.node_tree.nodes["Emission"].inputs["Strength"], 45.0 if (Hh or Ii) and j == 0 else 0.0, f)
        bus_beam.data.energy = 900 if Hh else 0
        key(bus_beam.data, f, "energy")
        for lt in bus_lights:
            lt.data.energy = (0 if "spill" in lt.name else (14 if Ii else 6)) if (Hh or Ii) else 0
            key(lt.data, f, "energy")
        door_open = 1.0 if (Hh or Ii) else 0.0
        for piv, j in leaves:
            piv.rotation_euler = (0, 0, (-1 if j == 0 else 1) * D(80) * door_open)
            key(piv, f, "rotation_euler")
        kval(gate_red.node_tree.nodes["Emission"].inputs["Strength"], 30 * red if Hh else 0, f)

        # ---------------- people
        kids_pose(kids, sitting, f, t, Dd)
        adults_pose(adults, adult_spots, f, t, Ff)
        lena_pose(lena, f, t, P, Dd, Ee, Ff, Gg, Hh, Ii)
        mom_pose(mom, f, t, Ff)
        strangers_pose(s1, s2, f, t, Dd, Ff)
        resc_pose(resc, f, t, Hh, Ii)
        cam_pose(cam, arms, my_band, f, t, shake, P, Dd, Ee, Ff, Gg, Hh, Ii)

    # ---------------- light: night everywhere; a dim moon outside
    bpy.ops.object.light_add(type="SUN", rotation=(D(55), D(15), D(-30)))
    sun = bpy.context.object
    sun.data.angle = D(8)
    sun.data.energy = 0.08
    sun.data.color = (0.55, 0.6, 0.9)
    setup_render(scene, samples=int(os.environ.get("SAMPLES", "12")), res=(540, 960), sky=(0.03, 0.04, 0.08),
                 sky_strength=1.0)
    scene.cycles.max_bounces = 3
    scene.cycles.transparent_max_bounces = 16
    scene.frame_set(1)
    return scene


# ================================================================== staging
def kids_pose(kids, sitting, f, t, Dd):
    for kd, (u_, side) in zip(kids, sitting):
        if Dd:
            kd.pose(f, t, H(u_, side * (HW2 - 1.95), 0), facing=0 if side < 0 else 180, sit=1, seat_h=0.5, lean=0,
                    hug=0.8, look=(-70 * side, 0), worry=1.6, talk=False)
        else:
            kd.pose(f, t, AWAY, facing=0, talk=False)


def adults_pose(adults, adult_spots, f, t, Ff):
    """they sit on the edge of their beds facing the side wall, staring; at the siren a few turn their heads
    slowly; at the turn some look round."""
    for i, (pp, (u_, side)) in enumerate(zip(adults, adult_spots)):
        if Ff:
            stir = seg(t, T_SIREN + 0.5 * i, T_SIREN + 2.0 + 0.5 * i) * (i % 3 == 0)
            pp.pose(f, t, F(u_, side * (FW2 - 0.75), 0), facing=0 if side > 0 else 180, sit=1, seat_h=0.5,
                    lean=0, look=(lerp(0, -side * 60, stir) + 3 * math.sin(t * 0.3 + i), -12 + 3 * math.sin(t * 0.2 + i)),
                    worry=0.2, talk=False, reach=(25, 0), reach2=(25, 0))
        else:
            pp.pose(f, t, AWAY, facing=0, talk=False)


MOM_SEAT = F(MOM_BED[0], MOM_BED[1] * (FW2 - 1.95), 0)


def mom_pose(mom, f, t, Ff):
    if not Ff:
        mom.pose(f, t, AWAY, facing=0, talk=False)
        return
    # sitting on her bed facing the wall; turns to us at Lena's shout; shows her hand; keeps Lena back; gives her
    # the band; gets up and walks to the doorway; stands there with her arms out; turns (head jerks, crouches)
    face_us = seg(t, at("lena2") + 0.2, at("mom1") + 0.4)
    if t < T_UP:
        hand_up = win(t, at("me2") + 0.4, at("n4", 1) + 0.2, 0.5)
        stop = win(t, at("mom3"), at("lena3", 1) + 0.3, 0.4)
        give = win(t, T_BAND - 0.5, T_BAND + 1.0, 0.4)
        shiver = 2.5 * math.sin(t * 31) * seg(t, at("n4"), T_UP)
        mom.pose(f, t, MOM_SEAT, facing=lerp_yaw(180, 20, face_us), sit=1, seat_h=0.5, lean=0,
                 reach=(lerp(lerp(25, 60, hand_up), 70, give), lerp(0, 25, give)),
                 reach2=(lerp(25, 85, stop), 0), look=(lerp(-50, 0, face_us) + shiver, lerp(-15, 5, face_us)),
                 worry=2.0 + 0.8 * stop)
    else:
        door_spot = F(1.6, 0.0, 0)
        u = seg(t, T_UP, T_UP + 3.0)
        p = (MOM_SEAT + Vector((0, 0.5, 0))).lerp(door_spot, u)
        face = yaw_to(door_spot - MOM_SEAT) if u < 0.99 else 270
        tr = seg(t, T_TURNS, T_TURNS + 1.0)
        jerk = 12 * math.sin(t * 17) * win(t, T_TURNS, T_TURNS + 2.5, 0.2)
        mom.pose(f, t, p, facing=face, run=0.35 * (0.01 < u < 0.99), run_rate=1.0, lean=-4,
                 reach=(lerp(lerp(10, 80, seg(t, T_UP + 2.5, T_UP + 3.5)), 120, tr), lerp(-50, -20, tr)),
                 reach2=(lerp(lerp(10, 80, seg(t, T_UP + 2.5, T_UP + 3.5)), 120, tr), lerp(50, 20, tr)),
                 look=(jerk, lerp(0, -25, tr) + jerk * 0.5), crouch=0.35 * tr, worry=2.5 * (1 - tr),
                 talk=None if tr < 0.1 else False)
        if tr > 0.05:                                   # the jaw drops open (the sound that is not her voice)
            mom.p["jaw"].rotation_euler = (-D(4) - D(38) * tr, 0, 0)
            mom.p["jaw"].keyframe_insert("rotation_euler", frame=f)


def strangers_pose(s1, s2, f, t, Dd, Ff):
    if Dd:                                              # walking in from the far door of the children's hall
        come = seg(t, 0.0, C1 + 2.0)
        for who, st in enumerate((s1, s2)):
            p = H(0.8, -0.45 + 0.9 * who, 0).lerp(H(15.0, -0.45 + 0.9 * who, 0), come)
            st.pose(f, t, p, facing=90, run=0.35, run_rate=1.0, lean=-3, reach=(60, 0), talk=False)
    elif Ff and t > T_SUITS:
        u = seg(t, T_SUITS, T_SUITS + 2.0)
        back = seg(t, T_TURNS + 0.4, T_TURNS + 1.6)
        for who, st in enumerate((s1, s2)):
            p0 = F(-2.5, -0.35 + 0.7 * who, 0)
            p1 = F(0.6 - 0.4 * who, -0.35 + 0.8 * who, 0)
            p = p0.lerp(p1, u).lerp(F(-0.8, -0.35 + 0.8 * who, 0), back)
            point = win(t, at("str1"), at("str1", 1) + 0.3, 0.3) * (who == 0)
            st.pose(f, t, p, facing=90, run=0.35 * ((0.01 < u < 0.99) or (0.01 < back < 0.99)), run_rate=1.0,
                    lean=-3 + 6 * back, reach=(lerp(70, 95, point), 0), reach2=(20 + 40 * back, 0), talk=False)
    else:
        for st in (s1, s2):
            st.pose(f, t, AWAY, facing=0, talk=False)


def lena_pose(lena, f, t, P, Dd, Ee, Ff, Gg, Hh, Ii):
    if Dd:
        front = H(HL - 1.5, -0.45, 0)
        go = seg(t, T_GO, C1 + 0.3)
        door = H(BACK_U, HW2 + 0.6, 0)
        p = front.lerp(H(BACK_U + 0.6, HW2 - 0.8, 0), seg(t, T_GO, T_GO + 2.2)).lerp(door, seg(t, T_GO + 2.2, C1 + 0.3))
        lena.pose(f, t, p, facing=lerp_yaw(270, 0, seg(t, T_TURN, T_GO + 0.5)), run=0.45 * (go > 0.01),
                  run_rate=1.7, worry=2.5, reach2=(55, 15) if go > 0.01 else None, look=(0, 15))
    elif Ee:
        cu = cam_u_E(t)
        p = E(cu + 0.15, -0.5, 0)
        ask = win(t, at("lena1"), at("lena1", 1), 0.3)
        lena.pose(f, t, p, facing=90, run=0.35 * (0.05 < seg(t, C1, T_BLUE) < 0.99), run_rate=1.6, worry=2.6,
                  reach2=(50, 25), look=(lerp(0, -55, ask), lerp(0, 25, ask)))
    elif Ff:
        start = F(0.8, -0.5, 0)
        by_mom = MOM_SEAT + Vector((0.2, 1.05, 0))
        u = seg(t, T_RUN, T_RUN + 1.6)
        back = win(t, at("mom3") + 0.3, at("lena3", 1) + 0.3, 0.6)
        p = start.lerp(by_mom, u).lerp(by_mom + Vector((0, 0.45, 0)), back)
        flee = seg(t, T_FLEE, T_FLEE + 2.4)
        tgt = F(FL - 0.8, P["VY"] + 0.2, 0)
        if t > T_FLEE:
            p = (by_mom + Vector((0, 0.1, 0))).lerp(tgt, flee)
        take = win(t, T_BAND - 0.3, T_BAND + 1.2, 0.3)
        lena.pose(f, t, p, facing=(yaw_to(by_mom - start) if u < 0.98 else 180) if t < T_FLEE else
                  (yaw_to(tgt - by_mom) if flee < 0.98 else 270),
                  run=0.45 * ((0.01 < u < 0.98) or (0.01 < flee < 0.98)), run_rate=1.7, worry=2.8,
                  reach=(lerp(30, 70, win(t, at("lena2"), at("lena2", 1) + 0.6, 0.3)), 0),
                  reach2=(lerp(30, 75, take), 10), look=(0, 15 + 10 * (t > T_TURNS)),
                  crouch=0.5 * seg(t, T_FLEE + 2.2, T_FLEE + 2.6))
    elif Ii:
        seat = Wb(3.0 + 1.05 * 2, -0.98, FLOOR - 0.05)
        fist = seg(t, T_FIST, T_FIST + 0.8)
        lena.pose(f, t, seat, facing=90, sit=1, seat_h=0.45, lean=0, hug=0.3 * (1 - fist), worry=2.8,
                  reach2=(lerp(40, 75, fist), lerp(0, -25, fist)), look=(lerp(-20, -40, fist), lerp(-10, -20, fist)))
    elif Hh:
        g = cam_ground_H(t)
        p = g + Vector((-0.4, 0.5, 0))
        lena.pose(f, t, p, facing=yaw_to(Wb(-1.0, BUS_HW + 0.6, 0) - p), run=0.45 * (t > T_OUT + 0.5),
                  run_rate=1.7, worry=2.5, reach2=(50, 15), look=(0, 10))
    else:
        lena.pose(f, t, AWAY, facing=0, talk=False)


def resc_pose(resc, f, t, Hh, Ii):
    if Hh:
        call = win(t, at("resc1"), at("resc1", 1), 0.3)
        resc.pose(f, t, Wb(-1.0, BUS_HW + 0.55, 0), facing=yaw_to(HATCH - Wb(-1.0, BUS_HW + 0.55, 0)),
                  wave=call, worry=1.6)
    elif Ii:
        resc.pose(f, t, Wb(1.3, -0.65, FLOOR - 0.05), facing=90, sit=1, seat_h=0.45, lean=0, reach=(70, -5),
                  reach2=(60, 5), worry=1.4, talk=False)
    else:
        resc.pose(f, t, AWAY, facing=0, talk=False)


def cam_u_E(t):
    return lerp(0.8, EL - 1.6, seg(t, C1 + 0.2, T_BLUE - 0.2))


def cam_ground_H(t):
    a = HATCH + Vector((0.9, 0, 0))
    b = Wb(-1.0, BUS_HW + 1.2, 0)
    return a.lerp(b, seg(t, T_OUT + 0.8, at("resc1", 1) + 0.4))


def cam_pose(cam, arms, my_band, f, t, shake, P, Dd, Ee, Ff, Gg, Hh, Ii):
    amp = 0.05
    hands = "low"
    lens = 13
    if Dd:
        spot = H(HL - 0.45, 0.3, EYE_)
        pos = spot
        yaw, pitch = look(pos, H(0.2, 0, 2.3))                   # the far door: the white suits come in
        k = seg(t, T_TURN, T_TURN + 0.6)
        y_, p_ = look(pos, P["lena"].p["root"].location + Vector((0, 0, 0.7)))
        yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
        go = seg(t, T_GO, C1 + 0.3)
        if go > 0:
            route = spot.lerp(H(BACK_U + 0.3, HW2 - 1.4, EYE_), seg(t, T_GO, T_GO + 2.0))
            route = route.lerp(H(BACK_U, HW2 + 0.9, EYE_), seg(t, T_GO + 2.0, C1 + 0.3))
            pos = route
            y_, p_ = look(pos, H(BACK_U, HW2 + 2.0, 1.3))
            k2 = seg(t, T_GO, T_GO + 0.8)
            yaw, pitch = lerp_yaw(yaw, y_, k2), lerp(pitch, p_, k2)
            hands = "hold"
            amp += 0.15
        amp += 0.3 * seg(t, 0, 0.5) * (1 - seg(t, 1.5, 2.5))
    elif Ee:
        u = cam_u_E(t)
        pos = E(u, 0.2, EYE_ + 0.025 * math.sin(t * 2 * math.pi * 1.7))
        yaw, pitch = look(pos, E(EL, 0.0, 1.2))
        ask = win(t, at("lena1"), at("lena1", 1), 0.4)
        y_, p_ = look(pos, P["lena"].p["root"].location + Vector((0, 0, 0.75)))
        yaw, pitch = lerp_yaw(yaw, y_, ask), lerp(pitch, p_, ask)
        door = win(t, at("n2") + 1.0, C2, 0.6)
        y_, p_ = look(pos, E(EL, 0, 1.1))
        yaw, pitch = lerp_yaw(yaw, y_, door), lerp(pitch, p_, door)
        hands = "hold"
        lens = 13
    elif Ff:
        walk = seg(t, C2 + 0.2, at("n3", 1) - 0.4)
        pos = F(lerp(0.4, 2.6, walk), 0.4, EYE_)
        yaw, pitch = look(pos, F(FL, 0, 1.3))
        sweep = seg(t, at("n3"), at("n3", 1))
        y_, p_ = look(pos, F(6.0 + 6 * sweep, (FW2 - 0.4) * math.sin(sweep * 2.2 * math.pi), 1.1))
        k = win(t, at("n3"), at("n3", 1) - 0.2, 0.5)
        yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
        # to Mom: kneel beside Lena in front of her bed
        near = seg(t, T_RUN + 0.4, T_RUN + 2.2)
        kneel_p = MOM_SEAT + Vector((-0.45, 1.25, 1.05))
        pos = pos.lerp(kneel_p, near)
        mom_face = P["mom"].p["head"].matrix_world.translation if False else MOM_SEAT + Vector((0, 0, 1.3))
        if near > 0:
            y_, p_ = look(pos, mom_face)
            yaw, pitch = lerp_yaw(yaw, y_, near), lerp(pitch, p_, near)
        # the hand (me2 .. n4 first half), the eyes (n4 second half)
        hand = win(t, at("me2") + 0.3, at("n4") + 0.45 * (at("n4", 1) - at("n4")), 0.5)
        y_, p_ = look(pos, MOM_SEAT + Vector((0.1, 0.4, 0.8)))
        yaw, pitch = lerp_yaw(yaw, y_, hand), lerp(pitch, p_, hand)
        eyes = win(t, at("n4") + 0.5 * (at("n4", 1) - at("n4")), at("n4", 1) + 0.3, 0.4)
        lens += 22 * hand + 30 * eyes
        # the siren: look at the door; the beam
        door = win(t, T_SIREN, at("n5", 1), 0.5)
        y_, p_ = look(pos, F(0, 0, 2.0))
        yaw, pitch = lerp_yaw(yaw, y_, door), lerp(pitch, p_, door)
        band = win(t, T_BAND - 0.4, T_BAND + 1.3, 0.4)
        y_, p_ = look(pos, MOM_SEAT + Vector((0.25, 0.8, 0.75)))
        yaw, pitch = lerp_yaw(yaw, y_, band), lerp(pitch, p_, band)
        # Mom gets up: stand up, follow her to the doorway, the suits
        stand = seg(t, T_UP, T_UP + 1.0)
        pos = pos.lerp(F(MOM_BED[0] + 1.2, 0.9, EYE_), stand)
        if t > T_UP:
            y_, p_ = look(pos, P["mom"].p["root"].location + Vector((0, 0, 1.4)))
            yaw, pitch = lerp_yaw(yaw, y_, stand), lerp(pitch, p_, stand)
        amp += 0.35 * win(t, T_TURNS, T_TURNS + 2.0, 0.2)
        # flee: run to the vent, look back once, then crouch at the grille
        fl = seg(t, T_FLEE, T_FLEE + 2.4)
        if fl > 0:
            a = F(MOM_BED[0] + 1.2, 0.9, EYE_)
            b = F(FL - 1.4, P["VY"] + 0.5, EYE_)
            pos = a.lerp(b, fl)
            y_, p_ = look(pos, F(FL, P["VY"], 0.6))
            yaw, pitch = lerp_yaw(yaw, y_, seg(t, T_FLEE, T_FLEE + 0.5)), lerp(pitch, p_, seg(t, T_FLEE, T_FLEE + 0.5))
            back = win(t, T_FLEE + 2.6, C3 - 0.6, 0.4)
            y_, p_ = look(pos, F(0.8, 0, 1.4))
            yaw, pitch = lerp_yaw(yaw, y_, back), lerp(pitch, p_, back)
            down = seg(t, C3 - 0.8, C3)
            pos = pos.lerp(F(FL - 1.0, P["VY"], 0.6), down)
            amp += 0.3 * (fl < 0.99)
        hands = "hold" if (win(t, T_RUN + 0.4, at("n4"), 0.3) > 0.5 and hand < 0.3) else "low"
    elif Gg:
        u = seg(t, C3, C4)
        pos = G(0.6 + 6.5 * u, 0.0, 0.42 + 0.02 * math.sin(t * 2 * math.pi * 1.3))
        yaw, pitch = 90, -3
        hands = "crawl"
        amp += 0.1
    elif Hh:
        up = seg(t, T_OUT, T_OUT + 0.8)
        g = cam_ground_H(t)
        pos = g + Vector((0, 0, lerp(0.5, EYE_, up) + 0.03 * math.sin(t * 2 * math.pi * 1.7) * (t > T_OUT + 0.8)))
        yaw, pitch = look(pos, Wb(-1.0, BUS_HW + 0.6, 1.2))
        if t < T_OUT:
            yaw, pitch = look(pos, Wb(-3, 0, 0.8))
        amp += 0.1
    else:
        seat = Wb(3.0 + 1.05 * 2 + 0.15, -0.15, FLOOR + 1.25)
        pos = seat
        lh = Wb(3.0 + 1.05 * 2 - 0.3, -0.8, FLOOR + 0.75)
        yaw, pitch = look(pos, P["lena"].p["root"].location + Vector((0, 0, 0.85)))
        k = seg(t, T_FIST - 0.3, T_FIST + 0.6)
        y_, p_ = look(pos, lh)
        yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
        lens = 13 + 20 * k * (1 - seg(t, at("lena5") + 0.5, at("lena5") + 1.5))
        y_, p_ = look(pos, P["lena"].p["root"].location + Vector((0, 0, 0.85)))
        k2 = seg(t, at("lena5") + 0.5, at("lena5") + 1.5)
        yaw, pitch = lerp_yaw(yaw, y_, k2), lerp(pitch, p_, k2)
        amp += 0.05
    cam.data.lens = lens
    cam.data.keyframe_insert("lens", frame=f)
    sx_, sy_, sz_ = shake[f]
    cam.location = pos
    cam.rotation_euler = (D(90 + pitch + sx_ * amp), D(sy_ * amp * 0.6), D(yaw + sz_ * amp))
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    if hands == "hold":                                     # my left hand holds Lena's
        R_, L_ = (0.28, -0.5, -0.45), (-0.3, -0.42, -0.62)
    elif hands == "crawl":
        ph = math.sin(t * 2 * math.pi * 1.3)
        R_, L_ = (0.22, -0.3 + 0.05 * ph, -0.55 - 0.1 * ph), (-0.22, -0.3 - 0.05 * ph, -0.55 + 0.1 * ph)
    else:
        R_, L_ = (0.28, -0.5, -0.45), (-0.3, -0.5, -0.45)
    arms.set(f, "R", R_)
    arms.set(f, "L", L_)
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


if __name__ == "__main__":
    sc = build()
    if arg("--save"):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "scene6.blend"))
    if arg("--still"):
        os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
        for fr_ in str(arg("--still")).split(","):
            sc.frame_set(int(fr_))
            sc.render.filepath = os.path.join(HERE, "test", f"s6_{int(fr_):04d}.png")
            bpy.ops.render.render(write_still=True)
