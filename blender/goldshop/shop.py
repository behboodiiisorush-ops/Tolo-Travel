"""SET-GOLDSHOP-01 — «گالری طلای مهتاب», a gold shop in a Tehran shopping arcade (پاساژ) at evening.
New location for the channel. Persian signs, made-up shop name, no logos.
    python3 shop.py          (system python: textures with Pillow + raqm)
    import shop; S = shop.build()   (inside bpy)
Shop: x -3..3, y 0..6, height 3.1.  South (y=0) = glass shop front + door (x 1.4..2.4) onto the arcade corridor.
Customers stand at y 2.4..3.4 in front of the long glass counter (y 3.4..4.0, x -2.6..2.6); the seller behind it.
North wall = one big MIRROR (the clue: Mahsa's hand is seen in it for 2 frames) with glass shelves of gold sets.
Side walls = wall cases with mirror backs, rows of bangles and necklaces. Recessed down-lights everywhere.
CCTV domes in two corners, the CCTV monitor on the back counter."""
import os, math, random
try:
    import bpy
    from mathutils import Vector, Matrix
    import props as P
except ImportError:
    bpy = None
    Vector = lambda *a: None

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
X0, X1, Y0, Y1, HH = -3.0, 3.0, 0.0, 6.0, 3.1
CNT_Y0, CNT_Y1, CNT_H = 3.4, 4.0, 1.0          # the long glass counter
DOOR_X0, DOOR_X1 = 1.4, 2.4
TOP = CNT_H + 0.012                            # trays lie on the counter glass
TRAY_POS = {"sets": Vector((-1.2, 3.62, TOP)), "rings": Vector((0.0, 3.62, TOP)), "bangles": Vector((1.2, 3.62, TOP))}
rnd = random.Random(7)
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


# ------------------------------------------------------------------ textures (system python)
def make_textures():
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    os.makedirs(TEX, exist_ok=True)
    F = lambda s: ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
    kw = dict(direction="rtl", language="fa", anchor="mm")
    # shop sign (light box over the shop front, seen from the arcade and through the glass)
    im = Image.new("RGB", (2400, 420), (12, 10, 8))
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, 2386, 406), outline=(212, 170, 80), width=10)
    d.text((1200, 175), "گالری طلای مهتاب", font=F(190), fill=(240, 200, 105), **kw)
    d.text((1200, 335), "طلا و جواهر  •  سکه  •  سرویس عروس", font=F(78), fill=(225, 220, 205), **kw)
    im.save(os.path.join(TEX, "sign.png"))
    # today's gold price board (LED style, green/red numbers)
    im = Image.new("RGB", (900, 1100), (6, 8, 10))
    d = ImageDraw.Draw(im)
    d.text((450, 80), "نرخ امروز", font=F(84), fill=(255, 205, 90), **kw)
    rows = [("طلای ۱۸ عیار (گرم)", "۷٬۴۸۰٬۰۰۰"), ("طلای ۲۴ عیار (گرم)", "۹٬۹۶۰٬۰۰۰"), ("سکه امامی", "۹۱٬۵۰۰٬۰۰۰"),
            ("نیم سکه", "۵۰٬۲۰۰٬۰۰۰"), ("ربع سکه", "۲۹٬۸۰۰٬۰۰۰"), ("سکه گرمی", "۱۵٬۶۰۰٬۰۰۰")]
    for i, (a, b) in enumerate(rows):
        y = 230 + i * 140
        d.line((40, y - 62, 860, y - 62), fill=(40, 44, 48), width=3)
        d.text((850, y), a, font=F(52), fill=(230, 230, 230), direction="rtl", language="fa", anchor="rm")
        d.text((50, y), b, font=F(56), fill=(90, 255, 120) if i % 2 == 0 else (255, 90, 80), anchor="lm")
    im.save(os.path.join(TEX, "prices.png"))
    # CCTV monitor: 4 grey camera views with Persian labels and a timestamp
    im = Image.new("RGB", (1280, 720), (8, 8, 8))
    d = ImageDraw.Draw(im)
    labels = ["دوربین ۱ — ورودی", "دوربین ۲ — پیشخوان", "دوربین ۳ — ویترین", "دوربین ۴ — پاساژ"]
    for k in range(4):
        x, y = (k % 2) * 640, (k // 2) * 360
        g = Image.new("RGB", (632, 352), (70, 72, 70))
        gd = ImageDraw.Draw(g)
        for _ in range(40):
            xx, yy = rnd.randrange(632), rnd.randrange(352)
            gd.rectangle((xx, yy, xx + rnd.randrange(30, 140), yy + rnd.randrange(20, 90)),
                         fill=tuple([rnd.randrange(55, 120)] * 3))
        g = g.filter(ImageFilter.GaussianBlur(6))
        im.paste(g, (x + 4, y + 4))
        d.text((x + 620, y + 30), labels[k], font=F(30), fill=(255, 255, 255), direction="rtl", language="fa", anchor="rm")
        d.text((x + 20, y + 330), "۱۴۰۵/۰۹/۲۴  ۱۹:۴۲", font=F(26), fill=(255, 255, 255), anchor="lm")
    im.save(os.path.join(TEX, "cctv.png"))
    # small counter cards: «فروش ویژه»
    im = Image.new("RGB", (600, 300), (250, 246, 236))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 592, 292), outline=(180, 140, 60), width=8)
    d.text((300, 110), "سرویس عروس", font=F(78), fill=(120, 20, 30), **kw)
    d.text((300, 215), "اجرت ویژه", font=F(56), fill=(150, 110, 40), **kw)
    im.save(os.path.join(TEX, "card.png"))
    # opposite shops in the arcade (blurred through the glass): a phone shop and a clothes shop
    for fn, name, col in (("arc1.png", "موبایل پارسیان", (30, 70, 140)), ("arc2.png", "پوشاک نگار", (120, 40, 70))):
        im = Image.new("RGB", (1600, 900), (225, 222, 215))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 1600, 170), fill=col)
        d.text((800, 88), name, font=F(110), fill=(255, 255, 255), **kw)
        d.rectangle((60, 220, 1540, 900), fill=(190, 200, 205))
        for k in range(9):
            xx = 120 + k * 160
            d.rectangle((xx, 300 + (k % 3) * 30, xx + 110, 700), fill=tuple(rnd.randrange(80, 230) for _ in range(3)))
        im.save(os.path.join(TEX, fn))


