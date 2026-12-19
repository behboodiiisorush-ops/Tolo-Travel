"""PROP-GONDOLA-07 — an 8-seat Swiss gondola cabin (red lower body, wide glazing, dark roof, sliding double door).
Local frame: origin at the floor centre, travel direction +Y, door on the +X side, hanger arm up to the rope clamp at
z = alps.HANG.  build(M, interior=True) -> dict(root, doors=(leafA, leafB), led, led_mat, red, red_mat, disp=(ok, err, run),
intercom, hanger).  Characters are parented to `root` and placed in local coordinates."""
import math, os
import bpy
from mathutils import Vector, Matrix
import props as P
from meshkit import MB

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
XI, YI, HI = 1.0, 1.0, 2.05      # interior half width (x), half depth (y), height
T = 0.05                          # wall thickness
BELT = 0.95                       # top of the red lower panels / bottom of the glazing
GTOP = 1.9                        # top of the glazing
DOOR_Y = 0.38                     # the door opening spans y -0.45 .. 0.45 on the +X wall
BENCH_Y = 0.55                    # bench front edge |y|
SEAT_Z = 0.45
HANG = 3.5


def V(x, y, z=0.0):
    return Vector((x, y, z))


def mats():
    M = {}
    M["red"] = P.mat("GON red", (0.62, 0.04, 0.05), 0.35, 0.2)
    M["red_in"] = P.mat("GON red inside", (0.45, 0.05, 0.06), 0.6)
    M["black"] = P.mat("GON black", (0.03, 0.03, 0.035), 0.45, 0.3)
    M["roof"] = P.mat("GON roof", (0.12, 0.12, 0.13), 0.4, 0.6)
    M["floor"] = P.mat("GON floor", (0.09, 0.09, 0.1), 0.85)
    M["seat"] = P.mat("GON seat", (0.1, 0.12, 0.17), 0.7)
    M["steel"] = P.mat("GON steel", (0.55, 0.56, 0.58), 0.3, 0.9)
    M["alu"] = P.mat("GON alu", (0.7, 0.71, 0.72), 0.35, 0.8)
    M["glass"] = P.glass("GON glass", (0.82, 0.88, 0.92), 0.015)
    M["white"] = P.mat("GON white", (0.9, 0.9, 0.88), 0.4)
    M["led"] = P.emit("GON led", (0.95, 0.97, 1.0), 12.0)
    M["redlamp"] = P.emit("GON red lamp", (1.0, 0.06, 0.04), 0.0)
    M["disp_ok"] = P.image("GON display ok", os.path.join(TEX, "disp_ok.png"), 2.5, 0.3)
    M["disp_err"] = P.image("GON display err", os.path.join(TEX, "disp_err.png"), 2.5, 0.3)
    M["disp_run"] = P.image("GON display run", os.path.join(TEX, "disp_run.png"), 2.5, 0.3)
    M["intercom"] = P.image("GON intercom", os.path.join(TEX, "intercom.png"), 0.0, 0.5)
    M["warn"] = P.image("GON warn", os.path.join(TEX, "warn_ausgang.png"), 0.0, 0.5)
    return M


def _wall_x(mb, x, sgn, door):
    """a side wall (x = +-) running along y; door=True leaves the door opening"""
    xo = x + sgn * T / 2
    spans = [(-YI - T, -DOOR_Y), (DOOR_Y, YI + T)] if door else [(-YI - T, YI + T)]
    for y0, y1 in spans:
        mb.box(V(xo, (y0 + y1) / 2, BELT / 2), (T, y1 - y0, BELT), 0)                 # red panel
        mb.box(V(xo, (y0 + y1) / 2, BELT + 0.03), (T + 0.02, y1 - y0, 0.06), 2)        # black belt line
    if door:                                                                           # door posts and lintel
        for y in (-DOOR_Y, DOOR_Y):
            mb.box(V(xo, y, GTOP / 2), (T + 0.03, 0.05, GTOP), 2)
    mb.box(V(xo, 0, GTOP + 0.04), (T + 0.03, 2 * YI + 2 * T, 0.08), 2)               # the top frame
    # mullions between the glass panes
    for y in ((-YI - T + 0.02, YI + T - 0.02) if door else (-YI - T + 0.02, 0.0, YI + T - 0.02)):
        mb.box(V(xo, y, (BELT + GTOP) / 2), (T + 0.03, 0.05, GTOP - BELT), 2)


def _wall_y(mb, y, sgn):
    yo = y + sgn * T / 2
    mb.box(V(0, yo, BELT / 2), (2 * XI + 2 * T, T, BELT), 0)
    mb.box(V(0, yo, BELT + 0.03), (2 * XI + 2 * T, T + 0.02, 0.06), 2)
    for x in (-XI - T + 0.02, 0.0, XI + T - 0.02):
        mb.box(V(x, yo, (BELT + GTOP) / 2), (0.05, T + 0.03, GTOP - BELT), 2)
    mb.box(V(0, yo, GTOP + 0.04), (2 * XI + 2 * T, T + 0.03, 0.08), 2)


