# Ash-style characters: smooth metaball body, big round head with a face, clothes and hair from a spec.
# One Character per Mixamo armature; call ch.place(off) after setting the scene frame.
import bpy, math
from mathutils import Vector, Matrix

R = 0.07
GROUND = {}
_mats = {}
def mat(name, col, rough=0.6, coat=0.0, metal=0.0):
    key = (name, tuple(col), rough, coat, metal)
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Metallic"].default_value = metal
    _mats[key] = m; return m
def skin(col): return mat("skin", col, 0.35, 0.3)
def _ice():
    m = bpy.data.materials.new("ice"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.45, 0.75, 1.0, 1); b.inputs["Roughness"].default_value = 0.12
    b.inputs["Transmission Weight"].default_value = 0.55; b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Emission Color"].default_value = (0.35, 0.7, 1.0, 1); b.inputs["Emission Strength"].default_value = 0.25
    return m
ICE = None
def ice():
    global ICE
    if ICE is None: ICE = _ice()
    return ICE

def _sphere(r, m, name, seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o

class Character:
    def __init__(self, arm, spec, name):
        self.arm, self.spec, self.name = arm, spec, name
        self.parts, self.fams, self.face, self.chest = [], {}, [], []
        self.bones = {pb.name.split(":")[-1]: pb for pb in arm.pose.bones}
        sk = skin(spec["skin"]); self.skin = sk
        self.fam("body", sk)
        S = self.seg
        for sd in ("Left", "Right"):
            S("body", sd + "Arm", sd + "ForeArm", 1.15); S("body", sd + "ForeArm", sd + "Hand", 0.95)
            if spec.get("detail"):                     # a palm and real fingers (thumb + 3, the Mixamo rig)
                self.fam("hands", sk); hb = self.fams["hands"]; hb.resolution = 0.008; hb.render_resolution = 0.004
                S("hands", sd + "Hand", sd + "HandMiddle1", 0.62); S("hands", sd + "Hand", sd + "HandIndex1", 0.55)
                S("hands", sd + "Hand", sd + "HandRing1", 0.55)
                for f in ("Thumb", "Index", "Middle", "Ring"):
                    for k in (1, 2, 3):
                        S("hands", sd + "Hand" + f + str(k), sd + "Hand" + f + str(k + 1), 0.2 if f != "Thumb" else 0.23)
            else:
                self.ball("body", sd + "Hand", 1.35)
            S("body", sd + "UpLeg", sd + "Leg", 1.3); S("body", sd + "Leg", sd + "Foot", 1.0)
            S("body", sd + "Shoulder", sd + "Arm", 1.35); S("body", "Hips", sd + "UpLeg", 1.42)
        for a, b, r in [("Hips", "Spine1", 1.6), ("Spine1", "Spine2", 1.9), ("Spine2", "Neck", 1.55), ("Neck", "Head", 1.6)]:
            S("body", a, b, r)
        self.clothes(spec)
        self.head(spec)

    # ---------------------------------------------------------------- building blocks
    def fam(self, part, m):
        if part not in self.fams:
            mb = bpy.data.metaballs.new(self.name + part); mb.resolution = 0.014; mb.render_resolution = 0.009
            mb.threshold = 0.5; mb.materials.append(m)
            ob = bpy.data.objects.new(self.name + part, mb); bpy.context.scene.collection.objects.link(ob)
            self.fams[part] = mb
        return self.fams[part]
    def seg(self, part, a, b, r, t0=0.0, t1=1.0, m=None):
        if m is not None: self.fam(part, m)
        e = self.fams[part].elements.new(); e.type = "CAPSULE"; e.stiffness = 2.0
        self.parts.append((e, a, b, R * r, t0, t1))
    def ball(self, part, a, r, m=None):
        if m is not None: self.fam(part, m)
        e = self.fams[part].elements.new(); e.type = "BALL"; e.stiffness = 2.0
        self.parts.append((e, a, None, R * r, 0, 0))
    def wp(self, n): return (self.M if getattr(self, "M", None) is not None else self.arm.matrix_world) @ self.bones[n].head
    def use(self, arm):
        """switch to another clip's armature"""
        self.arm = arm; self.bones = {pb.name.split(":")[-1]: pb for pb in arm.pose.bones}
    def pose(self, arm, clip_t, pos, yaw=0.0, loop=True, mouth=0.25, blink=1.0):
        """pose from <arm> at clip time clip_t (s), hips placed over pos (x, y), feet on the ground, facing yaw
        (yaw 0 = the clip's own facing, -Y)."""
        self.use(arm)
        a0, a1 = arm.animation_data.action.frame_range
        cf = a0 + (clip_t * 30.0) % (a1 - a0) if loop else min(a1, a0 + max(0.0, clip_t) * 30.0)
        sc = bpy.context.scene; sc.frame_set(int(cf), subframe=cf - int(cf))
        S = arm.matrix_world.to_3x3()
        if not hasattr(arm, "_low"):
            pass
        low = GROUND.setdefault(arm.name, None)
        if low is None:
            sc.frame_set(int(a0)); bl = {pb.name.split(":")[-1]: pb for pb in arm.pose.bones}
            low = min((arm.matrix_world @ bl[n].head).z for n in ("LeftToeBase", "RightToeBase")) - R * 1.3
            GROUND[arm.name] = low; sc.frame_set(int(cf), subframe=cf - int(cf))
        hip = arm.matrix_world @ self.bones["Hips"].head
        s_, z0 = getattr(self, "scale", 1.0), getattr(self, "z0", 0.0)       # a child is a smaller copy; z0 lifts off the ground
        self.M = (Matrix.Translation((pos[0], pos[1], z0 - low * s_)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(s_, 4) @
                  Matrix.Translation((-hip.x, -hip.y, 0)) @ arm.matrix_world)
        self.place(Vector((0, 0, 0)), mouth, blink)

    # ---------------------------------------------------------------- clothes
    def clothes(self, sp):
        S = self.seg
        top, tc = sp["top"], sp["top_col"]
        cloth = mat("cloth", tc, 0.85)
        if top in ("tee", "jacket", "hoodie", "sweater", "shirt", "leather", "dress"):
            shiny = mat("leather", tc, 0.3, 0.5) if top == "leather" else cloth
            torso = [("Hips", "Spine1", 1.85), ("Spine1", "Spine2", 2.12), ("Spine2", "Neck", 1.85)]
            for a, b, r in torso:
                S("top", a, b, r * (1.06 if top in ("jacket", "hoodie", "leather") else 1.0), 0.0, 0.8 if b == "Neck" else 1.0, m=shiny)
            long = top in ("jacket", "hoodie", "sweater", "shirt", "leather")
            for sd in ("Left", "Right"):
                S("top", sd + "Shoulder", sd + "Arm", 1.62)
                S("top", sd + "Arm", sd + "ForeArm", 1.42, 0.0, 1.0 if long else 0.55)
                if long: S("top", sd + "ForeArm", sd + "Hand", 1.22, 0.0, 0.85)
            if top == "hoodie":                       # hood bunched behind the neck
                self.chest.append(("hood", _sphere(0.11, cloth, "hood"), (0, 0.17, -0.12), (1.5, 0.8, 0.9)))
            if top == "jacket":                       # suit: white shirt collar + tie
                self.chest.append(("collar", _sphere(0.07, mat("shirt", (0.95, 0.95, 0.95, 1), 0.6), "collar"), (0, 0.19, 0.105), (1.0, 0.7, 0.35)))
                self.chest.append(("tie", _sphere(0.04, mat("tie", sp.get("tie", (0.6, 0.02, 0.03, 1)), 0.4, 0.2), "tie"), (0, 0.04, 0.152), (0.55, 3.2, 0.25)))
            if top == "shirt" and sp.get("vest"):     # vest over a shirt
                vm = mat("vest", sp["vest"], 0.8)
                for a, b, r in torso[:2]: S("vest", a, b, r * 1.07, m=vm)
            if top == "dress":                        # skirt: a cone from the waist
                bpy.ops.mesh.primitive_cone_add(radius1=0.28, radius2=0.15, depth=0.48, vertices=48)
                sk = bpy.context.object; bpy.ops.object.shade_smooth(); sk.data.materials.append(cloth)
                sk.rotation_euler = (math.radians(-90), 0, 0); bpy.ops.object.transform_apply(rotation=True)
                self.chest.append(("skirt", sk, (0, -0.52, 0.0), (1.0, 1.0, 1.0)))
        bot = sp.get("bottom")
        if bot:
            pm = mat("pants", sp["bottom_col"], 0.85)
            S("pants", "Hips", "Spine1", 1.95, 0.0, 0.45, m=pm)
            for sd in ("Left", "Right"):
                S("pants", "Hips", sd + "UpLeg", 1.68); S("pants", sd + "UpLeg", sd + "Leg", 1.52)
                S("pants", sd + "Leg", sd + "Foot", 1.25, 0.0, 0.62 if bot == "shorts" else 1.02) if bot != "shorts" else S("pants", sd + "UpLeg", sd + "Leg", 1.58, 0.0, 0.6)
        shoe = mat("shoe", sp.get("shoe_col", (0.93, 0.93, 0.93, 1)), 0.4, 0.3)
        for sd in ("Left", "Right"):
            S("shoe", sd + "Foot", sd + "ToeBase", 1.2, 0.45, 1.45, m=shoe)

    # ---------------------------------------------------------------- head, face, hair
    def head(self, sp):
        self.HEAD = H = _sphere(0.16, self.skin, "head", 64)
        W, K = mat("eye", (0.95, 0.95, 0.95, 1), 0.15, 0.6), mat("pupil", (0.01, 0.01, 0.012, 1), 0.1, 0.8)
        hair_col = sp.get("hair_col", (0.03, 0.02, 0.015, 1))
        hm = mat("hair", hair_col, 0.55, 0.15)
        def on(o, loc, sc=(1, 1, 1), rot=None):
            o.parent = H; o.location = loc; o.scale = sc
            if rot: o.rotation_euler = rot
            self.face.append(o); return o
        for sx in (-1, 1):
            on(_sphere(0.045, W, "eye"), (sx * 0.058, 0.035, 0.135), (1, 1.25, 0.55))
            on(_sphere(0.022, K, "pupil"), (sx * 0.056, 0.03, 0.16), (1, 1.2, 0.5))
            on(_sphere(0.006, W, "glint"), (sx * 0.05, 0.042, 0.171))
            on(_sphere(0.035, hm if sp.get("hair") != "bald" else K, "brow"), (sx * 0.06, 0.115, 0.13), (1.4, 0.24, 0.4), (0, 0, 0))
        if sp.get("detail"):
            on(_sphere(0.028, self.skin, "nose"), (0, -0.012, 0.158), (0.75, 1.0, 0.8))
            for sx in (-1, 1):
                on(_sphere(0.034, self.skin, "ear"), (sx * 0.158, 0.005, 0.0), (0.38, 1.15, 0.75))
                lid = on(_sphere(0.047, self.skin, "lid"), (sx * 0.058, 0.035, 0.137), (1.06, 1.3, 0.6))
                self.lids = getattr(self, "lids", []) + [(lid, sx)]
                on(_sphere(0.024, mat("blush", tuple(min(1, c * 1.25) for c in sp["skin"][:3]) + (1,), 0.5), "cheek"),
                   (sx * 0.085, -0.035, 0.118), (1.2, 0.8, 0.4))
                tear = on(_sphere(0.008, mat("tear", (0.6, 0.85, 1.0, 1), 0.02, 0.8), "tear"), (sx * 0.06, -0.01, 0.15), (0.8, 1.3, 0.8))
                self.tears = getattr(self, "tears", []) + [(tear, sx)]
            on(_sphere(0.03, mat("teeth", (0.97, 0.96, 0.92, 1), 0.3, 0.3), "teeth"), (0, -0.05, 0.141), (1.3, 0.25, 0.35))
        self.mouth = on(_sphere(0.045, mat("mouth", (0.12, 0.01, 0.01, 1), 0.5), "mouth"), (0, -0.062, 0.135), (1.15, 0.3, 0.45))
        bpy.ops.mesh.primitive_torus_add(major_radius=0.05, minor_radius=0.012, major_segments=40, minor_segments=10)
        self.lips = L = bpy.context.object; bpy.ops.object.shade_smooth()
        L.data.materials.append(mat("lip", sp.get("lip", (0.55, 0.05, 0.02, 1)), 0.3, 0.4))
        on(L, (0, -0.06, 0.142), (1.1, 0.4, 1), (math.radians(90), 0, 0))
        hair = sp.get("hair", "short")
        cap = lambda sc=(1.06, 0.72, 1.04), loc=(0, 0.07, -0.045): on(_sphere(0.162, hm, "hair"), loc, sc)
        if hair == "short":
            cap(); on(_sphere(0.06, hm, "hair"), (0.05, 0.13, 0.08), (1.6, 0.5, 0.9))           # side part sweep
        elif hair == "spiky":
            cap()
            for i in range(9):
                a = -1.0 + i * 0.25
                bpy.ops.mesh.primitive_cone_add(radius1=0.04, radius2=0.0, depth=0.12, vertices=16)
                c = bpy.context.object; bpy.ops.object.shade_smooth(); c.data.materials.append(hm)
                on(c, (0.13 * math.sin(a), 0.15 + 0.02 * math.cos(a * 3), -0.03 + 0.06 * math.cos(a)), (1, 1, 1), (math.radians(-70) + 0.4 * math.cos(a), 0, -a * 0.6))
        elif hair == "ponytail":
            cap((1.07, 0.78, 1.05), (0, 0.065, -0.045))
            on(_sphere(0.05, hm, "hair"), (0, 0.08, -0.19), (0.9, 0.9, 0.9))
            on(_sphere(0.05, hm, "hair"), (0, -0.04, -0.22), (0.75, 2.4, 0.75))
            on(_sphere(0.04, hm, "fringe"), (0, 0.12, 0.11), (2.6, 0.55, 0.9))
        elif hair == "afro":
            for i, (x, y, z, r) in enumerate([(0, 0.1, -0.03, 0.15), (0.11, 0.06, -0.04, 0.11), (-0.11, 0.06, -0.04, 0.11),
                                              (0, 0.08, -0.13, 0.13), (0.07, 0.15, 0.05, 0.09), (-0.07, 0.15, 0.05, 0.09)]):
                on(_sphere(r, hm, "hair"), (x, y, z))
        elif hair == "quiff":
            cap((1.05, 0.7, 1.04), (0, 0.07, -0.045))
            on(_sphere(0.07, hm, "hair"), (0, 0.17, 0.07), (1.2, 0.8, 1.4), (math.radians(-25), 0, 0))
        elif hair == "long":
            cap((1.08, 0.8, 1.06), (0, 0.06, -0.05))
            for sx in (-1, 1): on(_sphere(0.06, hm, "hair"), (sx * 0.14, -0.07, -0.07), (0.7, 2.4, 1.1))
            on(_sphere(0.09, hm, "hair"), (0, -0.07, -0.1), (1.7, 2.3, 0.8))
        if sp.get("beard"):
            on(_sphere(0.1, hm, "beard"), (0, -0.1, 0.07), (1.25, 0.75, 0.8))
        if sp.get("glasses"):
            gm = mat("frame", (0.02, 0.02, 0.02, 1), 0.3, 0.5)
            for sx in (-1, 1):
                bpy.ops.mesh.primitive_torus_add(major_radius=0.04, minor_radius=0.006, major_segments=32, minor_segments=8)
                g = bpy.context.object; g.data.materials.append(gm); on(g, (sx * 0.058, 0.035, 0.172), (1, 1.1, 1), (math.radians(90), 0, 0))
            on(_sphere(0.01, gm, "bridge"), (0, 0.04, 0.178), (2.2, 0.5, 0.5))
        if sp.get("cap"):
            cm = mat("capm", sp["cap"], 0.7)
            cap((1.08, 0.7, 1.06), (0, 0.07, -0.03)).data.materials[0] = cm
            on(_sphere(0.1, cm, "brim"), (0, 0.105, 0.14), (1.0, 0.12, 0.9))

    def all_objects(self):
        obs = [bpy.data.objects[self.name + k] for k in self.fams] + [self.HEAD] + [o for _, o, _, _ in self.chest]
        return obs + [o for o in self.face if o.name.startswith(("hair", "fringe", "beard", "brim", "hood", "nose", "ear", "lid", "cheek"))]
    def freeze(self, on=True):
        if not hasattr(self, "_orig"):
            self._orig = {o.name: [s_.material for s_ in o.material_slots] for o in self.all_objects()}
        for o in self.all_objects():
            for i, s_ in enumerate(o.material_slots):
                s_.material = ice() if on else self._orig[o.name][i]

    # ---------------------------------------------------------------- pose
    def frame_of(self, up_from, up_to, off):
        up = (self.wp(up_to) - self.wp(up_from)).normalized()
        side = (self.wp("RightArm") - self.wp("LeftArm")).normalized()
        fwd = up.cross(side).normalized(); xa = up.cross(fwd).normalized()
        return Matrix((xa, up, fwd)).transposed()
    def place(self, off, mouth=0.25, blink=1.0):
        s_ = getattr(self, "scale", 1.0)
        for e, a, b, r, t0, t1 in self.parts:
            e.radius = r * s_
            if b is None:
                p = self.wp(a) + off; d = (self.wp(a) - self.wp(a.replace("Hand", "ForeArm"))).normalized()
                e.co = p + d * 0.05; continue
            p0, p1 = self.wp(a) + off, self.wp(b) + off
            if b == "Head": p1 = p1 + (self.wp("HeadTop_End") - self.wp("Head")) * 0.3
            q0, q1 = p0.lerp(p1, t0), p0.lerp(p1, t1); d = q1 - q0
            e.co = (q0 + q1) / 2; e.size_x = max(d.length / 2, 1e-3); e.rotation = d.to_track_quat("X", "Z")
        hd, top = self.wp("Head") + off, self.wp("HeadTop_End") + off
        self.HEAD.matrix_world = (Matrix.Translation(hd + (top - hd) * 0.5) @ self.frame_of("Head", "HeadTop_End", off).to_4x4()
                                  @ Matrix.Scale(s_, 4))
        cm = self.frame_of("Hips", "Neck", off)
        base = self.wp("Spine2") + off
        for _, o, loc, sc in self.chest:
            o.matrix_world = Matrix.Translation(base + cm @ (Vector(loc) * s_)) @ cm.to_4x4() @ Matrix.Diagonal((*(v * s_ for v in sc), 1))
        self.mouth.scale = (1.15, 0.2 + 0.55 * mouth, 0.45); self.lips.scale = (1.1, 0.3 + 0.7 * mouth, 1)
        if getattr(self, "lids", None):                 # detailed face: eyelids close, brows and tears show feelings
            ex = getattr(self, "expr", {})
            wor, cry, tt = ex.get("worry", 0.0), ex.get("cry", 0.0), ex.get("t", 0.0)
            shut = max(1 - blink, ex.get("squint", 0.0))
            for lid, sx in self.lids:
                lid.hide_render = shut < 0.05
                lid.scale.y = 1.3 * (0.3 + 0.7 * shut)
                lid.location.y = 0.035 + 0.04 * (1 - shut); lid.location.z = 0.137 - 0.03 * (1 - shut)
            for o in self.face:
                if o.name.startswith("brow"):
                    sx = 1 if o.location.x > 0 else -1
                    o.rotation_euler = (0, 0, -sx * 0.3 * wor); o.location.y = 0.105 + 0.008 * wor; o.location.z = 0.112
            for tear, sx in getattr(self, "tears", []):
                ph = (tt * 0.6 + (0.5 if sx > 0 else 0.0)) % 1.0
                tear.hide_render = cry < 0.5
                tear.location = (sx * 0.06, -0.01 - 0.09 * ph, 0.15 - 0.03 * ph)
            return
        for o in self.face:
            if o.name.startswith("eye"): o.scale.y = 1.25 * blink
            elif o.name.startswith("pupil"): o.scale.y = 1.2 * blink

CAST = {
    "ash":   dict(skin=(0.9, 0.16, 0.01, 1), top="tee", top_col=(0.05, 0.22, 0.6, 1), bottom="jeans", bottom_col=(0.05, 0.07, 0.12, 1), hair="bald"),
    "ali": dict(skin=(0.1, 0.35, 0.85, 1), top="jacket", top_col=(0.12, 0.12, 0.14, 1), bottom="pants", bottom_col=(0.12, 0.12, 0.14, 1),
                  shoe_col=(0.05, 0.03, 0.02, 1), hair="short", tie=(0.6, 0.02, 0.03, 1)),
    "sakineh":  dict(skin=(0.6, 0.2, 0.75, 1), top="dress", top_col=(0.95, 0.75, 0.1, 1), bottom=None, hair="ponytail",
                  hair_col=(0.25, 0.08, 0.02, 1), shoe_col=(0.85, 0.15, 0.3, 1), lip=(0.8, 0.05, 0.25, 1)),
    "mohsen":  dict(skin=(0.2, 0.7, 0.25, 1), top="hoodie", top_col=(0.95, 0.55, 0.05, 1), bottom="pants", bottom_col=(0.2, 0.2, 0.22, 1),
                  hair="spiky", hair_col=(0.05, 0.05, 0.05, 1)),
    "reza":  dict(skin=(0.95, 0.8, 0.1, 1), top="shirt", top_col=(0.92, 0.92, 0.9, 1), vest=(0.35, 0.2, 0.08, 1), bottom="pants",
                  bottom_col=(0.25, 0.22, 0.18, 1), shoe_col=(0.15, 0.08, 0.03, 1), hair="afro", hair_col=(0.06, 0.04, 0.03, 1)),
    "kazem": dict(skin=(0.8, 0.08, 0.12, 1), top="leather", top_col=(0.3, 0.15, 0.06, 1), bottom="jeans", bottom_col=(0.08, 0.08, 0.1, 1),
                  hair="quiff", hair_col=(0.03, 0.02, 0.02, 1), shoe_col=(0.05, 0.05, 0.05, 1)),
    "soghra": dict(skin=(0.95, 0.45, 0.65, 1), top="leather", top_col=(0.04, 0.04, 0.045, 1), bottom="jeans", bottom_col=(0.2, 0.3, 0.55, 1),
                   hair="long", hair_col=(0.55, 0.12, 0.05, 1), lip=(0.6, 0.02, 0.1, 1)),
    "ghasem": dict(skin=(0.1, 0.65, 0.65, 1), top="sweater", top_col=(0.55, 0.08, 0.1, 1), bottom="pants", bottom_col=(0.35, 0.33, 0.3, 1),
                   hair="bald", beard=True, hair_col=(0.85, 0.85, 0.85, 1), glasses=True, shoe_col=(0.2, 0.12, 0.05, 1)),
}

NAMES_FA = {"ash": "Ash", "ali": "علی", "mohsen": "محسن", "reza": "رضا", "ghasem": "قاسم", "kazem": "کاظم", "sakineh": "سکینه", "soghra": "صغرا"}

# ---------------------------------------------------------------- creeping frost (the ice climbs from the feet up)
def _frost_copy(orig, val_nodes):
    m = orig.copy(); nt = m.node_tree; N, Lk = nt.nodes, nt.links
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    src = out.inputs[0].links[0].from_socket if out.inputs[0].links else None
    ib = N.new("ShaderNodeBsdfPrincipled")
    ib.inputs["Base Color"].default_value = (0.45, 0.75, 1.0, 1); ib.inputs["Roughness"].default_value = 0.12
    ib.inputs["Transmission Weight"].default_value = 0.55; ib.inputs["Coat Weight"].default_value = 1.0
    ib.inputs["Emission Color"].default_value = (0.35, 0.7, 1.0, 1); ib.inputs["Emission Strength"].default_value = 0.25
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(geo.outputs["Position"], sep.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 14.0; Lk.new(geo.outputs["Position"], nz.inputs["Vector"])
    j = N.new("ShaderNodeMath"); j.operation = "MULTIPLY_ADD"; Lk.new(nz.outputs["Fac"], j.inputs[0])
    j.inputs[1].default_value = 0.12; j.inputs[2].default_value = -0.06
    z = N.new("ShaderNodeMath"); z.operation = "ADD"; Lk.new(sep.outputs["Z"], z.inputs[0]); Lk.new(j.outputs[0], z.inputs[1])
    lv = N.new("ShaderNodeValue"); lv.outputs[0].default_value = -10.0; val_nodes.append(lv)
    f = N.new("ShaderNodeMath"); f.operation = "LESS_THAN"; Lk.new(z.outputs[0], f.inputs[0]); Lk.new(lv.outputs[0], f.inputs[1])
    cx, cy, cz, rr = (N.new("ShaderNodeValue") for _ in range(4))
    for v_, d_ in ((cx, 0.0), (cy, 0.0), (cz, -50.0), (rr, -1.0)): v_.outputs[0].default_value = d_
    val_nodes.append((cx, cy, cz, rr))
    cc = N.new("ShaderNodeCombineXYZ")
    for i_, v_ in enumerate((cx, cy, cz)): Lk.new(v_.outputs[0], cc.inputs[i_])
    dv = N.new("ShaderNodeVectorMath"); dv.operation = "DISTANCE"; Lk.new(geo.outputs["Position"], dv.inputs[0]); Lk.new(cc.outputs[0], dv.inputs[1])
    dj = N.new("ShaderNodeMath"); dj.operation = "MULTIPLY_ADD"; Lk.new(nz.outputs["Fac"], dj.inputs[0])
    dj.inputs[1].default_value = 0.18; Lk.new(dv.outputs["Value"], dj.inputs[2])
    far = N.new("ShaderNodeMath"); far.operation = "GREATER_THAN"; Lk.new(dj.outputs[0], far.inputs[0]); Lk.new(rr.outputs[0], far.inputs[1])
    both = N.new("ShaderNodeMath"); both.operation = "MULTIPLY"; Lk.new(f.outputs[0], both.inputs[0]); Lk.new(far.outputs[0], both.inputs[1])
    mx = N.new("ShaderNodeMixShader"); Lk.new(both.outputs[0], mx.inputs[0])
    if src is not None: Lk.new(src, mx.inputs[1])
    Lk.new(ib.outputs[0], mx.inputs[2]); Lk.new(mx.outputs[0], out.inputs[0])
    return m

def frost(self, level):
    """world height (m) up to which this character is ice; -10 = none, 10 = all"""
    if not hasattr(self, "_fvals"):
        self._fvals = []; done = {}
        for o in self.all_objects() + [o for o in self.face if o not in self.all_objects()]:
            for s_ in o.material_slots:
                if s_.material is None: continue
                k = s_.material.name
                if k not in done: done[k] = _frost_copy(s_.material, self._fvals)
                s_.material = done[k]
    for v in self._fvals:
        if not isinstance(v, tuple): v.outputs[0].default_value = level
Character.frost = frost
def thaw(self, center, radius):
    """Ash's touch: the ice melts in a growing ball of <radius> m around <center> (radius < 0: no thaw)"""
    if not hasattr(self, "_fvals"): self.frost(-10.0)
    for v in self._fvals:
        if isinstance(v, tuple):
            for node, val in zip(v, (center[0], center[1], center[2], radius)): node.outputs[0].default_value = val
Character.thaw = thaw
