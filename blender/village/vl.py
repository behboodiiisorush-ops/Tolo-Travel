"""«روستای مه» — shared helpers (copied from bakhtak/bk.py): vertical 9:16 short, realistic look (MPFB cast + Cycles)."""
import bpy, os, sys, math, random
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.abspath(os.path.join(HERE, ".."))
for p in (os.path.join(B, "cast"), os.path.join(B, "zombie_center"), os.path.join(B, "zombie_center", "sets"), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
ASSETS = os.path.join(HERE, "assets")
MOCAP = os.path.join(B, "mocap")
FPS = 24
W, H = 720, 1280


def fcurves(idb):
    """All F-curves of an ID's action (Blender 5 layered actions or the legacy list)."""
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def linear(idb):
    for fc in fcurves(idb):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


def T(s):
    return int(round(s * FPS)) + 1


def mode():
    a = [x for x in sys.argv if x in ("still", "final", "layout", "save")]
    return a[-1] if a else "layout"


def reset():
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.render.fps = FPS
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = 100
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device = "CPU"
    c.samples = int(os.environ.get("FINAL_SAMPLES", 24))
    c.use_adaptive_sampling = True
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 4
    c.volume_bounces = 0; c.transparent_max_bounces = 16
    c.caustics_reflective = False; c.caustics_refractive = False
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    sc.render.image_settings.file_format = "PNG"
    return sc


def world_hdri(name, strength=1.0, rot=0.0, tint=(1, 1, 1), sky_only=False):
    w = bpy.data.worlds.new("W_" + name)
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(os.path.join(ASSETS, name + ".hdr"), check_existing=True)
    mp = nt.nodes.new("ShaderNodeMapping")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(rot))
    mix = nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 1.0
    mix.inputs[2].default_value = (*tint, 1)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    if sky_only:                     # mirror the upper half down: no ground/trees from a ground-level photo
        sp = nt.nodes.new("ShaderNodeSeparateXYZ"); cb = nt.nodes.new("ShaderNodeCombineXYZ")
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
        nt.links.new(mp.outputs["Vector"], sp.inputs[0])
        nt.links.new(sp.outputs[0], cb.inputs[0]); nt.links.new(sp.outputs[1], cb.inputs[1])
        ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"     # skip the tree line at the horizon
        ma.inputs[1].default_value = 0.65; ma.inputs[2].default_value = 0.4
        nt.links.new(sp.outputs[2], ab.inputs[0]); nt.links.new(ab.outputs[0], ma.inputs[0])
        nt.links.new(ma.outputs[0], cb.inputs[2])
        nt.links.new(cb.outputs[0], env.inputs["Vector"])
    else:
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], mix.inputs[1])
    nt.links.new(mix.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs[0])
    return bg


# ---------------------------------------------------------------------------- Poly Haven assets (instanced)
_LIB = {}


def asset(name):
    """Import a Poly Haven glTF once into a hidden collection; returns that collection (instance it with place())."""
    if name in _LIB:
        return _LIB[name]
    root = os.path.join(ASSETS, name)
    g = [f for f in os.listdir(root) if f.endswith(".gltf")][0]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(root, g))
    new = [o for o in bpy.data.objects if o not in before]
    col = bpy.data.collections.new("LIB_" + name)
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    # keep the asset's origin at the collection origin
    _LIB[name] = col
    return col


def place(name, loc, rot_z=0.0, scale=1.0, tilt=(0.0, 0.0)):
    col = asset(name)
    e = bpy.data.objects.new(f"I_{name}", None)
    e.instance_type = "COLLECTION"
    e.instance_collection = col
    e.location = loc
    e.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(rot_z))
    e.scale = (scale, scale, scale)
    bpy.context.scene.collection.objects.link(e)
    return e


