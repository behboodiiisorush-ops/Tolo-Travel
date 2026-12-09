"""Blocky toy-style characters (our own design, the Roblox-like look: block body, rounded cube head, simple face).

    import blocky
    ch = blocky.build("hero")            # -> dict(rig=armature, parts={bone: [objects]})
    blocky.pose(ch, "wave")              # simple poses: "stand", "wave", "walk"

Every part is a soft-bevelled block parented rigidly to one bone of an R15-style skeleton
(LowerTorso, UpperTorso, Head, Left/RightUpperArm, LowerArm, Hand, Left/RightUpperLeg, LowerLeg, Foot),
so it animates like a block avatar and exports to FBX. Sizes are in studs (1 stud = S metres).
No logos, no real game's avatars or names: the characters are the user's sheet (blue / glasses / red / teacher / zombie).
"""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

S = 0.28                       # metres per stud -> a 5.3-stud character is ~1.5 m

SHEET = {
    "hero": dict(fa="من (پسر پلیور آبی)", skin=(0.86, 0.56, 0.4), hair=(0.03, 0.025, 0.03), hairstyle="quiff",
                 top=(0.1, 0.27, 0.78), collar=(0.08, 0.1, 0.26), belt=(0.03, 0.03, 0.035),
                 legs=(0.07, 0.1, 0.25), shoes=(0.95, 0.95, 0.95), sole=(0.55, 0.55, 0.58)),
    "glasses": dict(fa="آرین (پسر عینکی)", skin=(0.98, 0.79, 0.64), hair=(0.03, 0.025, 0.03), hairstyle="bowl",
                    glasses=True, top=(0.12, 0.14, 0.42), collar=(0.93, 0.93, 0.95), belt=(0.05, 0.05, 0.06),
                    legs=(0.42, 0.42, 0.46), shoes=(0.95, 0.95, 0.95), sole=(0.6, 0.6, 0.62)),
    "red": dict(fa="کیان (پسر پلیور قرمز)", skin=(0.98, 0.78, 0.63), hair=(0.12, 0.06, 0.04), hairstyle="quiff",
                top=(0.72, 0.09, 0.13), collar=None, belt=(0.25, 0.08, 0.06),
                legs=(0.04, 0.04, 0.05), shoes=(0.95, 0.95, 0.95), sole=(0.6, 0.6, 0.62)),
    "teacher": dict(fa="آقای کاظمی (معلم)", skin=(0.95, 0.74, 0.6), hair=(0.55, 0.55, 0.57), hairstyle="side",
                    glasses=True, top=(0.45, 0.29, 0.17), collar=(0.92, 0.92, 0.9), belt=(0.2, 0.12, 0.07),
                    legs=(0.45, 0.4, 0.31), shoes=(0.28, 0.15, 0.08), sole=(0.12, 0.07, 0.04)),
    "zombie": dict(fa="زامبی", skin=(0.55, 0.75, 0.55), hair=(0.12, 0.09, 0.07), hairstyle="messy", zombie=True,
                   top=(0.12, 0.35, 0.85), collar=None, belt=(0.1, 0.2, 0.55),
                   legs=(0.12, 0.35, 0.85), shoes=(0.15, 0.15, 0.16), sole=(0.35, 0.35, 0.36)),
}

