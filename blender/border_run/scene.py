"""
«شبِ مرز» — night.  I drive the Saina down the highway, Raha beside me; a helicopter finds us with its
searchlight; at the border checkpoint the guards shout, then shoot: three bullets star the windscreen; we smash
the barrier.  Lights off, onto a dirt track, brake among the trees; out of the car and run into the forest under
the sweeping searchlight, until a forest house with a lit window, and someone moving inside.  Black.

Car coordinates: the car stands still at the origin (x right, y forward, z up, ground z=0); the world moves.
    ../cast/vendor/venv/bin/python scene.py --save | --still 49,361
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
from lib5 import build_helicopter  # noqa: E402

random.seed(31)
T = KEY_OF
FPS = 24
N_FR = int(END * FPS)
EYE = Vector((-0.37, -0.32, 1.17))            # my eyes behind the wheel
WHEEL_C = Vector((-0.37, 0.12, 0.93))         # steering wheel centre
WHEEL_TILT = 62                               # degrees from vertical towards me


def at(key, k=0):
    return T[key][k]


def yaw_to(d):
    return math.degrees(math.atan2(-d.x, d.y)) % 360


def pitch_to(d):
    return math.degrees(math.atan2(d.z, d.xy.length))


def lerp_yaw(a, b, u):
    d = (b - a + 180) % 360 - 180
    return a + d * u


# ---------------------------------------------------------------- story beats (seconds)
HELI_IN = at("r2") - 1.4                     # rotor noise; it comes in from behind-left
SEARCH_T = at("r2") - 0.3                    # the searchlight hits us
SHOTS = [at("r5") - 1.8, at("r5") - 1.3, at("r5") - 0.75]
BREAK_T = at("n4") - 1.2                     # through the barrier
LIGHTS_OFF = at("r7", 1) + 0.3
BLINK0 = at("r7") + 0.4                      # right indicator
CUT_T = at("r8") - 4.0 + 1.6                 # cut to the dirt track
STOP_T = at("r8") - 0.4                      # stopped among the trees
EXIT0, EXIT1 = at("r8", 1) + 0.1, at("r8", 1) + 1.7     # door open, out of the car
RUN1 = at("r9") - 1.2                        # at the edge of the clearing
BLACK_T = at("n6", 1) + 0.4


def kmh(t):
    v = lerp(138, 146, seg(t, 0, at("n2", 1)))
    v = lerp(v, 168, seg(t, at("r4"), at("n3", 1)))          # floor it
    v = lerp(v, 150, seg(t, BREAK_T, BREAK_T + 0.4))         # the barrier
    v = lerp(v, 120, seg(t, at("r7"), LIGHTS_OFF + 0.6))
    if t >= CUT_T:
        v = lerp(55, 0, seg(t, CUT_T, STOP_T))
    return v


_S = [0.0]
for _f in range(1, N_FR + 4):
    _S.append(_S[-1] + kmh((_f - 1) / FPS) / 3.6 / FPS)


def travelled(t):
    return _S[max(0, min(len(_S) - 1, int(round(t * FPS))))]


CP = travelled(BREAK_T) + 2.3                 # the barrier (world y) — the bumper hits it at BREAK_T
ODO0 = 48213.4                                # km on the odometer at the start


def rpm(t):
    v = kmh(t)
    if v < 1:
        return 0.85
    return min(7.6, 1.2 + v / 34.0 + 0.15 * math.sin(t * 3.1))


def steer(t):
    """steering wheel angle (degrees, + = left)"""
    a = 4 * math.sin(t * 0.7) + 2 * math.sin(t * 1.9)
    a += -18 * seg(t, BREAK_T - 0.3, BREAK_T) * (1 - seg(t, BREAK_T + 0.2, BREAK_T + 0.9))
    a += -70 * seg(t, LIGHTS_OFF + 0.2, CUT_T) * (1 - seg(t, CUT_T, CUT_T + 1.2))
    a += 25 * seg(t, CUT_T + 0.5, STOP_T - 0.8) * (1 - seg(t, STOP_T - 0.8, STOP_T))
    return a


# ================================================================ the car


def text_obj(body, size, mat, name, extrude=0.0):
    bpy.ops.object.text_add(location=(0, 0, 0))
    o = bpy.context.object
    o.data.body = body
    o.data.size = size
    o.data.align_x = "CENTER"
    o.data.align_y = "CENTER"
    o.data.extrude = extrude
    o.data.materials.append(mat)
    o.name = name
    return o


def gauge(name, centre, radius, labels, vmax, unit, tilt):
    """a round dial on the cluster: face, ring, ticks, numbers, needle (pivot returned)"""
    root = empty(name, centre)
    root.rotation_euler = (D(90 - tilt), 0, 0)          # face looks back towards me
    black = toon("Gauge face", (0.02, 0.02, 0.025), 0.0)
    white = glow_mat("Gauge white", (0.95, 0.95, 0.95), 2.2)
    red = glow_mat("Gauge red", (1.0, 0.25, 0.12), 4.0)
    face = ball((0, 0, 0), radius, black, f"{name} face", scale=(1, 1, 0.05), seg=40)
    parent_keep(face, root)
    face.location = (0, 0, 0)
    bpy.ops.mesh.primitive_torus_add(location=(0, 0, 0.004), major_radius=radius * 0.97, minor_radius=radius * 0.025,
                                     major_segments=64, minor_segments=6)
    ring = finish(bpy.context.object, white, f"{name} ring")
    parent_local(ring, root)
    ring.location = (0, 0, 0.004)
    n = len(labels)
    for k in range(4 * (n - 1) + 1):
        a = D(225 - 270 * k / (4 * (n - 1)))
        major = k % 4 == 0
        r0, r1 = radius * (0.76 if major else 0.84), radius * 0.92
        tk = rod((r0 * math.cos(a), r0 * math.sin(a), 0.006), (r1 * math.cos(a), r1 * math.sin(a), 0.006),
                 radius * (0.022 if major else 0.012), white, f"{name} tick")
        parent_local(tk, root)
        tk.location = Vector(((r0 + r1) / 2 * math.cos(a), (r0 + r1) / 2 * math.sin(a), 0.006))
        if major:
            lab = text_obj(labels[k // 4], radius * 0.2, white, f"{name} label")
            parent_local(lab, root)
            lab.location = (radius * 0.58 * math.cos(a), radius * 0.58 * math.sin(a), 0.006)
    u = text_obj(unit, radius * 0.13, white, f"{name} unit")
    parent_local(u, root)
    u.location = (0, -radius * 0.48, 0.006)
    piv = empty(f"{name} needle pivot")
    parent_local(piv, root)
    piv.location = (0, 0, 0.012)
    nd = box((radius * 0.38, 0, 0), (radius * 0.86, radius * 0.045, 0.004), red, f"{name} needle")
    parent_local(nd, piv)
    nd.location = (radius * 0.3, 0, 0)
    cap = ball((0, 0, 0), radius * 0.09, toon("Needle cap", (0.15, 0.15, 0.15), 0.1), f"{name} cap", scale=(1, 1, 0.4))
    parent_local(cap, piv)
    cap.location = (0, 0, 0.003)
    piv.rotation_mode = "XYZ"
    return root, piv, vmax


def tiger_emblem(parent, loc):
    """the Saina badge: a round chrome badge with a tiger head and SAINA under it"""
    root = empty("Saina badge")
    chrome = toon("Badge chrome", (0.8, 0.82, 0.85), 0.5)
    dark = toon("Badge dark", (0.05, 0.05, 0.06), 0.05)
    orange = toon("Tiger orange", (0.98, 0.55, 0.1), 0.45)
    stripe = toon("Tiger stripe", (0.03, 0.03, 0.03), 0.0)
    whitem = toon("Tiger white", (0.97, 0.95, 0.9), 0.5)
    parts = [ball((0, 0, 0), 0.052, chrome, "Badge rim", scale=(1, 1, 0.12), seg=36),
             ball((0, 0, 0.003), 0.045, dark, "Badge base", scale=(1, 1, 0.12), seg=36),
             ball((0, 0.008, 0.007), 0.022, orange, "Tiger head", scale=(1.1, 1.0, 0.25), seg=24),
             ball((-0.016, 0.026, 0.007), 0.007, orange, "Tiger ear", scale=(1, 1, 0.3)),
             ball((0.016, 0.026, 0.007), 0.007, orange, "Tiger ear", scale=(1, 1, 0.3)),
             ball((0, 0.0, 0.011), 0.01, whitem, "Tiger muzzle", scale=(1.3, 0.9, 0.3)),
             ball((-0.008, 0.012, 0.012), 0.003, glow_mat("Tiger eye", (0.4, 1.0, 0.3), 3.0), "Tiger eye"),
             ball((0.008, 0.012, 0.012), 0.003, glow_mat("Tiger eye", (0.4, 1.0, 0.3), 3.0), "Tiger eye"),
             ball((0, 0.004, 0.013), 0.0028, stripe, "Tiger nose")]
    for sx in (-1, 1):
        for k in range(3):
            st = box((sx * (0.012 + 0.004 * k), 0.02 - 0.006 * k, 0.011), (0.006, 0.0015, 0.001), stripe, "Tiger stripe")
            st.rotation_euler = (0, 0, D(sx * (20 + 12 * k)))
            parts.append(st)
    st = box((0, 0.022, 0.011), (0.0015, 0.008, 0.001), stripe, "Tiger stripe")
    parts.append(st)
    word = text_obj("SAINA", 0.012, chrome, "Saina word")
    word.location = (0, -0.025, 0.007)
    parts.append(word)
    for o in parts:
        parent_keep(o, root)
    parent_local(root, parent)
    root.location = loc
    return root


def build_car():
    body = toon("Car body", (0.16, 0.2, 0.28), 0.12)
    dash_m = toon("Dashboard", (0.07, 0.07, 0.08), 0.05)
    trim = toon("Trim", (0.18, 0.18, 0.2), 0.1)
    seat_m = toon("Seat", (0.1, 0.1, 0.12), 0.08)
    roof_m = toon("Headliner", (0.025, 0.025, 0.03), 0.0)
    # hood, dashboard, cluster hood, centre console, roof, pillars, doors, seats
    hood = box((0, 1.55, 0.86), (1.65, 1.6, 0.08), body, "Hood", bevel=0.04)
    hood.rotation_euler = (D(-4), 0, 0)
    box((0, 0.72, 0.78), (1.6, 0.42, 0.26), dash_m, "Dashboard", bevel=0.05)
    box((0, 0.55, 0.88), (1.6, 0.12, 0.1), dash_m, "Dash top", bevel=0.04)
    box((-0.37, 0.38, 1.12), (0.5, 0.18, 0.05), dash_m, "Cluster hood", bevel=0.02)
    box((-0.37, 0.4, 1.0), (0.5, 0.1, 0.2), dash_m, "Cluster pod", bevel=0.03)
    box((0.02, 0.35, 0.55), (0.28, 0.6, 0.35), trim, "Console", bevel=0.04)
    box((0, -0.3, 1.46), (1.6, 1.7, 0.05), roof_m, "Roof lining")
    for sx in (-1, 1):
        rod((sx * 0.78, 0.92, 0.9), (sx * 0.72, 0.38, 1.44), 0.05, trim, "A pillar")
        box((sx * 0.8, -0.2, 0.62), (0.06, 1.5, 0.55), trim, "Door panel")
        box((sx * 0.8, -0.2, 0.92), (0.07, 1.5, 0.05), dash_m, "Door sill")
    door = empty("Driver door hinge", (-0.8, 0.55, 0.6))
    for o in list(bpy.data.objects):
        if o.name.startswith("Door panel") and o.location.x < 0:
            parent_keep(o, door)
    door.rotation_mode = "XYZ"
    for x in (-0.37, 0.4):
        box((x, -0.5, 0.45), (0.5, 0.5, 0.12), seat_m, "Seat cushion", bevel=0.04)
        box((x, -0.78, 0.85), (0.5, 0.12, 0.75), seat_m, "Seat back", bevel=0.04)
    # rear-view mirror
    box((0.0, 0.32, 1.33), (0.24, 0.03, 0.07), dash_m, "Mirror", bevel=0.01)
    box((0.0, 0.305, 1.33), (0.22, 0.005, 0.055), toon("Mirror glass", (0.2, 0.24, 0.32), 0.4), "Mirror glass")
    # windscreen glass (the cracks live on it)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.66, 1.17))
    glass = bpy.context.object
    glass.name = "Windscreen"
    glass.scale = (1.5, 0.62, 1)
    glass.rotation_euler = (D(-60), 0, 0)
    m = bpy.data.materials.new("Windscreen glass")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.06
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.5, 0.6, 0.7, 1)
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    glass.data.materials.append(m)
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    glass.visible_shadow = False
    # instrument cluster: speedometer, rev counter, indicator arrows, warning lamps, odometer
    clus = empty("Cluster", (-0.37, 0.36, 1.03))
    back = box((0, 0.02, 0), (0.42, 0.02, 0.16), toon("Cluster back", (0.03, 0.03, 0.035), 0.0), "Cluster back",
               bevel=0.01)
    parent_keep(back, clus)
    spd = gauge("Speedometer", (-0.465, 0.345, 1.035), 0.072, [str(v) for v in range(0, 241, 40)], 240, "km/h", 12)
    tac = gauge("Rev counter", (-0.275, 0.345, 1.035), 0.072, [str(v) for v in range(0, 9)], 8, "x1000 rpm", 12)
    green = glow_mat("Indicator green", (0.2, 1.0, 0.35), 6.0)
    arrows = []
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cone_add(radius1=0.011, depth=0.016, vertices=3, location=(-0.37 + sx * 0.022, 0.342, 1.085))
        a = finish(bpy.context.object, green, "Indicator arrow")
        a.rotation_euler = (D(90 - 12), D(sx * -90), 0)
        arrows.append((sx, a))
    amber = ball((-0.37, 0.342, 0.985), 0.006, glow_mat("Fuel lamp", (1.0, 0.65, 0.1), 6.0), "Fuel lamp")
    beam_lamp = ball((-0.4, 0.342, 0.985), 0.006, glow_mat("Beam lamp", (0.2, 0.5, 1.0), 6.0), "Beam lamp")
    red_lamp = ball((-0.34, 0.342, 0.985), 0.006, glow_mat("Brake lamp", (1.0, 0.1, 0.05), 6.0), "Brake lamp")
    # odometer: six digits under the speedometer, each a stack of 0..9 shown one at a time
    lcd = toon("Odometer back", (0.08, 0.12, 0.1), 0.3)
    odo_back = box((-0.465, 0.344, 0.99), (0.07, 0.004, 0.016), lcd, "Odometer back")
    odo_back.rotation_euler = (D(-12), 0, 0)
    digit_m = glow_mat("Odometer digit", (0.75, 1.0, 0.8), 3.0)
    odo = []
    for pos in range(6):
        stack = []
        for d in range(10):
            o = text_obj(str(d), 0.012, digit_m, f"Odo {pos} {d}")
            o.location = (-0.465 - 0.025 + pos * 0.0098, 0.341, 0.99)
            o.rotation_euler = (D(90 - 12), 0, 0)
            stack.append(o)
        odo.append(stack)
    # steering wheel with the Saina badge
    wheel = empty("Steering wheel", WHEEL_C)
    wheel.rotation_mode = "XYZ"
    wheel.rotation_euler = (D(90 - WHEEL_TILT), 0, 0)
    spin = empty("Wheel spin")
    parent_local(spin, wheel)
    spin.rotation_mode = "XYZ"
    rim_m = toon("Wheel rim", (0.04, 0.04, 0.045), 0.05)
    bpy.ops.mesh.primitive_torus_add(location=(0, 0, 0), major_radius=0.19, minor_radius=0.018, major_segments=64,
                                     minor_segments=12)
    rim = finish(bpy.context.object, rim_m, "Wheel rim", smooth=True)
    parent_local(rim, spin)
    rim.location = (0, 0, 0)
    for a in (180, 0, -90):
        r = 0.18
        sp = rod((0, 0, 0), (r * math.cos(D(a)), r * math.sin(D(a)), 0), 0.014, rim_m, "Spoke")
        parent_local(sp, spin)
        sp.location = (r / 2 * math.cos(D(a)), r / 2 * math.sin(D(a)), 0)
    hub = ball((0, 0, 0), 0.07, rim_m, "Wheel hub", scale=(1, 1, 0.35))
    parent_local(hub, spin)
    hub.location = (0, 0, 0.01)
    tiger_emblem(spin, (0, 0, 0.032))
    wheel_parts = [wheel]
    # my hands on the rim (10 and 2 o'clock) and forearms to the seat
    skin = toon("My skin", (0.93, 0.7, 0.52), 0.35)
    sleeve = toon("My sleeve", (0.16, 0.42, 0.2), 0.3)
    hands = []
    for side, a in (("L", 150), ("R", 30)):
        h = ball((0, 0, 0), 0.045, skin, f"My hand {side}", scale=(0.9, 1.1, 0.75))
        parent_local(h, spin)
        h.location = (0.19 * math.cos(D(a)), 0.19 * math.sin(D(a)), 0.02)
        th = ball((0, 0, 0), 0.018, skin, f"My thumb {side}")
        parent_local(th, spin)
        th.location = (0.17 * math.cos(D(a)), 0.17 * math.sin(D(a)) - 0.01, 0.035)
        fa = rod((0, 0, 0), (0, 0, 1), 0.04, sleeve, f"My forearm {side}")
        cf = rod((0, 0, 0), (0, 0, 1), 0.043, toon("My cuff", (0.92, 0.86, 0.66), 0.35), f"My cuff {side}")
        hands.append((side, h, th, fa, cf))
    # headlights (spots on the bumper) and the dash glow on my hands
    heads = []
    for sx in (-0.65, 0.65):
        bpy.ops.object.light_add(type="SPOT", location=(sx, 2.3, 0.7), rotation=(D(84), 0, 0))
        l_ = no_cam(bpy.context.object)
        l_.data.energy = 25000
        l_.data.spot_size = D(55)
        l_.data.spot_blend = 0.6
        l_.data.color = (1.0, 0.95, 0.85)
        heads.append(l_)
    bpy.ops.object.light_add(type="POINT", location=(-0.37, 0.25, 0.95))
    dash_glow = no_cam(bpy.context.object)
    dash_glow.data.energy = 4
    dash_glow.data.color = (0.6, 0.8, 1.0)
    return dict(glass=glass, spd=spd, tac=tac, arrows=arrows, amber=amber, beam_lamp=beam_lamp, red_lamp=red_lamp,
                odo=odo, wheel=wheel, spin=spin, hands=hands, heads=heads, door=door)


def build_cracks(glass):
    """three bullet holes with spider-web cracks, plus the long crack from the barrier (glass-local coords)"""
    ink = toon("Crack dark", (0.05, 0.05, 0.06), 0.0)
    shine = glow_mat("Crack shine", (0.9, 0.95, 1.0), 2.5)
    rr = random.Random(9)
    holes = []
    for k, (u, v) in enumerate(((-0.05, 0.08), (0.12, -0.02), (-0.22, -0.12))):
        root = empty(f"Bullet hole {k}")
        parent_local(root, glass)
        root.location = (u, v, 0.002)
        parts = [ball((0, 0, 0), 0.008, ink, "Hole", scale=(1, 1, 0.2)),
                 ball((0, 0, -0.0005), 0.018, shine, "Hole ring", scale=(1, 1, 0.05))]
        for j in range(11):
            a = rr.uniform(0, 6.28)
            ln = rr.uniform(0.07, 0.2)
            pts = [Vector((0, 0, 0))]
            for s in range(4):
                a += rr.uniform(-0.35, 0.35)
                pts.append(pts[-1] + Vector((math.cos(a), math.sin(a), 0)) * ln / 4)
            for p0, p1 in zip(pts, pts[1:]):
                parts.append(rod(p0, p1, 0.0016, shine if j % 3 else ink, "Crack"))
        for ring_r in (0.035, 0.07):
            for j in range(8):
                a0 = j * 0.785 + rr.uniform(-0.2, 0.2)
                p0 = Vector((math.cos(a0), math.sin(a0), 0)) * ring_r * rr.uniform(0.85, 1.15)
                p1 = Vector((math.cos(a0 + 0.6), math.sin(a0 + 0.6), 0)) * ring_r * rr.uniform(0.85, 1.15)
                parts.append(rod(p0, p1, 0.0012, shine, "Crack ring"))
        for o in parts:
            parent_local(o, root)
        holes.append(root)
    long_root = empty("Long crack")
    parent_local(long_root, glass)
    long_root.location = (0.42, 0.2, 0.002)
    p = Vector((0, 0, 0))
    a = D(200)
    parts = []
    for s in range(14):
        a += rr.uniform(-0.25, 0.25)
        q = p + Vector((math.cos(a), math.sin(a), 0)) * 0.045
        parts.append(rod(p, q, 0.0018, shine, "Long crack"))
        if s % 4 == 2:
            b = a + rr.choice((-1, 1)) * 0.9
            parts.append(rod(q, q + Vector((math.cos(b), math.sin(b), 0)) * 0.06, 0.0013, shine, "Long crack"))
        p = q
    for o in parts:
        parent_local(o, long_root)
    return holes, long_root


# ================================================================ the world


def build_highway():
    w = empty("Highway")
    asphalt = toon("Asphalt", (0.09, 0.09, 0.1), 0.04)
    paint = toon("Road paint", (0.92, 0.92, 0.88), 0.4)
    rail = toon("Guard rail", (0.55, 0.57, 0.6), 0.2)
    grass = toon("Verge", (0.06, 0.09, 0.06), 0.03)
    L0, L1 = -60, CP + 700
    parts = [box((0, (L0 + L1) / 2, -0.02), (14, L1 - L0, 0.04), asphalt, "Road"),
             box((-40, (L0 + L1) / 2, -0.05), (52, L1 - L0, 0.04), grass, "Verge"),
             box((40, (L0 + L1) / 2, -0.05), (52, L1 - L0, 0.04), grass, "Verge")]
    for sx in (-6.4, 6.4):
        parts.append(box((sx, (L0 + L1) / 2, 0.005), (0.15, L1 - L0, 0.01), paint, "Edge line"))
        parts.append(box((sx * 1.12, (L0 + L1) / 2, 0.7), (0.06, L1 - L0, 0.3), rail, "Guard rail"))
    y = L0
    while y < L1:
        parts.append(box((1.75, y, 0.005), (0.15, 3.0, 0.01), paint, "Lane dash"))
        parts.append(box((-1.75, y, 0.005), (0.15, 3.0, 0.01), paint, "Lane dash"))
        y += 12
    y = L0
    pole = toon("Lamp pole", (0.3, 0.3, 0.32), 0.1)
    head = glow_mat("Street lamp", (1.0, 0.72, 0.35), 18.0)
    while y < L1:
        for sx in (-1, 1):
            if (int(y) // 45) % 2 == (0 if sx < 0 else 1):
                parts.append(rod((sx * 7.6, y, 0), (sx * 7.6, y, 8.5), 0.09, pole, "Lamp pole"))
                parts.append(rod((sx * 7.6, y, 8.5), (sx * 6.0, y, 8.7), 0.06, pole, "Lamp arm"))
                parts.append(box((sx * 5.9, y, 8.6), (0.6, 0.25, 0.12), head, "Lamp head"))
        y += 45
    rr = random.Random(3)
    tree_m = [toon("Pine dark", (0.03, 0.07, 0.05), 0.02), toon("Pine darker", (0.02, 0.05, 0.04), 0.02)]
    y = L0
    while y < L1:
        for sx in (-1, 1):
            x = sx * rr.uniform(12, 40)
            h = rr.uniform(6, 13)
            bpy.ops.mesh.primitive_cone_add(radius1=h * 0.28, depth=h, location=(x, y + rr.uniform(-4, 4), h / 2), vertices=7)
            parts.append(finish(bpy.context.object, rr.choice(tree_m), "Pine"))
        y += rr.uniform(9, 16)
    # the checkpoint: canopy, booth, barrier, cones, guards placed by build()
    steel = toon("Checkpoint steel", (0.45, 0.47, 0.5), 0.15)
    white = toon("Barrier white", (0.95, 0.95, 0.92), 0.4)
    redm = toon("Barrier red", (0.85, 0.08, 0.06), 0.35)
    for sx in (-7.0, 7.0):
        parts.append(rod((sx, CP + 6, 0), (sx, CP + 6, 6.2), 0.18, steel, "Canopy post"))
        parts.append(rod((sx, CP - 6, 0), (sx, CP - 6, 6.2), 0.18, steel, "Canopy post"))
    parts.append(box((0, CP, 6.4), (15, 13, 0.4), toon("Canopy", (0.75, 0.76, 0.78), 0.15), "Canopy"))
    for k in range(4):
        parts.append(box((-4.5 + 3 * k, CP, 6.18), (1.6, 0.5, 0.06), glow_mat("Canopy light", (0.85, 0.95, 1.0), 10.0),
                         "Canopy light"))
    parts.append(box((8.6, CP - 1.5, 1.3), (2.2, 3.0, 2.6), toon("Booth", (0.82, 0.8, 0.72), 0.15), "Booth"))
    parts.append(box((7.47, CP - 1.5, 1.6), (0.05, 2.2, 1.0), glow_mat("Booth window", (1.0, 0.85, 0.55), 3.0),
                     "Booth window"))
    parts.append(rod((7.2, CP, 0), (7.2, CP, 1.05), 0.12, steel, "Barrier post"))
    parts.append(ball((7.2, CP, 2.2), 0.18, glow_mat("Stop light", (1.0, 0.08, 0.05), 25.0), "Stop light"))
    parts.append(rod((7.2, CP, 1.05), (7.2, CP, 2.0), 0.06, steel, "Light post"))
    for k in range(7):
        x = -5.5 + 1.8 * k
        bpy.ops.mesh.primitive_cone_add(radius1=0.18, depth=0.55, location=(x, CP - 5, 0.27), vertices=12)
        parts.append(finish(bpy.context.object, toon("Cone", (1.0, 0.42, 0.05), 0.4), "Cone"))
        if abs(x) > 1.6:
            parts.append(box((x, CP - 5, 0.33), (0.32, 0.32, 0.06), white, "Cone band"))
    for o in parts:
        parent_keep(o, w)
    # the barrier arm in three pieces (they fly off when we hit it)
    arm = []
    for k in range(3):
        root = empty(f"Barrier piece {k}", (7.0 - 2.6 * (k + 0.5), CP, 1.0))
        for j in range(4):
            seg_ = box((7.0 - 2.6 * k - 0.65 * (j + 0.5), CP, 1.0), (0.64, 0.12, 0.14), redm if j % 2 else white,
                       "Barrier stripe")
            parent_keep(seg_, root)
        root.rotation_mode = "XYZ"
        parent_keep(root, w)
        arm.append(root)
    return w, arm


def build_forest():
    """the dirt track and the forest (placed far to the side; the camera is moved there at the cut)"""
    w = empty("Forest")
    rr = random.Random(5)
    dirt = toon("Dirt track", (0.2, 0.16, 0.12), 0.04)
    floor = toon("Forest floor", (0.06, 0.08, 0.05), 0.03)
    trunk = toon("Trunk", (0.12, 0.09, 0.07), 0.04)
    pines = [toon("Forest pine", (0.04, 0.1, 0.06), 0.04), toon("Forest pine 2", (0.03, 0.08, 0.05), 0.04)]
    parts = [box((0, 60, -0.03), (200, 260, 0.04), floor, "Forest floor"),
             box((0, -20, -0.01), (4.2, 120, 0.03), dirt, "Dirt track")]
    trees = []
    for k in range(320):
        x = rr.uniform(-45, 45)
        y = rr.uniform(-60, 110)
        if abs(x) < 3.0 and y < 40:
            continue                                         # the track
        if -5.5 < x < -1.0 and 0 < y < 46 and abs(x - (-2.5 - 0.06 * y)) < 1.6:
            continue                                         # our path
        if (x + 6.5) ** 2 + (y - 49) ** 2 < 70:
            continue                                         # the clearing around the house
        h = rr.uniform(7, 15)
        parts.append(rod((x, y, 0), (x, y, h * 0.5), rr.uniform(0.12, 0.25), trunk, "Trunk"))
        bpy.ops.mesh.primitive_cone_add(radius1=h * 0.22, depth=h * 0.75, location=(x, y, h * 0.58), vertices=8)
        parts.append(finish(bpy.context.object, rr.choice(pines), "Pine"))
    # the forest house
    wood = toon("Cabin wood", (0.32, 0.2, 0.12), 0.08)
    roof = toon("Cabin roof", (0.15, 0.1, 0.08), 0.05)
    cx, cy = -6.5, 50.0
    parts.append(box((cx, cy, 1.5), (6.0, 4.5, 3.0), wood, "Cabin"))
    for sx in (-1, 1):
        r_ = box((cx + sx * 1.6, cy, 3.6), (3.6, 5.2, 0.15), roof, "Cabin roof")
        r_.rotation_euler = (0, D(sx * -35), 0)
        parts.append(r_)
    parts.append(box((cx + 1.3, cy - 2.27, 1.0), (1.0, 0.06, 2.0), toon("Cabin door", (0.22, 0.13, 0.08), 0.05), "Cabin door"))
    warm = glow_mat("Cabin window", (1.0, 0.68, 0.3), 6.0)
    win = []
    for wx in (cx - 1.4,):
        win.append(box((wx, cy - 2.27, 1.7), (1.2, 0.05, 0.9), warm, "Cabin window"))
    parts.append(box((cx - 1.4, cy - 2.3, 1.7), (1.28, 0.04, 0.06), wood, "Window bar"))
    parts.append(box((cx - 1.4, cy - 2.3, 1.7), (0.06, 0.04, 0.98), wood, "Window bar"))
    parts.append(rod((cx + 2.4, cy + 1.0, 3.0), (cx + 2.4, cy + 1.0, 5.0), 0.25, toon("Chimney", (0.3, 0.28, 0.26), 0.05), "Chimney"))
    bpy.ops.object.light_add(type="POINT", location=(cx - 1.4, cy - 1.2, 1.8))
    lamp = no_cam(bpy.context.object)
    lamp.data.energy = 350
    lamp.data.color = (1.0, 0.65, 0.3)
    parts.append(lamp)
    for o in parts + win:
        parent_keep(o, w)
    sil = box((cx - 1.4, cy - 2.2, 1.7), (0.5, 0.02, 0.85), toon("Silhouette", (0.05, 0.03, 0.02), 0.0), "Window shadow")
    parent_keep(sil, w)
    return w, sil


# ================================================================ Raha

RAHA_LOOK = dict(skin=(0.9, 0.67, 0.52), top=(0.12, 0.28, 0.18), pants=(0.18, 0.24, 0.4), shoes=(0.12, 0.1, 0.09),
                 hair=(0.05, 0.035, 0.03), iris=(0.3, 0.2, 0.1), lashes=True, lips=(0.7, 0.3, 0.3), lid=0.2,
                 collar=(0.1, 0.22, 0.14), head_shape=(0.95, 0.95, 1.08), width=0.92, brow=1.1)


def make_raha():
    p = Person("Raha", 0.95, 0.19, RAHA_LOOK)
    R, hc, head = p.R, p.head_c, p.p["head"]
    hair = RAHA_LOOK["hair"]
    hair_cap(p, hair, off=(0, -0.13, 0.12))
    p.add(ball(hc + Vector((0, -1.0 * R, -0.25 * R)), 0.32 * R, toon("Raha hair", hair), "tail", scale=(0.7, 1.0, 1.3)), head)
    for sx in (-1, 1):
        p.add(ball(hc + Vector((sx * 0.86 * R, 0.1 * R, -0.2 * R)), 0.24 * R, toon("Raha hair", hair), "lock",
                   scale=(0.5, 0.7, 1.7)), head)
    scar = box(hc + Vector((0.5 * R, 0.82 * R, -0.12 * R)), (0.2 * R, 0.03 * R, 0.04 * R),
               toon("Raha scar", (0.75, 0.38, 0.35), 0.3), "scar")
    scar.rotation_euler = (0, D(-25), D(30))
    p.add(scar, head)
    p.add(box((0, -0.22, 1.25), (0.32, 0.14, 0.4), toon("Raha backpack", (0.35, 0.22, 0.12), 0.1), "backpack",
              bevel=0.04), p.p["torso"])
    return p


# ================================================================ animation


def heli_pos(t):
    """car coordinates (highway); it comes from behind-left and hangs above-ahead of us"""
    p = Vector((-40, -60, 30)).lerp(Vector((-6, 14, 16)), seg(t, HELI_IN, SEARCH_T + 0.6))
    p = p + Vector((2.0 * math.sin(t * 0.5), 2.5 * math.sin(t * 0.37), 1.0 * math.sin(t * 0.8)))
    p = p.lerp(Vector((8, 26, 18)), seg(t, BREAK_T - 1.0, BREAK_T + 3.0))
    return p


def heli_forest(t):
    """over the trees, searching"""
    return Vector((6 + 10 * math.sin(t * 0.25), 30 + 8 * math.sin(t * 0.18), 26))


def cam_state(t, raha_head):
    """(position, yaw, pitch) of my eyes"""
    if t < EXIT0:
        pos = EYE.copy()
        duck = seg(t, SHOTS[0] - 0.1, SHOTS[0] + 0.3) * (1 - seg(t, at("n4") - 0.3, at("n4") + 0.4))
        pos.z -= 0.1 * duck
        pos.y += 0.06 * duck
        yaw, pitch = 0.0, -15.0
        glance = [(at("r1") - 0.2, at("r1", 1) + 0.2, 1.0), (at("r6") - 0.2, at("r6", 1) + 0.1, 0.8),
                  (at("r8") - 0.2, at("r8", 1), 1.0)]
        g = max(seg(t, a, a + 0.4) * (1 - seg(t, b, b + 0.5)) * k for a, b, k in glance)
        d = raha_head(t) - pos
        yaw = lerp_yaw(yaw, yaw_to(d), 0.75 * g)
        pitch = lerp(pitch, pitch_to(d) * 0.6, g)
        up = seg(t, SEARCH_T - 0.2, SEARCH_T + 0.4) * (1 - seg(t, at("r3") - 0.4, at("r3") + 0.2))
        hp = heli_pos(t) - pos
        yaw = lerp_yaw(yaw, yaw_to(hp), 0.55 * up)
        pitch = lerp(pitch, min(30, pitch_to(hp)), 0.7 * up)
        pitch = lerp(pitch, -22, duck)
        if t >= CUT_T:
            yaw, pitch = 0.0, -15.0
        return pos, yaw, pitch
    # out of the door, then running after Raha down the path
    u = seg(t, EXIT0, EXIT1)
    pos = EYE.lerp(Vector((-1.5, -0.1, 1.55)), u)
    if t > EXIT1:
        run = seg(t, EXIT1, EXIT1 + 0.6)
        s = max(0.0, t - EXIT1) * 3.3 * (1 - 0.6 * seg(t, RUN1 - 1.5, RUN1))
        s = min(s, 40.0)
        y = -0.1 + s
        x = -1.5 - 0.06 * max(0.0, y)
        pos = Vector((x, y, 1.55 + 0.05 * math.sin(t * 14) * run * (1 - seg(t, RUN1 - 1.0, RUN1))))
    d = raha_head(t) - pos
    yaw, pitch = yaw_to(d), max(-15, min(15, pitch_to(d)))
    if t >= RUN1 - 0.6:
        cab = Vector((-6.5 - 1.4, 50.0 - 2.3, 1.7)) - pos
        k = seg(t, RUN1 - 0.6, RUN1 + 0.8)
        yaw = lerp_yaw(yaw, yaw_to(cab), k)
        pitch = lerp(pitch, pitch_to(cab), k)
    sweep = seg(t, at("n5") - 0.2, at("n5") + 0.6) * (1 - seg(t, at("n5", 1) - 0.6, at("n5", 1) + 0.2))
    pitch = lerp(pitch, 38, sweep)
    return pos, yaw, pitch


def raha_out_pos(t):
    """Raha's feet in the forest (car coordinates), always a few metres ahead of me"""
    s = max(0.0, t - EXIT0 + 0.3) * 3.4 * (1 - 0.6 * seg(t, RUN1 - 1.5, RUN1))
    y = 2.0 + min(s, 40.0)
    return Vector((-1.4 - 0.06 * y, y, 0.0))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, N_FR
    scene.frame_step = 2

    car = build_car()
    holes, long_crack = build_cracks(car["glass"])
    hw, arm = build_highway()
    forest, sil = build_forest()
    heli, rotor = build_helicopter()
    heli.scale = (1.6, 1.6, 1.6)
    spot = [o for o in heli.children if o.type == "LIGHT"][0]
    lamp_on = [o for o in heli.children if o.name.startswith("Searchlight")]
    target = empty("Search target", (0, 0, 1.0))
    con = spot.constraints.new("TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    raha = make_raha()
    guards = []
    for i, gx in enumerate((-4.8, 5.2)):
        g = make_extra(4 + i, 1.0)
        olive = toon("Guard uniform", (0.18, 0.22, 0.14), 0.08)
        for o in bpy.data.objects:
            if o.name.startswith(g.name + " ") and o.type == "MESH" and any(k in o.name for k in ("torso", "pelvis", "thigh", "knee", "shin", "upper arm", "forearm", "elbow", "shoulder ball")):
                o.data.materials.clear()
                o.data.materials.append(olive)
        helm = ball(g.head_c + Vector((0, 0, 0.08)), g.R * 1.15, toon("Helmet", (0.2, 0.24, 0.16), 0.08), "Helmet",
                    scale=(1, 1.05, 0.72))
        g.add(helm, g.p["head"])
        gun = rod((0, 0, 0), (0, 0.75, 0), 0.03, toon("Rifle", (0.05, 0.05, 0.05), 0.02), "Rifle")
        flash = ball((0, 0.8, 0), 0.12, glow_mat("Muzzle flash", (1.0, 0.85, 0.4), 40.0), "Muzzle flash")
        guards.append((g, gx, gun, flash))
    cam = make_camera(scene)
    cam.data.lens = 13
    cam.data.clip_start = 0.03
    rs = random.Random(8)
    shake = [(rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1)) for _ in range(N_FR + 3)]

    def raha_head(t):
        if t < EXIT0 + 0.3:
            return Vector((0.4, -0.45, 1.25))
        return raha_out_pos(t) + Vector((0, 0, 1.55))

    # odometer: keys only where a digit changes
    last = [None] * 6
    for f in range(1, N_FR + 1):
        t = (f - 1) / FPS
        km = ODO0 + travelled(t) / 1000.0
        val = int(km * 10)
        digits = f"{val:06d}"[-6:]
        for pos, ch in enumerate(digits):
            if ch != last[pos]:
                for d, o in enumerate(car["odo"][pos]):
                    o.scale = (1, 1, 1) if str(d) == ch else (0.001, 0.001, 0.001)
                    o.keyframe_insert("scale", frame=f)
                    if f > 1:
                        o.scale = (1, 1, 1) if str(d) == last[pos] else (0.001, 0.001, 0.001)
                        o.keyframe_insert("scale", frame=f - 1)
                last[pos] = ch

    for f in range(1, N_FR + 1):
        t = (f - 1) / FPS
        s = travelled(t)
        forest_phase = t >= CUT_T
        # ---------------- worlds
        hw.location = (0, -s, 0) if not forest_phase else (0, -s, -500)
        hw.keyframe_insert("location", frame=f)
        if forest_phase:
            fy = -(travelled(t) - travelled(STOP_T))         # the forest track slides by until we stop
            forest.location = (0, fy, 0)
        else:
            forest.location = (0, 0, -500)
        forest.keyframe_insert("location", frame=f)
        # ---------------- barrier
        for k, piece in enumerate(arm):
            if t < BREAK_T:
                piece.rotation_euler = (0, 0, 0)
                piece.delta_location = (0, 0, 0)
            else:
                dt = t - BREAK_T
                dirx = (-1, 0.3, 1)[k]
                piece.delta_location = (dirx * 4 * dt, 9 * dt + 2 * k * dt, 3.5 * dt - 4.9 * dt * dt)
                if piece.delta_location.z < -0.9:
                    piece.delta_location.z = -0.9
                piece.rotation_euler = (D(200 * dt * (1 + k)), D(-90 * dt), D(140 * dt * dirx))
            piece.keyframe_insert("delta_location", frame=f)
            piece.keyframe_insert("rotation_euler", frame=f)
        # ---------------- guards (shoot, then jump aside)
        for i, (g, gx, gun, flash) in enumerate(guards):
            gy = CP - 7.5 - s
            dive = seg(t, BREAK_T - 0.8, BREAK_T - 0.2)
            gp = Vector((gx + math.copysign(2.5, gx) * dive, gy, 0)) if not forest_phase else Vector((0, 0, -600))
            aim = SHOTS[0] - 0.9 <= t < BREAK_T - 0.7
            g.pose(f, t, gp, facing=180 + (-12 if gx < 0 else 12), reach=(88, 0) if aim else None,
                   reach2=(80, 15 if gx < 0 else -15) if aim else None, look=(0, 0), worry=1.2, talk=False,
                   crouch=0.4 * dive, run=0.6 * dive)
            bpy.context.view_layer.update()
            hpos = g.hand_world("R")
            gun.location = hpos
            gun.rotation_euler = (0, 0, D(180 + (-12 if gx < 0 else 12)))
            gun.keyframe_insert("location", frame=f)
            gun.keyframe_insert("rotation_euler", frame=f)
            fire = any(st - 0.06 <= t < st + 0.05 for st in SHOTS) and (i == 0 or t > SHOTS[1] - 0.1)
            flash.location = hpos + Vector((math.sin(D(12 if gx < 0 else -12)) * 0.8, -0.8, 0))
            flash.keyframe_insert("location", frame=f)
            show([flash], f, fire)
        # ---------------- cracks
        for k, h in enumerate(holes):
            show([h], f, t >= SHOTS[k])
        show([long_crack], f, t >= BREAK_T)
        # ---------------- helicopter + searchlight
        hp = heli_pos(t) if not forest_phase else heli_forest(t)
        if t < HELI_IN and not forest_phase:
            hp = Vector((-40, -60, 30))
        heli.location = hp
        heli.rotation_euler = (D(-8), D(4 * math.sin(t * 0.6)), D(-20 + 10 * math.sin(t * 0.3)))
        heli.keyframe_insert("location", frame=f)
        heli.keyframe_insert("rotation_euler", frame=f)
        rotor.rotation_euler = (0, 0, t * 25.0)
        rotor.keyframe_insert("rotation_euler", frame=f)
        if forest_phase:
            tgt = Vector((-3 + 6 * math.sin(t * 0.9), 18 + 10 * math.sin(t * 0.55), 0))
            lit = t >= STOP_T + 1.0
        else:
            tgt = Vector((0, 0.3, 1.0)) + Vector((0.6 * math.sin(t * 1.7), 0.8 * math.sin(t * 1.1), 0))
            lit = SEARCH_T <= t < LIGHTS_OFF + 1.5
        target.location = tgt
        target.keyframe_insert("location", frame=f)
        spot.data.energy = 90000 if lit else 0.0
        spot.data.keyframe_insert("energy", frame=f)
        show(lamp_on, f, lit)
        # ---------------- car: needles, lamps, wheel, hands, lights, door
        v = kmh(t)
        for (root, piv, vmax), val in ((car["spd"], v), (car["tac"], rpm(t))):
            piv.rotation_euler = (0, 0, D(225 - 270 * min(1.0, val / vmax)))
            piv.keyframe_insert("rotation_euler", frame=f)
        blink = BLINK0 <= t < CUT_T + 0.8 and int((t - BLINK0) * 2.6) % 2 == 0
        for sx, a in car["arrows"]:
            show([a], f, blink and sx > 0)
        show([car["amber"]], f, True)
        show([car["beam_lamp"]], f, t < LIGHTS_OFF)
        show([car["red_lamp"]], f, t >= STOP_T - 0.2)
        for l_ in car["heads"]:
            l_.data.energy = 25000 if t < LIGHTS_OFF else 0.0
            l_.data.keyframe_insert("energy", frame=f)
        car["spin"].rotation_euler = (0, 0, D(-steer(t)))
        car["spin"].keyframe_insert("rotation_euler", frame=f)
        car["door"].rotation_euler = (0, 0, D(-65 * seg(t, EXIT0, EXIT0 + 0.6)))
        car["door"].keyframe_insert("rotation_euler", frame=f)
        bpy.context.view_layer.update()
        hands_on = t < EXIT0
        for side, h, th, fa, cf in car["hands"]:
            hw_ = h.matrix_world.translation
            elbow = Vector((-0.37 + (-0.26 if side == "L" else 0.26), -0.12, 0.78))
            if not hands_on:
                elbow = hw_ + Vector((0, -0.01, 0))
            place_rod(fa, elbow, hw_ - (hw_ - elbow).normalized() * 0.05)
            fa.scale = (1, 1, max(0.001, (hw_ - elbow).length - 0.05)) if hands_on else (0.001,) * 3
            place_rod(cf, hw_ - (hw_ - elbow).normalized() * 0.09, hw_ - (hw_ - elbow).normalized() * 0.04)
            cf.scale = (1, 1, 0.05) if hands_on else (0.001,) * 3
            for o in (fa, cf):
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_quaternion", frame=f)
                o.keyframe_insert("scale", frame=f)
            show([h, th], f, hands_on)
        # ---------------- camera
        pos, yaw, pitch = cam_state(t, raha_head)
        amp = 0.18 + 0.25 * min(1.0, v / 150)
        for st in SHOTS:
            if st <= t < st + 0.35:
                amp += 2.0 * (1 - (t - st) / 0.35)
        if BREAK_T <= t < BREAK_T + 0.6:
            amp += 4.0 * (1 - (t - BREAK_T) / 0.6)
        if STOP_T - 0.6 <= t < STOP_T + 0.3:
            amp += 1.5
        if t >= EXIT1:
            amp += 0.8 * (1 - seg(t, RUN1 - 1, RUN1))
        sx_, sy_, sz_ = shake[f]
        cam.location = pos
        cam.rotation_euler = (D(90 + pitch + sx_ * amp), D(sy_ * amp * 0.5), D(yaw + sz_ * amp))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        # ---------------- Raha
        if t < EXIT0 + 0.3:
            look_back = seg(t, at("r1") - 0.3, at("r1")) * (1 - seg(t, at("n1"), at("n1") + 0.6))
            look_back = max(look_back, seg(t, at("r6") - 0.3, at("r6")) * (1 - seg(t, at("r6", 1), at("r6", 1) + 0.5)))
            up = seg(t, at("r2") - 0.2, at("r2")) * (1 - seg(t, at("r3") - 0.3, at("r3")))
            point = seg(t, at("r3") - 0.2, at("r3")) * (1 - seg(t, at("n3", 1), at("n3", 1) + 0.3))
            cower = seg(t, SHOTS[0] - 0.1, SHOTS[0] + 0.25) * (1 - seg(t, at("n4"), at("n4") + 0.6))
            right = seg(t, at("r7") - 0.2, at("r7")) * (1 - seg(t, CUT_T, CUT_T + 0.5))
            face = 0
            lk = (lerp(lerp(lerp(-15, 150, look_back), -10, up), -60, right), lerp(lerp(0, 45, up), -20, cower))
            raha.pose(f, t, Vector((0.4, -0.5, 0.0)), facing=face, sit=1, seat_h=0.45, lean=0, look=lk,
                      hug=0.7 * cower, worry=lerp(1.6, 2.6, max(cower, up)),
                      reach=(95, 5) if point > 0.4 else ((85, -40) if right > 0.4 else None),
                      reach2=None)
        else:
            rp = raha_out_pos(t)
            slow = seg(t, RUN1 - 1.5, RUN1)
            back = seg(t, at("r9") - 0.2, at("r9")) * (1 - seg(t, at("n6"), at("n6") + 0.5))
            raha.pose(f, t, rp, facing=-3.5 + 180 * back, run=1.0 - 0.85 * slow, run_rate=2.2, lean=-10,
                      look=(0, 0), crouch=0.35 * slow, worry=2.2,
                      reach=(70, 10) if back > 0.5 else None)
        # ---------------- the shadow behind the cabin window
        sil.location.x = -6.5 - 1.4 + 0.35 * math.sin(t * 0.9)
        sil.keyframe_insert("location", frame=f)
        show([sil], f, t >= RUN1 - 0.5)

    # text -> mesh (Freestyle crawls on curve objects)
    bpy.ops.object.select_all(action="DESELECT")
    fonts = [o for o in bpy.data.objects if o.type == "FONT"]
    for o in fonts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = fonts[0]
    bpy.ops.object.convert(target="MESH")
    # night
    bpy.ops.object.light_add(type="SUN", rotation=(D(55), D(-15), D(30)))
    moon = bpy.context.object
    moon.data.energy = 0.25
    moon.data.color = (0.55, 0.65, 0.9)
    setup_render(scene, sky=(0.02, 0.025, 0.05), sky_strength=1.0)
    for tt, ev in ((0.0, 0.0), (BLACK_T - 0.05, 0.0), (BLACK_T + 0.6, -10.0)):
        scene.view_settings.exposure = ev
        scene.view_settings.keyframe_insert("exposure", frame=int(tt * FPS) + 1)
    scene.frame_set(1)
    return scene


if __name__ == "__main__":
    run_cli(build(), "border_run.blend")
