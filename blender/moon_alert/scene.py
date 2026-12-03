"""
«به ماه نگاه نکن» — cartoon POV horror short (the look of «واگن آخر» episode 1, darker).

Midnight, alone on the sofa.  A cartoon on TV; in a blink the screen tears into an emergency alert: «امشب به ماه
نگاه نکنید».  The lamp goes off, a strip of white moonlight lies on the carpet through the curtains, three knocks,
a calm voice behind the front door says it is an officer, the handle moves, the TV will not switch off — and when
we finally look, the curtains are open and the huge moon in the window opens its eye.
Every beat follows times.py (the user's recording, or estimates until it arrives).  Rendered on twos.

    ../cast/vendor/venv/bin/python scene.py --still 9,300,700        -> test/still_XXXX.png
    ../cast/vendor/venv/bin/python scene.py --save                   -> scene.blend (render.py / chain.sh)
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

random.seed(21)
N = int(END * FPS)


def at(key, k=0):
    return KEY_OF[key][k]


def yaw_to(d):
    return math.degrees(math.atan2(-d.x, d.y)) % 360


def look(pos, target):
    d = Vector(target) - pos
    return yaw_to(d), math.degrees(math.atan2(d.z, d.xy.length))


def lerp_yaw(a, b, u):
    return a + ((b - a + 180) % 360 - 180) * u


def win(t, a, b, ramp=0.4):
    return seg(t, a - ramp, a) * (1 - seg(t, b, b + ramp))


# ================================================================== story times
T_GLITCH = 0.3                                   # the cartoon tears into static...
T_ALERT1 = at("tv1") - 0.08                      # ...and the red alert (the beep)
T_ALERT2 = at("tv2") - 0.25
T_LAMP = at("n2") + 0.5                          # I switch the lamp off
T_ALERT3 = at("tv3") - 0.25
T_KNOCKS = [at("st1") - 2.0, at("st1") - 1.55, at("st1") - 1.1]
T_FEET = (at("st1") - 2.2, at("n4") + 1.4)       # two shadows in the light under the front door
T_HANDLE = (at("st2") + 0.7, at("st2", 1) + 0.6)  # the handle goes down, slowly, and up again
T_REMOTE = at("n4") + 0.45                       # click: the TV goes black...
T_TV_ON = at("tv4") - 0.7                        # ...and switches itself back on (static, then the alert)
T_CURTAIN = (at("n4") + 1.6, at("tv4") + 1.0)    # behind our back the curtains open
T_TURN = at("n5") + 0.2                          # we turn to the window
T_EYE = at("n6") - 1.4                           # the moon opens its eye

ROOM_X, ROOM_Y0, ROOM_Y1, ROOM_H = 2.2, -2.6, 2.4, 2.6
CAM = Vector((0.0, -1.85, 1.08))
TV = Vector((0.0, 2.0, 1.05))
WIN_Y, WIN_Z, WIN_W, WIN_H = 0.25, 1.45, 1.45, 1.3          # window in the left wall
DOOR_Y = 0.85                                                # front door in the right wall
LAMP = Vector((0.85, -1.55, 0.0))
MOON = Vector((-14.0, 10.6, 3.7))
MOON_R = 3.3


# ================================================================== the room
def screen_plane(name, img=None, y=0.0, noise=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Strength"].default_value = 1.4
    if noise:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.noise_dimensions = "4D"
        n.inputs["Scale"].default_value = 180.0
        n.inputs["Detail"].default_value = 1.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.38
        ramp.color_ramp.elements[1].position = 0.62
        nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], e.inputs["Color"])
    else:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(img)
        nt.links.new(tex.outputs["Color"], e.inputs["Color"])
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(TV.x, TV.y - 0.045 - y, TV.z), rotation=(D(90), 0, 0))
    o = bpy.context.object
    o.scale = (1.52, 0.855, 1)
    bpy.ops.object.transform_apply(scale=True)
    o.name = name
    o.data.materials.append(m)
    o.visible_shadow = False
    return o, m


def build_room(here):
    wall = toon("Wallpaper", (0.3, 0.33, 0.4), 0.1)
    floor_m = toon("Wood floor", (0.45, 0.3, 0.2), 0.08)
    ceil = toon("Ceiling", (0.6, 0.6, 0.62), 0.08)
    box((0, -0.1, -0.05), (2 * ROOM_X + 0.4, ROOM_Y1 - ROOM_Y0 + 0.6, 0.1), floor_m, "Floor")
    box((0, -0.1, ROOM_H + 0.05), (2 * ROOM_X + 0.4, ROOM_Y1 - ROOM_Y0 + 0.6, 0.1), ceil, "Ceiling")
    box((0, ROOM_Y1 + 0.1, ROOM_H / 2), (2 * ROOM_X + 0.4, 0.2, ROOM_H), wall, "Front wall")
    box((0, ROOM_Y0 - 0.1, ROOM_H / 2), (2 * ROOM_X + 0.4, 0.2, ROOM_H), wall, "Back wall")
    # left wall with the window hole
    y0, y1 = WIN_Y - WIN_W / 2, WIN_Y + WIN_W / 2
    z0, z1 = WIN_Z - WIN_H / 2, WIN_Z + WIN_H / 2
    lx = -ROOM_X - 0.1
    box((lx, (ROOM_Y0 - 0.2 + y0) / 2, ROOM_H / 2), (0.2, y0 - ROOM_Y0 + 0.2, ROOM_H), wall, "Left wall a")
    box((lx, (y1 + ROOM_Y1 + 0.2) / 2, ROOM_H / 2), (0.2, ROOM_Y1 + 0.2 - y1, ROOM_H), wall, "Left wall b")
    box((lx, WIN_Y, z0 / 2), (0.2, WIN_W, z0), wall, "Left wall low")
    box((lx, WIN_Y, (z1 + ROOM_H) / 2), (0.2, WIN_W, ROOM_H - z1), wall, "Left wall high")
    frame_m = toon("Window frame", (0.85, 0.83, 0.78), 0.1)
    box((-ROOM_X + 0.02, WIN_Y, z0 - 0.03), (0.16, WIN_W + 0.1, 0.06), frame_m, "Sill")
    # right wall with the front door
    rx = ROOM_X + 0.1
    d0, d1 = DOOR_Y - 0.5, DOOR_Y + 0.5
    box((rx, (ROOM_Y0 - 0.2 + d0) / 2, ROOM_H / 2), (0.2, d0 - ROOM_Y0 + 0.2, ROOM_H), wall, "Right wall a")
    box((rx, (d1 + ROOM_Y1 + 0.2) / 2, ROOM_H / 2), (0.2, ROOM_Y1 + 0.2 - d1, ROOM_H), wall, "Right wall b")
    box((rx, DOOR_Y, (2.1 + ROOM_H) / 2), (0.2, 1.0, ROOM_H - 2.1), wall, "Door lintel")
    door_m = toon("Front door", (0.36, 0.22, 0.14), 0.1)
    door = box((ROOM_X + 0.06, DOOR_Y, 1.05), (0.07, 0.96, 2.06), door_m, "Front door", bevel=0.015)
    for k, z in enumerate((0.55, 1.5)):
        box((ROOM_X + 0.015, DOOR_Y, z), (0.02, 0.7, 0.7 if k == 0 else 0.8), toon("Door panel", (0.3, 0.18, 0.11), 0.1),
            "Door panel")
    hm = toon("Brass", (0.8, 0.62, 0.3), 0.25)
    handle = empty("Handle pivot", (ROOM_X - 0.02, DOOR_Y - 0.36, 1.02))
    hb = box((ROOM_X - 0.0, DOOR_Y - 0.36, 1.02), (0.03, 0.06, 0.1), hm, "Handle base")
    lever = box((ROOM_X - 0.05, DOOR_Y - 0.27, 1.02), (0.03, 0.2, 0.035), hm, "Handle lever")
    parent_keep(lever, handle)
    handle.rotation_mode = "XYZ"
    # the hall light under the door, and the feet that stand in it
    gap_m = glow_mat("Hall light", (1.0, 0.85, 0.6), 0.0)
    box((ROOM_X - 0.12, DOOR_Y, 0.004), (0.24, 0.9, 0.006), gap_m, "Door gap glow")
    feet = [box((ROOM_X - 0.1, DOOR_Y + dy, 0.008), (0.2, 0.12, 0.006), toon("Foot shadow", (0, 0, 0), 0.0), "Foot")
            for dy in (-0.12, 0.12)]
    # the TV on a low cabinet
    wood = toon("Cabinet", (0.3, 0.2, 0.14), 0.08)
    box((0, TV.y + 0.1, 0.28), (1.9, 0.45, 0.56), wood, "TV cabinet", bevel=0.02)
    box((0, TV.y + 0.03, TV.z), (1.64, 0.08, 0.98), toon("TV body", (0.06, 0.06, 0.07), 0.05), "TV body", bevel=0.02)
    box((0, TV.y + 0.05, 0.6), (0.3, 0.15, 0.06), toon("TV body", (0.06, 0.06, 0.07), 0.05), "TV foot")
    tex = os.path.join(here, "textures")
    screens = {k: screen_plane(f"Screen {k}", os.path.join(tex, f"tv_{k}.png"), y=0.001 * n)[0]
               for n, k in enumerate(("cartoon", "alert1", "alert2", "alert3", "alert4"))}
    static, static_m = screen_plane("Screen static", noise=True, y=0.007)
    screens["static"] = static
    # wall clock at midnight, a shelf, a plant, a picture
    clock_c = Vector((1.25, ROOM_Y1 - 0.02, 1.95))
    face = rod(clock_c, clock_c + Vector((0, -0.03, 0)), 0.2, toon("Clock face", (0.93, 0.92, 0.86), 0.2), "Clock",
               verts=32)
    ink = toon("Clock hands", (0.05, 0.05, 0.05), 0.0)
    box(clock_c + Vector((0, -0.04, 0.07)), (0.025, 0.01, 0.15), ink, "Hour hand")
    box(clock_c + Vector((0.004, -0.045, 0.09)), (0.015, 0.01, 0.19), ink, "Minute hand")
    box((-1.4, ROOM_Y1 - 0.18, 0.9), (0.9, 0.32, 1.8), toon("Shelf", (0.33, 0.23, 0.16), 0.08), "Shelf", bevel=0.02)
    for k in range(9):
        box((-1.75 + 0.08 * k, ROOM_Y1 - 0.3, 1.25 + 0.0), (0.06, 0.2, 0.28 + 0.04 * (k % 3)),
            toon(f"Book {k % 3}", [(0.55, 0.15, 0.15), (0.2, 0.3, 0.5), (0.6, 0.55, 0.3)][k % 3], 0.1), "Book")
    rod((1.85, ROOM_Y1 - 0.35, 0), (1.85, ROOM_Y1 - 0.35, 0.4), 0.16, toon("Pot", (0.55, 0.3, 0.2), 0.1), "Pot")
    for dx, dz in ((0, 0.75), (-0.12, 0.62), (0.13, 0.6)):
        ball((1.85 + dx, ROOM_Y1 - 0.35, dz), 0.2, toon("Plant", (0.2, 0.38, 0.22), 0.1), "Leaves")
    box((-0.9, ROOM_Y1 - 0.02, 1.75), (0.6, 0.03, 0.45), toon("Picture", (0.5, 0.45, 0.35), 0.1), "Picture")
    # carpet, sofa (we sit on it), the side table with the lamp
    box((0, -0.2, 0.01), (2.8, 2.6, 0.02), toon("Carpet", (0.42, 0.14, 0.13), 0.08), "Carpet")
    sofa = toon("Sofa", (0.2, 0.32, 0.3), 0.08)
    box((0, -2.15, 0.25), (2.2, 0.9, 0.5), sofa, "Sofa seat", bevel=0.06)
    box((0, -2.5, 0.75), (2.2, 0.25, 0.8), sofa, "Sofa back", bevel=0.06)
    for sx in (-1, 1):
        box((sx * 1.15, -2.15, 0.45), (0.25, 0.9, 0.5), sofa, "Sofa arm", bevel=0.06)
    box((LAMP.x + 0.2, LAMP.y, 0.3), (0.45, 0.45, 0.6), wood, "Side table", bevel=0.02)
    lb = Vector((LAMP.x + 0.2, LAMP.y, 0.6))
    rod(lb, lb + Vector((0, 0, 0.35)), 0.025, toon("Lamp stand", (0.7, 0.65, 0.55), 0.2), "Lamp stand")
    shade_m = glow_mat("Lamp shade", (1.0, 0.78, 0.5), 0.0)
    bpy.ops.mesh.primitive_cone_add(radius1=0.2, radius2=0.12, depth=0.24, location=lb + Vector((0, 0, 0.42)),
                                    vertices=24, end_fill_type="NOTHING")
    finish(bpy.context.object, shade_m, "Lamp shade", True)
    bpy.ops.object.light_add(type="POINT", location=lb + Vector((0, 0, 0.38)))
    lamp = no_cam(bpy.context.object)
    lamp.data.color = (1.0, 0.72, 0.45)
    lamp.data.shadow_soft_size = 0.1
    # curtains (thick: their gap throws the strip of moonlight onto the carpet)
    cur_m = toon("Curtain", (0.5, 0.42, 0.55), 0.08)
    curtains = []
    for sx in (-1, 1):
        c = box((-ROOM_X + 0.1, WIN_Y + sx * 0.46, WIN_Z), (0.06, 0.78, WIN_H + 0.5), cur_m, "Curtain", bevel=0.02)
        curtains.append(c)
    box((-ROOM_X + 0.1, WIN_Y, WIN_Z + WIN_H / 2 + 0.3), (0.05, WIN_W + 1.6, 0.05), toon("Rod", (0.2, 0.2, 0.2), 0.1),
        "Curtain rod")
    # TV light (follows the picture), moonlight (a cold spot from the moon)
    bpy.ops.object.light_add(type="AREA", location=(TV.x, TV.y - 0.3, TV.z), rotation=(D(-90), 0, 0))
    tvl = no_cam(bpy.context.object)
    tvl.data.size = 1.2
    src = Vector((-5.0, 1.75, 4.2))                  # moonlight comes in steeper than the moon we see (cartoon cheat)
    bpy.ops.object.light_add(type="SPOT", location=src)
    moonl = no_cam(bpy.context.object)
    moonl.data.color = (0.78, 0.86, 1.0)
    moonl.data.spot_size = D(34)
    moonl.data.spot_blend = 0.3
    moonl.data.shadow_soft_size = 0.05
    d = Vector((-0.9, -0.6, 0.0)) - src
    moonl.rotation_mode = "QUATERNION"
    moonl.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(d)
    return dict(door_base=door.location.copy(), curtain_base={-1: curtains[0].location.copy(), 1: curtains[1].location.copy()},
                door=door, handle=handle, gap_m=gap_m, feet=feet, screens=screens, static_m=static_m,
                shade_m=shade_m, lamp=lamp, curtains=curtains, tvl=tvl, moonl=moonl)


def build_moon():
    glow = glow_mat("Moon", (0.86, 0.87, 0.8), 0.75)
    moon = ball(MOON, MOON_R, glow, "Moon", seg=40)
    crater = glow_mat("Moon crater", (0.55, 0.56, 0.55), 0.6)
    d = (CAM - MOON).normalized()
    rnd = random.Random(4)
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d).normalized()
    for _ in range(7):
        a, b = rnd.uniform(-0.65, 0.65), rnd.uniform(-0.65, 0.65)
        if abs(a) < 0.35 and abs(b) < 0.25:
            continue
        p = (d + side * a + up * b).normalized()
        c = ball(MOON + p * MOON_R * 0.97, MOON_R * rnd.uniform(0.08, 0.16), crater, "Crater", scale=(1, 1, 0.3))
        c.rotation_mode = "QUATERNION"
        c.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(p)
    # the eye: white, a pale iris, a black slit pupil; opens by scaling its pivot vertically
    eye = empty("Moon eye", tuple(MOON + d * MOON_R * 1.0))
    eye.rotation_mode = "QUATERNION"
    eye.rotation_quaternion = d.to_track_quat("Z", "Y")                    # local +Z towards us, +Y up
    white = glow_mat("Moon eye white", (1.0, 0.96, 0.8), 1.3)
    iris = glow_mat("Moon iris", (0.75, 0.05, 0.03), 1.4)
    pupil = toon("Moon pupil", (0.0, 0.0, 0.0), 0.0)
    socket = toon("Moon eye socket", (0.12, 0.12, 0.13), 0.0)
    sock = ball(tuple(MOON + d * MOON_R * 0.985), 1.0, socket, "Eye socket", scale=(2.1, 0.1, 0.2))
    sock.rotation_mode = "QUATERNION"
    sock.rotation_quaternion = d.to_track_quat("Z", "Y")
    parts = [ball((0, 0, 0.0), 1.45, white, "Eye white", scale=(1.25, 0.62, 0.25)),
             ball((0, 0, 0.3), 0.72, iris, "Eye iris", scale=(1, 1, 0.12)),
             ball((0, 0, 0.42), 0.56, pupil, "Eye pupil", scale=(0.28, 1, 0.1))]
    for o in parts:
        parent_local(o, eye)
    eye.scale = (1, 0.02, 1)
    return moon, eye


def darken(k):
    for m in bpy.data.materials:
        if m.use_nodes and any(x.type == "BSDF_TOON" for x in m.node_tree.nodes):
            for n in m.node_tree.nodes:
                if n.type == "EMISSION":
                    n.inputs["Strength"].default_value *= k


def tv_state(t):
    """which picture is on the screen at time t"""
    if t < T_GLITCH:
        return "cartoon"
    if t < T_ALERT1:
        return "static"
    if t < T_ALERT2 - 0.12:
        return "alert1"
    if t < T_ALERT2:
        return "static"
    if t < T_ALERT3 - 0.12:
        return "alert2"
    if t < T_ALERT3:
        return "static"
    if t < T_REMOTE:
        return "alert3"
    if t < T_TV_ON:
        return "off"
    if t < T_TV_ON + 0.6:
        return "static"
    return "alert4"


# ================================================================== build
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, N
    scene.frame_step = 2
    here = os.path.dirname(os.path.abspath(__file__))
    R = build_room(here)
    moon, eye = build_moon()
    cam = make_camera(scene)
    cam.data.lens = 12
    arms = POVArms(cam)
    arms.reach = 1.1
    remote_m = toon("Remote", (0.08, 0.08, 0.09), 0.05)
    remote = box((0, 0, 0), (0.05, 0.025, 0.17), remote_m, "Remote", bevel=0.008)
    for k in range(3):
        b = box((0, 0.014, -0.04 + 0.03 * k), (0.012, 0.006, 0.012), toon("Remote button", (0.7, 0.15, 0.12), 0.3),
                "Remote button")
        parent_local(b, remote)
    parent_local(remote, cam)
    remote.rotation_mode = "XYZ"
    rnd = random.Random(5)
    shake = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) for _ in range(N + 3)]
    events = dict(glitch=T_GLITCH, alerts=[T_ALERT1, T_ALERT2, T_ALERT3, T_TV_ON + 0.6], lamp=T_LAMP,
                  knocks=T_KNOCKS, feet=T_FEET, handle=T_HANDLE, remote=T_REMOTE, tv_on=T_TV_ON,
                  curtain=T_CURTAIN, turn=T_TURN, eye=T_EYE, statics=[])
    prev = None
    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS
        st = tv_state(t)
        if st != prev and st == "static":
            events["statics"].append(round(t, 3))
        prev = st
        for k, o in R["screens"].items():
            show([o], f, k == st)
        sm = R["static_m"].node_tree.nodes
        sm["Noise Texture"].inputs["W"].default_value = t * 37.0
        sm["Noise Texture"].inputs["W"].keyframe_insert("default_value", frame=f)
        # ---------------- TV light: follows the picture
        pulse = 0.75 + 0.25 * math.sin(2 * math.pi * t * 1.1)
        col, en = {"cartoon": ((0.6, 0.8, 1.0), 16), "static": ((0.85, 0.88, 1.0), 14 + 8 * math.sin(t * 61)),
                   "alert1": ((1.0, 0.1, 0.08), 20 * pulse), "alert2": ((1.0, 0.1, 0.08), 20 * pulse),
                   "alert3": ((1.0, 0.1, 0.08), 20 * pulse), "alert4": ((1.0, 0.08, 0.06), 24 * pulse),
                   "off": ((0, 0, 0), 0.0)}[st]
        R["tvl"].data.color = col
        R["tvl"].data.energy = en
        R["tvl"].data.keyframe_insert("color", frame=f)
        R["tvl"].data.keyframe_insert("energy", frame=f)
        # ---------------- the lamp: on (dim, warm) until I switch it off
        lamp_on = 1 - seg(t, T_LAMP, T_LAMP + 0.06)
        R["lamp"].data.energy = 22 * lamp_on
        R["lamp"].data.keyframe_insert("energy", frame=f)
        R["shade_m"].node_tree.nodes["Emission"].inputs["Strength"].default_value = 2.5 * lamp_on
        R["shade_m"].node_tree.nodes["Emission"].inputs["Strength"].keyframe_insert("default_value", frame=f)
        # ---------------- curtains: a narrow gap; behind our back they open wide
        op = ease(seg(t, *T_CURTAIN))
        for sx, c in zip((-1, 1), R["curtains"]):
            c.location = R["curtain_base"][sx] + Vector((0, sx * 0.62 * op, 0))
            c.keyframe_insert("location", frame=f)
        # moonlight: a faint strip at first, it swells through the gap, floods the room when they are open
        R["moonl"].data.energy = 1300 * (0.8 + 0.4 * seg(t, at("n2"), at("tv3", 1))) * (1 + 0.5 * op)
        R["moonl"].data.keyframe_insert("energy", frame=f)
        # ---------------- the front door: knocks shake it; feet under it; the handle goes down
        knock = max([max(0.0, 1 - abs(t - tk) / 0.1) for tk in T_KNOCKS] + [0.0])
        R["door"].location = R["door_base"] + Vector((0.012 * knock, 0, 0))
        R["door"].keyframe_insert("location", frame=f)
        gl = win(t, at("tv3") - 0.6, at("tv4"), 0.6)
        R["gap_m"].node_tree.nodes["Emission"].inputs["Strength"].default_value = 2.2 * gl
        R["gap_m"].node_tree.nodes["Emission"].inputs["Strength"].keyframe_insert("default_value", frame=f)
        show(R["feet"], f, T_FEET[0] <= t <= T_FEET[1])
        hd = ease(seg(t, T_HANDLE[0], T_HANDLE[0] + 1.4)) * (1 - ease(seg(t, T_HANDLE[1] - 0.5, T_HANDLE[1])))
        R["handle"].rotation_euler = (D(-38) * hd + D(2) * math.sin(t * 23) * hd, 0, 0)
        R["handle"].keyframe_insert("rotation_euler", frame=f)
        # ---------------- the moon's eye
        e = ease(seg(t, T_EYE, T_EYE + 1.1))
        eye.scale = (1, 0.02 + 0.98 * e, 1)
        eye.keyframe_insert("scale", frame=f)

        # ---------------- the camera (my eyes): on the sofa
        tv_c = TV + Vector((0, 0, -0.02))
        clock = Vector((1.25, ROOM_Y1, 1.95))
        lamp_sw = LAMP + Vector((0.2, 0.0, 0.85))
        strip = Vector((-0.9, -0.5, 0.0))
        door_c = Vector((ROOM_X, DOOR_Y, 1.05))
        door_low = Vector((ROOM_X, DOOR_Y, 0.2))
        handle_c = Vector((ROOM_X, DOOR_Y - 0.3, 1.02))
        window = Vector((-ROOM_X, WIN_Y, WIN_Z + 0.1))
        eye_c = MOON + (CAM - MOON).normalized() * MOON_R
        tg = [(-1, at("n1") + 1.0, tv_c),
              (at("n1") + 1.0, at("n1") + 3.0, clock),
              (at("n1") + 3.0, T_LAMP - 0.5, tv_c),
              (T_LAMP - 0.5, T_LAMP + 0.6, lamp_sw),
              (T_LAMP + 0.6, at("n2", 1) + 0.3, strip),
              (at("n2", 1) + 0.3, T_KNOCKS[0] + 0.05, tv_c),
              (T_KNOCKS[0] + 0.05, at("n3"), door_c),
              (at("n3"), at("st2") - 0.2, door_low),
              (at("st2") - 0.2, at("st2", 1) + 0.4, handle_c),
              (at("st2", 1) + 0.4, T_TURN, tv_c),
              (T_TURN, END + 2, window)]
        yaw, pitch = 0.0, 0.0
        for j, (a, b, tgt) in enumerate(tg):
            ramp = 0.12 if a == T_KNOCKS[0] + 0.05 else (1.6 if a == T_TURN else 0.5)
            k = 1.0 if j == 0 else win(t, a, b, ramp)
            if k <= 0:
                continue
            y_, p_ = look(CAM, tgt)
            yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
        if t > T_EYE - 0.5:                                  # at the very end: straight into the eye
            y_, p_ = look(CAM, eye_c)
            k = seg(t, T_EYE - 0.5, T_EYE + 0.6)
            yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
        hook = 10 + 9 * seg(t, T_GLITCH, T_GLITCH + 0.12)            # start close on the TV, slam in at the alert
        lens = 12 + hook * (1 - seg(t, at("tv1", 1) - 0.2, at("n1") + 2.0)) + 6 * win(t, at("tv3"), at("tv3", 1), 0.8) \
            + 8 * win(t, T_KNOCKS[0] + 0.1, at("st1", 1) + 0.4, 0.5) \
            + 9 * win(t, at("st2") + 0.3, at("st2", 1) + 0.3, 0.8) + 6 * win(t, at("tv4"), at("tv4", 1), 0.8) \
            + 22 * seg(t, T_EYE - 0.3, END)
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
        fear = max(win(t, T_KNOCKS[0], at("n4"), 0.3), win(t, at("tv4"), END + 2, 0.5))
        breath = 0.006 * math.sin(t * 2.4 * (1 + 0.7 * fear))
        jolt = max([max(0.0, 1 - abs(t - tk) / 0.15) for tk in T_KNOCKS] + [0.0])
        amp = 0.12 + 0.35 * fear + 2.0 * jolt + 1.5 * max(0.0, 1 - abs(t - T_ALERT1) / 0.25)
        sx_, sy_, sz_ = shake[f]
        cam.location = CAM + Vector((0, 0, breath))
        cam.rotation_euler = (D(90 + pitch + sx_ * amp * 0.5), D(sy_ * amp * 0.3), D(yaw + sz_ * amp * 0.5))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        # ---------------- my hands: the remote in the right; the lamp; pointing the remote at the TV
        reach_l = win(t, T_LAMP - 0.45, T_LAMP + 0.35, 0.3)
        point = win(t, T_REMOTE - 0.6, T_TV_ON + 0.3, 0.35)
        hand_r = Vector((0.2, -0.42, -0.42))
        if reach_l > 0:
            sw = world_to_cam(cam, lamp_sw)
            hand_r = hand_r.lerp(sw, reach_l)
        hand_r = hand_r.lerp(Vector((0.1, -0.2, -0.5)), point)
        arms.set(f, "R", hand_r)
        arms.set(f, "L", (-0.22, -0.46, -0.42))
        remote.location = hand_r + Vector((-0.01, 0.03, -0.07))
        remote.rotation_euler = (D(-60 + 40 * point), 0, D(8))
        remote.keyframe_insert("location", frame=f)
        remote.keyframe_insert("rotation_euler", frame=f)

    darken(0.035)
    setup_render(scene, samples=int(os.environ.get("SAMPLES", "16")), res=(540, 960), sky=(0.0, 0.0, 0.0),
                 sky_strength=0.0)
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    with open(os.path.join(here, "events.json"), "w") as fh:
        json.dump(events, fh, indent=1)
    scene.frame_set(1)
    return scene


if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "test"), exist_ok=True)
    run_cli(build(), "scene.blend")
