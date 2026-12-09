"""
«پناهگاه ۸ — خراش» — vertical POV short, straight on from episode 7.  Night; the old bus on the forest road,
Mom's blue band in Lena's fist.

1  the engine coughs; the rescuer rolls the bus in under the canopy of an abandoned petrol station (one flickering
   lamp, two rusty pumps).  «Two minutes.  Don't get off.  If you see something — only the lights.»
2  he walks out with a red can; through the windshield: him at the pump, the dark behind him; crickets.
3  the crickets stop.  Behind him two white eyes open; a creature rises out of the dark.
4  Lena runs to the front and bangs on the glass.  I jump into the driver's seat and hit every switch: the headlights
   blaze, the creature screams in the beam and runs.  He runs back in, the door folds shut, we drive.
5  his glove is torn: a scratch on the back of his hand, the veins around it turning dark — like Mom's.

    ../cast/bpy.sh scene8.py --still 13,700        -> test/s8_XXXX.png
    ../cast/bpy.sh scene8.py --save                -> scene.blend (render.py / chain.sh)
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
from world import *  # noqa: F401,F403,E402
from world import ROAD_Y, BUS_Y, BUS_HW, FLOOR, N, FPS, X_STOP  # noqa: E402
from pcommon import *  # noqa: F401,F403,E402
from captions import END, KEY_OF  # noqa: E402

random.seed(8)
AWAY = Vector((0, -500, 0))
EYE_SIT = FLOOR + 1.22
EYE_STAND = FLOOR + 1.55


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
    """keys: [(time, Vector)] -> eased position along the keys"""
    if t <= keys[0][0]:
        return keys[0][1].copy()
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t < t1:
            return p0.lerp(p1, (t - t0) / max(1e-6, t1 - t0))
    return keys[-1][1].copy()


def moving(t, keys):
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t0 <= t < t1 and (p1 - p0).length > 0.05:
            return (p1 - p0)
    return None


# ================================================================== story beats
T_COUGH = at("n1") + 2.2                     # the engine coughs
T_DIE = at("resc1")                          # he takes his foot off; we roll in
T_STOP = at("resc2", 1)                      # stopped under the canopy, engine off
T_OUT = at("resc3", 1) + 0.2                 # he gets up and walks out
T_DOOR = T_OUT + 1.6                         # at the door
T_PUMP = T_DOOR + 4.6                        # at the pump
T_HUSH = at("lena1") - 0.6                   # the crickets stop
T_RISE = at("n3") + 1.0                      # the eyes open; the creature rises
T_LENA = at("lena2") - 0.7                   # Lena runs to the front
T_ME = at("me1") - 0.5                       # I jump into the driver's seat
T_LIGHT = at("n4") + 1.0                     # every switch: the headlights blaze
T_FLEE = T_LIGHT + 0.6                       # it screams and runs
T_BACK = T_LIGHT + 0.5                       # he runs back
T_IN = T_BACK + 2.6                          # through the door
T_SEAT = at("resc4") - 0.2                   # in the driver's seat
T_GO = at("resc4", 1) + 0.2                  # we drive
SPEED = 9.0
COAST = SPEED * (T_STOP - T_DIE) / 2.0


def bus_x(t):
    """the bus front's x: driving towards -X, rolling to a stop at X_STOP, then driving on"""
    if t < T_DIE:
        return X_STOP + COAST + SPEED * (T_DIE - t)
    if t < T_STOP:
        u = (t - T_DIE) / (T_STOP - T_DIE)
        return X_STOP + COAST * (1 - u) ** 2
    if t < T_GO:
        return X_STOP
    dt = t - T_GO
    return X_STOP - 0.9 * dt * dt if dt < 5 else X_STOP - 22.5 - SPEED * (dt - 5)


def Wt(t, u, v, z):
    return Vector((bus_x(t) + u, BUS_Y + v, z))


