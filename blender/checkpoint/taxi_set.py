"""The savari taxi (a plain yellow sedan, no text or logos) + the desert highway and the checkpoint, for film.py.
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
    M_.update(
        body=P.mat("Taxi yellow", (0.85, 0.62, 0.08), 0.35), trim=P.mat("Inner trim", (0.16, 0.15, 0.14), 0.6),
        seat=P.mat("Seat fabric", (0.12, 0.11, 0.11), 0.9), seat2=P.mat("Seat cover", (0.35, 0.27, 0.2), 0.85),
        roof=P.mat("Headliner", (0.45, 0.42, 0.38), 0.9), floor=P.mat("Floor mat", (0.06, 0.06, 0.06), 0.9),
        dash=P.mat("Dashboard", (0.07, 0.07, 0.08), 0.55), chrome=P.mat("Chrome", (0.6, 0.6, 0.62), 0.25, metal=0.8),
        road=P.mat("Road", (0.05, 0.05, 0.06), 0.9), car=P.mat("Police car", (0.85, 0.86, 0.9), 0.4),
        carw=P.mat("Car window", (0.05, 0.05, 0.08), 0.2), tyre=P.mat("Tyre", (0.03, 0.03, 0.03), 0.8),
    )
    hw = CW / 2
    box((0, 0.55, -0.03), (CW, CL + 0.4, 0.06), "floor", "Car floor")
    box((0, 0.55, ROOF + 0.03), (CW + 0.06, CL - 0.2, 0.06), "roof", "Headliner")
    box((0, 0.55, ROOF + 0.09), (CW + 0.12, CL - 0.1, 0.06), "body", "Roof")
    # sides: below and above the windows, pillars (A, B, C)
    for s in (-1, 1):
        x = s * (hw + 0.04)
        box((x, 0.55, WIN_Z[0] / 2), (0.08, CL + 0.4, WIN_Z[0]), "trim", "Door panel")
        box((s * (hw + 0.09), 0.55, WIN_Z[0] / 2), (0.02, CL + 0.4, WIN_Z[0]), "body", "Door skin")
        box((x, 0.55, (WIN_Z[1] + ROOF) / 2 + 0.03), (0.08, CL, ROOF - WIN_Z[1] + 0.06), "trim", "Roof rail")
        box((x, 0.5, (WIN_Z[0] + WIN_Z[1]) / 2), (0.08, 0.1, WIN_Z[1] - WIN_Z[0]), "trim", "B pillar")
        box((x, 1.72, (WIN_Z[0] + WIN_Z[1]) / 2), (0.08, 0.36, WIN_Z[1] - WIN_Z[0]), "trim", "C pillar")
        P.cyl((x, -0.72, WIN_Z[0]), (s * (hw - 0.02), -0.42, ROOF + 0.02), 0.05, M_["trim"], "A pillar")
        box((s * (hw - 0.05), 0.95 if s < 0 else 0.0, 0.95), (0.03, 0.18, 0.025), "chrome", "Door handle")
    # rear: parcel shelf, back window frame
    box((0, 1.95, 0.88), (CW, 0.35, 0.05), "trim", "Parcel shelf")
    box((0, 2.05, 0.45), (CW, 0.1, 0.9), "trim", "Boot wall")
    box((0, 2.05, ROOF - 0.05), (CW, 0.12, 0.12), "trim", "Rear window top")
    # front: dashboard, windscreen frame, hood outside
    box((0, -0.62, 0.68), (CW, 0.42, 0.24), "dash", "Dashboard", bevel=0.04)
    box((0, -0.45, 0.8), (0.5, 0.06, 0.06), "dash", "Dash hood")
    box((0, -0.82, ROOF - 0.04), (CW, 0.14, 0.1), "trim", "Windscreen top")
    box((0, -1.6, 0.58), (CW + 0.15, 1.5, 0.12), "body", "Hood", bevel=0.05)
    box((0, -0.82, 0.55), (CW + 0.15, 0.2, 0.4), "body", "Cowl")
    glow = P.emit("Dash glow", (0.2, 0.85, 0.65), 1.2)
    for k in range(2):
        P.cyl((-0.4 + k * 0.17, -0.47, 0.83), (-0.4 + k * 0.17, -0.45, 0.83), 0.055, glow, "Gauge", verts=24)
    box((0.05, -0.43, 0.72), (0.18, 0.02, 0.07), glow, "Radio display")
    bpy.ops.mesh.primitive_torus_add(location=(-0.4, -0.38, 0.86), rotation=(math.radians(-62), 0, 0),
                                     major_radius=0.18, minor_radius=0.018)
    wh = bpy.context.object
    wh.name = "Steering wheel"
    wh.data.materials.append(M_["dash"])
    box((0.0, -0.8, ROOF - 0.12), (0.22, 0.03, 0.07), "chrome", "Mirror")
    # seats
    for nm in ("driver", "pax"):
        x, y = SEATS[nm]
        box((x, y, 0.36), (0.5, 0.52, 0.16), "seat", "Front seat", bevel=0.05)
        box((x, y + 0.3, 0.8), (0.5, 0.12, 0.8), "seat2", "Front seat back", bevel=0.06)
        box((x, y + 0.3, 1.28), (0.26, 0.1, 0.2), "seat2", "Headrest", bevel=0.04)
        box((x, y, 0.14), (0.4, 0.4, 0.28), "trim", "Seat base")
    box((0, BACK_Y, 0.36), (CW - 0.1, 0.55, 0.16), "seat", "Back seat", bevel=0.05)
    box((0, BACK_Y + 0.33, 0.8), (CW - 0.1, 0.14, 0.85), "seat2", "Back seat back", bevel=0.06)
    box((0, BACK_Y, 0.14), (CW - 0.1, 0.5, 0.28), "trim", "Back seat base")
    box((0, 0.05, 0.25), (0.25, 0.9, 0.2), "trim", "Console")
    # the rear right door: hinged at its front edge; film.py swings it open
    hinge = P.empty("Rear door hinge", (hw + 0.06, DOOR_RR[0], 0))
    dl = DOOR_RR[1] - DOOR_RR[0]
    door = [box((hw + 0.04, DOOR_RR[0] + dl / 2, WIN_Z[0] / 2), (0.1, dl, WIN_Z[0]), "body", "Rear door"),
            box((hw + 0.04, DOOR_RR[0] + 0.06, (WIN_Z[0] + WIN_Z[1]) / 2), (0.05, 0.05, WIN_Z[1] - WIN_Z[0]), "trim", "Rear door frame"),
            box((hw + 0.04, DOOR_RR[1] - 0.04, (WIN_Z[0] + WIN_Z[1]) / 2), (0.05, 0.05, WIN_Z[1] - WIN_Z[0]), "trim", "Rear door frame"),
            box((hw + 0.04, DOOR_RR[0] + dl / 2, WIN_Z[1]), (0.05, dl, 0.05), "trim", "Rear door frame")]
    for o in door:
        P.parent_keep(o, hinge)
    # wheels (seen from the window when the door opens)
    for s in (-1, 1):
        for y in (-1.45, 1.55):
            P.cyl((s * (hw + 0.02), y, GZ + 0.32), (s * (hw + 0.2), y, GZ + 0.32), 0.32, M_["tyre"], "Wheel", verts=20)
    outside()
    return dict(hinge=hinge, glow=glow)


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