def body(M, number=True):
    mb = MB()
    # floor and the underbody (rounded skirt)
    mb.box(V(0, 0, -0.04), (2 * XI + 2 * T, 2 * YI + 2 * T, 0.08), 3)
    mb.box(V(0, 0, -0.14), (2 * XI - 0.1, 2 * YI - 0.1, 0.14), 0, taper=1.0)
    _wall_x(mb, XI, 1, True)
    _wall_x(mb, -XI, -1, False)
    _wall_y(mb, YI, 1)
    _wall_y(mb, -YI, -1)
    # the roof: a rounded cap (profile across x, extruded along y)
    prof = []
    for k in range(13):
        a = math.pi * k / 12
        prof.append((math.cos(a) * (XI + T + 0.04), HI + 0.04 + math.sin(a) * 0.3))
    mb.prism(prof, 2 * YI + 2 * T + 0.08, 1, axis="y", smooth=True)
    # the fascia band between the glazing frame and the roof (inside it hides the display / lamp housing)
    zf0, zf1 = GTOP + 0.08, HI + 0.05
    for sx in (-1, 1):
        mb.box(V(sx * (XI + T / 2), 0, (zf0 + zf1) / 2), (T, 2 * YI + 2 * T, zf1 - zf0), 2)
    for sy in (-1, 1):
        mb.box(V(0, sy * (YI + T / 2), (zf0 + zf1) / 2), (2 * XI + 2 * T, T, zf1 - zf0), 2)
    # inner ceiling panel
    mb.box(V(0, 0, HI), (2 * XI, 2 * YI, 0.03), 4)
    # benches A (y -) and B (y +): seat, backrest against the end wall
    for sy in (-1, 1):
        yc = sy * (BENCH_Y + (YI - BENCH_Y) / 2)
        mb.box(V(0, yc, SEAT_Z - 0.04), (2 * XI - 0.04, YI - BENCH_Y + 0.02, 0.08), 5)
        mb.box(V(0, sy * (YI - 0.05), 0.75), (2 * XI - 0.04, 0.07, 0.6), 5)
        mb.box(V(0, yc, SEAT_Z / 2 - 0.04), (2 * XI - 0.1, YI - BENCH_Y - 0.02, SEAT_Z - 0.08), 3)
    # grab rail along the ceiling
    for x in (-0.55, 0.55):
        mb.tube(V(x, -YI + 0.05, HI - 0.12), V(x, YI - 0.05, HI - 0.12), 0.015, 6, 8)
    # hanger: a curved arm from the roof on the -X side up to the clamp over the centre
    arm = [V(-XI - 0.12, 0, GTOP + 0.15), V(-XI - 0.25, 0, GTOP + 0.8), V(-XI - 0.18, 0, GTOP + 1.4),
           V(-0.45, 0, HANG - 0.35), V(0, 0, HANG - 0.2)]
    mb.poly_tube(arm, 0.06, 6, 10)
    mb.box(V(-0.2, 0, GTOP + 0.42), (0.5, 0.5, 0.14), 6)                       # roof mount
    # the clamp / grip with its running wheels
    mb.box(V(0, 0, HANG - 0.08), (0.22, 0.75, 0.22), 6)
    for y in (-0.3, 0.3):
        mb.tube(V(-0.16, y, HANG + 0.06), V(0.16, y, HANG + 0.06), 0.09, 6, 12)
    ob = mb.build("Gondola body", [M["red"], M["roof"], M["black"], M["floor"], M["white"], M["seat"], M["steel"]])
    # the glazing (one object)
    g = MB()
    zc, hz = (BELT + GTOP) / 2 + 0.03, GTOP - BELT - 0.06
    for sx in (-1, 1):
        if sx < 0:
            g.box(V(sx * (XI + T / 2), 0, zc), (0.012, 2 * YI + 2 * T, hz), 0)
        else:
            for y0, y1 in ((-YI - T, -DOOR_Y), (DOOR_Y, YI + T)):
                g.box(V(XI + T / 2, (y0 + y1) / 2, zc), (0.012, y1 - y0, hz), 0)
    for sy in (-1, 1):
        g.box(V(0, sy * (YI + T / 2), zc), (2 * XI + 2 * T, 0.012, hz), 0)
    gob = g.build("Gondola glass", [M["glass"]])
    gob.parent = ob
    if number:
        for sy in (-1, 1):
            n = P.plane(V(0, sy * (YI + T + 0.003), 0.55), (0.42, 0.3), _num_mat(),
                        rot=(math.pi / 2, 0, 0 if sy < 0 else math.pi), name="Gondola number")
            n.parent = ob
    return ob


_NUM = {}


def _num_mat():
    if "m" not in _NUM:
        path = os.path.join(TEX, "num07.png")
        if not os.path.exists(path):
            from PIL import Image, ImageDraw, ImageFont
            im = Image.new("RGBA", (280, 200), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 170)
            d.text((140, 100), "07", font=f, fill=(250, 250, 250, 255), anchor="mm")
            im.save(path)
        m = bpy.data.materials.new("GON number")
        nt = m.node_tree
        p = nt.nodes["Principled BSDF"]
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(path)
        nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
        nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
        _NUM["m"] = m
    return _NUM["m"]


