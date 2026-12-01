"""«باران» — effects. Everything is a pure function of the frame (geometry nodes on scene time), so every worker chat
renders exactly the same rain without any simulation cache.

    import fx
    rain = fx.rain(bounds, holes=[stop_box], intensity_keys=[(f, 0..1)])
    fx.sizzle(bounds, holes, intensity_keys)
    fx.dissolve(ch, f_ash, f_go, f_end, ground_z)      # turns to ash, then crumbles top-down into falling powder
    fx.veins(ch, "r", [(f, front_m)])                   # Lena's hand: blue-black veins climbing from the hand up the forearm
    r = fx.rabbit()                                     # small white rabbit (root empty)
"""
import bpy, math, random
from mathutils import Vector
import props as P

FPS = 24


# ---------------------------------------------------------------- tiny geometry-nodes helpers
def _en(sockets):
    return [s for s in sockets if s.enabled]


def _gn_tree(name):
    nt = bpy.data.node_groups.new(name, "GeometryNodeTree")
    nt.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    nt.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = nt.nodes.new("NodeGroupInput"); go = nt.nodes.new("NodeGroupOutput")
    return nt, gi, go


def _math(nt, op, a=None, b=None, c=None):
    m = nt.nodes.new("ShaderNodeMath"); m.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            nt.links.new(v, m.inputs[i])
    return m.outputs[0]


def _rand(nt, kind, lo, hi, seed, id_sock=None):
    r = nt.nodes.new("FunctionNodeRandomValue"); r.data_type = kind
    ins = _en(r.inputs)
    ins[0].default_value = lo; ins[1].default_value = hi
    for s in ins:
        if s.name == "Seed":
            s.default_value = seed
        if s.name == "ID" and id_sock is not None:
            nt.links.new(id_sock, s)
    return _en(r.outputs)[0]


def _value(nt, name, v=0.0):
    n = nt.nodes.new("ShaderNodeValue"); n.name = name; n.label = name; n.outputs[0].default_value = v
    return n


def key_value(nt, name, keys, interp="LINEAR"):
    n = nt.nodes[name]
    for f, v in keys:
        n.outputs[0].default_value = v; n.outputs[0].keyframe_insert("default_value", frame=f)
    ad = nt.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            for k in fc.keyframe_points:
                k.interpolation = interp


def _in_boxes(nt, pos, boxes):
    """Boolean socket: point inside any of the axis-aligned boxes [(x0,x1,y0,y1,z0,z1)]."""
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(pos, sep.inputs[0])
    acc = None
    for (x0, x1, y0, y1, z0, z1) in boxes:
        inside = None
        for comp, lo, hi in ((0, x0, x1), (1, y0, y1), (2, z0, z1)):
            a = _math(nt, "GREATER_THAN", sep.outputs[comp], lo)
            b = _math(nt, "LESS_THAN", sep.outputs[comp], hi)
            ab = _math(nt, "MULTIPLY", a, b)
            inside = ab if inside is None else _math(nt, "MULTIPLY", inside, ab)
        acc = inside if acc is None else _math(nt, "MAXIMUM", acc, inside)
    return acc