# ------------------------------------------------------------------ helpers
def tex_mat(name, fn, emit=0.0, rough=0.6):
    return P.image(name, os.path.join(TEX, fn), strength=emit, rough=rough)


def torus(c, R, r, m, name="torus", rot=(0, 0, 0), seg=(48, 8)):
    bpy.ops.mesh.primitive_torus_add(location=c, rotation=rot, major_radius=R, minor_radius=r,
                                     major_segments=seg[0], minor_segments=seg[1])
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def inst(proto, loc, rot=(0, 0, 0), name=None, scale=1.0):
    """linked duplicate (shares the mesh): lots of gold without lots of memory"""
    o = bpy.data.objects.new(name or proto.name, proto.data)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.scale = loc, rot, (scale, scale, scale)
    return o


def join(objs, name):
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


def chain(points, m, r=0.0016, name="chain"):
    """a necklace chain: a bevelled poly curve through the points"""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = r, 2
    sp = cu.splines.new("NURBS")
    sp.points.add(len(points) - 1)
    for p_, q in zip(sp.points, points):
        p_.co = (q[0], q[1], q[2], 1)
    sp.use_endpoint_u, sp.order_u = True, 3
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def materials():
    M = {}
    M["floor"] = P.tiles("Stone floor", (0.93, 0.91, 0.87), (0.88, 0.86, 0.82), (0.7, 0.68, 0.64), size=0.6, rough=0.08,
                         gap=0.003)
    M["wall"] = P.mat("Wall beige", (0.86, 0.8, 0.7), rough=0.5)
    M["ceiling"] = P.mat("Ceiling", (0.9, 0.88, 0.84), rough=0.8)
    M["gold"] = P.mat("Gold 18k", (1.0, 0.77, 0.36), rough=0.14, metal=1.0)
    M["gold_r"] = P.mat("Rose gold", (1.0, 0.66, 0.52), rough=0.16, metal=1.0)
    M["gold_y"] = P.mat("Gold 24k", (1.0, 0.72, 0.22), rough=0.12, metal=1.0)
    M["trim"] = P.mat("Brass trim", (0.85, 0.66, 0.34), rough=0.3, metal=1.0)
    M["mirror"] = P.mat("Mirror", (0.95, 0.95, 0.96), rough=0.0, metal=1.0)
    M["glass"] = P.glass("Display glass", (0.97, 0.99, 1.0), rough=0.0)
    M["velvet_r"] = P.mat("Velvet red", (0.5, 0.03, 0.07), rough=0.95)
    M["velvet_b"] = P.mat("Velvet navy", (0.05, 0.07, 0.22), rough=0.95)
    M["velvet_k"] = P.mat("Velvet black", (0.03, 0.03, 0.035), rough=0.95)
    M["cream"] = P.mat("Cream lacquer", (0.92, 0.88, 0.8), rough=0.25)
    M["wood"] = P.mat("Back counter lacquer", (0.2, 0.06, 0.08), rough=0.2)
    M["led"] = P.emit("Downlight", (1.0, 0.96, 0.9), 25.0)
    M["strip"] = P.emit("LED strip", (1.0, 0.92, 0.8), 12.0)
    M["gem_w"] = P.glass("Diamond", (1.0, 1.0, 1.0), rough=0.0)
    M["gem_r"] = P.mat("Ruby", (0.75, 0.02, 0.08), rough=0.05, trans=0.6)
    M["gem_g"] = P.mat("Emerald", (0.02, 0.5, 0.25), rough=0.05, trans=0.6)
    M["black"] = P.mat("Black plastic", (0.03, 0.03, 0.035), rough=0.35)
    M["white_p"] = P.mat("White plastic", (0.93, 0.93, 0.92), rough=0.35)
    M["metal"] = P.mat("Steel", (0.7, 0.7, 0.72), rough=0.3, metal=1.0)
    M["arcade_floor"] = P.tiles("Arcade floor", (0.78, 0.74, 0.68), (0.7, 0.66, 0.6), (0.5, 0.47, 0.43), size=0.5,
                                rough=0.2)
    return M


