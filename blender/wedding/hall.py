"""The wedding hall (تالار پذیرایی) of «سکه‌های عروس» — a Tehran wedding hall at night, never used before on the channel.
    import hall; H = hall.build()
Hall: x -7..7, y -6..9, height 4.6.  North (+y) = the bride & groom stage (جایگاه عروس و داماد) with the white
love seat, a flower arch, a fairy-light backdrop with «مبارک باد», and the bride's small table with the khatam coin box.
Centre = the dance floor (dark glossy with a ring of floor lights). West wall: the big gold clock (the clue).
East: the DJ booth (speakers, laptop, LED front). Round guest tables with white cloths, gold chair covers,
centrepieces. Crystal chandeliers, mirrored columns, burgundy drapes, marble floor.
Moving coloured spot lights for the dance (animated in film.py via H["disco"])."""
import os, math, random
try:
    import bpy
    from mathutils import Vector
    import props as P
except ImportError:           # system python: only make_textures() (run: python3 hall.py)
    bpy = None
    Vector = tuple

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
X0, X1, Y0, Y1, HH = -7.0, 7.0, -6.0, 9.0, 4.6
STAGE_Y = 6.6                       # front edge of the stage
STAGE_H = 0.45
BRIDE_TABLE = Vector((1.75, 6.95, STAGE_H))     # top of the bride's little table is at +0.72
BOX = BRIDE_TABLE + Vector((0, 0, 0.74))       # the coin box sits here
CLOCK = Vector((4.6, Y1 - 0.02, 3.0))           # north wall east of the stage, seen behind Mahsa in her selfie
DJ = Vector((5.4, 4.6, 0))
DOOR_X = 1.5                       # the entrance door (south wall)
FLOOR_C = Vector((0, 2.0, 0))       # dance floor centre
FLOOR_R = 3.0
rnd = random.Random(14)
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")