# ---------------------------------------------------------------- acid rain
def rain_material():
    m = bpy.data.materials.new("MAT_AcidRain"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.75, 0.9, 0.45, 1); em.inputs["Strength"].default_value = 0.35
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    gl = nt.nodes.new("ShaderNodeBsdfGlass"); gl.inputs["Color"].default_value = (0.85, 1.0, 0.6, 1); gl.inputs["Roughness"].default_value = 0.05
    a = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], a.inputs[0]); nt.links.new(gl.outputs[0], a.inputs[1])
    mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.45
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(a.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    return m


def rain(bounds, holes, intensity_keys, n=90000, height=14.0, speed=9.5, wind=(0.6, 0.25), name="FX_AcidRain"):
    """bounds = (x0, x1, y0, y1); holes = boxes with no rain (under the bus-stop roof, inside buildings)."""
    me = bpy.data.meshes.new(name); me.from_pydata([(0, 0, 0)], [], [])
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    nt, gi, go = _gn_tree(name + "_GN")
    x0, x1, y0, y1 = bounds
    pts = nt.nodes.new("GeometryNodePoints"); pts.inputs["Count"].default_value = n
    idx = nt.nodes.new("GeometryNodeInputIndex").outputs[0]
    p0 = _rand(nt, "FLOAT_VECTOR", (x0, y0, 0.0), (x1, y1, 1.0), 3, idx)
    nt.links.new(p0, pts.inputs["Position"])
    t = nt.nodes.new("GeometryNodeInputSceneTime").outputs["Seconds"]
    pos = nt.nodes.new("GeometryNodeInputPosition").outputs[0]
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(pos, sep.inputs[0])
    ph = _math(nt, "SUBTRACT", sep.outputs[2], _math(nt, "MULTIPLY", t, speed / height))
    zf = _math(nt, "MULTIPLY", _math(nt, "FRACT", ph), height)
    # slant with the wind: the higher the drop, the further upwind
    xw = _math(nt, "ADD", sep.outputs[0], _math(nt, "MULTIPLY", zf, -wind[0] / speed))
    yw = _math(nt, "ADD", sep.outputs[1], _math(nt, "MULTIPLY", zf, -wind[1] / speed))
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(xw, cmb.inputs[0]); nt.links.new(yw, cmb.inputs[1]); nt.links.new(zf, cmb.inputs[2])
    sp = nt.nodes.new("GeometryNodeSetPosition"); nt.links.new(pts.outputs[0], sp.inputs["Geometry"])
    nt.links.new(cmb.outputs[0], sp.inputs["Position"])
    # delete: below the ground, in holes, and the share of drops above the current intensity
    pos2 = nt.nodes.new("GeometryNodeInputPosition").outputs[0]
    hole = _in_boxes(nt, pos2, holes)
    sep2 = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(pos2, sep2.inputs[0])
    curb = _math(nt, "GREATER_THAN", sep2.outputs[0], 4.5)
    ground = _math(nt, "MULTIPLY_ADD", curb, 0.15, 0.0)
    below = _math(nt, "LESS_THAN", sep2.outputs[2], ground)
    inten = _value(nt, "INTENSITY", 0.0)
    rk = _rand(nt, "FLOAT", 0.0, 1.0, 17, nt.nodes.new("GeometryNodeInputIndex").outputs[0])
    off = _math(nt, "GREATER_THAN", rk, inten.outputs[0])
    kill = _math(nt, "MAXIMUM", _math(nt, "MAXIMUM", hole, below), off)
    dl = nt.nodes.new("GeometryNodeDeleteGeometry"); dl.domain = "POINT"
    nt.links.new(sp.outputs[0], dl.inputs["Geometry"]); nt.links.new(kill, dl.inputs["Selection"])
    # streak: a thin cylinder 0.36 m long, tilted like the fall direction
    cy = nt.nodes.new("GeometryNodeMeshCylinder"); cy.inputs["Vertices"].default_value = 4
    cy.inputs["Radius"].default_value = 0.0016; cy.inputs["Depth"].default_value = 0.36
    io = nt.nodes.new("GeometryNodeInstanceOnPoints")
    nt.links.new(dl.outputs[0], io.inputs["Points"]); nt.links.new(cy.outputs["Mesh"], io.inputs["Instance"])
    io.inputs["Rotation"].default_value = (math.atan2(wind[1], speed), -math.atan2(wind[0], speed), 0)
    sm = nt.nodes.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = rain_material()
    nt.links.new(io.outputs[0], sm.inputs["Geometry"]); nt.links.new(sm.outputs[0], go.inputs[0])
    mod = ob.modifiers.new("rain", "NODES"); mod.node_group = nt
    key_value(nt, "INTENSITY", intensity_keys)
    return ob


def sizzle(bounds, holes, intensity_keys, n=1400, name="FX_Sizzle"):
    """Thin acid mist puffing up where drops hit the ground: each puff lives ~1.1 s, rises, swells and fades."""
    me = bpy.data.meshes.new(name); me.from_pydata([(0, 0, 0)], [], [])
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    nt, gi, go = _gn_tree(name + "_GN")
    x0, x1, y0, y1 = bounds
    pts = nt.nodes.new("GeometryNodePoints"); pts.inputs["Count"].default_value = n
    idx = nt.nodes.new("GeometryNodeInputIndex").outputs[0]
    p0 = _rand(nt, "FLOAT_VECTOR", (x0, y0, 0.0), (x1, y1, 1.0), 5, idx)
    nt.links.new(p0, pts.inputs["Position"])
    t = nt.nodes.new("GeometryNodeInputSceneTime").outputs["Seconds"]
    pos = nt.nodes.new("GeometryNodeInputPosition").outputs[0]
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(pos, sep.inputs[0])
    age = _math(nt, "FRACT", _math(nt, "SUBTRACT", sep.outputs[2], _math(nt, "MULTIPLY", t, 0.9)))
    curb = _math(nt, "GREATER_THAN", sep.outputs[0], 4.5)
    zg = _math(nt, "MULTIPLY_ADD", curb, 0.15, 0.01)
    z = _math(nt, "MULTIPLY_ADD", age, 0.18, zg)
    cmb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs[0], cmb.inputs[0]); nt.links.new(sep.outputs[1], cmb.inputs[1])
    nt.links.new(z, cmb.inputs[2])
    sp = nt.nodes.new("GeometryNodeSetPosition"); nt.links.new(pts.outputs[0], sp.inputs["Geometry"]); nt.links.new(cmb.outputs[0], sp.inputs["Position"])
    st = nt.nodes.new("GeometryNodeStoreNamedAttribute"); st.data_type = "FLOAT"; st.domain = "POINT"; st.inputs["Name"].default_value = "age"
    nt.links.new(sp.outputs[0], st.inputs["Geometry"]); nt.links.new(age, _en(st.inputs)[-1])
    pos2 = nt.nodes.new("GeometryNodeInputPosition").outputs[0]
    hole = _in_boxes(nt, pos2, holes)
    inten = _value(nt, "INTENSITY", 0.0)
    rk = _rand(nt, "FLOAT", 0.0, 1.0, 23, nt.nodes.new("GeometryNodeInputIndex").outputs[0])
    off = _math(nt, "GREATER_THAN", rk, inten.outputs[0])
    dl = nt.nodes.new("GeometryNodeDeleteGeometry"); dl.domain = "POINT"
    nt.links.new(st.outputs[0], dl.inputs["Geometry"]); nt.links.new(_math(nt, "MAXIMUM", hole, off), dl.inputs["Selection"])
    ico = nt.nodes.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 1.0; ico.inputs["Subdivisions"].default_value = 2
    io = nt.nodes.new("GeometryNodeInstanceOnPoints")
    nt.links.new(dl.outputs[0], io.inputs["Points"]); nt.links.new(ico.outputs["Mesh"], io.inputs["Instance"])
    sc_ = _math(nt, "MULTIPLY_ADD", nt.nodes.new("GeometryNodeInputNamedAttribute").outputs[0] if False else age, 0.16, 0.04)
    sv = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sc_, sv.inputs[0]); nt.links.new(sc_, sv.inputs[1]); nt.links.new(_math(nt, "MULTIPLY", sc_, 1.1), sv.inputs[2])
    nt.links.new(sv.outputs[0], io.inputs["Scale"])
    m = bpy.data.materials.new("MAT_AcidMist"); m.use_nodes = True; mnt = m.node_tree; mnt.nodes.clear()
    o_ = mnt.nodes.new("ShaderNodeOutputMaterial")
    a = mnt.nodes.new("ShaderNodeAttribute"); a.attribute_type = "INSTANCER"; a.attribute_name = "age"
    tr = mnt.nodes.new("ShaderNodeBsdfTransparent")
    pr = mnt.nodes.new("ShaderNodeBsdfDiffuse"); pr.inputs["Color"].default_value = (0.7, 0.78, 0.55, 1)
    inv = mnt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    mnt.links.new(a.outputs["Fac"], inv.inputs[1])
    k = mnt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 0.07
    mnt.links.new(inv.outputs[0], k.inputs[0])
    lw = mnt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.6     # soft edges: fade at grazing angles
    fe = mnt.nodes.new("ShaderNodeMath"); fe.operation = "MULTIPLY"
    one = mnt.nodes.new("ShaderNodeMath"); one.operation = "SUBTRACT"; one.inputs[0].default_value = 1.0
    mnt.links.new(lw.outputs["Facing"], one.inputs[1]); mnt.links.new(one.outputs[0], fe.inputs[0]); mnt.links.new(k.outputs[0], fe.inputs[1])
    mx = mnt.nodes.new("ShaderNodeMixShader")
    mnt.links.new(fe.outputs[0], mx.inputs[0]); mnt.links.new(tr.outputs[0], mx.inputs[1]); mnt.links.new(pr.outputs[0], mx.inputs[2])
    mnt.links.new(mx.outputs[0], o_.inputs["Surface"])
    sm = nt.nodes.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = m
    nt.links.new(io.outputs[0], sm.inputs["Geometry"]); nt.links.new(sm.outputs[0], go.inputs[0])
    mod = ob.modifiers.new("sizzle", "NODES"); mod.node_group = nt
    key_value(nt, "INTENSITY", intensity_keys)
    return ob


