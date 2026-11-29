"""«پرواز ۴۱۷» · 0.0–14.0 s · inside the falling plane (POV = Mohammad, window seat, left side).

    ../cast/bpy.sh flight417/cabin.py still 60,190,300
Shots
  s1  0.0– 5.0  POV turned to Mr Kazemi (middle seat): «کمربندت رو محکم ببند. همین الان.» red lights flicker, masks drop
  s2  5.0– 9.5  the captain on the speaker; he leans to the window: the left engine and wing are on fire
  s3  9.5–14.0  dive: heavy shake, passengers bracing, the sea rushing up in the windows, white flash, black
Fuselage along +Y (nose), floor z = 0, cabin axis z = 1.1, left wall x ≈ -1.94. Mohammad's row at y = 0.
"""
import bpy, bmesh, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import f417 as F
from mathutils import Vector

sc = F.reset()
F0, F1 = F.T(0.0), F.T(14.0) - 1
sc.frame_start, sc.frame_end = F0, F1
bg = F.world_hdri("cloud_layers", strength=0.45, rot=40, sky_only=True)

import cast, mocap, perform as A

R, ZC = 1.95, 1.1            # fuselage inner radius, axis height
LEN0, LEN1 = -9.0, 14.0       # cabin from y=-9 (back) to y=14 (front bulkhead)
ROWS = [k * 0.8 for k in range(-3, 13)]

# ---------------------------------------------------------------- materials
M_WALL = F.mat("Cabin_wall", (0.86, 0.85, 0.82), rough=0.45)
M_BIN = F.mat("Cabin_bins", (0.9, 0.89, 0.87), rough=0.35)
M_FLOOR = F.noise_bump(F.mat("Carpet", (0.2, 0.22, 0.3), rough=0.95), scale=180, strength=0.15)
M_SEAT = F.noise_bump(F.mat("Seat_fabric", (0.08, 0.13, 0.3), rough=0.9), scale=90, strength=0.2)
M_SEAT_HEAD = F.mat("Seat_headrest", (0.82, 0.82, 0.8), rough=0.8)
M_SEAT_FRAME = F.mat("Seat_frame", (0.25, 0.26, 0.28), rough=0.4, metal=0.6)
M_BELT = F.mat("Seatbelt", (0.18, 0.18, 0.2), rough=0.7)
M_BUCKLE = F.mat("Buckle", (0.7, 0.7, 0.72), rough=0.25, metal=1.0)
M_FRAME = F.mat("Window_bezel", (0.93, 0.93, 0.92), rough=0.3)
M_SHADE = F.mat("Window_shade", (0.85, 0.85, 0.84), rough=0.5)
M_LAMP = F.mat("Ceiling_light", (1, 1, 1), emit=(1.0, 0.97, 0.92), strength=6.0)
M_RED = F.mat("Emergency_red", (0.6, 0.05, 0.03), emit=(1.0, 0.08, 0.04), strength=0.0)
M_MASK = F.mat("O2_mask", (0.95, 0.78, 0.1), rough=0.55)
M_TUBE = F.mat("O2_tube", (0.9, 0.9, 0.88), rough=0.5)
M_SKIN = F.mat("Plane_skin", (0.86, 0.87, 0.89), rough=0.35, metal=0.4)
M_ENGINE = F.grime(F.mat("Engine", (0.75, 0.76, 0.78), rough=0.4, metal=0.5), (0.05, 0.04, 0.04), scale=2.5, amount=0.8)
M_FIRE = F.fire_mat("Wing_fire", strength=8.0, scale=3.0, speed=2.2)
M_SMOKE = F.smoke_mat("Engine_smoke", density=1.4, color=(0.05, 0.05, 0.05), scale=1.4, rise=0.0)
M_SEA = F.noise_bump(F.mat("Sea", (0.03, 0.12, 0.18), rough=0.08), scale=0.02, strength=0.4, detail=8)

# ---------------------------------------------------------------- fuselage shell with window holes
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, segments=64, radius1=R, radius2=R, depth=LEN1 - LEN0)
me = bpy.data.meshes.new("Fuselage")
bm.to_mesh(me)
bm.free()
shell = bpy.data.objects.new("Fuselage", me)
sc.collection.objects.link(shell)
shell.rotation_euler = (math.radians(90), 0, 0)
shell.location = (0, (LEN0 + LEN1) / 2, ZC)
shell.data.materials.append(M_WALL)
sol = shell.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.12; sol.offset = 1.0
bpy.context.view_layer.objects.active = shell
for p in shell.data.polygons:
    p.use_smooth = True
