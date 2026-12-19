"""SET-ALPS-01 — a Swiss gondola line over a gorge at dusk in the snow (new location for the channel).
World axes: the line runs along +Y (downhill). Top station (Bergstation) on a cliff plateau at y -24..8 (z 300);
one lattice pylon at y 79 on the cliff edge; the gorge (river, pine forest) y 95..175 at z ~110; the valley station
(Talstation) at y 222..256 (z 210) on a shelf with a village of chalets beyond it; peaks all around.
Our line x = 0 (cabins go down), the return line x = -6.
    import alps; W = alps.build()   (inside bpy)     W["rope"](s) -> (pos, tangent) of our line at arc length s"""
import math, random, os
import numpy as np
import bpy
from mathutils import Vector, Matrix
import props as P
from meshkit import MB, fogify

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
rnd = random.Random(11)
FOG = (0.09, 0.11, 0.16)
LINE_X, RET_X = 0.0, -6.0
HANG = 3.5                       # clamp (rope) above the cabin floor
Z_TOP, Z_TAL = 300.0, 210.0      # station platform floors
Y_PYL, Z_PYL = 79.0, 313.6       # pylon saddle (rope height)
Y_TOP0, Y_TOP1 = 7.0, -16.0      # rope leaves the top station building at 7; bull wheel at -16
Y_TAL0, Y_TAL1 = 224.0, 250.0    # rope enters the valley station at 224; bull wheel at 250


def V(x, y, z=0.0):
    return Vector((x, y, z))


# ------------------------------------------------------------------ terrain height
def _fbm(x, y, seed, oct_=5, base=0.004):
    r = np.random.RandomState(seed)
    v = np.zeros_like(x)
    a, f = 1.0, base
    for _ in range(oct_):
        ph = r.rand(4) * 100
        ang = r.rand() * math.pi
        u = x * math.cos(ang) + y * math.sin(ang)
        w = -x * math.sin(ang) + y * math.cos(ang)
        v += a * (np.sin(u * f * 6.28 + ph[0]) * np.cos(w * f * 6.28 + ph[1]) +
                  0.5 * np.sin((u + w) * f * 4.1 + ph[2]))
        a *= 0.5
        f *= 2.03
    return v


