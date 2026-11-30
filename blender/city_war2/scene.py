"""
«شهر در آتش ۲» — vertical POV short, straight on from part 1 (same street, same burnt car, same cast and look).

  S  the street: behind the burnt car; we drag the wounded Rezaei across into a looted pharmacy (Arian covers).
  P  the pharmacy: belt on Rezaei's leg, his pocket radio (the bridge at noon, no weapons), a frightened father comes
     in looking for medicine — Arian aims at him — we give him pills; he warns us of snipers. Arian won't give up
     his rifle.
  L  the back lane, carrying Rezaei.
  B  the bridge: a checkpoint (plain uniforms, no insignia). I put my rifle down; Arian doesn't. "Boy, drop it!"

    ../cast/bpy.sh scene.py --save              -> scene.blend
    ../cast/bpy.sh scene.py --still 101,1201    -> test/s_XXXX.png
Writes shots.json (muzzle flashes + story times) for the mix.
"""
from base import *  # noqa: F401,F403
from base import HERE, N, at, AWAY  # noqa: E402

# ================================================================== story times
T_DRAG0, T_DRAG1 = at("me2", 1) + 0.1, at("n1") - 0.1        # across the street into the pharmacy
CUT_P = T_DRAG1
T_BELT = at("me3", 1) + 0.2                                  # the belt pulled tight
T_RADIO = at("radio1") - 0.9
T_IN = at("me4") - 0.6                                       # the father steps in
T_LOWER = at("me5") + 0.5                                    # Arian lowers his rifle
T_GIVE0, T_GIVE1 = at("me6") - 0.4, at("fa3") + 0.2          # the pill box passes to him
T_OUT0, T_OUT1 = at("fa4", 1) + 0.2, at("n2") + 1.4          # he leaves
T_LIFT = at("rez4", 1) + 0.3                                 # we lift Rezaei
CUT_L = at("n3") - 0.1                                       # out of the back door
CUT_B = at("n3", 1) + 0.6                                    # the bridge
T_STOP = at("sol1") - 0.2
T_DROP0, T_DROP1 = at("me9") - 0.6, at("me9") + 0.6          # I lay my rifle down
T_ZOOM = at("sol3")

# ================================================================== places
CAR1 = Vector((466.5, 2.7, 0))
PX0, PX1, PY0, PY1, PH = 474.0, 484.0, 2.0, 12.0, 3.3          # pharmacy shell
DOOR_Y = 7.0
REZ_SIT = Vector((477.6, 5.15, 0))
CAM_KNEEL = Vector((477.6, 6.75, 1.05))
ARIAN_P = Vector((476.4, 6.2, 0))
LANE_X = 487.0
BR_Y0, CHECK_Y = 50.0, 74.0


# ================================================================== people
def make_father():
    L = dict(skin=(0.84, 0.62, 0.48), top=(0.35, 0.33, 0.4), pants=(0.25, 0.24, 0.22), shoes=(0.2, 0.15, 0.1),
             hair=(0.12, 0.09, 0.07), iris=(0.3, 0.2, 0.12), lid=0.4, brow=1.3, width=0.98)
    p = Person("Father", 1.0, 0.2, L)
    hair_cap(p, L["hair"], scale=(1, 0.95, 0.9), off=(0, -0.15, 0.18), r=1.03)
    p.add(ball(p.head_c + Vector((0, 0.55 * p.R, -0.55 * p.R)), 0.55 * p.R, toon("Father stubble", (0.16, 0.12, 0.1)),
               "stubble", scale=(1.2, 0.9, 0.7)), p.p["head"])
    hp = p.hand_world("R")
    p.box = p.add(box(hp + Vector((0, 0.05, -0.02)), (0.09, 0.05, 0.13), toon("Pill box", (0.95, 0.95, 0.97), 0.25),
                      "pill box"), p.p["elbowR"])
    return p


def make_soldier(i):
    L = dict(skin=(0.82 - 0.05 * i, 0.6, 0.46), top=(0.32, 0.36, 0.24), pants=(0.3, 0.33, 0.22),
             shoes=(0.1, 0.09, 0.08), hair=(0.08, 0.06, 0.05), iris=(0.2, 0.15, 0.1), lid=0.45, brow=1.5,
             gloves=(0.15, 0.14, 0.12), belt=(0.18, 0.17, 0.12))
    p = Person("Soldier" if i == 0 else f"Soldier{i}", 1.04, 0.2, L)
    R, hc = p.R, p.head_c
    hm = toon("Helmet", (0.28, 0.31, 0.21), 0.05)
    p.add(ball(hc + Vector((0, -0.02 * R, 0.3 * R)), 1.2 * R, hm, "helmet", scale=(1.05, 1.08, 0.75)), p.p["head"])
    s = p.s
    p.add(box((0, 0.02, 0.86 * s + 0.3 * s), (0.5 * s, 0.34 * s, 0.46 * s), toon("Vest", (0.26, 0.29, 0.19), 0.05),
              "vest", bevel=0.05), p.p["torso"])
    gun = rifle(f"{p.name} rifle", hunting=False)
    attach_rifle(p, gun)
    return p, gun