def piece(name, k, loc, rot_z=0.0, scale=1.0):
    """One mesh out of a Poly Haven *set* (e.g. coast_rocks_01 holds many rocks spread over 60 m):
    the k-th largest, re-centred at loc (bottom on loc.z)."""
    from mathutils import Matrix
    col = asset(name)
    ms = [o for o in col.all_objects if o.type == "MESH"]

    def vol(o):
        d = o.matrix_world.to_scale()
        return o.dimensions.x * o.dimensions.y * o.dimensions.z * (1 if d else 1)
    ms.sort(key=vol, reverse=True)
    src = ms[k % len(ms)]
    o = bpy.data.objects.new(f"P_{name}_{k}", src.data)
    bpy.context.scene.collection.objects.link(o)
    lm = src.matrix_world.copy(); lm.translation = (0, 0, 0)
    pts = [lm @ Vector(b) for b in src.bound_box]
    c = sum(pts, Vector()) / 8
    zmin = min(p.z for p in pts)
    off = Matrix.Translation((-c.x, -c.y, -zmin))
    o.matrix_world = (Matrix.Translation(loc) @ Matrix.Rotation(math.radians(rot_z), 4, "Z") @ Matrix.Scale(scale, 4)
                      @ off @ lm)
    return o


def rock(loc, size, m, seed=0, name="Rock"):
    """A single weathered boulder: displaced icosphere, bottom sunk into the ground."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    tx = bpy.data.textures.new(f"{name}_n{seed}", "VORONOI"); tx.noise_scale = 0.9
    tx2 = bpy.data.textures.new(f"{name}_c{seed}", "CLOUDS"); tx2.noise_scale = 0.35; tx2.noise_depth = 4
    for t, st in ((tx, 0.45), (tx2, 0.35)):
        d = o.modifiers.new("disp", "DISPLACE"); d.texture = t; d.strength = st; d.texture_coords = "GLOBAL"
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


# ---------------------------------------------------------------------------- materials
def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def mat(name, rgb, rough=0.5, metal=0.0, emit=None, strength=0.0, alpha=1.0, srgb=True):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*(lin(rgb) if srgb else rgb), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*(lin(emit) if srgb else emit), 1)
        b.inputs["Emission Strength"].default_value = strength
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def noise_bump(m, scale=6.0, strength=0.25, detail=6.0):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def grime(m, rgb_dark, scale=3.0, amount=0.5):
    """Mix a darker dirty colour into Base Color with a noise mask (soot, mud, moss)."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    base = tuple(b.inputs["Base Color"].default_value)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 8
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45 - amount * 0.3
    ramp.color_ramp.elements[1].position = 0.6
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.inputs[1].default_value = (*lin(rgb_dark), 1)
    mix.inputs[2].default_value = base
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs[0])
    nt.links.new(mix.outputs[0], b.inputs["Base Color"])
    return m