# ------------------------------------------------------------------ textures (PIL, Persian text with raqm)
def make_textures(clock_time="22:14"):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(TEX, exist_ok=True)
    # clock face: ivory, gold Persian numerals, no hands (hands are 3D)
    S = 1024
    im = Image.new("RGB", (S, S), (236, 228, 208))
    d = ImageDraw.Draw(im)
    d.ellipse((20, 20, S - 20, S - 20), outline=(150, 110, 40), width=26)
    f = ImageFont.truetype(FONT, 110, layout_engine=ImageFont.Layout.RAQM)
    for h in range(1, 13):
        a = math.radians(h * 30 - 90)
        x, y = S / 2 + 360 * math.cos(a), S / 2 + 360 * math.sin(a)
        d.text((x, y), str(h).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")), font=f, fill=(120, 85, 25),
               anchor="mm")
    for m in range(60):
        a = math.radians(m * 6 - 90)
        r0 = 455 if m % 5 else 430
        d.line((S / 2 + r0 * math.cos(a), S / 2 + r0 * math.sin(a), S / 2 + 475 * math.cos(a), S / 2 + 475 * math.sin(a)),
               fill=(110, 80, 30), width=6 if m % 5 == 0 else 3)
    im.save(os.path.join(TEX, "clock.png"))
    # backdrop sign «مبارک باد» (glowing warm white on black -> emission)
    im = Image.new("RGB", (2048, 512), (0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((1024, 250), "مبارک باد", font=ImageFont.truetype(FONT, 300, layout_engine=ImageFont.Layout.RAQM),
           fill=(255, 200, 110), anchor="mm", direction="rtl", language="fa",
           stroke_width=6, stroke_fill=(255, 225, 160))
    im.save(os.path.join(TEX, "sign.png"))
    # welcome sign on an easel at the entrance: «خوش آمدید» + made-up names
    im = Image.new("RGB", (768, 1024), (246, 240, 228))
    d = ImageDraw.Draw(im)
    d.rectangle((24, 24, 744, 1000), outline=(190, 150, 70), width=10)
    fa = lambda y, t, s, c: d.text((384, y), t, font=ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM),
                                   fill=c, anchor="mm", direction="rtl", language="fa")
    fa(250, "خوش آمدید", 110, (150, 110, 40))
    fa(470, "جشن عروسی", 80, (80, 60, 40))
    fa(640, "نازنین و سامان", 86, (150, 110, 40))
    fa(820, "۲۴ آذر", 60, (80, 60, 40))
    im.save(os.path.join(TEX, "welcome.png"))
    # DJ booth LED front: an equaliser pattern (animated by an offset in film.py)
    im = Image.new("RGB", (1024, 256), (0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(64):
        h = int(40 + 180 * abs(math.sin(i * 0.7) * math.cos(i * 0.23)))
        c = (int(120 + 135 * (i / 63)), 40, int(255 - 135 * (i / 63)))
        d.rectangle((i * 16 + 2, 256 - h, i * 16 + 13, 252), fill=c)
    im.save(os.path.join(TEX, "led.png"))
    S = 512
    im = Image.new("RGB", (S, S), (70, 38, 18))
    d = ImageDraw.Draw(im)
    step = 32
    cols = [(225, 210, 180), (180, 140, 70), (40, 22, 10), (120, 70, 30)]
    for j in range(-1, S // step + 2):
        for i in range(-1, S // step + 2):
            cx = i * step + (step / 2 if j % 2 else 0)
            cy = j * step * 0.866
            r = step * 0.42
            for k in range(6):
                a0, a1 = math.radians(60 * k), math.radians(60 * k + 60)
                d.polygon([(cx, cy), (cx + r * math.cos(a0), cy + r * math.sin(a0)),
                           (cx + r * math.cos(a1), cy + r * math.sin(a1))], fill=cols[(k + i + j) % 4])
            d.regular_polygon((cx, cy, r * 0.35), 6, fill=(235, 220, 190))
    for y in (0, S - 14):
        d.rectangle((0, y, S, y + 14), fill=(150, 110, 50))
    im.save(os.path.join(TEX, "khatam.png"))


def tex_mat(name, fn, emit=0.0, rough=0.6):
    return P.image(name, os.path.join(TEX, fn), strength=emit, rough=rough)


# ------------------------------------------------------------------ materials
def materials():
    M = {}
    M["marble"] = P.tiles("Marble floor", (0.86, 0.82, 0.74), (0.8, 0.75, 0.66), (0.55, 0.5, 0.42), size=0.8, rough=0.12,
                          gap=0.004)
    M["dance"] = P.mat("Dance floor", (0.05, 0.045, 0.05), rough=0.08)
    M["wall"] = P.grime(P.mat("Wall cream", (0.93, 0.88, 0.78), rough=0.6), scale=2.0, dark=0.93, bump=0.02)
    M["gold"] = P.mat("Gold", (0.95, 0.75, 0.38), rough=0.25, metal=1.0)
    M["mirror"] = P.mat("Mirror column", (0.9, 0.9, 0.92), rough=0.04, metal=1.0)
    M["drape"] = P.grime(P.mat("Burgundy drape", (0.42, 0.05, 0.1), rough=0.55), scale=6, dark=0.75, bump=0.1)
    M["cloth"] = P.mat("Table cloth", (0.97, 0.96, 0.94), rough=0.7)
    M["runner"] = P.mat("Gold runner", (0.85, 0.66, 0.35), rough=0.35, metal=0.4)
    M["chaircover"] = P.mat("Chair cover", (0.96, 0.93, 0.86), rough=0.65)
    M["sash"] = P.mat("Chair sash", (0.82, 0.62, 0.3), rough=0.35, metal=0.3)
    M["sofa"] = P.mat("Love seat", (0.98, 0.97, 0.95), rough=0.5)
    M["crystal"] = P.glass("Crystal", (1.0, 0.98, 0.95), rough=0.0)
    M["bulb"] = P.emit("Warm bulb", (1.0, 0.82, 0.55), 22.0)
    M["fairy"] = P.emit("Fairy lights", (1.0, 0.86, 0.6), 18.0)
    M["backdrop"] = P.grime(P.mat("Backdrop velvet", (0.3, 0.035, 0.07), rough=0.85), scale=5, dark=0.7, bump=0.08)
    M["rose_w"] = P.mat("White rose", (0.98, 0.96, 0.95), rough=0.6)
    M["rose_p"] = P.mat("Pink rose", (0.98, 0.7, 0.78), rough=0.6)
    M["leaf"] = P.mat("Leaf", (0.18, 0.36, 0.16), rough=0.6)
    M["black"] = P.mat("Black gloss", (0.03, 0.03, 0.035), rough=0.25)
    M["speaker"] = P.mat("Speaker grille", (0.08, 0.08, 0.085), rough=0.8)
    M["khatam"] = tex_mat("Khatam box", "khatam.png", rough=0.25)
    M["velvet"] = P.mat("Red velvet", (0.55, 0.04, 0.08), rough=0.9)
    M["coin"] = P.mat("Gold coin", (1.0, 0.8, 0.35), rough=0.2, metal=1.0)
    M["cake"] = P.mat("Cake icing", (0.99, 0.97, 0.93), rough=0.45)
    M["glass"] = P.glass("Glass", (0.96, 0.98, 1.0))
    M["plate"] = P.mat("Plate", (0.97, 0.97, 0.96), rough=0.25)
    M["ceiling"] = P.mat("Ceiling", (0.95, 0.92, 0.86), rough=0.8)
    return M


def arch_ring(c, r, m, n=40, thick=0.06, axis="y", name="ring", start=0, end=math.pi):
    """a ring of small spheres (flower arch / light ring)"""
    out = []
    for k in range(n):
        a = start + (end - start) * k / (n - 1)
        if axis == "y":
            p = c + Vector((r * math.cos(a), 0, r * math.sin(a)))
        else:
            p = c + Vector((r * math.cos(a), r * math.sin(a), 0))
        out.append(P.sphere(p, thick, m, name))
    return out


def join(objs, name):
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


def torus(c, R, r, m, name="torus"):
    bpy.ops.mesh.primitive_torus_add(location=c, major_radius=R, minor_radius=r, major_segments=64, minor_segments=8)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def glow_text(name, fn, strength):
    """emission letters on a transparent background (image luminance = alpha)"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(TEX, fn), check_existing=True)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(t.outputs["Color"], e.inputs["Color"])
    nt.links.new(t.outputs["Color"], bw.inputs["Color"])
    nt.links.new(bw.outputs["Val"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(e.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def chandelier(c, M, r=0.9):
    parts = [P.cyl(c + Vector((0, 0, 0.9)), c + Vector((0, 0, 0.05)), 0.02, M["gold"], "chain")]
    for ring, (rr, z) in enumerate(((r, 0.0), (r * 0.65, -0.32), (r * 0.35, -0.6))):
        n = int(18 + 10 * rr)
        for k in range(n):
            a = 2 * math.pi * k / n
            p = c + Vector((rr * math.cos(a), rr * math.sin(a), z))
            for j in range(3):
                parts.append(P.sphere(p + Vector((0, 0, -0.07 * j)), 0.025, M["crystal"], "crystal"))
        parts.append(torus(c + Vector((0, 0, z)), rr, 0.025, M["gold"], "ring"))
        for k in range(6):                                        # gold arms to the centre
            a = math.pi * k / 3
            parts.append(P.cyl(c + Vector((0, 0, z + 0.05)), c + Vector((rr * math.cos(a), rr * math.sin(a), z)), 0.012,
                               M["gold"], "arm", 6))
    crys = join(parts, "Chandelier")
    bpy.ops.object.light_add(type="POINT", location=c + Vector((0, 0, -0.25)))
    L = bpy.context.object
    L.data.energy, L.data.color, L.data.shadow_soft_size = 180, (1.0, 0.8, 0.55), 0.6
    core = P.sphere(c + Vector((0, 0, -0.25)), 0.18, M["bulb"], "Chandelier glow")
    return crys, L


def guest_table(c, M, guests=True):
    objs = [P.cyl(c, c + Vector((0, 0, 0.75)), 0.85, M["cloth"], "table cloth", 40)]
    objs.append(P.cyl(c + Vector((0, 0, 0.75)), c + Vector((0, 0, 0.77)), 0.88, M["cloth"], "table top", 40))
    objs.append(P.cyl(c + Vector((0, 0, 0.77)), c + Vector((0, 0, 0.775)), 0.5, M["runner"], "runner", 40))
    # centrepiece: gold stand + flowers
    objs.append(P.cyl(c + Vector((0, 0, 0.77)), c + Vector((0, 0, 1.15)), 0.03, M["gold"], "stand"))
    for k in range(14):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, 0.16)
        objs.append(P.sphere(c + Vector((r * math.cos(a), r * math.sin(a), 1.2 + rnd.uniform(-0.04, 0.06))), 0.05,
                             M["rose_w"] if k % 3 else M["rose_p"], "rose"))
    for k in range(8):                                           # plates + glasses
        a = 2 * math.pi * k / 8
        p = c + Vector((0.62 * math.cos(a), 0.62 * math.sin(a), 0.775))
        objs.append(P.cyl(p, p + Vector((0, 0, 0.012)), 0.12, M["plate"], "plate", 24))
        g = c + Vector((0.45 * math.cos(a + 0.3), 0.45 * math.sin(a + 0.3), 0.775))
        objs.append(P.cyl(g, g + Vector((0, 0, 0.13)), 0.032, M["glass"], "glass", 12))
    t = join(objs, "Guest table")
    chairs = []
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        p = c + Vector((1.12 * math.cos(a), 1.12 * math.sin(a), 0))
        # covered banquet chair, built facing -X (towards the table) at the origin
        parts = [P.box((0, 0, 0.47), (0.46, 0.46, 0.06), M["chaircover"], "seat", bevel=0.025),
                 P.box((0, 0, 0.23), (0.47, 0.47, 0.44), M["chaircover"], "skirt", bevel=0.02),
                 P.box((0.2, 0, 0.85), (0.07, 0.44, 0.72), M["chaircover"], "back", bevel=0.03),
                 P.box((0.21, 0, 0.72), (0.09, 0.47, 0.1), M["sash"], "sash", bevel=0.01),
                 P.sphere((0.27, 0, 0.72), 0.06, M["sash"], "bow", scale=(0.6, 1.6, 1.0))]
        ch = join(parts, "Chair")
        ch.location = p
        ch.rotation_euler.z = a
        chairs.append(ch)
    return t, chairs


def build(clock_time="22:14"):
    if not os.path.exists(os.path.join(TEX, "clock.png")):
        raise SystemExit("run `python3 hall.py` first (makes the textures with Pillow + raqm)")
    M = materials()
    sc = bpy.context.scene
    W, L = X1 - X0, Y1 - Y0
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    P.plane((cx, cy, 0), (W, L), M["marble"], name="Floor")
    P.plane((cx, cy, HH), (W, L), M["ceiling"], rot=(math.pi, 0, 0), name="Ceiling")
    # walls with a gold cornice and dado rail
    for name, loc, size, rot in (("Wall N", (cx, Y1, HH / 2), (W, HH), (math.pi / 2, 0, 0)),
                                 ("Wall S", (cx, Y0, HH / 2), (W, HH), (math.pi / 2, 0, math.pi)),
                                 ("Wall W", (X0, cy, HH / 2), (L, HH), (math.pi / 2, 0, -math.pi / 2)),
                                 ("Wall E", (X1, cy, HH / 2), (L, HH), (math.pi / 2, 0, math.pi / 2))):
        P.plane(loc, size, M["wall"], rot=rot, name=name)
    for z, h in ((HH - 0.12, 0.18), (1.0, 0.05), (0.06, 0.12)):
        P.box((cx, Y0 + 0.03, z), (W, 0.06, h), M["gold"], "rail S")
        P.box((X0 + 0.03, cy, z), (0.06, L, h), M["gold"], "rail W")
        P.box((X1 - 0.03, cy, z), (0.06, L, h), M["gold"], "rail E")
        for xa, xb in ((X0, -3.2), (3.2, X1)):
            P.box(((xa + xb) / 2, Y1 - 0.03, z), (xb - xa, 0.06, h), M["gold"], "rail N")
    # wall panels (gold frames) on W and E walls
    for y in range(-4, 9, 3):
        for x, s in ((X0 + 0.035, 1), (X1 - 0.035, -1)):
            for dz in (1.25, 3.9):
                P.box((x, y, dz), (0.03, 2.2, 0.035), M["gold"], "panel")
            for dy in (-1.1, 1.1):
                P.box((x, y + dy, 2.575), (0.03, 0.035, 2.65), M["gold"], "panel")
    # burgundy drapes between the panels, gathered with gold tie-backs
    for y in (-5.0, -2.0, 1.0, 5.5):
        for x in (X0 + 0.12, X1 - 0.12):
            for k in range(7):
                P.cyl((x, y - 0.3 + k * 0.1, 0.02), (x, y - 0.3 + k * 0.1, HH - 0.2), 0.07, M["drape"], "drape fold", 10)
            P.cyl((x, y - 0.4, 1.3), (x, y + 0.4, 1.3), 0.035, M["gold"], "tie")
    # mirrored columns with gold capitals
    cols = []
    for x in (-4.2, 4.2):
        for y in (-2.5, 1.5, 5.5):
            cols.append(P.cyl((x, y, 0), (x, y, HH), 0.28, M["mirror"], "Column", 8))
            P.cyl((x, y, HH - 0.35), (x, y, HH), 0.36, M["gold"], "capital", 24)
            P.cyl((x, y, 0), (x, y, 0.25), 0.36, M["gold"], "base", 24)
    # dance floor: dark gloss disc with a ring of floor lights
    dfl = P.cyl(FLOOR_C, FLOOR_C + Vector((0, 0, 0.012)), FLOOR_R, M["dance"], "Dance floor", 64)
    for p_ in dfl.data.polygons:                  # flat normals: smooth caps gave radial light streaks
        p_.use_smooth = False
    ring = arch_ring(FLOOR_C + Vector((0, 0, 0.02)), FLOOR_R - 0.08, M["fairy"], n=60, thick=0.025, axis="z",
                     name="floor light", start=0, end=2 * math.pi)
    join(ring, "Floor lights")
    # ---------------------------------------------------------------- the stage
    P.box((0, (STAGE_Y + Y1) / 2, STAGE_H / 2), (6.4, Y1 - STAGE_Y, STAGE_H), M["cloth"], "Stage", bevel=0.02)
    P.box((0, STAGE_Y - 0.25, 0.08), (2.2, 0.5, 0.16), M["cloth"], "Stage step", bevel=0.01)
    P.box((0, STAGE_Y - 0.02, STAGE_H - 0.03), (6.4, 0.05, 0.06), M["gold"], "Stage trim")
    # fairy-light backdrop (vertical strings) + sign
    strings = []
    for k in range(48):
        x = -3.0 + 6.0 * k / 47
        for j in range(22):
            strings.append(P.sphere((x, Y1 - 0.12, STAGE_H + 0.25 + j * 0.17 + 0.05 * math.sin(k)), 0.018, M["fairy"],
                                    "bulb"))
    join(strings, "Fairy curtain")
    P.box((0, Y1 - 0.06, HH / 2), (6.4, 0.04, HH), M["backdrop"], "Backdrop")
    for k in range(40):                                           # velvet folds
        x = -3.15 + 6.3 * k / 39
        P.cyl((x, Y1 - 0.08, 0.0), (x, Y1 - 0.08, HH), 0.045, M["backdrop"], "fold", 8)
    P.plane((0, Y1 - 0.18, 3.55), (2.6, 0.65), glow_text("Sign", "sign.png", 8.0), rot=(math.pi / 2, 0, 0), name="Sign")
    # flower arch over the love seat
    arch = arch_ring(Vector((0, 8.0, STAGE_H)), 1.75, M["rose_w"], n=70, thick=0.09, name="arch rose")
    arch += arch_ring(Vector((0, 7.95, STAGE_H)), 1.7, M["rose_p"], n=40, thick=0.07, name="arch rose")
    arch += arch_ring(Vector((0, 8.05, STAGE_H)), 1.8, M["leaf"], n=50, thick=0.06, name="arch leaf")
    join(arch, "Flower arch")
    # love seat (white, gold frame)
    s = [P.box((0, 8.1, STAGE_H + 0.42), (1.7, 0.75, 0.2), M["sofa"], "seat", bevel=0.06),
         P.box((0, 8.45, STAGE_H + 0.85), (1.8, 0.18, 0.95), M["sofa"], "back", bevel=0.08),
         P.box((-0.9, 8.1, STAGE_H + 0.6), (0.16, 0.75, 0.45), M["sofa"], "arm", bevel=0.06),
         P.box((0.9, 8.1, STAGE_H + 0.6), (0.16, 0.75, 0.45), M["sofa"], "arm", bevel=0.06),
         P.box((0, 8.55, STAGE_H + 1.36), (1.9, 0.06, 0.08), M["gold"], "crest", bevel=0.02),
         P.box((0, 8.1, STAGE_H + 0.16), (1.8, 0.8, 0.32), M["gold"], "base", bevel=0.03)]
    join(s, "Love seat")
    # the bride's small table + the khatam coin box (lid open showing red velvet and gold coins)
    bt = BRIDE_TABLE
    tb = [P.cyl(bt, bt + Vector((0, 0, 0.7)), 0.04, M["gold"], "leg"),
          P.cyl(bt + Vector((0, 0, 0.7)), bt + Vector((0, 0, 0.72)), 0.32, M["cloth"], "top", 32),
          P.cyl(bt, bt + Vector((0, 0, 0.03)), 0.2, M["gold"], "foot", 24)]
    join(tb, "Bride table")
    box_ = P.box(BOX + Vector((0, 0, 0.055)), (0.26, 0.18, 0.11), M["khatam"], "Coin box", bevel=0.008)
    velvet = P.box(BOX + Vector((0, 0, 0.108)), (0.235, 0.155, 0.006), M["velvet"], "Coin velvet")
    lid = P.box((0, 0, 0.09), (0.26, 0.014, 0.18), M["khatam"], "Coin lid", bevel=0.005)   # origin = the hinge
    lid.location = BOX + Vector((0, 0.09, 0.11))        # (props.box bakes its location into the mesh; origin stays at 0)
    lid.rotation_euler.x = -0.4
    coins = []
    for i in range(10):
        p = BOX + Vector((-0.09 + 0.045 * (i % 5), -0.035 + 0.07 * (i // 5), 0.113))
        coins.append(P.cyl(p, p + Vector((0, 0, 0.004)), 0.018, M["coin"], "coin", 20))
    coins = join(coins, "Coins")
    flowers = [P.sphere(bt + Vector((-0.18 + 0.05 * k, 0.18, 0.78 + 0.03 * (k % 2))), 0.045,
                        M["rose_p"] if k % 2 else M["rose_w"], "bouquet") for k in range(7)]
    join(flowers, "Bride bouquet")
    # the wedding cake on a side table (west of the stage)
    ck = Vector((-2.4, 6.0, 0))
    cake = [P.cyl(ck, ck + Vector((0, 0, 0.75)), 0.45, M["cloth"], "cake table", 32)]
    for i, (r, h) in enumerate(((0.32, 0.22), (0.24, 0.2), (0.16, 0.18), (0.1, 0.15))):
        z = 0.75 + sum(hh for rr, hh in ((0.32, 0.22), (0.24, 0.2), (0.16, 0.18), (0.1, 0.15))[:i])
        cake.append(P.cyl(ck + Vector((0, 0, z)), ck + Vector((0, 0, z + h)), r, M["cake"], "tier", 40))
        cake.append(P.cyl(ck + Vector((0, 0, z + 0.01)), ck + Vector((0, 0, z + 0.035)), r + 0.005, M["gold"], "band", 40))
    join(cake, "Cake")
    # ---------------------------------------------------------------- the DJ booth (east)
    d = DJ
    booth = [P.box(d + Vector((0, 0, 0.55)), (0.8, 1.8, 1.1), M["black"], "booth", bevel=0.02)]
    led = P.plane(d + Vector((-0.405, 0, 0.55)), (1.7, 0.9), tex_mat("LED", "led.png", emit=4.0),
                  rot=(math.pi / 2, 0, -math.pi / 2), name="DJ LED")
    booth.append(P.box(d + Vector((0.05, 0, 1.13)), (0.5, 0.7, 0.05), M["black"], "mixer"))
    booth.append(P.box(d + Vector((0.05, 0.55, 1.2)), (0.3, 0.38, 0.02), M["black"], "laptop"))
    for y in (-1.6, 1.6):
        booth.append(P.box(d + Vector((0.1, y, 0.75)), (0.5, 0.55, 1.5), M["speaker"], "speaker", bevel=0.02))
        booth.append(P.cyl(d + Vector((-0.16, y, 0.5)), d + Vector((-0.16 - 0.01, y, 0.5)), 0.18, M["black"], "cone", 24))
        booth.append(P.cyl(d + Vector((-0.16, y, 1.1)), d + Vector((-0.16 - 0.01, y, 1.1)), 0.1, M["black"], "cone", 24))
    join(booth, "DJ booth")
    # ---------------------------------------------------------------- the clock (the clue): north wall, east of the stage
    # faces -Y (into the room); looking at it (towards +Y) the viewer's right is +X = "3". Hands turn on pivots (keyed
    # in film.py with set_clock()).
    C_ = CLOCK
    face = P.cyl(C_ + Vector((0, -0.03, 0)), C_ + Vector((0, -0.06, 0)), 0.44,
                 tex_mat("Clock face", "clock.png", rough=0.4), "Clock face", 48)
    _uv_disc(face, C_)
    P.cyl(C_ + Vector((0, 0.01, 0)), C_ + Vector((0, -0.035, 0)), 0.5, M["gold"], "Clock back", 48)
    torus(C_ + Vector((0, -0.06, 0)), 0.46, 0.035, M["gold"], "Clock rim").rotation_euler.x = math.pi / 2
    hands = []
    for nm, L_, w in (("hour", 0.24, 0.025), ("minute", 0.36, 0.016)):
        piv = P.empty(f"Clock {nm} pivot", C_ + Vector((0, -0.07 - (0.006 if nm == "minute" else 0), 0)))
        h = P.cyl(piv.location, piv.location + Vector((0, 0, L_)), w, M["black"], f"Clock {nm} hand", 8)
        P.parent_keep(h, piv)
        hands.append(piv)
    P.sphere(C_ + Vector((0, -0.08, 0)), 0.03, M["gold"], "Clock pin")
    set_clock(hands, clock_time)
    # ---------------------------------------------------------------- guest tables
    tables = []
    for c in ((-5.0, -3.5), (-5.0, 0.2), (-5.0, 4.0), (5.2, -3.5), (5.2, 0.5), (-2.0, -4.6), (2.0, -4.6),
              (-2.6, -1.6), (2.6, -1.4)):
        tables.append(guest_table(Vector((c[0], c[1], 0)), M))
    # the entrance: a tall double door in the south wall (dark wood, gold handles) with a gold frame
    dx = DOOR_X
    wd = P.wood("Door wood", (0.3, 0.17, 0.09), planks=False, rough=0.3)
    for sx in (-1, 1):
        P.box((dx + sx * 0.5, Y0 + 0.04, 1.3), (0.98, 0.06, 2.6), wd, "Door leaf", bevel=0.01)
        for zz in (0.75, 1.85):
            P.box((dx + sx * 0.5, Y0 + 0.075, zz), (0.7, 0.012, 0.8), wd, "Door panel", bevel=0.008)
        P.cyl((dx + sx * 0.08, Y0 + 0.08, 1.05), (dx + sx * 0.08, Y0 + 0.08, 1.35), 0.015, M["gold"], "Door handle", 10)
    P.box((dx, Y0 + 0.05, 2.68), (2.2, 0.1, 0.16), M["gold"], "Door frame")
    for sx in (-1, 1):
        P.box((dx + sx * 1.05, Y0 + 0.05, 1.3), (0.1, 0.1, 2.7), M["gold"], "Door frame")
    # welcome easel at the south door
    ez = Vector((-1.2, Y0 + 0.9, 0))
    for dx in (-0.25, 0.25):
        P.cyl(ez + Vector((dx, 0.1, 0)), ez + Vector((dx * 0.6, 0, 1.6)), 0.02, M["gold"], "easel")
    P.plane(ez + Vector((0, 0.02, 1.2)), (0.6, 0.8), tex_mat("Welcome", "welcome.png"), rot=(math.pi / 2 - 0.12, 0, math.pi),
            name="Welcome sign")
    # ---------------------------------------------------------------- lights
    chand = [chandelier(Vector((x, y, HH - 1.0)), M, 0.9) for x, y in ((0, 2.0), (-4.6, -1.0), (4.6, -1.0), (0, -3.8))]
    P.area_light((0, 6.2, 4.2), (0, 7.8, 0.5), 420, size=4.5, size_y=2.0, color=(1.0, 0.86, 0.7), name="Stage wash")
    P.area_light((0, 0, 4.4), (0, 0, 0), 180, size=10, size_y=12, color=(1.0, 0.82, 0.62), name="Hall fill")
    disco = []
    for k, col in enumerate(((1.0, 0.15, 0.6), (0.2, 0.4, 1.0), (0.2, 1.0, 0.5), (1.0, 0.6, 0.1), (0.7, 0.2, 1.0))):
        bpy.ops.object.light_add(type="SPOT", location=(-3 + 1.5 * k, 2.0 + (k % 2) * 1.4, HH - 0.1))
        s = bpy.context.object
        s.name = f"Disco {k}"
        s.data.energy, s.data.color, s.data.spot_size, s.data.spot_blend = 0.0, col, math.radians(24), 0.3
        disco.append(s)
    # world: dark night outside (no windows: a hall)
    w = bpy.data.worlds.new("Hall world"); sc.world = w
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.018, 0.016, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.3
    return dict(M=M, box=box_, velvet=velvet, lid=lid, coins=coins, clock=face, hands=hands, disco=disco,
                chandeliers=chand, tables=tables, led=led, cols=cols)


def set_clock(hands, hhmm, frame=None):
    """turn the hands to "HH:MM" (minutes may be fractional); key them on `frame` if given"""
    hh, mm = hhmm.split(":")
    hh, mm = int(hh), float(mm)
    for piv, ang in zip(hands, ((hh % 12 + mm / 60) * 30, mm * 6)):
        piv.rotation_euler.y = math.radians(ang)
        if frame is not None:
            piv.keyframe_insert("rotation_euler", index=1, frame=frame)


def _uv_disc(o, c):
    """planar UVs for the clock face cap (faces -Y): u from x, v from z"""
    bpy.context.view_layer.update()
    me = o.data
    lay = me.uv_layers[0] if me.uv_layers else me.uv_layers.new()
    mw = o.matrix_world
    for poly in me.polygons:
        for li in poly.loop_indices:
            p = mw @ me.vertices[me.loops[li].vertex_index].co
            lay.data[li].uv = (0.5 + (p.x - c.x) / 0.88, 0.5 + (p.z - c.z) / 0.88)


if __name__ == "__main__" and bpy is None:
    make_textures()
