"""«ستاره‌های کوچه» — original anime-style football cast (own designs; nothing copied from any existing show).
Built on pahlevan_people (same rig and animate() interface, Mixamo-ready), with anime eyes, spiky hair,
football kits with numbers, socks, cleats, keeper gloves — and three ages (the kids grow up during the series):

    import football_people as FP
    arman = FP.spawn("arman", age="kid")      # "kid" (12), "teen" (16), "adult" (22)
"""
import bpy, math, os
from mathutils import Vector
import pahlevan_people as PP
from toon_people import blob, bone_parent, _mat
import props as P

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")

RED, WHITE, NAVY = (0.78, 0.08, 0.1), (0.95, 0.95, 0.93), (0.1, 0.14, 0.32)
BASE = dict(belly=0.0, beard=None, moustache=None, belt=WHITE, wristband=False, bare_arms=True, top="shirt",
            pants="shorts", shoes=(0.06, 0.06, 0.07), brows="thin", nose=0.75)

LOOKS = {
    # آرمان — the hero: spiky black hair with a big forelock, fiery brown eyes, red kit No. 10
    "arman": dict(BASE, name="Arman", h=1.45, skin=(0.93, 0.76, 0.62), chest=(0.95, 0.95), arm=0.85, leg=0.85,
                  shoulder=0.92, leg_len=0.95, head=1.42, neck=1.0,
                  hair=(0.07, 0.05, 0.05), hair_style="spiky", spikes="hero",
                  top_rgb=RED, trim=WHITE, pants_rgb=WHITE, socks=RED, number="۱۰",
                  eyes=dict(size=1.55, lids=0.0, look=0.0, iris=(0.45, 0.22, 0.08))),
    # امید — best friend and playmaker: soft brown hair with a side fringe, calm green eyes, red kit No. 7
    "omid": dict(BASE, name="Omid", h=1.4, skin=(0.95, 0.8, 0.68), chest=(0.9, 0.92), arm=0.8, leg=0.8,
                 shoulder=0.88, leg_len=0.95, head=1.4, neck=1.0,
                 hair=(0.36, 0.22, 0.12), hair_style="spiky", spikes="soft",
                 top_rgb=RED, trim=WHITE, pants_rgb=WHITE, socks=RED, number="۷",
                 eyes=dict(size=1.5, lids=0.15, look=0.0, iris=(0.2, 0.45, 0.25))),
    # رضا — the rival goalkeeper: tall, sharp swept-back hair, cold grey-blue eyes, dark green keeper kit No. 1
    "reza": dict(BASE, name="Reza", h=1.55, skin=(0.88, 0.7, 0.56), chest=(1.05, 1.0), arm=0.95, leg=0.9,
                 shoulder=1.0, leg_len=1.0, head=1.32, neck=1.05, brows="evil",
                 hair=(0.1, 0.08, 0.12), hair_style="spiky", spikes="rival",
                 top_rgb=(0.1, 0.32, 0.18), trim=(0.95, 0.75, 0.15), pants_rgb=(0.08, 0.08, 0.1),
                 socks=(0.1, 0.32, 0.18), number="۱", gloves=(0.95, 0.75, 0.15), bare_arms=False,
                 eyes=dict(size=1.35, lids=0.35, look=0.0, iris=(0.35, 0.45, 0.6))),
    # مربی ناصر — the strict, kind old coach: cap, grey moustache, navy tracksuit, whistle
    "nasser": dict(BASE, name="Nasser", h=1.75, skin=(0.88, 0.72, 0.6), chest=(1.1, 1.15), belly=0.45, arm=1.0,
                   leg=1.0, shoulder=1.0, leg_len=0.95, head=1.15, neck=0.9, brows="white_bushy", nose=1.3,
                   hair=(0.6, 0.58, 0.56), hair_style="spiky", spikes="short",
                   moustache=dict(size=0.9, curl=0.0, droop=True), hat=("cap", NAVY),
                   top_rgb=NAVY, trim=WHITE, bare_arms=False, pants=None, pants_rgb=NAVY, belt=NAVY,
                   shoes=(0.9, 0.9, 0.9), whistle=True,
                   eyes=dict(size=1.05, lids=0.4, look=0.0, iris=(0.3, 0.2, 0.12))),
}

