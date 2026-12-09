"""The permanent cast of the Tolo Travel films (realistic, MPFB/MakeHuman based).

    import cast
    arian = cast.spawn("arian")                 # hero quality (SSS skin, subdivided clothes)
    z = cast.spawn("rezaei", zombie=1.0)        # any character can be turned into a zombie
    kid = cast.spawn_extra("student", 3)        # repeatable background people (seeded)
    arian.animate(frame, t, pos, facing_deg, walk=1, phase=..., look=(20, 0), worry=1.2, talking=True)

facing: 0 = looking along +Y, 90 = along -X (same as the POV camera yaw).
See CAST.md for who is who. Rules for every film: no hijab, no flags/emblems/logos.
"""
import bpy, math, random, zlib
from mathutils import Vector, Matrix
import mpfb_tools as M
import anim

# ---------------------------------------------------------------------------- the cast
# skin_tint multiplies the skin texture (warm olive = Iranian look); colours are linear RGB.
WARM = (0.86, 0.69, 0.54)
CAST = {
    "me": dict(
        fa="من", role="Narrator / POV hero, 15. Mostly unseen (camera = his eyes).",
        gender=1.0, age=0.4, height=0.55, weight=0.45, muscle=0.45, skin="young_caucasian_male", skin_tint=WARM,
        hair="short03", hair_col=(0.09, 0.06, 0.04), brow="eyebrow002",
        clothes={"elvs_hooded_sweat_jacket1": (0.12, 0.2, 0.42), "punkduck_male_classic_jeans": None,
                 "shoes01": None}),
    "arian": dict(
        fa="آرین", role="Best friend, 15, joker, tall and lanky.",
        gender=1.0, age=0.4, height=0.6, weight=0.45, muscle=0.45, skin="young_caucasian_male", skin_tint=WARM,
        hair="short02", hair_col=(0.1, 0.07, 0.05), brow="eyebrow001",
        clothes={"namuhekam_male_polo_shirt": (0.3, 0.38, 0.55), "punkduck_male_classic_jeans": None, "shoes01": None}),
    "mahsa": dict(
        fa="مهسا", role="Classmate, 15, sharp and brave, black ponytail, glasses.",
        gender=0.0, age=0.4, height=0.42, weight=0.42, muscle=0.4, skin="young_caucasian_female", skin_tint=WARM,
        hair="ponytail01", hair_col=(0.05, 0.04, 0.035), brow="eyebrow010",
        clothes={"toigo_basic_tucked_t-shirt": (0.12, 0.16, 0.36), "toigo_wool_pants": (0.32, 0.32, 0.36),
                 "toigo_flats": (0.6, 0.1, 0.14), "spamrakuen_sagerfrogs_glasses_01": None}),
    "kian": dict(
        fa="کیان", role="Youngest of the class, 13, small, scared, light-brown hair, green backpack.",
        gender=1.0, age=0.33, height=0.25, weight=0.42, muscle=0.35, skin="young_caucasian_male",
        skin_tint=(0.92, 0.76, 0.62), hair="short01", hair_col=(0.3, 0.17, 0.08), brow="eyebrow003",
        clothes={"elvs_hooded_sweat_jacket1": (0.35, 0.55, 0.75), "elvs_jeans_straight_leg": None, "shoes01": None},
        backpack=(0.18, 0.42, 0.16)),
    "mom": dict(
        fa="مامان", role="Mom, 42, warm and worried. At home: cream sweater, hair in a bun.",
        gender=0.0, age=0.62, height=0.45, weight=0.5, muscle=0.4, skin="middleage_caucasian_female", skin_tint=WARM,
        hair="elvs_braid_bun", hair_col=(0.16, 0.09, 0.05), brow="eyebrow011",
        clothes={"mindfront_knitted_sweater_01": (0.85, 0.78, 0.62), "toigo_wool_pants": (0.15, 0.18, 0.3),
                 "toigo_flats": (0.5, 0.25, 0.28)}),
    "anchor": dict(
        fa="گوینده اخبار", role="TV news anchor, 45, dark suit, neutral studio (no logos).",
        gender=1.0, age=0.65, height=0.55, weight=0.5, muscle=0.5, skin="middleage_caucasian_male", skin_tint=WARM,
        hair="short04", hair_col=(0.12, 0.1, 0.09), brow="eyebrow004",
        clothes={"male_elegantsuit01": None, "shoes03": (0.08, 0.08, 0.08)}),
    "kazemi": dict(
        fa="آقای کاظمی", role="Teacher, 50, strict but brave, glasses, brown jacket.",
        gender=1.0, age=0.72, height=0.5, weight=0.62, muscle=0.45, skin="middleage_caucasian_male", skin_tint=WARM,
        hair="elvs_grump_hair", hair_set=(0.42, 0.4, 0.38), brow="eyebrow005",
        clothes={"male_casualsuit02": (0.42, 0.3, 0.2), "shoes03": (0.2, 0.13, 0.08),
                 "frankyaye_glasses_library_male": None}),
    "rezaei": dict(
        fa="آقای رضایی", role="School janitor, 58, grey hair, blue overalls. Becomes the first zombie.",
        gender=1.0, age=0.8, height=0.5, weight=0.55, muscle=0.45, skin="old_caucasian_male", skin_tint=WARM,
        hair="short04", hair_set=(0.62, 0.61, 0.6), brow="eyebrow006",
        clothes={"male_worksuit01": (0.2, 0.33, 0.6), "shoes03": None}),
    "soldier": dict(
        fa="سرباز", role="Rescue soldier, 28, plain olive uniform (no insignia), helmet, gloves. Bitten just above the right elbow.",
        gender=1.0, age=0.52, height=0.5, weight=0.5, muscle=0.7, skin="young_caucasian_male", skin_tint=WARM,
        hair="short04", hair_col=(0.08, 0.06, 0.05), brow="eyebrow006",
        clothes={"male_worksuit01": (0.25, 0.3, 0.18), "shoes03": (0.15, 0.13, 0.1),
                 "mrgreaterthan_m1_helmet": (0.28, 0.32, 0.2), "toigo_gloves_short": (0.06, 0.06, 0.06)}),
    "nina": dict(
        fa="نینا", role="Arian's neighbour, 15, calm and mysterious, brown bob, navy sweater. Watches the house cameras on her laptop.",
        gender=0.0, age=0.4, height=0.42, weight=0.42, muscle=0.4, skin="young_caucasian_female", skin_tint=WARM,
        hair="bob01", hair_set=(0.45, 0.25, 0.11), brow="eyebrow010",
        clothes={"mindfront_knitted_sweater_02": (0.13, 0.16, 0.27), "toigo_wool_pants": (0.15, 0.15, 0.17),
                 "culturalibre_sneakers": (0.92, 0.92, 0.9)}),
    "masked": dict(
        fa="نقاب‌دار", role="Masked intruder (several), black knit mask with eye holes, dark work clothes, boots.",
        gender=1.0, age=0.6, height=0.62, weight=0.6, muscle=0.6, skin="middleage_caucasian_male", skin_tint=WARM,
        hair=None, brow="eyebrow006", balaclava=(0.05, 0.05, 0.055),
        clothes={"elvs_hooded_sweat_jacket1": (0.07, 0.07, 0.08), "punkduck_male_classic_jeans": (0.08, 0.08, 0.09),
                 "shoes03": (0.05, 0.05, 0.05)}),
    # --- «قانون‌ها — اتوبوس شب» (blender/night_bus/): the series characters in their bus-trip clothes
    "me_bus": dict(
        fa="من", role="«من» on the night bus: white tank top, camo cargo pants. Mostly unseen (camera = his eyes).",
        gender=1.0, age=0.47, height=0.55, weight=0.45, muscle=0.55, skin="young_caucasian_male", skin_tint=WARM,
        hair="short02", hair_col=(0.2, 0.13, 0.07), brow="eyebrow002",
        clothes={"elvs_male_tankshirt1": (0.93, 0.93, 0.9), "cortu_cargo_pants": (0.32, 0.36, 0.22),
                 "shoes01": (0.2, 0.2, 0.22)}),
    "arian_bus": dict(
        fa="آرین", role="Arian on the night bus: dark hoodie, jeans, short black hair. Impatient, trusts the police.",
        gender=1.0, age=0.47, height=0.6, weight=0.5, muscle=0.5, skin="young_caucasian_male", skin_tint=WARM,
        hair="short04", hair_col=(0.05, 0.04, 0.035), brow="eyebrow006",
        clothes={"elvs_hooded_sweat_jacket1": (0.1, 0.1, 0.13), "punkduck_male_classic_jeans": (0.16, 0.2, 0.3),
                 "shoes03": (0.08, 0.08, 0.08)}),
    "nina_bus": dict(
        fa="نینا", role="Nina on the night bus: light blue sweater, red beanie (prop), hair tied back. Gets the same messages.",
        gender=0.0, age=0.46, height=0.45, weight=0.42, muscle=0.45, skin="young_caucasian_female", skin_tint=WARM,
        hair="ponytail01", hair_col=(0.18, 0.1, 0.05), brow="eyebrow010",
        clothes={"mindfront_knitted_sweater_02": (0.55, 0.72, 0.88), "toigo_wool_pants": (0.15, 0.16, 0.2),
                 "culturalibre_sneakers": (0.92, 0.92, 0.9)}),
    "teacher": dict(
        fa="معلم", role="Teacher on the bus trip, ~45, short ash-blond hair, dark green cardigan.",
        gender=0.0, age=0.68, height=0.45, weight=0.5, muscle=0.4, skin="middleage_caucasian_female", skin_tint=WARM,
        hair="bob02", hair_col=(0.55, 0.45, 0.3), brow="eyebrow011",
        clothes={"janexx_old_female_sweater": (0.16, 0.3, 0.22), "mindfront_female_trousers_1": (0.15, 0.15, 0.17),
                 "toigo_ankle_boots_female": (0.1, 0.08, 0.07)}),
    "driver": dict(
        fa="راننده", role="Bus driver, ~55, grey stubble, light grey shirt.",
        gender=1.0, age=0.75, height=0.5, weight=0.65, muscle=0.45, skin="middleage_caucasian_male", skin_tint=WARM,
        hair="short04", hair_set=(0.5, 0.49, 0.47), brow="eyebrow005",
        clothes={"elvs_male_shirt_untucked_bd1": (0.62, 0.64, 0.66), "mindfront_male_trousers_1": (0.15, 0.16, 0.2),
                 "shoes03": None}),
    "cop": dict(
        fa="پلیس قلابی", role="Fake police (five), plain dark navy uniform with no badge or emblem, cap (prop), boots.",
        gender=1.0, age=0.6, height=0.62, weight=0.6, muscle=0.6, skin="middleage_caucasian_male", skin_tint=WARM,
        hair="short04", hair_col=(0.08, 0.06, 0.05), brow="eyebrow006",
        clothes={"elvs_male_shirt_untucked_bd1": (0.07, 0.09, 0.16), "mindfront_male_trousers_1": (0.06, 0.07, 0.12),
                 "shoes03": (0.03, 0.03, 0.03)}),
    # --- migration channel «آرش» (blender/migration/): narrated photo-story, Iran -> Turkey -> Greece ...
    "arash": dict(
        fa="آرش", role="Arash, 26, unemployed electrical engineer from Tehran who never did military service. Short dark hair, olive hoodie, jeans.",
        gender=1.0, age=0.53, height=0.58, weight=0.45, muscle=0.5, skin="young_caucasian_male", skin_tint=WARM,
        hair="short02", hair_col=(0.045, 0.035, 0.03), brow="eyebrow006",
        clothes={"elvs_hooded_sweat_jacket1": (0.22, 0.25, 0.16), "punkduck_male_classic_jeans": (0.12, 0.15, 0.24),
                 "shoes01": (0.15, 0.14, 0.13)}),
    "arash_mom": dict(
        fa="مادر آرش", role="Arash's mother, ~55, greying hair in a bun, maroon cardigan. Quiet, strong.",
        gender=0.0, age=0.76, height=0.42, weight=0.55, muscle=0.4, skin="middleage_caucasian_female", skin_tint=WARM,
        hair="elvs_braid_bun", hair_set=(0.32, 0.29, 0.27), brow="eyebrow011",
        clothes={"mindfront_knitted_sweater_01": (0.38, 0.1, 0.12), "toigo_wool_pants": (0.14, 0.14, 0.17),
                 "toigo_flats": (0.2, 0.15, 0.13)}),
    # --- early humans (history channel, blender/history/): hide clothes, barefoot, no modern items
    "firekeeper": dict(
        fa="آتش‌دار", role="Early human woman, ~25, the first to pick up fire. Hide wrap, long messy dark hair, barefoot.",
        gender=0.0, age=0.5, height=0.45, weight=0.4, muscle=0.6, skin="young_caucasian_female",
        skin_tint=(0.46, 0.31, 0.21), hair="punkduck_alpha7_long", hair_col=(0.05, 0.04, 0.035), brow="eyebrow011",
        clothes={"joepal_crude_t-shirt_female": (0.3, 0.13, 0.06), "cortu_jeans_shorts": (0.2, 0.1, 0.05)}),
    "hunter": dict(
        fa="شکارچی", role="Early human man, ~30, strong, wary. Hide top and wrap, shaggy hair, barefoot.",
        gender=1.0, age=0.55, height=0.6, weight=0.5, muscle=0.8, skin="young_caucasian_male",
        skin_tint=(0.4, 0.27, 0.18), hair="elvs_grump_hair", hair_col=(0.06, 0.045, 0.035), brow="eyebrow006",
        clothes={"elvs_crude_t-shirt_male": (0.2, 0.17, 0.13), "cortu_jeans_shorts": (0.14, 0.11, 0.08)}),
    "elder": dict(
        fa="پیر", role="Early human elder, ~55, grey hair, hide tunic with a sash, barefoot. The storyteller.",
        gender=1.0, age=0.8, height=0.5, weight=0.45, muscle=0.45, skin="old_caucasian_male",
        skin_tint=(0.44, 0.3, 0.21), hair="long01", hair_set=(0.55, 0.53, 0.5), brow="eyebrow005",
        clothes={"drednicolson_asymmetric_tunic_and_sash": (0.52, 0.47, 0.38)}),
    "child": dict(
        fa="بچه", role="Early human child, ~9, curious. Small hide wrap, curly hair, barefoot.",
        gender=1.0, age=0.2, height=0.2, weight=0.4, muscle=0.35, skin="young_caucasian_male",
        skin_tint=(0.45, 0.3, 0.2), hair="o4saken_curly01", hair_col=(0.06, 0.045, 0.035), brow="eyebrow003",
        clothes={"elvs_crude_t-shirt_male": (0.36, 0.2, 0.09), "cortu_jeans_shorts": (0.18, 0.12, 0.07)}),
}

