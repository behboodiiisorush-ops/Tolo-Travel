"""«پهلوان‌ها» — original cartoon cast in a chunky Persian-heroic comic style (exaggerated bodies, big moustaches,
warm colours, ink outlines). Own designs: nothing copied from any existing cartoon.

Same rig and animation interface as toon_people (A-pose, MPFB bone names), so anim.pose_spec(), the Mixamo
clips (mocap.py), blinking and the talking mouth all work:

    import pahlevan_people as PP
    bahram = PP.spawn("bahram")
    bahram.animate(frame, t, pos, facing, arms="rest", talking=0.5)
    bahram.flush()
"""
import bpy, math
from mathutils import Vector
import toon_people as T
from toon_people import blob, skin_mesh, bone_parent, auto_skin, build_rig, _mat
import props as P

# body: chest (x, y) multipliers, belly (extra round front), arm/leg thickness, shoulder width, leg length,
# head size; outfit and face pieces are switched on per character.
LOOKS = {
    # پهلوان بهرام — the strong, warm-hearted hero: barrel chest, tiny legs, shaved head with a topknot,
    # huge black moustache, open green vest over a bare chest, knee-length red tonban with a gold hem, giveh shoes.
    "bahram": dict(
        name="Bahram", h=1.86, skin=(0.74, 0.54, 0.42),
        chest=(1.75, 1.45), belly=0.0, arm=1.75, leg=1.45, shoulder=1.55, leg_len=0.78, head=1.22, neck=1.0, nose=1.5,
        hair=(0.08, 0.06, 0.05), hair_style="topknot", brows="bushy",
        moustache=dict(size=1.25, curl=0.6), beard=None,
        top="vest", top_rgb=(0.12, 0.42, 0.26), trim=(0.85, 0.66, 0.2), bare_arms=True,
        pants="tonban", pants_rgb=(0.66, 0.1, 0.1), belt=(0.85, 0.66, 0.2), shoes=(0.92, 0.88, 0.76),
        eyes=dict(size=0.9, lids=0.0, look=0.0),
    ),
    # جعفر — the skinny, quick-tongued sidekick: long neck, long nose, felt cap, baggy shalvar, curled shoes.
    "jafar": dict(
        name="Jafar", h=1.78, skin=(0.84, 0.66, 0.52),
        chest=(0.72, 0.8), belly=0.0, arm=0.62, leg=0.6, shoulder=0.8, leg_len=1.08, head=1.28, neck=1.7,
        hair=(0.06, 0.05, 0.04), hair_style="tufts", brows="thin",
        moustache=dict(size=0.55, curl=0.2), beard=None, nose=2.4,
        hat=("felt", (0.36, 0.24, 0.14)), tunic=True,
        top="shirt", top_rgb=(0.86, 0.58, 0.16), trim=(0.5, 0.2, 0.1), bare_arms=False,
        pants="shalvar", pants_rgb=(0.2, 0.32, 0.5), belt=(0.5, 0.2, 0.1), shoes=(0.55, 0.12, 0.12), curl_toes=True,
        eyes=dict(size=1.15, lids=0.35, look=0.0),
    ),
    # بابا صادق — the old wise man: short and bent, long white beard, bushy white brows, small round cap,
    # long brown robe (aba), wooden staff.
    "sadegh": dict(
        name="Sadegh", h=1.52, skin=(0.84, 0.66, 0.54),
        chest=(1.05, 1.1), belly=0.25, arm=0.9, leg=0.85, shoulder=0.95, leg_len=0.88, head=1.32, neck=0.7, nose=1.5,
        hair=(0.93, 0.92, 0.88), hair_style="fringe", brows="white_bushy", hunch=14,
        moustache=dict(size=0.9, curl=0.0, droop=True), beard=dict(length=0.34, width=0.13),
        hat=("round", (0.9, 0.86, 0.78)),
        top="robe", top_rgb=(0.45, 0.3, 0.18), trim=(0.82, 0.74, 0.55), bare_arms=False,
        pants=None, pants_rgb=(0.3, 0.22, 0.16), belt=(0.82, 0.74, 0.55), shoes=(0.3, 0.2, 0.12),
        staff=(0.42, 0.27, 0.14),
        eyes=dict(size=0.8, lids=0.45, look=0.0),
    ),
    # شاهرخ — the scheming villain: pear-shaped body, thin curled moustache and pointed goatee, sharp brows,
    # tall pointed black hat, dark purple robe with a red sash, curled shoes.
    "shahrokh": dict(
        name="Shahrokh", h=1.74, skin=(0.78, 0.62, 0.5),
        chest=(0.85, 0.95), belly=0.55, arm=0.8, leg=0.75, shoulder=0.78, leg_len=0.9, head=1.2, neck=0.9, nose=1.7,
        hair=(0.05, 0.04, 0.04), hair_style="slick", brows="evil",
        moustache=dict(size=0.85, curl=1.0, thin=True), beard=dict(length=0.16, width=0.04, pointed=True),
        hat=("tall", (0.08, 0.06, 0.08)),
        top="robe", top_rgb=(0.3, 0.12, 0.36), trim=(0.82, 0.62, 0.2), bare_arms=False,
        pants=None, pants_rgb=(0.15, 0.08, 0.18), belt=(0.72, 0.1, 0.12), shoes=(0.1, 0.08, 0.08), curl_toes=True,
        eyes=dict(size=0.85, lids=0.5, look=0.0),
    ),
}


