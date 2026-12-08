"""The savari car (a dark-blue modern hatchback after the user's photo, no badge or plate) + the desert highway and the checkpoint, for film.py.
Car faces -Y. Interior floor z = 0; the road surface is GZ below it. Back seat: Arian (left), me (middle), Kian (right).
Driver front left, the other passenger front right. The rear right door (Kian's) opens at the end.
"""
import math, random
import bpy
from mathutils import Vector
import props as P

GZ = -0.45                          # road surface
CW, CL = 1.74, 2.6                  # cabin width / length (inside)
ROOF = 1.42
FRONT_Y, BACK_Y = 0.0, 0.95         # seat centres (y)
SEATS = {"driver": (-0.4, FRONT_Y), "pax": (0.4, FRONT_Y), "arian": (-0.5, BACK_Y), "me": (0.0, BACK_Y),
         "kian": (0.5, BACK_Y)}
WIN_Z = (0.78, 1.28)                # side window opening
DOOR_RR = (0.5, 1.45)               # y range of the rear right door
R = random.Random(8)
M_ = {}
OUT = []
WRAP = []
CP = []
CP_CAR = Vector((4.2, -16.0, GZ + 0.05))
CP_MAN = Vector((-0.1, -10.0, GZ))
WRAP_L = 120.0


def box(loc, size, m, name="Set", bevel=0.0, rot=(0, 0, 0)):
    return P.box(loc, size, M_[m] if isinstance(m, str) else m, name, bevel=bevel, rot=rot)


