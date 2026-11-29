"""«پرواز ۴۱۷» · 14.0–38.0 s · the beach (POV = Mohammad, still strapped in his seat on the sand).

    ../cast/bpy.sh flight417/beach.py still 365,457,565,673,865
Beats
  b1 14.0–17.5  eyes open (black, blinks, blur): sea, a burning piece of the fuselage, Sara kneeling at his seat
  b2 17.5–22.0  Sara pulls at his jammed seat belt: «آروم باش… تکون نخور. کمربندت گیر کرده.» — it snaps open
  b3 22.0–26.0  his phone: «بدون آنتن», Friday 14:07
  b4 26.0–32.5  Mr Kazemi standing: «نرو تو جنگل… دفعه‌ی قبل اشتباه ما همین بود.» — points at the jungle
  b5 32.5–38.0  the rocks at the jungle edge: dark figures standing there, watching
Layout (yaw 0 = +Y): sea from y ≈ 7, burning fuselage section front-left, jungle on +X, rocks with figures at (9, 8.5).
"""
import bpy, bmesh, os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import f417 as F
from mathutils import Vector

sc = F.reset()
F0, F1 = F.T(14.0), F.T(38.0) - 1
sc.frame_start, sc.frame_end = F0, F1
bg = F.world_hdri("fish_hoek_beach", strength=0.7, rot=0, sky_only=True)

import cast, mocap, perform as A

rnd = random.Random(417)
# ---------------------------------------------------------------- materials
M_SAND = F.noise_bump(F.mat("Sand", (0.78, 0.69, 0.53), rough=0.95), scale=60, strength=0.35)
M_WET = F.noise_bump(F.mat("Wet_sand", (0.45, 0.38, 0.28), rough=0.35), scale=40, strength=0.2)
M_SEA = F.noise_bump(F.mat("Sea", (0.04, 0.22, 0.26), rough=0.05), scale=1.5, strength=0.35, detail=6)
M_FOAM = F.noise_bump(F.mat("Foam", (0.92, 0.94, 0.95), rough=0.6), scale=8, strength=0.3)
M_HULL = F.grime(F.mat("Hull", (0.82, 0.83, 0.85), rough=0.4, metal=0.35), (0.03, 0.025, 0.02), scale=1.5, amount=0.9)
M_HULL_IN = F.grime(F.mat("Hull_in", (0.7, 0.69, 0.66), rough=0.6), (0.04, 0.03, 0.025), scale=2.0, amount=0.8)
M_SEAT = F.grime(F.noise_bump(F.mat("Seat_fabric", (0.08, 0.13, 0.3), rough=0.9), scale=90, strength=0.2),
                 (0.03, 0.03, 0.03), scale=3, amount=0.4)
M_SEAT_HEAD = F.grime(F.mat("Seat_headrest", (0.82, 0.82, 0.8), rough=0.8), (0.1, 0.08, 0.06), scale=4, amount=0.5)
M_FRAME = F.mat("Seat_frame", (0.25, 0.26, 0.28), rough=0.4, metal=0.6)
M_BELT = F.mat("Seatbelt", (0.16, 0.16, 0.18), rough=0.7)
M_BUCKLE = F.mat("Buckle", (0.7, 0.7, 0.72), rough=0.25, metal=1.0)
M_BAG = [F.mat("Bag_a", (0.12, 0.12, 0.13), rough=0.5), F.mat("Bag_b", (0.35, 0.08, 0.07), rough=0.45),
         F.mat("Bag_c", (0.2, 0.25, 0.3), rough=0.5)]
M_FIRE = F.fire_volume("Wreck_fire", strength=20.0, density=14.0, scale=1.6, flow=(0, 0, 1.6), stretch=(1.0, 1.0, 0.35))
M_SMOKE = F.smoke_mat("Wreck_smoke", density=1.2, color=(0.04, 0.04, 0.04), scale=0.9, rise=1.2)

