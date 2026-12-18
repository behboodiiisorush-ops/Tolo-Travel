"""«یکی دروغ می‌گه»: the cast once -> cast_liar.blend, using the «اتوبوس شب» characters (night_bus/people.py):
me (hero, the detective, POV), Arian (glasses, Kian's room-mate), Mahsa, Kian (red, the victim),
Mr Rezaei the night guard (= the bus driver), my partner (= the officer: dark clothes and cap, no badge).
    ../cast/bpy.sh build_cast_liar.py
"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "night_bus"))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import people  # noqa: E402

MAIN = [("me", "hero", "Me"), ("arian", "glasses", "Arian"), ("mahsa", "mahsa", "Mahsa"), ("kian", "red", "Kian"),
        ("rezaei", "driver", "Rezaei"), ("partner", "officer", "Partner")]
for i, (who, key, name) in enumerate(MAIN):
    ch = people.spawn(key, name=name)
    ch.rig["nb_who"], ch.rig["nb_key"], ch.rig["nb_seed"] = who, key, ch.seed
    ch.rig["nb_body"] = ch.body.name
    ch.rig.location = (i * 2.0, -60.0, 0)
    print("BUILT", who, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "cast_liar.blend"))
print("SAVED cast_liar.blend")
