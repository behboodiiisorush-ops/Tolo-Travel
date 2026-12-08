"""A full plane (the user, 2026-12-06: «میخوام هواپیما پر باشه»): a dozen different seated passengers (puppets with
their own faces, hair and clothes), each posed once from the sitting clip, finished (toon colours + outlines) and baked
into one static mesh, then copied (linked) into every free seat, turned a little; they sway and flinch in panic.
    import crowd; crowd.fill(seats, clip, panic_times)"""
import math, random
import bpy
from mathutils import Vector
import puppets as PP
import characters as C
import mocap

HAIR = ["messy", "wavy", "bob", "bun", "short"]
TOPS_M = ["elvs_male_shirt_untucked_bd1", "elvs_crude_t-shirt_male", "elvs_hooded_sweat_jacket1", "male_casualsuit02",
          "male_casualsuit04", "namuhekam_male_polo_shirt", "mindfront_knitted_sweater_01", "male_elegantsuit01"]
TOPS_F = ["mindfront_knitted_sweater_02", "female_casualsuit01", "female_elegantsuit01", "mindfront_cardigan_long_open_front",
          "toigo_fisherman_sweater", "janexx_old_female_sweater"]
PANTS_M = ["punkduck_male_classic_jeans", "elvs_male_trouser", "cortu_cargo_pants"]
PANTS_F = ["punkduck_female_tight_jeans", "toigo_wool_pants", "mindfront_female_trousers_1"]
COLS = [(0.85, 0.25, 0.2), (0.2, 0.45, 0.8), (0.95, 0.75, 0.2), (0.3, 0.6, 0.35), (0.55, 0.3, 0.6), (0.9, 0.5, 0.15),
        (0.2, 0.6, 0.65), (0.75, 0.75, 0.78), (0.3, 0.3, 0.34), (0.8, 0.45, 0.55), (0.45, 0.32, 0.2), (0.92, 0.9, 0.85)]
SKINS = [(0.93, 0.76, 0.62), (0.88, 0.67, 0.52), (0.8, 0.6, 0.45), (0.72, 0.52, 0.38), (0.94, 0.8, 0.68)]
HAIRC = [(0.05, 0.04, 0.04), (0.2, 0.12, 0.07), (0.36, 0.22, 0.1), (0.6, 0.58, 0.56), (0.1, 0.07, 0.05)]


def templates(n=12, seed=5):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        g = 1.0 if i % 2 == 0 else 0.0
        age = rnd.choice([0.45, 0.55, 0.65, 0.75, 0.85])
        tops, pants = (TOPS_M, PANTS_M) if g else (TOPS_F, PANTS_F)
        d = dict(fa=f"مسافر {i + 1}", gender=g, age=age, height=rnd.uniform(0.4, 0.7), weight=rnd.uniform(0.35, 0.75),
                 skin=rnd.choice(SKINS), hair=(rnd.choice(HAIR if not g else ["messy", "wavy", "short"]), rnd.choice(HAIRC)),
                 clothes={rnd.choice(tops): rnd.choice(COLS), rnd.choice(pants): rnd.choice(COLS[7:] + COLS[:2]),
                          "culturalibre_sneakers" if rnd.random() < 0.5 else "mindfront_shoes_oxford_male": rnd.choice(COLS[7:])})
        if g and age > 0.6 and rnd.random() < 0.5:
            d["moustache"] = True
        if age > 0.6 and rnd.random() < 0.4:
            d["glasses"] = (0.12, 0.1, 0.1)
        d["desc"] = d["fa"]
        key = f"pax{i + 1}"
        PP.CAST[key] = d
        C.SHEET["pp_" + key] = d
        out.append(key)
    return out


def _owned(rig):
    objs = []
    for o in bpy.data.objects:
        p, mine = o, False
        while p is not None:
            if p == rig:
                mine = True
                break
            p = p.parent
        if not mine and o.type == "MESH" and any(m.type == "ARMATURE" and m.object == rig for m in o.modifiers):
            mine = True
        if mine:
            objs.append(o)
    return objs


def bake(key, clip, src_from):
    ch = PP.spawn(key, name=key.capitalize())
    mocap.apply(ch, clip, start=1, length=2, offset=(0, 0, 0), facing=0.0, src_from=src_from)
    bpy.context.scene.frame_set(1)
    PP.finish(ch, outline=0.004, smile=0.12, look=(0.0, 6.0, 1.2))
    bpy.context.scene.frame_set(1)
    dg = bpy.context.evaluated_depsgraph_get()
    parts = []
    for o in _owned(ch.rig):
        if o.type != "MESH" or o.hide_render:
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
        no = bpy.data.objects.new(f"{key} part", me)
        bpy.context.scene.collection.objects.link(no)
        no.matrix_world = o.matrix_world.copy()
        parts.append(no)
    junk = _owned(ch.rig) + [ch.rig] + ([ch.look_target] if getattr(ch, "look_target", None) else [])
    for nm in {o.name for o in junk}:
        o = bpy.data.objects.get(nm)
        if o is not None:
            bpy.data.objects.remove(o, do_unlink=True)
    with bpy.context.temp_override(active_object=parts[0], selected_editable_objects=parts, selected_objects=parts):
        bpy.ops.object.join()
    t = parts[0]
    t.name = f"Passenger {key}"
    with bpy.context.temp_override(active_object=t, selected_editable_objects=[t], selected_objects=[t], object=t):
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return t


def fill(seats, clip, sway_keys, fps=24, end=180.0, seed=9):
    """seats: list of (x, y) pelvis spots; sway_keys: fn(t) -> amplitude in degrees (panic)."""
    rnd = random.Random(seed)
    keys = templates()
    tpl = [bake(k, clip, (i * 0.37) % 3.5) for i, k in enumerate(keys)]
    out = []
    for j, (x, y) in enumerate(seats):
        src = tpl[(j * 5 + j // 6) % len(tpl)]
        o = src if src.get("used") is None else src.copy()
        src["used"] = 1
        if o is not src:
            bpy.context.scene.collection.objects.link(o)
        o.location = (x, y, 0.0)
        base = rnd.uniform(-6, 6)
        ph = rnd.uniform(0, 6.28)
        t = 0.0
        while t < end:
            a = sway_keys(t)
            o.rotation_euler = (math.radians(a * 0.5 * math.sin(ph + t * 1.7)), math.radians(a * 0.4 * math.sin(ph * 2 + t * 1.3)),
                                math.radians(base + a * math.sin(ph + t * 0.9)))
            o.keyframe_insert("rotation_euler", frame=int(t * fps) + 1)
            t += 1.0 if a < 2.5 else 0.35
        out.append(o)
    return out
