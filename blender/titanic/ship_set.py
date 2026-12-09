"""The ship of «تایتانیک»: a third-class cabin, the corridor below decks (water rising, a locked gate, side stairs up)
and — far away at x = DX — the night boat deck (lifeboats, railing, funnels, the dark sea, stars, a far ship's lights).
No flags, emblems, logos or writing anywhere.
    import ship_set as S; SET = S.build()  -> dict of things film.py animates
"""
import bpy, math, random
from mathutils import Vector
import props as P

DX = 200.0                       # the boat deck sits here, out of sight of the corridor
CAB_Y0, CAB_Y1 = -4.0, 0.0       # cabin: x in [-1.6, 1.6]
COR_X = 1.1                      # corridor half width, y in [0, 20]
COR_Y1 = 20.0
GATE_Y = 16.0
ST_Y0, ST_Y1 = 5.4, 7.0          # stairs open in the right wall, rise along +x
ST_X0, ST_X1, ST_H = 1.3, 6.16, 3.5
N_STEPS = 18
DOOR_HINGE = Vector((-0.4, -0.04, 0.0))
BOATS_Y = (10.0, 22.0, 34.0, 46.0)
BOARD_Y = 22.0                   # the boat they are loading
RAIL_X = 6.2
rnd = random.Random(11)
M = {}


def stair_z(x):
    """height of the stair tread under x (0 before the stairs, ST_H on the landing)"""
    if x <= ST_X0:
        return 0.0
    if x >= ST_X1:
        return ST_H
    k = int((x - ST_X0) / ((ST_X1 - ST_X0) / N_STEPS)) + 1
    return min(ST_H, k * ST_H / N_STEPS)


def lamp(loc, energy, col=(1.0, 0.8, 0.55), name="Lamp", r=0.07):
    bulb = P.sphere(loc, r, M["bulb"], name + " bulb")
    li = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT"))
    bpy.context.scene.collection.objects.link(li)
    li.location = Vector(loc) + Vector((0, 0, -0.12))
    li.data.energy, li.data.color, li.data.shadow_soft_size = energy, col, 0.15
    return li, bulb


