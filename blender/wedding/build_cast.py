"""Cast for «سکه‌های عروس» (people.py machinery, as in «گردنبند» / «پول») -> cast_wedding.blend
    ../cast/bpy.sh build_cast.py
Same faces as the earlier films (me, Arin, Mahsa, Kian, Kazemi); party clothes for the wedding.
New: the bride (عروس, id CHR-BRIDE-01, no veil / no hijab, long dark hair, white dress), the groom (داماد, CHR-GROOM-01),
Mr Rezaei in this machinery (CHR-REZAEI-02: grey suit, grey hair; the realistic janitor version lives in cast/cast.py),
and varied guests (extras). Kazemi gets a striped prison outfit for the intro card only ("kazemi_jail")."""
import os, sys
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "night_bus"))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import people   # noqa: E402

K = people.K
SH_M, SH_F = "mindfront_shoes_oxford_male", "toigo_ballet_flats"


def outfit(key, **clothes):
    K.SHEET[key]["clothes"] = clothes


# party versions of the recurring people (same body/face settings, other clothes)
people._add("arin_w", "آرین", (0.1, 0.12, 0.3), (0.1, 0.12, 0.3), glasses=True, height=0.5)
outfit("arin_w", male_casualsuit03=(0.09, 0.11, 0.26), **{SH_M: (0.05, 0.04, 0.04)})
people._add("kian_w", "کیان", (0.7, 0.1, 0.14), (0.06, 0.06, 0.07), hair=("wavy", (0.14, 0.08, 0.06)), height=0.52)
outfit("kian_w", elvs_male_shirt_untucked_bd1=(0.62, 0.08, 0.12), mindfront_male_trousers_2=(0.05, 0.05, 0.06),
       **{SH_M: (0.05, 0.04, 0.04)})
people._add("mahsa_w", "مهسا", (0.55, 0.72, 0.92), (0.16, 0.16, 0.22), hair=("wavy", (0.05, 0.025, 0.015)), gender=0.0,
            height=0.45, weight=0.35, muscle=0.3, age=0.4, long_hair=True)
outfit("mahsa_w", toigo_halter_dress_midi=(0.5, 0.68, 0.9), **{SH_F: (0.85, 0.85, 0.9)})
people._add("me_w", "من", (0.23, 0.42, 0.85), (0.1, 0.13, 0.27))
outfit("me_w", elvs_male_shirt_tie_tucked1=(0.92, 0.92, 0.94), mindfront_male_trousers_1=(0.08, 0.08, 0.1),
       **{SH_M: (0.05, 0.04, 0.04)})
# new people
people._add("bride", "عروس", (1, 1, 1), (1, 1, 1), hair=("wavy", (0.07, 0.04, 0.025)), gender=0.0, height=0.46,
            weight=0.33, muscle=0.25, age=0.38, long_hair=True, skin=(0.68, 0.48, 0.38))
outfit("bride", toigo_camisole_dress_with_full_skirt=(0.97, 0.96, 0.94), toigo_gloves_long=(0.97, 0.96, 0.94),
       toigo_ballet_flats_with_bows=(0.96, 0.95, 0.93))
people._add("groom", "داماد", (0.03, 0.03, 0.04), (0.03, 0.03, 0.04), hair=("quiff", (0.04, 0.03, 0.03)), height=0.6,
            age=0.45, weight=0.45, skin=(0.58, 0.4, 0.3))
outfit("groom", male_elegantsuit01=(0.03, 0.03, 0.04), **{SH_M: (0.02, 0.02, 0.02)})
people._add("rezaei", "آقای رضایی", (0.32, 0.33, 0.36), (0.32, 0.33, 0.36), hair=("quiff", (0.55, 0.55, 0.56)),
            age=0.8, height=0.57, weight=0.66, muscle=0.35, skin=(0.6, 0.42, 0.32))
