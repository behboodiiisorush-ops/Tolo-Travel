"""Cast of «ایست بازرسی» -> cast_cp.blend (same characters/look as «اتوبوس شب»).
    ../cast/bpy.sh build_cast.py
"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import people  # noqa: E402

people._add("elder", "مسافر", (0.42, 0.36, 0.3), (0.2, 0.18, 0.16), hair=("quiff", (0.62, 0.62, 0.64)), age=0.8,
            height=0.55, weight=0.6, shoes=(0.2, 0.13, 0.08))
MAIN = [("me", "hero", "Me"), ("arian", "glasses", "Arian"), ("kian", "red", "Kian"), ("driver", "driver", "Driver"),
        ("pax", "elder", "Passenger"), ("officer", "officer", "Officer"), ("officer2", "officer", "Officer2")]
for i, (who, key, name) in enumerate(MAIN):
    ch = people.spawn(key, name=name)
    ch.rig["nb_who"], ch.rig["nb_key"], ch.rig["nb_seed"] = who, key, ch.seed
    ch.rig["nb_body"] = ch.body.name
    ch.rig.location = (i * 2.0, -20.0, 0)
    print("BUILT", who, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "cast_cp.blend"))
print("SAVED cast_cp.blend")
