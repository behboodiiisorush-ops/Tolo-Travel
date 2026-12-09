"""
«پناهگاه ۷ — صدای مامان» — vertical POV short, straight on from episode 6.  Night; the old bus drives through the
pine forest away from the big shelter.  I sit by Lena; Mom's blue band is in her fist.

1  the radio on the dashboard crackles: Mom's voice, «لنا... برگرد» (the hook).  Lena jumps up.
2  the rescuer: «it's not your mum — they record people's voices».  He pushes up his sleeve: the pale scar of a white
   band, number one.  He was the first child who ever got out.
3  the radio again: «شماره‌ی چهل‌وهفت...».  Then the engine dies; one headlight stays on; the bus rolls to a stop.
4  I go to the front.  Out of the dark, into the beam: ten, twenty of the creatures.  The one in front has a torn
   blue band on her wrist and a rag of Mom's red top.  She turns, stands between us and the others, pushes them
   back.  «مامان...؟»  She looks at us for a moment, then walks back into the dark.  The engine catches; we drive.
5  Lena, the band in her fist: «هنوز یادشه ما کی هستیم».

    ../cast/vendor/venv/bin/python scene7.py --still 13,700        -> test/s7_XXXX.png
    ../cast/vendor/venv/bin/python scene7.py --save                -> scene.blend (render.py / chain.sh)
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

random.seed(7)
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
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


# ================================================================== story beats
T_SLEEVE = at("n2") + 0.4                    # he pushes up his sleeve
T_DIE = at("n3") + 0.3                       # the engine dies ...
T_STOP = T_DIE + 3.0                         # ... the bus rolls to a stop at X_STOP
T_UP = at("resc4", 1) + 0.2                  # I get up and go to the front
T_COME = at("n4") - 0.6                      # out of the dark they come
T_MOM = at("lena2") - 0.8                    # the one with the blue band steps to the front
T_PUSH = at("n6") + 0.2                      # she turns and pushes the others back
T_LOOK = at("n7") - 0.2                      # she looks at us ...
T_GO = at("n7") + 1.4                        # ... and walks back into the dark
T_START = at("resc5") - 0.6                  # the engine catches
SPEED = 9.0


def bus_x(t):
    """the bus front's x: driving towards -X, rolling to a stop at X_STOP, then driving on"""
    if t < T_DIE:
        return X_STOP + SPEED * (T_DIE - t) + SPEED * 1.5   # the coast distance below = SPEED * 1.5
    if t < T_STOP:
        u = (t - T_DIE) / (T_STOP - T_DIE)
        return X_STOP + SPEED * 1.5 * (1 - u) ** 2
    if t < T_START + 0.6:
        return X_STOP
    dt = t - (T_START + 0.6)
    return X_STOP - 0.9 * dt * dt


def Wt(t, u, v, z):
    return Vector((bus_x(t) + u, BUS_Y + v, z))


# ================================================================== pieces
def torus(loc, R, r, mat, name, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rot, major_radius=R, minor_radius=r, major_segments=24,
                                     minor_segments=8)
    return finish(bpy.context.object, mat, name, True)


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


def build_radio(busroot):
    """a dashboard radio: dark box, a green display, a red light that blinks with the voice"""
    dark = toon("Radio case", (0.06, 0.06, 0.07), 0.03)
    disp = glow_mat("Radio display", (0.4, 1.0, 0.5), 2.0)
    led = glow_mat("Radio led", (1.0, 0.1, 0.05), 0.0)
    parts = [box((0.45, 0.45, FLOOR + 0.9), (0.28, 0.42, 0.16), dark, "Radio", bevel=0.02),
             box((0.31, 0.45, FLOOR + 0.92), (0.01, 0.22, 0.06), disp, "Radio display"),
             ball((0.31, 0.68, FLOOR + 0.92), 0.018, led, "Radio led", seg=8)]
    rod((0.45, 0.62, FLOOR + 0.98), (0.47, 0.7, FLOOR + 1.35), 0.006, dark, "Radio antenna")
    parts.append(bpy.context.object)
    bpy.ops.object.light_add(type="POINT", location=(0.2, 0.45, FLOOR + 0.95))
    lt = no_cam(bpy.context.object)
    lt.data.color = (1.0, 0.2, 0.1)
    lt.data.shadow_soft_size = 0.05
    parts.append(lt)
    for p in parts:
        p.parent = busroot
        p.matrix_parent_inverse = busroot.matrix_world.inverted()
    return led, lt