# window cutters (left side only: the right side is never seen through)
cutters = []
for y in ROWS:
    c = F.box((-R - 0.05, y + 0.32, 1.18), (0.5, 0.24, 0.34), None, name="WinCut", bevel=0.09)
    c.display_type = "WIRE"
    c.hide_render = True
    cutters.append(c)
    # bezel ring + raised shade
    fr = F.box((-R + 0.07, y + 0.32, 1.18), (0.04, 0.34, 0.46), M_FRAME, name="WinBezel", bevel=0.12)
    holes = F.box((-R + 0.07, y + 0.32, 1.18), (0.2, 0.25, 0.35), None, name="BezelCut", bevel=0.09)
    holes.hide_render = True; holes.display_type = "WIRE"
    bo = fr.modifiers.new("hole", "BOOLEAN"); bo.object = holes; bo.operation = "DIFFERENCE"
    F.box((-R + 0.08, y + 0.32, 1.41), (0.02, 0.24, 0.1), M_SHADE, name="WinShade")
bpy.ops.object.select_all(action="DESELECT")
for c in cutters:
    c.select_set(True)
bpy.context.view_layer.objects.active = cutters[0]
bpy.ops.object.join()
cut = bpy.context.object
cut.name = "WindowCutters"
b = shell.modifiers.new("windows", "BOOLEAN"); b.object = cut; b.operation = "DIFFERENCE"; b.solver = "EXACT"

# floor, bins, ceiling, lights
F.box((0, (LEN0 + LEN1) / 2, -0.05), (3.9, LEN1 - LEN0, 0.1), M_FLOOR, name="Floor")
for sx in (-1, 1):
    F.box((sx * 1.42, (LEN0 + LEN1) / 2, 2.02), (0.72, LEN1 - LEN0, 0.42), M_BIN, name="Bins", bevel=0.05)
    F.box((sx * 1.1, (LEN0 + LEN1) / 2, 1.78), (0.08, LEN1 - LEN0, 0.03), M_LAMP, name="BinLight")
F.box((0, (LEN0 + LEN1) / 2, 2.62), (1.6, LEN1 - LEN0, 0.04), M_BIN, name="Ceiling")
F.box((0, (LEN0 + LEN1) / 2, 2.585), (0.5, LEN1 - LEN0, 0.02), M_LAMP, name="CeilLight")
F.box((0, LEN1 - 0.05, 1.2), (3.9, 0.1, 2.6), M_WALL, name="FrontBulkhead")
F.box((0, LEN1 - 0.12, 2.25), (0.9, 0.04, 0.18), M_RED, name="ExitSign")
for y in ROWS[::2]:
    F.box((-0.3, y, 0.02), (0.03, 0.4, 0.01), M_RED, name="FloorPath")
    F.box((0.3, y, 0.02), (0.03, 0.4, 0.01), M_RED, name="FloorPath")
for y in ROWS:
    F.light("POINT", (0, y + 0.4, 2.45), 22.0, (1.0, 0.97, 0.92), size=0.4, name=f"L_ceil_{y:+.1f}")

# emergency: cabin lights flicker then drop to dim red (t 0.6–2.0 flicker, then 25 %), red glow on
cl = [o for o in bpy.data.objects if o.name.startswith("L_ceil")]
lamp_s = M_LAMP.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
red_s = M_RED.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
FL = [(0.0, 1.0), (0.6, 1.0), (0.7, 0.1), (0.8, 1.0), (1.05, 0.15), (1.2, 0.9), (1.5, 0.05), (1.65, 0.6), (2.0, 0.25),
      (9.6, 0.25), (9.7, 0.0), (9.9, 0.3), (10.4, 0.0), (10.5, 0.25), (11.5, 0.05), (11.7, 0.2), (14.0, 0.2)]
for t, k in FL:
    f = F.T(t)
    lamp_s.default_value = 6.0 * k; lamp_s.keyframe_insert("default_value", frame=f)
    red_s.default_value = 0.0 if t < 0.7 else 8.0; red_s.keyframe_insert("default_value", frame=f)
    for o in cl:
        o.data.energy = 22.0 * k; o.data.keyframe_insert("energy", frame=f)
for t in (0.0, 0.69):
    pass
for fc in F.fcurves(M_LAMP.node_tree) + F.fcurves(M_RED.node_tree):
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT"
red_area = F.light("AREA", (0, 3.0, 2.4), 0.0, (1.0, 0.1, 0.05), size=3.0, rot=(0, 0, 0), name="L_red")
for t, e in ((0.0, 0.0), (0.7, 0.0), (0.75, 120.0), (14.0, 120.0)):
    red_area.data.energy = e; red_area.data.keyframe_insert("energy", frame=F.T(t))