# bone: (head, tail) in studs; the character faces -Y, x+ is the character's LEFT
BONES = {
    "LowerTorso": ((0, 0, 2.0), (0, 0, 2.4), None),
    "UpperTorso": ((0, 0, 2.4), (0, 0, 4.0), "LowerTorso"),
    "Head": ((0, 0, 4.0), (0, 0, 5.3), "UpperTorso"),
    "LeftUpperArm": ((1.2, 0, 3.72), (1.5, 0, 3.05), "UpperTorso"),
    "LeftLowerArm": ((1.5, 0, 3.05), (1.5, 0, 2.35), "LeftUpperArm"),
    "LeftHand": ((1.5, 0, 2.35), (1.5, 0, 2.0), "LeftLowerArm"),
    "RightUpperArm": ((-1.2, 0, 3.72), (-1.5, 0, 3.05), "UpperTorso"),
    "RightLowerArm": ((-1.5, 0, 3.05), (-1.5, 0, 2.35), "RightUpperArm"),
    "RightHand": ((-1.5, 0, 2.35), (-1.5, 0, 2.0), "RightLowerArm"),
    "LeftUpperLeg": ((0.5, 0, 2.0), (0.5, 0, 1.1), "LowerTorso"),
    "LeftLowerLeg": ((0.5, 0, 1.1), (0.5, 0, 0.3), "LeftUpperLeg"),
    "LeftFoot": ((0.5, 0, 0.3), (0.5, -0.4, 0.0), "LeftLowerLeg"),
    "RightUpperLeg": ((-0.5, 0, 2.0), (-0.5, 0, 1.1), "LowerTorso"),
    "RightLowerLeg": ((-0.5, 0, 1.1), (-0.5, 0, 0.3), "RightUpperLeg"),
    "RightFoot": ((-0.5, 0, 0.3), (-0.5, -0.4, 0.0), "RightLowerLeg"),
}


def _v(*a):
    return Vector(a) * S


def mat(name, rgb, rough=0.5, coat=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = tuple(rgb) + (1,)
    b.inputs["Roughness"].default_value = rough
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
    return m


def block(name, center, size, m, bevel=0.12, rot=(0, 0, 0), col=None, segments=4):
    """A soft-edged block (studs). bevel is in studs."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    (col or bpy.context.scene.collection).objects.link(ob)
    ob.scale = Vector(size) * S
    ob.rotation_euler = Euler([math.radians(r) for r in rot])
    ob.location = _v(*center)
    bpy.context.view_layer.update()
    # apply scale so the bevel is even
    me.transform(Matrix.Diagonal(ob.scale.to_4d()))
    ob.scale = (1, 1, 1)
    if bevel:
        bv = ob.modifiers.new("soft", "BEVEL")
        bv.width = min(bevel * S, min(size) * S * 0.49)
        bv.segments = segments
        bv.harden_normals = False
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    return ob


def blob(name, center, size, m, col=None, rot=(0, 0, 0)):
    """Ellipsoid (studs): eyes, highlights, buckle."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.5)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    (col or bpy.context.scene.collection).objects.link(ob)
    ob.scale = Vector(size) * S
    ob.rotation_euler = Euler([math.radians(r) for r in rot])
    ob.location = _v(*center)
    me.materials.append(m)
    return ob


def arc(name, center, width, depth, thick, m, col=None, up=False):
    """A curved stroke on the face (smile / frown), as a bevelled curve (studs)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = thick * S
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(2)
    c = Vector(center)
    sgn = 1 if up else -1
    for bp, (x, z) in zip(sp.bezier_points, ((-width / 2, 0), (0, sgn * depth), (width / 2, 0))):
        bp.co = _v(c.x + x, c.y, c.z + z)
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new(name, cu)
    (col or bpy.context.scene.collection).objects.link(ob)
    cu.materials.append(m)
    return ob


def ring(name, center, r, thick, m, col=None):
    """A round glasses rim facing -Y (studs)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = thick * S
    cu.bevel_resolution = 3
    sp = cu.splines.new("NURBS")
    n = 24
    sp.points.add(n - 1)
    for i, p in enumerate(sp.points):
        a = 2 * math.pi * i / n
        p.co = tuple(_v(center[0] + r * math.cos(a), center[1], center[2] + r * math.sin(a))) + (1,)
    sp.use_cyclic_u = True
    sp.order_u = 3
    ob = bpy.data.objects.new(name, cu)
    (col or bpy.context.scene.collection).objects.link(ob)
    cu.materials.append(m)
    return ob


def _rig(name, col):
    arm = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, arm)
    col.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = {}
    for bn, (h, t, parent) in BONES.items():
        b = arm.edit_bones.new(bn)
        b.head, b.tail = _v(*h), _v(*t)
        if parent:
            b.parent = eb[parent]
            b.use_connect = False
        eb[bn] = b
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.display_type = "STICK"
    return rig


def _attach(ob, rig, bone):
    bpy.context.view_layer.update()
    mw = ob.matrix_world.copy()
    ob.parent = rig
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    bpy.context.view_layer.update()
    ob.matrix_world = mw