# ---------------------------------------------------------------- ground, sea
F.plane((0, -40, 0), (300, 100), M_SAND, name="Sand")
F.plane((0, 5.8, 0.004), (300, 2.4), M_WET, name="WetSand")
sea = F.plane((0, 157, 0.03), (300, 300), M_SEA, name="Sea")
for i, y in enumerate((7.0, 7.9)):            # two lines of foam sliding in and out
    fo = F.plane((0, y, 0.035), (300, 0.35 - 0.12 * i), M_FOAM, name="Foam")
    for t in range(0, 26, 2):
        fo.location.y = y + 0.45 * math.sin((t + i * 1.3) * 0.9)
        fo.keyframe_insert("location", index=1, frame=F0 + int(t * F.FPS))
# sea texture drifts (waves moving)
for m in (M_SEA,):
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    nz = [n for n in nt.nodes if n.type == "TEX_NOISE"]
    if nz:
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz[0].inputs["Vector"])
        mp.inputs["Location"].default_value = (0, 0, 0); mp.inputs["Location"].keyframe_insert("default_value", frame=F0)
        mp.inputs["Location"].default_value = (0.6, -2.0, 0); mp.inputs["Location"].keyframe_insert("default_value", frame=F1)

# ---------------------------------------------------------------- sun: low, behind the rocks on the right
sun = F.light("SUN", (0, 0, 20), 3.2, (1.0, 0.92, 0.8), name="Sun")
sun.data.angle = math.radians(1.5)
sdir = Vector((-0.55, -0.62, -0.42)).normalized()          # light travels from +X+Y (over the rocks) toward us
sun.rotation_euler = sdir.to_track_quat("-Z", "Y").to_euler()

# ---------------------------------------------------------------- the burning fuselage section (front-left)
R = 1.95
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=R, radius2=R, depth=6.5)
for v in bm.verts:                                       # torn, uneven front edge
    if v.co.z > 3.0:
        v.co.z -= rnd.uniform(0.0, 1.1)
me_h = bpy.data.meshes.new("Wreck"); bm.to_mesh(me_h); bm.free()
hull = bpy.data.objects.new("Wreck", me_h); sc.collection.objects.link(hull)
hull.data.materials.append(M_HULL)
sol = hull.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.1
hull.rotation_euler = (math.radians(90), math.radians(8), math.radians(62))
hull.location = (-7.2, 6.0, 1.0)                         # half sunk into the sand
for (x, y, z, sx, sy, sz) in ((-4.6, 4.7, 1.3, 2.6, 2.6, 2.4), (-5.6, 5.2, 2.6, 2.0, 2.0, 1.6), (-9.3, 7.0, 1.1, 2.2, 2.2, 2.0)):
    F.box((x, y, z), (sx, sy, sz), M_FIRE, name="WreckFire")
smk = F.box((-6.0, 6.2, 9.0), (5.0, 5.0, 16.0), M_SMOKE, name="WreckSmoke")
fl = F.light("POINT", (-4.8, 4.6, 1.5), 900.0, (1.0, 0.45, 0.15), size=1.2, name="L_fire")
for f in range(F0, F1 + 1, 3):                            # fire flicker on everything around
    fl.data.energy = 900.0 * (0.75 + 0.25 * math.sin(f * 1.7) * math.sin(f * 0.53 + 1.0))
    fl.data.keyframe_insert("energy", frame=f)

# scattered debris: seats, bags, a life jacket, panels
SEATS = []