# ---------------------------------------------------------------- seats (3 + 3), seat belts, oxygen masks
SEAT_X = [-1.35, -0.82, -0.29, 0.29, 0.82, 1.35]
CUSH = 0.47


def seat(x, y):
    F.box((x, y + 0.02, CUSH - 0.07), (0.46, 0.48, 0.14), M_SEAT, name="SeatCushion", bevel=0.04)
    back = F.box((x, y - 0.27, 0.86), (0.46, 0.12, 0.82), M_SEAT, name="SeatBack", rot=(-8, 0, 0), bevel=0.04)
    F.box((x, y - 0.25, 1.08), (0.4, 0.13, 0.2), M_SEAT_HEAD, name="SeatHead", rot=(-8, 0, 0), bevel=0.03)
    F.box((x, y - 0.2, 0.2), (0.4, 0.4, 0.04), M_SEAT_FRAME, name="SeatFrame")
    return back


for y in ROWS:
    for x in SEAT_X:
        seat(x, y)
    for x in (-1.6, -1.085, -0.555, -0.02, 0.555, 1.085, 1.6):   # armrests between seats
        if abs(x) < 0.05 or abs(x) > 1.62:
            continue
        F.box((x, y - 0.02, CUSH + 0.18), (0.05, 0.42, 0.05), M_SEAT_FRAME, name="Armrest", bevel=0.015)

# oxygen masks: drop from the panels under the bins at 3.0 s (bounce), sway
MASKS = []
for y in ROWS:
    for x in SEAT_X:
        if abs(y) > 5.0:
            continue
        cup = F.sphere((x, y + 0.08, 1.74), 0.055, M_MASK, name="O2Mask", scale=(1, 1, 0.75))
        tube = F.cyl((x, y + 0.08, 1.74), 0.006, 1.0, M_TUBE, name="O2Tube", verts=6)
        for v in tube.data.vertices:
            v.co.z += 0.5
        tube.parent = cup
        tube.location = (0, 0, 0)
        MASKS.append(cup)
for i, cup in enumerate(MASKS):
    d0 = F.T(2.9 + 0.02 * (i % 5))
    z0, z1 = 1.74, 1.3 - 0.04 * (i % 3)
    for f, z in ((1, z0), (d0, z0), (d0 + 5, z1 - 0.06), (d0 + 9, z1 + 0.03), (d0 + 13, z1)):
        cup.location.z = z; cup.keyframe_insert("location", index=2, frame=f)
    cup.children[0].scale = (1, 1, 0.0)
    cup.children[0].keyframe_insert("scale", index=2, frame=d0)
    cup.children[0].scale = (1, 1, z0 - z1 + 0.06)
    cup.children[0].keyframe_insert("scale", index=2, frame=d0 + 5)
    for f in range(d0 + 13, F1, 6):       # swinging with the turbulence
        cup.rotation_euler = (math.radians(9 * math.sin(f * 0.37 + i)), math.radians(7 * math.sin(f * 0.29 + i * 1.7)), 0)
        cup.keyframe_insert("rotation_euler", frame=f)

# ---------------------------------------------------------------- outside: left wing + engine on fire, smoke, sea
wing_me = bpy.data.meshes.new("Wing")
bmw = bmesh.new()
root = [(-1.9, -2.6, 0.35), (-1.9, 3.4, 0.55)]          # trailing / leading edge at the root
tip = [(-17.0, -5.6, 1.5), (-17.0, -3.4, 1.6)]
vs = [bmw.verts.new(p) for p in (root[0], root[1], tip[1], tip[0])]
top = [bmw.verts.new((p[0], p[1], p[2] + 0.22)) for p in (root[0], root[1], tip[1], tip[0])]
bmw.faces.new(vs[::-1]); bmw.faces.new(top)
for i in range(4):
    bmw.faces.new((vs[i], vs[(i + 1) % 4], top[(i + 1) % 4], top[i]))