EXTRA_HAIR_M = ["short01", "short02", "short03", "short04", "o4saken_curly01", "elvs_short_side_do"]
EXTRA_HAIR_F = ["ponytail01", "bob01", "bob02", "braid01", "elvs_wavy_bob", "elvs_hazel_hair"]
EXTRA_TOPS = ["namuhekam_male_polo_shirt", "toigo_basic_tucked_t-shirt", "mindfront_knitted_sweater_02",
              "elvs_hooded_sweat_jacket1", "toigo_fisherman_sweater"]
EXTRA_PANTS = ["punkduck_male_classic_jeans", "cortu_cargo_pants", "elvs_jeans_straight_leg", "toigo_wool_pants"]
EXTRA_COLS = [(0.6, 0.12, 0.14), (0.15, 0.4, 0.2), (0.7, 0.55, 0.15), (0.3, 0.2, 0.45), (0.12, 0.4, 0.45),
              (0.55, 0.3, 0.12), (0.25, 0.3, 0.55), (0.35, 0.35, 0.35)]
SKIN_TINTS = [WARM, (0.92, 0.76, 0.62), (0.78, 0.6, 0.46), (0.7, 0.52, 0.4)]


def extra_def(kind, i):
    r = random.Random(zlib.crc32(kind.encode()) % 997 * 1000 + i)
    if kind == "student":
        g = r.choice([0.0, 1.0])
        return dict(fa=f"دانش‌آموز {i}", role="background student", gender=g, age=r.uniform(0.33, 0.42),
                    height=r.uniform(0.3, 0.6), weight=r.uniform(0.35, 0.6), muscle=0.4,
                    skin="young_caucasian_male" if g else "young_caucasian_female", skin_tint=r.choice(SKIN_TINTS),
                    hair=r.choice(EXTRA_HAIR_M if g else EXTRA_HAIR_F),
                    hair_col=r.choice([(0.05, 0.04, 0.035), (0.12, 0.08, 0.05), (0.25, 0.15, 0.08)]),
                    brow=f"eyebrow{r.randint(1, 12):03d}",
                    clothes={r.choice(EXTRA_TOPS): r.choice(EXTRA_COLS), r.choice(EXTRA_PANTS): None,
                             "shoes01": None})
    # adult passer-by (zombie fodder)
    g = r.choice([0.0, 1.0, 1.0])
    return dict(fa=f"رهگذر {i}", role="background adult", gender=g, age=r.uniform(0.5, 0.85),
                height=r.uniform(0.35, 0.65), weight=r.uniform(0.35, 0.75), muscle=0.45,
                skin=("middleage_caucasian_male" if g else "middleage_caucasian_female"), skin_tint=r.choice(SKIN_TINTS),
                hair=r.choice(EXTRA_HAIR_M if g else EXTRA_HAIR_F + ["long01"]),
                hair_col=r.choice([(0.05, 0.04, 0.035), (0.2, 0.14, 0.1), (0.4, 0.38, 0.36)]),
                brow=f"eyebrow{r.randint(1, 12):03d}",
                clothes={r.choice(["male_casualsuit01", "male_casualsuit03", "male_worksuit01", "toigo_fisherman_sweater",
                                   "namuhekam_male_polo_shirt"]): r.choice(EXTRA_COLS),
                         r.choice(EXTRA_PANTS): None, "shoes01": None})


