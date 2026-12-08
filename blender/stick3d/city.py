# The daytime city street used by the Ash films (no signs, flags or logos).
import bpy, math, random
def material(name, col, rough=0.35, coat=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    return m
def build(seed=4):
    random.seed(seed)
    sc = bpy.context.scene
    # ------------------------------------------------------------------ the city (daytime, no signs / flags / logos)
    def box(loc, size, mat_, name="box"):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object
        o.scale = size; o.name = name; o.data.materials.append(mat_)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return o
    def facade(col, glass=(0.08, 0.12, 0.18, 1)):
        m = bpy.data.materials.new("facade"); m.use_nodes = True; nt = m.node_tree
        bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.8
        tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = 0.0; br.inputs["Scale"].default_value = 1.0
        br.inputs["Color1"].default_value = glass; br.inputs["Color2"].default_value = glass
        br.inputs["Mortar"].default_value = col; br.inputs["Mortar Size"].default_value = 0.32
        br.inputs["Brick Width"].default_value = 2.4; br.inputs["Row Height"].default_value = 3.2
        mp = nt.nodes.new("ShaderNodeMapping")
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        # walls face +-X: map the window grid onto (y, z)
        mp.inputs["Rotation"].default_value = (0, math.radians(90), 0)
        nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
        nt.links.new(br.outputs["Color"], bs.inputs["Base Color"])
        nt.links.new(br.outputs["Fac"], bs.inputs["Roughness"])
        return m
    ROAD = material("asphalt", (0.07, 0.07, 0.075, 1), 0.9, 0)
    def tiles():
        m = bpy.data.materials.new("pavement"); m.use_nodes = True; nt = m.node_tree
        bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.85
        tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
        br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 0.6; br.inputs["Row Height"].default_value = 0.6
        br.inputs["Color1"].default_value = (0.58, 0.56, 0.52, 1); br.inputs["Color2"].default_value = (0.5, 0.48, 0.45, 1)
        br.inputs["Mortar"].default_value = (0.3, 0.29, 0.27, 1); br.inputs["Mortar Size"].default_value = 0.012
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], bs.inputs["Base Color"])
        return m
    WALK = tiles()
    KERB = material("kerb", (0.7, 0.7, 0.68, 1), 0.8, 0)
    LINE = material("line", (0.9, 0.9, 0.85, 1), 0.6, 0)
    POLE = material("pole", (0.15, 0.16, 0.17, 1), 0.4, 0)
    LEAF = material("leaf", (0.12, 0.35, 0.08, 1), 0.8, 0)
    BARK = material("bark", (0.2, 0.12, 0.06, 1), 0.9, 0)
    Y0, Y1 = -60, 25
    box((0, (Y0 + Y1) / 2, -0.06), (6, Y1 - Y0, 0.12), WALK)                 # sidewalk  x -3..3 (Ash at x=0)
    box((3.1, (Y0 + Y1) / 2, -0.03), (0.25, Y1 - Y0, 0.18), KERB)
    box((10.2, (Y0 + Y1) / 2, -0.1), (14, Y1 - Y0, 0.08), ROAD)               # road x 3.2..17.2
    for y in range(Y0, Y1, 6): box((10.2, y, -0.055), (0.18, 3, 0.01), LINE)
    box((17.4, (Y0 + Y1) / 2, -0.03), (0.25, Y1 - Y0, 0.18), KERB)
    box((20.5, (Y0 + Y1) / 2, -0.06), (6, Y1 - Y0, 0.12), WALK)
    COLS = [(0.75, 0.62, 0.48, 1), (0.62, 0.42, 0.33, 1), (0.82, 0.8, 0.74, 1), (0.55, 0.6, 0.62, 1), (0.7, 0.55, 0.42, 1)]
    for xs, sgn in ((-3.0, -1), (23.5, 1)):
        y = Y0
        while y < Y1:
            w_ = random.uniform(7, 12); h = random.choice([9, 12, 15, 18, 21])
            b = box((xs + sgn * 6, y + w_ / 2, h / 2), (12, w_ - 0.3, h), facade(random.choice(COLS)), "bldg")
            box((xs + sgn * 0.05, y + w_ / 2, 1.6), (0.25, w_ - 1.2, 3.2), material("shop", (0.1, 0.12, 0.14, 1), 0.15, 0.4))
            y += w_
    for y in range(Y0 + 4, Y1, 12):                                           # lamps and trees on Ash's side
        box((2.6, y, 2.5), (0.12, 0.12, 5), POLE); box((2.2, y, 5.0), (0.9, 0.12, 0.1), POLE)
        box((1.8, y, 4.93), (0.4, 0.25, 0.08), material("lamp", (1, 0.95, 0.8, 1), 0.3, 0))
        ty = y + 6
        box((2.4, ty, 1.3), (0.2, 0.2, 2.6), BARK)
        bpy.ops.mesh.primitive_ico_sphere_add(radius=1.3, subdivisions=3, location=(2.4, ty, 3.4)); t_ = bpy.context.object
        t_.data.materials.append(LEAF); bpy.ops.object.shade_smooth()
    CARCOL = [(0.6, 0.05, 0.05, 1), (0.85, 0.85, 0.85, 1), (0.1, 0.25, 0.45, 1), (0.15, 0.15, 0.15, 1)]
    TYRE = material("tyre", (0.02, 0.02, 0.02, 1), 0.8, 0)
    GLASS = material("glass", (0.05, 0.08, 0.1, 1), 0.05, 1.0)
    def car(x, y, col):
        cm = material("car", col, 0.25, 1.0)
        box((x, y, 0.7), (1.8, 4.3, 0.75), cm); box((x, y - 0.2, 1.3), (1.6, 2.3, 0.6), GLASS)
        for dx in (-0.85, 0.85):
            for dy in (-1.35, 1.35):
                bpy.ops.mesh.primitive_cylinder_add(radius=0.36, depth=0.25, location=(x + dx, y + dy, 0.36), rotation=(0, math.pi / 2, 0))
                bpy.context.object.data.materials.append(TYRE)
    for y in range(Y0 + 7, Y1, 13): car(4.4, y + random.uniform(-2, 2), random.choice(CARCOL))
    for y in range(Y0 + 2, Y1, 17): car(16.0, y, random.choice(CARCOL))

    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.72, 0.95, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    bpy.ops.object.light_add(type="SUN"); sun = bpy.context.object
    sun.data.energy = 4.0; sun.data.angle = math.radians(3); sun.rotation_euler = (math.radians(40), math.radians(15), math.radians(-60))