bmw.to_mesh(wing_me); bmw.free()
wing = bpy.data.objects.new("Wing", wing_me); sc.collection.objects.link(wing)
wing.data.materials.append(F.grime(F.mat("Wing_skin", (0.5, 0.52, 0.55), rough=0.55, metal=0.15), (0.04, 0.035, 0.03), scale=1.2, amount=0.6))
eng = F.cyl((-6.0, 1.6, -0.15), 0.95, 3.6, M_ENGINE, name="Engine", rot=(90, 0, 0), verts=32)
F.box((-6.0, 1.2, 0.45), (0.3, 2.4, 0.6), M_ENGINE, name="Pylon")
inlet = F.cyl((-6.0, 3.42, -0.15), 0.8, 0.05, F.mat("Inlet", (0.02, 0.02, 0.02), rough=0.6), name="Inlet", rot=(90, 0, 0), verts=32)
# fire: flames out of the engine's back and along the wing top, smoke trail streaming back (-Y)
M_FIREV = F.fire_volume("Engine_fire", strength=20.0, density=14.0, scale=1.5)
F.box((-6.0, -1.0, 0.0), (2.0, 5.4, 2.4), M_FIREV, name="FireEngine")      # under the wing (seen in the dive)
F.box((-5.8, -0.4, 1.55), (3.2, 4.6, 1.5), M_FIREV, name="FireWing")        # burning on top of the wing
F.box((-6.0, -4.6, 0.9), (3.0, 4.0, 2.6), M_FIREV, name="FireTrail")       # streaming off the trailing edge
F.box((-3.9, -0.6, 1.25), (2.2, 3.4, 1.2), M_FIREV, name="FireNear")        # close to the window, wing root
F.box((-4.4, -3.2, 2.0), (3.0, 5.0, 2.2), M_SMOKE, name="SmokeNear")       # thick black smoke pouring back
smoke = F.box((-6.3, -12.0, 1.6), (4.0, 22.0, 3.6), M_SMOKE, name="SmokeTrail")
# the whole outside world tilts and rises in the dive: an empty carries the sea; the sky rotates
world = bpy.data.objects.new("OUTSIDE", None); sc.collection.objects.link(world)
sea = F.plane((0, 0, 0), (6000, 6000), M_SEA, name="Sea")
sea.parent = world
mp = bg.id_data.nodes["Mapping"]
DIVE = [(0.0, -900, 0, 0), (9.5, -900, 0, 0), (11.0, -500, -12, 6), (12.4, -120, -26, 14), (13.0, -25, -30, 16), (14.0, -20, -30, 16)]
for t, z, pitch, roll in DIVE:
    f = F.T(t)
    world.location = (0, 0, z); world.rotation_euler = (math.radians(pitch), math.radians(roll), 0)
    world.keyframe_insert("location", frame=f); world.keyframe_insert("rotation_euler", frame=f)
    mp.inputs["Rotation"].default_value = (math.radians(pitch * 0.6), math.radians(roll), math.radians(40))
    mp.inputs["Rotation"].keyframe_insert("default_value", frame=f)
sun = F.light("SUN", (0, 0, 10), 3.5, (1.0, 0.93, 0.82), size=0.02, rot=(55, 0, 120), name="Sun")

# ---------------------------------------------------------------- people
sit = mocap.load(os.path.join(F.MOCAP, "sitting_idle.fbx"))
talk = mocap.load(os.path.join(F.MOCAP, "sitting_talking.fbx"))


def seat_person(ch, x, y, clip=sit, src_from=0.0):
    mocap.apply(ch, clip, start=F0, length=F1 - F0 + 1, offset=(x, y, 0), facing=0, in_place=True, loop=True,
                src_from=src_from)
    sc.frame_set(F0)
    pel = ch.rig.matrix_world @ ch.rig.pose.bones["pelvis"].head
    dz = (CUSH + 0.1) - pel.z
    dy = (y - 0.05) - pel.y
    for f in (F0,):
        pass
    for c in F.fcurves(ch.rig):
        if c.data_path == "location" and c.array_index in (1, 2):
            for kp in c.keyframe_points:
                kp.co.y += dz if c.array_index == 2 else dy
                kp.handle_left.y += dz if c.array_index == 2 else dy
                kp.handle_right.y += dz if c.array_index == 2 else dy
    return ch


me = cast.spawn("me")
seat_person(me, -1.35, 0.0)
kaz = cast.spawn("kazemi")
seat_person(kaz, -0.82, 0.0, clip=talk, src_from=4.0)
pax = []
for i, (x, y) in enumerate(((-1.35, 0.8), (-0.82, 0.8), (0.29, 0.8), (0.82, 1.6), (-0.29, 1.6), (1.35, 2.4), (-0.82, 2.4))):
    p = cast.spawn_extra("passerby", i + 1)
    seat_person(p, x, y, src_from=i * 0.6)
    pax.append(p)
