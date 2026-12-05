"""«مدرسه‌ی گروگان‌ها» — REALISTIC cast (the user, 2026-12-05: «قسمت دو رو اینجوری بساز» = like the realistic Blender
test, real people instead of puppets). Same people, clothes and colours as hs_cast.py, but realistic MakeHuman humans
(SSS skin, real hair, real eyes, subdivided clothes) from blender/cast, so the same Mixamo blocking works unchanged.
The attackers wear knit balaclavas (a copy of the head, pushed out a little, knit material, one eye slit).
API like hs_cast: ch = spawn(key); ch.rig, ch.seed, ch.face_pose(f, t, st), ch.flush(); finish(ch, ...) is a no-op.
"""
import os, sys, types, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import cast  # noqa: E402
import anim  # noqa: E402
import mpfb_tools as M  # noqa: E402

YM, YF, MM = "young_caucasian_male", "young_caucasian_female", "middleage_caucasian_male"
BOOTS = "culturalibre_male_boots"
REAL = {
    "arian":   dict(gender=1.0, age=0.42, height=0.6, weight=0.45, skin=YM, hair="short02", hair_col=(0.06, 0.05, 0.04),
                    clothes={"elvs_crude_t-shirt_male": (0.95, 0.95, 0.9), "elvs_hooded_sweat_jacket1": (0.3, 0.55, 0.3),
                             "punkduck_male_classic_jeans": (0.18, 0.2, 0.3), BOOTS: (0.3, 0.2, 0.12)}),
    "daniel":  dict(gender=1.0, age=0.42, height=0.52, weight=0.52, skin=YM, hair="short04", hair_col=(0.3, 0.18, 0.09),
                    clothes={"elvs_hooded_sweat_jacket1": (0.85, 0.62, 0.12), "cortu_cargo_pants": (0.36, 0.36, 0.34),
                             "culturalibre_sneakers": (0.8, 0.16, 0.16)}),
    "sara":    dict(gender=0.0, age=0.4, height=0.45, weight=0.42, skin=YF, hair="bob02", hair_col=(0.05, 0.04, 0.035),
                    clothes={"mindfront_knitted_sweater_02": (0.12, 0.5, 0.55), "punkduck_female_tight_jeans": (0.14, 0.17, 0.3),
                             "culturalibre_sneakers": (0.92, 0.92, 0.9)}),
    "teacher": dict(gender=1.0, age=0.72, height=0.62, weight=0.58, skin=MM, hair="short01", hair_set=(0.32, 0.31, 0.3),
                    clothes={"elvs_male_shirt_tie_tucked1": (0.86, 0.86, 0.82), "elvs_male_trouser": (0.32, 0.24, 0.18),
                             "mindfront_shoes_oxford_male": (0.22, 0.12, 0.07), "frankyaye_glasses_library_male": None}),
    "s1":      dict(gender=0.0, age=0.4, height=0.42, weight=0.45, skin=YF, hair="ponytail01", hair_col=(0.1, 0.07, 0.05),
                    clothes={"mindfront_knitted_sweater_02": (0.9, 0.45, 0.16), "punkduck_female_tight_jeans": (0.2, 0.25, 0.45),
                             "culturalibre_sneakers": (0.92, 0.92, 0.9)}),
    "s2":      dict(gender=1.0, age=0.42, height=0.58, weight=0.55, skin=YM, hair="short02", hair_col=(0.05, 0.04, 0.04),
                    clothes={"elvs_male_shirt_untucked_bd1": (0.6, 0.62, 0.66), "punkduck_male_classic_jeans": (0.08, 0.08, 0.1),
                             "culturalibre_sneakers": (0.2, 0.2, 0.22)}),
    "s3":      dict(gender=0.0, age=0.4, height=0.44, weight=0.4, skin=YF, hair="bob01", hair_col=(0.3, 0.17, 0.09),
                    clothes={"mindfront_knitted_sweater_02": (0.45, 0.28, 0.6), "toigo_wool_pants": (0.45, 0.45, 0.48),
                             "culturalibre_sneakers": (0.92, 0.92, 0.9)}),
    "s4":      dict(gender=1.0, age=0.4, height=0.55, weight=0.6, skin=YM, hair="short04", hair_col=(0.04, 0.035, 0.03),
                    clothes={"elvs_crude_t-shirt_male": (0.75, 0.14, 0.14), "punkduck_male_classic_jeans": (0.2, 0.28, 0.5),
                             "culturalibre_sneakers": (0.92, 0.92, 0.9)}),
    "s5":      dict(gender=0.0, age=0.42, height=0.46, weight=0.45, skin=YF, hair="elvs_braid_bun", hair_col=(0.04, 0.035, 0.03),
                    clothes={"mindfront_knitted_sweater_02": (0.55, 0.75, 0.45), "toigo_wool_pants": (0.12, 0.14, 0.3),
                             "culturalibre_sneakers": (0.92, 0.92, 0.9)}),
    "leader":  dict(gender=1.0, age=0.6, height=0.74, weight=0.58, skin=MM, hair=None, mask=(0.035, 0.035, 0.04),
                    clothes={"male_elegantsuit01": (0.05, 0.05, 0.06), BOOTS: (0.04, 0.04, 0.04)}),
    "a1":      dict(gender=1.0, age=0.55, height=0.8, weight=0.85, skin=MM, hair=None, mask=(0.14, 0.14, 0.15),
                    clothes={"male_worksuit01": (0.24, 0.27, 0.17), BOOTS: (0.08, 0.07, 0.06)}),
    "a2":      dict(gender=1.0, age=0.45, height=0.66, weight=0.35, skin=MM, hair=None, mask=(0.06, 0.08, 0.18),
                    clothes={"elvs_crude_t-shirt_male": (0.06, 0.06, 0.07), "elvs_hooded_sweat_jacket1": (0.07, 0.07, 0.08),
                             "punkduck_male_classic_jeans": (0.32, 0.33, 0.35), "culturalibre_sneakers": (0.1, 0.1, 0.1)}),
}
for d in REAL.values():
    d.setdefault("muscle", 0.5)
    d.setdefault("skin_tint", cast.WARM)
    d.setdefault("brow", "eyebrow001")


