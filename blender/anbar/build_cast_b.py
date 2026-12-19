"""«انبار آتش‌گرفته» v2: only «من» (hero) -> cast_b.blend. Head hidden later with a MASK modifier (POV)."""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "night_bus"))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import people  # noqa: E402

ch = people.spawn("hero", name="Me")
ch.rig["nb_who"], ch.rig["nb_key"], ch.rig["nb_seed"], ch.rig["nb_body"] = "me", "hero", ch.seed, ch.body.name
ch.rig.location = (0, -20.0, 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "cast_b.blend"))
print("SAVED cast_b.blend")
