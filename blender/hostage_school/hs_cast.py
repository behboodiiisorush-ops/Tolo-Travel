"""«مدرسه‌ی گروگان‌ها» (THE HOSTAGE SCHOOL) — the series cast, built on the «واگن آخر» puppets (blender/puppets):
MakeHuman body + rig (every Mixamo clip works), cartoon head with face rig, toon colours, ink outlines.
Import this before spawning:  import hs_cast as HC;  ch = HC.spawn("arian")
Fixed for every episode (see BIBLE.md): faces, heights, clothes and colours never change.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("puppets", "cast", "studio"):
    sys.path.insert(0, os.path.join(HERE, "..", p))
import puppets as PP          # noqa: E402
import characters as C        # noqa: E402

BLACK = (0.06, 0.06, 0.07)
CAST = {
    # the students and the teacher
    "arian":   dict(fa="آرین", desc="17, dark messy hair, white tee, green hoodie, dark jeans, boots — the hero",
                    **{k: v for k, v in PP.CAST["arian"].items() if k not in ("fa", "desc")}),
    "daniel":  dict(fa="دانیال", desc="17, wavy brown hair, mustard hoodie, grey cargo pants, red sneakers — the joker",
                    gender=1.0, age=0.42, height=0.52, weight=0.52, skin=(0.9, 0.72, 0.58), hair=("messy", (0.36, 0.21, 0.1)),
                    clothes={"elvs_hooded_sweat_jacket1": (0.96, 0.74, 0.14), "cortu_cargo_pants": (0.36, 0.36, 0.34),
                             "culturalibre_sneakers": (0.86, 0.18, 0.18)}),
    "sara":    dict(fa="سارا", desc="16, black bob, teal sweater, dark jeans, white sneakers — calm and brave",
                    gender=0.0, age=0.4, height=0.45, weight=0.42, skin=(0.9, 0.7, 0.58), hair=("bob", (0.08, 0.06, 0.05)),
                    clothes={"mindfront_knitted_sweater_02": (0.12, 0.58, 0.62), "punkduck_female_tight_jeans": (0.14, 0.17, 0.3),
                             "culturalibre_sneakers": (0.94, 0.94, 0.92)}),
    "teacher": dict(fa="آقای معلم (آقای وِبر)", desc="45, short dark-grey hair, glasses, white shirt and tie, brown trousers",
                    gender=1.0, age=0.72, height=0.62, weight=0.58, skin=(0.86, 0.66, 0.52), hair=("short", (0.26, 0.25, 0.25)),
                    glasses=(0.15, 0.12, 0.1),
                    clothes={"elvs_male_shirt_tie_tucked1": (0.86, 0.86, 0.82), "elvs_male_trouser": (0.36, 0.27, 0.2),
                             "mindfront_shoes_oxford_male": (0.25, 0.14, 0.08)}),
    # classmates (extras, always the same)
    "s1":      dict(fa="همکلاسی ۱ (نیلا)", desc="girl, dark bun, orange sweater, jeans",
                    gender=0.0, age=0.4, height=0.42, weight=0.45, skin=(0.92, 0.74, 0.6), hair=("bun", (0.12, 0.08, 0.06)),
                    clothes={"mindfront_knitted_sweater_02": (0.95, 0.5, 0.18), "punkduck_female_tight_jeans": (0.2, 0.25, 0.45),
                             "culturalibre_sneakers": (0.94, 0.94, 0.92)}),
    "s2":      dict(fa="همکلاسی ۲ (رامین)", desc="boy, short black hair, grey shirt, black jeans",
                    gender=1.0, age=0.42, height=0.58, weight=0.55, skin=(0.82, 0.62, 0.48), hair=("short", (0.06, 0.05, 0.05)),
                    clothes={"elvs_male_shirt_untucked_bd1": (0.6, 0.62, 0.66), "punkduck_male_classic_jeans": (0.08, 0.08, 0.1),
                             "culturalibre_sneakers": (0.2, 0.2, 0.22)}),
    "s3":      dict(fa="همکلاسی ۳ (لیلی)", desc="girl, brown bob, purple sweater, grey trousers",
                    gender=0.0, age=0.4, height=0.44, weight=0.4, skin=(0.88, 0.68, 0.55), hair=("bob", (0.32, 0.18, 0.1)),
                    clothes={"mindfront_knitted_sweater_02": (0.5, 0.3, 0.65), "toigo_wool_pants": (0.45, 0.45, 0.48),
                             "culturalibre_sneakers": (0.94, 0.94, 0.92)}),
    "s4":      dict(fa="همکلاسی ۴ (بهراد)", desc="boy, messy black hair, red tee, jeans",
                    gender=1.0, age=0.4, height=0.55, weight=0.6, skin=(0.86, 0.66, 0.5), hair=("messy", (0.05, 0.04, 0.04)),
                    clothes={"elvs_crude_t-shirt_male": (0.82, 0.15, 0.15), "punkduck_male_classic_jeans": (0.2, 0.28, 0.5),
                             "culturalibre_sneakers": (0.94, 0.94, 0.92)}),
    "s5":      dict(fa="همکلاسی ۵ (مهتاب)", desc="girl, black bun, light green sweater, navy trousers",
                    gender=0.0, age=0.42, height=0.46, weight=0.45, skin=(0.9, 0.72, 0.58), hair=("bun", (0.05, 0.04, 0.04)),
                    clothes={"mindfront_knitted_sweater_02": (0.6, 0.82, 0.5), "toigo_wool_pants": (0.12, 0.14, 0.3),
                             "culturalibre_sneakers": (0.94, 0.94, 0.92)}),
    # Arian's father (ep3): came alone, no mask
    "father":  dict(fa="پدر آرین", desc="~47, short black hair going grey, moustache, dark grey suit and coat, boots — calm, hard",
                    gender=1.0, age=0.74, height=0.68, weight=0.56, skin=(0.84, 0.63, 0.48), hair=("short", (0.14, 0.13, 0.12)),
                    moustache=True,
                    clothes={"male_casualsuit02": (0.17, 0.18, 0.21), "culturalibre_male_boots": (0.1, 0.08, 0.06)}),
    # the seven attackers: knit masks (eyes only), gloves; each one different
    "leader":  dict(fa="رهبر", desc="40, tall, black suit, black mask — calm, clever, deep voice",
                    gender=1.0, age=0.6, height=0.74, weight=0.58, skin=BLACK, hair=None, mask=BLACK,
                    clothes={"male_elegantsuit01": (0.05, 0.05, 0.06), "culturalibre_male_boots": (0.04, 0.04, 0.04)}),
    "a1":      dict(fa="مهاجم ۱ (غول)", desc="huge, charcoal mask, olive work suit",
                    gender=1.0, age=0.55, height=0.8, weight=0.85, skin=BLACK, hair=None, mask=(0.2, 0.2, 0.21),
                    clothes={"male_worksuit01": (0.24, 0.27, 0.17), "culturalibre_male_boots": (0.08, 0.07, 0.06)}),
    "a2":      dict(fa="مهاجم ۲ (لاغر)", desc="thin, navy mask, black hoodie, grey jeans",
                    gender=1.0, age=0.45, height=0.66, weight=0.35, skin=BLACK, hair=None, mask=(0.08, 0.1, 0.22),
                    clothes={"elvs_crude_t-shirt_male": (0.06, 0.06, 0.07), "elvs_hooded_sweat_jacket1": (0.07, 0.07, 0.08),
                             "punkduck_male_classic_jeans": (0.32, 0.33, 0.35), "culturalibre_sneakers": (0.1, 0.1, 0.1)}),
    "a3":      dict(fa="مهاجم ۳ (سرباز)", desc="camo tee, cargo pants, olive mask",
                    gender=1.0, age=0.5, height=0.7, weight=0.62, skin=BLACK, hair=None, mask=(0.22, 0.25, 0.14),
                    clothes={"drednicolson_short-tail_camo_tee": (0.34, 0.36, 0.24), "cortu_cargo_pants": (0.2, 0.2, 0.16),
                             "culturalibre_male_boots": (0.07, 0.06, 0.05)}),
    "a4":      dict(fa="مهاجم ۴ (راننده)", desc="brown mask, grey casual suit",
                    gender=1.0, age=0.55, height=0.64, weight=0.6, skin=BLACK, hair=None, mask=(0.3, 0.18, 0.1),
                    clothes={"male_casualsuit04": (0.38, 0.38, 0.4), "culturalibre_male_boots": (0.08, 0.06, 0.05)}),
    "a5":      dict(fa="مهاجم ۵ (کوتاه)", desc="short and stocky, black mask, dark red hoodie, black jeans",
                    gender=1.0, age=0.5, height=0.5, weight=0.72, skin=BLACK, hair=None, mask=BLACK,
                    clothes={"elvs_crude_t-shirt_male": (0.06, 0.06, 0.07), "elvs_hooded_sweat_jacket1": (0.36, 0.06, 0.07),
                             "punkduck_male_classic_jeans": (0.07, 0.07, 0.08), "culturalibre_male_boots": (0.05, 0.05, 0.05)}),
    "a6":      dict(fa="مهاجم ۶ (جوان)", desc="young, grey mask, navy work suit",
                    gender=1.0, age=0.38, height=0.62, weight=0.45, skin=BLACK, hair=None, mask=(0.42, 0.42, 0.44),
                    clothes={"male_worksuit01": (0.1, 0.13, 0.26), "culturalibre_sneakers": (0.12, 0.12, 0.12)}),
    # «پرواز بی‌بازگشت» (flight special, 2026-12-06): the two young hijackers, the crew
    "kaveh":   dict(fa="کاوه", desc="~20, thin, nervous, wavy brown hair, grey-blue hoodie, light jeans, white sneakers",
                    gender=1.0, age=0.47, height=0.6, weight=0.38, skin=(0.9, 0.7, 0.55), hair=("wavy", (0.3, 0.18, 0.09)),
                    clothes={"elvs_hooded_sweat_jacket1": (0.42, 0.5, 0.6), "punkduck_male_classic_jeans": (0.45, 0.55, 0.72),
                             "culturalibre_sneakers": (0.94, 0.94, 0.92)}),
    "bardia":  dict(fa="بردیا", desc="~22, the one in charge, short black hair, dark navy shirt, black jeans, boots",
                    gender=1.0, age=0.5, height=0.66, weight=0.55, skin=(0.84, 0.63, 0.48), hair=("short", (0.05, 0.04, 0.04)),
                    clothes={"elvs_male_shirt_untucked_bd1": (0.12, 0.16, 0.3), "punkduck_male_classic_jeans": (0.07, 0.07, 0.08),
                             "culturalibre_male_boots": (0.2, 0.12, 0.07)}),
    "attendant": dict(fa="مهماندار", desc="~28, dark bun, navy uniform jacket and skirt-suit, flats — no headscarf",
                    gender=0.0, age=0.52, height=0.5, weight=0.42, skin=(0.92, 0.74, 0.6), hair=("bun", (0.1, 0.06, 0.05)),
                    clothes={"female_elegantsuit01": (0.1, 0.16, 0.38), "toigo_flats": (0.08, 0.08, 0.1)}),
    "captain": dict(fa="خلبان", desc="~50, grey short hair, moustache, white shirt and tie, navy trousers",
                    gender=1.0, age=0.78, height=0.62, weight=0.6, skin=(0.86, 0.66, 0.5), hair=("short", (0.55, 0.54, 0.52)),
                    moustache=True,
                    clothes={"elvs_male_shirt_tie_tucked1": (0.95, 0.95, 0.95), "elvs_male_trouser": (0.08, 0.1, 0.22),
                             "mindfront_shoes_oxford_male": (0.06, 0.05, 0.05)}),
}
for k, d in CAST.items():
    PP.CAST["hs_" + k] = d
    C.SHEET["pp_hs_" + k] = d


MASK_SKIN = (0.84, 0.64, 0.5)          # the skin seen through the eye and mouth openings of the knit masks


def _blob(name, loc, scale, mat, rig):
    import bpy
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=12, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    C._sel([o], o)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    C._bind(o, rig, "head")
    return o


def spawn(key, name=None):
    ch = PP.spawn("hs_" + key, name=name or key.capitalize())
    d = CAST[key]
    if d.get("mask"):                       # balaclava: an eye opening and a mouth opening show the skin
        from mathutils import Vector
        hc, R = ch.head_center, 0.13
        m = PP.toon_mat(f"{ch.name} mask skin", MASK_SKIN, 0.2)
        eye = _blob(f"{ch.name} mask eyes", hc + Vector((0, -R * 0.83, R * 0.03)), (R * 0.66, R * 0.12, R * 0.2), m, ch.rig)
        mouth = _blob(f"{ch.name} mask mouth", hc + Vector((0, -R * 0.9, -R * 0.42)), (R * 0.2, R * 0.08, R * 0.1), m, ch.rig)
        ch.objects += [eye, mouth]
        ch.mask_parts = [eye, mouth]
    return ch


finish = PP.finish