def scar_band(person):
    """the pale scar of a white band on the rescuer's right wrist, with a «۱» (shown when he pushes up his sleeve)"""
    hp = person.hand_world("R")
    s = person.s
    m = toon("Scar band", (0.95, 0.88, 0.82), 0.45)
    b = person.add(torus(hp + Vector((0, 0, 0.08 * s)), 0.05 * s, 0.016 * s, m, "scar band"), person.p["elbowR"])
    tx = text_obj("۱", 0.06 * s, toon("Scar ink", (0.35, 0.12, 0.1), 0.1), "scar number",
                  hp + Vector((0, 0.06 * s, 0.08 * s)), (D(90), 0, D(180)))
    person.add(tx, person.p["elbowR"])
    skin = person.add(rod(hp + Vector((0, 0, 0.02 * s)), hp + Vector((0, 0, 0.16 * s)), 0.046 * s,
                          toon("Rescuer arm skin", (0.78, 0.56, 0.42), 0.15), "bare wrist"), person.p["elbowR"])
    return [b, tx, skin]


def mom_marks(beast_root, limbs):
    """the torn blue band on her right wrist and a rag of Mom's red-purple top on the shoulder"""
    sh, hip, side = [l for l in limbs if l[2] > 0][0]
    blue = toon("Mom band", (0.15, 0.35, 0.85), 0.6)
    band = torus((0.97, 0.8, 0.32), 0.12, 0.035, blue, "Mom band on beast", rot=(0, D(80), 0))
    parent_keep(band, sh)
    tail = box((0.92, 0.8, 0.2), (0.03, 0.04, 0.16), blue, "Mom band torn end")
    tail.rotation_euler = (0, D(25), 0)
    parent_keep(tail, sh)
    rag = box((0.25, 0.55, 1.75), (0.5, 0.15, 0.4), toon("Mom top rag", (0.62, 0.16, 0.3), 0.15), "Mom rag")
    rag.rotation_euler = (D(-20), D(30), 0)
    parent_keep(rag, beast_root)
    return [band, tail, rag]


