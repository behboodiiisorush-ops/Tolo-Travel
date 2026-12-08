"""«آخرین صندلی»: build the cast once (night_bus style, people.py) -> cast_ls.blend.
me, mom, Kian, the soldier, 6 passengers + linked copies in other colours (the crowd at the bus).
    ../cast/bpy.sh build_cast_ls.py
"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "twelve", "ep1"))
sys.path.insert(0, os.path.join(HERE, "..", "night_bus"))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import people  # noqa: E402

MAIN = [("me", "hero", "Me"), ("mom", "mom", "Mom"), ("kian", "red", "Kian"), ("soldier", "soldier", "Soldier")] + \
       [(f"pax{i}", f"pax{i}", f"Pax{i}") for i in range(6)]
COPY_COL = [(0.3, 0.3, 0.33), (0.62, 0.5, 0.36), (0.75, 0.18, 0.2), (0.2, 0.3, 0.55), (0.42, 0.52, 0.3),
            (0.8, 0.6, 0.65), (0.35, 0.22, 0.15), (0.9, 0.88, 0.8)]
N_COPIES = 8


def tag(ch, who, key, seed):
    ch.rig["nb_who"], ch.rig["nb_key"], ch.rig["nb_seed"] = who, key, seed
    ch.rig["nb_body"] = ch.body.name


exec(open(os.path.join(HERE, "..", "twelve", "ep1", "build_cast_t1.py")).read().split("def objects_of")[1]
     .split("chars = {}")[0].join(["def objects_of", ""]), globals())

chars = {}
for i, (who, key, name) in enumerate(MAIN):
    ch = people.spawn(key, name=name)
    tag(ch, who, key, ch.seed)
    ch.rig.location = (i * 2.0, -40.0, 0)
    chars[who] = ch
    print("BUILT", who, flush=True)
bpy.context.view_layer.update()
for k in range(N_COPIES):
    src = chars[f"pax{k % 6}"].rig
    rig = copy_char(src, f"crowd{k}", COPY_COL[k])
    rig.location = (k * 2.0, -44.0, 0)
    print("COPIED", rig.name, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "cast_ls.blend"))
print("SAVED cast_ls.blend")