def seat(x, y, rot=0.0, tilt=0.0, z=0.0):
    """One seat; local +Y forward. Returns the parent empty."""
    e = bpy.data.objects.new("SeatGrp", None); sc.collection.objects.link(e)
    parts = [F.box((0, 0.02, 0.4), (0.46, 0.48, 0.14), M_SEAT, name="SeatCushion", bevel=0.04),
             F.box((0, -0.27, 0.8), (0.46, 0.12, 0.82), M_SEAT, name="SeatBack", rot=(-8, 0, 0), bevel=0.04),
             F.box((0, -0.25, 1.02), (0.4, 0.13, 0.2), M_SEAT_HEAD, name="SeatHead", rot=(-8, 0, 0), bevel=0.03),
             F.box((0, -0.2, 0.15), (0.4, 0.4, 0.04), M_FRAME, name="SeatFrame"),
             F.box((0.255, -0.02, 0.6), (0.05, 0.42, 0.05), M_FRAME, name="Armrest", bevel=0.015),
             F.box((-0.255, -0.02, 0.6), (0.05, 0.42, 0.05), M_FRAME, name="Armrest", bevel=0.015)]
    for p in parts:
        p.parent = e
    e.location = (x, y, z)
    e.rotation_euler = (math.radians(tilt), 0, math.radians(rot))
    SEATS.append(e)
    return e


# his row (three seats, half sunk, tilted a little); he sits in the middle one
for dx in (-0.53, 0.0, 0.53):
    seat(dx, 0.0, rot=0.0, tilt=0.0, z=-0.07)
SEAT_Z = 0.4
seat(-3.2, 3.4, rot=40, tilt=70, z=0.25)                  # seats thrown on the sand
seat(2.6, 4.2, rot=-120, tilt=-15, z=-0.1)
seat(-2.2, -2.6, rot=160, tilt=85, z=0.25)
for i, (x, y, r) in enumerate(((1.4, 2.6, 20), (-2.6, 1.2, -35), (3.6, 1.0, 70), (-4.0, -1.0, 10), (2.2, 6.2, 45))):
    b = F.box((x, y, 0.16), (0.42, 0.25, 0.6), M_BAG[i % 3], name="Bag", rot=(rnd.uniform(-80, 80), 90, r), bevel=0.04)
F.place("life_jacket", (0.9, 1.1, 0.0), rot_z=60, scale=1.0)
for i in range(6):
    F.box((rnd.uniform(-6, 5), rnd.uniform(1.5, 6.5), 0.04), (rnd.uniform(0.4, 1.4), rnd.uniform(0.3, 1.0), 0.03),
          M_HULL, name="Panel", rot=(rnd.uniform(-8, 8), rnd.uniform(-8, 8), rnd.uniform(0, 180)))

# ---------------------------------------------------------------- jungle on +X, rocks with the figures
TREES = ["island_tree_01", "island_tree_02", "island_tree_03", "pachira_aquatica_01"]
UNDER = ["fern_02", "shrub_02", "shrub_04", "calathea_orbifolia_01", "anthurium_botany_01"]
for i in range(46):
    x = rnd.uniform(8.0, 34.0); y = rnd.uniform(-30.0, 1.5 + (x - 8.0) * 0.5)
    F.place(rnd.choice(TREES), (x, y, 0.0), rot_z=rnd.uniform(0, 360), scale=rnd.uniform(2.2, 3.4))
for i in range(70):
    x = rnd.uniform(6.6, 16.0); y = rnd.uniform(-26.0, 4.0)
    F.place(rnd.choice(UNDER), (x, y, 0.0), rot_z=rnd.uniform(0, 360), scale=rnd.uniform(1.0, 2.2))
