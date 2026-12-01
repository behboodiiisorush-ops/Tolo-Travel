"""Sets of «آخرین تماس»: night platform, the train (4 cars, we ride in car 3), the staff/control room at the
rear of car 4, and the dark world outside the windows.  Realistic materials from cast/props.py.

Train coordinates (train empty at the origin when it stands at the platform):
  x across (left wall -1.4, right wall +1.4), y along (front of the train = +Y), z up (car floor = 0).
  car 3 = y 0..18 (front door y=18 -> car 2, rear door y=0 -> car 4), car 4 = y -18..0, staff room y -21..-18.
  Platform on the LEFT (x < -1.5), side door of car 3 at y 4.0..5.3.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import props as P  # noqa: E402

CAR_L = 18.0
W = 1.4                     # half width inside
H = 2.25                    # ceiling
ROWS = [2.0 + 1.05 * i for i in range(15)]       # seat rows (y of the seat cushion centre), facing +Y
SIDE_DOOR = (4.0, 5.3)
MATS = {}


def m(name):
    return MATS[name]


def materials():
    MATS["body"] = P.mat("Train body", (0.62, 0.64, 0.66), rough=0.32, metal=0.7)
    P.grime(MATS["body"], scale=3.0, dark=0.75, bump=0.02)
    MATS["stripe"] = P.mat("Train stripe", (0.12, 0.2, 0.34), rough=0.35, metal=0.5)
    MATS["panel"] = P.mat("Wall panel", (0.78, 0.78, 0.74), rough=0.45)
    P.grime(MATS["panel"], scale=6.0, dark=0.88, bump=0.0)
    MATS["ceil"] = P.mat("Ceiling", (0.86, 0.86, 0.84), rough=0.5, emit=(0.8, 0.84, 0.88), strength=0.5)
    MATS["floor"] = P.mat("Floor rubber", (0.16, 0.16, 0.17), rough=0.8)
    P.grime(MATS["floor"], scale=5.0, dark=0.6, bump=0.03)
    MATS["seat"] = P.mat("Seat fabric", (0.1, 0.14, 0.3), rough=0.9)
    P.grime(MATS["seat"], scale=18.0, dark=0.7, bump=0.04)
    MATS["seatshell"] = P.mat("Seat shell", (0.3, 0.31, 0.33), rough=0.4)
    MATS["steel"] = P.mat("Steel", (0.8, 0.8, 0.82), rough=0.18, metal=1.0)
    MATS["rubber"] = P.mat("Black rubber", (0.03, 0.03, 0.03), rough=0.7)
    g = P.mat("Window glass", (0.015, 0.018, 0.022), rough=0.04, metal=0.0, alpha=0.65)
    g.surface_render_method = "BLENDED"
    MATS["glass"] = g
    MATS["lamp"] = P.emit("Ceiling lamp", (0.92, 0.97, 1.0), 9.0)
    MATS["lamp_off"] = P.mat("Lamp off", (0.6, 0.62, 0.64), rough=0.3)
    MATS["concrete"] = P.mat("Platform concrete", (0.42, 0.41, 0.39), rough=0.85)
    P.grime(MATS["concrete"], scale=2.0, dark=0.55, bump=0.05)
    MATS["edge"] = P.mat("Platform edge", (0.75, 0.62, 0.12), rough=0.6)
    MATS["tile"] = P.tiles("Platform wall", (0.62, 0.64, 0.62), (0.56, 0.58, 0.56), (0.3, 0.3, 0.3), size=0.3,
                           wall=True)
    MATS["rail"] = P.mat("Rail", (0.35, 0.32, 0.3), rough=0.35, metal=1.0)
    MATS["ballast"] = P.mat("Ballast", (0.17, 0.16, 0.15), rough=1.0)
    P.grime(MATS["ballast"], scale=30.0, dark=0.5, bump=0.2)
    MATS["dark"] = P.mat("Dark metal", (0.08, 0.08, 0.09), rough=0.5, metal=0.6)
    MATS["desk"] = P.mat("Desk", (0.2, 0.2, 0.22), rough=0.5)
    MATS["led"] = P.emit("Red LED digits", (1.0, 0.12, 0.05), 25.0)
    MATS["fluo"] = P.emit("Fluorescent", (0.85, 0.95, 1.0), 14.0)
    MATS["head"] = P.emit("Head lamp", (1.0, 0.97, 0.9), 60.0)
    MATS["tail"] = P.emit("Tail lamp", (1.0, 0.05, 0.03), 20.0)
    MATS["signred"] = P.emit("Staff sign", (0.85, 0.12, 0.1), 2.0)
    return MATS


def join(objs, name):
    objs = [o for o in objs if o is not None]
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    for o in objs:
        for md in list(o.modifiers):
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    return o


# ------------------------------------------------------------------------------------------- one car
def car_shell(y0, name, side_door=True):
    """Walls, floor, ceiling, windows, end walls with door openings.  Returns (shell, glass, lamps, doors)."""
    parts, glass, lamps = [], [], []
    yc = y0 + CAR_L / 2
    parts.append(P.box((0, yc, -0.06), (2 * W + 0.2, CAR_L, 0.12), m("floor"), "floor"))
    parts.append(P.box((0, yc, -0.55), (2 * W + 0.3, CAR_L - 0.2, 0.9), m("body"), "underframe"))
    parts.append(P.box((0, yc, H + 0.05), (2 * W, CAR_L, 0.1), m("ceil"), "ceiling"))
    parts.append(P.box((0, yc, H + 0.32), (2 * W + 0.2, CAR_L, 0.12), m("body"), "roof"))
    for sx in (-1, 1):
        # coving between wall and ceiling
        c = P.box((sx * (W - 0.12), yc, H - 0.06), (0.32, CAR_L, 0.12), m("ceil"), "cove",
                  rot=(0, sx * math.radians(30), 0))
        parts.append(c)
        # wall below / above the window band, outer skin, stripe
        parts.append(P.box((sx * (W + 0.03), yc, 0.45), (0.06, CAR_L, 0.9), m("panel"), "wall low"))
        parts.append(P.box((sx * (W + 0.03), yc, 1.98), (0.06, CAR_L, 0.46), m("panel"), "wall high"))
        parts.append(P.box((sx * (W + 0.1), yc, 0.45), (0.04, CAR_L, 0.9), m("body"), "skin low"))
        parts.append(P.box((sx * (W + 0.1), yc, 2.0), (0.04, CAR_L, 0.5), m("body"), "skin high"))
        parts.append(P.box((sx * (W + 0.125), yc, 0.72), (0.012, CAR_L, 0.12), m("stripe"), "stripe"))
        # window pillars every 1.05 m, glass between
        ys = [y0 + 0.6 + 1.05 * i for i in range(17)]
        for yy in ys:
            if side_door and sx < 0 and SIDE_DOOR[0] - 0.2 < yy - y0 < SIDE_DOOR[1] + 0.2:
                continue
            parts.append(P.box((sx * (W + 0.06), yy, 1.32), (0.12, 0.16, 0.86), m("panel"), "pillar"))
        for a, b in zip(ys[:-1], ys[1:]):
            mid = (a + b) / 2
            if side_door and sx < 0 and SIDE_DOOR[0] - 0.3 < mid - y0 < SIDE_DOOR[1] + 0.3:
                continue
            g = P.plane((sx * (W + 0.07), mid, 1.32), (b - a - 0.14, 0.82), m("glass"), (math.pi / 2, 0, math.pi / 2),
                        "window")
            glass.append(g)
        # ceiling light strips + grab rails
        lamps.append(P.box((sx * 0.62, yc, H - 0.005), (0.16, CAR_L - 0.6, 0.02), m("lamp"), "lamp strip"))
        parts.append(P.cyl((sx * 0.48, y0 + 0.4, 1.95), (sx * 0.48, y0 + CAR_L - 0.4, 1.95), 0.016, m("steel"), "grab rail"))
        parts.append(P.box((sx * (W - 0.15), yc, 1.85), (0.3, CAR_L - 0.4, 0.03), m("steel"), "luggage rack"))
    if side_door:
        a, b = SIDE_DOOR
        parts.append(P.box((-(W + 0.03), y0 + (a + b) / 2, 2.12), (0.08, b - a + 0.4, 0.26), m("panel"), "door head"))
    # end walls with a central door opening (0.9 wide, 2.0 high)
    for ye, s in ((y0, 1), (y0 + CAR_L, -1)):
        for sx in (-1, 1):
            parts.append(P.box((sx * (W + 0.45) / 2 + sx * 0.0, ye, H / 2), ((W - 0.45), 0.08, H), m("panel"), "end wall"))
        parts.append(P.box((0, ye, 2.13), (0.9, 0.08, 0.24), m("panel"), "door lintel"))
    shell = join(parts, name + " shell")
    return shell, glass, lamps


def seats(y0, name, skip=()):
    parts = []
    for i, ry in enumerate(ROWS):
        y = y0 + ry
        for sx in (-1, 1):
            for k, x in enumerate((sx * 0.62, sx * 1.07)):
                if (i, sx, k) in skip:
                    continue
                parts.append(P.box((x, y, 0.46), (0.44, 0.46, 0.1), m("seat"), "cushion", bevel=0.03))
                parts.append(P.box((x, y - 0.25, 0.85), (0.44, 0.1, 0.62), m("seat"), "back",
                                   rot=(math.radians(-10), 0, 0), bevel=0.03))
                parts.append(P.box((x, y - 0.31, 0.83), (0.45, 0.04, 0.64), m("seatshell"), "shell",
                                   rot=(math.radians(-10), 0, 0)))
            # frame + aisle grab handle
            parts.append(P.box((sx * 0.85, y - 0.05, 0.2), (0.85, 0.06, 0.38), m("seatshell"), "seat frame"))
            parts.append(P.cyl((sx * 0.4, y - 0.33, 1.1), (sx * 0.4, y - 0.33, 1.22), 0.018, m("steel"), "handle"))
        if i % 3 == 1:
            for sx in (-1, 1):
                if name == "Car3" and i == 4 and sx == -1:
                    # it stands exactly where I stand face to face with him: a separate object, hidden from the drop on
                    P.cyl((sx * 0.38, y + 0.45, 0), (sx * 0.38, y + 0.45, H), 0.02, m("steel"), "Car3 face pole")
                    continue
                parts.append(P.cyl((sx * 0.38, y + 0.45, 0), (sx * 0.38, y + 0.45, H), 0.02, m("steel"), "pole"))
    return join(parts, name + " seats")


def end_door(y, name, window=True):
    """A sliding door leaf in an end wall (child: its window).  Slide it along x to open."""
    leaf = P.box((0, y, 1.0), (0.9, 0.05, 2.0), m("panel"), name)
    if window:
        g = P.plane((0, y - 0.03, 1.45), (0.5, 0.7), m("glass"), (math.pi / 2, 0, 0), name + " window")
        g2 = P.plane((0, y + 0.03, 1.45), (0.5, 0.7), m("glass"), (math.pi / 2, 0, 0), name + " window b")
        for gg in (g, g2):
            P.parent_keep(gg, leaf)
    h = P.box((0.36, y - 0.04, 1.0), (0.03, 0.03, 0.3), m("steel"), name + " handle")
    P.parent_keep(h, leaf)
    return leaf


# ------------------------------------------------------------------------------------------- train
def build_train():
    root = P.empty("TRAIN")
    out = {"root": root, "glass": [], "lamps": [], "lights": []}
    for idx, y0 in ((1, 36.0), (2, 18.0), (3, 0.0), (4, -18.0)):
        shell, glass, lamps = car_shell(y0, f"Car{idx}")
        skip = set()
        if idx == 3:
            # in car 3 the people sit on real cushions — keep all seats (they are geometry anyway)
            pass
        st = seats(y0, f"Car{idx}")
        for o in [shell, st] + glass + lamps:
            P.parent_keep(o, root)
        out["glass"] += glass
        out["lamps"] += lamps
        out[f"car{idx}"] = shell
        # lights: car 3 well lit (the stage), others a few
        n = 6 if idx in (3, 4) else 2
        for k in range(n):
            yy = y0 + CAR_L * (k + 0.5) / n
            l = P.area_light((0, yy, H - 0.08), (0, yy, 0), 70 if idx in (3, 4) else 40, size=1.0, size_y=CAR_L / n * 0.8,
                             color=(0.9, 0.96, 1.0), name=f"Car{idx} light")
            l.data.shape = "RECTANGLE"
            l.data.size, l.data.size_y = 1.1, CAR_L / n * 0.8
            P.parent_keep(l, root)
            out["lights"].append(l)
    # side door leaves of car 3 (slide along y)
    a, b = SIDE_DOOR
    dl = []
    for k, yy in enumerate(((a + (a + b) / 2) / 2, ((a + b) / 2 + b) / 2)):
        leaf = P.box((-(W + 0.06), yy, 1.02), (0.05, (b - a) / 2, 2.04), m("body"), f"Side door {k}")
        g = P.plane((-(W + 0.09), yy, 1.4), (0.42, 0.7), m("glass"), (math.pi / 2, 0, math.pi / 2), "door glass")
        P.parent_keep(g, leaf)
        P.parent_keep(leaf, root)
        dl.append(leaf)
    out["side_doors"] = dl
    # end doors between cars (car3 front = y 18, car3 rear = y 0 / car4 front, car4 rear = staff room door)
    out["door_front"] = end_door(18.0 - 0.06, "Door car3 front")
    out["door_rear"] = end_door(0.06, "Door car3 rear")
    out["door_car4"] = end_door(-0.06, "Door car4 front")
    for k in ("door_front", "door_rear", "door_car4"):
        P.parent_keep(out[k], out["root"])
    # gangway bellows between cars
    for yy in (0.0, 18.0, 36.0):
        g = P.box((0, yy, 1.1), (1.2, 0.4, 2.3), m("rubber"), "gangway")
        P.parent_keep(g, root)
    # nose of car 1 (front cab) with head lamps, rear of car 4 with tail lamps
    nose = P.box((0, 54.6, 1.0), (2 * W + 0.2, 1.3, 2.9), m("body"), "Cab nose", bevel=0.25)
    wind = P.plane((0, 55.27, 1.75), (2.2, 0.8), m("glass"), (math.radians(80), 0, 0), "Cab window")
    for o in (nose, wind):
        P.parent_keep(o, root)
    for sx in (-1, 1):
        hl = P.sphere((sx * 1.0, 55.25, 0.55), 0.12, m("head"), "Head lamp")
        P.parent_keep(hl, root)
        sp = bpy.data.lights.new("Head beam", "SPOT")
        sp.energy, sp.spot_size, sp.color = 6000, math.radians(45), (1, 0.96, 0.88)
        so = bpy.data.objects.new("Head beam", sp)
        bpy.context.scene.collection.objects.link(so)
        so.location = (sx * 1.0, 55.4, 0.6)
        so.rotation_euler = (math.radians(-88), 0, 0)
        P.parent_keep(so, root)
        tl = P.sphere((sx * 1.0, -21.6, 0.6), 0.08, m("tail"), "Tail lamp")
        P.parent_keep(tl, root)
    out["staff"] = build_staff_room(root)
    return out


# ------------------------------------------------------------------------------------------- staff room
def build_staff_room(root):
    """Rear of car 4: wall at y=-18.2 with the «staff only» door, room y -21.5..-18.2 with six monitors."""
    parts = []
    y1, y2 = -21.5, -18.2
    yc = (y1 + y2) / 2
    parts.append(P.box((0, yc, -0.06), (2 * W + 0.2, y2 - y1, 0.12), m("floor"), "staff floor"))
    parts.append(P.box((0, yc, H + 0.05), (2 * W, y2 - y1, 0.1), m("ceil"), "staff ceiling"))
    parts.append(P.box((0, yc, -0.55), (2 * W + 0.3, y2 - y1, 0.9), m("body"), "staff underframe"))
    parts.append(P.box((0, yc, H + 0.32), (2 * W + 0.2, y2 - y1, 0.12), m("body"), "staff roof"))
    for sx in (-1, 1):
        parts.append(P.box((sx * (W + 0.05), yc, H / 2), (0.1, y2 - y1, H + 0.1), m("panel"), "staff wall"))
        parts.append(P.box((sx * (W + 0.45) / 2, y2, H / 2), ((W - 0.45), 0.1, H), m("panel"), "staff partition"))
    parts.append(P.box((0, y2, 2.13), (0.9, 0.1, 0.24), m("panel"), "staff lintel"))
    parts.append(P.box((0, y1, H / 2), (2 * W + 0.2, 0.1, H + 0.1), m("panel"), "staff back wall"))
    # desk and console
    parts.append(P.box((0, y1 + 0.45, 0.78), (2.4, 0.7, 0.05), m("desk"), "desk top"))
    parts.append(P.box((0, y1 + 0.2, 0.39), (2.4, 0.2, 0.78), m("dark"), "desk body"))
    for k in range(10):
        parts.append(P.box((-0.9 + 0.2 * k, y1 + 0.55, 0.82), (0.06, 0.04, 0.03), m("rubber"), "switch"))
    parts.append(P.box((0, y1 + 1.4, 0.48), (0.5, 0.5, 0.08), m("seat"), "chair seat"))
    parts.append(P.box((0, y1 + 1.65, 0.8), (0.5, 0.08, 0.6), m("seat"), "chair back"))
    parts.append(P.cyl((0, y1 + 1.4, 0.05), (0, y1 + 1.4, 0.45), 0.03, m("steel"), "chair post"))
    room = join(parts, "Staff room")
    P.parent_keep(room, root)
    # monitor frames 3 x 2 on the back wall; screens are separate planes (their images are set by the film)
    screens = []
    for r in range(2):
        for c in range(3):
            x = -0.78 + 0.78 * c
            z = 1.18 + 0.52 * r
            fr = P.box((x, y1 + 0.16, z), (0.72, 0.18, 0.48), m("dark"), f"Monitor {r * 3 + c + 1}", bevel=0.01)
            P.parent_keep(fr, root)
            sm = P.mat(f"Screen {r * 3 + c + 1}", (0.02, 0.02, 0.02), rough=0.15)
            # facing +Y (towards the room).  P.plane bakes location + rotation into the mesh, so the rotation goes in
            # here — setting rotation_euler afterwards swung the screen around the world origin (21 m under the floor)
            scr = P.plane((x, y1 + 0.255, z), (0.64, 0.4), sm, (math.pi / 2, 0, math.pi), f"Screen {r * 3 + c + 1}")
            P.parent_keep(scr, root)
            screens.append(scr)
    door = P.box((0, y2 + 0.06, 1.0), (0.9, 0.05, 2.0), m("dark"), "Staff door")
    sign = P.plane((0, y2 + 0.09, 1.62), (0.4, 0.12), m("signred"), (math.pi / 2, 0, math.pi), "Staff sign")
    P.parent_keep(sign, door)
    P.parent_keep(door, root)
    # lights: dim cold ceiling light, red emergency light (keyed by the film)
    l = P.area_light((0, yc, H - 0.1), (0, yc, 0), 18, size=0.8, color=(0.8, 0.9, 1.0), name="Staff light")
    red = bpy.data.lights.new("Emergency red", "POINT")
    red.energy, red.color, red.shadow_soft_size = 0.0, (1.0, 0.05, 0.03), 0.1
    ro = bpy.data.objects.new("Emergency red", red)
    bpy.context.scene.collection.objects.link(ro)
    ro.location = (0.9, y1 + 0.6, H - 0.15)
    rb = P.sphere((0.9, y1 + 0.6, H - 0.05), 0.07, P.emit("Red beacon", (1, 0.05, 0.02), 0.0), "Red beacon")
    for o in (l, ro, rb):
        P.parent_keep(o, root)
    return {"room": room, "screens": screens, "door": door, "red": ro, "beacon": rb, "light": l}


# ------------------------------------------------------------------------------------------- platform
def build_platform():
    """Static platform on the left of the stopped train (car 3 side door at y 4..5.3)."""
    root = P.empty("PLATFORM")
    parts = []
    parts.append(P.box((-5.5, 10, -0.6), (7.6, 110, 1.2), m("concrete"), "platform slab"))
    parts.append(P.box((-1.85, 10, 0.003), (0.35, 110, 0.006), m("edge"), "yellow edge"))
    parts.append(P.box((-9.4, 10, 2.5), (0.2, 110, 5.0), m("tile"), "platform wall"))
    parts.append(P.box((-5.5, 10, 4.3), (8.0, 110, 0.2), m("concrete"), "platform roof"))
    for yy in range(-40, 61, 8):
        parts.append(P.box((-6.0, yy, 2.15), (0.4, 0.4, 4.3), m("concrete"), "column"))
    # track bed under/right of the train
    parts.append(P.box((1.5, 10, -1.35), (6.0, 110, 0.3), m("ballast"), "ballast"))
    for sx in (-0.72, 0.72):
        parts.append(P.box((sx, 10, -1.12), (0.07, 110, 0.14), m("rail"), "rail"))
    # far wall across the tracks
    parts.append(P.box((5.0, 10, 1.5), (0.3, 110, 6.0), m("tile"), "far wall"))
    slab = join(parts, "Platform")
    P.parent_keep(slab, root)
    lamps = []
    for k, yy in enumerate(range(-36, 57, 6)):
        f = P.box((-4.0, yy, 4.12), (0.18, 1.3, 0.06), m("fluo"), "fluorescent")
        P.parent_keep(f, root)
        lamps.append(f)
        if abs(yy - 4) < 22:
            l = P.area_light((-4.0, yy, 4.0), (-4.0, yy, 0), 120, size=0.25, size_y=1.3, color=(0.85, 0.95, 1.0),
                             name="Platform light")
            P.parent_keep(l, root)
    # the one flickering tube near me, its own material
    flick_m = P.emit("Fluorescent flicker", (0.85, 0.95, 1.0), 14.0)
    lamps[7].data.materials[0] = flick_m
    # digital clock hanging from the roof: frame + LED digits (a text object, set by the film)
    clk = P.box((-3.2, 2.0, 3.2), (0.12, 1.1, 0.4), m("dark"), "Clock")
    P.parent_keep(clk, root)
    P.cyl((-3.2, 2.0, 3.4), (-3.2, 2.0, 4.2), 0.015, m("steel"), "clock rod").parent = root
    clock_txt = {}
    for side, rot in ((1, math.pi / 2), (-1, -math.pi / 2)):
        for val in ("02:12", "02:13"):
            bpy.ops.object.text_add(location=(-3.2 + side * 0.065, 2.0, 3.12))
            t = bpy.context.object
            t.data.body = val
            t.data.size = 0.24
            t.data.align_x = "CENTER"
            t.rotation_euler = (math.pi / 2, 0, rot)
            t.data.materials.append(m("led"))
            t.name = f"Clock {val} {side}"
            P.parent_keep(t, root)
            clock_txt.setdefault(val, []).append(t)
    return {"root": root, "flicker": flick_m, "clock": clock_txt}


# ------------------------------------------------------------------------------------------- outside
def build_outside(length=400.0):
    """Things that rush past the windows during the ride: poles, a cable, rare lamps, a ditch.  Move
    OUTSIDE.location.y = -(distance travelled) % spacing-safe value."""
    root = P.empty("OUTSIDE")
    parts = []
    for k in range(int(length / 24)):
        yy = -length / 2 + 24 * k
        for sx in (-1, 1):
            parts.append(P.box((sx * 3.6, yy, 1.8), (0.25, 0.25, 6.2), m("concrete"), "catenary pole"))
            parts.append(P.box((sx * 2.4, yy, 4.6), (2.6, 0.12, 0.12), m("dark"), "pole arm"))
    parts.append(P.box((0, 0, 4.4), (0.02, length, 0.02), m("dark"), "cable"))
    parts.append(P.box((-6, 0, -1.6), (6, length, 0.2), m("ballast"), "ground l"))
    parts.append(P.box((6, 0, -1.6), (6, length, 0.2), m("ballast"), "ground r"))
    o = join(parts, "Outside")
    P.parent_keep(o, root)
    lamps = []
    for k in range(int(length / 60)):
        yy = -length / 2 + 60 * k + 17
        lamp = P.sphere((-5.0, yy, 3.5), 0.15, P.emit("Track lamp", (1.0, 0.7, 0.35), 30.0), "track lamp")
        P.parent_keep(lamp, root)
        l = bpy.data.lights.new("Track light", "POINT")
        l.energy, l.color = 400, (1.0, 0.7, 0.4)
        lo = bpy.data.objects.new("Track light", l)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = (-4.8, yy, 3.3)
        P.parent_keep(lo, root)
        lamps.append(lo)
    return root


def build_all():
    materials()
    tr = build_train()
    pf = build_platform()
    out = build_outside()
    return tr, pf, out


if __name__ == "__main__":
    # quick look: ../cast/bpy.sh sets.py
    bpy.ops.wm.read_factory_settings(use_empty=True)
    tr, pf, out = build_all()
    sc = bpy.context.scene
    w = bpy.data.worlds.new("Night")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.005, 0.008, 1)
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "AgX"
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    cd = bpy.data.cameras.new("C")
    cd.lens = 20
    cam = bpy.data.objects.new("C", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for name, loc, rot in (("inside", (-0.4, 5.0, 1.65), (88, 0, 0)), ("seat", (-1.05, 6.0, 1.22), (86, 0, -10)),
                           ("platform", (-4.5, -2.0, 1.68), (88, 0, -30)), ("staff", (0, -18.7, 1.65), (86, 0, 180))):
        cam.location = loc
        cam.rotation_euler = tuple(math.radians(v) for v in rot)
        sc.render.filepath = os.path.join(HERE, "test", f"set_{name}.png")
        bpy.ops.render.render(write_still=True)
