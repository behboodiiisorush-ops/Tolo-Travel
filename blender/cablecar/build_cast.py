"""Cast for «آخرین تله‌کابین» -> cast_cable.blend        ../cast/bpy.sh build_cast.py [--only arin,...]
Same faces as the earlier films (people.py machinery), in winter clothes for the Swiss trip:
  me     (CHR-ME, «من», POV: only the hands / sleeves are seen) — grey hooded jacket, dark trousers, boots
  arin   (CHR-ARIN, glasses) — navy hooded jacket, jeans, boots
  mahsa  (CHR-MAHSA) — knitted Nordic sweater (cream / red), dark jeans, ankle boots, long hair (no hijab)
  kian   (CHR-KIAN) — green fisherman sweater, cargo trousers, boots"""
import os, sys
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "night_bus"))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import people   # noqa: E402

K = people.K
HOOD, JEANS, TR = "elvs_hooded_sweat_jacket1", "punkduck_male_classic_jeans", "mindfront_male_trousers_1"
BOOT_M, BOOT_F = "culturalibre_male_boots", "toigo_ankle_boots_female"


def outfit(key, **clothes):
    K.SHEET[key] = dict(K.SHEET[key])
    K.SHEET[key]["clothes"] = clothes


people._add("me_w", "من", (0.4, 0.42, 0.45), (0.12, 0.12, 0.14))
outfit("me_w", **{HOOD: (0.36, 0.38, 0.41), TR: (0.1, 0.1, 0.12), BOOT_M: (0.2, 0.13, 0.08)})
people._add("arin_w", "آرین", (0.1, 0.13, 0.3), (0.2, 0.25, 0.4), glasses=True, height=0.5)
outfit("arin_w", **{HOOD: (0.08, 0.11, 0.28), JEANS: (0.16, 0.22, 0.36), BOOT_M: (0.12, 0.08, 0.05)})
people._add("mahsa_w", "مهسا", (0.9, 0.86, 0.8), (0.1, 0.1, 0.14), hair=("wavy", (0.05, 0.025, 0.015)), gender=0.0,
            height=0.45, weight=0.35, muscle=0.3, age=0.4, long_hair=True)
outfit("mahsa_w", mindfront_lusekofta=(0.88, 0.84, 0.78), punkduck_female_tight_jeans=(0.08, 0.08, 0.12),
       **{BOOT_F: (0.3, 0.18, 0.1)})
people._add("kian_w", "کیان", (0.16, 0.3, 0.2), (0.28, 0.26, 0.2), hair=("wavy", (0.14, 0.08, 0.06)), height=0.52)
outfit("kian_w", toigo_fisherman_sweater=(0.17, 0.32, 0.22), cortu_cargo_pants=(0.3, 0.28, 0.22),
       **{BOOT_M: (0.15, 0.1, 0.06)})

bpy.ops.wm.read_factory_settings(use_empty=True)
ONLY = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
CAST = (("me", "me_w", "Me"), ("arin", "arin_w", "Arin"), ("mahsa", "mahsa_w", "Mahsa"), ("kian", "kian_w", "Kian"))
for i, (who, key, name) in enumerate(CAST):
    if ONLY and who not in ONLY:
        continue
    ch = people.spawn(key, name=name)
    ch.rig["nb_who"], ch.rig["nb_key"], ch.rig["nb_seed"], ch.rig["nb_body"] = who, key, ch.seed, ch.body.name
    ch.rig.location = (i * 1.2, -20.0, 0)
    print("BUILT", who, flush=True)
out = "cast_test.blend" if ONLY else "cast_cable.blend"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, out))
print("SAVED", out)