def knit_mat(name, rgb):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*rgb, 1)
    bs.inputs["Roughness"].default_value = 0.95
    bs.inputs["Specular IOR Level"].default_value = 0.15
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "RINGS" if False else "BANDS"
    wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 260
    wv.inputs["Distortion"].default_value = 1.5
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


def balaclava(ch, rgb):
    """A knit ski mask: the head + upper neck of the body, pushed out 6 mm, with one eye slit."""
    body = ch.body
    o = body.copy()
    o.data = body.data.copy()
    o.name = f"{ch.name} balaclava"
    bpy.context.scene.collection.objects.link(o)
    if o.data.shape_keys:                       # keep the modelled shape (MakeHuman targets live in shape keys)
        for kb in o.data.shape_keys.key_blocks:
            if kb.name in anim.FACE_KEYS:
                kb.value = 0.0
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
            bpy.ops.object.shape_key_remove(all=True, apply_mix=True)
    gi = {g.name: g.index for g in o.vertex_groups}
    keep_g = [gi[n] for n in ("head", "neck_01") if n in gi]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    dl = bm.verts.layers.deform.active
    mw = o.matrix_world
    eg = [gi[n] for n in ("helper-l-eye", "helper-r-eye") if n in gi]
    ep = [mw @ v.co for v in bm.verts if dl and any(v[dl].get(g, 0.0) > 0.5 for g in eg)]
    ez = sum(p.z for p in ep) / len(ep)
    ey = min(p.y for p in ep)
    ex = max(abs(p.x) for p in ep)
    kill = []
    for v in bm.verts:
        w = sum(v[dl].get(g, 0.0) for g in keep_g) if dl else 0.0
        p = mw @ v.co
        slit = abs(p.z - ez) < 0.016 and abs(p.x) < ex + 0.012 and p.y < ey + 0.03
        hp = any(dl and v[dl].get(gi[n], 0.0) > 0.5 for n in ("HelperGeometry",) if n in gi)
        if w < 0.55 or slit or hp:
            kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    o.data.materials.clear()
    o.data.materials.append(knit_mat(f"{ch.name} knit", rgb))
    for mod in list(o.modifiers):
        if mod.type not in ("ARMATURE", "SUBSURF"):
            o.modifiers.remove(mod)
    dm = o.modifiers.new("puff", "DISPLACE")
    dm.strength = 0.011
    sm = o.modifiers.new("soften", "SMOOTH")
    sm.factor = 0.9
    sm.iterations = 12
    o.modifiers.move(len(o.modifiers) - 1, len(o.modifiers) - 2)
    dm.mid_level = 0.0
    so = o.modifiers.new("thick", "SOLIDIFY")
    so.thickness = 0.003
    ch.objects.append(o)
    # no eyebrows / lashes poking through, no hair
    for p in ch.objects:
        if p.type == "MESH" and any(k in p.name.lower() for k in ("eyebrow", "eyelash")):
            p.hide_render = True
    return o


def face_pose(self, f, t, st):
    fst = {"t": t, "seed": self.seed, "worry": 1.3 * st.get("worry", 0.0), "talking": st.get("talking", False),
           "scream": st.get("scream", 0.0), "smile": 0.0}
    sk = self.body.data.shape_keys
    for k, v in anim.face(fst).items():
        if k in self.keys:
            self._put(sk, f'key_blocks["{k}"].value', 0, f, max(0.0, min(1.0, v)))


def spawn(key, name=None):
    d = REAL[key]
    ch = cast._build(key, d, "hero")
    ch.face_pose = types.MethodType(face_pose, ch)
    ch.objects = [o for o in bpy.data.objects if o == ch.rig or o.parent == ch.rig or
                  any(m.type == "ARMATURE" and m.object == ch.rig for m in getattr(o, "modifiers", []))]
    if d.get("mask"):
        balaclava(ch, d["mask"])
    return ch


def finish(ch, **kw):
    pass
