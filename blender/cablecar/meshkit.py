"""Fast geometry for big sets: collect boxes / tubes / quads into ONE mesh per material (no bpy.ops per part).
    mb = MB(); mb.box(c, size, mi, rot=Matrix); mb.tube(a, b, r, mi); ... ; ob = mb.build("name", [mats])"""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix


class MB:
    def __init__(self):
        self.bm = bmesh.new()

    def _face(self, vs, mi, smooth=False):
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = mi
        f.smooth = smooth
        return f

    def box(self, c, size, mi=0, rot=None, taper=1.0):
        """axis box centred at c (size = full sizes); rot: a 3x3/4x4 Matrix; taper scales the top face"""
        c = Vector(c)
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        R = rot.to_3x3() if rot is not None else Matrix.Identity(3)
        pts = []
        for z in (-sz, sz):
            k = taper if z > 0 else 1.0
            for x, y in ((-sx, -sy), (sx, -sy), (sx, sy), (-sx, sy)):
                pts.append(self.bm.verts.new(c + R @ Vector((x * k, y * k, z))))
        b, t = pts[:4], pts[4:]
        self._face(b[::-1], mi)
        self._face(t, mi)
        for i in range(4):
            j = (i + 1) % 4
            self._face((b[i], b[j], t[j], t[i]), mi)

    def beam(self, a, b, w, h=None, mi=0, up=Vector((0, 0, 1))):
        """a box beam from a to b, cross section w x h"""
        a, b = Vector(a), Vector(b)
        d = b - a
        L = d.length
        if L < 1e-6:
            return
        z = d.normalized()
        u = up if abs(z.dot(up)) < 0.95 else Vector((1, 0, 0))
        x = u.cross(z).normalized()
        y = z.cross(x)
        R = Matrix((x, y, z)).transposed()
        self.box((a + b) / 2, (w, h or w, L), mi, rot=R)

    def tube(self, a, b, r, mi=0, n=10, r2=None, cap=True):
        a, b = Vector(a), Vector(b)
        d = b - a
        if d.length < 1e-6:
            return
        z = d.normalized()
        u = Vector((0, 0, 1)) if abs(z.z) < 0.95 else Vector((1, 0, 0))
        x = u.cross(z).normalized()
        y = z.cross(x)
        r2 = r if r2 is None else r2
        ra = [self.bm.verts.new(a + (x * math.cos(2 * math.pi * k / n) + y * math.sin(2 * math.pi * k / n)) * r)
              for k in range(n)]
        rb = [self.bm.verts.new(b + (x * math.cos(2 * math.pi * k / n) + y * math.sin(2 * math.pi * k / n)) * r2)
              for k in range(n)]
        for k in range(n):
            j = (k + 1) % n
            self._face((ra[k], ra[j], rb[j], rb[k]), mi, smooth=True)
        if cap:
            self._face(ra[::-1], mi)
            self._face(rb, mi)

    def poly_tube(self, pts, r, mi=0, n=8):
        for a, b in zip(pts, pts[1:]):
            self.tube(a, b, r, mi, n)
            self.sphere(b, r, mi, 6, 4)

    def sphere(self, c, r, mi=0, nu=10, nv=6, scale=(1, 1, 1)):
        c = Vector(c)
        rings = []
        for i in range(1, nv):
            th = math.pi * i / nv
            rings.append([self.bm.verts.new(c + Vector((r * scale[0] * math.sin(th) * math.cos(2 * math.pi * k / nu),
                                                        r * scale[1] * math.sin(th) * math.sin(2 * math.pi * k / nu),
                                                        r * scale[2] * math.cos(th)))) for k in range(nu)])
        top = self.bm.verts.new(c + Vector((0, 0, r * scale[2])))
        bot = self.bm.verts.new(c - Vector((0, 0, r * scale[2])))
        for k in range(nu):
            j = (k + 1) % nu
            self._face((top, rings[0][k], rings[0][j]), mi, True)
            self._face((bot, rings[-1][j], rings[-1][k]), mi, True)
            for a, b in zip(rings, rings[1:]):
                self._face((a[k], b[k], b[j], a[j]), mi, True)

    def quad(self, p0, p1, p2, p3, mi=0, uv=None):
        vs = [self.bm.verts.new(Vector(p)) for p in (p0, p1, p2, p3)]
        f = self._face(vs, mi)
        if f is not None and uv is not None:
            lay = self.bm.loops.layers.uv.verify()
            for lp, q in zip(f.loops, uv):
                lp[lay].uv = q
        return f

    def poly(self, pts, mi=0):
        return self._face([self.bm.verts.new(Vector(p)) for p in pts], mi)

    def prism(self, prof, depth, mi=0, axis="y", off=(0, 0, 0), smooth=False):
        """extrude a 2D profile (list of (u, v)) by depth; axis y: profile in xz, extruded along y (centred)"""
        o = Vector(off)
        a, b = [], []
        for u, v in prof:
            if axis == "y":
                p, q = Vector((u, -depth / 2, v)), Vector((u, depth / 2, v))
            else:
                p, q = Vector((-depth / 2, u, v)), Vector((depth / 2, u, v))
            a.append(self.bm.verts.new(o + p))
            b.append(self.bm.verts.new(o + q))
        n = len(prof)
        self._face(a, mi)
        self._face(b[::-1], mi)
        for k in range(n):
            j = (k + 1) % n
            self._face((a[j], a[k], b[k], b[j]), mi, smooth)

    def build(self, name, mats, coll=None, smooth_normals=False):
        me = bpy.data.meshes.new(name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        self.bm.to_mesh(me)
        self.bm.free()
        for m in mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        (coll or bpy.context.scene.collection).objects.link(ob)
        return ob


def fogify(m, length=900.0, color=(0.08, 0.1, 0.15), start=40.0):
    """distance haze inside a material: mix the surface towards an emissive fog colour by camera distance"""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].links else None
    if src is None:
        return m
    cam = nt.nodes.new("ShaderNodeCameraData")
    mr = nt.nodes.new("ShaderNodeMath")
    mr.operation = "SUBTRACT"
    nt.links.new(cam.outputs["View Distance"], mr.inputs[0])
    mr.inputs[1].default_value = start
    dv = nt.nodes.new("ShaderNodeMath")
    dv.operation = "DIVIDE"
    nt.links.new(mr.outputs[0], dv.inputs[0])
    dv.inputs[1].default_value = -length
    ex = nt.nodes.new("ShaderNodeMath")
    ex.operation = "EXPONENT"
    nt.links.new(dv.outputs[0], ex.inputs[0])
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(ex.outputs[0], inv.inputs[1])
    cl = nt.nodes.new("ShaderNodeClamp")
    nt.links.new(inv.outputs[0], cl.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = tuple(c ** 2.2 for c in color) + (1,)
    em.inputs["Strength"].default_value = 1.0
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(cl.outputs[0], mx.inputs[0])
    nt.links.new(src, mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m
