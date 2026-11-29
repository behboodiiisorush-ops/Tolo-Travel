"""Shared helpers for the «میرم» music-video sets: Cycles setup, real-sky worlds, PBR materials, models."""
import math, os, random
import bpy, numpy as np
from mathutils import Vector, Euler
import ph

HERE = os.path.dirname(os.path.abspath(__file__))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = int(os.environ.get("SAMPLES", 96))
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.volume_bounces = 1
    sc.cycles.volume_step_rate = 4.0
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = int(os.environ.get("PCT", 100))
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.image_settings.file_format = "PNG"
    return sc


# ---------------------------------------------------------------- world
def sky(hdri_id, strength=1.0, sun_azimuth_deg=None):
    """Real-sky world. If sun_azimuth_deg is given, the sky is turned so its sun sits at that
    world azimuth (0 = +Y ahead, 90 = +X right). Returns (sun world direction, rotation)."""
    path = ph.hdri(hdri_id)
    img = bpy.data.images.load(path, check_existing=True)
    w = bpy.data.worlds.new(hdri_id); bpy.context.scene.world = w
    w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = img
    bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs[1].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0])
    nt.links.new(env.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0])
    # find the sun: brightest pixel of a downsampled copy
    W, H = img.size
    px = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(px)
    lum = px.reshape(H, W, 4)[..., :3].sum(2)
    y, x = np.unravel_index(np.argmax(lum), lum.shape)
    u, v = (x + 0.5) / W, (y + 0.5) / H
    phi = (u - 0.5) * 2 * math.pi; el = (v - 0.5) * math.pi
    d_tex = Vector((math.cos(phi) * math.cos(el), -math.sin(phi) * math.cos(el), math.sin(el)))
    rot = 0.0
    if sun_azimuth_deg is not None:
        a_tex = math.atan2(d_tex.x, d_tex.y)            # azimuth from +Y toward +X
        rot = math.radians(sun_azimuth_deg) - a_tex      # world = Rz(-rot) tex  => a_w = a_tex + rot
    mp.inputs["Rotation"].default_value[2] = rot
    d_w = Euler((0, 0, -rot)).to_matrix() @ d_tex
    print("sun elevation %.1f deg, world dir %s" % (math.degrees(el), tuple(round(c, 2) for c in d_w)))
    return d_w, rot