def protos(M):
    """the gold pieces, built once at the origin (hidden) and instanced"""
    hide = []
    G = {}
    G["bangle"] = torus((0, 0, -20), 0.034, 0.0035, M["gold"], "proto bangle")
    G["bangle_r"] = torus((0, 0, -20), 0.034, 0.0035, M["gold_r"], "proto bangle rose")
    r1 = torus((0, 0, 0), 0.0095, 0.0017, M["gold"], "proto ring", rot=(math.pi / 2, 0, 0), seg=(32, 6))
    g1 = P.sphere((0, 0, 0.0115), 0.0032, M["gem_w"], "gem")
    G["ring"] = join([r1, g1], "proto ring")
    r2 = torus((0, 0, 0), 0.0095, 0.0019, M["gold"], "proto ring red", rot=(math.pi / 2, 0, 0), seg=(32, 6))
    g2 = P.sphere((0, 0, 0.012), 0.0036, M["gem_r"], "gem")
    G["ring_red"] = join([r2, g2], "proto ring red")
    G["band"] = torus((0, 0, 0), 0.0095, 0.0022, M["gold_y"], "proto band", rot=(math.pi / 2, 0, 0), seg=(32, 6))
    G["coin"] = P.cyl((0, 0, 0), (0, 0, 0.0018), 0.0115, M["gold_y"], "proto coin", 24)
    G["coin_big"] = P.cyl((0, 0, 0), (0, 0, 0.002), 0.0145, M["gold_y"], "proto coin big", 24)
    for g in G.values():
        g.location.z -= 20
        hide.append(g)
    for g in hide:
        g.hide_render = g.hide_viewport = True
    return G


def ring_tray(c, M, G, mvel, rows=3, cols=8, kinds=("ring", "ring_red", "band"), name="Ring tray", skip=()):
    """a velvet tray with slit rows; rings stand in the slits. Returns (tray, {(row,col): ring})"""
    w, d = 0.38, 0.24
    tray = P.box(c + Vector((0, 0, 0.012)), (w, d, 0.024), mvel, name, bevel=0.006)
    P.box(c + Vector((0, 0, 0.004)), (w + 0.01, d + 0.01, 0.008), M["trim"], name + " rim")
    rings = {}
    for i in range(rows):
        y = c.y - d / 2 + d * (i + 0.5) / rows
        P.box(Vector((c.x, y, c.z + 0.026)), (w - 0.03, 0.012, 0.006), mvel, "slit")
        for j in range(cols):
            if (i, j) in skip:
                continue
            x = c.x - w / 2 + 0.03 + (w - 0.06) * j / (cols - 1)
            k = kinds[(i * cols + j) % len(kinds)]
            rings[(i, j)] = inst(G[k], Vector((x, y, c.z + 0.038)), (0, 0, rnd.uniform(-0.15, 0.15)), f"{name} ring {i}{j}")
    return tray, rings