def skeleton(look):
    """toon_people skeleton, then stretched: shoulder width, leg length, neck length."""
    J = T.skeleton(look["h"])
    k = look["h"] / 1.7
    lf, sw = look["leg_len"], look["shoulder"]
    pz = J["pelvis"].z
    for n, v in J.items():
        if n.startswith(("thigh", "calf", "foot", "toe")):
            J[n] = Vector((v.x, v.y, v.z * lf))
        else:
            J[n] = Vector((v.x, v.y, v.z + pz * (lf - 1)))
    for s, sx in (("l", 1), ("r", -1)):
        d = Vector((sx * 0.165 * k * (sw - 1), 0, 0))
        for n in ("upperarm", "lowerarm", "hand", "hand_tip"):
            J[f"{n}_{s}"] = J[f"{n}_{s}"] + d
    ne = (look["neck"] - 1) * 0.05 * k
    for n in ("head", "head_top"):
        J[n] = J[n] + Vector((0, 0, ne))
    return J


def _tube(name, pts, radii, mat):
    return skin_mesh(name, pts, [(i, i + 1) for i in range(len(pts) - 1)], radii, mat)


def _cone(name, loc, r1, r2, depth, mat, rot=(0, 0, 0), verts=48, sub=True):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot,
                                    end_fill_type="NOTHING" if not sub else "NGON")
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    if sub:
        m = o.modifiers.new("sub", "SUBSURF")
        m.levels = m.render_levels = 1
    else:   # a few horizontal cuts so the armature can bend it
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.subdivide(number_cuts=6)
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.shade_smooth()
    return o


