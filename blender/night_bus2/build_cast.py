"""Cast for «اتوبوس شب ۲»: only «من» and Mahsa (same looks as part 1, people.py) -> cast_bus2.blend.
    ../cast/bpy.sh build_cast.py"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
NB = os.path.join(HERE, "..", "night_bus")
sys.path.insert(0, NB)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import people  # noqa: E402

for i, (who, key, name) in enumerate((("me", "hero", "Me"), ("mahsa", "mahsa", "Mahsa"))):
    ch = people.spawn(key, name=name)
    ch.rig["nb_who"], ch.rig["nb_key"], ch.rig["nb_seed"], ch.rig["nb_body"] = who, key, ch.seed, ch.body.name
    ch.rig.location = (i * 2.0, -20.0, 0)
    print("BUILT", who, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "cast_bus2.blend"))
print("SAVED cast_bus2.blend")
