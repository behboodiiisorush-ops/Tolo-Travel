"""«انبار آتش‌گرفته»: build the two actors once (night_bus style, people.py) -> cast_a.blend.
    ../cast/bpy.sh build_cast_a.py
Kian = "red" (inside the warehouse), Arian = "glasses" (outside, on the phone)."""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "night_bus"))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import people  # noqa: E402

for i, (who, key, name) in enumerate([("kian", "red", "Kian"), ("arian", "glasses", "Arian")]):
    ch = people.spawn(key, name=name)
    ch.rig["nb_who"], ch.rig["nb_key"], ch.rig["nb_seed"], ch.rig["nb_body"] = who, key, ch.seed, ch.body.name
    ch.rig.location = (i * 2.0, -20.0, 0)
    print("BUILT", who, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "cast_a.blend"))
print("SAVED cast_a.blend")