RIFLE_POSES = {
    "aim": ((0.12, 0.38, 0.47), (2, 0, 4)),
    "low": ((0.08, 0.3, 0.22), (-28, 0, 18)),
    "hug": ((0.02, 0.22, 0.3), (-55, 0, 30)),           # clutched to the chest
}


def rifle_pose(p, gun, pose, f, k=1.0, other="low"):
    """blend a torso-parented rifle between two hand poses and key it."""
    (l0, r0), (l1, r1) = RIFLE_POSES[other], RIFLE_POSES[pose]
    s, hip = p.s, 0.86 * p.s
    loc = [lerp(a, b, k) for a, b in zip(l0, l1)]
    rot = [lerp(a, b, k) for a, b in zip(r0, r1)]
    r = gun["root"]
    r.location = (loc[0] * s, loc[1] * s, hip + loc[2] * s)
    r.rotation_euler = tuple(D(v) for v in rot)
    r.keyframe_insert("location", frame=f)
    r.keyframe_insert("rotation_euler", frame=f)


# ================================================================== sets
def street(rnd):
    """the street of part 1 (burnt cars, smoke) seen from the other side, the pharmacy on its east side."""
    wallc = [(0.62, 0.52, 0.42), (0.55, 0.5, 0.46), (0.7, 0.6, 0.5), (0.5, 0.42, 0.36)]
    box((470, 0, -0.06), (120, 110, 0.1), toon("Alley ground", (0.36, 0.34, 0.32), 0.06), "Ground")
    box((467, -2, -0.005), (14, 104, 0.02), toon("Asphalt", (0.27, 0.27, 0.28), 0.06), "Main street")
    for y in range(-48, 48, 7):
        box((467, y, 0.01), (0.15, 3.0, 0.01), toon("Road line", (0.85, 0.82, 0.62), 0.25), "Road line")
    winm = toon("Dark window", (0.08, 0.09, 0.11), 0.05)
    for sy, ys in ((-1, (-50, -1.7)), (1, (1.7, 48))):           # west side (alley mouth in the middle)
        box((452, (ys[0] + ys[1]) / 2, 5), (16, abs(ys[1] - ys[0]), 10), toon("Corner house", wallc[1], 0.08),
            "Corner house")
        for y in range(int(ys[0]) + 2, int(ys[1]) - 1, 3):
            box((460.05, y, 4.5), (0.1, 1.2, 1.4), winm, "Street window")
    for (y0, y1) in ((-50, PY0 - 0.2), (PY1 + 0.2, 46)):         # east side, around the pharmacy
        h = rnd.uniform(9, 14)
        box((480, (y0 + y1) / 2, h / 2), (12, y1 - y0, h), toon("East house", wallc[int(y0) % 4], 0.08), "East house")
        for y in range(int(y0) + 2, int(y1) - 1, 3):
            for z in (1.8, 5.0, 8.2):
                box((473.95, y, z), (0.1, 1.2, 1.4), winm, "Street window")
    side = toon("Sidewalk", (0.55, 0.53, 0.5), 0.08)
    for x in (459.5, 474.5 - 0.7):
        box((x, -2, 0.06), (1.4, 104, 0.12), side, "Sidewalk")
    char = toon("Burnt car", (0.07, 0.065, 0.06), 0.02)
    glass = toon("Black glass", (0.02, 0.02, 0.03), 0.0)
    tyre = toon("Tyre", (0.03, 0.03, 0.03), 0.0)
    fire = glow_mat("Car fire", (1.0, 0.45, 0.12), 20.0)
    car(CAR1, 0, char, glass, tyre, "Car 1")
    car((470.0, 14.0, 0), 25, char, glass, tyre, "Car 2", fire)
    car((463.5, -12.0, 0), -10, toon("Old car blue", (0.2, 0.3, 0.45), 0.06), glass, tyre, "Car 3")
    junk = toon("Barricade", (0.3, 0.28, 0.25), 0.05)
    for y in (23.0, -29.0):
        for k in range(9):
            box((461.5 + k * 1.4, y + rnd.uniform(-0.5, 0.5), 0.5 + 0.3 * (k % 2)), (1.3, 0.8, 1.0 + 0.6 * (k % 2)),
                junk, "Barricade", bevel=0.05)
    debris = toon("Debris", (0.45, 0.42, 0.38), 0.05)
    for k in range(30):
        box((rnd.uniform(459, 475), rnd.uniform(-25, 28), 0.05), (rnd.uniform(0.1, 0.5),) * 2 + (0.1,), debris,
            "Debris")
    smoke = toon("Smoke", (0.1, 0.095, 0.09), 0.02)
    pls = [plume(Vector((470.0, 14.0, 1.5)), 14, 30, smoke, rnd, 0.6),
           plume(Vector((490.0, 40.0, 10.0)), 18, 50, smoke, rnd, 3.5),
           plume(Vector((455.0, 95.0, 6.0)), 22, 70, smoke, rnd, 5.0)]
    return fire, pls