def build():
    """A dark-blue modern hatchback modelled on the user's photo (compact i-Cockpit style): small flat-bottom wheel,
    raised digital cluster, floating centre screen, piano-key switches, blue ambient strips. No badge, no plate."""
    M_.update(
        body=P.mat("Body blue", (0.04, 0.1, 0.42), 0.22, metal=0.55), trim=P.mat("Inner trim", (0.07, 0.07, 0.08), 0.55),
        seat=P.mat("Seat fabric", (0.09, 0.09, 0.1), 0.95), seat2=P.mat("Seat fabric dark", (0.06, 0.06, 0.07), 0.95),
        stitch=P.mat("Blue stitching", (0.1, 0.25, 0.85), 0.6), roof=P.mat("Headliner", (0.13, 0.13, 0.14), 0.95),
        floor=P.mat("Floor mat", (0.04, 0.04, 0.045), 0.95), dash=P.mat("Dashboard", (0.05, 0.05, 0.06), 0.45),
        carbon=P.mat("Dash carbon", (0.1, 0.1, 0.11), 0.35), chrome=P.mat("Chrome", (0.65, 0.66, 0.7), 0.2, metal=0.9),
        gloss=P.mat("Piano black", (0.01, 0.01, 0.012), 0.08), black=P.mat("Black plastic", (0.02, 0.02, 0.025), 0.5),
        road=P.mat("Road", (0.05, 0.05, 0.06), 0.9), car=P.mat("Police car", (0.85, 0.86, 0.9), 0.4),
        carw=P.mat("Car window", (0.05, 0.05, 0.08), 0.2), tyre=P.mat("Tyre", (0.03, 0.03, 0.03), 0.8),
    )
    amb = P.emit("Ambient blue", (0.15, 0.35, 1.0), 6.0)
    glow = P.emit("Cluster glow", (0.25, 0.55, 1.0), 1.6)
    screen = P.emit("Centre screen", (0.12, 0.2, 0.42), 1.4)
    hw = CW / 2
    box((0, 0.55, -0.03), (CW, CL + 0.4, 0.06), "floor", "Car floor")
    box((0, 0.45, ROOF + 0.03), (CW + 0.06, CL - 0.4, 0.06), "roof", "Headliner")
    box((0, 0.45, ROOF + 0.09), (CW + 0.12, CL - 0.3, 0.06), "body", "Roof")
    # hatchback: the roof drops towards a slanted rear window
    box((0, 1.95, ROOF - 0.12), (CW + 0.06, 0.5, 0.06), "roof", "Roof rear", rot=(math.radians(-22), 0, 0))
    for s in (-1, 1):
        x = s * (hw + 0.04)
        box((x, 0.55, WIN_Z[0] / 2), (0.08, CL + 0.4, WIN_Z[0]), "trim", "Door panel")
        box((s * (hw + 0.09), 0.55, WIN_Z[0] / 2), (0.02, CL + 0.4, WIN_Z[0]), "body", "Door skin")
        box((s * (hw - 0.005), 0.4, WIN_Z[0] - 0.12), (0.01, 1.9, 0.012), amb, "Door ambient strip")
        box((x, 0.5, (WIN_Z[1] + ROOF) / 2 + 0.03), (0.08, CL, ROOF - WIN_Z[1] + 0.06), "black", "Roof rail")
        box((s * (hw + 0.09), 0.5, WIN_Z[1] + 0.02), (0.02, CL, 0.04), "body", "Window line")
        box((x, 0.5, (WIN_Z[0] + WIN_Z[1]) / 2), (0.08, 0.1, WIN_Z[1] - WIN_Z[0]), "black", "B pillar")
        box((x, 1.72, (WIN_Z[0] + WIN_Z[1]) / 2), (0.08, 0.42, WIN_Z[1] - WIN_Z[0]), "body", "C pillar")
        P.cyl((x, -0.72, WIN_Z[0]), (s * (hw - 0.02), -0.42, ROOF + 0.02), 0.055, M_["black"], "A pillar")
        P.cyl((s * (hw - 0.03), -0.66, 1.0), (s * (hw - 0.03), -0.62, 1.0), 0.05, M_["carbon"], "Pillar speaker", verts=20)
        box((s * (hw - 0.05), 0.95 if s < 0 else 0.0, 0.95), (0.03, 0.16, 0.025), "chrome", "Door handle")
        box((s * (hw + 0.2), -0.62, WIN_Z[0] + 0.12), (0.16, 0.08, 0.12), "black", "Side mirror", bevel=0.03)
    box((0, 1.98, 0.84), (CW, 0.32, 0.05), "trim", "Parcel shelf")
    box((0, 2.06, 0.42), (CW, 0.1, 0.84), "trim", "Boot wall")
    box((0, 2.2, 1.05), (CW - 0.2, 0.06, 0.04), "black", "Rear window frame", rot=(math.radians(35), 0, 0))
    # dashboard: low wing shape with a carbon band and a blue light line across it
    box((0, -0.64, 0.66), (CW, 0.46, 0.22), "dash", "Dashboard", bevel=0.05)
    box((0, -0.43, 0.6), (CW - 0.1, 0.04, 0.1), "carbon", "Dash carbon band", bevel=0.01)
    box((0.35, -0.405, 0.56), (0.95, 0.008, 0.01), amb, "Dash ambient strip")
    box((-0.6, -0.405, 0.56), (0.3, 0.008, 0.01), amb, "Dash ambient strip L")
    for x in (-0.72, 0.72, -0.08, 0.08):
        for k in range(3):
            box((x, -0.405, 0.71 - k * 0.025), (0.14, 0.01, 0.008), "black", "Vent slat")
    # raised digital cluster (seen over the small wheel) and its hood
    box((-0.4, -0.58, 0.9), (0.34, 0.03, 0.11), glow, "Digital cluster", rot=(math.radians(-15), 0, 0))
    box((-0.4, -0.6, 0.97), (0.4, 0.14, 0.03), "dash", "Cluster hood", bevel=0.01)
    # floating centre touchscreen with a darker map
    box((0.0, -0.5, 0.88), (0.3, 0.025, 0.18), "gloss", "Screen frame", bevel=0.01)
    box((0.0, -0.486, 0.88), (0.27, 0.005, 0.15), screen, "Screen")
    box((0.05, -0.483, 0.86), (0.12, 0.004, 0.008), glow, "Screen route")
    # piano-key switches
    for k in range(6):
        box((-0.11 + k * 0.044, -0.415, 0.64), (0.032, 0.02, 0.018), "chrome", "Piano key", bevel=0.003)
    # small flat-bottom steering wheel, low
    bpy.ops.mesh.primitive_torus_add(location=(-0.4, -0.33, 0.78), rotation=(math.radians(-68), 0, 0),
                                     major_radius=0.16, minor_radius=0.022)
    wh = bpy.context.object
    wh.name = "Steering wheel"
    wh.scale = (1.0, 0.86, 1.0)
    wh.data.materials.append(M_["black"])
    box((-0.4, -0.335, 0.78), (0.11, 0.05, 0.09), "black", "Wheel hub", bevel=0.02, rot=(math.radians(-68), 0, 0))
    box((-0.4, -0.34, 0.64), (0.06, 0.02, 0.02), "chrome", "Wheel trim", rot=(math.radians(-68), 0, 0))
    P.cyl((-0.4, -0.55, 0.62), (-0.4, -0.37, 0.75), 0.03, M_["black"], "Steering column")
    # mirror
    box((0.0, -0.78, ROOF - 0.12), (0.26, 0.03, 0.08), "black", "Mirror", bevel=0.02)
    box((0.0, -0.765, ROOF - 0.12), (0.23, 0.005, 0.06), "gloss", "Mirror glass")
    # seats: dark fabric, blue stitching
    for nm in ("driver", "pax"):
        x, y = SEATS[nm]
        box((x, y, 0.36), (0.5, 0.52, 0.16), "seat", "Front seat", bevel=0.05)
        box((x, y + 0.3, 0.84), (0.5, 0.12, 0.86), "seat2", "Front seat back", bevel=0.07)
        for sx in (-0.12, 0.12):
            box((x + sx, y + 0.235, 0.84), (0.008, 0.01, 0.7), "stitch", "Seat stitch")
        box((x, y, 0.14), (0.4, 0.4, 0.28), "black", "Seat base")
    box((0, BACK_Y, 0.36), (CW - 0.1, 0.55, 0.16), "seat", "Back seat", bevel=0.05)
    box((0, BACK_Y + 0.33, 0.8), (CW - 0.1, 0.14, 0.85), "seat2", "Back seat back", bevel=0.06)
    for sx in (-0.45, 0.0, 0.45):
        box((sx, BACK_Y + 0.255, 0.82), (0.008, 0.01, 0.7), "stitch", "Back seat stitch")
    box((0, BACK_Y, 0.14), (CW - 0.1, 0.5, 0.28), "black", "Back seat base")
    box((0, 0.0, 0.3), (0.24, 0.95, 0.25), "gloss", "Console")
    box((0, -0.25, 0.48), (0.05, 0.08, 0.12), "black", "Gear selector", bevel=0.015)
    box((0, -0.24, 0.53), (0.04, 0.05, 0.01), "chrome", "Gear selector top")
    # the rear right door: hinged at its front edge; film.py swings it open
    hinge = P.empty("Rear door hinge", (hw + 0.06, DOOR_RR[0], 0))
    dl = DOOR_RR[1] - DOOR_RR[0]
    door = [box((hw + 0.04, DOOR_RR[0] + dl / 2, WIN_Z[0] / 2), (0.1, dl, WIN_Z[0]), "body", "Rear door"),
            box((hw - 0.005, DOOR_RR[0] + dl / 2, WIN_Z[0] - 0.12), (0.01, dl - 0.1, 0.012), amb, "Rear door ambient"),
            box((hw + 0.04, DOOR_RR[0] + 0.06, (WIN_Z[0] + WIN_Z[1]) / 2), (0.05, 0.05, WIN_Z[1] - WIN_Z[0]), "black", "Rear door frame"),
            box((hw + 0.04, DOOR_RR[1] - 0.04, (WIN_Z[0] + WIN_Z[1]) / 2), (0.05, 0.05, WIN_Z[1] - WIN_Z[0]), "black", "Rear door frame"),
            box((hw + 0.04, DOOR_RR[0] + dl / 2, WIN_Z[1]), (0.05, dl, 0.05), "black", "Rear door frame")]
    for o in door:
        P.parent_keep(o, hinge)
    # outside the windscreen: blue hood with a centre crease, black grille edge
    box((0, -1.55, 0.56), (CW + 0.12, 1.45, 0.1), "body", "Hood", bevel=0.05, rot=(math.radians(-5), 0, 0))
    box((0, -1.55, 0.62), (0.05, 1.3, 0.02), "body", "Hood crease")
    box((0, -0.82, 0.55), (CW + 0.15, 0.2, 0.38), "body", "Cowl")
    for s in (-1, 1):
        for y in (-1.35, 1.6):
            P.cyl((s * (hw + 0.02), y, GZ + 0.31), (s * (hw + 0.2), y, GZ + 0.31), 0.31, M_["tyre"], "Wheel", verts=20)
    outside()
    return dict(hinge=hinge, glow=glow, amb=amb)