def interior():
    out = {}
    # cabin
    P.box((0, -2.0, -0.05), (3.2, 4.0, 0.1), M["floor"], "Cabin floor")
    P.box((0, -2.0, 2.35), (3.2, 4.0, 0.1), M["ceil"], "Cabin ceiling")
    P.box((-1.65, -2.0, 1.15), (0.1, 4.0, 2.4), M["wall"], "Cabin wall")
    P.box((1.65, -2.0, 1.15), (0.1, 4.0, 2.4), M["wall"], "Cabin wall")
    P.box((0, -4.05, 1.15), (3.2, 0.1, 2.4), M["wall"], "Cabin back wall")
    P.box((-1.05, 0.0, 1.15), (1.3, 0.1, 2.4), M["wall"], "Cabin front wall")
    P.box((1.05, 0.0, 1.15), (1.3, 0.1, 2.4), M["wall"], "Cabin front wall")
    P.box((0, 0.0, 2.2), (0.8, 0.1, 0.4), M["wall"], "Cabin door head")
    # porthole: a brass ring with the night outside
    bpy.ops.mesh.primitive_torus_add(location=(0, -3.99, 1.55), rotation=(math.pi / 2, 0, 0), major_radius=0.2,
                                     minor_radius=0.035)
    bpy.context.object.data.materials.append(M["brass"])
    P.box((0, -3.995, 1.55), (0.36, 0.01, 0.36), M["night"], "Porthole glass")
    # bunks (lower + upper), each side
    for s in (-1, 1):
        x = s * 1.2
        for z in (0.3, 1.3):
            P.box((x, -2.9, z), (0.8, 2.0, 0.1), M["wood"], "Bunk frame")
            P.box((x, -2.9, z + 0.11), (0.74, 1.94, 0.13), M["sheet"], "Mattress")
            P.box((x, -3.75, z + 0.25), (0.6, 0.3, 0.14), M["pillow"], "Pillow")
        for y in (-3.88, -1.92):
            P.cyl((x + s * 0.38, y, 0), (x + s * 0.38, y, 1.85), 0.035, M["wood"], "Bunk post")
            P.cyl((x - s * 0.38, y, 0), (x - s * 0.38, y, 1.85), 0.035, M["wood"], "Bunk post")
    P.box((0, -3.7, 0.38), (0.5, 0.45, 0.76), M["wood"], "Little table")
    out["vests_bunk"] = [P.box((s * 1.2, -2.3, 0.53), (0.45, 0.32, 0.09), M["vest"], "Life vest on the bunk") for s in (-1, 1)]
    # the cabin door: hinge empty + panel (opens into the cabin, toward -y)
    hinge = P.empty("Cabin door hinge", DOOR_HINGE)
    door = P.box((0.0, 0.0, 1.0), (0.78, 0.05, 2.0), M["door"], "Cabin door", bevel=0.01)
    knob = P.sphere((0.28, -0.06, 1.0), 0.035, M["brass"], "Door knob")
    for o in (door, knob):
        o.parent = hinge
        o.location -= DOOR_HINGE
    out["hinge"], out["knob"] = hinge, knob
    cl, _ = lamp((0, -2.0, 2.22), 60.0, name="Cabin lamp")
    out["lamps"] = [cl]
    # wall speaker (the loudspeaker): a plain grille, no writing
    P.box((1.58, -0.6, 2.0), (0.08, 0.36, 0.26), M["metal"], "Speaker")
    P.box((1.535, -0.6, 2.0), (0.01, 0.3, 0.2), M["grille"], "Speaker grille")
    # water that creeps in under the door
    pud = P.cyl((0.0, -0.35, 0.008), (0.0, -0.35, 0.014), 0.55, M["water"], "Puddle", verts=28)
    out["puddle"] = pud
    # corridor
    L = COR_Y1
    P.box((0, L / 2, -0.05), (2 * COR_X, L, 0.1), M["lino"], "Corridor floor")
    P.box((0, L / 2, 2.45), (2 * COR_X, L, 0.1), M["ceil"], "Corridor ceiling")
    P.box((-COR_X - 0.05, L / 2, 1.2), (0.1, L, 2.5), M["wall"], "Corridor wall")
    P.box((COR_X + 0.05, ST_Y0 / 2, 1.2), (0.1, ST_Y0, 2.5), M["wall"], "Corridor wall")
    P.box((COR_X + 0.05, (ST_Y1 + L) / 2, 1.2), (0.1, L - ST_Y1, 2.5), M["wall"], "Corridor wall")
    P.box((0, L + 0.05, 1.2), (2 * COR_X, 0.1, 2.5), M["wall"], "Corridor end")
    for s in (-1, 1):
        P.cyl((s * 0.7, 0, 2.3), (s * 0.7, L, 2.3), 0.05, M["pipe"], "Pipe")
    P.cyl((0.2, 0, 2.33), (0.2, L, 2.33), 0.08, M["pipe"], "Pipe")
    for y in (2.5, 9.5, 12.5, 18.5):                      # cabin doors along the corridor (closed)
        for s in (-1, 1):
            if s > 0 and ST_Y0 - 0.5 < y < ST_Y1 + 0.5:
                continue
            P.box((s * (COR_X - 0.01), y, 1.0), (0.04, 0.8, 2.0), M["door"], "Corridor door")
    lamps = []
    for k, y in enumerate((1.5, 5.0, 8.5, 12.0, 15.0, 18.5)):
        li, _ = lamp(((-1) ** k * 0.9, y, 2.15), 45.0, name=f"Corridor lamp {k}")
        lamps.append(li)
    out["lamps"] += lamps
    # the locked gate across the corridor
    gx = -COR_X + 0.05
    while gx < COR_X:
        P.cyl((gx, GATE_Y, 0), (gx, GATE_Y, 2.35), 0.018, M["iron"], "Gate bar")
        gx += 0.13
    for z in (0.15, 1.1, 2.25):
        P.box((0, GATE_Y, z), (2 * COR_X, 0.05, 0.05), M["iron"], "Gate rail")
    P.box((0.15, GATE_Y - 0.05, 1.1), (0.12, 0.08, 0.16), M["brass"], "Padlock")
    # side stairs up (along +x), walls and a lit door at the top
    run = (ST_X1 - ST_X0) / N_STEPS
    for k in range(N_STEPS):
        z = (k + 1) * ST_H / N_STEPS
        x = ST_X0 + (k + 0.5) * run
        P.box((x, (ST_Y0 + ST_Y1) / 2, z / 2), (run, ST_Y1 - ST_Y0, z), M["step"], "Step")
    P.box(((ST_X1 + 7.4) / 2, (ST_Y0 + ST_Y1) / 2, ST_H - 0.05), (7.4 - ST_X1, ST_Y1 - ST_Y0, 0.1), M["step"], "Landing")
    for y in (ST_Y0 - 0.05, ST_Y1 + 0.05):
        P.box(((COR_X + 7.5) / 2, y, 3.2), (7.5 - COR_X, 0.1, 6.4), M["wall"], "Stair wall")
    P.box((7.45, (ST_Y0 + ST_Y1) / 2, 3.2), (0.1, ST_Y1 - ST_Y0, 6.4), M["wall"], "Stair top wall")
    P.box(((COR_X + 7.5) / 2, (ST_Y0 + ST_Y1) / 2, 6.45), (7.5 - COR_X, ST_Y1 - ST_Y0, 0.1), M["ceil"], "Stair ceiling")
    P.box((7.38, (ST_Y0 + ST_Y1) / 2, ST_H + 1.0), (0.04, 0.9, 2.0), M["door"], "Top door")
    P.cyl((COR_X + 0.15, ST_Y0 + 0.1, 0.9), (ST_X1, ST_Y0 + 0.1, ST_H + 0.9), 0.03, M["brass"], "Handrail")
    sl, _ = lamp((4.5, (ST_Y0 + ST_Y1) / 2, 5.6), 90.0, name="Stair lamp")
    out["lamps"].append(sl)
    # rising water in the corridor and the bottom of the stairs
    w = P.box((2.0, L / 2, 0.0), (6.2, L, 0.02), M["water"], "Corridor water")
    out["water"] = w
    return out