# Mohammad's head is never rendered (camera = his eyes); hide head-only parts
for k in ("Eyes", "Eyebrows", "Eyelashes", "Hair", "Teeth", "Tongue"):
    for o in me.parts.get(k, []):
        o.hide_render = True
for o in [me.body]:        # his own head skin would sit on the lens: mask the head vertex group
    if "head" in o.vertex_groups:
        mk = o.modifiers.new("nohead", "MASK"); mk.vertex_group = "head"; mk.invert_vertex_group = True
        print("MASKED head on", o.name)

# Mr Kazemi turns his head to Mohammad while he warns him; worried face; lips while talking
sc.frame_set(F0)
_dg = bpy.context.evaluated_depsgraph_get()
_eo = me.parts["Eyes"][0]
_em = _eo.evaluated_get(_dg).to_mesh()
eye_me = sum((_eo.matrix_world @ v.co for v in _em.vertices), Vector()) / len(_em.vertices) + Vector((0, 0.03, 0.03))
_eo.evaluated_get(_dg).to_mesh_clear()
for o in bpy.data.objects:                  # hair / head proxies right at the lens
    if o.type == "MESH" and o is not me.body and o.name.startswith(me.body.name):
        c = o.evaluated_get(_dg).matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
        if (c - eye_me).length < 0.22:
            o.hide_render = True; print("HIDE", o.name)
print("EYE", tuple(round(v, 3) for v in eye_me))
A.look(kaz, F.T(0.8), F.T(5.2), lambda f: eye_me, weight=0.8)
A.face(kaz, F0, F1, lambda f, t: dict(worry=1.3 if t < 9.5 else 1.9, talking=(1.0 <= t <= 3.9)))
A.face(me, F0, F1, lambda f, t: dict(worry=1.5))
for i, p in enumerate(pax):
    A.face(p, F0, F1, lambda f, t: dict(worry=1.2 + (0.8 if t > 9.5 else 0.0), scream=(0.8 if t > 10.5 else 0.0)))

# ---------------------------------------------------------------- the POV camera
cam = F.POV("POV_cabin", lens=22)
EYE = eye_me
LEAN = Vector((-0.42, 0.04, -0.02))          # leaning to the window
UP = Vector((0.06, 0.0, 0.12))              # he strains up in his belt to see the aisle
keys = [
    (0.0, EYE, -86, -6), (5.0, EYE, -90, -5),                      # s1 at Mr Kazemi
    (5.6, EYE, 20, -6), (6.6, EYE + LEAN * 0.8, 96, -8), (9.4, EYE + LEAN, 104, -11),   # s2 to the window
    (9.7, EYE + LEAN * 0.4, 40, -8), (10.4, EYE + UP, -30, -2), (12.4, EYE + UP, -40, -4), (14.0, EYE + UP, -40, -8),   # s3 dive
]
for t, loc, yaw, pitch in keys:
    cam.key(F.T(t), loc, yaw, pitch)
cam.shake(F0, F.T(9.5), amp_deg=0.9, freq=1.4, seed=3, pos=0.4)
cam.shake(F.T(9.5), F1, amp_deg=3.2, freq=2.4, seed=7, pos=1.5)
# white flash at the impact (12.7 s), then black
vs = sc.view_settings
for t, e in ((0.0, 0.0), (12.55, 0.0), (12.75, 6.0), (13.0, 4.0), (13.25, -10.0), (14.0, -10.0)):
    vs.exposure = e; vs.keyframe_insert("exposure", frame=F.T(t))

if os.environ.get("DEBUGCAM"):            # third-person check of the set
    d = F.POV("DBG", lens=18)
    d.key(F0, Vector((-2.6, 2.0, 2.4)), 120, -18)
SHOTS = [F.T(2.5), F.T(7.5), F.T(11.5)]
for nm in filter(None, os.environ.get("HIDE", "").split(",")):
    for o in bpy.data.objects:
        if o.name.startswith(nm):
            o.hide_render = True
if os.environ.get("DIAG"):
    for f in SHOTS:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        mw = cam.cam.matrix_world
        o = mw.translation; dvec = (mw.to_3x3() @ Vector((0, 0, -1))).normalized()
        hit = sc.ray_cast(dg, o, dvec)
        print("DIAG", f, tuple(round(v, 2) for v in o), tuple(round(v, 2) for v in dvec), hit[0], hit[4].name if hit[4] else None, round((hit[1] - o).length, 2) if hit[0] else None)
    import sys; sys.exit(0)
F.run(sc, "cabin", SHOTS)