def necklace(c, mgold, drop=0.11, width=0.09, gem=None, out=Vector((0, -1, 0)), name="necklace"):
    """a necklace hanging in a U on a vertical velvet board; `out` = the board's front normal"""
    side = Vector((0, 0, 1)).cross(out).normalized()
    pts = [tuple(c + side * (width * math.cos(math.pi * k / 12)) - Vector((0, 0, drop * math.sin(math.pi * k / 12) ** 0.8)))
           for k in range(13)]
    chain(pts, mgold, 0.0017, name)
    p = c - Vector((0, 0, drop + 0.018)) + out * 0.004
    P.sphere(p, 0.014, mgold, name + " pendant", scale=(1 if abs(out.y) > 0.5 else 0.35, 0.35 if abs(out.y) > 0.5 else 1, 1.2))
    if gem:
        P.sphere(p + out * 0.005, 0.0065, gem, name + " stone")


def bangle_tower(c, M, G, n=18, mvel=None, name="bangle tower"):
    """the classic Iranian stack: a velvet post with bangles stacked on it"""
    P.cyl(c, c + Vector((0, 0, 0.015)), 0.05, M["velvet_k"], name + " foot", 24)
    P.cyl(c, c + Vector((0, 0, 0.02 + n * 0.0075)), 0.016, mvel or M["velvet_r"], name + " post", 16)
    for k in range(n):
        inst(G["bangle_r"] if k % 5 == 2 else G["bangle"], c + Vector((0, 0, 0.022 + k * 0.0075)),
             (rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), 0), name + " bangle")


def chain_board(c, M, mvel, n=4, name="chain board"):
    """a small easel board with several necklaces of different lengths"""
    P.box(c + Vector((0, 0, 0.17)), (0.26, 0.02, 0.34), mvel, name, rot=(-0.12, 0, 0))
    for k in range(n):
        necklace(c + Vector((0, -0.02, 0.31 - k * 0.012)), M["gold"] if k % 2 == 0 else M["gold_y"],
                 drop=0.06 + k * 0.05, width=0.05 + k * 0.012, gem=None if k < n - 1 else M["gem_r"],
                 name=name + " necklace")


def bust(c, M, mvel, mgold, gem=None, name="bust"):
    """a black velvet neck form wearing a gold set (necklace + earrings)"""
    P.cyl(c, c + Vector((0, 0, 0.03)), 0.06, M["velvet_k"], name + " base", 24)
    P.cyl(c + Vector((0, 0, 0.03)), c + Vector((0, 0, 0.2)), 0.018, M["velvet_k"], name + " stem", 12)
    P.sphere(c + Vector((0, 0, 0.27)), 0.1, mvel, name + " chest", scale=(1.1, 0.42, 0.7))
    P.cyl(c + Vector((0, 0, 0.3)), c + Vector((0, 0, 0.42)), 0.04, mvel, name + " neck", 16)
    pts = []
    for k in range(15):
        a = math.pi * k / 14
        pts.append((c.x - 0.075 * math.cos(a), c.y - 0.04 - 0.02 * math.sin(a), c.z + 0.37 - 0.12 * math.sin(a) ** 0.9))
    chain(pts, mgold, 0.0025, name + " chain")
    p = c + Vector((0, -0.065, 0.23))
    P.sphere(p, 0.022, mgold, name + " pendant", scale=(1, 0.35, 1.25))
    if gem:
        P.sphere(p + Vector((0, -0.006, 0)), 0.009, gem, name + " stone", scale=(1, 0.5, 1))