# ================================================================== the petrol station
PUMP = Vector((X_STOP - 8.0, BUS_Y + 2.2, 0))          # front right of the stopped bus
STAND = Vector((X_STOP - 8.75, BUS_Y + 1.95, 0))        # where he stands filling, facing the pump (+X)


def station():
    """canopy on four posts, two rusty pumps, one flickering lamp, a dark kiosk; no signs or text"""
    con = toon("Concrete", (0.62, 0.6, 0.57), 0.08)
    rust = toon("Pump rust", (0.42, 0.2, 0.12), 0.05)
    paint = toon("Pump paint", (0.62, 0.6, 0.55), 0.1)
    dark = toon("Station dark", (0.06, 0.06, 0.07), 0.02)
    canopy_m = toon("Canopy", (0.78, 0.76, 0.72), 0.1)
    cx, cy = X_STOP - 9.5, BUS_Y + 1.4
    box((cx + 2, cy, 0.03), (16, 11, 0.06), con, "Forecourt")
    box((cx, cy, 4.35), (12, 8.5, 0.5), canopy_m, "Canopy", bevel=0.05)
    box((cx, cy, 4.08), (11.6, 8.1, 0.04), toon("Canopy under", (0.5, 0.49, 0.47), 0.05), "Canopy under")
    for dx in (-4.3, 4.3):
        for dy in (-3.4, 3.4):
            box((cx + dx, cy + dy, 2.1), (0.35, 0.35, 4.2), con, "Canopy post")
    pumps = []
    for k, dx in enumerate((0.0, -3.2)):
        p = PUMP + Vector((dx, 0, 0))
        box((p.x, p.y, 0.15), (1.4, 0.8, 0.3), con, "Pump island")
        box((p.x, p.y, 1.0), (0.55, 0.45, 1.4), paint if k == 0 else rust, "Pump", bevel=0.04)
        box((p.x - 0.29, p.y, 1.35), (0.02, 0.32, 0.22), toon("Pump screen", (0.08, 0.1, 0.09), 0.3), "Pump screen")
        for s in (-1, 1):
            box((p.x + 0.0, p.y + s * 0.24, 0.6), (0.4, 0.04, 0.5), rust, "Pump rust patch")
        pumps.append(p)
    hose = rod(PUMP + Vector((-0.25, -0.1, 1.2)), STAND + Vector((0.35, 0.05, 0.95)), 0.03, dark, "Pump hose")
    # the kiosk behind, dark, one broken window
    kx, ky = X_STOP - 10.0, BUS_Y + 8.2
    box((kx, ky, 1.6), (6.0, 3.2, 3.2), toon("Kiosk wall", (0.45, 0.42, 0.38), 0.05), "Kiosk", bevel=0.05)
    box((kx + 1.0, ky - 1.62, 1.6), (2.4, 0.05, 1.2), dark, "Kiosk window")
    box((kx - 1.8, ky - 1.62, 1.1), (0.9, 0.05, 2.1), dark, "Kiosk door")
    # the flickering lamp under the canopy
    lamp_m = glow_mat("Canopy lamp", (0.75, 0.95, 1.0), 6.0)
    box((cx - 1.5, cy + 0.8, 4.04), (1.4, 0.25, 0.05), lamp_m, "Canopy lamp")
    bpy.ops.object.light_add(type="AREA", location=(cx - 1.5, cy + 0.8, 3.95))
    lt = bpy.context.object
    lt.data.energy = 900
    lt.data.size = 1.2
    lt.data.color = (0.75, 0.92, 1.0)
    return lamp_m, lt, hose


def fuel_can(person):
    m = toon("Fuel can", (0.75, 0.1, 0.07), 0.15)
    hp = person.hand_world("L")
    can = person.add(box(hp + Vector((0, 0, -0.16)), (0.12, 0.3, 0.32), m, "fuel can", bevel=0.03), person.p["elbowL"])
    return [can]