ROCK = (8.0, 7.6)
M_ROCK = F.grime(F.noise_bump(F.mat("Rock", (0.33, 0.31, 0.29), rough=0.9), scale=8, strength=0.6), (0.12, 0.13, 0.1), scale=2, amount=0.6)
F.rock((ROCK[0], ROCK[1], 0.2), (4.2, 3.4, 3.6), M_ROCK, seed=1, name="RockMain")
F.rock((ROCK[0] + 2.6, ROCK[1] + 1.2, 0.0), (3.0, 2.6, 2.2), M_ROCK, seed=2, name="RockB")
F.rock((ROCK[0] - 1.8, ROCK[1] + 1.6, -0.2), (2.4, 2.0, 1.6), M_ROCK, seed=3, name="RockC")
F.rock((ROCK[0] + 1.0, ROCK[1] + 3.4, -0.3), (3.4, 2.6, 2.0), M_ROCK, seed=4, name="RockD")
for i in range(5):
    rx, ry = rnd.uniform(-5, 7), rnd.uniform(-3, 6)
    if abs(rx) < 2.5 and -1.5 < ry < 3.0:          # never in his lap / under Sara
        rx += 4.0
    F.place("sand_rocks_small_01", (rx, ry, 0.0), rot_z=rnd.uniform(0, 360), scale=rnd.uniform(0.6, 1.4))
bpy.context.view_layer.update()

# ---------------------------------------------------------------- people
sit = mocap.load(os.path.join(F.MOCAP, "sitting_idle.fbx"))
kneel = mocap.load(os.path.join(F.MOCAP, "kneeling_idle.fbx"))
idle = mocap.load(os.path.join(F.MOCAP, "breathing_idle.fbx"))
point = mocap.load(os.path.join(F.MOCAP, "pointing.fbx"))

for m in bpy.data.materials:            # spawning the cast purges unused materials
    m.use_fake_user = True
me = cast.spawn("me")
F.seat_on(me, sit, 0.0, 0.0, SEAT_Z, F0, F1, facing=0)
sara = F.spawn_sara()
mocap.apply(sara, kneel, start=F0, length=F1 - F0 + 1, offset=(0.0, 0.8, 0), facing=180, in_place=True, loop=True)
kaz = cast.spawn("kazemi")
KAZ = (-1.4, 2.0)
KF = -145
mocap.apply(kaz, idle, start=F0, length=F.T(30.0) - F0, offset=(*KAZ, 0), facing=KF, in_place=True, loop=True, src_from=1.0)
mocap.apply(kaz, point, start=F.T(30.0), length=F1 - F.T(30.0) + 1, offset=(*KAZ, 0), facing=KF, in_place=True,
            loop=False, blend=8)

# the figures on the rocks: three people, all black (backlit), standing still
sc.frame_set(F0)
dg = bpy.context.evaluated_depsgraph_get()
SIL = []
M_SIL = None
for i, (dx, dy) in enumerate(((-0.7, 0.1), (0.4, 0.3), (2.4, 1.2))):
    x, y = ROCK[0] + dx, ROCK[1] + dy
    hit = sc.ray_cast(dg, Vector((x, y, 6.0)), Vector((0, 0, -1)))
    z = hit[1].z if hit[0] else 1.5
    p = cast.spawn_extra("passerby", 10 + i)
    M_SIL = M_SIL or F.mat("Silhouette", (0.02, 0.02, 0.02), rough=0.9)
    mocap.apply(p, idle, start=F0, length=F1 - F0 + 1, offset=(x, y, z), facing=131 + i * 6, in_place=True, loop=True,
                src_from=i * 1.3)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(p.body.name):
            o.data.materials.clear(); o.data.materials.append(M_SIL)
            o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = M_SIL
    SIL.append(p)
    print("figure", i, round(z, 2))

# the eye (POV) and his own head hidden
sc.frame_set(F0)
EYE = F.eye_of(me)
F.hide_own_head(me, EYE)
print("EYE", tuple(round(v, 3) for v in EYE))
sc.frame_set(F0)
pel = me.rig.matrix_world @ me.rig.pose.bones["pelvis"].head
BUCKLE = pel + Vector((0, 0.17, 0.05))