def _hair(d, M, col, add):
    """Blocky hair pieces on the head (head block: x +-0.62, y +-0.62, z 4.05..5.3)."""
    st = d["hairstyle"]
    # cap: top + back + sides above the ears
    add("Head", block("hair cap", (0, 0.06, 5.2), (1.34, 1.26, 0.32), M["hair"], 0.14, col=col))
    add("Head", block("hair back", (0, 0.6, 4.86), (1.34, 0.2, 0.9), M["hair"], 0.09, col=col))
    add("Head", block("hair nape", (0, 0.5, 4.62), (1.26, 0.26, 0.5), M["hair"], 0.1, col=col))
    if st == "quiff":     # the sheet: tall, swept up and to the side, chunky locks
        locks = [((-0.36, -0.42, 5.42), (0.42, 0.5, 0.42), (-24, -8, 18)),
                 ((0.0, -0.38, 5.5), (0.46, 0.52, 0.48), (-30, 4, -6)),
                 ((0.36, -0.3, 5.46), (0.44, 0.5, 0.42), (-22, 14, -20)),
                 ((-0.2, 0.05, 5.48), (0.5, 0.6, 0.36), (-12, -6, 10)),
                 ((0.28, 0.12, 5.44), (0.5, 0.6, 0.34), (-10, 10, -12)),
                 ((0.05, 0.42, 5.36), (0.6, 0.4, 0.3), (8, 0, 4)),
                 ((-0.42, -0.5, 5.08), (0.3, 0.26, 0.42), (-6, -18, 30))]   # one lock falls to the forehead side
    elif st == "bowl":    # neat rounded fringe
        locks = [((0, -0.56, 5.0), (1.3, 0.2, 0.36), (0, 0, 0)), ((0, -0.3, 5.36), (1.3, 0.62, 0.22), (-8, 0, 0))]
    elif st == "side":    # older man, side parting
        locks = [((-0.12, -0.3, 5.36), (1.0, 0.6, 0.22), (-12, -4, 6)), ((0.42, -0.4, 5.26), (0.5, 0.4, 0.24), (-14, 10, -10))]
    else:                 # messy
        locks = [((x, y, 5.42), (0.36, 0.42, 0.36), (r1, r2, r3)) for x, y, r1, r2, r3 in
                 ((-0.4, -0.3, -20, -14, 25), (0.0, -0.34, -26, 6, -10), (0.38, -0.2, -15, 18, -30),
                  (-0.2, 0.2, 14, -10, 20), (0.3, 0.26, 16, 12, -18))]
    for i, (c, sz, r) in enumerate(locks):
        add("Head", block(f"hair lock {i}", c, sz, M["hair"], 0.12, rot=r, col=col))