def scratch(person):
    """the torn glove: a bare patch on the back of his right hand, a red scratch, dark veins up the wrist"""
    hp = person.hand_world("R")
    s = person.s
    skin = toon("Scratch skin", (0.76, 0.55, 0.42), 0.15)
    red = toon("Scratch red", (0.55, 0.02, 0.03), 0.2)
    vein = toon("Dark vein", (0.08, 0.05, 0.12), 0.0)
    el = person.p["elbowR"]
    r = 0.065 * s ** 0.5 * 1.35                     # the hand ball's radius (Person)
    c = hp + Vector((0, 0, -0.04 * s))
    objs = [person.add(ball(c + Vector((0, 0.6 * r, 0.1 * r)), 0.62 * r, skin, "torn glove skin",
                            scale=(1.0, 0.45, 1.0)), el)]
    for k in range(3):
        a = c + Vector((-0.3 * r + 0.3 * r * k, 0.86 * r, 0.45 * r))
        objs.append(person.add(rod(a, a + Vector((0.1 * r, 0.0, -0.7 * r)), 0.045 * r, red, "scratch"), el))
    rnd = random.Random(5)
    for k in range(6):
        a = c + Vector((rnd.uniform(-0.35, 0.35) * r, 0.84 * r, rnd.uniform(-0.3, 0.2) * r))
        b = a + Vector((rnd.uniform(-0.15, 0.15) * r, 0.0, rnd.uniform(0.25, 0.45) * r))
        objs.append(person.add(rod(a, b, 0.035 * r, vein, "dark vein"), el))
    return objs


# ================================================================== motion helpers
def beast_walk(beast, t, f, pos, yaw, walk, rate=1.1, crouch=0.0, push=0.0, scream=0.0):
    root, head, limbs, glow = beast
    ph = 2 * math.pi * rate * t
    bob = 0.05 * abs(math.sin(ph)) * walk
    root.location = pos + Vector((0, 0, bob))
    root.rotation_euler = (0, D(10 * crouch), D(yaw))
    root.keyframe_insert("location", frame=f)
    root.keyframe_insert("rotation_euler", frame=f)
    for sh, hip, side in limbs:
        sw = math.sin(ph + (0 if side > 0 else math.pi)) * walk
        sh.rotation_euler = (D(side * -30 * push), D(-25 * sw - 70 * push + 40 * scream), 0)
        hip.rotation_euler = (0, D(28 * sw), 0)
        sh.keyframe_insert("rotation_euler", frame=f)
        hip.keyframe_insert("rotation_euler", frame=f)
    head.rotation_euler = (D(8 * math.sin(t * 1.3)), D(-10 + 10 * crouch - 35 * scream),
                           D(12 * math.sin(t * 0.7) * (1 - scream)))
    head.keyframe_insert("rotation_euler", frame=f)


