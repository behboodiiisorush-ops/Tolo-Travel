"""Mohammad's bedroom in the family flat + a strip of the dark hallway (one set for the whole film).

x east, y north, floor z = 0, ceiling 2.6.
    bedroom  x 0–3.6, y 0–4.2. Bed head against the north wall (centre x 2.2). Nightstand + clock west of the bed head.
             Window in the west wall (y 2.2–3.4). Wardrobe in the south-east corner (x 3.0–3.6, y 0.35–1.55).
             Door in the south wall (x 1.0–1.9), open; the light switch beside it (x 0.8).
    hallway  x 0–3.6, y -2.4–0, a faint night light far down to the west (the real mom's room is that way).
"""
import bpy, math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bk as F
sys.path.insert(0, os.path.join(F.B, "cast"))
sys.path.insert(0, os.path.join(F.B, "ghost_house"))
import props as P
from mathutils import Vector

CEIL = 2.6
WT = 0.12
BED = (2.2, 3.12)          # bed centre (x, y); head at the north wall


def wall_x(x, y0, y1, z0, z1, m, holes=(), name="Wall"):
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


def paint(name, rgb, amount=0.3):
    """Matte painted plaster with faint stains."""
    m = F.mat(name, rgb, rough=0.85)
    F.noise_bump(m, scale=40.0, strength=0.05)
    return F.grime(m, tuple(c * 0.7 for c in rgb), scale=1.6, amount=amount)