# ---------------------------------------------------------------------------- character
class Character:
    def __init__(self, key, d, body, rig, parts, quality):
        self.key, self.d, self.body, self.rig, self.parts, self.quality = key, d, body, rig, parts, quality
        self.name = body.name
        self.seed = zlib.crc32(self.name.encode()) % 97
        self.keys = M.add_expr(body, anim.FACE_KEYS)
        pb = rig.pose.bones
        self.thigh_len = (pb["thigh_l"].bone.head_local - pb["calf_l"].bone.head_local).length
        self.calf_len = (pb["calf_l"].bone.head_local - pb["foot_l"].bone.head_local).length
        self.zombie = 0.0
        self.objects = [o for o in bpy.data.objects if o == rig or o.parent == rig or
                        (o.parent and o.parent.parent == rig)]

    # world positions
    def bone(self, name, tail=False):
        return M.bone_world(self.rig, name, tail)

    def hand_world(self, side="r"):
        return self.bone(f"hand_{side}")

    def head_world(self):
        return self.bone("head")

    def hide(self, frame, hidden):
        for o in self.objects:
            self._put(o, "hide_render", 0, frame, float(hidden))

    # ---- batched keyframes (much faster than keyframe_insert for long shots)
    def _put(self, owner, path, idx, frame, value):
        if not hasattr(self, "_rec"):
            self._rec = {}
        self._rec.setdefault((owner.name, type(owner).__name__, path, idx), (owner, []))[1].append((frame, value))

    def animate(self, frame, t, pos, facing=0.0, z_extra=0.0, scale=1.0, **st):
        st.setdefault("t", t)
        st.setdefault("seed", self.seed)
        spec = anim.pose_spec(st)
        ext = anim.leg_extent(spec, self.thigh_len, self.calf_len)
        drop = (ext - (self.thigh_len + self.calf_len)) * scale
        cr = st.get("crawl", 0.0)
        if cr:   # on hands and knees the hips sit about a thigh-length above the floor
            drop = drop * (1 - cr) + cr * (-(self.calf_len + 0.02))
        loc = Vector(pos) + Vector((0, 0, drop + z_extra))
        rz = math.radians(facing) + math.pi
        rig = self.rig
        for i in range(3):
            self._put(rig, "location", i, frame, loc[i])
        self._put(rig, "rotation_euler", 2, frame, rz)
        M.apply_spec(rig, spec)
        prev = getattr(self, "_prevq", {})
        for pb in rig.pose.bones:
            qq = pb.rotation_quaternion.copy()
            p0 = prev.get(pb.name)
            if p0 is not None and p0.dot(qq) < 0:
                qq.negate()
            prev[pb.name] = qq
            for i in range(4):
                self._put(rig, f'pose.bones["{pb.name}"].rotation_quaternion', i, frame, qq[i])
        self._prevq = prev
        fst = dict(st)
        fst.setdefault("zombie", self.zombie)
        sk = self.body.data.shape_keys
        for k, v in anim.face(fst).items():
            if k in self.keys:
                self._put(sk, f'key_blocks["{k}"].value', 0, frame, max(0.0, min(1.0, v)))
        if scale != 1.0:
            for i in range(3):
                self._put(rig, "scale", i, frame, scale)

    def flush(self):
        """Write all recorded keys as F-curves (call once after the frame loop)."""
        for (_, _, path, idx), (owner, pts) in getattr(self, "_rec", {}).items():
            write_fcurve(owner, path, idx, pts, constant=(path == "hide_render"))
        self._rec = {}