def build(key, name=None):
    d = SHEET[key]
    name = name or key
    col = bpy.data.collections.new("CHAR_blocky_" + name)
    bpy.context.scene.collection.children.link(col)
    M = dict(skin=mat(f"{name} skin", d["skin"], 0.45), top=mat(f"{name} top", d["top"], 0.75),
             legs=mat(f"{name} trousers", d["legs"], 0.7), shoes=mat(f"{name} shoes", d["shoes"], 0.5),
             sole=mat(f"{name} sole", d["sole"], 0.6), hair=mat(f"{name} hair", d["hair"], 0.55, 0.0),
             belt=mat(f"{name} belt", d["belt"], 0.4), ink=mat("blocky ink", (0.02, 0.015, 0.015), 0.35),
             white=mat("blocky eye white", (0.97, 0.97, 0.97), 0.2, 0.5),
             iris=mat(f"{name} iris", (0.18, 0.08, 0.03) if not d.get("zombie") else (0.85, 0.82, 0.6), 0.15, 0.6),
             metal=mat("blocky buckle", (0.75, 0.75, 0.78), 0.25), cheek=mat(f"{name} cheek", (0.98, 0.55, 0.5), 0.6))
    if d.get("collar"):
        M["collar"] = mat(f"{name} collar", d["collar"], 0.7)
    rig = _rig(f"{name}_rig", col)
    parts = {}

    def add(bone, ob):
        parts.setdefault(bone, []).append(ob)
        return ob

    # torso: sweater (upper), belt + trousers top (lower)
    add("UpperTorso", block("torso", (0, 0, 3.2), (2.0, 1.0, 1.62), M["top"], 0.16, col=col))
    add("UpperTorso", block("hem", (0, 0, 2.47), (2.04, 1.04, 0.16), M["top"], 0.06, col=col))      # ribbed hem
    add("LowerTorso", block("hips", (0, 0, 2.2), (2.0, 1.0, 0.42), M["legs"], 0.1, col=col))
    add("LowerTorso", block("belt", (0, 0, 2.36), (2.05, 1.05, 0.14), M["belt"], 0.04, col=col))
    add("LowerTorso", block("buckle", (0, -0.535, 2.36), (0.3, 0.05, 0.18), M["metal"], 0.03, col=col))
    add("UpperTorso", block("neck", (0, 0, 4.05), (0.55, 0.5, 0.2), M["skin"], 0.08, col=col))
    if d.get("collar"):   # shirt collar points over the sweater neckline
        for s in (-1, 1):
            add("UpperTorso", block(f"collar {s}", (s * 0.27, -0.4, 3.96), (0.52, 0.36, 0.11), M["collar"], 0.04,
                                    rot=(18, 0, s * -28), col=col))
        add("UpperTorso", block("collar band", (0, 0.05, 4.02), (0.86, 0.8, 0.12), M["collar"], 0.05, col=col))
    # arms: sweater sleeves + cuffs, hands
    for side, s in (("Left", 1), ("Right", -1)):
        x = 1.5 * s
        add(f"{side}UpperArm", block(f"{side} upper arm", (x, 0, 3.45), (0.96, 0.96, 0.86), M["top"], 0.16, col=col))
        add(f"{side}LowerArm", block(f"{side} lower arm", (x, 0, 2.79), (0.9, 0.9, 0.8), M["top"], 0.14, col=col))
        add(f"{side}LowerArm", block(f"{side} cuff", (x, 0, 2.43), (0.98, 0.98, 0.14), M["top"], 0.05, col=col))
        add(f"{side}Hand", block(f"{side} hand", (x, 0, 2.15), (0.78, 0.78, 0.46), M["skin"], 0.2, col=col))
        # legs: trousers with a turned-up cuff, shoes with a sole
        lx = 0.5 * s
        add(f"{side}UpperLeg", block(f"{side} upper leg", (lx, 0, 1.55), (0.98, 0.98, 0.9), M["legs"], 0.1, col=col))
        add(f"{side}LowerLeg", block(f"{side} lower leg", (lx, 0, 0.8), (0.94, 0.94, 0.9), M["legs"], 0.1, col=col))
        add(f"{side}LowerLeg", block(f"{side} trouser cuff", (lx, 0, 0.42), (1.02, 1.02, 0.16), M["legs"], 0.05, col=col))
        add(f"{side}Foot", block(f"{side} shoe", (lx, -0.08, 0.2), (0.98, 1.18, 0.34), M["shoes"], 0.14, col=col))
        add(f"{side}Foot", block(f"{side} sole", (lx, -0.08, 0.04), (1.0, 1.2, 0.08), M["sole"], 0.03, col=col))
    # head: rounded block + face
    add("Head", block("head", (0, 0, 4.68), (1.24, 1.2, 1.2), M["skin"], 0.34, col=col, segments=6))
    fy = -0.6                                     # front surface of the head
    for s in (-1, 1):
        ex = 0.25 * s
        add("Head", blob(f"eye white {s}", (ex, fy + 0.01, 4.68), (0.3, 0.06, 0.34), M["white"], col=col))
        add("Head", blob(f"iris {s}", (ex - 0.015 * s, fy - 0.015, 4.66), (0.2, 0.05, 0.24), M["iris"], col=col))
        if not d.get("zombie"):
            add("Head", blob(f"pupil {s}", (ex - 0.015 * s, fy - 0.035, 4.66), (0.1, 0.03, 0.12), M["ink"], col=col))
            add("Head", blob(f"glint {s}", (ex + 0.03 - 0.015 * s, fy - 0.05, 4.71), (0.06, 0.02, 0.06), M["white"], col=col))
        else:
            add("Head", blob(f"pupil {s}", (ex - 0.015 * s, fy - 0.035, 4.66), (0.05, 0.03, 0.05), M["ink"], col=col))
        brow_rot = (0, 8 * s, 0) if d.get("zombie") else (0, -6 * s, 0)
        add("Head", block(f"brow {s}", (0.25 * s, fy - 0.005, 4.93), (0.3, 0.06, 0.075), M["hair"] if not d.get("zombie")
                          else M["ink"], 0.03, rot=brow_rot, col=col))
        add("Head", blob(f"cheek {s}", (0.38 * s, fy + 0.025, 4.48), (0.18, 0.03, 0.1), M["cheek"], col=col))
    if d.get("zombie"):
        add("Head", arc("mouth", (0, fy - 0.01, 4.4), 0.42, 0.06, 0.025, M["ink"], col=col, up=True))
        for i in range(4):                                                   # stitches on the cheek
            add("Head", block(f"stitch {i}", (0.42 - 0.07 * i, fy - 0.005, 4.85 - 0.05 * i), (0.012, 0.03, 0.12),
                              M["ink"], 0, rot=(0, 30, 0), col=col))
    else:
        add("Head", arc("smile", (0, fy - 0.01, 4.42), 0.34, 0.07, 0.022, M["ink"], col=col))
    if d.get("glasses"):
        gm = M["ink"]
        for s in (-1, 1):
            add("Head", ring(f"glasses rim {s}", (0.25 * s, fy - 0.07, 4.68), 0.21, 0.03, gm, col=col))
            add("Head", block(f"glasses arm {s}", (0.6 * s, -0.25, 4.74), (0.04, 0.7, 0.04), gm, 0.01, col=col))
        add("Head", block("glasses bridge", (0, fy - 0.07, 4.74), (0.12, 0.03, 0.03), gm, 0.01, col=col))
    _hair(d, M, col, add)
    if d.get("zombie"):                                                     # torn sleeve / knee patches
        torn = mat("blocky torn", (0.06, 0.15, 0.4), 0.8)
        add("LeftLowerArm", block("tear arm", (1.5, -0.47, 2.8), (0.4, 0.04, 0.3), torn, 0.02, rot=(0, 25, 0), col=col))
        add("RightLowerLeg", block("tear knee", (-0.5, -0.49, 0.95), (0.45, 0.04, 0.25), M["skin"], 0.02, rot=(0, -20, 0), col=col))
    for bone, obs in parts.items():
        for ob in obs:
            _attach(ob, rig, bone)
    return dict(key=key, name=name, rig=rig, parts=parts, collection=col, sheet=d)


