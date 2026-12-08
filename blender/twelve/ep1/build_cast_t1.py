"""«۱۲ دقیقه»: build the cast once (night_bus style, people.py) -> cast_t1.blend (every part of the full film opens it, so nobody is
rebuilt per part). 12 real characters + linked copies of the 6 passengers in other colours = a full coach.
    ../cast/bpy.sh build_cast.py            (~1 h)
Each rig carries custom props: nb_who (role), nb_key (sheet key), nb_seed.
"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "night_bus"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "cast"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import people  # noqa: E402

MAIN = [("me", "hero", "Me"), ("arian", "glasses", "Arian"), ("mahsa", "mahsa", "Mahsa"), ("kazemi", "teacher", "Kazemi")] + \
       [(f"pax{i}", f"pax{i}", f"Pax{i}") for i in range(6)]
COPY_COL = [(0.3, 0.3, 0.33), (0.62, 0.5, 0.36), (0.75, 0.18, 0.2), (0.2, 0.3, 0.55), (0.42, 0.52, 0.3),
            (0.8, 0.6, 0.65), (0.35, 0.22, 0.15), (0.9, 0.88, 0.8), (0.18, 0.42, 0.42), (0.55, 0.55, 0.6),
            (0.85, 0.5, 0.15), (0.12, 0.12, 0.14), (0.5, 0.15, 0.4), (0.25, 0.5, 0.75)]
N_COPIES = 8                  # 6 passengers + 14 copies = 20 in the seats, + Kian + Mahsa + Arian + me + driver = 25


def tag(ch, who, key, seed):
    ch.rig["nb_who"], ch.rig["nb_key"], ch.rig["nb_seed"] = who, key, seed
    ch.rig["nb_body"] = ch.body.name


def objects_of(rig):
    return [o for o in bpy.data.objects if o == rig or o.parent == rig or (o.parent and o.parent.parent == rig)]


def copy_char(src_rig, who, col):
    bpy.ops.object.select_all(action="DESELECT")
    objs = objects_of(src_rig)
    for o in objs:
        o.hide_set(False)
        o.hide_viewport = False
        o.select_set(True)
    bpy.context.view_layer.objects.active = src_rig
    bpy.ops.object.duplicate(linked=True)
    new = list(bpy.context.selected_objects)
    rig = next(o for o in new if o.type == "ARMATURE")
    for o in new:
        o.name = o.name.replace(src_rig.name, who.capitalize()).split(".")[0] + "_" + who
        if "sweater" in o.name.lower():
            for ms in o.material_slots:
                if ms.material:
                    m = ms.material.copy()
                    ms.link = "OBJECT"
                    ms.material = m
                    for n in m.node_tree.nodes:
                        if n.type == "MIX" and n.blend_type == "MULTIPLY" and n.data_type == "RGBA":
                            n.inputs[6].default_value = people.P.lin(col) + (1,)
    body = next(o for o in new if o.type == "MESH" and o.data.shape_keys is not None and
                any(m.type == "ARMATURE" for m in o.modifiers) and o.data.name == bpy.data.objects[src_rig["nb_body"]].data.name)
    rig["nb_who"], rig["nb_key"], rig["nb_seed"], rig["nb_body"] = who, src_rig["nb_key"], hash(who) % 97, body.name
    # keep eyes / hair / brows of the copy hidden-state as the source (eyelashes stay hidden)
    return rig


chars = {}
for i, (who, key, name) in enumerate(MAIN):
    ch = people.spawn(key, name=name)
    tag(ch, who, key, ch.seed)
    ch.rig.location = (i * 2.0, -20.0, 0)              # parked out of the way; parts place them
    chars[who] = ch
    print("BUILT", who, flush=True)
bpy.context.view_layer.update()
for k in range(N_COPIES):
    src = chars[f"pax{k % 6}"].rig
    rig = copy_char(src, f"crowd{k}", COPY_COL[k])
    rig.location = (k * 2.0, -24.0, 0)
    print("COPIED", rig.name, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "cast_t1.blend"))
print("SAVED cast_t1.blend")