def height(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    prof_y = [-3000, -900, -300, -120, -40, 0, 70, 82, 92, 100, 175, 190, 205, 216, 300, 600, 900, 1300, 2000, 4000]
    prof_z = [1700, 1250, 640, 380, 304, 300, 296, 288, 180, 112, 112, 150, 196, 206, 203, 195, 260, 620, 1150, 1600]
    z = np.interp(y, prof_y, prof_z)
    ax = np.abs(x)
    side = np.clip((ax - 260) / 900, 0, 1)
    z = z + (side ** 1.6) * (900 + 400 * np.sin(y * 0.0015 + 1.0))       # mountains left and right
    shelf = ((y > 205) & (y < 760)) | ((y > -35) & (y < 75))
    rough = np.where(shelf, 2.5, 26.0) * np.clip(1 - np.exp(-((ax - 30).clip(0)) / 80) + 0.25, 0, 1)
    big = np.where((y < -150) | (y > 800) | (ax > 400), 180.0, 0.0)
    z = z + rough * _fbm(x, y, 3, 5, 0.006) + big * _fbm(x, y, 7, 6, 0.0009)
    # flat under the two stations (the ground must not come up through their floors)
    for (x0, x1, y0, y1, zt) in ((-24, 20, -38, 18, Z_TOP - 1.5), (-24, 20, 210, 268, Z_TAL - 1.5)):
        k = np.clip(np.minimum.reduce([x - x0, x1 - x, y - y0, y1 - y]) / 6.0, 0, 1)
        z = np.where(k > 0, np.minimum(z, zt + (1 - k) * 40.0) * k + z * (1 - k), z)
    # the river channel along the gorge floor
    z = z - 7.0 * np.exp(-((y - 138 - 12 * np.sin(x * 0.01)) / 9.0) ** 2)
    return z


def H(x, y):
    return float(height(np.array([x]), np.array([y]))[0])


# ------------------------------------------------------------------ the rope (our line)
def _rope_ctrl():
    pts = [(Y_TOP1, Z_TOP + HANG), (Y_TOP0, Z_TOP + HANG)]
    def span(y0, z0, y1, z1, sag, n):
        out = []
        for k in range(1, n + 1):
            u = k / n
            out.append((y0 + (y1 - y0) * u, z0 + (z1 - z0) * u - 4 * sag * u * (1 - u)))
        return out
    pts += span(Y_TOP0, Z_TOP + HANG, Y_PYL, Z_PYL, 1.6, 40)
    pts += span(Y_PYL, Z_PYL, Y_TAL0, Z_TAL + HANG, 4.2, 80)
    pts += [(Y_TAL1, Z_TAL + HANG)]
    ys = np.array([p[0] for p in pts])
    zs = np.array([p[1] for p in pts])
    ds = np.sqrt(np.diff(ys) ** 2 + np.diff(zs) ** 2)
    ss = np.concatenate([[0], np.cumsum(ds)])
    return ys, zs, ss


RY, RZ, RS = _rope_ctrl()
S_TOP = float(np.interp(Y_TOP0, RY, RS))       # arc length where the rope leaves the top station
S_PYL = float(np.interp(Y_PYL, RY, RS))
S_TAL = float(np.interp(Y_TAL0, RY, RS))
S_END = float(RS[-1])


def rope(s, x=LINE_X):
    """clamp position and unit tangent of a line at arc length s (from the top bull wheel)"""
    s = min(max(s, 0.0), S_END)
    y = float(np.interp(s, RS, RY))
    z = float(np.interp(s, RS, RZ))
    y2 = float(np.interp(min(s + 0.5, S_END), RS, RY))
    z2 = float(np.interp(min(s + 0.5, S_END), RS, RZ))
    t = Vector((0, y2 - y, z2 - z))
    return V(x, y, z), (t.normalized() if t.length > 1e-6 else V(0, 1, 0))


# ------------------------------------------------------------------ materials
def materials():
    M = {}
    def m(k, *a, **kw):
        M[k] = P.mat("ALP " + k, *a, **kw)
        return M[k]
    # snow / rock terrain by slope
    t = bpy.data.materials.new("ALP terrain")
    nt = t.node_tree
    bs = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.05
    nz.inputs["Detail"].default_value = 8
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(sep.outputs["Z"], add.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(nz.outputs["Fac"], mul.inputs[0])
    mul.inputs[1].default_value = 0.35
    nt.links.new(mul.outputs[0], add.inputs[1])
    mr = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(add.outputs[0], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.86, 0.98
    rock = nt.nodes.new("ShaderNodeTexNoise")
    rock.inputs["Scale"].default_value = 0.6
    rock.inputs["Detail"].default_value = 10
    nt.links.new(tc.outputs["Object"], rock.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeValToRGB")
    rr.color_ramp.elements[0].color = (0.035, 0.032, 0.03, 1)
    rr.color_ramp.elements[1].color = (0.12, 0.11, 0.1, 1)
    nt.links.new(rock.outputs["Fac"], rr.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(mr.outputs[0], mix.inputs["Factor"])
    nt.links.new(rr.outputs[0], mix.inputs["A"])
    mix.inputs["B"].default_value = (0.78, 0.82, 0.9, 1)
    nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.75
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.4
    nt.links.new(rock.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    M["terrain"] = fogify(t, 1100, FOG)
    m("snow", (0.86, 0.89, 0.95), 0.6)
    m("pine", (0.05, 0.12, 0.07), 0.8)
    m("bark", (0.18, 0.11, 0.07), 0.9)
    m("steel", (0.45, 0.47, 0.5), 0.45, 0.8)
    m("steel_d", (0.16, 0.17, 0.19), 0.5, 0.7)
    m("rope", (0.3, 0.3, 0.32), 0.35, 0.9)
    m("yellow", (0.9, 0.7, 0.08), 0.5)
    m("concrete", (0.5, 0.5, 0.49), 0.85)
    m("concrete_d", (0.3, 0.3, 0.3), 0.9)
    m("roof", (0.2, 0.21, 0.23), 0.6, 0.5)
    m("red", (0.72, 0.05, 0.07), 0.4)
    m("rubber", (0.04, 0.04, 0.045), 0.8)
    M["wood"] = P.wood("ALP wood", (0.42, 0.25, 0.13), planks=True, rough=0.6, scale=0.8)
    M["wood_d"] = P.wood("ALP wood dark", (0.24, 0.13, 0.07), planks=True, rough=0.7, scale=0.8)
    m("stone", (0.42, 0.41, 0.4), 0.9)
    m("shutter", (0.12, 0.3, 0.16), 0.55)
    m("frame", (0.93, 0.92, 0.88), 0.5)
    M["glass"] = P.glass("ALP glass", (0.85, 0.9, 0.95), 0.03)
    M["win_lit"] = P.emit("ALP window lit", (1.0, 0.72, 0.4), 6.0)
    M["win_lit2"] = P.emit("ALP window lit 2", (1.0, 0.82, 0.55), 3.5)
    M["win_dark"] = P.mat("ALP window dark", (0.03, 0.035, 0.045), 0.1)
    M["lamp"] = P.emit("ALP lamp", (1.0, 0.78, 0.5), 40.0)
    M["lamp_w"] = P.emit("ALP lamp white", (0.92, 0.95, 1.0), 30.0)
    M["redlamp"] = P.emit("ALP red lamp", (1.0, 0.08, 0.05), 30.0)
    M["water"] = P.mat("ALP river", (0.03, 0.05, 0.06), 0.05)
    m("asphalt", (0.1, 0.1, 0.11), 0.7)
    for k in ("snow", "pine", "bark", "stone", "wood", "wood_d", "roof", "concrete", "concrete_d", "steel", "steel_d",
              "win_lit", "win_lit2", "shutter", "frame", "red", "asphalt", "lamp"):
        fogify(M[k], 1100, FOG)
    return M


def tex(name, fn, emit=0.0):
    return P.image(name, os.path.join(TEX, fn), strength=emit, rough=0.6)


# ------------------------------------------------------------------ world / sky / moon
def sky():
    w = bpy.data.worlds.new("ALP dusk")
    bpy.context.scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.0, (0.035, 0.04, 0.06, 1)
    cr.elements[1].position, cr.elements[1].color = 0.55, (0.006, 0.01, 0.025, 1)
    e = cr.elements.new(0.08)
    e.color = (0.09, 0.1, 0.15, 1)                     # the hazy glow over the horizon (snow clouds)
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise")            # clouds
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 0.45
    nt.links.new(ramp.outputs[0], mx.inputs["A"])
    nt.links.new(nz.outputs["Fac"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 3.2
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 900))
    moon = bpy.context.object
    moon.name = "Moon (through clouds)"
    moon.data.energy = 0.55
    moon.data.color = (0.7, 0.78, 1.0)
    moon.data.angle = math.radians(6)
    moon.rotation_euler = (math.radians(58), 0, math.radians(-35))
    return moon


# ------------------------------------------------------------------ terrain mesh
def terrain(M):
    xs = np.concatenate([np.linspace(-4200, -900, 34), np.linspace(-880, 880, 177), np.linspace(900, 4200, 34)])
    ys = np.concatenate([np.linspace(-4000, -330, 37), np.linspace(-320, 900, 245), np.linspace(920, 5000, 42)])
    X, Y = np.meshgrid(xs, ys)
    Z = height(X, Y)
    nx, ny = len(xs), len(ys)
    me = bpy.data.meshes.new("Terrain")
    verts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    idx = np.arange(nx * ny).reshape(ny, nx)
    q = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], 1)
    me.from_pydata(verts.tolist(), [], q.tolist())
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("Terrain", me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(M["terrain"])
    # the river: a dark ribbon of water in the channel
    mb = MB()
    for k in range(-60, 60):
        x0, x1 = k * 10.0, (k + 1) * 10.0
        y0 = 138 + 12 * math.sin(x0 * 0.01)
        y1 = 138 + 12 * math.sin(x1 * 0.01)
        z0, z1 = H(x0, y0) + 3.2, H(x1, y1) + 3.2
        mb.quad((x0, y0 - 5, z0), (x1, y1 - 5, z1), (x1, y1 + 5, z1), (x0, y0 + 5, z0), 0)
    mb.build("River", [M["water"]])
    return ob


# ------------------------------------------------------------------ pines (instanced by a particle system)
def pine_proto(M, name="Pine", h=14.0, r=3.2, seed=0):
    rr = random.Random(seed)
    mb = MB()
    mb.tube((0, 0, 0), (0, 0, h * 0.3), 0.25, 1, 6)
    tiers = 7
    for i in range(tiers):
        u = i / tiers
        z0 = h * (0.16 + 0.78 * u)
        R = r * (1 - u) ** 1.05 + 0.35
        n = 14
        top = mb.bm.verts.new(Vector((0, 0, z0 + h * 0.2)))
        ring = []
        for k in range(n):
            a = 2 * math.pi * (k + rr.random() * 0.3) / n
            rk = R * (0.75 if k % 2 else 1.0) * rr.uniform(0.9, 1.1)
            ring.append(mb.bm.verts.new(Vector((rk * math.cos(a), rk * math.sin(a), z0 - (0.35 if k % 2 == 0 else 0.0)))))
        for k in range(n):
            j = (k + 1) % n
            mb._face((top, ring[k], ring[j]), 0, True)
        # snow on the upper side of each tier
        stop = mb.bm.verts.new(Vector((0, 0, z0 + h * 0.2 + 0.05)))
        sring = [mb.bm.verts.new(Vector((v.co.x * 0.8, v.co.y * 0.8, v.co.z + 0.3 + h * 0.2 * 0.2))) for v in ring]
        for k in range(n):
            j = (k + 1) % n
            if k % 3 != 2:
                mb._face((stop, sring[k], sring[j]), 2, True)
    return mb.build(name, [M["pine"], M["bark"], M["snow"]])


def forest(M, ter):
    protos = [pine_proto(M, f"Pine {k}", h=rnd.uniform(11, 18), r=rnd.uniform(2.6, 3.6), seed=k) for k in range(4)]
    coll = bpy.data.collections.new("Pines")
    bpy.context.scene.collection.children.link(coll)
    for p in protos:
        bpy.context.scene.collection.objects.unlink(p)
        coll.objects.link(p)
        p.hide_render = False
    coll.hide_render = False
    lc = bpy.context.view_layer.layer_collection.children["Pines"]
    lc.exclude = True
    # density: gentle slopes, away from the stations, the village streets and the cliff faces
    vg = ter.vertex_groups.new(name="forest")
    me = ter.data
    for v in me.vertices:
        x, y, z = v.co
        n = v.normal
        w = 1.0 if n.z > 0.82 else 0.0
        if -40 < y < 75 and abs(x) < 120:
            w = 0.0                                      # top plateau around the station
        if 205 < y < 700 and abs(x) < 380:
            w *= 0.12                                    # the village shelf: only a few trees
        if abs(x) < 14 and -40 < y < 260:
            w = 0.0                                      # the line corridor
        if z > 1250:
            w = 0.0                                      # above the tree line
        far = max(abs(x), abs(y - 150))
        if far > 2600:
            w = 0.0
        vg.add([v.index], w, "REPLACE")
    ps = ter.modifiers.new("forest", "PARTICLE_SYSTEM").particle_system
    st = ps.settings
    st.type = "HAIR"
    st.use_advanced_hair = True
    st.count = 26000
    st.hair_length = 1.0
    st.render_type = "COLLECTION"
    st.instance_collection = coll
    st.use_collection_pick_random = True
    st.use_rotation_instance = True
    st.use_rotations = True
    st.rotation_mode = "GLOB_Z"
    st.phase_factor_random = 2.0
    st.particle_size = 1.0
    st.size_random = 0.45
    st.emit_from = "FACE"
    st.distribution = "RAND"
    ps.vertex_group_density = "forest"
    ps.seed = 5
    return coll


# ------------------------------------------------------------------ lattice pylon
def pylon(M, y=Y_PYL, ztop=Z_PYL):
    zg = H(0, y) - 1.0
    mb = MB()
    hgt = ztop - zg + 1.5            # the tower top and its crossarm stand ABOVE the rope: cabins pass under
    base_w, top_w = 7.0, 2.4
    xc = (LINE_X + RET_X) / 2
    def leg(sx, sy, u):
        w = base_w + (top_w - base_w) * u
        return V(xc + sx * w / 2, y + sy * w / 2, zg + hgt * u)
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    n = 9
    for sx, sy in corners:
        for k in range(n):
            mb.beam(leg(sx, sy, k / n), leg(sx, sy, (k + 1) / n), 0.32, mi=0)
    for k in range(n + 1):
        u = k / n
        for i in range(4):
            a, b = corners[i], corners[(i + 1) % 4]
            mb.beam(leg(*a, u), leg(*b, u), 0.16, mi=0)
            if k < n:
                mb.beam(leg(*a, u), leg(*b, (k + 1) / n), 0.12, mi=0)
                mb.beam(leg(*b, u), leg(*a, (k + 1) / n), 0.12, mi=0)
    # concrete footings
    for sx, sy in corners:
        p = leg(sx, sy, 0)
        mb.box(p - V(0, 0, 0.6), (1.6, 1.6, 2.2), 2)
    # crossarm and the sheave trains under each rope
    zt = zg + hgt
    mb.box(V(xc, y, zt + 0.5), (11.5, 1.0, 1.0), 0)
    for x in (LINE_X, RET_X):
        mb.box(V(x, y, ztop + 0.75), (0.5, 6.0, 0.3), 1)               # the balance beam
        for k in range(6):                                              # hold-down sheaves riding on the rope
            yy = y - 2.5 + k
            mb.tube(V(x - 0.18, yy, ztop + 0.32), V(x + 0.18, yy, ztop + 0.32), 0.3, 1, 14)
        mb.box(V(x, y, (ztop + 0.75 + zt) / 2), (0.3, 0.3, zt - ztop - 0.65), 0)
    # maintenance ladder and platform
    for k in range(int(hgt / 0.35)):
        zz = zg + 0.4 + k * 0.35
        u = (zz - zg) / hgt
        p = leg(1, -1, u)
        mb.beam(p + V(0.0, -0.45, 0), p + V(0.0, -0.95, 0), 0.04, mi=1)
    mb.box(V(xc, y - 1.6, zt + 0.05), (8.0, 1.1, 0.08), 1)
    for xx in np.linspace(xc - 4, xc + 4, 9):
        mb.beam(V(xx, y - 2.1, zt), V(xx, y - 2.1, zt + 1.1), 0.05, mi=1)
    mb.beam(V(xc - 4, y - 2.1, zt + 1.1), V(xc + 4, y - 2.1, zt + 1.1), 0.05, mi=1)
    ob = mb.build("Pylon", [M["steel"], M["steel_d"], M["concrete"]])
    # warning light on top
    P.sphere(V(xc, y, zt + 1.6), 0.18, M["redlamp"], "Pylon red light")
    # snow on the crossarm
    P.box(V(xc, y, zt + 1.04), (11.4, 0.9, 0.08), M["snow"], "Pylon snow")
    return ob


def ropes(M):
    for x, nm in ((LINE_X, "Rope down"), (RET_X, "Rope up")):
        cu = bpy.data.curves.new(nm, "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth, cu.bevel_resolution = 0.028, 2
        sp = cu.splines.new("POLY")
        sp.points.add(len(RY) - 1)
        for p_, y, z in zip(sp.points, RY, RZ):
            p_.co = (x, y, z, 1)
        o = bpy.data.objects.new(nm, cu)
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.append(M["rope"])
    # the return line is joined around the bull wheels
    for y, z in ((Y_TOP1, Z_TOP + HANG), (Y_TAL1, Z_TAL + HANG)):
        cu = bpy.data.curves.new("Rope bend", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.028
        sp = cu.splines.new("POLY")
        sp.points.add(16)
        cx = (LINE_X + RET_X) / 2
        sgn = -1 if y < 0 else 1
        for k, p_ in enumerate(sp.points):
            a = math.pi * k / 16
            p_.co = (cx + 3 * math.cos(a), y + sgn * 3 * math.sin(a), z, 1)
        o = bpy.data.objects.new("Rope bend", cu)
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.append(M["rope"])


# ------------------------------------------------------------------ stations
def station(M, kind):
    """kind 'berg': y -24..8 at z 300 (cabin leaves towards +y); 'tal': y 220..256 at z 210 (cabin arrives from -y)"""
    top = kind == "berg"
    z0 = Z_TOP if top else Z_TAL
    ya, yb = (-26.0, 8.0) if top else (220.0, 258.0)
    ymid = (ya + yb) / 2
    xa, xb = -12.0, 7.5
    mb = MB()
    # concrete base and platform (floor at z0)
    gz = min(H(x, y) for x in (xa, xb) for y in (ya, yb)) - 6
    mb.box(V((xa + xb) / 2, ymid, (gz + z0) / 2 - 0.1), (xb - xa, yb - ya, z0 - gz - 0.2), 0)
    mb.box(V((xa + xb) / 2, ymid, z0 - 0.1), (xb - xa, yb - ya, 0.2), 1)
    # side walls: concrete lower band, glass curtain above (mullions), the open end where the rope goes out
    H_ = 9.0
    for x in (xa, xb):
        mb.box(V(x, ymid, z0 + 0.6), (0.4, yb - ya, 1.2), 0)
        for k in range(int((yb - ya) / 2.5) + 1):
            yy = ya + k * 2.5
            mb.box(V(x, yy, z0 + H_ / 2), (0.25, 0.18, H_), 3)
        mb.box(V(x, ymid, z0 + H_ - 0.2), (0.4, yb - ya, 0.4), 3)
    # back wall (closed end) with the doors to the street / the ticket hall
    yend = ya if top else yb
    yopen = yb if top else ya
    mb.box(V((xa + xb) / 2, yend, z0 + H_ / 2), (xb - xa, 0.4, H_), 0)
    # the open end: a deep steel portal, snow shield
    mb.box(V((xa + xb) / 2, yopen, z0 + H_ - 1.0), (xb - xa + 0.6, 0.8, 2.0), 3)
    for x in (xa, xb):
        mb.box(V(x, yopen, z0 + H_ / 2), (0.6, 0.8, H_), 3)
    # roof: shallow pitched steel roof with a snow layer
    mb.box(V((xa + xb) / 2, ymid, z0 + H_ + 0.25), (xb - xa + 2.0, yb - ya + 2.0, 0.5), 4)
    mb.box(V((xa + xb) / 2, ymid, z0 + H_ + 0.62), (xb - xa + 1.8, yb - ya + 1.8, 0.25), 5)
    # the bull wheel (horizontal, under the roof at the closed end) and the station rail for the cabins
    yb_w = Y_TOP1 if top else Y_TAL1
    cx = (LINE_X + RET_X) / 2
    for k in range(36):
        a0, a1 = 2 * math.pi * k / 36, 2 * math.pi * (k + 1) / 36
        mb.beam(V(cx + 3 * math.cos(a0), yb_w + 3 * math.sin(a0), z0 + HANG + 0.1),
                V(cx + 3 * math.cos(a1), yb_w + 3 * math.sin(a1), z0 + HANG + 0.1), 0.35, 0.5, mi=6)
    for k in range(6):
        a = math.pi * k / 3
        mb.beam(V(cx, yb_w, z0 + HANG + 0.1), V(cx + 3 * math.cos(a), yb_w + 3 * math.sin(a), z0 + HANG + 0.1), 0.18,
                mi=6)
    mb.tube(V(cx, yb_w, z0 + HANG + 0.1), V(cx, yb_w, z0 + H_), 0.35, 6, 12)
    for x in (LINE_X, RET_X):
        mb.box(V(x, ymid, z0 + HANG + 0.55), (0.25, yb - ya - 2, 0.3), 6)          # the station rail
        for k in range(8):
            yy = ya + 2 + k * (yb - ya - 4) / 7
            mb.beam(V(x, yy, z0 + HANG + 0.7), V(x, yy, z0 + H_), 0.15, mi=6)
    # platform edges (yellow), a barrier, the rubber floor strip where the cabins pass
    for x in (LINE_X + 1.2, RET_X - 1.2, LINE_X - 1.2, RET_X + 1.2):
        mb.box(V(x, ymid, z0 + 0.01), (0.18, yb - ya - 2, 0.02), 7)
    mb.box(V((LINE_X + RET_X) / 2, ymid, z0 + 0.02), (2.0, yb - ya - 4, 0.03), 8)
    ob = mb.build("Station " + kind, [M["concrete"], M["concrete_d"], M["glass"], M["steel_d"], M["roof"], M["snow"],
                                     M["steel"], M["yellow"], M["rubber"]])
    # glazing panes (one object: thin boxes)
    gm = MB()
    for x in (xa, xb):
        gm.box(V(x, ymid, z0 + 1.2 + (H_ - 1.6) / 2), (0.03, yb - ya, H_ - 1.6), 0)
    gob = gm.build("Station glass " + kind, [M["glass"]])
    # ceiling lights (warm white tubes + area lights)
    lights = []
    for k in range(4):
        yy = ya + 4 + k * (yb - ya - 8) / 3
        for x in (LINE_X + 2.5, RET_X - 2.5):
            P.box(V(x, yy, z0 + H_ - 0.5), (0.2, 2.4, 0.08), M["lamp_w"], "Station tube")
        l = P.area_light(V(-2.5, yy, z0 + H_ - 0.7), V(-2.5, yy, z0), 320.0 if top else 260.0, size=3, size_y=6,
                         color=(1.0, 0.95, 0.88), name=f"Station light {kind} {k}")
        lights.append(l)
    # signs
    sname = "sign_berg.png" if top else "sign_tal.png"
    s = P.plane(V((xa + xb) / 2, yend + (0.22 if top else -0.22), z0 + H_ - 1.6), (8.0, 1.6),
                tex("Sign " + kind, sname, 0.6), rot=(math.pi / 2, 0, 0))
    s.name = "Sign " + kind
    lt = P.plane(V(xa + 0.3, ymid, z0 + 4.2), (6.0, 1.0), tex("Letzte " + kind, "letzte.png", 0.5),
                 rot=(math.pi / 2, 0, -math.pi / 2))
    lt.name = "Letzte Fahrt " + kind
    fp = P.plane(V(xb - 0.25, ymid - 3, z0 + 1.9), (1.0, 1.3), tex("Fahrplan " + kind, "fahrplan.png", 0.15),
                 rot=(math.pi / 2, 0, math.pi / 2))
    fp.name = "Fahrplan " + kind
    for i, (fn, yy) in enumerate((("warn_lehnen.png", ymid + 4), ("warn_einstieg.png", ymid - 6))):
        w_ = P.plane(V(xb - 0.25, yy, z0 + 2.2), (0.9, 0.4), tex(f"Warn {kind} {i}", fn, 0.1),
                     rot=(math.pi / 2, 0, math.pi / 2))
    # the clock
    ck = "clock_1731.png" if top else "clock_1847.png"
    cz = z0 + 5.2
    cyl_ = P.cyl(V(xa + 0.25, ymid + 6, cz), V(xa + 0.45, ymid + 6, cz), 0.62, M["steel_d"], "Clock body " + kind, 32)
    face = P.plane(V(xa + 0.47, ymid + 6, cz), (1.1, 1.1), tex("Clock " + kind, ck, 0.8),
                   rot=(math.pi / 2, 0, -math.pi / 2))
    face.name = "Clock face " + kind
    out = dict(obj=ob, lights=lights, z0=z0, ya=ya, yb=yb, xa=xa, xb=xb)
    if not top:
        out["booth"] = booth(M, V(xb - 2.6, ya + 6.5, z0))
    return out


def booth(M, c):
    """the operator's booth: glass box with a desk, dark monitors, a control panel, an empty chair turned away"""
    mb = MB()
    w, d, h = 2.4, 3.0, 2.6
    mb.box(c + V(0, 0, 0.05), (w, d, 0.1), 0)
    mb.box(c + V(0, 0, h), (w + 0.2, d + 0.2, 0.15), 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.box(c + V(sx * w / 2, sy * d / 2, h / 2), (0.08, 0.08, h), 0)
    for sx in (-1, 1):                                                    # lower panels (hollow: 4 thin walls)
        mb.box(c + V(sx * (w / 2 - 0.03), 0, 0.45), (0.06, d, 0.8), 1)
    for sy in (-1, 1):
        mb.box(c + V(0, sy * (d / 2 - 0.03), 0.45), (w, 0.06, 0.8), 1)
    mb.box(c + V(-w / 2 + 0.4, 0, 0.82), (0.7, d - 0.3, 0.06), 2)       # desk
    for k in range(3):
        mb.box(c + V(-w / 2 + 0.22, -0.8 + k * 0.8, 1.15), (0.06, 0.62, 0.4), 3)   # dark monitors
    mb.box(c + V(-w / 2 + 0.5, 0.0, 0.9), (0.4, 1.0, 0.08), 3)          # control panel
    # the chair (its own object, pivot on its column: it can turn), turned towards the window
    cm = MB()
    cm.tube(V(0, 0, 0.05), V(0, 0, 0.45), 0.03, 0, 8)
    cm.box(V(0, 0, 0.5), (0.48, 0.48, 0.08), 0)
    cm.box(V(0.22, 0.05, 0.82), (0.07, 0.44, 0.6), 0, rot=Matrix.Rotation(0.15, 3, "Z"))
    for k in range(5):
        a = 2 * math.pi * k / 5
        cm.beam(V(0, 0, 0.06), V(0.3 * math.cos(a), 0.3 * math.sin(a), 0.03), 0.04, mi=0)
    chair = cm.build("Booth chair", [M["rubber"]])
    chair.location = c + V(0.1, 0.4, 0)
    ob = mb.build("Booth", [M["steel_d"], M["red"], M["wood_d"], M["rubber"], M["rubber"]])
    g = MB()
    for sx in (-1, 1):
        g.box(c + V(sx * w / 2, 0, 0.85 + (h - 0.85) / 2), (0.02, d, h - 0.85), 0)
    for sy in (-1, 1):
        g.box(c + V(0, sy * d / 2, 0.85 + (h - 0.85) / 2), (w, 0.02, h - 0.85), 0)
    g.build("Booth glass", [M["glass"]])
    # a mug left on the desk, the cap of the operator on the panel
    P.cyl(c + V(-w / 2 + 0.5, 0.9, 0.85), c + V(-w / 2 + 0.5, 0.9, 0.95), 0.04, M["frame"], "Booth mug")
    # one monitor left on standby: a faint cold glow over the empty chair (so the turning chair reads in the dark)
    P.area_light(c + V(-w / 2 + 0.3, 0.0, 1.2), c + V(0.1, 0.4, 0.6), 22.0, size=0.5, size_y=0.35,
                 color=(0.55, 0.75, 1.0), name="Booth monitor glow")
    return dict(obj=ob, chair=chair, c=c)


# ------------------------------------------------------------------ chalets (instanced prototypes) and the village
def chalet_proto(M, k):
    rr = random.Random(100 + k)
    W, D = rr.uniform(9, 12), rr.uniform(8, 11)
    floors = rr.choice((2, 2, 3))
    fh = 2.8
    mb = MB()
    # stone ground floor, timber above
    mb.box(V(0, 0, fh / 2), (W, D, fh), 0)
    mb.box(V(0, 0, fh + (floors - 1) * fh / 2), (W - 0.1, D - 0.1, (floors - 1) * fh), 1)
    top = floors * fh
    # gable roof: ridge along x (gable faces +/-y = the front with the balconies)
    ov = 1.4
    rh = W * 0.32
    for sx in (-1, 1):
        mb.poly([V(sx * (W / 2 + ov), -D / 2 - ov, top - 0.2), V(0, -D / 2 - ov, top + rh),
                 V(0, D / 2 + ov, top + rh), V(sx * (W / 2 + ov), D / 2 + ov, top - 0.2)], 2)
        mb.poly([V(sx * (W / 2 + ov), -D / 2 - ov, top - 0.05), V(0, -D / 2 - ov, top + rh + 0.25),
                 V(0, D / 2 + ov, top + rh + 0.25), V(sx * (W / 2 + ov), D / 2 + ov, top - 0.05)], 3)
    for sy in (-1, 1):                                                  # gable walls (timber)
        mb.poly([V(-W / 2, sy * D / 2, top), V(W / 2, sy * D / 2, top), V(0, sy * D / 2, top + rh)], 1)
    # windows (lit or dark), shutters, balconies on the front (-y) and the back
    lit = []
    for f_ in range(floors):
        for sy in (-1, 1):
            nwin = 3 if W < 10.5 else 4
            for i in range(nwin):
                x = -W / 2 + W * (i + 0.5) / nwin
                z = f_ * fh + 1.45
                mi = 4 if rr.random() < 0.6 else 5
                mb.box(V(x, sy * (D / 2 + 0.03), z), (1.0, 0.06, 1.25), mi)
                mb.box(V(x, sy * (D / 2 + 0.06), z), (1.12, 0.04, 0.08), 6)
                for sx in (-1, 1):
                    mb.box(V(x + sx * 0.78, sy * (D / 2 + 0.08), z), (0.5, 0.05, 1.3), 7)
                if mi == 4:
                    lit.append(V(x, sy * (D / 2 + 0.8), z))
        if f_ >= 1:
            for sy in (-1, 1):
                z = f_ * fh
                mb.box(V(0, sy * (D / 2 + 0.75), z), (W + 0.6, 1.5, 0.15), 1)
                mb.box(V(0, sy * (D / 2 + 1.45), z + 0.55), (W + 0.6, 0.08, 0.95), 8)          # carved railing board
                mb.box(V(0, sy * (D / 2 + 0.75), z + 0.17), (W + 0.5, 1.4, 0.05), 3)          # snow on the balcony
    # chimney, the door, a woodpile
    mb.box(V(W * 0.25, D * 0.15, top + rh * 0.6), (0.7, 0.7, rh * 0.9 + 1.0), 0)
    mb.box(V(-W * 0.2, -D / 2 - 0.05, 1.1), (1.1, 0.12, 2.2), 8)
    for j in range(5):
        mb.tube(V(W / 2 + 0.3, -D / 4 + j * 0.25, 0.15 + (j % 2) * 0.25), V(W / 2 + 0.3, -D / 4 + j * 0.25 + 0.01,
                0.15 + (j % 2) * 0.25), 0.12, 8, 6)
    ob = mb.build(f"Chalet {k}", [M["stone"], M["wood"], M["roof"], M["snow"], M["win_lit"], M["win_dark"],
                                  M["frame"], M["shutter"], M["wood_d"]])
    return ob


def village(M):
    protos = [chalet_proto(M, k) for k in range(5)]
    coll = bpy.data.collections.new("Chalets")
    bpy.context.scene.collection.children.link(coll)
    for p in protos:
        bpy.context.scene.collection.objects.unlink(p)
        coll.objects.link(p)
        p.location = (0, 0, -2000)
    spots = []
    # two streets along x at y 300 and y 430, a curving road up to the valley station, scattered farms beyond
    for yy, n in ((292, 13), (318, 12), (418, 12), (446, 11), (560, 9), (640, 7)):
        for i in range(n):
            x = -260 + 520 * (i + rnd.uniform(0.1, 0.9)) / n
            if abs(x) < 26 and yy < 330:
                continue
            spots.append((x + rnd.uniform(-6, 6), yy + rnd.uniform(-6, 6)))
    insts = []
    for i, (x, y) in enumerate(spots):
        p = protos[i % len(protos)]
        o = bpy.data.objects.new(f"Chalet inst {i}", p.data)
        bpy.context.scene.collection.objects.link(o)
        o.location = (x, y, H(x, y) - 0.6)
        o.rotation_euler = (0, 0, math.radians(rnd.choice((0, 180)) + rnd.uniform(-12, 12)))
        o.scale = (rnd.uniform(0.9, 1.1),) * 3
        insts.append(o)
    # roads: snowy asphalt strips draped on the terrain + street lamps (emissive heads, a few real lights)
    mb = MB()
    lamps = []
    for yy in (305, 432):
        for k in range(-30, 30):
            x0, x1 = k * 10.0, (k + 1) * 10.0
            mb.quad((x0, yy - 3, H(x0, yy - 3) + 0.15), (x1, yy - 3, H(x1, yy - 3) + 0.15),
                    (x1, yy + 3, H(x1, yy + 3) + 0.15), (x0, yy + 3, H(x0, yy + 3) + 0.15), 0)
            if k % 3 == 0:
                lamps.append(V(x0, yy - 4, H(x0, yy - 4)))
    pts = [(6, 258), (14, 270), (20, 290), (24, 305), (30, 340), (34, 380), (36, 432)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        mb.quad((x0 - 3, y0, H(x0 - 3, y0) + 0.15), (x0 + 3, y0, H(x0 + 3, y0) + 0.15),
                (x1 + 3, y1, H(x1 + 3, y1) + 0.15), (x1 - 3, y1, H(x1 - 3, y1) + 0.15), 0)
        lamps.append(V(x0 + 4, y0, H(x0 + 4, y0)))
    mb.build("Roads", [M["asphalt"]])
    lm = MB()
    for p in lamps:
        lm.tube(p, p + V(0, 0, 5.0), 0.07, 0, 8)
        lm.beam(p + V(0, 0, 5.0), p + V(0.8, 0, 5.0), 0.08, mi=0)
        lm.box(p + V(0.95, 0, 4.92), (0.45, 0.25, 0.12), 0)
        lm.box(p + V(0.95, 0, 4.84), (0.36, 0.18, 0.03), 1)
    lm.build("Street lamps", [M["steel_d"], M["lamp"]])
    for i, p in enumerate(lamps[::2]):
        bpy.ops.object.light_add(type="POINT", location=p + V(0.95, 0, 4.6))
        l = bpy.context.object
        l.name = f"Street light {i}"
        l.data.energy = 1800.0
        l.data.color = (1.0, 0.7, 0.42)
        l.data.shadow_soft_size = 0.3
    return insts


# ------------------------------------------------------------------ cars (made-up models, no badges)
def car_proto(M, k, color):
    L_, W_, H_ = (4.2, 1.78, 1.45) if k == 0 else (4.6, 1.86, 1.7)
    mb = MB()
    if k == 0:   # hatchback
        prof = [(-L_ / 2, 0.32), (L_ / 2, 0.32), (L_ / 2 + 0.05, 0.62), (L_ / 2 - 0.15, 0.86), (L_ / 2 - 0.95, 0.98),
                (L_ / 2 - 1.75, 1.42), (-L_ / 2 + 0.45, 1.45), (-L_ / 2 + 0.08, 1.15), (-L_ / 2, 0.6)]
    else:        # estate / SUV
        prof = [(-L_ / 2, 0.38), (L_ / 2, 0.38), (L_ / 2 + 0.05, 0.75), (L_ / 2 - 0.2, 1.0), (L_ / 2 - 1.05, 1.1),
                (L_ / 2 - 1.8, 1.66), (-L_ / 2 + 0.2, 1.68), (-L_ / 2 + 0.02, 1.25), (-L_ / 2, 0.7)]
    prof = [(y, z) for y, z in prof]
    mb.prism([(u, v) for u, v in prof], W_, 0, axis="x")
    # glass band (side windows + windscreens): a slightly narrower, inset prism over the upper part
    gl = [p for p in prof if p[1] > (0.95 if k == 0 else 1.08)]
    zc = (0.98 if k == 0 else 1.1) + 0.02
    gp = [(prof[4][0] - 0.05, zc), (gl[0][0] - 0.1, gl[0][1] - 0.06), (gl[-1][0] + 0.06, gl[-1][1] - 0.06),
          (prof[7][0] + 0.05, zc)]
    mb.prism(gp, W_ + 0.02, 1, axis="x")
    for sy in (-1, 1):
        for xw in (-L_ / 2 + 0.8, L_ / 2 - 0.8):
            mb.tube(V(sy * (W_ / 2 - 0.12), xw, 0.33), V(sy * (W_ / 2 + 0.02), xw, 0.33), 0.33, 2, 16)
            mb.tube(V(sy * (W_ / 2 + 0.0), xw, 0.33), V(sy * (W_ / 2 + 0.03), xw, 0.33), 0.2, 3, 12)
    for sx in (-1, 1):
        mb.box(V(sx * (W_ / 2 - 0.25), L_ / 2 + 0.02, 0.72), (0.34, 0.06, 0.12), 4)     # headlights
        mb.box(V(sx * (W_ / 2 - 0.2), -L_ / 2 - 0.02, 0.8), (0.3, 0.06, 0.14), 5)      # tail lights
        mb.box(V(sx * (W_ / 2 + 0.08), L_ / 2 - 1.85, 1.02), (0.16, 0.1, 0.1), 0)        # mirrors
    mb.box(V(0, L_ / 2 + 0.03, 0.45), (W_ - 0.3, 0.06, 0.22), 2)                         # grille / bumper
    mb.box(V(0, 0, 0.0), (W_ - 0.1, L_ - 0.3, 0.02), 6)
    m = P.mat(f"Car paint {k}", color, 0.25, 0.4)
    ob = mb.build(f"Car {k}", [m, M["glass"], M["rubber"], M["steel"], M["lamp_w"], M["redlamp"], M["snow"]])
    for poly in ob.data.polygons:
        poly.use_smooth = False
    return ob


def cars(M):
    a = car_proto(M, 0, (0.55, 0.04, 0.05))
    b = car_proto(M, 1, (0.08, 0.1, 0.14))
    c = car_proto(M, 0, (0.75, 0.76, 0.78))
    out = {"parked": [], "moving": []}
    for i, (p, x, y, r) in enumerate(((a, 12, 262, 90), (b, 16.5, 262, 90), (c, -40, 300, 0), (b, 60, 309, 180),
                                     (a, -120, 428, 0), (c, 140, 436, 180))):
        o = bpy.data.objects.new(f"Parked car {i}", p.data)
        bpy.context.scene.collection.objects.link(o)
        o.location = (x, y, H(x, y) + 0.1)
        o.rotation_euler = (0, 0, math.radians(r))
        out["parked"].append(o)
    for i, p in enumerate((b, a)):
        o = bpy.data.objects.new(f"Moving car {i}", p.data)
        bpy.context.scene.collection.objects.link(o)
        out["moving"].append(o)
    for p in (a, b, c):
        p.location = (0, 0, -3000)
    return out


# ------------------------------------------------------------------ falling snow: a periodic tile, kept around the camera
SNOW_L = 26.0


def snowfall(M):
    rr = np.random.RandomState(4)
    n = 2600
    pts = rr.rand(n, 3) * SNOW_L
    mb = MB()
    for p in pts:
        c = Vector(p)
        a, b = rr.rand() * math.pi, rr.rand() * math.pi
        u = Vector((math.cos(a), math.sin(a), 0)) * 0.012
        v = Vector((0, math.cos(b), math.sin(b))) * 0.012
        mb.quad(c - u - v, c + u - v, c + u + v, c - u + v, 0)
    m = P.emit("Snowflake", (0.85, 0.9, 1.0), 1.6)
    ob = mb.build("Snowfall", [m])
    for ax_, nm in ((0, "x"), (1, "y"), (2, "z")):
        am = ob.modifiers.new("arr " + nm, "ARRAY")
        am.count = 3
        am.use_relative_offset = False
        am.use_constant_offset = True
        off = [0, 0, 0]
        off[ax_] = SNOW_L
        am.constant_offset_displace = off
    ob.visible_shadow = False
    return ob


def snow_at(ob, cam_pos, t):
    """place the periodic snow tile so the flakes drift (wind +x, fall) and always surround the camera"""
    drift = Vector((2.6 * t + 0.6 * math.sin(t * 0.7), 0.8 * t, -1.3 * t))
    base = cam_pos - Vector((SNOW_L * 1.5,) * 3)
    off = Vector(((base.x - drift.x) % SNOW_L, (base.y - drift.y) % SNOW_L, (base.z - drift.z) % SNOW_L))
    ob.location = base - off + Vector((SNOW_L * 0.0,) * 3)


# ------------------------------------------------------------------ build all
def build():
    M = materials()
    moon = sky()
    ter = terrain(M)
    forest(M, ter)
    pylon(M)
    ropes(M)
    top = station(M, "berg")
    tal = station(M, "tal")
    vil = village(M)
    cr = cars(M)
    snow = snowfall(M)
    return dict(M=M, moon=moon, terrain=ter, top=top, tal=tal, village=vil, cars=cr, snow=snow, rope=rope)


if __name__ == "__main__":
    print("S_TOP", S_TOP, "S_PYL", S_PYL, "S_TAL", S_TAL, "S_END", S_END)
    for s in (0, S_TOP, 80, 106, 150, 200, S_TAL):
        p, t = rope(s)
        print(round(s, 1), tuple(round(v, 1) for v in p), "ground", round(H(p.x, p.y), 1))
