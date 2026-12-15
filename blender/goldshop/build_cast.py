"""Cast for «کی انگشتر رو برداشت؟» (gold shop) -> cast_gold.blend        ../cast/bpy.sh build_cast.py
Same faces as the earlier films (people.py machinery): Mahsa (long sleeves: the ring goes up her sleeve), Mom,
Arin (glasses), Mr Kazemi, Mr Rezaei (the seller, CHR-REZAEI-02 as in «سکه‌های عروس», shop clothes).
New: the courier (پیک, CHR-COURIER-01: orange jacket, dark cap, no logo) and a woman customer
(خانمِ مشتری, CHR-LADY-01: dark green coat, no hijab)."""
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


people._add("mom", "مامان", (0.45, 0.1, 0.14), (0.15, 0.13, 0.14), hair=("wavy", (0.16, 0.13, 0.12)), gender=0.0,
            height=0.42, weight=0.5, muscle=0.3, age=0.72, long_hair=True, shoes=(0.3, 0.22, 0.18))
people._add("mahsa_g", "مهسا", (0.93, 0.78, 0.8), (0.16, 0.2, 0.32), hair=("wavy", (0.05, 0.025, 0.015)), gender=0.0,
            height=0.45, weight=0.35, muscle=0.3, age=0.4, long_hair=True, shoes=(0.95, 0.95, 0.95))
people._add("rezaei", "آقای رضایی", (0.32, 0.33, 0.36), (0.32, 0.33, 0.36), hair=("quiff", (0.55, 0.55, 0.56)),
            age=0.8, height=0.57, weight=0.66, muscle=0.35, skin=(0.6, 0.42, 0.32))
outfit("rezaei", elvs_male_shirt_tie_tucked1=(0.93, 0.93, 0.95), mindfront_male_trousers_1=(0.12, 0.12, 0.14),
       **{SH_M: (0.08, 0.05, 0.04)})
people._add("courier", "پیک", (0.92, 0.42, 0.08), (0.1, 0.1, 0.12), hair=("quiff", (0.03, 0.03, 0.03)), age=0.35,
            height=0.6, weight=0.45, muscle=0.55, shoes=(0.1, 0.1, 0.1), cap=True, skin=(0.62, 0.45, 0.33))
people._add("lady", "خانم مشتری", (0.12, 0.3, 0.22), (0.1, 0.1, 0.12), hair=("wavy", (0.32, 0.18, 0.08)), gender=0.0,
            height=0.5, weight=0.42, muscle=0.25, age=0.55, long_hair=True, shoes=(0.12, 0.08, 0.06),
            skin=(0.74, 0.56, 0.44))
bpy.ops.wm.read_factory_settings(use_empty=True)
ONLY = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
CAST = (("mahsa", "mahsa_g", "Mahsa"), ("mom", "mom", "Mom"), ("arin", "glasses", "Arin"),
        ("kazemi", "teacher", "Kazemi"), ("rezaei", "rezaei", "Rezaei"), ("courier", "courier", "Courier"),
        ("lady", "lady", "Lady"))
for i, (who, key, name) in enumerate(CAST):
    if ONLY and who not in ONLY:
        continue
    ch = people.spawn(key, name=name)
    ch.rig["nb_who"], ch.rig["nb_key"], ch.rig["nb_seed"], ch.rig["nb_body"] = who, key, ch.seed, ch.body.name
    ch.rig.location = (i * 1.2, -20.0, 0)
    print("BUILT", who, flush=True)
out = "cast_test.blend" if ONLY else "cast_gold.blend"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, out))
print("SAVED", out)