# seat belt: two halves from the hips to the buckle; the right half flips open at 20.8 s
belt = []
for side in (-1, 1):
    hinge = bpy.data.objects.new(f"BeltHinge{side}", None); sc.collection.objects.link(hinge)
    hinge.location = (BUCKLE.x + side * 0.23, BUCKLE.y - 0.12, BUCKLE.z - 0.04)
    d = BUCKLE - hinge.location
    s = F.box(hinge.location + d / 2, (d.length, 0.045, 0.006), M_BELT, name="Belt")
    s.rotation_euler = (0, math.atan2(-d.z, abs(d.x)) * side, math.atan2(d.y, abs(d.x)) * side)
    s.parent = hinge; s.matrix_parent_inverse = hinge.matrix_world.inverted()
    belt.append(hinge)
bk = F.box(BUCKLE, (0.07, 0.05, 0.012), M_BUCKLE, name="Buckle", bevel=0.004)
bk.parent = belt[1]; bk.matrix_parent_inverse = belt[1].matrix_world.inverted()
h = belt[1]
for t, r in ((21.0, 0.0), (21.2, 70.0), (21.45, 55.0), (21.65, 62.0)):
    h.rotation_euler = (math.radians(r * 0.3), math.radians(r), 0); h.keyframe_insert("rotation_euler", frame=F.T(t))

# Sara's hands on the buckle, tugging; she lets go when it opens
def tug(t, side):
    j = 0.02 * math.sin(t * 13.0 + (0 if side == "l" else 1.7))
    return BUCKLE + Vector((0.07 if side == "l" else -0.07, 0.05 + j, 0.03 + j))


for side in ("l", "r"):
    keys = [(F.T(t), tug(t, side)) for t in [14.4 + k * 0.25 for k in range(26)]]
    keys += [(F.T(21.3), None)]
    A.hand(sara, side, keys, ease=6)

# faces, looks
A.look(sara, F.T(14.2), F.T(17.6), lambda f: BUCKLE, weight=0.6)
A.look(sara, F.T(18.0), F.T(25.8), lambda f: EYE, weight=0.75)
A.look(sara, F.T(26.3), F1, lambda f: Vector((KAZ[0], KAZ[1], 1.65)), weight=0.6)
A.look(kaz, F.T(26.0), F.T(30.2), lambda f: EYE, weight=0.8)
A.face(sara, F0, F1, lambda f, t: dict(worry=1.4, talking=(17.8 <= t <= 21.15) or (21.3 <= t <= 22.1)))
A.face(kaz, F0, F1, lambda f, t: dict(worry=1.6, talking=(26.9 <= t <= 29.61) or (30.0 <= t <= 32.35)))
A.face(me, F0, F1, lambda f, t: dict(worry=1.6, talking=(23.0 <= t <= 26.67) or (33.4 <= t <= 34.38)))

# ---------------------------------------------------------------- the phone in his right hand (22.0–26.0)
ph = F.box((0, 0, 0), (0.072, 0.155, 0.008), F.mat("Phone_body", (0.05, 0.05, 0.06), rough=0.3, metal=0.5), name="Phone", bevel=0.006)
scr = F.plane((0, 0, 0.0045), (0.066, 0.146), F.image_mat("Phone_screen", os.path.join(F.HERE, "tex", "phone.png"), emit=1.6), name="PhoneScreen")
scr.parent = ph
ph.rotation_mode = "XYZ"
LOW = EYE + Vector((0.12, 0.25, -0.75))
HELD = EYE + Vector((0.03, 0.3, -0.3))
for t, p, tilt in ((14.0, LOW, 20), (21.7, LOW, 20), (22.3, HELD, 55), (26.6, HELD + Vector((0, 0.01, 0.01)), 57), (26.95, LOW, 20)):
    ph.location = p; ph.rotation_euler = (math.radians(tilt), 0, 0)
    ph.keyframe_insert("location", frame=F.T(t)); ph.keyframe_insert("rotation_euler", frame=F.T(t))
for t, hd in ((14.0, True), (21.6, True), (21.7, False), (27.0, False), (27.1, True)):   # phone only while held
    for o in (ph, scr):
        o.hide_render = hd; o.keyframe_insert("hide_render", frame=F.T(t))