def pharmacy(rnd):
    wall = toon("Pharmacy wall", (0.82, 0.84, 0.8), 0.1)
    floor_m = toon("Tile floor", (0.7, 0.72, 0.7), 0.08)
    box(((PX0 + PX1) / 2, (PY0 + PY1) / 2, -0.03), (PX1 - PX0, PY1 - PY0, 0.06), floor_m, "Pharmacy floor")
    box(((PX0 + PX1) / 2, (PY0 + PY1) / 2, PH + 0.1), (PX1 - PX0, PY1 - PY0, 0.2), wall, "Pharmacy ceiling")
    box(((PX0 + PX1) / 2, (PY0 + PY1) / 2, PH + 3.5), (PX1 - PX0, PY1 - PY0, 6.6),
        toon("East house", (0.62, 0.52, 0.42), 0.08), "Pharmacy upper floors")
    for y in (PY0 - 0.1, PY1 + 0.1):
        box(((PX0 + PX1) / 2, y, PH / 2), (PX1 - PX0, 0.2, PH), wall, "Pharmacy side wall")
    # front (street) wall x = PX0: a door y 6.2..7.8 and a smashed shop window y 2.6..5.4
    fw = toon("Shop front", (0.3, 0.45, 0.4), 0.08)
    box((PX0, (PY0 + 2.6) / 2, PH / 2), (0.2, 2.6 - PY0, PH), fw, "Shop front")
    box((PX0, (5.4 + 6.2) / 2, PH / 2), (0.2, 0.8, PH), fw, "Shop front")
    box((PX0, (7.8 + PY1) / 2, PH / 2), (0.2, PY1 - 7.8, PH), fw, "Shop front")
    box((PX0, 4.0, 0.45), (0.2, 2.8, 0.9), fw, "Shop window sill")
    box((PX0, 4.0, PH - 0.35), (0.2, 2.8, 0.7), fw, "Shop window top")
    box((PX0, DOOR_Y, PH - 0.5), (0.2, 1.6, 1.0), fw, "Door top")
    shard = toon("Glass shard", (0.75, 0.85, 0.88), 0.3)
    for k in range(7):
        o = box((PX0, 2.7 + k * 0.38, 0.95 + 0.2 * (k % 3)), (0.03, 0.18, 0.25 + 0.12 * (k % 2)), shard, "Shard")
        o.rotation_euler = (D(25 * (k % 3) - 20), 0, 0)
        o = box((PX0 + 0.5 + rnd.uniform(0, 2), rnd.uniform(2.6, 5.5), 0.01), (0.12, 0.2, 0.01), shard, "Floor shard")
    # back wall with the back door y 9.1..10.1
    box((PX1, (PY0 + 9.1) / 2, PH / 2), (0.2, 9.1 - PY0, PH), wall, "Back wall")
    box((PX1, (10.1 + PY1) / 2, PH / 2), (0.2, PY1 - 10.1, PH), wall, "Back wall")
    box((PX1, 9.6, PH - 0.5), (0.2, 1.0, 1.0), wall, "Back door top")
    bhinge = empty("Pharmacy back door hinge", (PX1 + 0.03, 10.1, 0))
    parent_keep(box((PX1 + 0.03, 9.6, 1.15), (0.05, 0.98, 2.3), toon("Steel door", (0.3, 0.33, 0.35), 0.05),
                    "Pharmacy back door"), bhinge)
    bhinge.rotation_mode = "XYZ"
    # shelves (looted), the counter, a green cross shape on the wall (generic, no logo or name)
    shelf_m = toon("Shelf white", (0.9, 0.9, 0.88), 0.12)
    cols = [(0.9, 0.3, 0.3), (0.3, 0.5, 0.85), (0.95, 0.85, 0.3), (0.4, 0.75, 0.45), (0.95, 0.95, 0.95)]
    for y, face in ((PY1 - 0.35, -1), (PY0 + 0.35, 1)):
        box((479.5, y, 1.1), (8.0, 0.5, 2.2), shelf_m, "Shelf unit")
        for z in (0.45, 0.95, 1.45, 1.95):
            for k in range(14):
                if rnd.random() < 0.35:
                    continue
                box((475.9 + k * 0.52, y + face * 0.2, z + 0.12), (0.18, 0.12, 0.2), toon(f"Med box {k % 5}",
                                                                                     cols[k % 5], 0.2), "Med box")
    box((479.0, 4.4, 0.55), (4.0, 0.6, 1.1), toon("Counter", (0.45, 0.6, 0.62), 0.1), "Counter", bevel=0.03)
    box((479.0, 4.4, 1.12), (4.1, 0.7, 0.05), shelf_m, "Counter top")
    for k in range(40):                                # boxes and pills swept onto the floor
        c = cols[k % 5]
        o = box((rnd.uniform(475.2, 483.4), rnd.uniform(2.9, 11.2), 0.06), (0.18, 0.12, 0.1), toon(f"Med box {k % 5}",
                                                                                                  c, 0.2), "Floor box")
        o.rotation_euler = (0, 0, rnd.uniform(0, 3.14))
    gc = glow_mat("Cross sign", (0.2, 0.9, 0.35), 0.4)
    box((PX1 - 0.12, 6.5, 2.6), (0.04, 0.5, 0.16), gc, "Cross h")
    box((PX1 - 0.12, 6.5, 2.6), (0.04, 0.16, 0.5), gc, "Cross v")
    bpy.ops.object.light_add(type="AREA", location=(478.5, 7.0, PH - 0.1))
    a = no_cam(bpy.context.object)
    a.data.energy = 120
    a.data.size = 4.0
    a.data.color = (0.95, 0.9, 0.82)
    return bhinge