def outside():
    M_.update(sand=P.mat("Desert sand", (0.33, 0.27, 0.19), 0.95), dune=P.mat("Dune", (0.2, 0.17, 0.13), 0.95),
              dune2=P.mat("Far dune", (0.1, 0.1, 0.16), 0.95), line=P.mat("Lane paint", (0.85, 0.82, 0.7), 0.6),
              cone=P.mat("Barrier", (0.85, 0.25, 0.08), 0.5), white=P.mat("Barrier white", (0.9, 0.9, 0.88), 0.5),
              booth=P.mat("Booth", (0.35, 0.36, 0.33), 0.8))
    OUT.append(box((0, -80, GZ - 0.05), (9, 260, 0.1), "road", "Road"))
    for s in (-1, 1):
        OUT.append(box((s * 70, -80, GZ - 0.08), (131, 260, 0.1), "sand", "Desert"))
    for i in range(22):
        side = -1 if i % 2 else 1
        OUT.append(P.sphere((side * R.uniform(25, 60), R.uniform(-150, 20), GZ - 2.6), R.uniform(4, 9), M_["dune"],
                            "Dune", scale=(2.4, 1.6, 0.45)))
    for i in range(12):
        OUT.append(P.sphere((-90 + i * 16, -170 + R.uniform(-10, 10), GZ - 3.4), R.uniform(9, 14), M_["dune2"],
                            "Far dune", scale=(1.8, 0.6, 0.5)))
    for i in range(int(WRAP_L / 12)):
        y = -i * 12.0
        WRAP.append(P.cyl((4.6, y, GZ), (4.6, y, GZ + 1.1), 0.05, M_["white"], "Road post", verts=8))
        WRAP.append(P.cyl((-4.6, y - 6, GZ), (-4.6, y - 6, GZ + 1.1), 0.05, M_["white"], "Road post", verts=8))
        WRAP.append(box((-1.9, y, GZ + 0.002), (0.14, 3.0, 0.01), "line", "Lane dash"))
        WRAP.append(box((-1.9, y - 6, GZ + 0.002), (0.14, 3.0, 0.01), "line", "Lane dash"))
    CP.append(box(tuple(CP_CAR + Vector((0, 0, 0.45))), (1.8, 4.2, 0.6), "car", "Police car body", bevel=0.08))
    CP.append(box(tuple(CP_CAR + Vector((0, 0.3, 0.98))), (1.6, 2.0, 0.5), "carw", "Police car cabin", bevel=0.08))
    for k in range(6):
        CP.append(box((-3.0 + k * 0.9, -12.5, GZ + 0.55), (0.9, 0.12, 0.18), "cone" if k % 2 else "white", "Barrier"))
    for x in (-3.4, 2.4):
        CP.append(box((x, -12.5, GZ + 0.3), (0.12, 0.12, 0.6), "white", "Barrier leg"))
    CP.append(box((7.5, -22.0, GZ + 1.2), (2.2, 2.2, 2.4), "booth", "Booth", bevel=0.05))
    for i in range(4):
        CP.append(P.cyl((2.6 + i * 0.5, -8.5 - i * 1.2, GZ), (2.6 + i * 0.5, -8.5 - i * 1.2, GZ + 0.45), 0.12,
                        M_["cone"], "Cone", verts=12))


def police_bar():
    red = P.emit("Bar red", (1.0, 0.1, 0.1), 0.0)
    blue = P.emit("Bar blue", (0.1, 0.3, 1.0), 0.0)
    CP.append(box(tuple(CP_CAR + Vector((-0.35, 0.3, 1.3))), (0.6, 0.25, 0.12), red, "Light bar red"))
    CP.append(box(tuple(CP_CAR + Vector((0.35, 0.3, 1.3))), (0.6, 0.25, 0.12), blue, "Light bar blue"))
    return red, blue
