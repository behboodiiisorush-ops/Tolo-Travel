"""Shared helpers for blocky films: render setup, materials, boxes, blocky people with 2D decal faces,
and camera-local 'my hands' (POV)."""
import bpy, math, os, colorsys
HERE = os.path.dirname(os.path.abspath(__file__))
SAT = 1.55
MATS = {}


def setup(samples=16):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.fps = 30
    try:
        sc.eevee.taa_render_samples = samples
        sc.eevee.use_shadows = True
        sc.eevee.use_raytracing = False
    except Exception:
        pass
    sc.view_settings.view_transform = "Standard"
    return sc


def punch(rgb, k):
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    return colorsys.hsv_to_rgb(h, min(1.0, s * k), min(1.0, v * (1.0 + (k - 1) * 0.25)))


def mat(name, rgb, rough=0.45, emit=0.0):
    if name in MATS:
        return MATS[name]
    rgb = punch(rgb, 1.2 if name.startswith("skin") else SAT)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    MATS[name] = m
    return m


def _parent(o, parent):
    if parent:
        bpy.context.view_layer.update()
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()


def box(name, size, loc, m, bevel=0.06, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments = bevel, 3
        bv.limit_method = "ANGLE"
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    _parent(o, parent)
    return o


def cyl(name, r, depth, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=32)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    _parent(o, parent)
    return o


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    _parent(o, parent)
    return o


def face_mat(fname):
    key = "face_" + fname
    if key in MATS:
        return MATS[key]
    fm = bpy.data.materials.new(key)
    fm.use_nodes = True
    fb = fm.node_tree.nodes["Principled BSDF"]
    tx = fm.node_tree.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(HERE, "faces", fname + ".png"))
    fm.node_tree.links.new(tx.outputs["Color"], fb.inputs["Base Color"])
    fm.node_tree.links.new(tx.outputs["Alpha"], fb.inputs["Alpha"])
    fb.inputs["Roughness"].default_value = 0.6
    MATS[key] = fm
    return fm


# blocky people: key -> clothes / hair
PEOPLE = {
    "me":    dict(top=(0.08, 0.12, 0.3), legs=(0.12, 0.2, 0.38), hair=(0.05, 0.035, 0.025), style="boy", hood=True),
    "arian": dict(top=(0.08, 0.22, 0.62), legs=(0.05, 0.09, 0.2), hair=(0.03, 0.025, 0.02), style="boy"),
    "mom":   dict(top=(0.93, 0.85, 0.68), legs=(0.08, 0.12, 0.3), hair=(0.32, 0.18, 0.08), style="bun"),
}


def person(key, loc, facing=0.0, faces=("mom_smile",), skin=(0.80, 0.50, 0.32)):
    """facing: degrees around Z, 0 = looks toward -Y (the camera side). Returns dict of parts."""
    P = PEOPLE[key]
    SK = mat("skin_" + key, skin, 0.5)
    TOP = mat("top_" + key, P["top"], 0.75)
    LEG = mat("legs_" + key, P["legs"], 0.75)
    HAIR = mat("hair_" + key, P["hair"], 0.5)
    root = empty(key, (0, 0, 0))
    hips = empty(key + "_hips", (0, 0, 2.0), root)
    torso = box(key + "_torso", (2.0, 1.0, 2.0), (0, 0, 3.0), TOP, parent=hips)
    parts = dict(root=root, hips=hips, torso=torso)
    for sx, nm in ((-1, "L"), (1, "R")):
        leg = empty(key + "_leg" + nm, (0.5 * sx, 0, 2.0), hips)
        box("leg", (0.95, 0.98, 2.0), (0.5 * sx, 0, 1.0), LEG, parent=leg)
        arm = empty(key + "_arm" + nm, (1.5 * sx, 0, 3.8), torso)
        box("sleeve", (0.98, 1.0, 1.4), (1.5 * sx, 0, 3.25), TOP, parent=arm)
        box("hand", (0.9, 0.9, 0.6), (1.5 * sx, 0, 2.25), SK, parent=arm)
        parts["leg" + nm], parts["arm" + nm] = leg, arm
    neck = empty(key + "_neck", (0, 0, 4.0), torso)
    head = box(key + "_head", (1.3, 1.25, 1.25), (0, 0, 4.65), SK, bevel=0.22, parent=neck)
    if P["style"] == "bun":
        box("hairTop", (1.42, 1.36, 0.42), (0, 0.04, 5.3), HAIR, bevel=0.14, parent=head)
        box("hairSideL", (0.18, 1.2, 1.0), (-0.68, 0.08, 4.85), HAIR, bevel=0.06, parent=head)
        box("hairSideR", (0.18, 1.2, 1.0), (0.68, 0.08, 4.85), HAIR, bevel=0.06, parent=head)
        box("hairBack", (1.42, 0.35, 1.1), (0, 0.55, 4.8), HAIR, bevel=0.12, parent=head)
        box("bun", (0.7, 0.6, 0.6), (0, 0.72, 5.35), HAIR, bevel=0.25, parent=head)
    else:
        box("hairTop", (1.4, 1.35, 0.4), (0, 0.04, 5.3), HAIR, bevel=0.12, parent=head)
        box("fringe", (1.3, 0.3, 0.32), (0.1, -0.6, 5.12), HAIR, bevel=0.1, parent=head, rot=(0, 0, math.radians(-4)))
        box("hairBack", (1.4, 0.35, 0.9), (0, 0.55, 4.85), HAIR, bevel=0.12, parent=head)
    if P.get("hood"):
        box("hood", (1.6, 0.6, 0.5), (0, 0.55, 4.15), TOP, bevel=0.2, parent=torso)
    face_planes = {}
    for fname in faces:
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, -0.634, 4.66), rotation=(math.radians(90), 0, 0))
        fp = bpy.context.object
        fp.name = key + "_face_" + fname
        fp.scale = (1.02, 1.02, 1)
        fp.data.materials.append(face_mat(fname))
        _parent(fp, head)
        fp.hide_render = fname != faces[0]
        face_planes[fname] = fp
    parts.update(neck=neck, head=head, faces=face_planes)
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(facing))
    return parts


def pov_camera(loc, look_at, lens=26):
    from mathutils import Vector
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    d = Vector(look_at) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    bpy.context.scene.camera = cam
    return cam


def local_box(cam, name, size, loc, m, rot=(0, 0, 0), bevel=0.05):
    """a box in camera-local coords (x right, y up, -z forward) — my own hands in frame"""
    o = box(name, size, (0, 0, 0), m, bevel=bevel)
    o.parent = cam
    o.location = loc
    o.rotation_euler = rot
    return o