def deck():
    out = {}
    X = DX
    P.box((X - 0.25, 27.0, -0.08), (13.5, 90.0, 0.16), M["deckwood"], "Boat deck")
    P.box((X - 6.0, 27.0, 1.5), (2.0, 90.0, 3.0), M["white"], "Deckhouse")
    P.box((X - 6.0, 27.0, 3.05), (2.4, 90.0, 0.12), M["deckwood"], "Deckhouse roof")
    for y in range(-14, 70, 3):                              # lit windows along the deckhouse
        if -1.2 < y < 1.2:
            continue
        P.box((X - 4.98, y, 1.6), (0.02, 1.0, 0.7), M["window"], "Deckhouse window")
    P.box((X - 4.97, 0.0, 1.05), (0.03, 1.0, 2.1), M["doorglow"], "Deck door (open, lit)")
    for k, y in enumerate((-8.0, 6.0, 18.0, 30.0, 42.0, 54.0)):
        lamp((X - 4.85, y, 2.6), 160.0, name=f"Deck lamp {k}", r=0.1)
    for y in (8.0, 36.0):                                     # two big funnels, plain buff with a black top
        P.cyl((X - 10.0, y, 3.0), (X - 10.0, y, 17.0), 2.6, M["funnel"], "Funnel", verts=32)
        P.cyl((X - 10.0, y, 17.0), (X - 10.0, y, 20.0), 2.62, M["black"], "Funnel top", verts=32)
    # railing with a gap where the boat is loaded
    y = -14.0
    while y < 70.0:
        if not (BOARD_Y - 1.6 < y < BOARD_Y + 1.6):
            P.cyl((X + RAIL_X, y, 0), (X + RAIL_X, y, 1.1), 0.03, M["white"], "Rail post")
        y += 1.2
    for a, b in ((-14.0, BOARD_Y - 1.5), (BOARD_Y + 1.5, 70.0)):
        for z in (0.55, 1.1):
            P.cyl((X + RAIL_X, a, z), (X + RAIL_X, b, z), 0.035, M["white"], "Rail")
    # lifeboats on davits outside the rail
    boats = {}
    for by in BOATS_Y:
        bx = X + RAIL_X + 1.3
        hull = P.sphere((bx, by, 0.75), 1.0, M["boat"], "Lifeboat", scale=(0.95, 3.4, 0.55))
        P.box((bx, by, 0.98), (1.5, 5.6, 0.06), M["wood"], "Lifeboat thwarts")
        parts = [hull]
        for dy in (-2.6, 2.6):
            P.cyl((X + RAIL_X - 0.1, by + dy, 0), (X + RAIL_X + 0.4, by + dy, 3.4), 0.07, M["white"], "Davit")
            P.cyl((X + RAIL_X + 0.4, by + dy, 3.4), (bx, by + dy, 3.6), 0.07, M["white"], "Davit arm")
            parts.append(P.cyl((bx, by + dy, 3.55), (bx, by + dy, 1.1), 0.015, M["rope"], "Fall rope"))
        boats[by] = parts
    out["boats"] = boats
    # outside the ship: everything here tilts as the bow goes down (the deck stays level for the camera)
    root = P.empty("Outside", (X, 27.0, 0.0))
    sea = P.box((X, 27.0, -18.0), (6000.0, 6000.0, 0.1), M["sea"], "Sea")
    hull = P.box((X + 0.5, 27.0, -9.6), (15.0, 300.0, 18.0), M["hullside"], "Ship side")   # top just under the deck
    stars = []
    for i in range(260):
        az, el = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.05, 1.3)
        d = 1500.0
        p = Vector((X + d * math.cos(el) * math.cos(az), 27 + d * math.cos(el) * math.sin(az), d * math.sin(el) - 18))
        stars.append(P.sphere(p, rnd.uniform(1.2, 3.0), M["star"], "Star"))
    far = [P.sphere((X + 2400.0, 27.0 + dy, -14.0 + dz), 3.2, M["farlight"], "Far ship light")
           for dy, dz in ((0, 0), (40, 4), (-36, 2), (12, 18))]
    for o in [sea, hull] + stars + far:
        o.parent = root
        o.location -= root.location
    out["outside"] = root
    out["far"] = far
    return out