def volume_box(size, center, density=0.01, color=(1, 1, 1), aniso=0.6):
    bpy.ops.mesh.primitive_cube_add(location=center)
    o = bpy.context.object; o.name = "haze"; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    m = bpy.data.materials.new("haze"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    vs = nt.nodes.new("ShaderNodeVolumePrincipled")
    vs.inputs["Density"].default_value = density; vs.inputs["Color"].default_value = (*color, 1)
    vs.inputs["Anisotropy"].default_value = aniso
    out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(vs.outputs[0], out.inputs["Volume"])
    o.data.materials.append(m)
    o.visible_shadow = False
    return o


# ---------------------------------------------------------------- materials
def pbr(name, tex_id, scale=1.0, rough_mul=1.0, rough_add=0.0, nor=1.0, tint=None, wet=None, res="2k"):
    """Poly Haven texture on any mesh via box projection of object coordinates (meters / scale).
    wet: None, or (noise scale, coverage 0..1) to add glossy puddles."""
    t = ph.texture(tex_id, res)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / scale,) * 3
    L(tc.outputs["Object"], mp.inputs[0])

    def img(key, non_color):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(t[key], check_existing=True)
        if non_color: n.image.colorspace_settings.name = "Non-Color"
        n.projection = "BOX"; n.projection_blend = 0.25; L(mp.outputs[0], n.inputs[0]); return n

    col = img("diff", False).outputs[0]
    if tint:
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1.0; L(col, mix.inputs[6]); mix.inputs[7].default_value = (*tint, 1)
        col = mix.outputs[2]
    r = nt.nodes.new("ShaderNodeMath"); r.operation = "MULTIPLY_ADD"
    L(img("rough", True).outputs[0], r.inputs[0]); r.inputs[1].default_value = rough_mul; r.inputs[2].default_value = rough_add
    rough = r.outputs[0]
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs[0].default_value = nor
    L(img("nor", True).outputs[0], nm.inputs[1]); normal = nm.outputs[0]
    if wet:
        ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = wet[0]
        ns.inputs["Detail"].default_value = 6; L(tc.outputs["Object"], ns.inputs[0])
        cr = nt.nodes.new("ShaderNodeMapRange")
        cr.inputs[1].default_value = 0.62 - 0.25 * wet[1]; cr.inputs[2].default_value = 0.66 - 0.25 * wet[1]
        L(ns.outputs[0], cr.inputs[0]); puddle = cr.outputs[0]
        mr = nt.nodes.new("ShaderNodeMix"); L(puddle, mr.inputs[0]); L(rough, mr.inputs[2]); mr.inputs[3].default_value = 0.02
        rough = mr.outputs[0]
        mc = nt.nodes.new("ShaderNodeMix"); mc.data_type = "RGBA"; L(puddle, mc.inputs[0]); L(col, mc.inputs[6])
        dk = nt.nodes.new("ShaderNodeMix"); dk.data_type = "RGBA"; dk.blend_type = "MULTIPLY"; dk.inputs[0].default_value = 1
        L(col, dk.inputs[6]); dk.inputs[7].default_value = (0.35, 0.35, 0.37, 1); L(dk.outputs[2], mc.inputs[7])
        col = mc.outputs[2]
        nmx = nt.nodes.new("ShaderNodeMix"); nmx.data_type = "VECTOR"; L(puddle, nmx.inputs[0])
        L(normal, nmx.inputs[4]); gn = nt.nodes.new("ShaderNodeNewGeometry"); L(gn.outputs["Normal"], nmx.inputs[5])
        normal = nmx.outputs[1]
    L(col, bs.inputs["Base Color"]); L(rough, bs.inputs["Roughness"]); L(normal, bs.inputs["Normal"])
    return m


def plain(name, color, rough=0.5, metal=0.0, emit=None, emit_strength=0.0, alpha=1.0, transmission=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = emit_strength
    if transmission: b.inputs["Transmission Weight"].default_value = transmission
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    return m


def emission(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); return m


# ---------------------------------------------------------------- geometry
def box(name, size, loc, mat=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if mat: o.data.materials.append(mat)
    return o


def cyl(name, r, depth, loc, mat=None, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object; o.name = name
    if mat: o.data.materials.append(mat)
    bpy.ops.object.shade_smooth(); return o


def bevel(o, w=0.01, seg=2):
    m = o.modifiers.new("bev", "BEVEL"); m.width = w; m.segments = seg; m.limit_method = "ANGLE"; return o


def model(aid, keep=None, loc=(0, 0, 0), rot_z=0.0, scale=1.0, recenter=True):
    """Import a Poly Haven glTF; keep = substring filter on mesh names (others deleted).
    The kept parts are parented to an empty placed at loc (feet on z)."""
    path = ph.model(aid)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    if keep:
        drop = [o for o in meshes if not any(k in o.name for k in keep)]
        meshes = [o for o in meshes if any(k in o.name for k in keep)]
        for o in drop:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    piv = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z)) if recenter else Vector()
    root = bpy.data.objects.new(aid, None); bpy.context.scene.collection.objects.link(root)
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        o.location -= piv; o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, rot_z); root.scale = (scale,) * 3
    return root, meshes


def camera(loc, look_at, lens=35, fstop=2.0, focus=None, sensor=36):
    cd = bpy.data.cameras.new("cam"); cd.lens = lens; cd.sensor_width = sensor
    c = bpy.data.objects.new("cam", cd); bpy.context.scene.collection.objects.link(c)
    c.location = loc
    d = Vector(look_at) - Vector(loc); c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cd.dof.focus_distance = focus or d.length
    bpy.context.scene.camera = c
    return c


def render(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("saved", path)