# growing up: (height, head, leg length, chest, arm, leg) multipliers on the kid look
AGES = {"kid": (1.0, 1.0, 1.0, 1.0, 1.0, 1.0),
        "teen": (1.18, 0.84, 1.08, 1.08, 1.08, 1.06),
        "adult": (1.27, 0.74, 1.12, 1.2, 1.22, 1.16)}


def _cone(name, base, d, r, length, mat):
    d = d.normalized()
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=0.0, depth=length, vertices=12,
                                    location=base + d * (length / 2),
                                    rotation=d.to_track_quat("Z", "Y").to_euler())
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


SPIKES = {   # (direction from the head centre, spike length factor, radius factor)
    "hero": [((0, -0.55, 1.0), 1.25, 0.42), ((0.45, -0.4, 0.95), 1.0, 0.38), ((-0.45, -0.4, 0.95), 1.0, 0.38),
             ((0.2, -0.9, 0.55), 0.85, 0.34), ((-0.25, -0.85, 0.6), 0.9, 0.34), ((0.75, 0.1, 0.75), 0.9, 0.36),
             ((-0.75, 0.1, 0.75), 0.9, 0.36), ((0.3, 0.7, 0.75), 0.9, 0.38), ((-0.3, 0.7, 0.75), 0.9, 0.38),
             ((0, 0.9, 0.35), 0.8, 0.38), ((0.9, 0.3, 0.2), 0.6, 0.3), ((-0.9, 0.3, 0.2), 0.6, 0.3)],
    "soft": [((0.6, -0.75, 0.45), 0.75, 0.42), ((0.2, -0.85, 0.55), 0.7, 0.4), ((-0.25, -0.8, 0.6), 0.55, 0.36),
             ((0.7, 0.2, 0.6), 0.45, 0.4), ((-0.7, 0.2, 0.6), 0.45, 0.4), ((0, 0.6, 0.8), 0.45, 0.42),
             ((0, 0.9, 0.2), 0.5, 0.42)],
    "rival": [((0, 0.6, 1.0), 1.1, 0.4), ((0.4, 0.75, 0.75), 1.05, 0.36), ((-0.4, 0.75, 0.75), 1.05, 0.36),
              ((0.2, 0.95, 0.3), 1.0, 0.34), ((-0.2, 0.95, 0.3), 1.0, 0.34), ((0.0, -0.4, 1.0), 0.6, 0.38),
              ((0.8, 0.45, 0.3), 0.7, 0.3), ((-0.8, 0.45, 0.3), 0.7, 0.3)],
    "short": [((0.85, 0.2, 0.1), 0.3, 0.35), ((-0.85, 0.2, 0.1), 0.3, 0.35), ((0, 0.9, 0.0), 0.3, 0.4)],
}


