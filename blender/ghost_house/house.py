"""Grandma's old two-storey house (one set for the whole film).

x east, y north, floor z = 0, ground-floor ceiling 3.0 (slab top 3.2), upper ceiling 6.0.
    kitchen  x 0–3.2  y 0–5.2   window in the west wall (y 2.0–3.2), doorway to the hall at x 3.2 (y 3.4–4.4)
    hall     x 3.2–9  y 0–5.2   front door in the south wall (x 4.6–5.6); stairs along the east wall (x 7.5–9)
             rising north from y 0.6 to the landing (top 3.2 at y 5.0); stair void x 6.8–9, y 0.6–5.0
    landing  x 6.8–9  y 5.0–7.2 at z 3.2; the forbidden room's door in its north wall (x 7.5–8.5)
    living   x 0–6.8  y 5.2–10  open to the hall; window west (y 7.0–8.2) and north (x 4.6–5.6)
"""
import bpy, math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gh as F
sys.path.insert(0, os.path.join(F.B, "cast"))
import props as P
from mathutils import Vector

CEIL, SLAB, UP = 3.0, 3.2, 6.0
WT = 0.15


def wallpaper(name, base, dark):
    """Faded old wallpaper: vertical damask-ish stripes + stains."""
    m = F.mat(name, base, rough=0.75)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sx = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sx.inputs[0])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    L(sx.outputs[0], add.inputs[0]); L(sx.outputs[1], add.inputs[1])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.inputs["Scale"].default_value = 9.0
    wv.inputs["Distortion"].default_value = 2.0; wv.inputs["Detail"].default_value = 1.0
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); L(add.outputs[0], cb.inputs[0]); L(sx.outputs[2], cb.inputs[1])
    L(cb.outputs[0], wv.inputs["Vector"])
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 14.0; L(cb.outputs[0], vor.inputs["Vector"])
    pat = nt.nodes.new("ShaderNodeMath"); pat.operation = "MULTIPLY"
    L(wv.outputs["Fac"], pat.inputs[0]); L(vor.outputs["Distance"], pat.inputs[1])
    mx = nt.nodes.new("ShaderNodeMixRGB"); mx.inputs[1].default_value = (*F.lin(base), 1); mx.inputs[2].default_value = (*F.lin(dark), 1)
    L(pat.outputs[0], mx.inputs[0])
    st = nt.nodes.new("ShaderNodeTexNoise"); st.inputs["Scale"].default_value = 1.2; st.inputs["Detail"].default_value = 6
    L(tc.outputs["Object"], st.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = 0.55; rp.color_ramp.elements[1].position = 0.75
    rp.color_ramp.elements[0].color = (1, 1, 1, 1); rp.color_ramp.elements[1].color = (0.55, 0.48, 0.38, 1)
    L(st.outputs["Fac"], rp.inputs[0])
    mul = nt.nodes.new("ShaderNodeMixRGB"); mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1.0
    L(mx.outputs[0], mul.inputs[1]); L(rp.outputs[0], mul.inputs[2])
    L(mul.outputs[0], b.inputs["Base Color"])
    return m


def wall_x(x, y0, y1, z0, z1, m, holes=(), name="Wall"):
    """Wall in the plane x = const from y0..y1, z0..z1 with rectangular holes [(ya, yb, za, zb)]."""
    _wall(0, x, y0, y1, z0, z1, m, holes, name)


def wall_y(y, x0, x1, z0, z1, m, holes=(), name="Wall"):
    _wall(1, y, x0, x1, z0, z1, m, holes, name)


def _wall(axis, c, a0, a1, z0, z1, m, holes, name):
    def put(a, b, za, zb):
        if b - a < 1e-3 or zb - za < 1e-3:
            return
        if axis == 0:
            F.box((c, (a + b) / 2, (za + zb) / 2), (WT, b - a, zb - za), m, name=name)
        else:
            F.box(((a + b) / 2, c, (za + zb) / 2), (b - a, WT, zb - za), m, name=name)
    cur = a0
    for (ha, hb, hz0, hz1) in sorted(holes):
        put(cur, ha, z0, z1)
        put(ha, hb, z0, hz0)
        put(ha, hb, hz1, z1)
        cur = hb
    put(cur, a1, z0, z1)


def build():
    sc = bpy.context.scene
    O = {}
    M_PAPER = wallpaper("Wallpaper", (0.55, 0.56, 0.45), (0.38, 0.4, 0.3))
    M_PAPER2 = wallpaper("Wallpaper_hall", (0.6, 0.5, 0.42), (0.44, 0.33, 0.27))
    M_TILE = P.tiles("Kitchen_tiles", (0.78, 0.8, 0.76), (0.7, 0.73, 0.68), (0.35, 0.34, 0.3), size=0.15, wall=True)
    M_WAIN = P.wood("Wainscot", (0.3, 0.18, 0.1), planks=False, rough=0.5)
    M_FLOOR = F.grime(P.wood("Floor", (0.34, 0.21, 0.12), planks=True, rough=0.45, scale=1.0), (0.12, 0.08, 0.05), scale=1.5, amount=0.35)
    M_KFLOOR = P.tiles("Kitchen_floor", (0.55, 0.52, 0.46), (0.25, 0.24, 0.22), (0.2, 0.2, 0.18), size=0.3)
    M_CEIL = F.grime(F.mat("Ceiling", (0.78, 0.76, 0.7), rough=0.9), (0.45, 0.4, 0.32), scale=2.0, amount=0.45)
    M_DARKWOOD = P.wood("Dark_wood", (0.22, 0.12, 0.07), planks=False, rough=0.4)
    M_STEP = F.grime(P.wood("Stair_wood", (0.3, 0.17, 0.09), planks=False, rough=0.45), (0.1, 0.06, 0.04), scale=3.0, amount=0.4)
    M_COUNTER = F.grime(F.mat("Counter", (0.72, 0.7, 0.64), rough=0.35), (0.4, 0.36, 0.3), scale=4.0, amount=0.3)
    M_CAB = F.grime(F.mat("Cabinets", (0.52, 0.58, 0.5), rough=0.5), (0.25, 0.25, 0.2), scale=3.0, amount=0.4)
    M_METAL = F.mat("Steel", (0.6, 0.6, 0.62), rough=0.25, metal=1.0)
    M_DOOR = F.grime(P.wood("Door_wood", (0.32, 0.19, 0.11), planks=False, rough=0.5), (0.12, 0.08, 0.05), scale=2.0, amount=0.4)
    M_BRASS = F.mat("Brass", (0.75, 0.55, 0.25), rough=0.3, metal=1.0)
    # window glass: dark outside at night -> it mirrors the room (IOR raised so the reflection reads), rain bumps
    M_GLASS = F.mat("Window_glass", (0.9, 0.93, 0.95), rough=0.03)
    gb = M_GLASS.node_tree.nodes["Principled BSDF"]
    gb.inputs["Transmission Weight"].default_value = 1.0; gb.inputs["IOR"].default_value = 2.0
    nt = M_GLASS.node_tree
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 60.0
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 0.5)
    loc = mp.inputs["Location"]
    loc.default_value = (0, 0, 0); loc.keyframe_insert("default_value", frame=1)
    loc.default_value = (0, 0, 60.0); loc.keyframe_insert("default_value", frame=1801)
    F.linear(nt)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], vo.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs[1].default_value = 0.0; rr.inputs[2].default_value = 0.18
    rr.inputs[3].default_value = 1.0; rr.inputs[4].default_value = 0.0
    nt.links.new(vo.outputs["Distance"], rr.inputs[0])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12
    nt.links.new(rr.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], gb.inputs["Normal"])
    M_NIGHT = F.mat("Night_outside", (0.0, 0.0, 0.0), rough=1.0)

    # ---------------------------------------------------------------- floors, ceilings
    F.box((1.6, 2.6, -0.05), (3.2, 5.2, 0.1), M_KFLOOR, name="FloorKitchen")
    F.box((6.1, 2.6, -0.05), (5.8, 5.2, 0.1), M_FLOOR, name="FloorHall")
    F.box((4.5, 7.6, -0.05), (9.0, 4.8, 0.1), M_FLOOR, name="FloorLiving")
    # ground-floor ceiling slab with the stair void (x 6.8–9, y 0.6–5.0)
    F.box((3.4, 5.0, (CEIL + SLAB) / 2), (6.8, 10.0, SLAB - CEIL), M_CEIL, name="Slab")
    F.box((7.9, 0.3, (CEIL + SLAB) / 2), (2.2, 0.6, SLAB - CEIL), M_CEIL, name="Slab")
    F.box((7.9, 7.6, (CEIL + SLAB) / 2), (2.2, 5.2, SLAB - CEIL), M_CEIL, name="Slab")        # landing + beyond
    F.box((7.9, 6.1, SLAB + 0.005), (2.2, 2.2, 0.01), M_FLOOR, name="LandingFloor")
    F.box((7.9, 3.6, UP + 0.05), (2.2, 7.2, 0.1), M_CEIL, name="UpperCeiling")
    # ---------------------------------------------------------------- outer walls (ground floor)
    wall_x(0.0, 0.0, 10.0, 0, CEIL, M_PAPER, holes=[(2.0, 3.2, 1.0, 2.2)], name="WallWest_k")
    for (ya, yb) in ((0.4, 2.0), (3.2, 4.8)):
        F.box((0.085, (ya + yb) / 2, 1.25), (0.01, yb - ya, 0.7), M_TILE, name="Backsplash")
    wall_y(0.0, 0.0, 9.0, 0, CEIL, M_PAPER2, holes=[(4.6, 5.6, 0.0, 2.3)], name="WallSouth")
    wall_x(9.0, 0.0, 10.0, 0, UP, M_PAPER2, name="WallEast")
    wall_y(10.0, 0.0, 9.0, 0, CEIL, M_PAPER, holes=[(4.6, 5.6, 1.0, 2.3)], name="WallNorth")
    # living west wall paper over the tiles (inner face)
    F.box((0.08 + 0.004, 7.6, 1.5), (0.01, 4.8, 3.0), M_PAPER, name="LivingWestPaper")
    for (ya, yb) in ((5.2, 7.0), (8.2, 10.0)):
        pass
    win_cut = F.box((0.08, 7.6, 1.65), (0.04, 1.2, 1.3), None, name="LWcut"); win_cut.hide_render = True
    mod = bpy.data.objects["LivingWestPaper"].modifiers.new("win", "BOOLEAN"); mod.object = win_cut
    wall_x(0.0, 5.2, 10.0, 0, CEIL, M_PAPER, holes=[(7.0, 8.2, 1.0, 2.3)], name="WallWest_l")
    # (the kitchen part of the west wall already exists; remove the overlapping living part of the first one)
    for o in list(bpy.data.objects):
        if o.name.startswith("WallWest_k") and o.location.y > 5.2:
            bpy.data.objects.remove(o, do_unlink=True)
    # ---------------------------------------------------------------- inner walls
    wall_x(3.2, 0.0, 5.2, 0, CEIL, M_PAPER2, holes=[(3.4, 4.4, 0.0, 2.2)], name="WallKitchenHall")
    F.box((3.2 - 0.08, 2.6, 1.5), (0.005, 5.2, 3.0), M_PAPER, name="KitchenTileFace")        # tiles on the kitchen side
    tc_cut = F.box((3.12, 3.9, 1.1), (0.05, 1.0, 2.2), None, name="KTcut"); tc_cut.hide_render = True
    bpy.data.objects["KitchenTileFace"].modifiers.new("door", "BOOLEAN").object = tc_cut
    wall_y(5.2, 0.0, 3.2, 0, CEIL, M_PAPER, name="WallKitchenNorth")
    wall_x(6.8, 5.0, 10.0, 0, CEIL, M_PAPER, name="WallUnderLanding")
    wall_y(5.0, 6.8, 7.5, 0, CEIL, M_PAPER2, name="WallUnderLanding2")
    F.box((5.0, 5.2, CEIL - 0.15), (3.6, 0.2, 0.3), M_DARKWOOD, name="Beam")          # header hall/living
    # wainscot (dado) along the hall + living walls
    for (loc, size) in (((3.3, 1.7, 0.5), (0.03, 3.4, 1.0)), ((3.9, 0.09, 0.5), (1.4, 0.03, 1.0)), ((7.3, 0.09, 0.5), (3.4, 0.03, 1.0)),
                        ((3.4, 9.91, 0.5), (6.8, 0.03, 1.0)), ((6.71, 7.6, 0.5), (0.03, 4.8, 1.0))):
        F.box(loc, size, M_WAIN, name="Wainscot")
    # ---------------------------------------------------------------- upper storey around the stairwell
    wall_x(6.8, 0.0, 5.0, SLAB, UP, M_PAPER2, name="UpWallW")
    wall_x(6.8, 5.0, 7.2, SLAB, UP, M_PAPER2, name="UpWallW2")
    wall_y(0.0, 6.8, 9.0, CEIL, UP, M_PAPER2, name="UpWallS")
    wall_y(7.2, 6.8, 9.0, SLAB, UP, M_PAPER2, holes=[(7.5, 8.5, SLAB, SLAB + 2.15)], name="UpWallN")
    # the forbidden room behind the door: bare boards, a cold window glow
    F.box((7.9, 8.6, UP + 0.05), (2.2, 2.8, 0.1), M_CEIL, name="RoomCeil")
    wall_y(10.0, 6.8, 9.0, SLAB, UP, M_PAPER, name="RoomN")
    wall_x(6.8, 7.2, 10.0, SLAB, UP, M_PAPER, name="RoomW")
    room_light = F.light("AREA", (7.9, 9.7, 4.6), 0.0, (0.6, 0.7, 1.0), size=1.2, rot=(-90, 0, 0), name="L_room")
    O["room_light"] = room_light
    # the door (hinged at x 7.5), closed; opens later
    hinge = bpy.data.objects.new("RoomDoorHinge", None); sc.collection.objects.link(hinge)
    hinge.location = (7.5, 7.2, SLAB)
    dl = F.box((8.0, 7.2, SLAB + 1.07), (0.98, 0.05, 2.13), M_DOOR, name="RoomDoor", bevel=0.01)
    for k in range(3):
        F.box((8.0, 7.17, SLAB + 0.45 + k * 0.65), (0.7, 0.02, 0.5), M_DOOR, name="RoomDoorPanel", bevel=0.02).parent = dl
    for o in [dl]:
        o.parent = hinge; o.matrix_parent_inverse = hinge.matrix_world.inverted()
    F.sphere((8.4, 7.15, SLAB + 1.0), 0.03, M_BRASS, name="RoomKnob").parent = dl
    O["room_door"] = hinge
    # ---------------------------------------------------------------- stairs + banister
    for k in range(16):
        y0 = 0.6 + k * 0.275
        z = (k + 1) * 0.2
        F.box((8.25, y0 + 0.1375 + 0.01, z - 0.1), (1.5, 0.275 + 0.03, 0.2), M_STEP, name="Step", bevel=0.01)
        F.box((8.25, y0 + 0.2, z / 2 - 0.1), (1.5, 0.15, max(0.0, z - 0.2) + 0.001), M_DARKWOOD, name="StepBody")
    stringer = F.box((7.47, 2.8, 0), (0.06, 5.0, 0.35), M_DARKWOOD, name="Stringer")
    stringer.rotation_euler = (math.atan2(3.2, 4.4), 0, 0); stringer.location = (7.47, 2.8, 1.75)
    for k in range(0, 16, 1):
        y = 0.7 + k * 0.275
        z = (k + 1) * 0.2
        F.cyl((7.52, y, z + 0.45), 0.018, 0.9, M_DARKWOOD, name="Baluster", verts=8)
    rail = F.box((7.52, 2.8, 1.75 + 0.92), (0.07, 5.45, 0.06), M_DARKWOOD, name="Rail", bevel=0.015)
    rail.rotation_euler = (math.atan2(3.2, 4.4), 0, 0)
    F.box((7.52, 0.62, 0.55), (0.12, 0.12, 1.1), M_DARKWOOD, name="Newel", bevel=0.02)
    F.box((7.15, 5.05, SLAB + 0.5), (0.7, 0.06, 1.0), M_DARKWOOD, name="LandingRail")
    # ---------------------------------------------------------------- front door (hinged at x 5.6, opens inward)
    fh = bpy.data.objects.new("FrontDoorHinge", None); sc.collection.objects.link(fh)
    fh.location = (5.6, 0.0, 0.0)
    fd = F.box((5.1, 0.0, 1.15), (0.98, 0.06, 2.28), M_DOOR, name="FrontDoor", bevel=0.01)
    F.box((5.1, 0.04, 1.55), (0.5, 0.02, 0.6), M_GLASS, name="FrontDoorGlass").parent = fd
    F.sphere((4.75, 0.06, 1.05), 0.035, M_BRASS, name="FrontKnob").parent = fd
    fd.parent = fh; fd.matrix_parent_inverse = fh.matrix_world.inverted()
    O["front_door"] = fh
    # porch outside: wet boards, roof, a lamp; rain sheets; darkness beyond
    M_WET = F.mat("Wet_porch", (0.12, 0.09, 0.07), rough=0.12)
    F.box((5.1, -1.2, -0.06), (3.6, 2.4, 0.12), M_WET, name="Porch")
    F.box((5.1, -1.2, 2.75), (3.6, 2.4, 0.08), M_DARKWOOD, name="PorchRoof")
    for x in (3.4, 6.8):
        F.box((x, -2.3, 1.35), (0.12, 0.12, 2.7), M_DARKWOOD, name="PorchPost")
    F.plane((5.1, -12, -0.2), (60, 20), F.mat("Yard", (0.03, 0.035, 0.03), rough=0.3), name="Yard")
    lamp = F.light("POINT", (4.2, -0.25, 2.45), 25.0, (1.0, 0.72, 0.45), size=0.08, name="L_porch")
    F.sphere((4.2, -0.2, 2.45), 0.07, F.mat("Porch_bulb", (1, 0.9, 0.7), emit=(1, 0.8, 0.55), strength=8.0), name="PorchBulb")
    M_RAIN = rain_mat()
    for k, y in enumerate((-2.6, -3.6, -5.0, -7.0)):
        r = F.plane((5.1, y, 2.0), (9.0, 5.0), M_RAIN, name="RainSheet", rot=(90, 0, 0))
        r.visible_shadow = False
    # windows: frames + glass + black night behind
    for (x, y, w, z0, z1, ax) in ((0.0, 2.6, 1.2, 1.0, 2.2, "x"), (0.0, 7.6, 1.2, 1.0, 2.3, "x"), (5.1, 10.0, 1.0, 1.0, 2.3, "y")):
        if ax == "x":
            F.box((x, y, (z0 + z1) / 2), (0.02, w, z1 - z0), M_GLASS, name="WinGlass")
            for dz in (z0, z1):
                F.box((x + 0.06, y, dz), (0.1, w + 0.1, 0.07), M_DARKWOOD, name="WinFrame")
            for dy in (-w / 2, 0, w / 2):
                F.box((x + 0.06, y + dy, (z0 + z1) / 2), (0.08, 0.06, z1 - z0), M_DARKWOOD, name="WinFrame")
            F.box((x - 0.6, y, (z0 + z1) / 2), (0.05, w + 2, z1 - z0 + 2), M_NIGHT, name="Night")
        else:
            F.box((x, y, (z0 + z1) / 2), (w, 0.02, z1 - z0), M_GLASS, name="WinGlass")
            for dz in (z0, z1):
                F.box((x, y - 0.06, dz), (w + 0.1, 0.1, 0.07), M_DARKWOOD, name="WinFrame")
            for dx in (-w / 2, 0, w / 2):
                F.box((x + dx, y - 0.06, (z0 + z1) / 2), (0.06, 0.08, z1 - z0), M_DARKWOOD, name="WinFrame")
            F.box((x, y + 0.6, (z0 + z1) / 2), (w + 2, 0.05, z1 - z0 + 2), M_NIGHT, name="Night")
    # ---------------------------------------------------------------- kitchen
    F.box((0.45, 2.6, 0.43), (0.6, 4.4, 0.86), M_CAB, name="KCabinets", bevel=0.01)
    ctop = F.box((0.45, 2.6, 0.89), (0.66, 4.45, 0.05), M_COUNTER, name="Countertop", bevel=0.005)
    F.box((0.45, 2.6, 0.83), (0.4, 0.6, 0.12), M_METAL, name="Sink")
    F.cyl((0.2, 2.6, 1.05), 0.015, 0.3, M_METAL, name="Tap", verts=10)
    F.box((0.3, 2.6, 1.19), (0.22, 0.03, 0.03), M_METAL, name="TapSpout")
    for y in (0.9, 4.3):
        F.box((0.25, y, 2.15), (0.35, 1.3, 0.75), M_CAB, name="UpperCab", bevel=0.01)
    for (n, loc, rz, s) in (("WoodenTable_01", (2.0, 1.4, 0), 90, 1.0), ("dining_chair_02", (1.45, 1.4, 0), -90, 1.0),
                            ("dining_chair_02", (2.55, 1.4, 0), 90, 1.0), ("electric_stove", (0.42, 4.55, 0), -90, 1.0),
                            ("tea_set_01", (2.0, 1.4, 0.78), 20, 1.0), ("jug_01", (0.45, 1.6, 0.92), 0, 1.0),
                            ("wooden_bowl_01", (0.45, 3.6, 0.92), 0, 1.0), ("brass_pot_01", (0.45, 4.0, 0.92), 0, 1.0)):
        F.place(n, loc, rot_z=rz, scale=s)
    F.light("POINT", (1.6, 2.6, 2.6), 160.0, (1.0, 0.78, 0.55), size=0.06, name="L_kitchen")
    F.cyl((1.6, 2.6, 2.85), 0.006, 0.3, F.mat("Cord", (0.05, 0.05, 0.05)), name="BulbCord", verts=6)
    O["bulb_k"] = F.sphere((1.6, 2.6, 2.66), 0.05, F.mat("Bulb_k", (1, 0.9, 0.7), emit=(1, 0.8, 0.55), strength=20.0), name="Bulb_k")
    # curtain hanging at the kitchen doorway (pushed to one side); it sways after the ghost passes
    cur = F.plane((3.12, 4.15, 1.15), (0.5, 2.2), F.grime(F.mat("Curtain", (0.36, 0.16, 0.13), rough=0.95), (0.15, 0.07, 0.05), scale=6.0, amount=0.5), name="Curtain", rot=(90, 0, 90))
    sub = cur.modifiers.new("sub", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = 4; sub.render_levels = 4
    wv = cur.modifiers.new("wave", "WAVE"); wv.use_normal = True; wv.height = 0.0; wv.width = 0.25; wv.speed = 0.04
    O["curtain_wave"] = wv
    cur.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.5
    # ---------------------------------------------------------------- hall
    F.place("vintage_grandfather_clock_01", (3.45, 1.3, 0), rot_z=-90, scale=1.0)
    F.place("Rockingchair_01", (4.15, 2.5, 0), rot_z=-120, scale=1.0)
    F.place("GothicCommode_01", (8.75, 0.0 + 0.3, 0), rot_z=90, scale=0.9) if False else None
    F.place("ClassicConsole_01", (3.42, 4.85, 0), rot_z=-90, scale=0.9)
    F.place("ornate_mirror_01", (3.3, 4.85, 1.35), rot_z=-90, scale=1.0)
    F.place("vintage_suitcase", (6.3, 0.55, 0), rot_z=15, scale=1.0)
    F.place("fancy_picture_frame_01", (6.72, 2.2, 1.6), rot_z=90, scale=1.0)
    F.place("hanging_picture_frame_01", (3.3, 2.8, 1.65), rot_z=-90, scale=1.0)
    F.place("Chandelier_01", (5.1, 2.6, CEIL), scale=1.0)
    hall_lights = []
    for k in range(3):
        a = k * 2 * math.pi / 3
        hall_lights.append(F.light("POINT", (5.1 + 0.25 * math.cos(a), 2.6 + 0.25 * math.sin(a), 2.45), 70.0, (1.0, 0.75, 0.5),
                                   size=0.05, name="L_hall"))
    # ---------------------------------------------------------------- living room
    F.place("Sofa_01", (2.6, 7.2, 0), rot_z=180, scale=1.0)
    F.place("CoffeeTable_01", (2.6, 8.45, 0), rot_z=0, scale=1.0)
    F.place("ArmChair_01", (4.8, 8.4, 0), rot_z=130, scale=1.0)
    F.place("Rockingchair_01", (0.9, 9.1, 0), rot_z=210, scale=1.0)
    F.place("vintage_cabinet_01", (6.45, 8.6, 0), rot_z=90, scale=1.0)
    F.place("ClassicConsole_01", (2.6, 9.78, 0), rot_z=180, scale=1.0)
    F.place("ornate_mirror_01", (2.6, 9.9, 1.45), rot_z=180, scale=1.0)
    F.place("fancy_picture_frame_02", (0.1, 6.0, 1.7), rot_z=-90, scale=1.0)
    F.place("vintage_oil_lamp", (2.2, 9.75, 0.82), scale=1.0)
    F.place("ceramic_vase_01", (3.1, 9.75, 0.82), scale=1.0)
    F.place("book_encyclopedia_set_01", (6.4, 8.6, 1.0), rot_z=90, scale=1.0)
    F.place("wooden_candlestick", (2.6, 8.45, 0.45), scale=1.0)
    lv = F.light("POINT", (2.2, 9.6, 1.25), 40.0, (1.0, 0.7, 0.4), size=0.05, name="L_living")
    O["living_lamp"] = lv
    O["hall_lights"] = hall_lights
    O["kitchen_light"] = bpy.data.objects["L_kitchen"]
    O["porch_light"] = lamp
    return O


def rain_mat():
    """Falling rain streaks on a sheet: stretched noise lines, alpha, catching the porch light."""
    m = bpy.data.materials.new("Rain"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (60.0, 1.0, 1.5)
    loc = mp.inputs["Location"]
    loc.default_value = (0, 0, 0); loc.keyframe_insert("default_value", frame=1)
    loc.default_value = (0, 0, 6.0 * 1800 / 24); loc.keyframe_insert("default_value", frame=1801)
    F.linear(nt)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.0; n.inputs["Detail"].default_value = 2
    L(tc.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs[0], n.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs[1].default_value = 0.68; rr.inputs[2].default_value = 0.78
    L(n.outputs["Fac"], rr.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.7, 0.75, 0.8, 1); em.inputs["Strength"].default_value = 0.35
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    L(rr.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs["Surface"])
    return m
