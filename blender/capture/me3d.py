"""The user as a 3D cast member (look-alike built from his phone video IMG_3974): early 30s, short dark hair
swept up, short full beard, sunglasses, white T-shirt, black slim jeans, white sneakers, smart watch."""
import math
import bpy
from mathutils import Vector
import cast
import mpfb_tools as M

cast.CAST["soroush"] = dict(
    fa="سروش", role="The user himself (look-alike from his video).",
    gender=1.0, age=0.56, height=0.62, weight=0.5, muscle=0.62,
    skin="young_caucasian_male2", skin_tint=(0.66, 0.5, 0.38),
    hair="short04", hair_col=(0.035, 0.028, 0.024), brow="eyebrow006",
    clothes={"elvs_crude_t-shirt_male": (0.95, 0.95, 0.94), "punkduck_male_classic_jeans": (0.035, 0.035, 0.04),
             "punkduck_comfortable_sneakers": (0.96, 0.96, 0.95), "spamrakuen_sagerfrogs_glasses_01": None})


def _head_frame(ch):
    rig = ch.rig
    h = rig.matrix_world @ rig.data.bones["head"].head_local
    t = rig.matrix_world @ rig.data.bones["head"].tail_local
    return h, (t - h).length


def _face_ref(ch):
    pts, nrm = M.rest_positions(ch.body)
    h, L = _head_frame(ch)
    face = [p for p in pts if p.z > h.z - 0.02 and p.z < h.z + 0.25 and abs(p.x - h.x) < 0.09]
    return min(face, key=lambda p: p.y)                       # most forward point = nose tip