A.hand(me, "r", [(F.T(21.8), None), (F.T(22.3), HELD + Vector((0.02, -0.07, -0.05))), (F.T(26.6), HELD + Vector((0.02, -0.06, -0.04))),
                 (F.T(26.95), None)], ease=6)

# ---------------------------------------------------------------- POV camera
cam = F.POV("POV_beach", lens=22)
keys = [
    (14.0, 0, -14), (15.5, -6, -10), (16.5, 4, -16), (17.5, 0, -22),          # b1 wake
    (18.0, 0, -64), (19.5, 3, -62), (20.4, 0, -40), (21.2, 0, -14),           # b2 belt, then her face
    (22.3, 2, -42), (26.5, 0, -44),                                           # b3 phone
    (27.1, 32, -3), (29.8, 35, -1), (30.8, 30, 0), (31.8, 6, 1),               # b4 Kazemi points
    (32.8, -40, 4), (34.0, -46, 6), (38.0, -47, 6),                           # b5 the rocks
]
for t, yaw, pitch in keys:
    cam.key(F.T(t), EYE, yaw, pitch)
cam.shake(F0, F1, amp_deg=0.7, freq=1.0, seed=5, pos=0.3)
cd = cam.cam.data
cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.0
for t, d in ((14.0, 0.12), (15.8, 0.25), (16.8, 0.85), (21.8, 0.85), (22.3, 0.36), (26.6, 0.36), (27.0, 2.6),
             (32.4, 2.6), (33.2, 12.5), (38.0, 12.5)):
    cd.dof.focus_distance = d; cd.dof.keyframe_insert("focus_distance", frame=F.T(t))
for t, ln in ((14.0, 22), (34.0, 22), (38.0, 40)):                       # slow push on the figures
    cd.lens = ln; cd.keyframe_insert("lens", frame=F.T(t))
vs = sc.view_settings
for t, e in ((14.0, -10.0), (14.5, -10.0), (14.9, -2.5), (15.1, -7.0), (15.35, -1.2), (15.6, -5.0), (15.9, -0.3), (16.3, 0.0)):
    vs.exposure = e; vs.keyframe_insert("exposure", frame=F.T(t))

SHOTS = [F.T(15.2), F.T(19.0), F.T(23.5), F.T(28.0), F.T(36.0)]
for nm in filter(None, os.environ.get("HIDE", "").split(",")):
    for o in bpy.data.objects:
        if o.name.startswith(nm):
            o.hide_render = True
if os.environ.get("DIAG"):
    for f in SHOTS:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        o = cam.cam.matrix_world.translation
        for dv in ((0, 0, 1), (0, 1, 0.3), (1, 1, 0.2)):
            hit = sc.ray_cast(dg, o, Vector(dv).normalized())
            print("DIAG", f, dv, hit[0], hit[4].name if hit[4] else None, round((hit[1] - o).length, 2) if hit[0] else None)
    for col in []:
        if col.name.startswith("LIB_"):
            pts = [o.matrix_world @ Vector(b) for o in col.all_objects if o.type == "MESH" for b in o.bound_box]
            if pts:
                lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
                hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
                print("ASSET", col.name, tuple(round(v, 1) for v in lo), tuple(round(v, 1) for v in hi))
    for o in bpy.data.objects:
        if o.name.startswith("P_"):
            print("PIECE", o.name, tuple(round(v, 1) for v in o.dimensions), tuple(round(v, 1) for v in o.location))
    print("WORLD", sc.world.name, [n.type for n in sc.world.node_tree.nodes], sc.render.film_transparent)
    sys.exit(0)
if os.environ.get("DEBUGCAM"):
    d = F.POV("DBG", lens=18)
    d.key(F0, Vector((3.5, -4.0, 2.6)), 25, -14)
F.run(sc, "beach", SHOTS)