def write_fcurve(owner, path, idx, pts, constant=False):
    ad = owner.animation_data or owner.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(f"{owner.name}_act")
    act = ad.action
    if hasattr(act, "fcurve_ensure_for_datablock"):
        fc = act.fcurve_ensure_for_datablock(owner, path, index=idx)
    else:
        fc = act.fcurves.find(path, index=idx) or act.fcurves.new(path, index=idx)
    pts = sorted(pts)
    n0 = len(fc.keyframe_points)
    fc.keyframe_points.add(len(pts))
    co = []
    for f, v in pts:
        co += [f, v]
    kp = fc.keyframe_points
    for i, (f, v) in enumerate(pts):
        k = kp[n0 + i]
        k.co = (f, v)
        k.interpolation = "CONSTANT" if constant else "LINEAR"
    fc.update()
    return fc


# ---------------------------------------------------------------------------- accessories
def _mat(name, col, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = col + (1,)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    return m


def _prim(kind, loc, scale, mat, name, rot=(0, 0, 0), **kw):
    getattr(bpy.ops.mesh, f"primitive_{kind}_add")(location=loc, rotation=rot, **kw)
    o = bpy.context.object
    o.scale = scale
    o.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def add_gasmask(ch):
    h = ch.bone("head")
    up = ch.bone("head", tail=True) - h
    fwd = Vector((0, -1, 0))
    rub = _mat("Mask rubber", (0.06, 0.065, 0.06), 0.55)
    lens = _mat("Mask lens", (0.02, 0.025, 0.03), 0.05, 0.3)
    can = _mat("Mask filter", (0.22, 0.24, 0.2), 0.4, 0.4)
    c = h + up * 0.55 + fwd * 0.085
    parts = [_prim("uv_sphere", c + Vector((0, 0, -0.02)), (0.075, 0.05, 0.085), rub, "Gas mask", segments=24, ring_count=12),
             _prim("cylinder", c + fwd * 0.045 + Vector((0, 0, -0.055)), (0.032, 0.032, 0.03), can, "Mask filter",
                   rot=(math.pi / 2, 0, 0), vertices=20)]
    for sx in (-1, 1):
        parts.append(_prim("cylinder", c + Vector((sx * 0.032, -0.042, 0.03)), (0.024, 0.024, 0.01), lens, "Mask lens",
                           rot=(math.pi / 2, 0, 0), vertices=20))
    for o in parts:
        M.attach(o, ch.rig, "head")
    ch.objects += parts
    return parts


def add_balaclava(ch, col):
    """Black knit mask over the whole head (built in the rest pose, facing -Y); comic eyes look out of two holes."""
    eyes = [o.matrix_world @ v.co for o in ch.parts.get("Eyes", []) for v in o.data.vertices]
    front = min(p.y for p in eyes)
    ez = sum(p.z for p in eyes) / len(eyes)
    cx = sum(p.x for p in eyes) / len(eyes)
    knit = _mat("Balaclava", col, 0.95)
    rx, ry, rz = 0.1, 0.118, 0.142
    c = Vector((cx, front - 0.012 + ry, ez + 0.035))
    parts = [_prim("uv_sphere", c, (rx, ry, rz), knit, "Balaclava", segments=28, ring_count=16),
             _prim("uv_sphere", Vector((cx, front + 0.045, ez - 0.075)), (0.085, 0.09, 0.1), knit, "Balaclava",
                   segments=28, ring_count=16),
             _prim("cylinder", Vector((cx, front + 0.1, ez - 0.17)), (0.072, 0.072, 0.07), knit, "Balaclava", vertices=20)]
    white = _mat("Mask eye white", (0.92, 0.9, 0.86), 0.4)
    black = _mat("Mask eye pupil", (0.02, 0.02, 0.02), 0.3)
    hole = _mat("Mask eye hole", (0.55, 0.4, 0.32), 0.8)
    for side in (-1, 1):
        ex = [p.x for p in eyes if (p.x - cx) * side > 0]
        x = sum(ex) / len(ex)
        y = front - 0.012
        parts.append(_prim("uv_sphere", Vector((x, y + 0.004, ez)), (0.024, 0.008, 0.016), hole, "Mask eye hole",
                           segments=16, ring_count=8))
        parts.append(_prim("uv_sphere", Vector((x, y - 0.002, ez)), (0.017, 0.006, 0.011), white, "Mask eye white",
                           segments=16, ring_count=8))
        parts.append(_prim("uv_sphere", Vector((x, y - 0.006, ez)), (0.007, 0.004, 0.007), black, "Mask eye pupil",
                           segments=12, ring_count=6))
    for o in parts:
        M.attach(o, ch.rig, "head")
    ch.objects += parts
    return parts


def add_backpack(ch, col):
    s3 = ch.bone("spine_03")
    m = _mat("Backpack", col, 0.7)
    o = _prim("cube", s3 + Vector((0, 0.16, -0.05)), (0.15, 0.08, 0.2), m, "Backpack")
    bev = o.modifiers.new("bevel", "BEVEL")
    bev.width = 0.04
    bev.segments = 3
    M.attach(o, ch.rig, "spine_03")
    ch.objects.append(o)
    return o


def add_prop(ch, kind):
    hr = ch.bone("hand_r", tail=True)
    if kind == "mug":
        o = _prim("cylinder", hr + Vector((0, -0.03, 0.02)), (0.04, 0.04, 0.05), _mat("Mug", (0.75, 0.2, 0.15), 0.3),
                  "Mug", vertices=24)
    else:  # chalk
        o = _prim("cylinder", hr + Vector((0, -0.02, 0.0)), (0.006, 0.006, 0.04), _mat("Chalk", (0.95, 0.95, 0.92), 0.9),
                  "Chalk", vertices=8)
    M.attach(o, ch.rig, "hand_r")
    ch.objects.append(o)
    return o


# ---------------------------------------------------------------------------- zombies
def zombify(ch, level=1.0, seed=0, bite=None):
    """Grey, bruised, blood-soaked skin, dead eyes, torn bloody clothes. level 0..1.
    bite: (bone, offset) to put one fresh bite wound somewhere (e.g. the soldier's wrist) without the rest."""
    r = random.Random(seed)
    body = ch.body
    teeth = ch.parts["Teeth"][0]
    eyes = ch.parts["Eyes"][0]
    mouth = M.bbox_center(teeth) + Vector((0, -0.035, -0.022))   # front of the lips
    ec, es = M.bbox_center(eyes), M.bbox_size(eyes)
    eyeL, eyeR = ec + Vector((es.x * 0.3, 0, 0)), ec - Vector((es.x * 0.3, 0, 0))
    hands = [ch.bone("hand_l", True), ch.bone("hand_r", True)]
    pts, _ = M.rest_positions(body)
    wounds = [(pts[r.randrange(len(pts))], r.uniform(0.025, 0.07)) for _ in range(int(9 * level))]
    neck = ch.bone("neck_01") + Vector((r.choice([-1, 1]) * 0.05, -0.02, 0.02))
    if level > 0.3:
        wounds.append((neck, 0.055))
    bite_pt = None
    if bite:
        bite_pt = ch.bone(bite[0]).lerp(ch.bone(bite[0], True), bite[2] if len(bite) > 2 else 0.5) + Vector(bite[1])

    def body_fn(p, n):
        b = 0.0
        if level > 0:
            d = (p - mouth).length
            b = M.smooth(0.045, 0.012, d)
            dz = mouth.z - p.z
            if 0 < dz < 0.32 and p.y < mouth.y + 0.07:
                stripe = (0.5 + 0.5 * math.sin(p.x * 140 + 3.1 * math.sin(p.x * 37))) ** 2
                b = max(b, M.smooth(0.075 + 0.03 * stripe, 0.0, abs(p.x - mouth.x)) * M.smooth(0.32 * stripe + 0.05, 0.0, dz))
            for w, rad in wounds:
                b = max(b, M.smooth(rad, rad * 0.4, (p - w).length))
            for h in hands:
                hd = (p - h).length
                b = max(b, 0.85 * M.smooth(0.14, 0.05, hd) * (0.5 + 0.5 * math.sin(p.z * 90 + p.x * 60)))
            b *= level
        g = level * max(M.smooth(0.04, 0.012, (p - eyeL).length), M.smooth(0.04, 0.012, (p - eyeR).length))
        bt = 0.0
        if bite_pt is not None:
            d = (p - bite_pt).length
            bt = M.smooth(0.11, 0.05, d) * (0.75 + 0.25 * math.sin(p.z * 160 + p.x * 90))
            g = max(g, 0.6 * M.smooth(0.17, 0.09, d))      # bruised ring around the bite
        return b, g, bt

    M.paint(body, "zblood", body_fn)

    def skin(nt, c):
        co = M.obj_coords(nt)
        if level > 0:
            c = M.mix(nt, c, (0.62, 0.6, 0.55), 0.85 * level, "SATURATION")
            c = M.mix(nt, c, (0.5, 0.54, 0.45), level, "MULTIPLY")
            bruise = M.noise_mask(nt, 5.0, 0.5, 0.78, 6.0, co)
            c = M.mix(nt, c, (0.25, 0.2, 0.28), M._scale(nt, bruise, 0.6 * level))
        return c

    def final(nt, bsdf, c):
        co = M.obj_coords(nt)
        a = M.attr(nt, "zblood")
        if level > 0:
            veins = M.noise_mask(nt, 9.0, 0.035, 0.0, 0, co, kind="edges")
            where = M.noise_mask(nt, 2.5, 0.45, 0.7, 4.0, co)
            vm = nt.nodes.new("ShaderNodeMath"); vm.operation = "MULTIPLY"
            nt.links.new(veins, vm.inputs[0]); nt.links.new(where, vm.inputs[1])
            c = M.mix(nt, c, (0.14, 0.1, 0.2), M._scale(nt, vm.outputs[0], 0.55 * level))
            spat = M.noise_mask(nt, 16.0, 0.6, 0.66, 10.0, co)
            c = M.mix(nt, c, (0.09, 0.005, 0.005), M._scale(nt, spat, level))
            c = M.mix(nt, c, (0.05, 0.025, 0.04), a[1])
        fresh = M.noise_mask(nt, 25.0, 0.3, 0.7, 4.0, co)
        blood = M.mix(nt, (0.14, 0.0, 0.0), (0.035, 0.0, 0.0), fresh)
        rough = M.float_input(nt, bsdf, "Roughness")
        nt.links.new(M.fmix(nt, rough, 0.12, a[0]), bsdf.inputs["Roughness"])
        sw = bsdf.inputs.get("Subsurface Weight")
        if sw is not None:
            ssw = M.float_input(nt, bsdf, "Subsurface Weight")
            nt.links.new(M.fmix(nt, ssw, 0.0, a[0]), sw)
        c = M.mix(nt, c, blood, a[0])
        fresh_red = M.mix(nt, (0.42, 0.015, 0.02), (0.16, 0.0, 0.0), fresh)
        c = M.mix(nt, c, fresh_red, a[2])
        rough2 = M.float_input(nt, bsdf, "Roughness")
        nt.links.new(M.fmix(nt, rough2, 0.08, a[2]), bsdf.inputs["Roughness"])
        return c

    M.recolor(body, skin)
    M.recolor_bsdf(body, final)
    if level > 0:
        for md in list(body.modifiers):  # keep skin under torn clothes (but keep the helper mask)
            if md.type == "MASK" and md.name.startswith("Delete."):
                body.modifiers.remove(md)
        for o in ch.parts.get("Eyes", []):
            M.recolor(o, lambda nt, c: M.mix(nt, c, (0.85, 0.82, 0.74), 0.9 * level))
        for o in ch.parts.get("Teeth", []):
            M.recolor(o, lambda nt, c: M.mix(nt, M.mix(nt, c, (0.7, 0.58, 0.38), 0.8, "MULTIPLY"), (0.2, 0.01, 0.01),
                                              0.35 * level))
        for o in ch.parts.get("Hair", []):
            M.tint(o, (0.55, 0.5, 0.45), 0.6 * level)
        for o in ch.parts.get("Clothes", []):
            _zombie_cloth(o, mouth, level, r)
    ch.zombie = level


def _scale(nt, sock, k):
    m = nt.nodes.new("ShaderNodeMath")
    m.operation = "MULTIPLY"
    m.inputs[1].default_value = k
    nt.links.new(sock, m.inputs[0])
    return m.outputs[0]


M._scale = _scale


def _zombie_cloth(o, mouth, level, r):
    splats = [(Vector((mouth.x + r.uniform(-0.25, 0.25), mouth.y + r.uniform(-0.1, 0.2), mouth.z - r.uniform(0.2, 1.1))),
               r.uniform(0.04, 0.12)) for _ in range(int(7 * level))]

    def fn(p, n):
        b = 0.0
        dz = mouth.z - p.z
        if 0.05 < dz < 0.6 and p.y < mouth.y + 0.12:
            wob = 0.5 + 0.5 * math.sin(p.x * 50 + math.sin(p.z * 30) * 3)
            b = M.smooth(0.14 + 0.06 * wob, 0.02, abs(p.x - mouth.x)) * M.smooth(0.45 + 0.15 * wob, 0.1, dz)
        for c, rad in splats:
            b = max(b, M.smooth(rad, rad * 0.3, (p - c).length))
        return b * level, 0.0, 0.0

    M.paint(o, "zblood", fn)

    def col(nt, bsdf, c):
        co = M.obj_coords(nt)
        a = M.attr(nt, "zblood")
        c = M.mix(nt, c, (0.55, 0.5, 0.42), 0.5 * level, "SATURATION")
        dirt = M.noise_mask(nt, 3.0, 0.38, 0.72, 8.0, co)
        c = M.mix(nt, c, (0.1, 0.075, 0.05), M._scale(nt, dirt, 0.85 * level))
        grime = M.noise_mask(nt, 12.0, 0.45, 0.8, 8.0, co)
        c = M.mix(nt, c, (0.16, 0.13, 0.1), M._scale(nt, grime, 0.6 * level))
        spat = M.noise_mask(nt, 9.0, 0.6, 0.66, 10.0, co)
        sp = nt.nodes.new("ShaderNodeMath"); sp.operation = "MAXIMUM"
        nt.links.new(M._scale(nt, spat, level), sp.inputs[0]); nt.links.new(a[0], sp.inputs[1])
        rough = M.float_input(nt, bsdf, "Roughness")
        nt.links.new(M.fmix(nt, rough, 0.25, sp.outputs[0]), bsdf.inputs["Roughness"])
        return M.mix(nt, c, (0.07, 0.003, 0.003), sp.outputs[0])

    M.recolor_bsdf(o, col)

    def holes(nt, shader):
        co = M.obj_coords(nt)
        h = M.noise_mask(nt, 6.0, 0.66, 0.62, 12.0, co)
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        f = nt.nodes.new("ShaderNodeMath")
        f.operation = "MAXIMUM"
        f.inputs[1].default_value = 1 - level
        nt.links.new(h, f.inputs[0])
        nt.links.new(f.outputs[0], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(shader, mx.inputs[2])
        return mx.outputs[0]

    M.surface_wrap(o, holes)


# ---------------------------------------------------------------------------- cartoon faces
def cartoon_face(ch):
    """Readable comic faces: solid dark bold brows, dark lashes, high-contrast eyes."""
    for o in ch.parts.get("Eyebrows", []) + ch.parts.get("Eyelashes", []):
        M.recolor_bsdf(o, lambda nt, bsdf, c: M.mix(nt, c, (0.025, 0.018, 0.015), 0.92))
    def eyes(nt, bsdf, c):
        bc = nt.nodes.new("ShaderNodeBrightContrast")
        bc.inputs["Contrast"].default_value = 0.55
        nt.links.new(c, bc.inputs["Color"])
        return bc.outputs[0]
    for o in ch.parts.get("Eyes", []):
        M.recolor_bsdf(o, eyes)


def comic_eyes(ch):
    """Flat comic eyes: white sclera with a big solid black pupil (from the iris of the eye texture)."""
    def eyes(nt, bsdf, c):
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(c, bw.inputs["Color"])
        r = nt.nodes.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value = 0.33
        r.inputs["From Max"].default_value = 0.4
        nt.links.new(bw.outputs[0], r.inputs["Value"])
        return M.mix(nt, (0.02, 0.02, 0.025), (0.97, 0.97, 0.95), r.outputs["Result"])
    for o in ch.parts.get("Eyes", []):
        M.recolor_bsdf(o, eyes)
    def bold(nt, bsdf, c):   # solid, opaque brows
        al = bsdf.inputs["Alpha"]
        if al.is_linked:
            src = al.links[0].from_socket
            m = nt.nodes.new("ShaderNodeMath")
            m.operation = "MULTIPLY"
            m.use_clamp = True
            m.inputs[1].default_value = 5.0
            nt.links.new(src, m.inputs[0])
            nt.links.new(m.outputs[0], al)
        return M.mix(nt, c, (0.035, 0.025, 0.02), 1.0)
    for o in ch.parts.get("Eyebrows", []) + ch.parts.get("Eyelashes", []):
        M.recolor_bsdf(o, bold)


# ---------------------------------------------------------------------------- spawn
CARTOON = {  # MakeHuman targets that push a realistic face towards a cartoon one
    "l-eye-scale-incr": 1.0, "r-eye-scale-incr": 1.0, "head-round": 0.4, "head-scale-vert-incr": 0.15,
    "nose-scale-horiz-decr": 0.6, "nose-scale-vert-decr": 0.5, "nose-scale-depth-decr": 0.6,
    "mouth-scale-horiz-decr": 0.3, "head-age-decr": 0.6,
}
STYLE = None   # set to CARTOON (before spawning) for the cartoon films


def _build(key, d, quality):
    hero = quality == "hero"
    clothes = list(d["clothes"].keys())
    body, rig, parts = M.build_human(
        key.capitalize(), gender=d["gender"], age=d["age"], height=d["height"], weight=d["weight"],
        muscle=d["muscle"], skin=d["skin"], skin_type="ENHANCED_SSS" if hero else "MAKESKIN",
        hair=d.get("hair"), brow=d.get("brow", "eyebrow001"), clothes=clothes, subdiv=1 if hero else 0, style=STYLE)
    ch = Character(key, d, body, rig, parts, quality)
    M.tint(body, d.get("skin_tint", WARM))
    for o in parts.get("Hair", []) + parts.get("Eyebrows", []):
        if d.get("hair_set"):          # light colours (grey) can't come from darkening: recolour
            M.set_color(o, d["hair_set"], keep=0.5)
        else:
            M.tint(o, d.get("hair_col", (0.1, 0.07, 0.05)))
    for asset, col in d["clothes"].items():
        if col is not None:
            for o in parts.get("by_asset", {}).get(asset, []):
                M.set_color(o, col)
    if d.get("gasmask"):
        ch.mask = add_gasmask(ch)
    if d.get("balaclava"):
        ch.mask = add_balaclava(ch, d["balaclava"])
    if d.get("backpack"):
        add_backpack(ch, d["backpack"])
    return ch


_count = {}


def spawn(key, zombie=0.0, quality="hero", name=None, seed=0, bite=None):
    d = CAST[key]
    n = _count[key] = _count.get(key, 0) + 1
    ch = _build(key, d, quality)
    if name or n > 1:
        _rename(ch, name or f"{key.capitalize()}{n}")
    if zombie or bite:
        zombify(ch, zombie, seed, bite)
    return ch


def spawn_extra(kind, i, zombie=0.0, quality="extra"):
    d = extra_def(kind, i)
    ch = _build(kind, d, quality)
    _rename(ch, f"{kind.capitalize()}{i}{'Z' if zombie else ''}")
    if zombie:
        zombify(ch, zombie, i)
    return ch


def _rename(ch, new):
    old = ch.body.name
    for o in ch.objects:
        o.name = o.name.replace(old, new, 1) if o.name.startswith(old) else new + "." + o.name
    ch.name = new
    ch.seed = zlib.crc32(new.encode()) % 97