def door_leaf(M, name):
    """one sliding leaf (0.45 wide): red lower panel, glass upper, black frame; origin at its inner edge centre"""
    mb = MB()
    w = DOOR_Y
    mb.box(V(0, w / 2, BELT / 2), (0.04, w, BELT), 0)
    mb.box(V(0, w / 2, BELT + 0.03), (0.05, w, 0.06), 1)
    mb.box(V(0, w / 2, GTOP - 0.03), (0.05, w, 0.06), 1)
    for y in (0.02, w - 0.02):
        mb.box(V(0, y, (BELT + GTOP) / 2), (0.05, 0.04, GTOP - BELT), 1)
    mb.box(V(-0.035, w * 0.25, 1.05), (0.03, 0.18, 0.03), 2)              # the inside handle
    ob = mb.build(name, [M["red"], M["black"], M["alu"]])
    g = MB()
    g.box(V(0, w / 2, (BELT + GTOP) / 2), (0.012, w - 0.06, GTOP - BELT - 0.08), 0)
    go = g.build(name + " glass", [M["glass"]])
    go.parent = ob
    return ob


def build(M=None, interior=True, name="Cabin"):
    M = M or mats()
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.empty_display_size = 0.5
    b = body(M)
    b.parent = root
    out = dict(root=root, body=b, M=M)
    # the doors: leaf A covers y -0.45..0 (slides to -y), leaf B covers 0..0.45 (slides to +y); outer face x = XI+T+0.03
    xa = XI + T + 0.035
    la = door_leaf(M, name + " door A")
    la.parent = root
    la.scale = (1, -1, 1)                        # mirrored: its +y runs to -y
    la.location = (xa, 0.0, 0)
    lb = door_leaf(M, name + " door B")
    lb.parent = root
    lb.location = (xa, 0.0, 0)
    out["doors"] = (la, lb)
    if not interior:
        return out
    # LED strip + its light
    led = P.box(V(0, 0, HI - 0.03), (0.12, 1.3, 0.02), M["led"], name + " LED strip")
    led.parent = root
    lt = P.area_light(V(0, 0, HI - 0.06), V(0, 0, 0), 70.0, size=0.3, size_y=1.4, color=(0.95, 0.97, 1.0),
                      name=name + " LED light")
    lt.parent = root
    out["led"], out["led_mat"] = lt, M["led"]
    # red emergency lamp over the door + its light
    rl = P.box(V(XI - 0.04, 0.42, GTOP + 0.09), (0.05, 0.16, 0.05), M["redlamp"], name + " red lamp")
    rl.parent = root
    bpy.ops.object.light_add(type="POINT", location=(XI - 0.2, 0, GTOP))
    red = bpy.context.object
    red.name = name + " red light"
    red.data.color = (1.0, 0.08, 0.05)
    red.data.energy = 0.0
    red.data.shadow_soft_size = 0.05
    red.parent = root
    out["red"], out["red_mat"] = red, M["redlamp"]
    # the display above the door (inside, on the +X roof frame), three states
    disp = []
    for k in ("disp_ok", "disp_err", "disp_run"):
        d = P.plane(V(XI - 0.012, 0, GTOP + 0.075), (0.46, 0.12), M[k], rot=(math.pi / 2, 0, -math.pi / 2),
                    name=name + " " + k)
        d.parent = root
        disp.append(d)
    out["disp"] = disp
    box_ = P.box(V(XI + 0.005, 0, GTOP + 0.075), (0.02, 0.52, 0.15), M["black"], name + " display case")
    box_.parent = root
    # the NOTRUF intercom on the +X wall by bench A, the exit warning on the door post
    ic = P.box(V(-XI + 0.02, 0.75, 1.3), (0.03, 0.16, 0.22), M["alu"], name + " intercom box")
    ic.parent = root
    icf = P.plane(V(-XI + 0.04, 0.75, 1.3), (0.14, 0.2), M["intercom"], rot=(math.pi / 2, 0, math.pi / 2),
                  name=name + " intercom")
    icf.parent = root
    out["intercom"] = icf
    w = P.plane(V(XI - 0.005, DOOR_Y + 0.13, 1.6), (0.2, 0.09), M["warn"], rot=(math.pi / 2, 0, -math.pi / 2),
                name=name + " warn")
    w.parent = root
    return out


def show_display(C, which, f):
    """key the display state at frame f: 0 ok, 1 error, 2 running"""
    for i, d in enumerate(C["disp"]):
        d.hide_render = i != which
        d.keyframe_insert("hide_render", frame=f)


def slide_doors(C, f, open_a, open_b):
    """key the two leaves: open_* = how far each leaf has slid (m, 0 = closed)"""
    la, lb = C["doors"]
    xa = XI + T + 0.035
    la.location = (xa, -open_a, 0)
    lb.location = (xa, open_b, 0)
    la.keyframe_insert("location", frame=f)
    lb.keyframe_insert("location", frame=f)
