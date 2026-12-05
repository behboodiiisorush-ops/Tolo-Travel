# exec'd by scene2r.py after the set and the cast are built: every toon material of the set becomes a realistic
# physically based one (same colour), the world becomes a real daylight sky (Poly Haven HDRI, CC0), Cycles gets
# enough bounces for indoor light. Uses the names the set gave its materials ("PP set <name>").
import bpy as _bpy
import math as _math
import props as _P


def _toon_rgb(m):
    for n in m.node_tree.nodes:
        if n.type == "BSDF_TOON":
            c = n.inputs["Color"].default_value
            return tuple(max(0.0, x) ** (1 / 2.2) for x in c[:3])
    return None


def _real(name, rgb):
    k = name.lower()
    if "glass" in k:
        return _P.glass(f"R {name}", (0.92, 0.95, 0.97), 0.03)
    if "floor" in k:
        m = _P.wood(f"R {name}", rgb, planks=True, rough=0.42, scale=1.0)
        return _P.grime(m, scale=3.0, dark=0.75, rough_var=0.15, bump=0.02)
    if any(w in k for w in ("wood", "door", "notice", "desk", "trunk")):
        return _P.wood(f"R {name}", rgb, planks=False, rough=0.45, scale=2.0)
    if "board" in k and "notice" not in k:
        m = _P.mat(f"R {name}", rgb, rough=0.88)
        return _P.grime(m, scale=6.0, dark=0.85, rough_var=0.05, bump=0.01)
    if any(w in k for w in ("car", "suv")) and "glass" not in k:
        m = _P.mat(f"R {name}", rgb, rough=0.25, metal=0.4)
        _P._bsdf(m).inputs["Coat Weight"].default_value = 0.8
        return m
    if any(w in k for w in ("metal", "locker", "fence", "rim", "handle", "gate", "trim")):
        m = _P.mat(f"R {name}", rgb, rough=0.38, metal=0.55 if "locker" not in k else 0.25)
        return _P.grime(m, scale=5.0, dark=0.8, rough_var=0.2, bump=0.01)
    if any(w in k for w in ("tyre", "asphalt", "street")):
        m = _P.mat(f"R {name}", rgb, rough=0.92)
        return _P.grime(m, scale=2.0, dark=0.7, rough_var=0.08, bump=0.06)
    if any(w in k for w in ("leaves", "bush", "tree")):
        m = _P.mat(f"R {name}", rgb, rough=0.75)
        return _P.grime(m, scale=12.0, dark=0.55, rough_var=0.1, bump=0.2)
    if any(w in k for w in ("chalk", "notebook", "clock face", "paper")):
        return _P.mat(f"R {name}", rgb, rough=0.7)
    # walls, ceiling, facade, sidewalk, planters ...: painted plaster / concrete with a little grime
    m = _P.mat(f"R {name}", rgb, rough=0.82)
    return _P.grime(m, scale=2.5, dark=0.85, rough_var=0.1, bump=0.015)


_swap = {}
for _m in list(_bpy.data.materials):
    if not _m.node_tree:
        continue
    _rgb = _toon_rgb(_m)
    if _rgb is None:
        continue
    _nm = _m.name[3:] if _m.name.startswith("PP ") else _m.name
    _nm = _nm[4:] if _nm.startswith("set ") else _nm
    _swap[_m] = _real(_nm, _rgb)
for _o in _bpy.data.objects:
    for _s in getattr(_o, "material_slots", []):
        if _s.material in _swap:
            _s.material = _swap[_s.material]
print("realify: swapped", len(_swap), "toon materials")

# the sky outside: a real partly cloudy day (keeps the sun lamp of the set for the hard light)
_w = _bpy.data.worlds.new("Real sky")
_bpy.context.scene.world = _w
_nt = _w.node_tree
_env = _nt.nodes.new("ShaderNodeTexEnvironment")
_env.image = _bpy.data.images.load(os.path.join(HERE, "sky_2k.hdr"))
_bg = next(n for n in _nt.nodes if n.type == "BACKGROUND")
_bg.inputs["Strength"].default_value = float(os.environ.get("SKY", "1.0"))
_nt.links.new(_env.outputs["Color"], _bg.inputs["Color"])
_sc = _bpy.context.scene
_sc.cycles.max_bounces = 6
_sc.cycles.diffuse_bounces = 3
_sc.cycles.glossy_bounces = 3
_sc.cycles.transmission_bounces = 6
_sc.view_settings.look = "AgX - Medium High Contrast"
_sc.render.use_freestyle = False