def fire_mat(name="Fire", strength=18.0, scale=4.0, speed=1.6):
    """Animated flame surface: noise-driven emission + transparency (cheap in Cycles, no volume)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.noise_dimensions = "4D"
    n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 6; n.inputs["Roughness"].default_value = 0.6
    w = n.inputs["W"]
    w.default_value = 0.0; w.keyframe_insert("default_value", frame=1)
    w.default_value = speed * 3000 / FPS; w.keyframe_insert("default_value", frame=3001)
    linear(m.node_tree)
    grad = nt.nodes.new("ShaderNodeSeparateXYZ")          # fade toward the top of the flame (object Z 0..1)
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 1.0
    mr.inputs[3].default_value = 1.0; mr.inputs[4].default_value = 0.0
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.38; cr.elements[0].color = (0, 0, 0, 1)
    cr.elements[1].position = 0.75; cr.elements[1].color = (1.0, 0.85, 0.45, 1)
    e = cr.elements.new(0.5); e.color = (1.0, 0.22, 0.02, 1)
    alpha = nt.nodes.new("ShaderNodeMath"); alpha.operation = "GREATER_THAN"; alpha.inputs[1].default_value = 0.4
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    L = nt.links.new
    L(tc.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs["Vector"], n.inputs["Vector"])
    L(tc.outputs["Generated"], grad.inputs["Vector"]); L(grad.outputs["Z"], mr.inputs[0])
    L(n.outputs["Fac"], mul.inputs[0]); L(mr.outputs[0], mul.inputs[1])
    bias = nt.nodes.new("ShaderNodeMath"); bias.operation = "ADD"; bias.inputs[1].default_value = 0.25
    L(mul.outputs[0], bias.inputs[0])
    L(bias.outputs[0], ramp.inputs["Fac"]); L(ramp.outputs["Color"], em.inputs["Color"])
    L(bias.outputs[0], alpha.inputs[0])
    L(alpha.outputs[0], mix.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(em.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs["Surface"])
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    return m


def smoke_mat(name="Smoke", density=0.6, color=(0.08, 0.08, 0.08), scale=1.2, rise=0.25):
    """Volume smoke inside a box/sphere: noise density, drifting upward over time."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (*color, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    loc = mp.inputs["Location"]
    loc.default_value = (0, 0, 0); loc.keyframe_insert("default_value", frame=1)
    loc.default_value = (0, 0, -rise * 3000 / FPS); loc.keyframe_insert("default_value", frame=3001)
    linear(m.node_tree)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 4
    grad = nt.nodes.new("ShaderNodeTexGradient"); grad.gradient_type = "SPHERICAL"
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    ramp = nt.nodes.new("ShaderNodeMapRange"); ramp.inputs[1].default_value = 0.45; ramp.inputs[2].default_value = 0.75
    ramp.inputs[3].default_value = 0.0; ramp.inputs[4].default_value = density
    L = nt.links.new
    L(tc.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs["Vector"], n.inputs["Vector"])
    L(tc.outputs["Object"], mp2.inputs["Vector"]); L(mp2.outputs["Vector"], grad.inputs["Vector"])
    L(n.outputs["Fac"], ramp.inputs[0]); L(ramp.outputs[0], mul.inputs[0]); L(grad.outputs["Fac"], mul.inputs[1])
    L(mul.outputs[0], pv.inputs["Density"])
    L(pv.outputs[0], out.inputs["Volume"])
    return m