# ================================================================== motion helpers
def beast_walk(beast, t, f, pos, yaw, walk, rate=1.1, crouch=0.0, push=0.0):
    root, head, limbs, glow = beast
    ph = 2 * math.pi * rate * t
    bob = 0.05 * abs(math.sin(ph)) * walk
    root.location = pos + Vector((0, 0, bob))
    root.rotation_euler = (0, D(10 * crouch), D(yaw))
    root.keyframe_insert("location", frame=f)
    root.keyframe_insert("rotation_euler", frame=f)
    for sh, hip, side in limbs:
        sw = math.sin(ph + (0 if side > 0 else math.pi)) * walk
        sh.rotation_euler = (D(side * -30 * push), D(-25 * sw - 70 * push), 0)
        hip.rotation_euler = (0, D(28 * sw), 0)
        sh.keyframe_insert("rotation_euler", frame=f)
        hip.keyframe_insert("rotation_euler", frame=f)
    head.rotation_euler = (D(8 * math.sin(t * 1.3 + pos.y)), D(-10 + 10 * crouch), D(12 * math.sin(t * 0.7 + pos.x)))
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
    BUSR, leaves, bus_lights, bus_beam = bus()
    hl_mats = []
    for o in [o for o in BUSR.children if o.name.startswith("Bus headlight")]:
        m = glow_mat(f"Headlight {len(hl_mats)}", (1.0, 0.95, 0.8), 0.0)
        o.data.materials.clear()
        o.data.materials.append(m)
        hl_mats.append(m)
    led, radio_l = build_radio(BUSR)
    print("build: people", flush=True)
    lena, resc = make_lena(), make_rescuer()
    held = lena.add(torus(lena.hand_world("L") + Vector((0, 0.05, -0.03)), 0.035, 0.012,
                          toon("Held band", (0.15, 0.35, 0.85), 0.6), "held band", (D(70), 0, 0)), lena.p["elbowL"])
    scar = scar_band(resc)
    beasts = []
    rnd = random.Random(21)
    for k in range(9):
        b = make_beast()
        b[0].scale = (1.1 + 0.25 * rnd.random(),) * 3
        beasts.append(b)
    mom_b = beasts[0]
    mom_b[0].scale = (1.05, 1.05, 1.05)
    marks = mom_marks(mom_b[0], mom_b[2])
    # where each creature comes from (the forest edges ahead of the bus) and where it stops in the beam
    starts, stops = [], []
    for k in range(9):
        side = 1 if k % 2 else -1
        starts.append(Vector((X_STOP - 14 - 3.0 * k + rnd.uniform(-1, 1), ROAD_Y + side * rnd.uniform(9, 13), 0)))
        stops.append(Vector((X_STOP - 11.5 - 1.6 * (k % 4) - rnd.uniform(0, 2), ROAD_Y + side * (0.8 + 0.9 * (k % 3)), 0)))
    mom_stop = Vector((X_STOP - 6.5, BUS_Y - 0.2, 0))
    mom_start = Vector((X_STOP - 24, ROAD_Y + 10.5, 0))
    mom_leave = Vector((X_STOP - 9, ROAD_Y + 14, 0))

    print("build: animation", flush=True)
    cam = make_camera(scene)
    cam.data.lens = 14
    arms = POVArms(cam)
    arms.reach = 1.1
    rs = random.Random(3)
    shake = [(rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1)) for _ in range(N + 3)]
    show_at(scar, [(T_SLEEVE, END + 2)])
    radio_spans = [(at("radio1") - 0.1, at("radio1", 1) + 0.1), (at("radio2") - 0.1, at("radio2", 1) + 0.1)]
    events = dict(radio=[list(s) for s in radio_spans], sleeve=T_SLEEVE, die=T_DIE, stop=T_STOP, up=T_UP,
                  come=T_COME, mom=T_MOM, push=T_PUSH, look=T_LOOK, go=T_GO, start=T_START)

    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS
        bx = bus_x(t)
        BUSR.location = (bx, BUS_Y, 0)
        BUSR.keyframe_insert("location", frame=f)
        running = t < T_DIE or t >= T_START
        # ---------------- lights: interior lamps low while driving, die with the engine; one headlight stays
        flick = 0.3 if T_DIE <= t < T_DIE + 0.8 and math.sin(t * 40) > 0 else 1.0
        for lt in bus_lights:
            lt.data.energy = (0 if "spill" in lt.name else (2.2 * flick if running or t < T_DIE + 0.8 else 0.0))
            lt.data.keyframe_insert("energy", frame=f)
        for j, m in enumerate(hl_mats):
            on = 45.0 if (j == 0 or running) else 0.0
            m.node_tree.nodes["Emission"].inputs["Strength"].default_value = on * (flick if j else 1.0)
            m.node_tree.nodes["Emission"].inputs["Strength"].keyframe_insert("default_value", frame=f)
        bus_beam.data.energy = 1400 if running else 900
        bus_beam.data.keyframe_insert("energy", frame=f)
        talk = any(a <= t <= b for a, b in radio_spans)
        blink = talk and math.sin(t * 22) > -0.2
        led.node_tree.nodes["Emission"].inputs["Strength"].default_value = 25.0 if blink else (3.0 if running else 0.0)
        led.node_tree.nodes["Emission"].inputs["Strength"].keyframe_insert("default_value", frame=f)
        radio_l.data.energy = 6.0 if blink else 0.0
        radio_l.data.keyframe_insert("energy", frame=f)
        # ---------------- eyes in the trees open when the bus has stopped
        show([e for e in eyes], f, t > T_STOP + 0.5 and t < T_START)

        # ---------------- the rescuer: driving; turns his head; the sleeve; whispers; restarts
        turn_h = max(win(t, at("resc1") - 0.3, at("resc3", 1), 0.5), win(t, at("resc4"), at("resc4", 1), 0.4))
        sleeve = win(t, T_SLEEVE, at("resc3", 1) + 0.3, 0.5)
        resc.pose(f, t, Wt(t, 1.3, -0.65, FLOOR - 0.05), facing=90, sit=1, seat_h=0.45, lean=0,
                  reach=(lerp(70, 120, sleeve), lerp(-5, -60, sleeve)), reach2=(60, 5),
                  look=(lerp(0, -120, turn_h), lerp(0, -5, turn_h)), worry=1.4 + 0.8 * seg(t, T_DIE, T_DIE + 0.5),
                  talk=None)
        # ---------------- Lena: asleep against the window; up at the radio; at the front with me; the band
        seat = Wt(t, 5.1, 1.0, FLOOR - 0.05)
        up_r = win(t, at("lena1") - 0.4, at("resc2", 1), 0.4)
        follow = seg(t, T_UP + 0.4, T_UP + 2.4)
        front = Wt(t, 2.6, 0.75, FLOOR)
        lp = seat.lerp(front, follow)
        standing = follow > 0.02
        point = win(t, at("lena2"), at("lena2", 1) + 0.3, 0.3)
        reachr = win(t, at("radio2"), at("radio2", 1) + 0.4, 0.4)
        lena.pose(f, t, lp, facing=lerp_yaw(90, 90, 1) if not standing else 90,
                  sit=0.0 if standing else 1.0, seat_h=0.45, lean=lerp(0, -10, up_r),
                  run=0.3 if 0.05 < follow < 0.95 else 0.0, run_rate=1.6,
                  hug=0.35 * (1 - up_r) * (1 - reachr) if not standing else 0.0,
                  reach=(lerp(40, 100, max(point, reachr)), 10) if (point > 0.01 or reachr > 0.01) else None,
                  reach2=(lerp(30, 75, seg(t, at("lena4") - 0.6, at("lena4"))), -15),
                  look=(lerp(-60, 0, max(up_r, standing * 1.0, reachr)), lerp(-10, 5, up_r)),
                  worry=lerp(2.2, 2.8, seg(t, T_COME, T_COME + 1)) * (1 - 0.5 * seg(t, at("lena4") - 1, at("lena4"))))
        # ---------------- the creatures
        for k, b in enumerate(beasts):
            if k == 0:
                continue
            u = seg(t, T_COME + 0.35 * k, T_COME + 0.35 * k + 4.5)
            back = seg(t, T_PUSH + 0.2, T_PUSH + 2.5)
            p = starts[k].lerp(stops[k], ease(u))
            p = p + Vector((-3.5 - 1.0 * (k % 3), 0.4 * (k % 2 - 0.5), 0)) * ease(back)
            vis = T_COME + 0.35 * k - 0.2 <= t < T_START + 2.0
            yaw = math.degrees(math.atan2((stops[k] - starts[k]).y, (stops[k] - starts[k]).x)) if u < 0.99 else 0
            beast_walk(b, t, f, p if vis else AWAY, yaw, 1.0 if 0.01 < u < 0.99 or 0.01 < back < 0.99 else 0.15,
                       crouch=0.4 * back)
        # her: from the trees to the front of the bus; turns to them and pushes; looks at us; walks away
        u = seg(t, T_MOM - 3.5, T_MOM + 1.2)
        p = mom_start.lerp(mom_stop, ease(u))
        go = seg(t, T_GO, T_GO + 5.0)
        p = p.lerp(mom_leave, ease(go))
        face_them = seg(t, T_PUSH - 0.3, T_PUSH + 0.4) * (1 - seg(t, T_LOOK - 0.2, T_LOOK + 0.5))
        to_bus = 0.0
        yaw = lerp_yaw(0.0, 180.0, face_them)                              # 0: towards the bus (+X)
        if go > 0:
            yaw = lerp_yaw(yaw, math.degrees(math.atan2((mom_leave - mom_stop).y, (mom_leave - mom_stop).x)),
                           seg(t, T_GO, T_GO + 0.8))
        vis = T_MOM - 3.6 <= t < T_GO + 5.5
        beast_walk(mom_b, t, f, p if vis else AWAY, yaw, 1.0 if (0.01 < u < 0.99 or 0.01 < go < 0.99) else 0.1,
                   rate=0.9, push=win(t, T_PUSH, T_PUSH + 2.2, 0.3), crouch=0.2 * to_bus)

        # ---------------- the camera (my eyes)
        seat_c = Wt(t, 5.35, 0.75, EYE_SIT)
        stand_c = Wt(t, 2.25, 0.2, EYE_STAND)
        k_up = seg(t, T_UP, T_UP + 2.0)
        pos = seat_c.lerp(stand_c, ease(k_up))
        radio = Wt(t, 0.3, 0.45, FLOOR + 0.92)
        lena_h = lena.p["root"].location + Vector((0, 0, 0.95 if not standing else 1.05))
        resc_h = Wt(t, 1.3, -0.65, FLOOR + 1.35)
        wrist = resc.hand_world("R") if t > T_SLEEVE - 0.5 else resc_h
        window = Wt(t, 4.0, BUS_HW + 4, 1.4)
        ahead = Vector((bx - 25, BUS_Y, 1.3))
        her = mom_b[0].location + Vector((0, 0, 2.0))
        her_wrist = mom_b[0].location + Vector((0.9, 0.9, 0.5))
        beats = [(-1, radio, 0.0), (at("lena1") - 0.2, lena_h, 0.4), (at("n1") + 0.4, window, 0.8),
                 (at("resc1") - 0.2, resc_h, 0.6), (T_SLEEVE + 0.3, wrist, 0.6), (at("resc3") - 0.1, resc_h, 0.5),
                 (at("radio2") - 0.3, radio, 0.4), (at("n3") + 0.3, ahead, 0.9), (at("resc4") - 0.2, resc_h, 0.4),
                 (T_UP, ahead, 1.2), (at("lena2") - 0.2, lena_h, 0.4), (at("lena2", 1) - 0.4, her, 0.6),
                 (at("n5") - 0.1, her_wrist, 0.6), (at("n6") - 0.2, her, 0.6), (at("lena3") - 0.1, lena_h, 0.4),
                 (at("n7") - 0.3, her, 0.4), (T_START - 0.2, ahead, 0.8), (at("lena4") - 0.4, lena_h, 0.5),
                 (at("lena4", 1) + 0.4, lena.hand_world("L"), 0.6)]
        yaw, pitch = look(pos, beats[0][1])
        for a, tgt, ramp in beats[1:]:
            if t >= a:
                y_, p_ = look(pos, tgt)
                k = seg(t, a, a + ramp) if ramp > 0 else 1.0
                yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
        lens = 14 + 62 * (1 - seg(t, at("radio1", 1) - 0.4, at("radio1", 1) + 0.6))       # the hook: close on the radio
        lens += 48 * win(t, T_SLEEVE + 0.5, at("n2", 1) + 0.6, 0.5)                    # the scar
        lens += 14 * win(t, at("radio2"), at("radio2", 1), 0.4)
        lens += 10 * win(t, T_COME + 1.0, at("n4", 1) + 0.5, 0.8)
        lens += 26 * win(t, at("n5"), at("n5", 1) + 0.3, 0.5)                          # the blue band on her wrist
        lens += 12 * win(t, at("n7"), T_GO + 0.6, 0.6)
        lens += 18 * win(t, at("lena4", 1) + 0.6, END, 0.6)                             # the band in Lena's fist
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
        moving = running and t > 0
        amp = 0.12 + (0.25 if moving else 0.0) + 0.6 * win(t, T_DIE, T_STOP, 0.2) + 0.3 * (0.05 < k_up < 0.95)
        amp += 0.35 * win(t, T_COME, T_START, 0.5)
        sx_, sy_, sz_ = shake[f]
        cam.location = pos + Vector((0, 0, 0.012 * math.sin(t * 9) * moving))
        cam.rotation_euler = (D(90 + pitch + sx_ * amp), D(sy_ * amp * 0.6), D(yaw + sz_ * amp))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        if k_up > 0.95:
            arms.set(f, "L", (-0.3, -0.3, -0.5))            # a hand on the seat back / the pole
            arms.set(f, "R", (0.28, -0.32, -0.52))
        else:
            arms.set(f, "L", (-0.3, -0.5, -0.45))
            arms.set(f, "R", (0.28, -0.5, -0.45))

    # ---------------- light: night; a dim moon
    bpy.ops.object.light_add(type="SUN", rotation=(D(55), D(15), D(-30)))
    sun = bpy.context.object
    sun.data.angle = D(8)
    sun.data.energy = 0.1
    sun.data.color = (0.55, 0.6, 0.9)
    setup_render(scene, samples=int(os.environ.get("SAMPLES", "12")), res=(540, 960), sky=(0.03, 0.04, 0.08),
                 sky_strength=1.0)
    scene.cycles.max_bounces = 3
    scene.cycles.transparent_max_bounces = 16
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
            sc.render.filepath = os.path.join(HERE, "test", f"s7_{int(fr_):04d}.png")
            bpy.ops.render.render(write_still=True)