# ------------------------------------------------------------------ the shop
def build():
    if not os.path.exists(os.path.join(TEX, "sign.png")):
        raise SystemExit("run `python3 shop.py` first (textures)")
    M = materials()
    G = protos(M)
    sc = bpy.context.scene
    W, L = X1 - X0, Y1 - Y0
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    P.plane((cx, cy, 0), (W, L), M["floor"], name="Floor")
    P.plane((cx, cy, HH), (W, L), M["ceiling"], rot=(math.pi, 0, 0), name="Ceiling")
    # north wall: one big mirror between brass pilasters (the clue mirror)
    P.plane((cx, Y1, HH / 2), (W, HH), M["wall"], rot=(math.pi / 2, 0, 0), name="Wall N")
    mirror = P.plane((cx, Y1 - 0.02, 1.75), (5.4, 2.3), M["mirror"], rot=(math.pi / 2, 0, math.pi), name="Back mirror")
    for x in (-2.75, 2.75):
        P.box((x, Y1 - 0.05, 1.55), (0.12, 0.08, 3.1), M["trim"], "pilaster")
    P.box((cx, Y1 - 0.05, 2.95), (5.6, 0.1, 0.1), M["trim"], "mirror top")
    P.box((cx, Y1 - 0.05, 0.6), (5.6, 0.1, 0.06), M["trim"], "mirror bottom")
    # glass shelves on the mirror with busts wearing gold sets and coin stands
    for z in (1.05, 1.6, 2.15):
        P.box((cx, Y1 - 0.2, z), (5.0, 0.3, 0.012), M["glass"], "shelf")
        P.cyl((-2.3, Y1 - 0.06, z - 0.02), (-2.3, Y1 - 0.06, z), 0.01, M["trim"], "shelf pin")
        P.cyl((2.3, Y1 - 0.06, z - 0.02), (2.3, Y1 - 0.06, z), 0.01, M["trim"], "shelf pin")
    for k, x in enumerate((-2.1, -1.35, 0.75, 1.5, 2.2)):     # the middle (behind the ring tray) stays open: the clue
        bust(Vector((x, Y1 - 0.2, 1.06)), M, M["velvet_r"] if k % 2 else M["velvet_b"], M["gold"],
             gem=(M["gem_r"], M["gem_g"], M["gem_w"])[k % 3], name=f"bust {k}")
    for k, x in enumerate((-2.25, -1.65, -1.05, -0.45, 0.15, 0.75, 1.35, 1.95)):   # middle shelf: bangle towers
        bangle_tower(Vector((x, Y1 - 0.2, 1.612)), M, G, n=16 + (k % 3) * 4,
                     mvel=M["velvet_r"] if k % 2 else M["velvet_b"], name=f"tower {k}")
        bangle_tower(Vector((x + 0.25, Y1 - 0.2, 1.612)), M, G, n=10 + (k % 2) * 6, mvel=M["velvet_k"],
                     name=f"tower b{k}")
    for k, x in enumerate((-2.2, -1.6, -1.0, -0.4, 0.2, 0.8, 1.4, 2.0)):          # top shelf: chain boards
        chain_board(Vector((x, Y1 - 0.18, 2.162)), M, M["velvet_k"] if k % 2 else M["velvet_r"], n=4,
                    name=f"board {k}")
    for x in (-0.65, -0.05):                                                         # coins on the bottom shelf
        for i in range(2):
            for j in range(6):
                inst(G["coin_big"], Vector((x - 0.18 + j * 0.035, Y1 - 0.12 - i * 0.05, 1.062)), (0, 0, 0), "coin")
    # side walls: wall cases with mirror backs, glass fronts, LED strips; necklaces + bangles
    for side, x in ((-1, X0), (1, X1)):
        P.plane((x, cy, HH / 2), (L, HH), M["wall"], rot=(math.pi / 2, 0, -side * math.pi / 2), name="Wall side")
        xi = x - side * 0.03
        P.plane((xi, 3.0, 1.55), (4.6, 1.5), M["mirror"], rot=(math.pi / 2, 0, -side * math.pi / 2),
                name="Case mirror")
        P.box((x - side * 0.25, 3.0, 0.4), (0.5, 4.8, 0.8), M["cream"], "case base")
        P.box((x - side * 0.25, 3.0, 2.38), (0.5, 4.8, 0.16), M["cream"], "case top")
        P.plane((x - side * 0.5, 3.0, 1.59), (4.8, 1.42), M["glass"], rot=(math.pi / 2, 0, -side * math.pi / 2),
                name="Case glass")
        P.box((x - side * 0.48, 3.0, 2.29), (0.02, 4.7, 0.02), M["strip"], "case LED")
        for yy in (0.6, 1.8, 3.0, 4.2, 5.4):
            P.box((x - side * 0.5, yy, 1.59), (0.03, 0.03, 1.42), M["trim"], "case post")
        for i, zb in enumerate((0.95, 1.45, 1.95)):
            P.box((x - side * 0.27, 3.0, zb - 0.12), (0.4, 4.7, 0.01), M["glass"], "case shelf")
            for k in range(8):
                yy = 0.85 + k * 0.6
                board = P.box((x - side * 0.08, yy, zb), (0.02, 0.4, 0.28),
                              M["velvet_k"] if (k + i) % 2 else M["velvet_r"], "neck board")
                if (k + i) % 3 == 2:                       # bangles on a rod instead of a necklace
                    P.cyl((x - side * 0.3, yy - 0.18, zb - 0.05), (x - side * 0.3, yy + 0.18, zb - 0.05), 0.005,
                          M["trim"], "rod")
                    for b in range(10):
                        inst(G["bangle"] if b % 3 else G["bangle_r"],
                             Vector((x - side * 0.3, yy - 0.16 + b * 0.035, zb - 0.05 + 0.03)), (math.pi / 2, 0, 0),
                             "bangle")
                else:
                    necklace(Vector((x - side * 0.095, yy, zb + 0.1)), M["gold"] if k % 2 else M["gold_r"],
                             drop=0.12, width=0.1, gem=(M["gem_r"], M["gem_g"], None)[k % 3],
                             out=Vector((-side, 0, 0)))
    # the long glass counter: brass frame, glass top + sides, velvet inside with gold
    cy_ = (CNT_Y0 + CNT_Y1) / 2
    P.box((0, cy_, 0.3), (5.2, CNT_Y1 - CNT_Y0, 0.6), M["cream"], "Counter base", bevel=0.01)
    P.box((0, CNT_Y0 + 0.01, 0.06), (5.2, 0.02, 0.12), M["trim"], "Counter kick")
    P.box((0, cy_, 0.62), (5.1, CNT_Y1 - CNT_Y0 - 0.04, 0.02), M["velvet_b"], "Counter velvet")
    P.box((0, cy_, CNT_H), (5.24, CNT_Y1 - CNT_Y0 + 0.02, 0.012), M["glass"], "Counter glass top")
    P.plane((0, CNT_Y0, 0.8), (5.2, 0.38), M["glass"], rot=(math.pi / 2, 0, 0), name="Counter glass front")
    for x in (-2.6, -1.3, 0.0, 1.3, 2.6):
        P.box((x, CNT_Y0, 0.8), (0.025, 0.025, 0.4), M["trim"], "counter post")
    P.box((0, CNT_Y0, CNT_H - 0.006), (5.24, 0.025, 0.025), M["trim"], "counter edge")
    P.box((0, CNT_Y0 + 0.05, CNT_H - 0.03), (5.1, 0.015, 0.012), M["strip"], "counter LED")
    for k in range(12):                                      # gold inside the counter (seen through the top)
        x = -2.35 + k * 0.43
        if k % 3 == 0:
            ring_tray(Vector((x, cy_, 0.63)), M, G, M["velvet_r"], rows=3, cols=8, name=f"inner tray {k}")
        elif k % 3 == 1:
            for b in range(4):
                for r_ in range(2):
                    inst(G["bangle"] if b % 2 else G["bangle_r"], Vector((x - 0.12 + b * 0.08, cy_ - 0.1 + r_ * 0.2, 0.636)),
                         (0, 0, 0), "bangle")
                    inst(G["bangle"], Vector((x - 0.12 + b * 0.08, cy_ - 0.1 + r_ * 0.2, 0.643)), (0, 0, 0.3), "bangle")
        else:
            for i in range(4):
                for j in range(7):
                    inst(G["coin"], Vector((x - 0.15 + j * 0.05, cy_ - 0.18 + i * 0.12, 0.632)), (0, 0, 0), "coin")
    # the seller's back counter (under the mirror): CCTV monitor, scale, card reader, price board
    P.box((0, Y1 - 0.45, 0.45), (5.2, 0.5, 0.9), M["wood"], "Back counter")
    P.box((0, Y1 - 0.45, 0.91), (5.24, 0.54, 0.03), M["cream"], "Back counter top")
    mon = P.box((1.6, Y1 - 0.45, 1.2), (0.62, 0.05, 0.38), M["black"], "CCTV monitor", rot=(0, 0, math.pi))
    scr = P.plane((1.6, Y1 - 0.477, 1.2), (0.58, 0.33), tex_mat("CCTV screen", "cctv.png", emit=2.5),
                  rot=(math.pi / 2, 0, 0), name="CCTV screen")
    P.cyl((1.6, Y1 - 0.43, 0.93), (1.6, Y1 - 0.43, 1.02), 0.02, M["black"], "monitor stand")
    P.box((-1.5, Y1 - 0.45, 0.95), (0.22, 0.25, 0.05), M["white_p"], "Scale")
    P.box((-1.5, Y1 - 0.5, 0.985), (0.16, 0.16, 0.006), M["metal"], "Scale pan")
    P.box((-1.5, Y1 - 0.32, 0.99), (0.12, 0.02, 0.05), M["black"], "Scale display")
    P.box((0.4, Y1 - 0.45, 0.95), (0.08, 0.16, 0.05), M["black"], "Card reader")
    # LED price board hanging from the ceiling over the west end of the counter, facing the customers
    P.plane((-2.0, 4.18, 2.42), (0.5, 0.61), tex_mat("Price board", "prices.png", emit=3.0),
            rot=(math.pi / 2, 0, 0), name="Price board")
    P.box((-2.0, 4.2, 2.42), (0.56, 0.03, 0.67), M["black"], "Price frame")
    for dx in (-0.22, 0.22):
        P.cyl((-2.0 + dx, 4.2, 2.75), (-2.0 + dx, 4.2, HH), 0.004, M["metal"], "board wire")
    # counter cards and trays (the trays the seller brings are made in film.py; here: one card)
    P.plane((-2.3, 3.55, CNT_H + 0.09), (0.18, 0.09), tex_mat("Card", "card.png", rough=0.5),
            rot=(math.pi / 2 - 0.3, 0, 0), name="Counter card")
    P.box((-2.3, 3.57, CNT_H + 0.05), (0.18, 0.03, 0.09), M["trim"], "card holder", rot=(-0.3, 0, 0))
    # customer stools (two), pushed to the front corners (the customers stand)
    for x, y in ((-2.45, 1.0), (2.6, 1.1)):
        P.cyl((x, y, 0), (x, y, 0.66), 0.025, M["trim"], "stool leg")
        P.cyl((x, y, 0.66), (x, y, 0.72), 0.19, M["velvet_r"], "stool seat", 24)
        P.cyl((x, y, 0.01), (x, y, 0.03), 0.2, M["trim"], "stool foot", 24)
    # shop front: glass panels, brass frames, the door (pivot), sign over it, the arcade outside
    for x0_, x1_ in ((X0, DOOR_X0), (DOOR_X1, X1)):
        P.plane(((x0_ + x1_) / 2, Y0, 1.3), (x1_ - x0_, 2.6), M["glass"], rot=(math.pi / 2, 0, 0), name="Front glass")
    for x in (X0 + 0.02, DOOR_X0, DOOR_X1, X1 - 0.02, -1.0):
        P.box((x, Y0, 1.3), (0.06, 0.08, 2.6), M["trim"], "front post")
    P.box((cx, Y0, 2.62), (W, 0.1, 0.06), M["trim"], "front head")
    P.box((cx, Y0, 2.86), (W, 0.12, 0.46), M["cream"], "front fascia")
    P.plane((cx, Y0 - 0.065, 2.86), (W - 0.2, 0.4), tex_mat("Shop sign", "sign.png", emit=3.0),
            rot=(math.pi / 2, 0, 0), name="Shop sign")
    door = P.empty("Door pivot", (DOOR_X0, Y0, 0))
    dg = P.plane(((DOOR_X0 + DOOR_X1) / 2, Y0, 1.25), (DOOR_X1 - DOOR_X0 - 0.06, 2.4), M["glass"], rot=(math.pi / 2, 0, 0),
                 name="Door glass")
    for x in (DOOR_X0 + 0.03, DOOR_X1 - 0.03):
        P.box((x, Y0, 1.25), (0.05, 0.06, 2.45), M["trim"], "door frame")
    hand = P.cyl((DOOR_X1 - 0.12, Y0 + 0.05, 0.8), (DOOR_X1 - 0.12, Y0 + 0.05, 1.5), 0.012, M["trim"], "door handle")
    for o in [o for o in bpy.data.objects if o.name.startswith(("Door glass", "door frame", "door handle"))]:
        P.parent_keep(o, door)
    lock = P.box((DOOR_X1 - 0.05, Y0 + 0.03, 2.4), (0.18, 0.05, 0.05), M["metal"], "Magnet lock")
    # the arcade corridor outside (y -4..0): floor, opposite shops, ceiling lights
    P.plane((cx, -2.2, 0), (12, 4.4), M["arcade_floor"], name="Arcade floor")
    P.plane((cx, -2.2, 3.4), (12, 4.4), M["ceiling"], rot=(math.pi, 0, 0), name="Arcade ceiling")
    P.plane((-2.0, -4.3, 1.6), (4.0, 3.2), tex_mat("Opposite shop 1", "arc1.png", emit=0.45), rot=(math.pi / 2, 0, math.pi),
            name="Opposite shop")
    P.plane((2.6, -4.3, 1.6), (4.0, 3.2), tex_mat("Opposite shop 2", "arc2.png", emit=0.45), rot=(math.pi / 2, 0, math.pi),
            name="Opposite shop")
    for x in (-4, -1.5, 1, 3.5):
        P.box((x, -2.2, 3.38), (0.9, 0.25, 0.03), M["led"], "arcade light")
    # ceiling: recessed down-lights in a grid + a brass ring chandelier over the counter
    for x in (-2.2, -1.1, 0.0, 1.1, 2.2):
        for y in (0.9, 2.2, 3.7, 5.2):
            P.cyl((x, y, HH - 0.01), (x, y, HH), 0.06, M["led"], "downlight", 20)
    for k in range(3):
        bpy.ops.mesh.primitive_torus_add(location=(0, 3.7, 2.55 - k * 0.12), major_radius=0.7 - k * 0.18,
                                         minor_radius=0.012, major_segments=64, minor_segments=8)
        o = bpy.context.object
        o.data.materials.append(M["strip"] if k == 1 else M["trim"])
    P.cyl((0, 3.7, 2.55), (0, 3.7, HH), 0.008, M["trim"], "chandelier rod")
    # CCTV domes (the seller's threat)
    cams = []
    for loc in ((X1 - 0.25, 0.3, HH - 0.02), (X0 + 0.25, Y1 - 0.25, HH - 0.02)):
        P.cyl(Vector(loc), Vector(loc) + Vector((0, 0, -0.02)), 0.07, M["white_p"], "CCTV base", 24)
        cams.append(P.sphere(Vector(loc) + Vector((0, 0, -0.05)), 0.055, M["black"], "CCTV dome", scale=(1, 1, 0.8)))
        P.sphere(Vector(loc) + Vector((0, 0, -0.07)), 0.006, P.emit("CCTV red", (1, 0.05, 0.05), 30), "CCTV LED")
    # light: bright, white, jewellery-shop light (lots of small sources = sparkle) + warm fill
    P.area_light((0, 3.0, HH - 0.05), (0, 3.0, 0), 230, size=5.4, size_y=5.6, color=(1.0, 0.97, 0.92), name="Shop fill")
    P.area_light((0, 3.7, 2.4), (0, 3.7, 1.0), 70, size=4.8, size_y=0.6, color=(1.0, 0.95, 0.88), name="Counter key")
    for x in (-1.8, 0.0, 1.8):                                    # sparkle spots on the counter
        bpy.ops.object.light_add(type="SPOT", location=(x, 3.2, HH - 0.05))
        s = bpy.context.object
        s.data.energy, s.data.spot_size, s.data.spot_blend = 160, math.radians(38), 0.4
        s.data.shadow_soft_size = 0.02
        s.rotation_euler = (Vector((x, 3.7, 1.0)) - s.location).to_track_quat("-Z", "Y").to_euler()
    P.area_light((cx, -2.2, 3.3), (cx, -2.2, 0), 200, size=10, size_y=3, color=(1.0, 0.9, 0.75), name="Arcade light")
    w = bpy.data.worlds.new("Shop world"); sc.world = w
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.03, 0.035, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.3
    return dict(M=M, G=G, mirror=mirror, door=door, lock=lock, monitor=scr, cams=cams)


if __name__ == "__main__" and bpy is None:
    make_textures()