# ---------------------------------------------------------------- turning to powder
def _wrap_material(mat, tag, ash_v, front_v):
    """mat -> copy whose surface goes grey (ash_v) and is cut away above the front height (front_v, world z)."""
    m = mat.copy(); m.name = mat.name + "_" + tag
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output) if any(
        n.type == "OUTPUT_MATERIAL" and n.is_active_output for n in nt.nodes) else next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].links else None
    ash = nt.nodes.new("ShaderNodeBsdfPrincipled"); ash.inputs["Base Color"].default_value = (0.42, 0.41, 0.39, 1)
    ash.inputs["Roughness"].default_value = 1.0
    noi = nt.nodes.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 18; noi.inputs["Detail"].default_value = 8
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nt.links.new(geo.outputs["Position"], noi.inputs["Vector"])
    # ash spreads as patches before it is total: fac = clamp(ash*1.6 - noise*0.6)
    a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = "MULTIPLY"; a1.inputs[1].default_value = 1.6
    av = nt.nodes.new("ShaderNodeValue"); av.name = "ASH"; av.outputs[0].default_value = 0.0
    nt.links.new(av.outputs[0], a1.inputs[0])
    a2 = nt.nodes.new("ShaderNodeMath"); a2.operation = "MULTIPLY_ADD"; a2.inputs[1].default_value = -0.6
    nt.links.new(noi.outputs["Fac"], a2.inputs[0]); nt.links.new(a1.outputs[0], a2.inputs[2])
    a3 = nt.nodes.new("ShaderNodeClamp"); nt.links.new(a2.outputs[0], a3.inputs[0])
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(a3.outputs[0], mx.inputs[0])
    if src:
        nt.links.new(src, mx.inputs[1])
    nt.links.new(ash.outputs[0], mx.inputs[2])
    # cut above the crumbling front (world z), ragged edge from the noise
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
    fv = nt.nodes.new("ShaderNodeValue"); fv.name = "FRONT"; fv.outputs[0].default_value = 9.0
    rag = nt.nodes.new("ShaderNodeMath"); rag.operation = "MULTIPLY_ADD"; rag.inputs[1].default_value = 0.12
    nt.links.new(noi.outputs["Fac"], rag.inputs[0]); nt.links.new(sep.outputs[2], rag.inputs[2])
    cut = nt.nodes.new("ShaderNodeMath"); cut.operation = "GREATER_THAN"
    nt.links.new(rag.outputs[0], cut.inputs[0]); nt.links.new(fv.outputs[0], cut.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(cut.outputs[0], mx2.inputs[0]); nt.links.new(mx.outputs[0], mx2.inputs[1]); nt.links.new(tr.outputs[0], mx2.inputs[2])
    nt.links.new(mx2.outputs[0], out.inputs["Surface"])
    for f, v in ash_v:
        av.outputs[0].default_value = v; av.outputs[0].keyframe_insert("default_value", frame=f)
    for f, v in front_v:
        fv.outputs[0].default_value = v; fv.outputs[0].keyframe_insert("default_value", frame=f)
    return m


def _dust_gn(name, ground, t_go, t_end, top, density=9000.0):
    """Points on the (deformed) surface; each is released when the front passes its height and falls as powder."""
    nt, gi, go = _gn_tree(name)
    dist = nt.nodes.new("GeometryNodeDistributePointsOnFaces"); dist.distribute_method = "RANDOM"
    dist.inputs["Density"].default_value = density; dist.inputs["Seed"].default_value = 7
    nt.links.new(gi.outputs[0], dist.inputs["Mesh"])
    pos = nt.nodes.new("GeometryNodeInputPosition").outputs[0]
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(pos, sep.inputs[0])
    # release time: the top first
    hn = _math(nt, "DIVIDE", _math(nt, "SUBTRACT", top, sep.outputs[2]), top - ground)
    trel = _math(nt, "MULTIPLY_ADD", _math(nt, "CLAMP" if False else "MINIMUM", hn, 1.0), t_end - t_go, t_go)
    t = nt.nodes.new("GeometryNodeInputSceneTime").outputs["Seconds"]
    a = _math(nt, "MAXIMUM", _math(nt, "SUBTRACT", t, trel), 0.0)
    rnd = _rand(nt, "FLOAT_VECTOR", (-0.25, -0.25, 0.0), (0.25, 0.25, 0.0), 11, nt.nodes.new("GeometryNodeInputIndex").outputs[0])
    rs = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(rnd, rs.inputs[0])
    dx = _math(nt, "MULTIPLY", rs.outputs[0], a); dy = _math(nt, "MULTIPLY", rs.outputs[1], a)
    dz = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", a, a), -4.9)
    z = _math(nt, "MAXIMUM", _math(nt, "ADD", sep.outputs[2], dz), ground + 0.005)
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(_math(nt, "ADD", sep.outputs[0], dx), cmb.inputs[0]); nt.links.new(_math(nt, "ADD", sep.outputs[1], dy), cmb.inputs[1])
    nt.links.new(z, cmb.inputs[2])
    sp = nt.nodes.new("GeometryNodeSetPosition"); nt.links.new(dist.outputs["Points"], sp.inputs["Geometry"]); nt.links.new(cmb.outputs[0], sp.inputs["Position"])
    # only released points exist
    notrel = _math(nt, "LESS_THAN", t, trel)
    dl = nt.nodes.new("GeometryNodeDeleteGeometry"); dl.domain = "POINT"
    nt.links.new(sp.outputs[0], dl.inputs["Geometry"]); nt.links.new(notrel, dl.inputs["Selection"])
    cube = nt.nodes.new("GeometryNodeMeshCube"); cube.inputs["Size"].default_value = (0.009, 0.009, 0.009)
    io = nt.nodes.new("GeometryNodeInstanceOnPoints")
    nt.links.new(dl.outputs[0], io.inputs["Points"]); nt.links.new(cube.outputs["Mesh"], io.inputs["Instance"])
    rot = _rand(nt, "FLOAT_VECTOR", (0, 0, 0), (6.3, 6.3, 6.3), 4, nt.nodes.new("GeometryNodeInputIndex").outputs[0])
    nt.links.new(rot, io.inputs["Rotation"])
    ash = bpy.data.materials.get("MAT_AshDust") or P.mat("MAT_AshDust", (0.45, 0.44, 0.42), rough=1.0)
    sm = nt.nodes.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = ash
    nt.links.new(io.outputs[0], sm.inputs["Geometry"])
    j = nt.nodes.new("GeometryNodeJoinGeometry")
    nt.links.new(gi.outputs[0], j.inputs[0]); nt.links.new(sm.outputs[0], j.inputs[0])
    nt.links.new(j.outputs[0], go.inputs[0])
    return nt


def dissolve(ch, f_ash, f_go, f_end, ground=0.0, top=None):
    """f_ash..f_go: the skin and clothes turn to grey ash; f_go..f_end: crumble top-down into falling powder."""
    objs = [ch.body] + [o for k, v in ch.parts.items() if isinstance(v, list) for o in v if o.type == "MESH"]
    if top is None:
        bpy.context.scene.frame_set(f_go)
        top = max((o.matrix_world @ Vector(c)).z for o in objs for c in o.bound_box) + 0.05
    ash = [(f_ash, 0.0), (f_go, 1.0)]
    front = [(f_go, top + 0.2), (f_end, ground - 0.05)]
    for o in objs:
        for slot in o.material_slots:
            if slot.material:
                slot.material = _wrap_material(slot.material, "dust", ash, front)
    for o in (ch.body,) + tuple(x for x in ch.parts.get("Clothes", [])):
        mod = o.modifiers.new("dust", "NODES")
        mod.node_group = _dust_gn(f"GN_Dust_{o.name}", ground, (f_go - 1) / FPS, (f_end - 1) / FPS, top)
    # the pile left on the road
    pile = P.sphere((0, 0, 0), 0.4, bpy.data.materials.get("MAT_AshDust") or P.mat("MAT_AshDust", (0.45, 0.44, 0.42), rough=1.0),
                    f"FX_AshPile_{ch.key}", scale=(1.0, 1.0, 0.12))
    return top, pile


# ---------------------------------------------------------------- Lena's hand: blue veins climbing
def veins(ch, side, keys, mpfb=None):
    """Attribute acid_d on the body = distance from the wrist along the forearm (m; <0 on the hand, >0 towards the
    elbow; 9 elsewhere). The body material darkens to bruise-blue with black-blue veins where acid_d < FRONT."""
    import mpfb_tools as M
    body, rig = ch.body, ch.rig
    bpy.context.scene.frame_set(1)
    bw = rig.matrix_world
    wrist = bw @ rig.data.bones[f"hand_{side}"].head_local
    elbow = bw @ rig.data.bones[f"lowerarm_{side}"].head_local
    axis = (elbow - wrist).normalized()
    hand_bones = {b.name for b in rig.data.bones[f"hand_{side}"].children_recursive} | {f"hand_{side}", f"lowerarm_{side}"}
    hand_bones |= {n for n in (b.name for b in rig.data.bones) if n.startswith(f"lowerarm") and n.endswith(f"_{side}")}
    gi = {g.index: g.name for g in body.vertex_groups if g.name in hand_bones}
    pts, _ = M.rest_positions(body)
    me = body.data
    if "acid_d" in me.attributes:
        me.attributes.remove(me.attributes["acid_d"])
    at = me.attributes.new("acid_d", "FLOAT", "POINT")
    for i, v in enumerate(me.vertices):
        w = sum(g.weight for g in v.groups if g.group in gi)
        d = (pts[i] - wrist).dot(axis)
        at.data[i].value = d if w > 0.35 else 9.0
    for slot in body.material_slots:
        m = slot.material
        if not m or not m.use_nodes:
            continue
        nt = m.node_tree
        bs = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        wrap = None
        if bs is None:                       # MPFB skin = one node group: mix a bruise shader in after it
            out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
            if out is None or not out.inputs["Surface"].links:
                continue
            wrap = out.inputs["Surface"].links[0].from_socket
            bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = 0.55
            ms = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(wrap, ms.inputs[1]); nt.links.new(bs.outputs[0], ms.inputs[2])
            nt.links.new(ms.outputs[0], out.inputs["Surface"])
        bc = bs.inputs["Base Color"]
        src = bc.links[0].from_socket if bc.links else None
        a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "acid_d"
        fv = nt.nodes.new("ShaderNodeValue"); fv.name = "ACID_FRONT"; fv.outputs[0].default_value = -1.0
        # mask: 1 below the front, soft ragged edge
        noi = nt.nodes.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 30
        tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
        e = nt.nodes.new("ShaderNodeMath"); e.operation = "MULTIPLY_ADD"; e.inputs[1].default_value = 0.04
        nt.links.new(noi.outputs["Fac"], e.inputs[0]); nt.links.new(fv.outputs[0], e.inputs[2])
        mr = nt.nodes.new("ShaderNodeMapRange")
        nt.links.new(a.outputs["Fac"], mr.inputs["Value"])
        sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = 0.03
        nt.links.new(e.outputs[0], sub.inputs[0])
        nt.links.new(sub.outputs[0], mr.inputs["From Min"]); nt.links.new(e.outputs[0], mr.inputs["From Max"])
        mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0
        # veins: voronoi edges, thin dark lines on a purple-blue bruise
        vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 38
        wob = nt.nodes.new("ShaderNodeTexNoise"); wob.inputs["Scale"].default_value = 18; wob.inputs["Detail"].default_value = 4
        nt.links.new(tc.outputs["Object"], wob.inputs["Vector"])
        dv = nt.nodes.new("ShaderNodeMix"); dv.data_type = "VECTOR"; dv.inputs[0].default_value = 0.06   # wavy, vein-like lines
        nt.links.new(tc.outputs["Object"], dv.inputs[4]); nt.links.new(wob.outputs["Color"], dv.inputs[5])
        nt.links.new(dv.outputs[1], vo.inputs["Vector"])
        vr = nt.nodes.new("ShaderNodeMapRange"); vr.inputs["From Min"].default_value = 0.0; vr.inputs["From Max"].default_value = 0.05
        vr.inputs["To Min"].default_value = 1.0; vr.inputs["To Max"].default_value = 0.0
        nt.links.new(vo.outputs["Distance"], vr.inputs["Value"])
        bruise = nt.nodes.new("ShaderNodeMix"); bruise.data_type = "RGBA"
        bruise.inputs[6].default_value = (0.055, 0.06, 0.2, 1); bruise.inputs[7].default_value = (0.01, 0.012, 0.06, 1)
        nt.links.new(vr.outputs["Result"], bruise.inputs[0])
        skin = nt.nodes.new("ShaderNodeMix"); skin.data_type = "RGBA"
        if src:
            nt.links.new(src, skin.inputs[6])
        else:
            skin.inputs[6].default_value = bc.default_value
        nt.links.new(bruise.outputs[2], skin.inputs[7])
        k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 0.85
        nt.links.new(mr.outputs["Result"], k.inputs[0])
        if wrap is not None:                 # the bruise shader takes the bruise colour; the mix uses the mask
            nt.links.new(bruise.outputs[2], bc); nt.links.new(k.outputs[0], ms.inputs[0])
        else:
            nt.links.new(k.outputs[0], skin.inputs[0]); nt.links.new(skin.outputs[2], bc)
        for f, v in keys:
            fv.outputs[0].default_value = v; fv.outputs[0].keyframe_insert("default_value", frame=f)
    return at


# ---------------------------------------------------------------- the rabbit
def rabbit(name="PROP_RABBIT"):
    """A small white rabbit (≈ 30 cm), fur, pink inner ears, dark eyes. Root empty at the belly, +Y = its nose."""
    fur = P.mat("MAT_RabbitFur", (0.93, 0.92, 0.9), rough=0.8)
    pink = P.mat("MAT_RabbitPink", (0.95, 0.65, 0.65), rough=0.6)
    eye = P.mat("MAT_RabbitEye", (0.01, 0.005, 0.005), rough=0.05)
    root = P.empty(name, (0, 0, 0))
    parts = [P.sphere((0, 0, 0.08), 0.1, fur, name + "_body", scale=(0.85, 1.25, 0.85)),
             P.sphere((0, 0.13, 0.15), 0.065, fur, name + "_head", scale=(0.9, 1.1, 0.95)),
             P.sphere((0, -0.13, 0.08), 0.03, fur, name + "_tail"),
             P.sphere((0, 0.195, 0.145), 0.012, pink, name + "_nose")]
    for sx in (-1, 1):
        ear = P.sphere((sx * 0.025, 0.1, 0.26), 0.022, fur, name + "_ear", scale=(0.8, 0.45, 3.0))
        ear.rotation_euler = (math.radians(-18), math.radians(sx * 12), 0)
        inner = P.sphere((sx * 0.025, 0.11, 0.26), 0.015, pink, name + "_earin", scale=(0.6, 0.2, 2.7))
        inner.rotation_euler = ear.rotation_euler
        parts += [ear, inner,
                  P.sphere((sx * 0.04, 0.17, 0.17), 0.011, eye, name + "_eye"),
                  P.sphere((sx * 0.05, -0.06, 0.03), 0.035, fur, name + "_haunch", scale=(0.8, 1.4, 0.7)),
                  P.sphere((sx * 0.035, 0.09, 0.02), 0.018, fur, name + "_paw", scale=(0.8, 1.5, 0.7))]
    for o in parts:
        o.parent = root
    body = parts[0]
    try:                                   # soft fur
        ps = body.modifiers.new("fur", "PARTICLE_SYSTEM").particle_system.settings
        ps.type = "HAIR"; ps.count = 2500; ps.hair_length = 0.022; ps.child_type = "INTERPOLATED"
        for k, v in (("rendered_child_count", 8), ("child_percent", 8), ("child_nbr", 8), ("root_radius", 0.0005),
                     ("tip_radius", 0.0001), ("radius_scale", 0.0005)):
            if hasattr(ps, k):
                setattr(ps, k, v)
        ps.material_slot = fur.name
    except Exception as ex:
        print("rabbit fur skipped:", ex)
    return root