def build():
    M.update(floor=P.mat("Cabin floor", (0.32, 0.2, 0.12), 0.7), ceil=P.mat("Ceiling", (0.82, 0.8, 0.74), 0.9),
             wall=P.mat("Painted steel wall", (0.86, 0.84, 0.76), 0.6), wood=P.mat("Bunk wood", (0.42, 0.26, 0.14), 0.6),
             sheet=P.mat("Blanket", (0.55, 0.12, 0.12), 0.95), pillow=P.mat("Pillow", (0.92, 0.9, 0.86), 0.95),
             door=P.mat("Door", (0.62, 0.42, 0.24), 0.5), brass=P.mat("Brass", (0.75, 0.58, 0.25), 0.3, metal=0.9),
             metal=P.mat("Speaker box", (0.25, 0.25, 0.27), 0.5, metal=0.5), grille=P.mat("Grille", (0.06, 0.06, 0.06), 0.8),
             night=P.emit("Night porthole", (0.05, 0.09, 0.2), 1.2), vest=P.mat("Life vest", (0.95, 0.93, 0.86), 0.8),
             bulb=P.emit("Bulb", (1.0, 0.88, 0.6), 8.0), lino=P.mat("Linoleum", (0.36, 0.3, 0.24), 0.5),
             pipe=P.mat("Pipe", (0.5, 0.5, 0.48), 0.4, metal=0.6), iron=P.mat("Iron gate", (0.12, 0.12, 0.13), 0.4, metal=0.8),
             step=P.mat("Steel step", (0.4, 0.38, 0.36), 0.6, metal=0.3),
             water=P.mat("Sea water", (0.1, 0.26, 0.28), 0.06, alpha=0.72),
             deckwood=P.mat("Deck planks", (0.62, 0.48, 0.32), 0.7), white=P.mat("Ship white", (0.9, 0.9, 0.86), 0.5),
             window=P.emit("Lit window", (1.0, 0.82, 0.5), 3.0), doorglow=P.emit("Lit doorway", (1.0, 0.8, 0.5), 2.0),
             funnel=P.mat("Funnel", (0.8, 0.58, 0.28), 0.6), black=P.mat("Black", (0.02, 0.02, 0.02), 0.8),
             boat=P.mat("Lifeboat", (0.92, 0.92, 0.88), 0.5), rope=P.mat("Rope", (0.6, 0.52, 0.38), 0.9),
             sea=P.mat("Night sea", (0.01, 0.025, 0.045), 0.08), hullside=P.mat("Hull", (0.03, 0.03, 0.035), 0.5),
             star=P.emit("Star", (0.85, 0.9, 1.0), 6.0), farlight=P.emit("Far ship", (1.0, 0.9, 0.7), 40.0))
    out = interior()
    out.update(deck())
    return out