def shell(ch, name, fn, rgb, lift=0.0018, density=3.0, noise=2600.0, rough=0.62):
    """A thin hair layer copied from the body where fn(p, n) > 0 (painted as colour attribute `name`):
    follows the rig and the face shapes, subdivided so the edges are soft, alpha broken up by fine noise."""
    body = ch.body
    M.paint(body, name, lambda p, n: (fn(p, n),) * 3)
    sh = body.copy()
    sh.data = body.data.copy()
    sh.name = f"{body.name} {name}"
    for c in body.users_collection:
        c.objects.link(sh)
    me = sh.data
    at = me.color_attributes[name]
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    vals = [at.data[i].color[0] for i in range(len(me.vertices))]
    keep = set()
    for f in bm.faces:                                         # keep every face touching the region (+ a ring)
        if max(vals[v.index] for v in f.verts) > 0.02:
            keep.update(v.index for v in f.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    for md in list(sh.modifiers):
        if md.type not in ("ARMATURE", "MASK"):
            sh.modifiers.remove(md)
    sd = sh.modifiers.new("soft", "SUBSURF")
    sd.levels = sd.render_levels = 2
    d = sh.modifiers.new("lift", "DISPLACE")
    d.strength = lift
    d.mid_level = 0.0
    mat = bpy.data.materials.new(name.capitalize())
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "DITHERED"
    nt = mat.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = rgb + (1,)
    bs.inputs["Roughness"].default_value = rough
    a = M.attr(nt, name)[0]
    nz = M.noise_mask(nt, noise, 0.3, 0.55, detail=0.0)
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["From Min"].default_value = 0.15
    r.inputs["From Max"].default_value = 0.6
    nt.links.new(a, r.inputs["Value"])
    mm = nt.nodes.new("ShaderNodeMath")
    mm.operation = "MULTIPLY"
    nt.links.new(r.outputs["Result"], mm.inputs[0])
    nt.links.new(nz, mm.inputs[1])
    ad = nt.nodes.new("ShaderNodeMath")
    ad.operation = "MULTIPLY"
    nt.links.new(mm.outputs[0], ad.inputs[0])
    ad.inputs[1].default_value = density
    cl = nt.nodes.new("ShaderNodeClamp")
    nt.links.new(ad.outputs[0], cl.inputs["Value"])
    nt.links.new(cl.outputs[0], bs.inputs["Alpha"])
    me.materials.clear()
    me.materials.append(mat)
    for poly in me.polygons:
        poly.material_index = 0
    return sh


def add_beard(ch):
    """Short full beard + moustache (offsets from the nose tip in rest pose, metres; the character faces -Y)."""
    nose = _face_ref(ch)
    S = M.smooth

    def fn(p, n):
        dx, dz, dy = abs(p.x - nose.x), p.z - nose.z, p.y - nose.y
        if dy > 0.13:
            return 0.0
        top = -0.011 + 0.024 * S(0.02, 0.062, dx)             # cheek line: under the nose, higher at the sides
        v = S(top + 0.004, top - 0.004, dz)
        burn = S(0.06, 0.068, dx) * S(0.088, 0.095, dy) * S(0.035, 0.025, dz) * S(0.115, 0.108, dy)
        v = max(v, burn)
        v *= S(-0.1, -0.088, dz)                               # fades out on the throat
        v *= S(-0.078, -0.066, dz) if dy > 0.05 else 1.0       # under the jaw: ends at the jaw line
        v *= S(0.125, 0.105, dy) if dz > -0.05 else 1.0       # stops in front of the ears
        mouth = S(0.026, 0.019, dx) * S(-0.038, -0.033, dz) * S(-0.019, -0.024, dz)
        return v * (1 - mouth)

    ch.beard = shell(ch, "beard", fn, (0.014, 0.011, 0.009))

    def build(nt, c):          # a darker skin under it (stubble shadow)
        a = M.attr(nt, "beard")[0]
        m2 = nt.nodes.new("ShaderNodeMath")
        m2.operation = "MULTIPLY"
        nt.links.new(a, m2.inputs[0])
        m2.inputs[1].default_value = 0.6
        return M.mix(nt, c, (0.05, 0.035, 0.028), m2.outputs[0])
    M.recolor(ch.body, build)


def dark_scalp(ch):
    """A dense hair-coloured cap on the scalp, so no skin shows through the gaps of the hair cards."""
    nose = _face_ref(ch)
    S = M.smooth

    def fn(p, n):
        dz, dy = p.z - nose.z, p.y - nose.y
        front = S(0.1, 0.112, dz)                              # hair line on the forehead
        side = S(0.05, 0.065, dz) * S(0.05, 0.07, dy)          # temples / above the ears
        back = S(-0.03, -0.01, dz) * S(0.13, 0.15, dy)         # back of the head
        return max(front, side, back)

    ch.scalp = shell(ch, "scalpcap", fn, (0.02, 0.016, 0.014), lift=0.0012, density=6.0, noise=1800.0, rough=0.5)


def dark_lenses(ch):
    """Opaque black frames and dark glossy lenses (sunglasses)."""
    for o in ch.parts.get("by_asset", {}).get("spamrakuen_sagerfrogs_glasses_01", []):
        for ms in o.material_slots:
            m = ms.material
            if not (m and m.node_tree):
                continue
            nt = m.node_tree
            for n in nt.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    for l in list(n.inputs["Alpha"].links):
                        nt.links.remove(l)
                    n.inputs["Alpha"].default_value = 1.0
                    for l in list(n.inputs["Base Color"].links):
                        nt.links.remove(l)
                    n.inputs["Base Color"].default_value = (0.012, 0.012, 0.014, 1)
                    n.inputs["Roughness"].default_value = 0.06
            m.blend_method = "OPAQUE" if hasattr(m, "blend_method") else None


def add_watch(ch):
    rig = ch.rig
    b = rig.data.bones["hand_l"]
    p = rig.matrix_world @ b.head_local
    bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=0.022, location=p)
    w = bpy.context.object
    w.name = "Soroush watch"
    mat = bpy.data.materials.new("watch")
    mat.diffuse_color = (0.02, 0.02, 0.022, 1)
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.02, 0.022, 1)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.3
    w.data.materials.append(mat)
    d = (rig.matrix_world @ b.tail_local - p).normalized()
    w.rotation_mode = "QUATERNION"
    w.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    w.location = p - d * 0.035
    w.scale = (1.0, 0.75, 1.0)
    M.attach(w, rig, "lowerarm_l")
    return w


def spawn():
    ch = cast.spawn("soroush")
    add_beard(ch)
    dark_scalp(ch)
    dark_lenses(ch)
    ch.watch = add_watch(ch)
    return ch