def build():
    sc = bpy.context.scene
    O = {}
    M_WALL = paint("Bedroom_paint", (0.62, 0.66, 0.68))          # cool grey-blue
    M_HALL = paint("Hall_paint", (0.66, 0.62, 0.55), 0.4)
    M_CEIL = paint("Ceiling_paint", (0.82, 0.82, 0.8), 0.2)
    M_FLOOR = F.grime(P.wood("Parquet", (0.42, 0.28, 0.17), planks=True, rough=0.4, scale=1.4), (0.2, 0.13, 0.08), scale=2.0, amount=0.25)
    M_SKIRT = F.mat("Skirting", (0.85, 0.85, 0.82), rough=0.4)
    M_DOOR = F.grime(F.mat("Door_white", (0.86, 0.85, 0.8), rough=0.35), (0.55, 0.53, 0.48), scale=2.0, amount=0.25)
    M_WOOD = P.wood("Wardrobe_wood", (0.36, 0.24, 0.15), planks=False, rough=0.45)
    M_METAL = F.mat("Handle_metal", (0.7, 0.7, 0.72), rough=0.25, metal=1.0)
    M_GLASS = F.mat("Window_glass", (0.9, 0.93, 0.95), rough=0.03)
    gb = M_GLASS.node_tree.nodes["Principled BSDF"]
    gb.inputs["Transmission Weight"].default_value = 1.0; gb.inputs["IOR"].default_value = 1.5
    M_CURT = F.mat("Curtain", (0.55, 0.58, 0.62), rough=0.9)
    cb = M_CURT.node_tree.nodes["Principled BSDF"]
    cb.inputs["Transmission Weight"].default_value = 0.35
    M_BLANKET = F.grime(F.mat("Blanket", (0.32, 0.36, 0.46), rough=0.95), (0.2, 0.22, 0.3), scale=6.0, amount=0.4)
    F.noise_bump(M_BLANKET, scale=25.0, strength=0.15)

    # ---------------------------------------------------------------- shell
    F.box((1.8, 2.1, -0.05), (3.6, 4.2, 0.1), M_FLOOR, name="Floor")
    F.box((1.8, -1.2, -0.05), (3.6, 2.4, 0.1), M_FLOOR, name="FloorHall")
    F.box((1.8, 0.9, CEIL + 0.05), (3.6, 6.6, 0.1), M_CEIL, name="Ceiling")
    wall_x(0.0, 0.0, 4.2, 0, CEIL, M_WALL, holes=[(2.2, 3.4, 0.9, 2.2)], name="WallW")
    wall_x(3.6, 0.0, 4.2, 0, CEIL, M_WALL, name="WallE")
    wall_y(4.2, 0.0, 3.6, 0, CEIL, M_WALL, name="WallN")
    wall_y(0.0, 0.0, 3.6, 0, CEIL, M_WALL, holes=[(1.0, 1.9, 0.0, 2.1)], name="WallS")
    # hallway beyond the door
    wall_y(-2.4, -3.0, 3.6, 0, CEIL, M_HALL, name="HallS")
    wall_x(3.6, -2.4, 0.0, 0, CEIL, M_HALL, name="HallE")
    F.box((-1.2, -1.2, CEIL + 0.05), (3.6, 2.4, 0.1), M_CEIL, name="HallCeil")
    F.box((-1.2, -1.2, -0.05), (3.6, 2.4, 0.1), M_FLOOR, name="HallFloor2")
    wall_y(0.0, -3.0, 0.0, 0, CEIL, M_HALL, name="HallN")
    # skirting
    for loc, size in (((1.8, 4.13, 0.05), (3.6, 0.02, 0.1)), ((0.07, 2.1, 0.05), (0.02, 4.2, 0.1)),
                      ((3.53, 2.1, 0.05), (0.02, 4.2, 0.1)), ((0.5, 0.07, 0.05), (1.0, 0.02, 0.1)), ((2.75, 0.07, 0.05), (1.7, 0.02, 0.1))):
        F.box(loc, size, M_SKIRT, name="Skirting")
    # door frame + the door leaf (hinged at x 1.0, opened into the room against the wall)
    for loc, size in (((0.97, 0.0, 1.05), (0.06, 0.16, 2.1)), ((1.93, 0.0, 1.05), (0.06, 0.16, 2.1)), ((1.45, 0.0, 2.13), (1.02, 0.16, 0.06))):
        F.box(loc, size, M_DOOR, name="DoorFrame")
    hinge = bpy.data.objects.new("DoorHinge", None); sc.collection.objects.link(hinge)
    hinge.location = (1.0, 0.08, 0.0)
    leaf = F.box((1.45, 0.08, 1.04), (0.88, 0.04, 2.06), M_DOOR, name="DoorLeaf", bevel=0.008)
    F.sphere((1.8, 0.13, 1.0), 0.028, M_METAL, name="DoorKnob").parent = leaf
    leaf.parent = hinge; leaf.matrix_parent_inverse = hinge.matrix_world.inverted()
    hinge.rotation_euler = (0, 0, math.radians(100))
    O["door"] = hinge
    # light switch by the door
    F.box((0.75, 0.07, 1.2), (0.08, 0.015, 0.11), F.mat("Switch", (0.9, 0.9, 0.88), rough=0.4), name="Switch")
    O["switch"] = Vector((0.75, 0.12, 1.2))

    # ---------------------------------------------------------------- window (west) + curtains, night outside
    for loc, size in (((0.0, 2.8, 0.9), (0.16, 1.26, 0.06)), ((0.0, 2.8, 2.2), (0.16, 1.26, 0.06)),
                      ((0.0, 2.2, 1.55), (0.16, 0.06, 1.3)), ((0.0, 3.4, 1.55), (0.16, 0.06, 1.3)), ((0.0, 2.8, 1.55), (0.16, 0.04, 1.3))):
        F.box(loc, size, M_DOOR, name="WinFrame")
    F.box((0.0, 2.8, 1.55), (0.01, 1.2, 1.3), M_GLASS, name="WinGlass")
    F.box((0.1, 2.8, 0.88), (0.22, 1.4, 0.04), M_SKIRT, name="Sill")
    for k, (y0, y1) in enumerate(((1.95, 2.45), (3.15, 3.65))):
        bpy.ops.mesh.primitive_plane_add(size=1)
        c = bpy.context.object; c.name = f"CurtainL{k}"
        c.scale = (1.0, (y1 - y0), 1.75); c.rotation_euler = (math.radians(90), 0, math.radians(90))
        c.location = (0.14, (y0 + y1) / 2, 1.42)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        s = c.modifiers.new("sub", "SUBSURF"); s.levels = 4; s.render_levels = 4; s.subdivision_type = "SIMPLE"
        tx = bpy.data.textures.new(f"curt{k}", "WOOD"); tx.wood_type = "BANDNOISE"; tx.noise_scale = 0.15; tx.turbulence = 2
        d = c.modifiers.new("folds", "DISPLACE"); d.texture = tx; d.strength = 0.05; d.direction = "X"
        c.data.materials.append(M_CURT)
    F.box((0.16, 2.8, 2.32), (0.03, 2.0, 0.03), M_METAL, name="CurtainRod")
    # outside: a far city glow (no real place), cool blue; it lights the room faintly through the curtains
    F.plane((-3.0, 2.8, 1.6), (6.0, 4.0), F.mat("Night_sky", (0.02, 0.025, 0.04), emit=(0.05, 0.07, 0.12), strength=0.6),
            name="NightSky", rot=(90, 0, 90))
    win = F.light("AREA", (-0.6, 2.8, 1.7), 30.0, (0.55, 0.65, 0.95), size=1.2, rot=(0, -90, 0), name="L_window")
    win.data.shape = "RECTANGLE"; win.data.size = 1.1; win.data.size_y = 1.2
    O["window_light"] = win

    # ---------------------------------------------------------------- the bed, blanket, pillows
    bed = F.place("GothicBed_01", (BED[0], BED[1], 0.0), rot_z=0.0, scale=1.0)
    O["bed"] = bed
    # blanket over his legs + body (he lies under it; the POV body itself stays hidden)
    bpy.ops.mesh.primitive_plane_add(size=1)
    bl = bpy.context.object; bl.name = "Blanket"
    bl.scale = (1.55, 1.75, 1.0); bl.location = (BED[0], BED[1] - 0.25, 0.66)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    s = bl.modifiers.new("sub", "SUBSURF"); s.levels = 5; s.render_levels = 5; s.subdivision_type = "SIMPLE"
    bump = bpy.data.objects.new("BlanketBody", None); sc.collection.objects.link(bump)
    bump.location = (BED[0], BED[1] - 0.2, 0.66)
    tx = bpy.data.textures.new("blanket_body", "BLEND"); tx.progression = "SPHERICAL"
    d = bl.modifiers.new("body", "DISPLACE"); d.texture = tx; d.strength = 0.16; d.texture_coords = "OBJECT"
    d.texture_coords_object = bump; bump.scale = (0.32, 0.95, 1.0)
    tx2 = bpy.data.textures.new("blanket_folds", "CLOUDS"); tx2.noise_scale = 0.18
    d2 = bl.modifiers.new("folds", "DISPLACE"); d2.texture = tx2; d2.strength = 0.05
    # drape the edges down over the mattress sides
    vg = bl.vertex_groups.new(name="edge")
    sol = bl.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.03
    bl.data.materials.append(M_BLANKET)
    for p in bl.data.polygons:
        p.use_smooth = True
    O["blanket"] = bl
    M_PIL = F.mat("Pillow", (0.86, 0.86, 0.84), rough=0.9)
    F.noise_bump(M_PIL, scale=18.0, strength=0.1)
    for k, dx in enumerate((-0.33, 0.33)):
        bpy.ops.mesh.primitive_cube_add(location=(BED[0] + dx, BED[1] + 0.78, 0.66))
        pl = bpy.context.object; pl.name = f"Pillow{k}"; pl.scale = (0.32, 0.2, 0.08)
        bpy.ops.object.transform_apply(scale=True)
        s_ = pl.modifiers.new("sub", "SUBSURF"); s_.levels = 3; s_.render_levels = 3
        cs = pl.modifiers.new("cast", "CAST"); cs.factor = 0.35
        pl.data.materials.append(M_PIL)
        for p_ in pl.data.polygons:
            p_.use_smooth = True

    # ---------------------------------------------------------------- nightstand, clock, books
    F.place("ClassicNightstand_01", (1.0, 3.88, 0.0), rot_z=180.0)
    clk = F.box((1.05, 3.78, 0.735), (0.07, 0.17, 0.07), F.mat("Clock_body", (0.03, 0.03, 0.035), rough=0.3), name="Clock", bevel=0.008)
    bpy.ops.object.text_add(location=(1.0865, 3.78, 0.735))
    tx = bpy.context.object; tx.name = "ClockDigits"
    tx.data.body = "03:00"; tx.data.size = 0.045; tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"
    tx.rotation_euler = (math.radians(90), 0, math.radians(90))
    tx.data.materials.append(F.mat("Clock_red", (1.0, 0.05, 0.03), emit=(1.0, 0.06, 0.03), strength=6.0))
    O["clock_digits"] = tx
    cl = F.light("POINT", (1.13, 3.78, 0.74), 0.15, (1.0, 0.1, 0.05), size=0.02, name="L_clock")
    O["clock_light"] = cl
    F.place("book_encyclopedia_set_01", (0.78, 4.0, 0.7), rot_z=180.0, scale=0.6)
    F.place("ceramic_vase_01", (1.15, 4.0, 0.7), scale=0.5)

    # ---------------------------------------------------------------- wardrobe (south-east corner), chair, frame
    M_WD = F.grime(M_WOOD, (0.15, 0.1, 0.06), scale=2.0, amount=0.3)
    F.box((3.3, 0.95, 1.05), (0.6, 1.2, 2.1), M_WD, name="Wardrobe", bevel=0.01)
    for k in range(2):
        F.box((2.995, 0.65 + k * 0.6, 1.08), (0.012, 0.56, 1.95), M_WD, name="WardrobeDoor", bevel=0.004)
        F.box((2.985, 0.92 + k * 0.06, 1.15), (0.02, 0.012, 0.18), M_METAL, name="WardrobeHandle")
    F.place("vintage_suitcase", (3.3, 0.95, 2.1), rot_z=90.0, scale=0.35)
    F.place("dining_chair_02", (0.5, 1.2, 0.0), rot_z=60.0)
    F.place("hanging_picture_frame_01", (3.53, 2.9, 1.55), rot_z=90.0, scale=0.8)
    F.place("wall_clock", (2.2, 0.07, 2.05), rot_z=180.0, scale=0.9)
    F.place("side_table_01", (2.6, -1.9, 0.0))                     # in the hall

    # ---------------------------------------------------------------- lights
    # flush ceiling light (switched by the door)
    F.cyl((1.8, 2.0, CEIL - 0.03), 0.22, 0.05, F.mat("Ceil_lamp", (0.95, 0.95, 0.92), emit=(1.0, 0.93, 0.82), strength=0.0),
          name="CeilLampDisc", verts=48)
    cl2 = F.light("AREA", (1.8, 2.0, CEIL - 0.07), 120.0, (1.0, 0.9, 0.78), size=0.5, rot=(0, 0, 0), name="L_ceiling")
    cl2.data.shape = "DISK"
    cl2.rotation_euler = (math.radians(180), 0, 0)
    O["ceiling_light"] = cl2
    O["ceiling_mat"] = bpy.data.materials["Ceil_lamp"]
    # bedside fill so the start is warm (tiny lamp glow on the nightstand)
    nl = F.light("POINT", (1.05, 3.85, 1.05), 12.0, (1.0, 0.72, 0.45), size=0.15, name="L_bedside")
    O["bedside"] = nl
    # hallway: a faint night light far down to the west, and a dim one by the door for the silhouette
    hl = F.light("POINT", (-2.6, -1.0, 0.35), 3.0, (1.0, 0.6, 0.3), size=0.05, name="L_hall_night")
    O["hall_night"] = hl
    hl2 = F.light("AREA", (1.45, -1.8, 2.4), 6.0, (0.6, 0.65, 0.85), size=1.0, rot=(0, 0, 0), name="L_hall_fill")
    hl2.rotation_euler = (math.radians(180), 0, 0)
    O["hall_fill"] = hl2

    # ---------------------------------------------------------------- ceiling scratches above the bed (shown late)
    rnd = random.Random(7)
    M_SCR = F.grime(F.mat("Scratch", (0.42, 0.4, 0.37), rough=0.95), (0.12, 0.1, 0.09), scale=30.0, amount=0.7)
    sc_objs = []
    for g, (gx, gy, ang) in enumerate(((BED[0] - 0.12, BED[1] - 0.05, -12), (BED[0] + 0.28, BED[1] + 0.35, 9))):
        for k in range(4):                       # four long claw gouges per hand, slightly fanned
            L = rnd.uniform(0.55, 0.8)
            x = gx + k * 0.045
            o = F.box((x, gy + rnd.uniform(-0.04, 0.04), CEIL - 0.0015), (0.006, L, 0.003), M_SCR, name="Scratch",
                      rot=(0, 0, ang + k * 2.5))
            sc_objs.append(o)
    O["scratches"] = sc_objs
    return O
