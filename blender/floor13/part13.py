"""
«طبقه‌ی ۱۳» — puppet style of «واگن آخر».  Night, the lift of our building: Lena and I come home with the shopping.
I press 7; the lift goes past 7... 8, 9, 10... and stops at 13 — our building has ten floors.  The doors open on a
grey, wrong copy of our corridor; our front door is half open and dark.  Mom's voice: "kids? come in...".  Lena runs
for it, I catch her hand — my phone buzzes: Mom is still at work.  A tall shadow comes out of our door; I hammer the
close button, grey hands come through the gap, the doors shut, the lift drops: 7, ding, warm light.  We are home...
but Lena's bunny is gone.  Behind the closed lift doors: "Lena dear... you left your doll here..."  The lamp over
the lift says 13.  Black.

    ../cast/vendor/venv/bin/python part13.py --save
    ../cast/vendor/venv/bin/python part13.py --still 49,361
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: F401,F403,E402
from captions import END, KEY_OF, PHONE_MSG  # noqa: E402

random.seed(13)
T = KEY_OF
FPS = 24
EYE = 1.45
HW, HD, HH = 0.75, 0.95, 2.3            # lift cabin half width, half depth, height
DOOR_Y = HD                              # the cabin doors (the landing doors just in front)
CAM0 = Vector((0.28, -0.45, EYE))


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
CLOSE0 = 0.6                                  # the doors close (ground floor)
PRESS7 = 1.4                                  # I press 7
RIDE0 = CLOSE0 + 1.6                          # we start to rise
PASS7 = at("me1") - 0.4                       # 7 goes by
TO13 = at("lena2", 1) + 0.5                   # 13
OPEN13 = at("n1") - 1.6                       # ding, the doors open
STEP0, STEP1 = at("lena4") - 0.3, at("lena4") + 0.9      # Lena runs for our door
GRAB = at("me2") - 0.1                        # I catch her hand
PHONE0, PHONE1 = at("n2") - 1.2, at("n2", 1) + 0.2       # my phone: Mom's message
SHADOW0 = at("me3") - 0.9                     # the tall shadow comes out of our door
PULL0, PULL1 = at("me3"), at("me3") + 0.9               # I pull Lena back in (the bunny falls)
PRESS0 = at("me3", 1)                         # I hammer the close button
CLOSE13 = at("voice2", 1) + 0.4               # the doors finally shut (grey hands in the gap)
DROP0, DROP1 = CLOSE13 + 0.3, at("lena5") - 1.2           # the lift drops
OPEN7 = at("lena5") - 0.9                     # 7, ding, the doors open on warm light
OUT0, OUT1 = at("lena6", 1) + 0.2, at("voice3") - 0.9    # we step out; the doors close behind us
CLOSE7 = at("voice3") - 0.7
LAMP13 = at("voice3", 1) - 0.2                # the lamp over the lift: 13
BLACK_T = at("voice3", 1) + 1.4


def floor_at(t):
    """the number on the display"""
    if t < RIDE0 + 0.5:
        return "1"
    if t < PASS7:
        return str(1 + int(6 * seg(t, RIDE0 + 0.5, PASS7 - 0.2)))
    if t < TO13 - 1.6:
        return str(7 + min(3, int((t - PASS7) / ((TO13 - 1.6 - PASS7) / 3.0)) + 1))
    if t < TO13:
        return "10" if int(t * 8) % 2 else ""       # flicker
    if t < DROP0:
        return "13"
    if t < DROP1:
        steps = ["13", "", "10", "9", "", "8", "7"]
        return steps[min(len(steps) - 1, int(len(steps) * (t - DROP0) / (DROP1 - DROP0)))]
    return "7"


def doors_open(t):
    """0 closed .. 1 open"""
    if t < CLOSE0 + 1.0:
        return 1 - seg(t, CLOSE0, CLOSE0 + 1.0)
    if t < OPEN13:
        return 0.0
    if t < PRESS0 + 0.6:
        return seg(t, OPEN13, OPEN13 + 1.1)
    if t < OPEN7:
        return 1 - seg(t, PRESS0 + 0.6, CLOSE13) ** 0.7     # agonisingly slow
    if t < CLOSE7:
        return seg(t, OPEN7, OPEN7 + 1.0)
    return 1 - seg(t, CLOSE7, CLOSE7 + 1.0)


def which_corridor(t):
    if OPEN13 - 0.2 <= t < DROP0:
        return "13"
    return "7"


def cam_pos(t):
    p = CAM0.copy()
    if STEP0 < t < PULL1:                     # I step after Lena to the door
        p = p.lerp(Vector((0.15, 0.55, EYE)), seg(t, STEP0, GRAB) * (1 - seg(t, PULL0, PULL1)))
    if t >= OUT0:                             # out into our (real) corridor, then turn back to the lift
        p = p.lerp(Vector((0.1, 2.6, EYE)), seg(t, OUT0, OUT1))
    if DROP0 <= t < DROP1:                    # the drop: we sink a little, knees bending
        p.z -= 0.12 * math.sin(math.pi * seg(t, DROP0, DROP1))
    return p


def lena_pos(t):
    p = Vector((-0.38, 0.05, 0.0))
    if t >= STEP0 and t < OUT0:
        run = seg(t, STEP0, STEP1) * (1 - seg(t, PULL0, PULL1))
        p = p.lerp(Vector((-0.15, 1.55, 0.0)), run * (1 - 0.35 * seg(t, GRAB, GRAB + 0.4)))
    if t >= OUT0:
        p = p.lerp(Vector((-0.55, 2.9, 0.0)), seg(t, OUT0 - 0.2, OUT1 - 0.3))
    return p


SH_DOOR = Vector((1.05, 6.2, 0.0))


def shadow_pos(t):
    u = seg(t, SHADOW0, CLOSE13 - 0.6)
    return SH_DOOR.lerp(Vector((0.05, 1.55, 0.0)), u)


# ================================================================ sets


def lift(MS):
    parts = []
    steel, steel2, dark = MS["steel"], MS["steel2"], MS["dark"]
    parts.append(box((0, 0, -0.03), (2 * HW, 2 * HD, 0.06), MS["lift_floor"], "Lift floor"))
    parts.append(box((0, 0, HH + 0.03), (2 * HW, 2 * HD, 0.06), steel2, "Lift ceiling"))
    for sx in (-1, 1):
        parts.append(box((sx * HW, 0, HH / 2), (0.05, 2 * HD, HH), steel, "Lift side"))
        parts.append(rod((sx * (HW - 0.06), -0.7, 0.95), (sx * (HW - 0.06), 0.6, 0.95), 0.02, MS["rail"], "Handrail"))
    parts.append(box((0, -HD, HH / 2), (2 * HW, 0.05, HH), steel, "Lift back"))
    parts.append(box((0, -HD + 0.03, 1.35), (1.1, 0.01, 1.4), MS["mirror"], "Lift mirror"))
    for sx in (-1, 1):                                       # the front wall either side of the doors
        parts.append(box((sx * (0.5 + (HW - 0.5) / 2), HD, HH / 2), (HW - 0.5, 0.06, HH), steel, "Lift front"))
    parts.append(box((0, HD, 2.2), (1.0, 0.06, 0.2), steel, "Lift front top"))
    glow = glow_mat("Lift light", (1.0, 0.96, 0.86), 1.6)
    panel = box((0, 0, HH - 0.005), (1.0, 1.2, 0.02), glow, "Lift light panel")
    # button panel on the right wall
    parts.append(box((HW - 0.03, 0.62, 1.2), (0.02, 0.22, 0.6), MS["panel"], "Button panel"))
    buttons = {}
    for k in range(10):
        r_, c_ = divmod(k, 2)
        b = cyl_btn((HW - 0.05, 0.57 + c_ * 0.1, 0.98 + r_ * 0.1), MS["button"], f"Button {k + 1}")
        buttons[k + 1] = b
    lit7 = cyl_btn((HW - 0.052, 0.57, 0.98 + 3 * 0.1), glow_mat("Button lit", (1.0, 0.6, 0.15), 6.0), "Button 7 lit")
    closeb = cyl_btn((HW - 0.05, 0.62, 1.48), MS["button"], "Button close")
    # the floor display over the doors, inside (facing us) and the lamp over the landing doors (facing the corridor)
    parts.append(box((0, HD - 0.035, 2.1), (0.36, 0.02, 0.14), dark, "Display"))
    parts.append(box((0, HD + 0.21, 2.42), (0.36, 0.04, 0.16), dark, "Landing display"))
    return parts, panel, buttons, lit7, closeb


def cyl_btn(loc, m, name):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.012, location=loc, rotation=(0, D(90), 0), vertices=16)
    return finish(bpy.context.object, m, name, smooth=True)


def digits(inside=True):
    """text objects for every number the display ever shows"""
    out = {}
    red = glow_mat("Display red", (1.0, 0.25, 0.08), 8.0)
    for s in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "13"):
        cu = bpy.data.curves.new(f"Digit {s} {'in' if inside else 'out'}", "FONT")
        cu.body = s
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        cu.size = 0.1
        o = bpy.data.objects.new(cu.name, cu)
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.append(red)
        if inside:
            o.location = (0, HD - 0.048, 2.1)
            o.rotation_euler = (D(90), 0, 0)
        else:
            o.location = (0, HD + 0.235, 2.42)
            o.rotation_euler = (D(90), 0, D(180))
        out[s] = o
    return out


def doors(MS):
    """inner cabin doors (y = HD) and landing doors (y = HD + 0.1): two leaves each, sliding sideways"""
    leaves = []
    for y, m, nm in ((HD + 0.01, MS["door_in"], "Cabin door"), (HD + 0.11, MS["door_out"], "Landing door")):
        for sx in (-1, 1):
            leaves.append((box((sx * 0.25, y, 1.05), (0.5, 0.04, 2.1), m, f"{nm} {sx}", bevel=0.005), sx))
    return leaves


def corridor(name, MS, wrong=False):
    """our corridor (y from the lift to 9 m), our door on the right at y 6.2; the 'wrong' one is grey and dead"""
    root = empty(name)
    wall = MS["wall13"] if wrong else MS["wall7"]
    floor = MS["floor13"] if wrong else MS["floor7"]
    parts = [box((0, 5.1, -0.03), (2.4, 8.0, 0.06), floor, f"{name} floor"),
             box((0, 5.1, 2.63), (2.4, 8.0, 0.06), MS["ceil13"] if wrong else MS["ceil7"], f"{name} ceiling"),
             box((0, 5.1, 0.02), (1.0, 7.6, 0.02), MS["runner13"] if wrong else MS["runner7"], f"{name} runner")]
    for sx in (-1, 1):
        parts.append(box((sx * 1.2, 5.1, 1.3), (0.06, 8.0, 2.6), wall, f"{name} wall"))
        parts.append(box((sx * 1.16, 5.1, 0.06), (0.02, 8.0, 0.12), MS["skirting"], f"{name} skirting"))
    parts.append(box((0, 9.1, 1.3), (2.4, 0.06, 2.6), wall, f"{name} end wall"))
    parts.append(box((0, 9.05, 1.5), (0.9, 0.04, 1.1), MS["window13"] if wrong else MS["window7"], f"{name} window"))
    # the wall round the landing doors
    for sx in (-1, 1):
        parts.append(box((sx * 0.85, HD + 0.16, 1.3), (0.7, 0.06, 2.6), wall, f"{name} lift wall"))
    parts.append(box((0, HD + 0.16, 2.4), (1.0, 0.06, 0.4), wall, f"{name} lift wall top"))
    # doors along the corridor: ours on the right at y 6.2 (half open and black on 13)
    for (sx, y, num) in ((1, 6.2, "21"), (-1, 3.6, "22"), (-1, 7.4, "23"), (1, 3.2, "24")):
        ours = (y == 6.2)
        dcol = MS["door13"] if wrong else MS["door7"]
        parts.append(box((sx * 1.17, y, 1.05), (0.05, 1.05, 2.1), MS["frame"], f"{name} door frame"))
        if ours and wrong:
            parts.append(box((sx * 1.19, y, 1.05), (0.03, 0.95, 2.05), MS["black"], f"{name} dark doorway"))
            d = box((sx * (1.17 - 0.45), y + 0.3, 1.05), (0.9, 0.05, 2.05), dcol, f"{name} our door open")
            d.rotation_euler = (0, 0, D(sx * 70))
            parts.append(d)
        else:
            parts.append(box((sx * 1.15, y, 1.05), (0.04, 0.92, 2.02), dcol, f"{name} door"))
            parts.append(ball((sx * 1.12, y - 0.35, 1.0), 0.03, MS["brass"], f"{name} knob"))
        parts.append(box((sx * 1.14, y, 2.25), (0.02, 0.22, 0.1), MS["brass"], f"{name} number"))
    # a plant by the lift (dead on 13), a doormat at our door
    parts.append(rod((-0.85, 1.6, 0), (-0.85, 1.6, 0.45), 0.16, MS["pot"], f"{name} pot"))
    if wrong:
        for k in range(5):
            a = k * 1.3
            parts.append(rod((-0.85, 1.6, 0.45), (-0.85 + 0.25 * math.cos(a), 1.6 + 0.25 * math.sin(a), 0.95),
                             0.012, MS["deadplant"], f"{name} dead stem"))
    else:
        for k in range(7):
            a = k * 0.9
            parts.append(ball((-0.85 + 0.15 * math.cos(a), 1.6 + 0.15 * math.sin(a), 0.75 + 0.1 * (k % 3)), 0.17,
                              MS["leaf"], f"{name} leaves"))
    parts.append(box((0.85, 6.2, 0.02), (0.5, 0.8, 0.02), MS["mat13"] if wrong else MS["mat7"], f"{name} doormat"))
    lamps = []
    for k, y in enumerate((2.2, 4.6, 7.0)):
        lamps.append(box((0, y, 2.58), (0.5, 0.5, 0.04), MS["lamp13"] if wrong else MS["lamp7"], f"{name} lamp"))
    for p in parts + lamps:
        parent_keep(p, root)
    return root, lamps


def materials():
    return dict(
        steel=toon("Lift steel", (0.55, 0.58, 0.62), 0.15), steel2=toon("Lift ceiling", (0.42, 0.43, 0.46), 0.1),
        dark=toon("Display black", (0.04, 0.04, 0.05), 0.1), lift_floor=toon("Lift floor", (0.32, 0.3, 0.3), 0.1),
        rail=toon("Handrail", (0.85, 0.85, 0.88), 0.5), mirror=toon("Lift mirror", (0.62, 0.7, 0.76), 0.6),
        panel=toon("Button panel", (0.25, 0.26, 0.28), 0.2), button=toon("Button", (0.86, 0.86, 0.84), 0.4),
        door_in=toon("Cabin doors", (0.78, 0.8, 0.82), 0.3), door_out=toon("Landing doors", (0.6, 0.62, 0.66), 0.25),
        wall7=toon("Corridor warm", (0.95, 0.86, 0.68), 0.25), floor7=toon("Corridor wood", (0.55, 0.36, 0.22), 0.15),
        ceil7=toon("Corridor ceiling", (0.97, 0.95, 0.9), 0.3), runner7=toon("Runner red", (0.7, 0.14, 0.16), 0.2),
        wall13=toon("Corridor grey", (0.5, 0.53, 0.5), 0.1), floor13=toon("Corridor grey floor", (0.28, 0.27, 0.27), 0.05),
        ceil13=toon("Corridor grey ceiling", (0.42, 0.43, 0.42), 0.05),
        runner13=toon("Runner grey", (0.3, 0.22, 0.23), 0.05),
        skirting=toon("Skirting", (0.35, 0.25, 0.18), 0.1), frame=toon("Door frame", (0.92, 0.9, 0.86), 0.3),
        door7=toon("Flat door", (0.45, 0.28, 0.18), 0.2), door13=toon("Flat door grey", (0.3, 0.29, 0.28), 0.05),
        black=toon("Pitch black", (0.0, 0.0, 0.0), 0.0), brass=toon("Brass", (0.9, 0.7, 0.25), 0.6),
        pot=toon("Plant pot", (0.75, 0.4, 0.22), 0.2), leaf=toon("Plant leaves", (0.25, 0.6, 0.25), 0.3),
        deadplant=toon("Dead plant", (0.35, 0.27, 0.18), 0.05),
        mat7=toon("Doormat", (0.55, 0.4, 0.2), 0.1), mat13=toon("Doormat grey", (0.25, 0.23, 0.21), 0.05),
        lamp7=glow_mat("Lamp warm", (1.0, 0.85, 0.6), 4.0), lamp13=glow_mat("Lamp cold", (0.7, 0.85, 0.8), 1.6),
        window7=toon("Night window", (0.1, 0.15, 0.3), 0.4), window13=toon("Dead window", (0.04, 0.05, 0.05), 0.0),
    )


def phone_texture():
    """Mom's message on my phone (Persian, RTL) -> textures/phone_msg.png (made by system python: python3 part13.py --tex)"""
    p = os.path.join(HERE, "textures", "phone_msg.png")
    if os.path.exists(p) and "--tex" not in sys.argv:
        return p
    from PIL import Image, ImageDraw, ImageFont
    font = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
    W, H = 360, 760
    img = Image.new("RGB", (W, H), (245, 245, 248))
    d = ImageDraw.Draw(img)
    f1 = ImageFont.truetype(font, 34, layout_engine=ImageFont.Layout.RAQM)
    f2 = ImageFont.truetype(font, 30, layout_engine=ImageFont.Layout.RAQM)
    d.rectangle((0, 0, W, 110), fill=(30, 120, 90))
    d.text((W // 2, 62), PHONE_MSG[0], font=f1, fill=(255, 255, 255), anchor="mm", direction="rtl", language="fa")
    d.rounded_rectangle((30, 170, W - 30, 400), radius=26, fill=(255, 255, 255), outline=(200, 200, 205), width=3)
    d.multiline_text((W - 55, 285), PHONE_MSG[1], font=f2, fill=(20, 20, 20), anchor="rm", align="right",
                     direction="rtl", language="fa", spacing=14)
    d.text((W - 55, 370), "الان", font=ImageFont.truetype(font, 22, layout_engine=ImageFont.Layout.RAQM),
           fill=(140, 140, 145), anchor="rm", direction="rtl", language="fa")
    os.makedirs(os.path.join(HERE, "textures"), exist_ok=True)
    p = os.path.join(HERE, "textures", "phone_msg.png")
    img.save(p)
    return p


def blacken(person):
    ink = toon("Shadow figure", (0.03, 0.03, 0.035), 0.0)
    for o in bpy.data.objects:
        if o.name.startswith(person.name + " ") and o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(ink)


# ================================================================ camera


def cam_beats(lena_head, shadow_head, button_c, close_c):
    def look(p, t):
        d = Vector(p) - cam_pos(t)
        return yaw_to(d), max(-70, min(45, pitch_to(d)))

    ahead = lambda t: look((0.0, 6.0, 1.3), t)                                  # noqa: E731
    lena = lambda t: look(lena_head(t), t)                                     # noqa: E731
    lena_hands = lambda t: look(lena_head(t) + Vector((0.05, 0.1, -0.5)), t)   # noqa: E731
    display = lambda t: look((0, HD, 2.1), t)                                  # noqa: E731
    panel = lambda t: look(button_c, t)                                        # noqa: E731
    closeb = lambda t: look(close_c, t)                                        # noqa: E731
    ourdoor = lambda t: look((1.05, 6.2, 1.25), t)                             # noqa: E731
    shadow = lambda t: look(shadow_head(t), t)                                 # noqa: E731
    phone = lambda t: (yaw_to(Vector((0, 1, 0))) + 4, -38.0)                   # noqa: E731
    gap = lambda t: look((0.0, HD + 0.2, 1.35), t)                             # noqa: E731
    back = lambda t: look((0.0, HD, 1.7), t)                                   # noqa: E731
    lamp = lambda t: look((0.0, HD + 0.2, 2.35), t)                            # noqa: E731
    return [
        (0.0, 0.0, ahead),
        (PRESS7 - 0.7, 0.4, panel),
        (at("lena1") - 0.2, 0.5, lena),
        (at("me1") + 0.1, 0.6, display),
        (at("lena2") - 0.1, 0.5, lena),
        (TO13 - 0.8, 0.6, display),
        (OPEN13 + 0.3, 0.9, ahead),
        (at("lena3") - 0.1, 0.5, lena),
        (at("voice1") - 0.6, 0.8, ourdoor),
        (STEP0, 0.4, lena),
        (PHONE0, 0.5, phone),
        (SHADOW0 + 0.1, 0.4, shadow),
        (PULL0 + 0.1, 0.3, lena),
        (PRESS0 - 0.1, 0.3, closeb),
        (PRESS0 + 0.7, 0.3, shadow),
        (CLOSE13 - 1.0, 0.3, gap),
        (DROP0 + 0.2, 0.4, display),
        (OPEN7 + 0.2, 0.6, lena),
        (at("lena6") - 0.1, 0.5, lena_hands),
        (OUT0 + 0.3, 0.8, back),
        (LAMP13 - 0.6, 0.6, lamp),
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


# ================================================================ build


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    n_frames = int(END * FPS)
    scene.frame_start, scene.frame_end = 1, n_frames
    scene.frame_step = 2
    MS = materials()
    lift_parts, panel_light, buttons, lit7, closeb = lift(MS)
    dig_in, dig_out = digits(True), digits(False)
    leaves = doors(MS)
    c7, lamps7 = corridor("Corridor 7", MS, False)
    c13, lamps13 = corridor("Corridor 13", MS, True)
    c13.rotation_euler = (0, D(1.2), D(-0.8))            # everything a little wrong
    bunny_floor = bunny((-0.25, 1.45, 0.06), empty("Dropped bunny root"), "Dropped bunny", 1.0)
    lena = make_lena()
    lena_bunny = [o for o in bpy.data.objects if o.name.startswith("Lena") and "bunny" in o.name]
    shadow = make_extra(3, 1.38)
    blacken(shadow)
    cam = make_camera(scene)
    cam.data.lens = 14
    arms = POVArms(cam)
    phone = phone_in_hand(cam, phone_texture())
    phone.scale = (0.001, 0.001, 0.001)
    # light: the lift ceiling, a warm corridor light, a cold flickering one on 13
    bpy.ops.object.light_add(type="AREA", location=(0, 0, HH - 0.05))
    lamp = no_cam(bpy.context.object)
    lamp.data.size = 1.0
    lamp.data.energy = 140
    lamp.data.color = (1.0, 0.95, 0.85)
    bpy.ops.object.light_add(type="AREA", location=(0, 4.5, 2.5))
    warm = no_cam(bpy.context.object)
    warm.data.size = 2.0
    warm.data.energy = 220
    warm.data.color = (1.0, 0.82, 0.6)
    bpy.ops.object.light_add(type="AREA", location=(0, 4.5, 2.5))
    cold = no_cam(bpy.context.object)
    cold.data.size = 2.0
    cold.data.color = (0.65, 0.85, 0.8)

    def lena_head(t):
        return lena_pos(t) + Vector((0, 0, 1.05))

    def shadow_head(t):
        return shadow_pos(t) + Vector((0, 0, 2.2))

    btn7 = buttons[7].location.copy()
    btn_close = closeb.location.copy()
    beats = cam_beats(lena_head, shadow_head, btn7, btn_close)
    rs = random.Random(5)
    shake = [(rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1)) for _ in range(n_frames + 3)]

    for f in range(1, n_frames + 1):
        t = (f - 1) / FPS
        # ---------------- the display (inside) and the lamp over the landing doors
        s = floor_at(t)
        for k, o in dig_in.items():
            show([o], f, k == s)
        out_s = "13" if t >= LAMP13 else ("7" if t >= OPEN7 else "")
        for k, o in dig_out.items():
            show([o], f, k == out_s)
        show([lit7], f, PRESS7 <= t < OPEN7 + 0.5)
        # ---------------- doors
        u = doors_open(t)
        for leaf, sx in leaves:
            leaf.location.x = sx * (0.25 + 0.48 * u)
            leaf.keyframe_insert("location", frame=f)
        # ---------------- which corridor is outside the doors
        w = which_corridor(t)
        show([c13], f, w == "13")
        show([c7], f, w == "7")
        show(bunny_floor + [bpy.data.objects["Dropped bunny root"]], f, PULL0 + 0.2 <= t < DROP0)
        show(lena_bunny, f, t < PULL0 + 0.2)
        # ---------------- lights: flicker on the way up, on 13, and in the drop
        flick = (TO13 - 1.8 <= t < TO13 + 0.4) or (DROP0 <= t < DROP1) or (SHADOW0 <= t < CLOSE13)
        on = not (flick and rs.random() < 0.35)
        lamp.data.energy = (45 if on else 5) * (0.75 if which_corridor(t) == "13" and OPEN13 <= t < DROP0 else 1.0)
        lamp.data.keyframe_insert("energy", frame=f)
        warm.data.energy = 80 if which_corridor(t) == "7" else 0.0
        warm.data.keyframe_insert("energy", frame=f)
        cold.data.energy = (30 if rs.random() > 0.25 else 4) if which_corridor(t) == "13" else 0.0
        cold.data.keyframe_insert("energy", frame=f)
        # ---------------- camera
        yaw, pitch = cam_at(t, beats)
        pos = cam_pos(t)
        amp = 0.12
        if RIDE0 <= t < RIDE0 + 0.4 or OPEN7 - 1.3 <= t < OPEN7 - 0.9:
            amp += 1.0                                       # the lift jerks into motion / stops hard
        if DROP0 <= t < DROP1:
            amp += 1.6
        if PULL0 <= t < CLOSE13:
            amp += 0.7
        sx_, sy_, sz_ = shake[f]
        cam.location = pos
        cam.rotation_euler = (D(90 + pitch + sx_ * amp), D(sy_ * amp * 0.6), D(yaw + sz_ * amp))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        bpy.context.view_layer.update()
        # ---------------- my hands: shopping bag low left; press 7; catch Lena; the phone; hammer "close"
        L, R = (-0.3, -0.45, -0.5), (0.3, -0.45, -0.5)
        if PRESS7 - 0.5 <= t < PRESS7 + 0.4:
            k = seg(t, PRESS7 - 0.5, PRESS7) * (1 - seg(t, PRESS7 + 0.1, PRESS7 + 0.4))
            R = tuple(lerp(a, b, k) for a, b in zip(R, world_to_cam(cam, btn7 + Vector((-0.04, 0, 0)))))
        if GRAB - 0.3 <= t < PULL1:
            k = seg(t, GRAB - 0.3, GRAB)
            lh = lena.hand_world("L")
            L = tuple(lerp(a, b, k) for a, b in zip(L, world_to_cam(cam, lh)))
        if PHONE0 <= t < PHONE1:
            R = tuple(phone_palm())
        if PRESS0 - 0.3 <= t < CLOSE13:
            k = seg(t, PRESS0 - 0.3, PRESS0)
            tap = 0.04 * abs(math.sin(t * 14))
            tgt = world_to_cam(cam, btn_close + Vector((-0.05 - tap, 0, 0)))
            R = tuple(lerp(a, b, k) for a, b in zip(R, tgt))
        arms.set(f, "L", L)
        arms.set(f, "R", R)
        phone.scale = (1, 1, 1) if PHONE0 <= t < PHONE1 else (0.001, 0.001, 0.001)
        phone.keyframe_insert("scale", frame=f)
        # ---------------- Lena
        lp = lena_pos(t)
        running = STEP0 <= t < STEP1 or OUT0 <= t < OUT1
        fear = seg(t, at("lena2") - 0.3, at("lena2")) * (1 - seg(t, at("voice1"), at("voice1") + 0.3))
        joy = seg(t, at("voice1"), at("voice1") + 0.3) * (1 - seg(t, PHONE0, PHONE0 + 0.4))
        terror = seg(t, SHADOW0, SHADOW0 + 0.3) * (1 - seg(t, OPEN7 + 0.5, OPEN7 + 1.5))
        sad = seg(t, at("lena6") - 0.3, at("lena6"))
        if STEP0 <= t < PULL1:
            face = 0 if t < PULL0 else 180
        elif t >= OUT0:
            face = lerp_yaw(0, 180, seg(t, OUT1 - 0.4, OUT1 + 0.4))
        else:
            face = yaw_to(cam_pos(t) - lp) if (at("lena1") - 0.3 <= t <= at("lena1", 1) + 0.3 or
                                               at("lena2") - 0.3 <= t <= at("lena2", 1) + 0.6 or
                                               OPEN7 <= t <= at("lena6", 1)) else 10
        lena.pose(f, t, lp, facing=face, run=0.6 if running else 0.0, run_rate=1.8, lean=-6,
                  look=(0, -35 if at("lena6") - 0.3 <= t <= at("lena6", 1) + 0.5 else 6),
                  hug=max(0.5 * fear, 0.7 * terror), worry=lerp(lerp(1.2, 2.4, max(fear, terror, sad)), 0.2, joy),
                  reach=(70, -8) if (GRAB - 0.2 <= t < PULL1) else ((55, -10) if at("lena6") - 0.3 <= t <= at("lena6", 1) + 0.5 else None),
                  reach2=(55, 10) if at("lena6") - 0.3 <= t <= at("lena6", 1) + 0.5 else None)
        # ---------------- the shadow from our door
        sp = shadow_pos(t)
        vis = SHADOW0 - 0.3 <= t < CLOSE13 + 0.1
        reaching = t >= CLOSE13 - 1.6
        shadow.pose(f, t, sp if vis else Vector((0, -400, 0)), facing=yaw_to(Vector((0, 0, 0)) - sp) if vis else 180,
                    run=0.18 if (vis and not reaching) else 0.0, run_rate=0.6, lean=10, look=(0, -10), worry=0,
                    talk=False, reach=(95, 10) if reaching else None, reach2=(95, -10) if reaching else None)

    setup_render(scene, sky=(0.02, 0.025, 0.04), sky_strength=0.3)
    for tt, ev in ((0.0, 0.0), (BLACK_T - 0.6, 0.0), (BLACK_T, -10.0)):
        scene.view_settings.exposure = ev
        scene.view_settings.keyframe_insert("exposure", frame=int(tt * FPS) + 1)
    scene.frame_set(1)
    return scene


if __name__ == "__main__":
    if "--tex" in sys.argv:
        print(phone_texture())
    else:
        run_cli(build(), "floor13.blend")