def _rot(rig, bone, x=0, y=0, z=0):
    pb = rig.pose.bones[bone]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = (math.radians(x), math.radians(y), math.radians(z))


def pose(ch, kind="stand"):
    rig = ch["rig"]
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0, 0, 0)
    if kind == "stand":
        _rot(rig, "LeftUpperArm", 0, -6, 0)
        _rot(rig, "RightUpperArm", 0, 6, 0)
        _rot(rig, "Head", 0, 0, 0)
    elif kind == "wave":
        # bone Y points down the arm; rotate about the bone's Z/X in its rest frame
        _rot(rig, "RightUpperArm", 0, 0, 125)
        _rot(rig, "RightLowerArm", 0, 0, 20)
        _rot(rig, "LeftUpperArm", 0, 0, -8)
        _rot(rig, "Head", 0, 0, 8)
        _rot(rig, "UpperTorso", 0, 0, -4)
    elif kind == "walk":
        _rot(rig, "LeftUpperArm", 30, 0, 0)
        _rot(rig, "RightUpperArm", -30, 0, 0)
        _rot(rig, "LeftUpperLeg", -28, 0, 0)
        _rot(rig, "RightUpperLeg", 28, 0, 0)
        _rot(rig, "RightLowerLeg", -18, 0, 0)
    bpy.context.view_layer.update()