def fire_volume(name="FireVol", strength=30.0, density=2.0, scale=2.2, flow=(0, 6.0, 0), stretch=(1.0, 0.3, 1.0)):
    """Volumetric fire for a box: noise flames fading to the box edges, emission orange, streaming with `flow` m/s."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (0.05, 0.03, 0.02, 1)
    pv.inputs["Emission Color"].default_value = (1.0, 0.38, 0.08, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    loc = mp.inputs["Location"]
    loc.default_value = (0, 0, 0); loc.keyframe_insert("default_value", frame=1)
    loc.default_value = tuple(v * 3000 / FPS for v in flow); loc.keyframe_insert("default_value", frame=3001)
    mp.inputs["Scale"].default_value = stretch          # flames streak along the slipstream
    linear(m.node_tree)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.noise_dimensions = "4D"
    n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 6; n.inputs["Roughness"].default_value = 0.6
    w = n.inputs["W"]; w.default_value = 0; w.keyframe_insert("default_value", frame=1)
    w.default_value = 3000 / FPS * 1.5; w.keyframe_insert("default_value", frame=3001)
    linear(m.node_tree)
    L(tc.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs["Vector"], n.inputs["Vector"])
    # edge falloff from Generated (0..1 in the box)
    sub = nt.nodes.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    fo = nt.nodes.new("ShaderNodeMapRange"); fo.inputs[1].default_value = 0.5; fo.inputs[2].default_value = 0.1
    L(tc.outputs["Generated"], sub.inputs[0]); L(sub.outputs[0], ln.inputs[0]); L(ln.outputs["Value"], fo.inputs[0])
    rn = nt.nodes.new("ShaderNodeMapRange"); rn.inputs[1].default_value = 0.57; rn.inputs[2].default_value = 0.66
    L(n.outputs["Fac"], rn.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    L(rn.outputs[0], mul.inputs[0]); L(fo.outputs[0], mul.inputs[1])
    d = nt.nodes.new("ShaderNodeMath"); d.operation = "MULTIPLY"; d.inputs[1].default_value = density
    e = nt.nodes.new("ShaderNodeMath"); e.operation = "MULTIPLY"; e.inputs[1].default_value = strength
    L(mul.outputs[0], d.inputs[0]); L(mul.outputs[0], e.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB")         # deep red at the thin edges -> orange -> yellow in the core
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (0.5, 0.03, 0.0, 1)
    cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = (1.0, 0.6, 0.15, 1)
    mid = cr.color_ramp.elements.new(0.45); mid.color = (1.0, 0.2, 0.01, 1)
    L(mul.outputs[0], cr.inputs[0]); L(cr.outputs[0], pv.inputs["Emission Color"])
    L(d.outputs[0], pv.inputs["Density"]); L(e.outputs[0], pv.inputs["Emission Strength"])
    L(pv.outputs[0], out.inputs["Volume"])
    return m


# ---------------------------------------------------------------------------- geometry
def box(loc, size, m, name="box", rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=[math.radians(r) for r in rot])
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new("bev", "BEVEL"); bv.width = bevel; bv.segments = 6
    if m:
        o.data.materials.append(m)
    return o


def cyl(loc, r, depth, m, name="cyl", rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc,
                                        rotation=[math.radians(a) for a in rot])
    o = bpy.context.object
    o.name = name
    if m:
        o.data.materials.append(m)
    return o


def sphere(loc, r, m, name="sph", scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    if m:
        o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def plane(loc, size, m, name="plane", rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(location=loc, rotation=[math.radians(r) for r in rot])
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, 1)
    bpy.ops.object.transform_apply(scale=True)
    if m:
        o.data.materials.append(m)
    return o


def flame(loc, height, width, m, name="flame", rot_z=0.0):
    """A cluster of crossed flame cards (look like fire from any side)."""
    objs = []
    for k in range(3):
        bpy.ops.mesh.primitive_plane_add(location=(0, 0, 0))
        o = bpy.context.object
        o.name = f"{name}_{k}"
        o.scale = (width / 2, height / 2, 1)
        o.rotation_euler = (math.radians(90), 0, math.radians(rot_z + k * 60))
        bpy.ops.object.transform_apply(scale=True, rotation=True)
        for v in o.data.vertices:
            v.co.z += height / 2
        o.location = loc
        o.data.materials.append(m)
        o.visible_shadow = False
        objs.append(o)
    return objs


def light(kind, loc, energy, color=(1, 1, 1), size=1.0, rot=(0, 0, 0), name="L"):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    elif kind in ("POINT", "SPOT"):
        ld.shadow_soft_size = size
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    o.rotation_euler = [math.radians(r) for r in rot]
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------------------------------------------------------------------------- the POV camera (Mohammad's eyes)
class POV:
    """An empty at his eyes keyed by (frame, yaw, pitch, roll) + procedural handheld shake; the camera is its child."""

    def __init__(self, name="POV", lens=24):
        sc = bpy.context.scene
        self.rig = bpy.data.objects.new(name + "_rig", None)
        sc.collection.objects.link(self.rig)
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.sensor_width = 36
        cd.sensor_fit = "VERTICAL"
        cd.clip_start = 0.03
        self.cam = bpy.data.objects.new(name, cd)
        sc.collection.objects.link(self.cam)
        self.cam.parent = self.rig
        sc.camera = self.cam
        self.rig.rotation_mode = "XYZ"

    def key(self, f, loc, yaw, pitch, roll=0.0):
        """yaw 0 = looking along +Y, 90 = along -X; pitch + = up."""
        self.rig.location = loc
        self.rig.rotation_euler = (math.radians(90 + pitch), math.radians(roll), math.radians(yaw))
        self.rig.keyframe_insert("location", frame=f)
        self.rig.keyframe_insert("rotation_euler", frame=f)

    def shake(self, f0, f1, amp_deg=0.6, freq=1.0, seed=1, pos=0.0):
        """Adds a noise layer on the camera itself (delta rotation) between f0..f1 (amp eased in/out)."""
        rnd = random.Random(seed)
        ph = [rnd.uniform(0, 100) for _ in range(6)]
        for f in range(f0, f1 + 1, 2):
            t = f / FPS
            ease = min(1.0, (f - f0) / 8.0, (f1 - f) / 8.0)
            a = amp_deg * max(0.0, ease)

            def n(i):
                return (math.sin(t * freq * (7.1 + i) + ph[i]) * 0.6 + math.sin(t * freq * (13.3 + 2 * i) + ph[i] * 2) * 0.4)
            self.cam.delta_rotation_euler = (math.radians(a * n(0)), math.radians(a * 0.6 * n(1)), math.radians(a * n(2)))
            self.cam.delta_location = (pos * a * n(3) * 0.01, pos * a * n(4) * 0.01, pos * a * n(5) * 0.01)
            self.cam.keyframe_insert("delta_rotation_euler", frame=f)
            self.cam.keyframe_insert("delta_location", frame=f)


def fade(f_black_from, f_black_to=None, f_white=None):
    """Exposure keys for black-outs / white flashes on the whole frame."""
    vs = bpy.context.scene.view_settings
    return vs


# ---------------------------------------------------------------------------- render
def run(sc, name, frames_default):
    md = mode()
    out_test = os.path.join(HERE, "test")
    out_fin = os.path.join(HERE, "frames")
    os.makedirs(out_test, exist_ok=True)
    os.makedirs(out_fin, exist_ok=True)
    if md == "save":
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, f"{name}.blend"))
    elif md == "still":
        lst = [a for a in sys.argv if a.replace(",", "").isdigit()]
        frames = [int(x) for x in lst[-1].split(",")] if lst else frames_default
        sc.cycles.samples = int(os.environ.get("STILL_SAMPLES", 16))
        pct = int(os.environ.get("STILL_PCT", 50))
        sc.render.resolution_percentage = pct
        for f in frames:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(out_test, f"{name}_f{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    elif md == "final":
        sc.render.resolution_percentage = int(os.environ.get("FINAL_PCT", 75))   # 540x960, upscaled in post
        a = int(os.environ.get("PREV_START", sc.frame_start))
        b = int(os.environ.get("PREV_END", sc.frame_end))
        for f in range(a, b + 1):
            p = os.path.join(out_fin, f"f_{f:04d}.png")
            if os.path.exists(p) and os.path.getsize(p) > 0:
                continue
            sc.frame_set(f)
            sc.render.filepath = p
            bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------------------- the film's people
# The ghost: a tall thin woman, deathly pale, long loose black hair over half her face, long white gown, dark eyes.
GHOST = dict(
    fa="روح زن", role="Ghost woman. Tall, thin, deathly pale, long loose black hair, long white gown, barefoot, dark eyes.",
    gender=0.0, age=0.5, height=0.66, weight=0.3, muscle=0.3, skin="young_caucasian_female", skin_tint=(0.8, 0.82, 0.86),
    hair="long01", hair_col=(0.02, 0.018, 0.018), brow="eyebrow010", brow_col=(0.03, 0.025, 0.022), dark_eyes=True,
    clothes={"toigo_shift_dress": None}, flat={"toigo_shift_dress": (0.86, 0.86, 0.84)}, outer=("toigo_shift_dress",))


def spawn_ghost():
    import cast, zc_cast
    cast.CAST["gh_ghost"] = GHOST
    ch = cast.spawn("gh_ghost")
    zc_cast.finish(ch, GHOST)
    # long gown to below the feet (she never shows her feet: she glides), cloth folds that ripple slowly
    rig = ch.rig
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.46, radius2=0.17, depth=1.15, end_fill_type="NOTHING")
    g = bpy.context.object; g.name = "Ghost_gown"
    sub = g.modifiers.new("sub", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
    bpy.ops.object.modifier_apply(modifier="sub")
    tx = bpy.data.textures.new("gown_folds", "CLOUDS"); tx.noise_scale = 0.12; tx.noise_depth = 2
    em = bpy.data.objects.new("Ghost_gown_tex", None); bpy.context.scene.collection.objects.link(em)
    d = g.modifiers.new("folds", "DISPLACE"); d.texture = tx; d.strength = 0.07; d.texture_coords = "OBJECT"
    d.texture_coords_object = em
    for f, z in ((1, 0.0), (3001, 60.0)):
        em.location = (0, 0, z * 0.05); em.keyframe_insert("location", frame=f)
    linear(em)
    for p in g.data.polygons:
        p.use_smooth = True
    m = mat("Ghost_gown", (0.86, 0.86, 0.84), rough=0.85)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Subsurface Weight"].default_value = 0.25
    b.inputs["Sheen Weight"].default_value = 0.6
    g.data.materials.append(m)
    bpy.context.scene.frame_set(1)
    pel = rig.pose.bones["pelvis"]
    hm = rig.matrix_world @ pel.matrix
    local = rig.matrix_world.inverted() @ Vector((hm.translation.x, hm.translation.y, hm.translation.z - 0.6))
    g.parent = rig                     # follows the glide; stays upright (no bone sway)
    g.matrix_parent_inverse = Matrix()
    g.location = local
    g.rotation_euler = (0, 0, 0)
    ch.gown = g
    me_ = mat("Ghost_eyes", (0.01, 0.01, 0.012), rough=0.15)          # all-black eyes
    for o in ch.parts.get("Eyes", []):
        o.data.materials.clear(); o.data.materials.append(me_)
    return ch


def tilt_head(ch, f0, f1, deg_roll, deg_pitch=0.0, ease=10):
    """Add a creepy head tilt on top of the mocap (multiplies the keyed head quaternions)."""
    from mathutils import Quaternion
    pb = ch.rig.pose.bones["head"]
    path = 'pose.bones["head"].rotation_quaternion'
    fcs = {c.array_index: c for c in fcurves(ch.rig) if c.data_path == path}
    if len(fcs) < 4:
        return
    for c in fcs.values():
        for kp in c.keyframe_points:
            f = kp.co.x
            if f < f0 - ease or f > f1 + ease:
                continue
            pass
    frames = sorted({int(kp.co.x) for kp in fcs[0].keyframe_points if f0 - ease <= kp.co.x <= f1 + ease})
    vals = {f: Quaternion([fcs[i].evaluate(f) for i in range(4)]) for f in frames}
    for f in frames:
        k = max(0.0, min(1.0, (f - (f0 - ease)) / ease, ((f1 + ease) - f) / ease))
        t = Quaternion((0, 0, 1), math.radians(deg_roll * k)) @ Quaternion((1, 0, 0), math.radians(deg_pitch * k))
        q = vals[f] @ t
        for i in range(4):
            for kp in fcs[i].keyframe_points:
                if int(kp.co.x) == f:
                    kp.co.y = q[i]; kp.handle_left.y = q[i]; kp.handle_right.y = q[i]


def seat_on(ch, clip, x, y, seat_z, f0, f1, facing=0.0, src_from=0.0):
    """Mocap a sitting clip and shift the root so the pelvis rests on a cushion at height seat_z."""
    import mocap
    mocap.apply(ch, clip, start=f0, length=f1 - f0 + 1, offset=(x, y, 0), facing=facing, in_place=True, loop=True,
                src_from=src_from)
    bpy.context.scene.frame_set(f0)
    pel = ch.rig.matrix_world @ ch.rig.pose.bones["pelvis"].head
    fwd = Vector((-math.sin(math.radians(facing)), math.cos(math.radians(facing)), 0))
    want = Vector((x, y, seat_z + 0.1)) - fwd * 0.05
    dl = want - pel
    for c in fcurves(ch.rig):
        if c.data_path == "location" and c.array_index in (0, 1, 2):
            dv = dl[c.array_index]
            for kp in c.keyframe_points:
                kp.co.y += dv; kp.handle_left.y += dv; kp.handle_right.y += dv
    return ch


def eye_of(ch, fwd=0.03, up=0.03, facing=0.0):
    """World eye point of a character (centre of the Eyes mesh) at the current frame, nudged forward."""
    dg = bpy.context.evaluated_depsgraph_get()
    eo = ch.parts["Eyes"][0]
    em = eo.evaluated_get(dg).to_mesh()
    c = sum((eo.matrix_world @ v.co for v in em.vertices), Vector()) / len(em.vertices)
    eo.evaluated_get(dg).to_mesh_clear()
    f = Vector((-math.sin(math.radians(facing)), math.cos(math.radians(facing)), 0))
    return c + f * fwd + Vector((0, 0, up))


def hide_own_head(ch, eye):
    """POV body: mask the head skin and hide hair/brows/lashes/teeth near the lens."""
    for o in [ch.body]:
        if "head" in o.vertex_groups:
            mk = o.modifiers.new("nohead", "MASK"); mk.vertex_group = "head"; mk.invert_vertex_group = True
    dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type == "MESH" and o is not ch.body and o.name.startswith(ch.body.name):
            c = o.evaluated_get(dg).matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
            if (c - eye).length < 0.3:
                o.hide_render = True
                print("hide (POV head)", o.name)
    for k in ("Eyes", "Eyebrows", "Eyelashes", "Hair", "Teeth", "Tongue"):
        for o in ch.parts.get(k, []):
            if not isinstance(o, str):
                o.hide_render = True
                print("hide (POV head)", o.name)


def image_mat(name, path, emit=0.0, alpha=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if emit:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.3
    return m


# ---------------------------------------------------------------------------- «بختک»: the creature
# Very tall and thin, ash-grey skin, bald, all-black eyes, a long dark rag of a dress, arms/fingers/neck too long.
BAKHTAK = dict(
    fa="بختک", role="Sleep-paralysis creature. Very tall, starved-thin, ash-grey skin, bald, black eyes, dark rags.",
    gender=0.25, age=0.5, height=1.0, weight=0.0, muscle=0.0, skin="young_caucasian_female", skin_tint=(0.24, 0.26, 0.31),
    hair=None, brow="eyebrow001", brow_col=(0.05, 0.05, 0.05), dark_eyes=True,
    clothes={"toigo_shift_dress": None}, flat={"toigo_shift_dress": (0.05, 0.05, 0.055)}, outer=("toigo_shift_dress",))


def _stretch(ch, spec):
    """spec: {bone: (sx, sy, sz)} pose scale (bone y = along the bone); children of a stretched bone keep their own size."""
    rig = ch.rig
    for bn, s in spec.items():
        if bn not in rig.pose.bones:
            continue
        rig.pose.bones[bn].scale = s
    for b in rig.data.bones:
        if b.parent and b.parent.name in spec:
            b.inherit_scale = "NONE"


def spawn_bakhtak():
    import cast, zc_cast
    cast.CAST["bk_bakhtak"] = BAKHTAK
    ch = cast.spawn("bk_bakhtak")
    zc_cast.finish(ch, BAKHTAK)
    spec = {}
    for side in ("l", "r"):
        spec[f"upperarm_{side}"] = (0.85, 1.32, 0.85)
        spec[f"lowerarm_{side}"] = (0.8, 1.4, 0.8)
        spec[f"hand_{side}"] = (0.95, 1.25, 0.95)
        for fn in ("index", "middle", "ring", "pinky"):
            for k in ("01", "02", "03"):
                spec[f"{fn}_{k}_{side}"] = (0.8, 1.6, 0.8)
        spec[f"thigh_{side}"] = (0.85, 1.12, 0.85)
        spec[f"calf_{side}"] = (0.8, 1.12, 0.8)
    for nk in ("neck_01", "neck_02"):
        spec[nk] = (0.85, 1.45, 0.85)
    _stretch(ch, spec)
    ch.rig.scale = (0.9, 0.9, 0.9)
    # grey, damp skin; black eyes; no brows/lashes
    me_ = mat("Bakhtak_eyes", (0.005, 0.005, 0.006), rough=0.08)
    for o in ch.parts.get("Eyes", []):
        o.data.materials.clear(); o.data.materials.append(me_)
    for k in ("Eyebrows", "Eyelashes"):
        for o in ch.parts.get(k, []):
            if not isinstance(o, str):
                o.hide_render = True
    for ms in ch.body.material_slots:                 # ash-grey, damp skin (MPFB skin group: mix a grey in)
        sk = ms.material
        if not (sk and sk.use_nodes):
            continue
        for n in sk.node_tree.nodes:
            if n.type == "GROUP" and "colorMixIn" in n.inputs:
                n.inputs["colorMixIn"].default_value = (0.11, 0.115, 0.125, 1.0)
                n.inputs["colorMixInStrength"].default_value = 0.88
                n.inputs["Roughness"].default_value = 0.4
                n.inputs["SSS strength"].default_value = 0.05
                n.inputs["Clearcoat"].default_value = 0.35
    return ch


# ---------------------------------------------------------------------------- «روستای مه»: textured materials + fog
def pbr(name, tex, scale=1.0, tint=None, bump=0.6, rough_mul=1.0):
    """Poly Haven texture set (assets/tex/<tex>/diff|rough|nor.jpg), box-projected in object space (meters)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0 / scale,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    root = os.path.join(ASSETS, "tex", tex)

    def img(kind, non_color):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(root, kind + ".jpg"), check_existing=True)
        if non_color:
            t.image.colorspace_settings.name = "Non-Color"
        t.projection = "BOX"; t.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t
    d = img("diff", False)
    col = d.outputs["Color"]
    if tint:
        mx = nt.nodes.new("ShaderNodeMixRGB"); mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
        mx.inputs[2].default_value = (*lin(tint), 1)
        nt.links.new(col, mx.inputs[1]); col = mx.outputs[0]
    nt.links.new(col, b.inputs["Base Color"])
    r = img("rough", True)
    if rough_mul != 1.0:
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.use_clamp = True
        mm.inputs[1].default_value = rough_mul
        nt.links.new(r.outputs["Color"], mm.inputs[0]); nt.links.new(mm.outputs[0], b.inputs["Roughness"])
    else:
        nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    n = img("nor", True)
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
    nt.links.new(n.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


def fog(color=(0.55, 0.58, 0.6), start=2.0, depth=45.0, amount=0.85, falloff="QUADRATIC"):
    """Distance fog in the compositor from the Mist pass (cheap: no volumes). Returns the mix factor input
    (multiply) so it can be keyed."""
    sc = bpy.context.scene
    vl = sc.view_layers[0]
    vl.use_pass_mist = True
    w = sc.world
    w.mist_settings.start = start; w.mist_settings.depth = depth; w.mist_settings.falloff = falloff
    ng = bpy.data.node_groups.new("FogComp", "CompositorNodeTree")
    sc.compositing_node_group = ng
    rl = ng.nodes.new("CompositorNodeRLayers")
    out = ng.nodes.new("NodeGroupOutput")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    mul = ng.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = amount
    mix = ng.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["B"].default_value = (*color, 1.0)
    ng.links.new(rl.outputs["Mist"], mul.inputs[0])
    ng.links.new(mul.outputs[0], mix.inputs["Factor"])
    ng.links.new(rl.outputs["Image"], mix.inputs["A"])
    ng.links.new(mix.outputs["Result"], out.inputs[0])
    return mul.inputs[1]
