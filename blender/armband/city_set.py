"""The city of «آرم‌بند سفید»: one long street (+Y), buildings with lit windows and plain shop fronts (no text, no
signs, no logos, no real place), street lamps, the barrier and the war shelter at the end of the street.
    import city_set as S; S.build()  -> dict of things film.py animates
"""
import bpy, os, math, random
from mathutils import Vector
import props as P

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "textures")
ROAD_W = 10.0                    # x in [-5, 5]
WALK_W = 3.0                     # sidewalks
BX = ROAD_W / 2 + WALK_W         # building fronts at |x| = 8
BARRIER_Y = 47.5                 # the railing across the street, a gap in the middle
GAP = 0.75                       # half width of the gap
SHELTER_Y = 53.0                 # the shelter's front wall
DOOR_W = 2.4
rnd = random.Random(3)
M = {}


def facade_mat(k):
    name = f"Facade {k}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(os.path.join(TEX, f"facade{k}.png"), check_existing=True)
    gl = nt.nodes.new("ShaderNodeTexImage")
    gl.image = bpy.data.images.load(os.path.join(TEX, f"facade{k}_glow.png"), check_existing=True)
    gl.image.colorspace_settings.name = "Non-Color"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.1, 0.1, 0.05)          # one texture = 10 m wide, 20 m (8 floors) tall
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    for node in (im, gl):
        node.projection, node.projection_blend = "BOX", 0.15
        nt.links.new(mp.outputs["Vector"], node.inputs["Vector"])
    nt.links.new(im.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(im.outputs["Color"], b.inputs["Emission Color"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 2.2
    mul.name = "Glow"
    nt.links.new(gl.outputs["Color"], mul.inputs[0])
    nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Roughness"].default_value = 0.85
    return m


def building(x0, x1, y0, y1, h, k):
    o = P.box(((x0 + x1) / 2, (y0 + y1) / 2, h / 2), (x1 - x0, y1 - y0, h), facade_mat(k), "Building")
    for v in o.data.vertices:                     # origin at the foot: the shop fronts sit on the street
        v.co.z += h / 2 / max(o.scale.z, 1e-6)
    o.location.z = 0.0
    roof = P.box(((x0 + x1) / 2, (y0 + y1) / 2, h + 0.15), (x1 - x0 + 0.3, y1 - y0 + 0.3, 0.3), M["roof"], "Roof")
    return [o, roof]


def awning(x, y0, y1, side, col):
    m = P.mat(f"Awning {col}", col, 0.7)
    o = P.box((x - side * 0.6, (y0 + y1) / 2, 3.2), (1.2, (y1 - y0) * 0.8, 0.08), m, "Awning", rot=(0, side * math.radians(-14), 0))
    return o


def lamp(x, y, side):
    P.cyl((x, y, 0), (x, y, 4.6), 0.07, M["metal"], "Lamp post")
    P.cyl((x, y, 4.6), (x - side * 1.0, y, 4.8), 0.05, M["metal"], "Lamp arm")
    bulb = P.sphere((x - side * 1.0, y, 4.7), 0.14, M["bulb"], "Lamp bulb")
    li = bpy.data.objects.new("Street lamp", bpy.data.lights.new("Street lamp", "POINT"))
    bpy.context.scene.collection.objects.link(li)
    li.location = (x - side * 1.0, y, 4.5)
    li.data.energy, li.data.color, li.data.shadow_soft_size = 260, (1.0, 0.78, 0.5), 0.3
    return li


def build():
    M.update(road=P.mat("Asphalt", (0.09, 0.09, 0.1), 0.9), walk=P.mat("Sidewalk", (0.42, 0.4, 0.38), 0.85),
             curb=P.mat("Curb", (0.55, 0.53, 0.5), 0.8), line=P.mat("Road line", (0.85, 0.85, 0.8), 0.6),
             roof=P.mat("Roof", (0.2, 0.18, 0.17), 0.9), metal=P.mat("Metal", (0.2, 0.21, 0.22), 0.4, metal=0.7),
             bulb=P.emit("Lamp bulb", (1.0, 0.85, 0.6), 6.0), concrete=P.mat("Concrete", (0.45, 0.45, 0.43), 0.9),
             steel=P.mat("Steel door", (0.25, 0.27, 0.26), 0.45, metal=0.6), rail=P.mat("Railing", (0.55, 0.57, 0.6), 0.35, metal=0.8),
             inside=P.emit("Shelter inside", (1.0, 0.75, 0.45), 1.6), dark=P.mat("Dark", (0.02, 0.02, 0.02), 1.0),
             tree=P.mat("Tree", (0.12, 0.3, 0.12), 0.8), trunk=P.mat("Trunk", (0.25, 0.16, 0.1), 0.9))
    lamps = []
    # ground
    P.box((0, 20, -0.05), (ROAD_W, 140, 0.1), M["road"], "Road")
    for s in (-1, 1):
        P.box((s * (ROAD_W / 2 + WALK_W / 2), 20, 0.07), (WALK_W, 140, 0.14), M["walk"], "Sidewalk")
        P.box((s * (ROAD_W / 2 + 0.08), 20, 0.08), (0.16, 140, 0.16), M["curb"], "Curb")
    for y in range(-40, 80, 6):
        P.box((0, y, 0.005), (0.15, 3.0, 0.01), M["line"], "Lane mark")
    # buildings both sides, from far behind us to the shelter
    for s in (-1, 1):
        y = -50.0
        k = 0 if s < 0 else 3
        while y < SHELTER_Y - 0.5:
            w = rnd.uniform(7, 12)
            y1 = min(y + w, SHELTER_Y)
            h = rnd.uniform(9, 22)
            x0, x1 = (BX, BX + 10) if s > 0 else (-BX - 10, -BX)
            building(x0, x1, y, y1, h, (k + int(y)) % 6)
            if rnd.random() < 0.6:
                awning(s * BX, y + 0.5, y1 - 0.5, s, rnd.choice([(0.7, 0.2, 0.15), (0.2, 0.45, 0.3), (0.85, 0.7, 0.2), (0.25, 0.35, 0.6)]))
            y = y1 + 0.4
        for yy in range(-30, 46, 14):
            lamps.append(lamp(s * (ROAD_W / 2 + 0.6), yy, s))
    # far city behind the street ends (silhouettes)
    for i in range(30):
        x = rnd.uniform(-70, 70)
        h = rnd.uniform(15, 45)
        P.box((x, rnd.uniform(70, 110), h / 2), (rnd.uniform(8, 18), 10, h), facade_mat(i % 6), "Far building")
        P.box((x, rnd.uniform(-110, -70), h / 2), (rnd.uniform(8, 18), 10, h), facade_mat((i + 2) % 6), "Far building")
    for s in (-1, 1):
        for i in range(10):
            x = s * rnd.uniform(22, 60)
            h = rnd.uniform(14, 40)
            P.box((x, rnd.uniform(-60, 80), h / 2), (12, 12, h), facade_mat(i % 6), "Side building")
    # trees on the sidewalks
    for s in (-1, 1):
        for yy in (-22, -8, 6, 20, 34):
            P.cyl((s * (ROAD_W / 2 + 1.6), yy, 0), (s * (ROAD_W / 2 + 1.6), yy, 2.4), 0.12, M["trunk"], "Trunk")
            P.sphere((s * (ROAD_W / 2 + 1.6), yy, 3.2), 1.3, M["tree"], "Tree crown", scale=(1, 1, 1.15))
    # the shelter: a thick concrete front across the street end, a door in the middle, warm light inside
    sy = SHELTER_Y
    P.box((-(DOOR_W / 2 + 5.0), sy + 1.5, 3.5), (10.0, 3.0, 7.0), M["concrete"], "Shelter wall")
    P.box(((DOOR_W / 2 + 5.0), sy + 1.5, 3.5), (10.0, 3.0, 7.0), M["concrete"], "Shelter wall")
    P.box((0, sy + 1.5, 5.0), (DOOR_W, 3.0, 4.0), M["concrete"], "Shelter lintel")
    P.box((0, sy - 0.2, 7.2), (22.0, 0.6, 0.5), M["concrete"], "Shelter cap")
    P.box((0, sy + 3.2, 1.5), (DOOR_W, 0.1, 3.0), M["inside"], "Shelter inside glow")
    P.box((0, sy + 1.5, -0.02), (DOOR_W, 3.0, 0.06), M["dark"], "Shelter floor")
    door = P.box((DOOR_W / 2 - 0.05, sy - 0.1, 1.5), (0.12, 1.3, 3.0), M["steel"], "Shelter door", bevel=0.01)
    door.rotation_euler = (0, 0, math.radians(-25))
    inl = bpy.data.objects.new("Shelter light", bpy.data.lights.new("Shelter light", "POINT"))
    bpy.context.scene.collection.objects.link(inl)
    inl.location = (0, sy + 1.6, 2.2)
    inl.data.energy, inl.data.color = 600, (1.0, 0.72, 0.42)
    # sandbags either side of the door
    bag = P.mat("Sandbag", (0.5, 0.45, 0.32), 0.95)
    for s in (-1, 1):
        for row in range(3):
            for j in range(4):
                P.sphere((s * (DOOR_W / 2 + 0.6 + j * 0.62 + (row % 2) * 0.3), sy - 0.55, 0.18 + row * 0.3), 0.32, bag,
                         "Sandbag", scale=(1.0, 0.6, 0.45))
    # the barrier: a railing across the whole street with a gap in the middle (the soldier stands in it)
    by = BARRIER_Y
    for s in (-1, 1):
        x_in, x_out = s * GAP, s * (BX + 0.2)
        P.cyl((x_in, by, 1.05), (x_out, by, 1.05), 0.04, M["rail"], "Barrier rail")
        P.cyl((x_in, by, 0.55), (x_out, by, 0.55), 0.03, M["rail"], "Barrier rail")
        x = x_in
        while abs(x) <= abs(x_out) + 1e-3:
            P.cyl((x, by, 0), (x, by, 1.08), 0.035, M["rail"], "Barrier post")
            x += s * 1.0
    return dict(lamps=lamps, door=door)