class FootballCharacter(PP.PahlevanCharacter):
    def __init__(self, key, look, name=None):
        super().__init__(key, look, name=name)
        J, k, nm, rig = self.J, look["h"] / 1.7, self.name, self.rig
        extra = []
        m_top = _mat(f"{nm} kit", look["top_rgb"], 0.7)
        m_trim = _mat(f"{nm} kit trim", look["trim"], 0.6)
        A, L = look["arm"], look["leg"]
        # short sleeves over the bare arms (long ones for keeper/coach come from the base builder)
        if look["bare_arms"]:
            for sd in ("l", "r"):
                sl = PP._tube(f"{nm} sleeve cap {sd}", [J[f"upperarm_{sd}"] * 0.95 + J[f"lowerarm_{sd}"] * 0.05,
                                                         J[f"upperarm_{sd}"] * 0.55 + J[f"lowerarm_{sd}"] * 0.45],
                              [(0.078 * k * A, 0.078 * k * A), (0.07 * k * A, 0.07 * k * A)], m_top)
                hem = blob(f"{nm} sleeve hem {sd}", J[f"upperarm_{sd}"] * 0.55 + J[f"lowerarm_{sd}"] * 0.45,
                           (0.071 * k * A, 0.071 * k * A, 0.014 * k), m_trim)
                extra += [(sl, f"upperarm_{sd}"), (hem, f"upperarm_{sd}")]
        # socks pulled up to the knee, cleats get a white stripe
        if look.get("socks"):
            m_sock = _mat(f"{nm} socks", look["socks"], 0.8)
            for sd in ("l", "r"):
                ca, fo = J[f"calf_{sd}"], J[f"foot_{sd}"]
                sock = PP._tube(f"{nm} sock {sd}", [ca + Vector((0, 0, -0.05 * k)), (ca + fo) / 2, fo + Vector((0, 0, 0.03))],
                                [(0.07 * k * L, 0.07 * k * L), (0.06 * k * L, 0.06 * k * L), (0.052 * k, 0.052 * k)], m_sock)
                band = blob(f"{nm} sock band {sd}", ca + Vector((0, 0, -0.07 * k)), (0.073 * k * L, 0.073 * k * L, 0.015 * k), m_trim)
                extra += [(sock, f"calf_{sd}"), (band, f"calf_{sd}")]
        # keeper gloves
        if look.get("gloves"):
            m_g = _mat(f"{nm} gloves", look["gloves"], 0.5)
            for o in self.objects:                 # the fingers stay visible, in glove colour
                if any(t in o.name for t in (" hand ", " finger ", " thumb ")) and o.type == "MESH":
                    o.data.materials.clear()
                    o.data.materials.append(m_g)
            for sd in ("l", "r"):
                extra.append((blob(f"{nm} glove cuff {sd}", J[f"hand_{sd}"] + (J[f"lowerarm_{sd}"] - J[f"hand_{sd}"]) * 0.08,
                                   (0.055, 0.055, 0.035), m_g), f"hand_{sd}"))
        # whistle on a cord
        if look.get("whistle"):
            m_w = P.mat(f"{nm} whistle", (0.85, 0.85, 0.88), 0.2, 0.8)
            cx = look["chest"][0]
            w = blob(f"{nm} whistle", J["spine_03"] + Vector((0, -0.125 * k * look["chest"][1] - 0.03, -0.02)),
                     (0.03, 0.045, 0.022), m_w)
            cord = PP._tube(f"{nm} cord", [J["neck_01"] + Vector((0.05 * cx * k, -0.03, 0)), w.location + Vector((0.01, 0, 0.02)),
                                           J["neck_01"] + Vector((-0.05 * cx * k, -0.03, 0))],
                            [(0.006, 0.006)] * 3, _mat(f"{nm} cord", (0.85, 0.1, 0.1), 0.6))
            extra += [(w, "spine_03"), (cord, "spine_03")]
        # shirt numbers (back big, front small)
        if look.get("number"):
            for side, size, z, sgn in (("back", 0.17, 0.02, 1), ("front", 0.07, 0.07, -1)):
                extra.append((self._number(look["number"], size * k / 0.85,
                                           J["spine_02"] + Vector((0.0 if side == "back" else 0.06 * k,
                                                                    sgn * (0.118 * k * look["chest"][1] + 0.012), z * k)),
                                           side, _mat(f"{nm} number", look["trim"], 0.5)), "spine_02"))
        for o, bn in extra:
            bone_parent(o, rig, bn)
            self.objects.append(o)
        self._anime_eyes(look)

    def _number(self, txt, size, loc, side, mat):
        cu = bpy.data.curves.new(f"{self.name} number", "FONT")
        cu.body = txt
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
        cu.size = size
        cu.align_x, cu.align_y = "CENTER", "CENTER"
        cu.extrude = 0.003
        o = bpy.data.objects.new(f"{self.name} number {side}", cu)
        bpy.context.scene.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (math.pi / 2, 0, math.pi if side == "back" else 0)
        for ob in bpy.context.selected_objects:
            ob.select_set(False)
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.convert(target="MESH")
        o = bpy.context.object
        o.data.materials.clear()
        o.data.materials.append(mat)
        return o

    def _anime_eyes(self, look):
        E = look["eyes"]
        R = self.R
        m_iris = _mat(f"{self.name} iris", E.get("iris", (0.3, 0.2, 0.1)), 0.3)
        m_dark = _mat(f"{self.name} pupil core", (0.02, 0.02, 0.02), 0.3)
        m_glint = P.emit(f"{self.name} glint2", (1, 1, 1), 2.0)
        new = []
        for i, p in enumerate(list(self.pupils)):
            p.data.materials.clear()
            p.data.materials.append(m_iris)
            for v in p.data.vertices:              # bigger anime iris
                v.co = p.location + (v.co - p.location) * 1.0
            p.scale = (1.35, 1.0, 1.3)
            ctr = Vector(p.location)
            core = blob(f"{self.name} pupil", ctr + Vector((0, -R * 0.035, 0)), (R * 0.075 * E["size"], R * 0.03, R * 0.1 * E["size"]), m_dark, 12)
            s = 1 if ctr.x > self.hc.x else -1
            g2 = blob(f"{self.name} glint", ctr + Vector((-s * R * 0.06, -R * 0.07, -R * 0.08)), (R * 0.022,) * 3, m_glint, 8)
            bone_parent(core, self.rig, "head")
            bone_parent(g2, self.rig, "head")
            self.objects += [core, g2]
            new.append(core)
        self.pupils += new
        self.base = {o.name: (o.location.copy(), o.scale.copy(), o.rotation_euler.copy()) for o in
                     self.eyes + self.pupils + self.brows + [self.mouth]}

    # ---- spiky hair + cap
    def _hairdo(self, hc, R, m):
        if self.look["hair_style"] != "spiky":
            return super()._hairdo(hc, R, m)
        nm = self.name
        kind = self.look.get("spikes", "hero")
        out = [blob(f"{nm} hair", hc + Vector((0, R * 0.12, R * 0.22)), (R * 1.0, R * 1.03, R * 0.92), m, 32)]
        for i, (d, ln, rr) in enumerate(SPIKES[kind]):
            d = Vector(d).normalized()
            base = hc + Vector((0, R * 0.1, R * 0.2)) + Vector((d.x * R * 0.78, d.y * R * 0.8, d.z * R * 0.72))
            out.append(_cone(f"{nm} hair spike{i}", base - d * R * 0.12, d, R * rr, R * ln, m))
        return out

    def _hat(self, hc, R):
        d = self.look.get("hat")
        if not d or d[0] != "cap":
            return super()._hat(hc, R)
        m = _mat(f"{self.name} hat", d[1], 0.7)
        nm = self.name
        return [blob(f"{nm} hat", hc + Vector((0, R * 0.05, R * 0.52)), (R * 1.0, R * 1.02, R * 0.62), m, 32),
                blob(f"{nm} hat brim", hc + Vector((0, -R * 0.82, R * 0.45)), (R * 0.75, R * 0.55, R * 0.06), m, 24),
                blob(f"{nm} hat button", hc + Vector((0, R * 0.05, R * 1.13)), (R * 0.1,) * 3, m, 12)]


def spawn(key, age="kid", name=None):
    lk = dict(LOOKS[key])
    if key != "nasser":
        a = AGES[age]
        lk["h"] *= a[0]
        lk["head"] *= a[1]
        lk["leg_len"] *= a[2]
        lk["chest"] = (lk["chest"][0] * a[3], lk["chest"][1] * a[3])
        lk["arm"] *= a[4]
        lk["leg"] *= a[5]
        if age == "adult":
            lk["eyes"] = dict(lk["eyes"], size=lk["eyes"]["size"] * 0.85)
    return FootballCharacter(key, lk, name=name or (lk["name"] + ("" if age == "kid" else " " + age)))
