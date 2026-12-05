"""The hotel guests: every character we have made, each exactly as it was built, in one scene.

    import guests as G
    g = G.guest("realistic/kazemi")        # library character (blender/library), returns a Guest
    g = G.guest("pahlevan/bahram")         # «پهلوان‌ها», built by code (cast/pahlevan_people.py)
    g.face(f, t, talking=True, look=(x, y, z), worry=0.5)   # per frame; then g.flush()
    G.finish_looks()                       # once, after all guests: comic ones get their cel + ink look back

A Guest only needs `.rig` for cast/motion.py and cast/mocap.py (Timeline, foot_lock, check).
Rigs without toe bones (the toon-built ones) get `ball_*` bones added (no deform), so foot_lock works for all.
Face systems: "mpfb" (shape keys on the body), "studio" (mouth shape keys + lid bones + look target),
"toon" (mouth / eye / brow objects scaled, like toon_people).
"""
import bpy, os, sys, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("library", "cast", "studio"):
    sys.path.append(os.path.join(HERE, "..", p))
import load            # noqa: E402
import anim            # noqa: E402
import cast            # noqa: E402

# the comic styles: the «دیوار» cartoon cast, the toon cast and the pahlevans get cel shading + ink back;
# the studio / sheet / puppet heads keep their materials and get their thin outline
CEL = ("cartoon/", "toon/", "pahlevan/")
OUTLINE = {"cartoon/": 0.006, "toon/": 0.006, "pahlevan/": 0.007, "studio/": 0.003, "sheet/": 0.003, "puppets/": 0.003}
ALL = []


def _add_balls(rig):
    """toon-built rigs have foot -> toe only; add a non-deforming ball bone at the toe (foot_lock needs it)."""
    if "ball_l" in rig.pose.bones:
        return
    bpy.context.view_layer.objects.active = rig
    for o in bpy.context.selected_objects:
        o.select_set(False)
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones
    for s in "lr":
        ft = eb[f"foot_{s}"]
        b = eb.new(f"ball_{s}")
        d = (ft.tail - ft.head)
        d.z = 0
        d = d.normalized() if d.length > 1e-6 else Vector((0, -1, 0))
        b.head = ft.tail.copy()
        b.tail = ft.tail + d * 0.05
        b.parent = ft
        b.use_deform = False
    bpy.ops.object.mode_set(mode="OBJECT")


class Guest:
    def __init__(self, key, objs, rig, kind, extra=None):
        self.key, self.objects, self.rig, self.kind = key, objs, rig, kind
        self.name = rig.name.replace("_rig", "")
        self.seed = sum(map(ord, key)) % 97
        self._rec = {}
        self.extra = extra
        self.base = {o.name: (o.location.copy(), o.scale.copy()) for o in objs}
        if kind == "mpfb":
            self.keyed = [o for o in objs if o.type == "MESH" and o.data.shape_keys
                          and "mouth-open" in o.data.shape_keys.key_blocks]
        elif kind == "studio":
            self.mouth = next(o for o in objs if o.name.endswith(" mouth"))
            self.look_obj = next((o for o in objs if o.name.endswith(" look")), None)
        else:
            nm = lambda s: [o for o in objs if o.type == "MESH" and s in o.name.lower()]   # noqa: E731
            self.mouths = nm(" mouth")
            self.eyes = [o for o in objs if o.type == "MESH" and (" eye" in o.name.lower() or " pupil" in o.name.lower()
                                                                    or " glint" in o.name.lower())
                         and "brow" not in o.name.lower()]
            if extra is not None:     # a PahlevanCharacter knows its own pieces
                self.mouths = [extra.mouth]
                self.eyes = list(extra.eyes) + list(extra.pupils)

    def _put(self, owner, path, idx, frame, value):
        self._rec.setdefault((owner.name, path, idx), (owner, []))[1].append((frame, value))

    def hide(self, frame, hidden):
        for o in self.objects:
            self._put(o, "hide_render", 0, frame, float(hidden))

    def head(self):
        return self.rig.matrix_world @ self.rig.pose.bones["head"].head

    def face(self, frame, t, talking=False, look=None, worry=0.0, scream=0.0, smile=0.0):
        fv = anim.face(dict(t=t, seed=self.seed, talking=talking, worry=worry, scream=scream, smile=smile))
        mo, blink = fv["mouth-open"], fv["eye-left-closure"]
        if self.kind == "mpfb":
            for o in self.keyed:
                kb = o.data.shape_keys.key_blocks
                for k, v in fv.items():
                    if k in kb:
                        self._put(o.data.shape_keys, f'key_blocks["{k}"].value', 0, frame, v)
        elif self.kind == "studio":
            import mpfb_tools as M
            rig = self.rig
            lid = blink * 95 - fv["eye-left-opened-up"] * 10
            for side in "lr":
                pb = rig.pose.bones[f"lid_{side}"]
                pb.rotation_mode = "QUATERNION"
                q = M.q(pb, (1, 0, 0), lid)
                for i in range(4):
                    self._put(rig, f'pose.bones["lid_{side}"].rotation_quaternion', i, frame, q[i])
            kb = self.mouth.data.shape_keys.key_blocks
            for k, v in (("open", mo), ("smile", smile), ("frown", fv["mouth-depression"] * 0.8)):
                if k in kb:
                    self._put(self.mouth.data.shape_keys, f'key_blocks["{k}"].value', 0, frame, max(0.0, min(1.0, v)))
            if self.look_obj is not None and look is not None:
                for i in range(3):
                    self._put(self.look_obj, "location", i, frame, look[i])
        else:
            for o in self.mouths:
                l0, s0 = self.base[o.name]
                self._put(o, "scale", 2, frame, s0[2] * (1 + 5.5 * mo))
                self._put(o, "scale", 0, frame, s0[0] * (1 - 0.25 * mo))
            for o in self.eyes:
                l0, s0 = self.base[o.name]
                self._put(o, "scale", 2, frame, s0[2] * max(0.08, 1 - blink))

    def flush(self):
        for (_, path, idx), (owner, pts) in self._rec.items():
            cast.write_fcurve(owner, path, idx, pts, constant=path in ("hide_render", "hide_viewport"))
        self._rec = {}


