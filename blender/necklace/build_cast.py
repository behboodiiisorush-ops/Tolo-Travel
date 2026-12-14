"""Cast for «کی گردنبند رو برداشت؟»: «من», Mahsa, Arin, Kian, Mr Kazemi (people.py) + Mom (as in yalda)
-> cast_necklace.blend.        ../cast/bpy.sh build_cast.py"""
import os, sys
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "night_bus"))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import people   # noqa: E402

people._add("mom", "مامان", (0.45, 0.1, 0.14), (0.15, 0.13, 0.14), hair=("wavy", (0.16, 0.13, 0.12)), gender=0.0,
            height=0.42, weight=0.5, muscle=0.3, age=0.72, long_hair=True, shoes=(0.3, 0.22, 0.18))
bpy.ops.wm.read_factory_settings(use_empty=True)
CAST = (("me", "hero", "Me"), ("mahsa", "mahsa", "Mahsa"), ("arin", "glasses", "Arin"), ("kian", "red", "Kian"),
        ("kazemi", "teacher", "Kazemi"), ("mom", "mom", "Mom"))
for i, (who, key, name) in enumerate(CAST):
    ch = people.spawn(key, name=name)
    ch.rig["nb_who"], ch.rig["nb_key"], ch.rig["nb_seed"], ch.rig["nb_body"] = who, key, ch.seed, ch.body.name
    ch.rig.location = (i * 2.0, -20.0, 0)
    print("BUILT", who, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "cast_necklace.blend"))
print("SAVED cast_necklace.blend")