def lane_and_bridge(rnd):
    wallc = [(0.6, 0.5, 0.42), (0.52, 0.48, 0.44), (0.66, 0.58, 0.48)]
    box((LANE_X, 28, -0.05), (4, 46, 0.1), toon("Lane ground", (0.38, 0.36, 0.33), 0.06), "Lane ground")
    for k, y in enumerate(range(12, 46, 8)):
        box((491, y + 4, 4.5), (6, 8, 9), toon(f"Lane house {k % 3}", wallc[k % 3], 0.08), "Lane house")
    trash = toon("Trash bag", (0.08, 0.08, 0.09), 0.02)
    for k in range(8):
        ball((rnd.choice((484.6, 487.2)), rnd.uniform(14, 44), 0.22), rnd.uniform(0.2, 0.3), trash, "Trash bag",
             scale=(1.2, 1, 0.8), seg=10)
    # the river and the bridge
    box((480, 110, -7.5), (400, 130, 0.1), toon("River", (0.22, 0.3, 0.33), 0.12), "River")
    deck = toon("Bridge deck", (0.45, 0.44, 0.42), 0.08)
    box((486, BR_Y0 + 35, -0.3), (12, 76, 0.6), deck, "Bridge deck")
    box((486, BR_Y0 - 2.5, -0.06), (12, 5, 0.12), deck, "Bridge ramp")
    for x in (480.2, 491.8):
        box((x, BR_Y0 + 35, 0.55), (0.25, 76, 1.1), toon("Railing", (0.55, 0.55, 0.53), 0.1), "Bridge railing")
    for y in range(int(BR_Y0) + 6, int(BR_Y0) + 70, 14):
        box((486, y, -4.0), (5, 2, 7.5), deck, "Bridge pier")
    box((480, 175, 0), (400, 30, 1), toon("Far bank", (0.4, 0.42, 0.33), 0.08), "Far bank")
    for k in range(25):
        h = rnd.uniform(6, 20)
        box((rnd.uniform(400, 570), rnd.uniform(170, 200), h / 2), (rnd.uniform(8, 16), 10, h),
            toon(f"Far town {k % 3}", wallc[k % 3], 0.08), "Far town")
    # the checkpoint: sandbags, concrete blocks, a gap in the middle
    sand = toon("Sandbag", (0.62, 0.56, 0.42), 0.1)
    for x in [481.2 + 0.85 * k for k in range(12)]:
        if 485.2 < x < 487.0:
            continue
        for z in (0.2, 0.55, 0.9):
            box((x + (0.2 if z == 0.55 else 0), CHECK_Y, z), (0.8, 0.5, 0.34), sand, "Sandbag", bevel=0.08)
    conc = toon("Concrete block", (0.7, 0.7, 0.68), 0.1)
    for x in (482.5, 489.5):
        box((x, CHECK_Y - 6, 0.6), (2.2, 0.8, 1.2), conc, "Concrete block", bevel=0.05)
    smoke = toon("Smoke", (0.1, 0.095, 0.09), 0.02)
    return [plume(Vector((520.0, 190.0, 15.0)), 26, 80, smoke, rnd, 6.0),
            plume(Vector((430.0, 160.0, 8.0)), 22, 60, smoke, rnd, 5.0)]