def _lighten(objs):
    for o in objs:
        for md in getattr(o, "modifiers", []):
            if md.type == "SUBSURF":
                md.levels = md.render_levels = 0


def guest(key, location=(0, 0, 0)):
    """key: 'realistic/kazemi', 'cartoon/kian', 'studio/nina', ... or 'pahlevan/bahram'."""
    if key.startswith("pahlevan/"):
        import pahlevan_people as PP
        ch = PP.spawn(key.split("/")[1])
        _add_balls(ch.rig)
        objs = list(dict.fromkeys(list(ch.objects)))
        g = Guest(key, objs, ch.rig, "toon", extra=ch)
    else:
        objs = load.load(key)
        rig = next(o for o in objs if o.type == "ARMATURE")
        for pb in rig.pose.bones:             # some library files keep constraints from their own film (Nila)
            for c in list(pb.constraints):
                pb.constraints.remove(c)
        if rig.animation_data:
            rig.animation_data_clear()
        if "ball_l" not in rig.pose.bones:
            _add_balls(rig)
        names = [o.name for o in objs]
        if any(n.endswith(" mouth") for n in names) and "lid_l" in rig.pose.bones:
            kind = "studio"
        elif any(o.type == "MESH" and o.data.shape_keys and "mouth-open" in o.data.shape_keys.key_blocks for o in objs):
            kind = "mpfb"
        else:
            kind = "toon"
        g = Guest(key, objs, rig, kind)
    for o in g.objects:
        if o.parent is None and o is not g.rig:
            pass
    g.rig.location = location
    _lighten(g.objects)
    ALL.append(g)
    return g


def finish_looks():
    """Comic guests: cel bands + ink, only on their own materials (the rest of the film stays as built)."""
    import toon_look as T
    done = set()
    for g in ALL:
        style = next((s for s in OUTLINE if g.key.startswith(s)), None)
        if style is None:
            continue
        meshes = [o for o in g.objects if o.type == "MESH"]
        if g.key.startswith(CEL):
            for o in meshes:
                for m in o.data.materials:
                    if m and m.name not in done:
                        done.add(m.name)
                        if "sweater" in m.name:
                            m.name = m.name.replace("sweater", "jumper")
                        nm = m.name.lower()
                        T.cel(m, shine=0.06 if ("eye" in nm or "pupil" in nm) and "brow" not in nm and "lash" not in nm
                              else 0.0, keep_tex="eye" in nm and "brow" not in nm and "lash" not in nm)
        T.ink([o for o in meshes if not any(k in o.name.lower() for k in
                                            ("lash", "brow", "teeth", "tongue", "pupil", "glint", "lid", "mouth",
                                             "eyebrow", "glasses", "look"))], OUTLINE[style])