class PahlevanCharacter(T.ToonCharacter):
    def __init__(self, key, look, name=None, zombie=0.0):   # noqa: C901 (one builder, read top to bottom)
        self.key, self.look, self.zombie = key, look, zombie
        self.name = name or look["name"]
        self.seed = sum(map(ord, self.name)) % 97
        self._rec = {}
        h = look["h"]
        k = h / 1.7
        self.J = J = skeleton(look)
        self.rig = rig = build_rig(self.name, J)
        nm = self.name
        m_skin = _mat(f"{nm} skin", look["skin"], 0.7)
        m_top = _mat(f"{nm} top", look["top_rgb"], 0.85, folds=True)
        m_trim = _mat(f"{nm} trim", look["trim"], 0.5)
        m_pants = _mat(f"{nm} pants", look["pants_rgb"], 0.85, folds=True)
        m_belt = _mat(f"{nm} belt", look["belt"], 0.5)
        m_shoes = _mat(f"{nm} shoes", look["shoes"], 0.6)
        m_hair = _mat(f"{nm} hair", look["hair"], 0.7)
        m_dark = _mat(f"{nm} dark", (0.03, 0.025, 0.025), 0.5)
        m_white = _mat(f"{nm} eye white", (0.97, 0.96, 0.93), 0.3)
        cx, cy = look["chest"]
        A, L = look["arm"], look["leg"]
        self.objects = [rig]
        skinned, rigid = [], []          # (object, bone) for the rigid ones

        # ---- torso: bare/vest/shirt/robe, with a belly
        cpos = [J["pelvis"], J["spine_01"], J["spine_02"], J["spine_03"],
                (J["spine_03"] + J["neck_01"]) / 2 + Vector((0, 0, 0.05 * k))]
        rad = [(0.15 * k * max(1.0, cx * 0.8), 0.11 * k), (0.145 * k * cx * 0.9, 0.105 * k * cy),
               (0.16 * k * cx, 0.11 * k * cy), (0.172 * k * cx, 0.115 * k * cy), (0.075 * k * cx, 0.07 * k)]
        torso_mat = m_skin if look["top"] == "vest" else m_top
        self.top = _tube(f"{nm} top", cpos, rad, torso_mat)
        skinned.append(self.top)
        if look["belly"]:
            b = look["belly"]
            bel = blob(f"{nm} belly", (J["spine_01"] + J["spine_02"]) / 2 + Vector((0, -0.07 * k * b, -0.02)),
                       (0.17 * k * (1 + 0.35 * b), 0.15 * k * (1 + 0.3 * b), 0.17 * k * (1 + 0.2 * b)), m_top)
            rigid.append((bel, "spine_01"))
        if look["top"] == "vest":
            # open vest: two side panels + back, gold trim along the opening; muscles drawn as soft pecs
            for s in (1, -1):
                p = blob(f"{nm} vest", J["spine_02"] + Vector((s * 0.12 * k * cx, 0.01, 0.04 * k)),
                         (0.085 * k * cx, 0.12 * k * cy, 0.2 * k), m_top)
                rigid.append((p, "spine_02"))
            back = blob(f"{nm} vest", J["spine_02"] + Vector((0, 0.05 * k * cy, 0.05 * k)),
                        (0.17 * k * cx, 0.08 * k * cy, 0.2 * k), m_top)
            rigid.append((back, "spine_02"))
        else:
            col = blob(f"{nm} trim", J["neck_01"] + Vector((0, 0, -0.03 * k)), (0.085 * k * cx, 0.08 * k, 0.025 * k), m_trim)
            rigid.append((col, "spine_03"))

        # ---- arms (bare = skin), hands
        arm_mat = m_skin if look["bare_arms"] else m_top
        self.arms = []
        for sd in ("l", "r"):
            sh = J[f"upperarm_{sd}"] + Vector((-0.025 if sd == "l" else 0.025, 0, -0.02))
            mid = (sh + J[f"lowerarm_{sd}"]) / 2
            a = _tube(f"{nm} sleeve {sd}", [sh, mid, J[f"lowerarm_{sd}"], J[f"hand_{sd}"]],
                      [(0.072 * k * A, 0.072 * k * A), (0.07 * k * A * (1.12 if look["bare_arms"] else 1), 0.068 * k * A),
                       (0.06 * k * A, 0.06 * k * A), (0.05 * k * min(A, 1.3), 0.05 * k * min(A, 1.3))], arm_mat)
            self.arms.append(a)
            skinned.append(a)
            if not look["bare_arms"]:     # wide sleeve end
                cuff = blob(f"{nm} cuff {sd}", J[f"hand_{sd}"] + (J[f"lowerarm_{sd}"] - J[f"hand_{sd}"]) * 0.32,
                            (0.07 * k * A + 0.012, 0.07 * k * A + 0.012, 0.04 * k), m_trim)
                rigid.append((cuff, f"hand_{sd}"))
            elif look.get("wristband", True):  # leather wristband
                cuff = blob(f"{nm} band {sd}", J[f"hand_{sd}"] + (J[f"lowerarm_{sd}"] - J[f"hand_{sd}"]) * 0.3,
                            (0.058 * k * 1.3, 0.058 * k * 1.3, 0.035 * k), m_trim)
                rigid.append((cuff, f"hand_{sd}"))
            sx = 1 if sd == "l" else -1
            hs = min(1.35, max(0.9, A * 0.75))
            hp = J[f"hand_{sd}"] + (J[f"hand_tip_{sd}"] - J[f"hand_{sd}"]) * 0.5
            rigid += self._hand(sd, sx, hs, m_skin)

        # ---- legs: tonban (knee shorts, bare calves), shalvar (baggy), or robe (cone to the ankles)
        self.leg_tubes = []
        for sd in ("l", "r"):
            th, ca, fo = J[f"thigh_{sd}"] + Vector((0, 0, 0.04 * k)), J[f"calf_{sd}"], J[f"foot_{sd}"]
            if look["pants"] == "tonban":
                up = _tube(f"{nm} leg {sd}", [th, (th + ca) / 2, ca + Vector((0, 0, -0.04 * k))],
                           [(0.11 * k * L, 0.11 * k * L), (0.12 * k * L, 0.12 * k * L), (0.1 * k * L, 0.1 * k * L)], m_pants)
                low = _tube(f"{nm} calf {sd}", [ca, fo], [(0.065 * k * L, 0.065 * k * L), (0.05 * k * L, 0.05 * k * L)], m_skin)
                self.leg_tubes += [up, low]
            elif look["pants"] == "shorts":   # football shorts to mid-thigh, bare knees
                mid = th + (ca - th) * 0.55
                up = _tube(f"{nm} leg {sd}", [th, mid], [(0.105 * k * L + 0.012, 0.105 * k * L + 0.012),
                                                         (0.1 * k * L + 0.014, 0.1 * k * L + 0.014)], m_pants)
                low = _tube(f"{nm} calf {sd}", [mid + Vector((0, 0, 0.03 * k)), ca, fo],
                            [(0.085 * k * L, 0.085 * k * L), (0.068 * k * L, 0.068 * k * L), (0.05 * k * L, 0.05 * k * L)], m_skin)
                self.leg_tubes += [up, low]
            elif look["pants"] == "shalvar":
                up = _tube(f"{nm} leg {sd}", [th, ca, (ca + fo) / 2, fo + Vector((0, 0, 0.03 * k))],
                           [(0.1 * k * L + 0.03, 0.1 * k * L + 0.03), (0.085 * k * L + 0.06, 0.085 * k * L + 0.06),
                            (0.08 * k * L + 0.05, 0.08 * k * L + 0.05), (0.04 * k, 0.04 * k)], m_pants)
                self.leg_tubes.append(up)
            else:   # under a robe: thin legs, mostly hidden
                up = _tube(f"{nm} leg {sd}", [th, ca, fo], [(0.08 * k * L, 0.08 * k * L), (0.06 * k * L, 0.06 * k * L),
                                                             (0.05 * k, 0.05 * k)], m_pants)
                self.leg_tubes.append(up)
        skinned += self.leg_tubes
        self.legs = blob(f"{nm} hips", J["pelvis"] + Vector((0, 0, -0.02)),
                         (0.15 * k * max(1, cx * 0.75), 0.11 * k * max(1, cy * 0.8), 0.12 * k),
                         m_pants if look["pants"] else m_top)
        rigid.append((self.legs, "pelvis"))
        if look["top"] == "robe":
            ank = J["foot_l"].z + 0.1 * k
            top_z = J["pelvis"].z + 0.05 * k
            depth = top_z - ank
            wr = 0.17 * k * max(1.0, cx) * (1 + 0.3 * look["belly"])
            robe = _cone(f"{nm} robe", (0, 0, ank + depth / 2), wr * 1.6, wr * 1.02, depth, m_top, sub=False)
            skinned.append(robe)
            hemr = _cone(f"{nm} trim", (0, 0, ank + 0.015), wr * 1.62, wr * 1.6, 0.03, m_trim, sub=False)
            rigid.append((hemr, "pelvis"))
        if look.get("tunic"):     # knee-length tunic over the shalvar
            kz = (J["thigh_l"].z + J["calf_l"].z) / 2 - 0.02 * k
            top_z = J["pelvis"].z + 0.08 * k
            wr = 0.15 * k * max(1.0, cx)
            tun = _cone(f"{nm} tunic", (0, 0, (kz + top_z) / 2), wr * 1.45, wr * 1.05, top_z - kz, m_top, sub=False)
            skinned.append(tun)
            hemt = _cone(f"{nm} trim", (0, 0, kz + 0.012), wr * 1.47, wr * 1.45, 0.025, m_trim, sub=False)
            rigid.append((hemt, "pelvis"))
        belt = blob(f"{nm} belt", J["pelvis"] + Vector((0, 0, 0.08 * k)),
                    (0.16 * k * max(1, cx * 0.85) * (1 + 0.32 * look["belly"]), 0.12 * k * max(1, cy * 0.85) * (1 + 0.45 * look["belly"]),
                     0.035 * k), m_belt)
        rigid.append((belt, "pelvis"))

        # ---- shoes (giveh / curled-toe)
        for sd in ("l", "r"):
            fc = (J[f"foot_{sd}"] + J[f"toe_{sd}"]) / 2
            sh = blob(f"{nm} shoe {sd}", fc, (0.06 * k, 0.135 * k, 0.05 * k), m_shoes)
            sole = blob(f"{nm} sole {sd}", fc + Vector((0, 0, -0.03)), (0.064, 0.14 * k, 0.02), _mat(f"{nm} sole", (0.25, 0.2, 0.16), 0.7))
            rigid += [(sh, f"foot_{sd}"), (sole, f"foot_{sd}")]
            if look.get("curl_toes"):
                tip = _tube(f"{nm} shoe tip {sd}", [fc + Vector((0, -0.11 * k, 0)), fc + Vector((0, -0.19 * k, 0.03 * k)),
                                                    fc + Vector((0, -0.2 * k, 0.09 * k))],
                            [(0.035 * k, 0.035 * k), (0.022 * k, 0.022 * k), (0.012 * k, 0.012 * k)], m_shoes)
                rigid.append((tip, f"foot_{sd}"))

        # ---- neck + head
        nl = look["neck"]
        neck = blob(f"{nm} neck", J["neck_01"] + Vector((0, 0, 0.03 * k * nl)),
                    (0.05 * k * (1.35 if cx > 1.4 else 1), 0.05 * k * (1.3 if cx > 1.4 else 1), 0.07 * k * nl), m_skin)
        rigid.append((neck, "neck_01"))
        R = 0.136 * k * look["head"]
        hc = J["head"] + Vector((0, -0.005, R * 0.98))
        self.R, self.hc = R, hc
        head = blob(f"{nm} head", hc, (R * 0.92, R * 0.98, R * 1.08), m_skin, 32)
        jaw_w = 1.12 if cx > 1.4 else 0.72
        jaw = blob(f"{nm} jaw", hc + Vector((0, -0.02, -R * 0.45)), (R * jaw_w * 0.95, R * 0.75, R * 0.62), m_skin)
        ns = look.get("nose", 1.0)
        nose = blob(f"{nm} nose", hc + Vector((0, -R * (0.95 + 0.08 * ns), -R * (0.14 + 0.03 * ns))), (R * 0.15 * min(ns, 1.5), R * 0.16 * ns, R * 0.17 * min(ns, 1.6)), m_skin)
        parts = [head, jaw, nose]
        for s in (1, -1):
            parts.append(blob(f"{nm} ear", hc + Vector((s * R * 0.92, 0.0, -R * 0.08)), (R * 0.13, R * 0.08, R * 0.21), m_skin))
        # eyes with optional heavy lids
        E = look["eyes"]
        self.eyes, self.pupils, self.brows = [], [], []
        m_glint = P.emit(f"{nm} glint", (1, 1, 1), 2.0)
        for s in (1, -1):
            ec = hc + Vector((s * R * 0.35, -R * 0.86, R * 0.1))
            es = E["size"]
            white = blob(f"{nm} eye", ec, (R * 0.24 * es, R * 0.12, R * 0.29 * es), m_white)
            pupil = blob(f"{nm} pupil", ec + Vector((0, -R * 0.1, -R * 0.03 * es)), (R * 0.12 * es, R * 0.05, R * 0.15 * es), m_dark)
            glint = blob(f"{nm} glint", ec + Vector((s * R * 0.04, -R * 0.15, R * 0.05)), (R * 0.032,) * 3, m_glint, 8)
            self.eyes.append(white)
            self.pupils.append(pupil)
            parts += [white, pupil, glint]
            if E["lids"]:
                lid = blob(f"{nm} lid", ec + Vector((0, -R * 0.02, R * 0.29 * es * (1 - E["lids"]) + R * 0.03)),
                           (R * 0.27 * es, R * 0.14, R * 0.17 * es), m_skin)
                parts.append(lid)
            # brows by type
            bt = look["brows"]
            bm = _mat(f"{nm} brow", (0.93, 0.92, 0.88) if bt == "white_bushy" else look["hair"] if look["hair"][0] < 0.5 else (0.1, 0.09, 0.08), 0.6)
            bsz = {"bushy": (0.34, 0.08, 0.11), "thin": (0.25, 0.05, 0.04), "white_bushy": (0.33, 0.1, 0.12),
                   "evil": (0.3, 0.06, 0.06)}[bt]
            ang = {"bushy": 6, "thin": -12, "white_bushy": -16, "evil": 26}[bt]
            bz = {"bushy": 0.37, "thin": 0.46, "white_bushy": 0.36, "evil": 0.33}[bt]
            brow = blob(f"{nm} brow", ec + Vector((0, -R * 0.08, R * bz)), (R * bsz[0], R * bsz[1], R * bsz[2]), bm)
            brow.rotation_euler = (0, s * math.radians(ang), 0)
            for ob in bpy.context.selected_objects:
                ob.select_set(False)
            bpy.context.view_layer.objects.active = brow
            brow.select_set(True)
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
            self.brows.append(brow)
            parts.append(brow)
        self.mouth = blob(f"{nm} mouth", hc + Vector((0, -R * 0.9, -R * 0.6)), (R * 0.24, R * 0.05, R * 0.05),
                          _mat(f"{nm} mouth", (0.3, 0.07, 0.08), 0.5))
        parts.append(self.mouth)
        parts += self._moustache(hc, R, m_hair if look["hair"][0] < 0.5 else _mat(f"{nm} beard", (0.93, 0.92, 0.88), 0.7))
        parts += self._beard(hc, R)
        parts += self._hairdo(hc, R, m_hair)
        parts += self._hat(hc, R)
        for o in parts:
            rigid.append((o, "head"))
        if look.get("staff"):
            m_st = _mat(f"{nm} staff", look["staff"], 0.6)
            hr = J["hand_r"] + (J["hand_tip_r"] - J["hand_r"]) * 0.5
            st = P.cyl(Vector((0, 0, -hr.z + 0.02)), Vector((0, 0, 0.5 * k)), 0.022 * k, m_st, f"{nm} staff")
            knob = blob(f"{nm} staff knob", Vector((0, 0, 0.53 * k)), (0.045 * k,) * 3, m_st)
            bpy.context.scene.cursor.location = (0, 0, 0)
            for ob in bpy.context.selected_objects:
                ob.select_set(False)
            st.select_set(True)
            knob.select_set(True)
            bpy.context.view_layer.objects.active = st
            bpy.ops.object.join()
            bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
            c = st.constraints.new("COPY_LOCATION")
            c.target, c.subtarget, c.head_tail = rig, "hand_r", 0.6
            self.staff = st
            self.objects += [st]

        for o in skinned:
            auto_skin(o, rig)
        for o, bn in rigid:
            bone_parent(o, rig, bn)
        self.objects += skinned + [o for o, _ in rigid]
        self.face_parts = parts
        pb = rig.pose.bones
        self.thigh_len = (pb["thigh_l"].bone.head_local - pb["calf_l"].bone.head_local).length
        self.calf_len = (pb["calf_l"].bone.head_local - pb["foot_l"].bone.head_local).length
        self.base = {o.name: (o.location.copy(), o.scale.copy(), o.rotation_euler.copy()) for o in
                     self.eyes + self.pupils + self.brows + [self.mouth]}

    # ---- hands: palm, four slightly curled fingers and a thumb (cartoon proportions)
    def _hand(self, sd, sx, hs, m_skin):
        J, nm = self.J, self.name
        h0, tip = J[f"hand_{sd}"], J[f"hand_tip_{sd}"]
        d = (tip - h0).normalized()                      # along the hand
        across = Vector((0, 1, 0))                       # fingers line up front-to-back (palm faces the thigh)
        across = (across - d * across.dot(d)).normalized()
        inward = d.cross(across).normalized() * (-sx)    # towards the palm side (the body)
        if inward.x * sx > 0:
            inward = -inward
        L = (tip - h0).length
        out = []
        palm_c = h0 + d * (L * 0.42)
        out.append((blob(f"{nm} hand {sd}", palm_c, (0.028 * hs, 0.046 * hs, 0.048 * hs), m_skin), f"hand_{sd}"))
        for j, (off, ln, fan) in enumerate(((-0.031, 0.95, -0.35), (-0.0105, 1.05, -0.12), (0.0105, 1.0, 0.1), (0.03, 0.82, 0.32))):
            base = palm_c + d * (0.034 * hs) + across * (off * hs)
            dd = (d + across * fan * 0.5).normalized()
            mid = base + dd * (0.03 * hs * ln) + inward * (0.005 * hs)
            end = mid + dd * (0.024 * hs * ln) + inward * (0.014 * hs)
            r = 0.0098 * hs * (0.85 if j == 3 else 1.0)
            out.append((_tube(f"{nm} finger {sd}{j}", [base, mid, end], [(r, r), (r * 0.95, r * 0.95), (r * 0.8, r * 0.8)], m_skin),
                        f"hand_{sd}"))
        tb = palm_c - d * (0.01 * hs) + across * (-0.036 * hs) + inward * (0.01 * hs)
        tm = tb + d * (0.018 * hs) + across * (-0.02 * hs) + inward * (0.008 * hs)
        te = tm + d * (0.018 * hs) + across * (-0.006 * hs) + inward * (0.004 * hs)
        r = 0.013 * hs
        out.append((_tube(f"{nm} thumb {sd}", [tb, tm, te], [(r, r), (r * 0.95, r * 0.95), (r * 0.8, r * 0.8)], m_skin), f"hand_{sd}"))
        return out

    # ---- face pieces
    def _moustache(self, hc, R, m):
        d = self.look.get("moustache")
        if not d:
            return []
        out = []
        sz, curl = d["size"], d["curl"]
        thin = 0.45 if d.get("thin") else 1.0
        for s in (1, -1):
            p0 = hc + Vector((s * R * 0.04, -R * 1.0, -R * 0.4))
            p1 = hc + Vector((s * R * 0.3 * sz, -R * 0.93, -R * (0.47 if not d.get("droop") else 0.55)))
            p2 = hc + Vector((s * R * 0.52 * sz, -R * 0.78, -R * (0.36 - 0.2 * curl) if not d.get("droop") else -R * 0.78))
            p3 = hc + Vector((s * R * (0.6 * sz - 0.05 * curl), -R * 0.72, -R * (0.12 - 0.35 * curl) if not d.get("droop") else -R * 0.95))
            out.append(_tube(f"{self.name} moustache", [p0, p1, p2, p3],
                             [(R * 0.12 * sz * thin, R * 0.09 * sz * thin), (R * 0.13 * sz * thin, R * 0.1 * sz * thin),
                              (R * 0.08 * sz * thin, R * 0.07 * sz * thin), (R * 0.03 * thin, R * 0.03 * thin)], m))
        return out

    def _beard(self, hc, R):
        d = self.look.get("beard")
        if not d:
            return []
        white = self.look["hair"][0] > 0.5
        m = _mat(f"{self.name} beard", (0.93, 0.92, 0.88) if white else self.look["hair"], 0.7)
        Lb, W = d["length"], d["width"]
        top = hc + Vector((0, -R * 0.62, -R * 0.62))
        if d.get("pointed"):
            return [_tube(f"{self.name} beard", [top, top + Vector((0, -R * 0.12, -Lb * 0.6)), top + Vector((0, -R * 0.15, -Lb))],
                          [(W * 1.2, W), (W * 0.8, W * 0.7), (0.004, 0.004)], m)]
        return [_tube(f"{self.name} beard", [hc + Vector((0, -R * 0.45, -R * 0.45)), top + Vector((0, -R * 0.05, -Lb * 0.45)),
                                             top + Vector((0, -R * 0.1, -Lb))],
                      [(W * 1.25, W * 0.9), (W * 1.05, W * 0.75), (W * 0.25, W * 0.2)], m)]

    def _hairdo(self, hc, R, m):
        st = self.look["hair_style"]
        nm = self.name
        if st == "topknot":   # shaved head (dark stubble cap) + small topknot
            stub = _mat(f"{nm} stubble", tuple(c * 0.75 + 0.25 * s for c, s in zip(self.look["hair"], self.look["skin"])), 0.8)
            return [blob(f"{nm} hair", hc + Vector((0, R * 0.08, R * 0.3)), (R * 0.95, R * 1.0, R * 0.85), stub, 32),
                    blob(f"{nm} hair knot", hc + Vector((0, R * 0.15, R * 1.12)), (R * 0.2, R * 0.2, R * 0.24), m),
                    blob(f"{nm} hair knot", hc + Vector((0, R * 0.25, R * 1.32)), (R * 0.1, R * 0.1, R * 0.16), m)]
        if st == "tufts":     # mostly under the cap: two tufts over the ears
            return [blob(f"{nm} hair", hc + Vector((s * R * 0.86, R * 0.05, R * 0.25)), (R * 0.2, R * 0.3, R * 0.25), m)
                    for s in (1, -1)]
        if st == "fringe":    # bald top, white fringe round the back and sides
            return [blob(f"{nm} hair", hc + Vector((0, R * 0.35, -R * 0.05)), (R * 0.95, R * 0.72, R * 0.55), m, 32)] + \
                   [blob(f"{nm} hair", hc + Vector((s * R * 0.82, -R * 0.05, R * 0.05)), (R * 0.22, R * 0.35, R * 0.35), m)
                    for s in (1, -1)]
        if st == "slick":
            return [blob(f"{nm} hair", hc + Vector((0, R * 0.12, R * 0.22)), (R * 0.97, R * 1.0, R * 0.9), m, 32)]
        return []

    def _hat(self, hc, R):
        d = self.look.get("hat")
        if not d:
            return []
        kind, rgb = d
        m = _mat(f"{self.name} hat", rgb, 0.8)
        nm = self.name
        if kind == "felt":    # rounded felt dome
            return [_cone(f"{nm} hat", hc + Vector((0, R * 0.05, R * 0.9)), R * 0.98, R * 0.8, R * 0.95, m),
                    blob(f"{nm} hat top", hc + Vector((0, R * 0.05, R * 1.37)), (R * 0.8, R * 0.8, R * 0.25), m, 32),
                    blob(f"{nm} hat brim", hc + Vector((0, R * 0.05, R * 0.45)), (R * 1.0, R * 1.02, R * 0.1),
                         _mat(f"{nm} hat band", (0.2, 0.12, 0.07), 0.6), 32)]
        if kind == "round":   # small embroidered skull cap
            return [blob(f"{nm} hat", hc + Vector((0, R * 0.08, R * 0.72)), (R * 0.75, R * 0.78, R * 0.42), m, 32),
                    blob(f"{nm} hat brim", hc + Vector((0, R * 0.08, R * 0.55)), (R * 0.77, R * 0.8, R * 0.1),
                         _mat(f"{nm} hat band", (0.55, 0.15, 0.12), 0.6), 32)]
        if kind == "tall":    # tall pointed hat with a gold band, tip bent back
            base = hc + Vector((0, R * 0.08, R * 0.6))
            out = [_cone(f"{nm} hat", base + Vector((0, 0, R * 0.75)), R * 0.92, R * 0.18, R * 1.5, m),
                   blob(f"{nm} hat band", base + Vector((0, 0, R * 0.08)), (R * 0.94, R * 0.96, R * 0.14),
                        _mat(f"{nm} hat band", (0.82, 0.62, 0.2), 0.4), 32)]
            out.append(_tube(f"{nm} hat tip", [base + Vector((0, 0, R * 1.45)), base + Vector((0, R * 0.25, R * 1.75)),
                                               base + Vector((0, R * 0.55, R * 1.7))],
                             [(R * 0.2, R * 0.2), (R * 0.12, R * 0.12), (R * 0.05, R * 0.05)], m))
            return out
        return []

    def body_lean(self):
        return self.look.get("hunch", 0)


def spawn(key, name=None):
    return PahlevanCharacter(key, LOOKS[key], name=name)