outfit("rezaei", male_casualsuit05=(0.33, 0.34, 0.37), **{SH_M: (0.12, 0.08, 0.05)})
people._add("kazemi_jail", "آقای کاظمی", (0.5, 0.33, 0.2), (0.5, 0.44, 0.34), hair=("quiff", (0.5, 0.5, 0.52)),
            glasses=True, age=0.75, height=0.62, shoes=(0.3, 0.17, 0.1))
outfit("kazemi_jail", mindfront_knitted_sweater_01=(0.9, 0.9, 0.88), mindfront_male_trousers_1=(0.85, 0.85, 0.82),
       culturalibre_sneakers=(0.9, 0.9, 0.9))
# guests: every one different (face settings, hair, clothes)
GUESTS = [
    ("g0", 1.0, 0.55, 0.62, 0.4, ("quiff", (0.04, 0.03, 0.03)), dict(male_casualsuit01=(0.25, 0.2, 0.15))),
    ("g1", 0.0, 0.5, 0.44, 0.45, ("wavy", (0.22, 0.12, 0.06)), dict(toigo_dress_with_tiered_skirt=(0.6, 0.1, 0.25))),
    ("g2", 1.0, 0.3, 0.55, 0.35, ("wavy", (0.03, 0.03, 0.03)), dict(namuhekam_male_polo_shirt=(0.15, 0.4, 0.3),
                                                                     mindfront_male_trousers_2=(0.2, 0.2, 0.22))),
    ("g3", 0.0, 0.65, 0.42, 0.6, ("wavy", (0.35, 0.3, 0.28)), dict(female_elegantsuit01=(0.12, 0.1, 0.2))),
    ("g4", 0.0, 0.32, 0.47, 0.3, ("wavy", (0.5, 0.3, 0.12)), dict(toigo_keyhole_neck_dress=(0.85, 0.65, 0.2))),
    ("g5", 1.0, 0.7, 0.58, 0.7, ("quiff", (0.62, 0.62, 0.62)), dict(male_casualsuit04=(0.15, 0.15, 0.17))),
    ("g6", 0.0, 0.45, 0.5, 0.4, ("wavy", (0.04, 0.03, 0.03)), dict(toigo_shift_dress=(0.1, 0.35, 0.4))),
    ("g7", 1.0, 0.4, 0.64, 0.5, ("quiff", (0.2, 0.12, 0.06)), dict(elvs_male_shirt_tie_tucked1=(0.7, 0.75, 0.85),
                                                                    mindfront_male_trousers_1=(0.15, 0.15, 0.2))),
]
for key, g, age, h, w, hair, cl in GUESTS:
    people._add(key, "مهمان", (0.5, 0.5, 0.5), (0.2, 0.2, 0.2), hair=hair, gender=g, age=age, height=h, weight=w,
                long_hair=(g == 0.0), skin=(0.55 + 0.03 * (age > 0.5), 0.38, 0.28))
    shoes = {SH_M: (0.05, 0.04, 0.04)} if g else {SH_F: (0.1, 0.08, 0.08)}
    outfit(key, **cl, **shoes)

bpy.ops.wm.read_factory_settings(use_empty=True)
ONLY = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
CAST = [("me", "me_w", "Me"), ("bride", "bride", "Bride"), ("groom", "groom", "Groom"), ("rezaei", "rezaei", "Rezaei"),
        ("arin", "arin_w", "Arin"), ("mahsa", "mahsa_w", "Mahsa"), ("kian", "kian_w", "Kian"),
        ("kazemi", "kazemi_jail", "Kazemi")] + [(k, k, k.upper()) for k, *_ in GUESTS]
for i, (who, key, name) in enumerate(CAST):
    if ONLY and who not in ONLY:
        continue
    ch = people.spawn(key, name=name)
    ch.rig["nb_who"], ch.rig["nb_key"], ch.rig["nb_seed"], ch.rig["nb_body"] = who, key, ch.seed, ch.body.name
    ch.rig.location = (i * 1.2, -20.0, 0)
    print("BUILT", who, flush=True)
out = "cast_test.blend" if ONLY else "cast_wedding.blend"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, out))
print("SAVED", out)