# ================================================================== build
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, N
    scene.frame_step = 2
    rnd = random.Random(21)

    print("build: people", flush=True)
    arian, rez, father = make_arian(), make_rezaei(), make_father()
    soldiers = [make_soldier(i) for i in range(3)]
    arian_gun = rifle("Arian rifle", hunting=False)
    attach_rifle(arian, arian_gun, "low")
    rez_blood = rez.add(ball((0.11, 0.0, 0.62), 0.08, toon("Blood", (0.45, 0.02, 0.03), 0.05), "blood leg",
                             scale=(1.1, 1.3, 1.0)), rez.p["thighR"])
    belt = rez.add(rod((0.0, -0.1, 0.72), (0.0, 0.1, 0.72), 0.095, toon("Belt", (0.25, 0.15, 0.08), 0.05), "belt"),
                   rez.p["thighR"])
    ground_gun = rifle("Ground rifle", hunting=True)                 # my rifle once I've laid it down

    print("build: sets", flush=True)
    car_fire, street_plumes = street(rnd)
    back_hinge = pharmacy(rnd)
    far_plumes = lane_and_bridge(rnd)

    print("build: animation", flush=True)
    cam = make_camera(scene)
    cam.data.lens = 13
    arms = POVArms(cam)
    arms.reach = 1.15
    recolor("POV sleeve", (0.2, 0.22, 0.25))
    recolor("POV cuff", (0.14, 0.15, 0.17))
    pov_gun = rifle("POV rifle", hunting=True)
    parent_local(pov_gun["root"], cam)
    for o in pov_gun["parts"]:
        o.visible_shadow = False
    pov_box = box((0, 0, 0), (0.09, 0.05, 0.13), toon("Pill box", (0.95, 0.95, 0.97), 0.25), "POV pill box")
    parent_local(pov_box, cam)
    pov_belt = rod((-0.12, 0, 0), (0.12, 0, 0), 0.02, toon("Belt", (0.25, 0.15, 0.08), 0.05), "POV belt")
    parent_local(pov_belt, cam)
    pov_box.rotation_mode = pov_belt.rotation_mode = "XYZ"

    shots = []
    shake = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) for _ in range(N + 3)]
    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS
        place = "S" if t < CUT_P else ("P" if t < CUT_L else ("L" if t < CUT_B else "B"))
        for pl in (street_plumes if place in "SP" else far_plumes):
            animate_plume(pl, f, t)
        key_emit(car_fire, f, 20 * (0.75 + 0.25 * math.sin(t * 23) * math.sin(t * 7.3)))
        back_hinge.rotation_euler = (0, 0, D(-95) * seg(t, CUT_L - 1.2, CUT_L - 0.6))
        back_hinge.keyframe_insert("rotation_euler", frame=f)

        # ------------------------------------------------ Rezaei
        show([rez_blood], f, True)
        show([belt], f, t > T_BELT)
        if place == "S":                       # lying by the car, then dragged by us across the street
            u = seg(t, T_DRAG0, T_DRAG1)
            pos = Vector((465.1, 1.55, 0)).lerp(Vector((PX0 + 0.6, DOOR_Y - 0.4, 0)), u)
            rez.pose(f, t, pos, facing=lerp_yaw(180, 270, u), sit=1, seat_h=0.15, lean=0, worry=2.2, look=(0, 10),
                     reach=(lerp(40, 150, u), 0), reach2=(30, 20))
        elif place == "P":                     # sitting against the counter
            stand = seg(t, T_LIFT, T_LIFT + 1.0)
            pos = REZ_SIT.lerp(REZ_SIT + Vector((0.3, 0.6, 0)), stand)
            show_radio = win(t, at("rez2"), at("radio2", 1) + 0.4, 0.4)
            rez.pose(f, t, pos, facing=lerp_yaw(0, 270, stand), sit=1 - stand, seat_h=0.18, lean=0,
                     worry=2.0 + 0.5 * win(t, at("me3"), T_BELT + 0.6, 0.3), look=(0, 8 * (1 - stand)),
                     reach=(lerp(10, 70, show_radio), 5) if stand < 0.5 else (120, 30), reach2=(20, 15))
        else:                                  # limping on, an arm round Arian's shoulders
            if place == "L":
                keys = [(CUT_L, (LANE_X - 0.3, 11.5, 0)), (CUT_B, (LANE_X - 0.3, 36.0, 0))]
            else:
                keys = [(CUT_B, (485.4, BR_Y0 - 4.0, 0)), (T_STOP, (485.4, BR_Y0 + 2.0, 0))]
            pos = path(t, keys)
            mv, yw = moving(t, keys)
            rez.pose(f, t, pos, facing=yw if mv else 0, run=0.3 if mv else 0, run_rate=1.2, lean=-8, worry=2.0,
                     reach=(150, 35), reach2=(20, 10), crouch=0.1)

        # ------------------------------------------------ Arian
        if place == "S":
            keys = [(0, (468.3, 1.1, 0)), (T_DRAG0 + 0.3, (468.3, 1.1, 0)), (T_DRAG1, (PX0 + 1.6, DOOR_Y + 0.8, 0))]
            pos = path(t, keys)
            mv, yw = moving(t, keys)
            arian.pose(f, t, pos, facing=yw if mv else 0, run=0.9 if mv else 0, run_rate=2.2,
                       crouch=0.0 if mv else 0.55, worry=1.4, **ARMS_AIM)
            rifle_pose(arian, arian_gun, "aim", f, 0.0 if mv else 1.0)
        elif place == "P":
            aim_dad = win(t, at("arian3") - 0.3, T_LOWER, 0.25)
            hug = win(t, at("arian4") - 0.2, CUT_L - 1.5, 0.4)
            keys = [(CUT_P, ARIAN_P), (T_LIFT, ARIAN_P), (T_LIFT + 1.0, REZ_SIT + Vector((-0.4, 0.9, 0)))]
            pos = path(t, keys)
            kneel = win(t, at("arian2") - 0.4, at("me4") - 0.2, 0.4)
            if aim_dad > 0.01:
                fac = lerp_yaw(330, 90, aim_dad)
            elif hug > 0.01:
                fac = lerp_yaw(330, 40, hug)
            else:
                fac = 330
            arian.pose(f, t, pos, facing=fac, crouch=0.9 * kneel, worry=lerp(1.6, 0.4, max(aim_dad, hug)),
                       look=(0, -25 * kneel), reach=ARMS_AIM["reach"] if aim_dad > 0.5 else ARMS_LOW["reach"],
                       reach2=ARMS_AIM["reach2"] if aim_dad > 0.5 else ARMS_LOW["reach2"])
            if aim_dad > 0.01:
                rifle_pose(arian, arian_gun, "aim", f, aim_dad)
            else:
                rifle_pose(arian, arian_gun, "hug", f, hug)
        else:
            if place == "L":
                keys = [(CUT_L, (LANE_X + 0.3, 11.2, 0)), (CUT_B, (LANE_X + 0.3, 35.7, 0))]
            else:
                keys = [(CUT_B, (486.0, BR_Y0 - 4.3, 0)), (T_STOP, (486.0, BR_Y0 + 1.7, 0))]
            pos = path(t, keys)
            mv, yw = moving(t, keys)
            turn = win(t, at("arian6") - 0.3, at("me10", 1), 0.5)
            grip = seg(t, at("sol3") - 0.3, at("sol3") + 0.5)
            arian.pose(f, t, pos, facing=(yw if mv else lerp_yaw(lerp_yaw(0, 208, turn), 245, seg(t, at("n4") - 1.0, at("n4")))), run=0.3 if mv else 0, run_rate=1.2,
                       worry=lerp(1.5, 2.3, turn), look=(0, 0), reach=(55, -14), reach2=(55, 28))
            rifle_pose(arian, arian_gun, "hug", f, lerp(0.4, 1.0, grip))
        show(arian_gun["parts"][:-1], f, True)
        show([arian_gun["flash"]], f, False)

        # ------------------------------------------------ the father
        if place == "P" and T_IN - 0.2 < t < T_OUT1 + 0.2:
            keys = [(T_IN, (PX0 - 0.6, DOOR_Y, 0)), (T_IN + 1.2, (PX0 + 1.0, DOOR_Y + 0.1, 0)),
                    (T_GIVE0, (PX0 + 1.5, DOOR_Y, 0)), (T_OUT0, (PX0 + 1.5, DOOR_Y, 0)),
                    (T_OUT1, (PX0 - 2.0, DOOR_Y - 0.5, 0))]
            pos = path(t, keys)
            mv, yw = moving(t, keys)
            hands_up = win(t, at("arian3"), T_LOWER + 0.4, 0.3)
            take = seg(t, T_GIVE1 - 0.3, T_GIVE1)
            father.pose(f, t, pos, facing=yw if mv else 270, run=0.35 if mv else 0, run_rate=1.4, worry=2.2,
                        look=(0, -5), wave=0.0,
                        reach=(160, -20) if hands_up > 0.5 else ((70, -5) if t > T_GIVE0 else None),
                        reach2=(160, 20) if hands_up > 0.5 else None)
            show([father.box], f, take > 0.5)
        else:
            father.pose(f, t, AWAY, facing=0, talk=False)
            show([father.box], f, False)

        # ------------------------------------------------ soldiers
        for i, (p, g) in enumerate(soldiers):
            if place == "B":
                pos = Vector((483.4 + 2.6 * i, CHECK_Y + 1.2, 0))
                ready = seg(t, at("sol1") - 0.6, at("sol1"))
                p.pose(f, t, pos, facing=180, worry=1.0, crouch=0.0, look=(0, -3),
                       reach=(lerp(50, 84, ready), -12), reach2=(lerp(55, 80, ready), 30))
                rifle_pose(p, g, "aim", f, ready)
            else:
                p.pose(f, t, AWAY, facing=0, talk=False)
            show([g["flash"]], f, False)

        # ------------------------------------------------ the camera (my eyes)
        if place == "S":
            keys = [(0, Vector((466.6, 1.1, 0.95))), (T_DRAG0, Vector((466.6, 1.1, 0.95))), (T_DRAG0 + 0.5, Vector((467.2, 1.6, 1.5))),
                    (T_DRAG1, Vector((PX0 + 1.8, DOOR_Y - 0.8, 1.45)))]
            pos = path(t, keys)
            tg = [(-1, at("arian1"), arian.p["root"].location + Vector((0, 0, 0.9))),
                  (at("arian1"), at("rez1") - 0.2, Vector((468.0, 30.0, 1.5))),
                  (at("rez1") - 0.2, at("me2") - 0.1, rez.p["root"].location + Vector((0, 0, 0.5))),
                  (at("me2") - 0.1, T_DRAG0 + 0.5, Vector((PX0, DOOR_Y, 1.2))),
                  (T_DRAG0 + 0.5, CUT_P + 1, Vector((PX0, DOOR_Y, 1.3)))]
        elif place == "P":
            stand = seg(t, T_LIFT, T_LIFT + 1.0)
            keys = [(CUT_P, Vector((477.0, DOOR_Y + 0.4, 1.6))), (at("arian2") - 0.6, CAM_KNEEL),
                    (T_IN, CAM_KNEEL), (T_IN + 1.0, CAM_KNEEL + Vector((0, 0, 0.5))),
                    (T_LIFT, CAM_KNEEL + Vector((0, 0, 0.5))), (CUT_L, Vector((PX1 - 0.6, 9.6, 1.6)))]
            pos = path(t, keys)
            rez_face = rez.p["root"].location + Vector((0, 0, 0.95))
            leg = REZ_SIT + Vector((0.12, 0.75, 0.25))
            dad = father.p["root"].location + Vector((0, 0, 1.5))
            ar = arian.p["root"].location + Vector((0, 0, 1.1 + 0.3 * (t > at("me4"))))
            tg = [(-1, at("arian2") - 0.4, Vector((483.0, 11.0, 1.2))),
                  (at("arian2") - 0.4, at("arian2", 1), ar),
                  (at("arian2", 1), T_BELT + 0.6, leg),
                  (T_BELT + 0.6, at("rez2", 1), rez_face),
                  (at("rez2", 1), at("radio2", 1) + 0.3, rez.hand_world("R") if False else rez_face + Vector((0.15, 0.4, -0.35))),
                  (at("radio2", 1) + 0.3, at("arian3") - 0.1, Vector((PX0, DOOR_Y, 1.5))),
                  (at("arian3") - 0.1, at("arian3", 1) + 0.2, ar),
                  (at("arian3", 1) + 0.2, at("me5") - 0.1, dad),
                  (at("me5") - 0.1, T_LOWER + 0.4, ar),
                  (T_LOWER + 0.4, T_OUT0 + 0.3, dad + Vector((0, 0, -0.15))),
                  (T_OUT0 + 0.3, at("me7") - 0.2, Vector((PX0 - 3, DOOR_Y - 0.5, 1.4))),
                  (at("me7") - 0.2, at("me8"), ar),
                  (at("me8"), at("arian4") - 0.2, pos + Vector((0.3, -0.4, -0.9))),
                  (at("arian4") - 0.2, at("rez3") - 0.2, ar),
                  (at("rez3") - 0.2, T_LIFT, rez_face),
                  (T_LIFT, CUT_L + 1, Vector((PX1 + 2, 9.6, 1.5)))]
        elif place == "L":
            keys = [(CUT_L, Vector((LANE_X, 9.8, 1.62))), (CUT_B, Vector((LANE_X, 33.8, 1.62)))]
            pos = path(t, keys)
            pos.z += 0.04 * abs(math.sin(t * 7))
            tg = [(-1, CUT_B + 1, Vector((LANE_X, 60.0, 1.8)))]
        else:
            keys = [(CUT_B, Vector((486.7, BR_Y0 - 6.0, 1.62))), (T_STOP, Vector((486.7, BR_Y0 + 0.4, 1.62)))]
            pos = path(t, keys)
            pos.z += 0.04 * abs(math.sin(t * 7)) * (t < T_STOP)
            crouch = win(t, T_DROP0, T_DROP1, 0.4)
            pos.z -= 0.75 * crouch
            ar = arian.p["root"].location + Vector((0, 0, 1.25))
            sol = soldiers[0][0].p["root"].location + Vector((0, 0, 1.5))
            hands = arian.p["root"].location + Vector((0.1, 0.3, 1.05))
            tg = [(-1, at("sol1") - 0.3, Vector((486.0, CHECK_Y, 1.3))),
                  (at("sol1") - 0.3, at("sol2", 1), sol + Vector((-2.6, 0, -0.3))),
                  (at("sol2", 1), T_DROP0, sol + Vector((-2.6, 0, -0.5))),
                  (T_DROP0, T_DROP1 + 0.3, pos + Vector((0.2, 1.2, -1.4))),
                  (T_DROP1 + 0.3, at("arian6") - 0.3, sol + Vector((-2.6, 0, -0.4))),
                  (at("arian6") - 0.3, at("me10", 1) + 0.2, ar),
                  (at("me10", 1) + 0.2, at("sol3", 1) + 0.2, soldiers[1][0].p["root"].location + Vector((0, 0, 1.5))),
                  (at("sol3", 1) + 0.2, END + 2, hands)]
        yaw, pitch = 0.0, 0.0
        for j, (a, b, tgt) in enumerate(tg):
            k = 1.0 if j == 0 else win(t, a, b, 0.45)
            if k <= 0:
                continue
            y_, p_ = look(pos, tgt)
            yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
        amp = 0.08 + 0.35 * (place == "S") + 0.3 * win(t, T_DRAG0, T_DRAG1, 0.2) + 0.15 * (place == "L")
        sx_, sy_, sz_ = shake[f]
        lens = 13
        if place == "B":
            lens = 13 + 22 * win(t, T_ZOOM, at("sol3", 1) + 0.2, 0.6) + 26 * seg(t, at("n4") - 0.4, END)
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
        cam.location = pos
        cam.rotation_euler = (D(90 + pitch + sx_ * amp), D(sy_ * amp * 0.6), D(yaw + sz_ * amp))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)

        # ------------------------------------------------ my hands
        gun_on = not (place == "P" and (win(t, at("me3") - 0.3, T_BELT + 0.4, 0.2) > 0.5 or
                                        win(t, T_GIVE0, T_GIVE1, 0.2) > 0.5 or t > T_LIFT - 0.4)) \
            and not (place == "B" and t > T_DROP1 - 0.1) and place != "L"
        dropping = win(t, T_DROP0, T_DROP1, 0.2) if place == "B" else 0.0
        show(pov_gun["parts"][:-1], f, gun_on)
        show([pov_gun["flash"]], f, False)
        show(ground_gun["parts"][:-1], f, place == "B" and t > T_DROP1 - 0.1)
        show([ground_gun["flash"]], f, False)
        if place == "B":
            ground_gun["root"].location = (486.9, BR_Y0 + 1.4, 0.04)
            ground_gun["root"].rotation_euler = (0, D(90), D(-80))
            ground_gun["root"].keyframe_insert("location", frame=f)
            ground_gun["root"].keyframe_insert("rotation_euler", frame=f)
        g = pov_gun["root"]
        loc, rot = (0.17, -0.3, -0.42), (-16, 14, -8)
        if place == "S" and t < T_DRAG0:
            loc, rot = (0.12, -0.24, -0.4), (-4, 8, -4)
        if dropping > 0:
            loc = (0.12, -0.5, -0.6)
            rot = (-60, 20, -10)
        g.location = loc
        g.rotation_euler = (D(-90 + rot[0]), D(rot[1]), D(rot[2]))
        g.keyframe_insert("location", frame=f)
        g.keyframe_insert("rotation_euler", frame=f)
        M = Matrix.Translation(g.location) @ g.rotation_euler.to_matrix().to_4x4()
        grip, fore = M @ Vector((0.0, -0.05, -0.1)), M @ Vector((0.0, 0.36, -0.05))
        belt_on = place == "P" and win(t, at("me3") - 0.3, T_BELT + 0.4, 0.2) > 0.5
        box_on = place == "P" and win(t, T_GIVE0, T_GIVE1, 0.2) > 0.5
        show([pov_belt], f, belt_on)
        show([pov_box], f, box_on)
        pull = seg(t, at("me3", 1) - 0.2, T_BELT)
        pov_belt.location = (0.0, -0.42, -0.55)
        pov_belt.rotation_euler = (0, D(90), 0)
        pov_box.location = (0.08, -0.12 + 0.05 * seg(t, T_GIVE0, at("me6", 1)), -0.55 - 0.15 * seg(t, T_GIVE0, at("me6", 1)))
        pov_box.rotation_euler = (D(70), 0, D(10))
        for o in (pov_belt, pov_box):
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
        hands_up = place == "B" and t > T_DROP1 + 0.2
        if gun_on:
            arms.set(f, "R", grip)
            arms.set(f, "L", fore)
        elif belt_on:
            arms.set(f, "L", (-0.14 - 0.08 * pull, -0.42, -0.55))
            arms.set(f, "R", (0.14 + 0.08 * pull, -0.42, -0.55))
        elif box_on:
            arms.set(f, "R", Vector(pov_box.location) + Vector((0.0, -0.06, 0.04)))
            arms.set(f, "L", (-0.3, -0.62, -0.42))
        elif hands_up:
            arms.set(f, "R", (0.46, 0.02, -0.36))
            arms.set(f, "L", (-0.46, 0.02, -0.36))
        elif place == "L" or (place == "P" and t > T_LIFT - 0.4):
            arms.set(f, "L", (-0.35, -0.2, -0.55))                    # supporting Rezaei
            arms.set(f, "R", (0.3, -0.62, -0.42))
        else:
            arms.set(f, "R", (0.3, -0.62, -0.42))
            arms.set(f, "L", (-0.3, -0.62, -0.42))

        # gunfire far down the street while we are out there (sound only + distant flashes are off-screen)
        if place in "S" and (f // 2) % 7 == 0:
            shots.append((round(t, 3), "far", 467.0, 30.0, 1.5))

    # ---------------- noon light through smoke
    bpy.ops.object.light_add(type="SUN", rotation=(D(35), D(10), D(-35)))
    sun = bpy.context.object
    sun.data.angle = D(8)
    sun.data.color = (1.0, 0.86, 0.68)
    sun.data.energy = 3.0
    HAZE = (0.6, 0.53, 0.46)
    setup_render(scene, samples=int(os.environ.get("SAMPLES", "12")), res=(540, 960), sky=HAZE, sky_strength=0.9)
    scene.cycles.max_bounces = 3
    scene.cycles.transparent_max_bounces = 16
    fog_m = bpy.data.materials.new("Haze veil")
    fog_m.use_nodes = True
    nt = fog_m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mxs = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(tr.outputs[0], mxs.inputs[1])
    nt.links.new(em.outputs[0], mxs.inputs[2])
    nt.links.new(mxs.outputs[0], out.inputs["Surface"])
    mxs.inputs[0].default_value = 0.07
    em.inputs["Color"].default_value = (*HAZE, 1)
    em.inputs["Strength"].default_value = 0.8
    for k in range(10):
        d = 12.0 + k * 14.0
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -d))
        v = bpy.context.object
        v.scale = (d * 2.2, d * 3.6, 1)
        v.name = "Haze veil"
        v.data.materials.append(fog_m)
        v.visible_shadow = False
        v.visible_diffuse = False
        v.visible_glossy = False
        parent_local(v, cam)
    with open(os.path.join(HERE, "shots.json"), "w") as fh:
        json.dump(dict(shots=shots, drag=[T_DRAG0, T_DRAG1], cut_p=CUT_P, belt=T_BELT, radio=T_RADIO, father_in=T_IN,
                       lower=T_LOWER, give=[T_GIVE0, T_GIVE1], father_out=[T_OUT0, T_OUT1], lift=T_LIFT, cut_l=CUT_L,
                       cut_b=CUT_B, stop=T_STOP, drop=[T_DROP0, T_DROP1], zoom=T_ZOOM), fh, indent=1)
    scene.frame_set(1)
    return scene


if __name__ == "__main__":
    sc = build()
    if arg("--save"):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "scene.blend"))
    if arg("--still"):
        os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
        for fr_ in str(arg("--still")).split(","):
            sc.frame_set(int(fr_))
            sc.render.filepath = os.path.join(HERE, "test", f"s_{int(fr_):04d}.png")
            bpy.ops.render.render(write_still=True)