# ================================================================== build
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, N
    scene.frame_step = 2

    print("build: world", flush=True)
    ground_and_road()
    eyes = forest()
    lamp_m, lamp_l, hose = station()
    for o in [o for o in bpy.data.objects if o.name.startswith("Pine")]:     # clear the trees off the station
        if X_STOP - 22 < o.location.x < X_STOP + 4 and o.location.y < BUS_Y + 13:
            o.location.z = -100
    BUSR, leaves, bus_lights, bus_beam = bus()
    hl_mats = []
    for o in [o for o in BUSR.children if o.name.startswith("Bus headlight")]:
        m = glow_mat(f"Headlight {len(hl_mats)}", (1.0, 0.95, 0.8), 0.0)
        o.data.materials.clear()
        o.data.materials.append(m)
        hl_mats.append(m)
    bus_beam.data.spot_size = D(75)
    print("build: people", flush=True)
    lena, resc = make_lena(), make_rescuer()
    held = lena.add(torus_band(lena.hand_world("L") + Vector((0, 0.05, -0.03))), lena.p["elbowL"])
    can = fuel_can(resc)
    marks = scratch(resc)
    beast = make_beast()
    beast[0].scale = (1.35, 1.35, 1.35)
    show_at(can, [(T_OUT, T_BACK + 0.3)])
    show_at([hose], [(T_PUMP - 0.3, T_BACK)])
    show_at(marks, [(T_IN, END + 2)])
    show_at(eyes, [])
    events = dict(cough=T_COUGH, die=T_DIE, stop=T_STOP, out=T_OUT, door=T_DOOR, pump=T_PUMP, hush=T_HUSH,
                  rise=T_RISE, lena=T_LENA, me=T_ME, light=T_LIGHT, flee=T_FLEE, back=T_BACK, inside=T_IN,
                  seat=T_SEAT, go=T_GO)

    # the creature: rises out of the ground behind him, creeps up, screams in the beam, runs into the dark
    B0 = Vector((X_STOP - 16.0, BUS_Y + 3.6, 0))
    B1 = Vector((X_STOP - 11.0, BUS_Y + 2.4, 0))
    B2 = Vector((X_STOP - 30, BUS_Y + 16, 0))

    # his walk: driver's seat -> door -> down the step -> the pump; back the same way, running
    seat_u = (1.3, -0.65)
    door_in = (0.85, 0.75)
    door_out = Vector((X_STOP + 0.85, BUS_Y + BUS_HW + 0.7, 0))

    print("build: animation", flush=True)
    cam = make_camera(scene)
    cam.data.lens = 14
    arms = POVArms(cam)
    arms.reach = 1.1
    rs = random.Random(3)
    shake = [(rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1)) for _ in range(N + 3)]

    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS
        bx = bus_x(t)
        BUSR.location = (bx, BUS_Y, 0)
        BUSR.keyframe_insert("location", frame=f)
        running = t < T_STOP or t >= T_SEAT
        # ---------------- the door folds open when he goes out and when he comes back
        door_open = max(win(t, T_DOOR - 0.6, T_DOOR + 0.8, 0.5), win(t, T_IN - 0.9, T_IN + 0.3, 0.4))
        for piv, j in leaves:
            piv.rotation_euler = (0, 0, D((80 if j == 0 else -80) * door_open))
            piv.keyframe_insert("rotation_euler", frame=f)
        # ---------------- lights: lamps dim while parked; headlights off until I hit every switch
        cough = T_COUGH <= t < T_STOP and math.sin(t * 9) > 0.6
        lights_on = t >= T_LIGHT
        for lt in bus_lights:
            e = 0 if "spill" in lt.name else (2.2 if running and not cough else 0.6)
            if lights_on:
                e = 0 if "spill" in lt.name else 3.0
            lt.data.energy = e
            lt.data.keyframe_insert("energy", frame=f)
        for j, m in enumerate(hl_mats):
            on = 45.0 if (running and t < T_STOP) or lights_on else 0.0
            if cough and j:
                on *= 0.3
            m.node_tree.nodes["Emission"].inputs["Strength"].default_value = on
            m.node_tree.nodes["Emission"].inputs["Strength"].keyframe_insert("default_value", frame=f)
        bus_beam.data.energy = 2600 if lights_on else (1200 if running and t < T_STOP else 0)
        bus_beam.data.keyframe_insert("energy", frame=f)
        # the canopy lamp flickers; dies when the creature rises
        fl = (0.15 if math.sin(t * 31) * math.sin(t * 7.3) > 0.55 else 1.0) * (1 - seg(t, T_RISE - 0.3, T_RISE + 0.2))
        fl = max(fl, 0.0)
        lamp_l.data.energy = 900 * fl
        lamp_l.data.keyframe_insert("energy", frame=f)
        lamp_m.node_tree.nodes["Emission"].inputs["Strength"].default_value = 6.0 * fl
        lamp_m.node_tree.nodes["Emission"].inputs["Strength"].keyframe_insert("default_value", frame=f)

        # ---------------- the rescuer
        if t < T_OUT or t >= T_SEAT:
            resc.pose(f, t, Wt(t, seat_u[0], seat_u[1], FLOOR - 0.05), facing=90, sit=1, seat_h=0.45, lean=0,
                      reach=(70, -5), reach2=(60, 5),
                      look=(lerp(0, -110, max(win(t, at("resc1"), at("resc3", 1), 0.5),
                                              win(t, at("resc5"), at("resc5", 1), 0.4))), 0),
                      worry=1.3 + 0.8 * seg(t, T_COUGH, T_COUGH + 0.5) + 0.8 * (t > T_SEAT))
        else:
            keys = [(T_OUT, Wt(t, seat_u[0], seat_u[1], FLOOR)), (T_OUT + 0.8, Wt(t, 1.0, 0.1, FLOOR)),
                    (T_DOOR, Wt(t, door_in[0], door_in[1], FLOOR)), (T_DOOR + 0.8, door_out),
                    (T_PUMP, STAND)]
            back = [(T_BACK, STAND), (T_BACK + 2.2, door_out), (T_IN, Wt(t, door_in[0], door_in[1], FLOOR)),
                    (T_IN + 0.5, Wt(t, 1.0, 0.1, FLOOR)), (T_SEAT, Wt(t, seat_u[0], seat_u[1], FLOOR))]
            ks = back if t >= T_BACK else keys
            p = path(t, ks)
            d = moving(t, ks)
            run = 0.0 if d is None else (1.0 if t >= T_BACK else 0.45)
            if d is not None:
                facing = math.degrees(math.atan2(-d.x, d.y))
            else:
                facing = -90                                            # at the pump: facing it (+X)
            filling = win(t, T_PUMP + 0.2, T_BACK - 0.1, 0.4)
            glance = win(t, T_RISE + 0.6, T_RISE + 1.6, 0.4) * 0.6 + win(t, T_LIGHT - 0.2, T_BACK + 0.3, 0.2)
            resc.pose(f, t, p, facing=facing, run=run, run_rate=1.9 if t >= T_BACK else 1.3,
                      reach=(lerp(10, 75, filling), lerp(-8, -20, filling)) if d is None else None,
                      reach2=(15, 8) if t < T_BACK + 0.3 else None,
                      look=(lerp(0, 150, glance), -5), worry=1.6 + 1.2 * glance)
        # ---------------- Lena: by the window, the band in her fist; runs to the glass and bangs; back by me
        seat_l = Wt(t, 3.05, 1.0, FLOOR - 0.05)
        glass = Wt(t, 0.55, 0.55, FLOOR)
        side = Wt(t, 2.9, 1.0, FLOOR)
        if t < T_LENA:
            lena.pose(f, t, seat_l, facing=90, sit=1.0, seat_h=0.45, lean=0, hug=0.3,
                      reach2=(lerp(30, 70, win(t, at("lena1"), at("lena1", 1) + 0.5, 0.4)), -15),
                      look=(lerp(-50, 0, win(t, at("lena1") - 0.4, END, 0.5)), lerp(-5, 5, seg(t, T_PUMP, T_PUMP + 1))),
                      worry=lerp(1.8, 2.8, seg(t, T_HUSH, T_HUSH + 1)))
        else:
            ks = [(T_LENA, seat_l), (T_LENA + 1.0, glass), (T_FLEE + 2.0, glass), (T_FLEE + 3.0, side)]
            p = path(t, ks)
            d = moving(t, ks)
            bang = win(t, T_LENA + 0.9, T_LIGHT, 0.2)
            hit = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 2.6)
            look_her = win(t, at("lena3") - 0.4, END, 0.5)
            lena.pose(f, t, p, facing=(math.degrees(math.atan2(-d.x, d.y)) if d is not None
                                       else lerp_yaw(90, -20, seg(t, T_FLEE + 3.0, T_FLEE + 3.6))),
                      run=0.0 if d is None else 0.7, run_rate=2.0,
                      reach=(lerp(40, 95 + 25 * hit, bang), 10) if bang > 0.01 else None,
                      reach2=(lerp(40, 95 + 25 * (1 - hit), bang), -10) if bang > 0.01 else (40, -15),
                      look=(lerp(0, -40, look_her), lerp(5, -15, look_her)), worry=2.8)
        # ---------------- the creature
        rise = seg(t, T_RISE, T_RISE + 1.8)
        creep = seg(t, T_RISE + 1.8, T_LIGHT)
        flee = seg(t, T_FLEE + 0.8, T_FLEE + 5.5)
        p = B0.lerp(B1, ease(creep))
        p = p.lerp(B2, ease(flee))
        p.z = -3.4 * (1 - ease(rise))
        vis = T_RISE - 0.1 <= t < T_FLEE + 6.0
        yaw = 0.0 if flee <= 0 else math.degrees(math.atan2((B2 - B1).y, (B2 - B1).x))
        scream = win(t, T_FLEE - 0.1, T_FLEE + 0.9, 0.25)
        beast_walk(beast, t, f, p if vis else AWAY, yaw,
                   1.0 if 0.01 < creep < 0.99 or 0.01 < flee < 0.99 else 0.15,
                   rate=0.8 if flee <= 0 else 1.6, crouch=0.5 * (1 - rise) + 0.3 * creep * (1 - flee),
                   push=0.6 * win(t, T_LIGHT - 0.8, T_LIGHT + 0.2, 0.3), scream=scream)

        # ---------------- the camera (my eyes)
        seat_c = Wt(t, 3.25, 0.5, EYE_SIT)
        drv_c = Wt(t, 1.4, -0.55, EYE_SIT + 0.05)
        stand_c = Wt(t, 2.4, 0.45, EYE_STAND)
        k_drv = seg(t, T_ME, T_ME + 1.0)
        k_out = seg(t, T_BACK + 1.2, T_BACK + 2.2)
        pos = seat_c.lerp(drv_c, ease(k_drv)).lerp(stand_c, ease(k_out))
        ahead = Vector((bx - 25, BUS_Y, 1.3))
        resc_h = resc.p["root"].location + Vector((0, 0, 1.55 if T_OUT < t < T_SEAT else 1.3))
        lena_h = lena.p["root"].location + Vector((0, 0, 0.95 if t < T_LENA else 1.1))
        pump = PUMP + Vector((-0.4, 0, 1.2))
        it = beast[0].location + Vector((0, 0, 2.2))
        dash = Wt(t, 0.45, -0.35, FLOOR + 0.82)
        hand = resc.hand_world("R")
        beats = [(-1, ahead, 0.0), (at("resc1") - 0.3, resc_h, 0.5), (at("resc2") + 0.2, pump, 0.9),
                 (at("resc3") - 0.2, resc_h, 0.5), (T_OUT + 0.4, resc_h, 0.6), (T_DOOR + 0.6, resc_h, 0.6),
                 (at("lena1") - 0.3, lena_h, 0.5), (at("lena1", 1), resc_h, 0.6), (T_RISE - 0.2, it, 0.6),
                 (at("lena2") - 0.4, lena_h, 0.3), (T_ME, dash, 0.5), (T_LIGHT - 0.3, it, 0.3),
                 (T_BACK + 0.8, resc_h, 0.5), (T_SEAT - 0.4, resc_h, 0.5), (T_GO + 0.3, ahead, 0.8),
                 (at("n6") - 0.3, hand, 0.6), (at("lena3") - 0.3, lena_h, 0.4), (at("lena3", 1) - 0.4, hand, 0.4),
                 (at("resc5") - 0.2, resc_h, 0.4), (at("n7") + 0.3, hand, 0.5), (at("n8", 1) - 0.4, lena_h, 0.6)]
        yaw, pitch = look(pos, beats[0][1])
        for a, tgt, ramp in beats[1:]:
            if t >= a:
                y_, p_ = look(pos, tgt)
                k = seg(t, a, a + ramp) if ramp > 0 else 1.0
                yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
        lens = 14
        lens += 12 * win(t, T_PUMP - 0.5, T_RISE - 0.2, 0.8)                         # him at the pump
        lens += 30 * win(t, T_RISE + 0.2, at("lena2") - 0.5, 0.6)                    # the eyes behind him
        lens += 8 * win(t, T_LIGHT, T_FLEE + 1.2, 0.3)
        lens += 40 * win(t, at("n6"), at("n6", 1) + 0.3, 0.5)                        # the torn glove
        lens += 70 * win(t, at("n7") + 0.4, at("n8", 1) - 0.6, 0.6)                  # the dark veins
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
        mov = running and not (T_STOP <= t < T_SEAT)
        amp = 0.12 + (0.25 if mov else 0.0) + 0.6 * win(t, T_COUGH, T_STOP, 0.2) + 0.5 * (0.05 < k_drv < 0.95)
        amp += 0.5 * win(t, T_LIGHT - 0.2, T_FLEE + 1.0, 0.3) + 0.3 * (0.05 < k_out < 0.95)
        sx_, sy_, sz_ = shake[f]
        cam.location = pos + Vector((0, 0, 0.012 * math.sin(t * 9) * mov))
        cam.rotation_euler = (D(90 + pitch + sx_ * amp), D(sy_ * amp * 0.6), D(yaw + sz_ * amp))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        if k_drv > 0.5 and k_out < 0.5:                       # in the driver's seat: hands at the switches
            sw = math.sin(t * 2 * math.pi * 3) * win(t, T_ME + 0.8, T_LIGHT + 0.2, 0.2)
            arms.set(f, "L", (-0.2 + 0.06 * sw, -0.38, -0.55))
            arms.set(f, "R", (0.12 - 0.06 * sw, -0.4, -0.55))
        elif k_out >= 0.5:
            arms.set(f, "L", (-0.3, -0.3, -0.5))              # a hand on the pole / the seat back
            arms.set(f, "R", (0.28, -0.32, -0.52))
        else:
            arms.set(f, "L", (-0.3, -0.5, -0.45))
            arms.set(f, "R", (0.28, -0.5, -0.45))

    # ---------------- light: night; a dim moon
    bpy.ops.object.light_add(type="SUN", rotation=(D(55), D(15), D(-30)))
    sun = bpy.context.object
    sun.data.angle = D(8)
    sun.data.energy = 0.12
    sun.data.color = (0.55, 0.6, 0.9)
    setup_render(scene, samples=int(os.environ.get("SAMPLES", "12")), res=(540, 960), sky=(0.03, 0.04, 0.08),
                 sky_strength=1.0)
    scene.cycles.max_bounces = 3
    scene.cycles.transparent_max_bounces = 16
    with open(os.path.join(HERE, "events.json"), "w") as fh:
        json.dump(events, fh, indent=1)
    scene.frame_set(1)
    return scene


def torus_band(loc):
    bpy.ops.mesh.primitive_torus_add(location=loc, rotation=(D(70), 0, 0), major_radius=0.035, minor_radius=0.012,
                                     major_segments=24, minor_segments=8)
    return finish(bpy.context.object, toon("Held band", (0.15, 0.35, 0.85), 0.6), "held band", True)


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    sc = build()
    if arg("--save"):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "scene.blend"))
    if arg("--still"):
        for fr_ in str(arg("--still")).split(","):
            sc.frame_set(int(fr_))
            sc.render.filepath = os.path.join(HERE, "test", f"s8_{int(fr_):04d}.png")
            bpy.ops.render.render(write_still=True)
