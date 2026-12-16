"""«کی انگشتر رو برداشت؟» — a gold shop in a Tehran arcade, evening. Story / times: captions.py. Set: shop.py.
Cast: cast_gold.blend (build_cast.py). Free 3D camera (not POV): a shot list with cuts to whoever speaks, a top-down
orbit over the trays, a high wide orbit, low angles, and THE wide shot from behind the customers where the theft is
seen ONLY in the back mirror (Mahsa: ring -> left sleeve, 36.9-37.5 s).
    ../cast/bpy.sh film.py --still 4,37.1,45 [--range a,b]     test stills (seconds) -> test/still_<t>.png
    ../cast/bpy.sh film.py --save                              -> film.blend (render with chain.sh)
"""
import bpy, sys, os, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, HERE)
args = sys.argv
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_gold.blend"))
import mocap              # noqa: E402
import props as P         # noqa: E402
import anim               # noqa: E402
import cast               # noqa: E402
import shop               # noqa: E402
import lipsync            # noqa: E402
import captions as C      # noqa: E402

FPS = 24
sc = bpy.context.scene
sc.render.fps = FPS
F0, F1 = 1, int(round(C.FILM_END * FPS)) + 1
if "--range" in args:
    a_, b_ = args[args.index("--range") + 1].split(",")
    F0, F1 = max(1, int(round(float(a_) * FPS)) + 1 - 30), min(F1, int(round(float(b_) * FPS)) + 1)
sc.frame_start, sc.frame_end = F0, F1
FR = range(F0, F1 + 1)
MOC = os.path.join(HERE, "..", "mocap")


def fr(t):
    return int(round(t * FPS)) + 1


def tof(f):
    return (f - 1) / FPS


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def V(x, y, z=0.0):
    return Vector((x, y, z))


def facing_to(p, q):
    d = Vector((q[0] - p[0], q[1] - p[1]))
    return math.degrees(math.atan2(-d.x, d.y))


CLIP = {}


def clip(name):
    if name not in CLIP:
        CLIP[name] = mocap.load(os.path.join(MOC, name + ".fbx"))
    return CLIP[name]


# ------------------------------------------------------------------ set
S = shop.build()
M, G = S["M"], S["G"]
TOP = shop.TOP

# ------------------------------------------------------------------ characters
RIGS = {o["nb_who"]: o for o in bpy.data.objects if o.type == "ARMATURE" and "nb_who" in o}


def objects_of(rig):
    return [o for o in bpy.data.objects if o == rig or o.parent == rig or (o.parent and o.parent.parent == rig)]


def wrap(rig):
    ch = object.__new__(cast.Character)
    ch.key, ch.rig = rig["nb_key"], rig
    ch.who = rig["nb_who"]
    ch.body = bpy.data.objects[rig["nb_body"]]
    ch.name, ch.seed = ch.body.name, int(rig["nb_seed"])
    ch.keys = [k.name for k in ch.body.data.shape_keys.key_blocks]
    ch.objects = objects_of(rig)
    ch.d = {}
    return ch


CH = {w: wrap(r) for w, r in RIGS.items()}
SD_TARGETS = {m.target.name for o in bpy.data.objects for m in getattr(o, "modifiers", [])
              if m.type == "SURFACE_DEFORM" and m.target}
for w, ch in CH.items():
    for o in ch.objects:
        if o.name in SD_TARGETS:
            continue
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.levels, m.render_levels = 0, 1
for w, ch in CH.items():                          # brows pinned to the head bone (surface deform floats on some bodies)
    rig = ch.rig
    for o in [o for o in bpy.data.objects if o.name == rig.name.replace("_rig", "") + " brows"]:
        sd = [m for m in o.modifiers if m.type == "SURFACE_DEFORM"]
        if not sd:
            continue
        keep = rig.matrix_world.copy()
        rig.matrix_world = Matrix.Identity(4)
        rig.data.pose_position = "REST"
        bpy.context.view_layer.update()
        for m in sd:
            o.modifiers.remove(m)
        mw = o.matrix_world.copy()
        o.parent, o.parent_type, o.parent_bone = rig, "BONE", "head"
        bpy.context.view_layer.update()
        o.matrix_world = mw
        rig.matrix_world = keep
        rig.data.pose_position = "POSE"
        bpy.context.view_layer.update()
MH, MO, AR, KA, RZ, CO, LA = (CH[k] for k in ("mahsa", "mom", "arin", "kazemi", "rezaei", "courier", "lady"))


def cast_fcurves(owner):
    ad = owner.animation_data
    if not ad or not ad.action:
        return []
    a = ad.action
    if hasattr(a, "fcurves") and len(a.fcurves):
        return list(a.fcurves)
    out = []
    for layer in getattr(a, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                out += list(cb.fcurves)
    return out


def overl(t0, t1):
    a, b = max(fr(t0), F0 - 48), min(fr(t1), F1)
    return (a, b) if b >= a else None


def idle(ch, t0, t1, pos, facing, name="breathing_idle", blend=6, src0=None, turn_from=None, turn=0.55):
    """stand at pos doing clip `name`; with turn_from the body turns from that facing over `turn` seconds"""
    o = overl(t0, t1)
    if not o:
        return
    a, b = o
    s0 = (ch.seed % 7) * 0.37 if src0 is None else src0
    if turn_from is None:
        turn_from = facing
    d = (facing - turn_from + 180) % 360 - 180

    def place(j):
        return tuple(V(*pos)), turn_from + d * seg(tof(a + j), t0, t0 + turn)
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=s0 + tof(a) - t0, loop=True, in_place=True,
                place=place, blend=blend)


def walk(ch, t0, pts, speed=1.2, name="walking", blend=6):
    """walk along the polyline pts (floor points), starting at t0; returns the arrival time"""
    pts = [V(p[0], p[1]) for p in pts]
    lens = [(b - a).length for a, b in zip(pts, pts[1:])]
    total = sum(lens)
    t1 = t0 + total / speed
    o = overl(t0, t1)
    if o:
        a, b = o

        def place(j):
            d = min(total, max(0.0, (tof(a + j) - t0) * speed))
            for (p, q), L_ in zip(zip(pts, pts[1:]), lens):
                if d <= L_ or (p, q) == (pts[-2], pts[-1]):
                    u = d / L_ if L_ else 0.0
                    return tuple(p.lerp(q, min(1.0, u))), facing_to(p, q)
                d -= L_
        mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=tof(a) - t0, loop=True, in_place=True,
                    place=place, blend=blend)
    return t1


VIS = {w: [(0.0, True)] for w in CH}
MESHES = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "CURVES") and o.parent is not None]
for o in MESHES:
    o["vis"] = int(not o.hide_viewport)
    o.hide_viewport = True
print("KEYING bodies", flush=True)
END = C.FILM_END + 0.5

# --- positions (floor metres); facing 0 = +Y (towards the counter / the mirror), 180 = towards the shop front
P_MO, P_MH, P_AR = (-1.3, 3.05), (-0.12, 3.08), (0.8, 3.05)
P_KA0, P_KA1 = (-2.25, 2.0), (-2.3, 3.0)
RZ_Y, RZ_YB = 4.35, 4.85                           # behind the counter / at the back counter
P_CO = (2.2, 2.78)
P_CO_DOOR = (1.95, 0.7)
P_LA = (1.25, 2.35)
SRC = {"sets": V(-0.75, 5.42, 0.955), "rings": V(0.1, 5.42, 0.955), "bridal": V(-1.95, 5.42, 0.955)}
DST = {"sets": V(-0.75, 3.62, TOP), "rings": V(0.1, 3.62, TOP), "bridal": V(-1.95, 3.62, TOP)}
# (pick, carried, lower, down) per tray
TT = {"sets": (9.25, 9.7, 10.35, 10.95), "rings": (19.45, 19.85, 20.25, 20.75), "bridal": (26.35, 26.8, 27.25, 27.75)}
th0, th1 = C.THEFT

# Mr Rezaei, the seller
idle(RZ, 0.0, 3.0, (0.1, RZ_Y), 180.0)
idle(RZ, 3.0, 5.4, (0.1, RZ_Y), 180.0, "hands_forward_gesture", src0=0.2)
idle(RZ, 5.4, 8.1, (0.1, RZ_Y), 180.0, blend=8)
t_ = walk(RZ, 8.1, [(0.1, RZ_Y), (-0.75, RZ_YB)], speed=1.0)                     # the sets tray
idle(RZ, t_, 9.95, (-0.75, RZ_YB), 0.0, turn_from=facing_to((0.1, RZ_Y), (-0.75, RZ_YB)))
t_ = walk(RZ, 9.95, [(-0.75, RZ_YB), (-0.75, RZ_Y)], speed=0.9)
idle(RZ, t_, 18.3, (-0.75, RZ_Y), 180.0, turn_from=0.0)
t_ = walk(RZ, 18.3, [(-0.75, RZ_Y), (0.1, RZ_YB)], speed=1.1)                     # the ring tray
idle(RZ, t_, 19.95, (0.1, RZ_YB), 0.0, turn_from=facing_to((-0.75, RZ_Y), (0.1, RZ_YB)))
t_ = walk(RZ, 19.95, [(0.1, RZ_YB), (0.1, RZ_Y)], speed=0.9)
idle(RZ, t_, 24.8, (0.1, RZ_Y), 180.0, turn_from=0.0)
t_ = walk(RZ, 24.8, [(0.1, RZ_Y), (-1.95, RZ_YB)], speed=1.3)                     # the bridal set
idle(RZ, t_, 26.9, (-1.95, RZ_YB), 0.0, turn_from=facing_to((0.1, RZ_Y), (-1.95, RZ_YB)))
t_ = walk(RZ, 26.9, [(-1.95, RZ_YB), (-1.95, RZ_Y)], speed=0.9)
idle(RZ, t_, 29.3, (-1.95, RZ_Y), 180.0, turn_from=0.0)
t_ = walk(RZ, 29.3, [(-1.95, RZ_Y), (0.1, RZ_Y)], speed=1.2)
idle(RZ, t_, 31.6, (0.1, RZ_Y), 180.0, turn_from=90.0 + 180.0)
t_ = walk(RZ, 31.6, [(0.1, RZ_Y), (2.1, RZ_Y)], speed=1.1)                        # to the courier (east end)
idle(RZ, t_, 39.6, (2.1, RZ_Y), 180.0, turn_from=-90.0, src0=1.0)
t_ = walk(RZ, 39.6, [(2.1, RZ_Y), (0.1, RZ_Y)], speed=1.3)                        # back to the ring tray: counts
idle(RZ, t_, 45.4, (0.1, RZ_Y), 180.0, "thinking", turn_from=90.0, src0=0.5)
idle(RZ, 45.4, 47.8, (0.1, RZ_Y), 180.0, "terrified", blend=4, src0=0.1)
idle(RZ, 47.8, 50.2, (0.1, RZ_Y), facing_to((0.1, RZ_Y), P_CO_DOOR), "pointing", blend=4, src0=0.4,
     turn_from=180.0, turn=0.3)
idle(RZ, 50.2, 75.2, (0.1, RZ_Y), 180.0, blend=8, turn_from=facing_to((0.1, RZ_Y), P_CO_DOOR))
idle(RZ, 75.2, 80.0, (0.1, RZ_Y), 180.0, "hands_forward_gesture", src0=0.6)
idle(RZ, 80.0, 83.7, (0.1, RZ_Y), 180.0, blend=8)
P_RZM = (1.55, 4.72)
t_ = walk(RZ, 83.7, [(0.1, RZ_Y), P_RZM], speed=0.85)                             # to the CCTV monitor
idle(RZ, t_, END, P_RZM, 0.0, turn_from=facing_to((0.1, RZ_Y), P_RZM))
# Mom
idle(MO, 0.0, 5.6, P_MO, 0.0)
idle(MO, 5.6, 8.0, P_MO, 0.0, "pointing", src0=0.5)
idle(MO, 8.0, 57.0, P_MO, 0.0, blend=8)
idle(MO, 57.0, 60.0, P_MO, 0.0, "shaking_head_no", src0=0.2)
idle(MO, 60.0, 71.8, P_MO, 0.0, blend=8)
idle(MO, 71.8, 75.0, P_MO, 0.0, "dismissing_gesture", src0=0.3)
idle(MO, 75.0, END, P_MO, 0.0, blend=8)
# Mahsa
idle(MH, 0.0, 55.1, P_MH, 0.0)
idle(MH, 55.1, 57.0, P_MH, 0.0, "nervously_look_around", src0=0.3)
idle(MH, 57.0, 68.5, P_MH, 0.0, blend=8)
idle(MH, 68.5, 71.6, P_MH, 0.0, "pointing", src0=0.6)
idle(MH, 71.6, END, P_MH, 0.0, blend=8)
# Arin
idle(AR, 0.0, 14.0, P_AR, 0.0)
idle(AR, 14.0, 18.0, P_AR, 0.0, "thinking", src0=0.4)
idle(AR, 18.0, 29.0, P_AR, 0.0, blend=8)
idle(AR, 29.0, 31.0, P_AR, 0.0, "shaking_head_no", src0=0.2)
idle(AR, 31.0, 60.2, P_AR, 0.0, blend=8)
idle(AR, 60.2, 64.0, P_AR, 0.0, "hands_forward_gesture", src0=0.1)
idle(AR, 64.0, END, P_AR, 0.0, "nervously_look_around", blend=10)
# Mr Kazemi: at the west wall case (red herring: he drifts to the bridal tray after the commotion)
idle(KA, 0.0, 21.5, P_KA0, 90.0, "looking_around")
KA_R = facing_to(P_KA0, (-0.75, RZ_Y))
idle(KA, 21.5, 24.0, P_KA0, KA_R, "dismissing_gesture", turn_from=90.0, src0=0.4)
idle(KA, 24.0, 39.0, P_KA0, 90.0, turn_from=KA_R, blend=8)
t_ = walk(KA, 39.0, [P_KA0, P_KA1], speed=0.8)
idle(KA, t_, 64.2, P_KA1, 0.0, blend=8)
KA_C = facing_to(P_KA1, (0.0, 3.5))
idle(KA, 64.2, 68.4, P_KA1, KA_C, "dismissing_gesture", turn_from=0.0, src0=0.2)
idle(KA, 68.4, END, P_KA1, KA_C, blend=8)
# the courier: walks in along the arcade, signs, wants to leave, the door is locked
VIS["courier"] = [(0.0, False), (26.6, True)]
t_ = walk(CO, 27.6, [(4.6, -2.5), (1.95, -1.0), (1.95, 0.6), P_CO], speed=1.3)
idle(CO, t_, 47.0, P_CO, 0.0, src0=0.6)
t_ = walk(CO, 47.0, [P_CO, P_CO_DOOR], speed=1.3)
idle(CO, t_, 50.3, P_CO_DOOR, 180.0, "opening_door_inwards", turn_from=facing_to(P_CO, P_CO_DOOR), src0=0.0)
CO_TO = facing_to(P_CO_DOOR, (0.1, RZ_Y))
idle(CO, 50.3, 53.0, P_CO_DOOR, CO_TO, "dismissing_gesture", turn_from=180.0, src0=0.1)
idle(CO, 53.0, END, P_CO_DOOR, CO_TO, blend=8)
# the woman customer
VIS["lady"] = [(0.0, False), (26.6, True)]
t_ = walk(LA, 26.8, [(-3.6, -2.6), (1.75, -0.9), (1.8, 0.6), P_LA], speed=1.25)
LA_TO = facing_to(P_LA, (1.6, RZ_Y))
idle(LA, t_, 53.0, P_LA, LA_TO, blend=8)
idle(LA, 53.0, 56.0, P_LA, LA_TO, "nervously_look_around", src0=0.2)
idle(LA, 56.0, END, P_LA, LA_TO, blend=8)


# ------------------------------------------------------------------ helpers on the posed rigs
def body_fwd(ch):
    v = ch.rig.matrix_world.to_3x3() @ Vector((0, -1, 0))
    v.z = 0
    return v.normalized() if v.length > 1e-4 else Vector((0, 1, 0))


def head_pos(ch):
    r = ch.rig
    return (r.matrix_world @ r.pose.bones["head"].matrix).translation + Vector((0, 0, 0.1))


def bone_head(ch, name):
    return ch.rig.matrix_world @ ch.rig.pose.bones[name].head


# ------------------------------------------------------------------ the trays the seller brings
def lying_necklace(c, m, w=0.07, drop=0.09, gem=None, name="tray necklace"):
    pts = [tuple(c + V(w * math.cos(math.pi * k / 14), -drop * math.sin(math.pi * k / 14) ** 0.8, 0)) for k in range(15)]
    shop.chain(pts, m, 0.0022, name)
    p = c + V(0, -drop - 0.016, 0.002)
    P.sphere(p, 0.016, m, name + " pendant", scale=(1, 1.2, 0.35))
    if gem:
        P.sphere(p + V(0, 0, 0.005), 0.007, gem, name + " stone", scale=(1, 1, 0.6))


def tray_group(name, build):
    before = set(bpy.data.objects)
    build()
    new = [o for o in bpy.data.objects if o not in before]
    hold = P.empty(name + " holder")
    for o in new:
        if o.parent is None:
            o.parent = hold
    return hold


O = V(0, 0, 0)
STOLEN = (0, 1)                                    # the ring that goes: front row, second from the west


def b_sets():
    P.box(O + V(0, 0, 0.012), (0.44, 0.3, 0.024), M["velvet_k"], "Sets tray", bevel=0.006)
    P.box(O + V(0, 0, 0.004), (0.45, 0.31, 0.008), M["trim"], "Sets tray rim")
    lying_necklace(O + V(-0.1, 0.1, 0.026), M["gold"], gem=M["gem_r"], name="set necklace a")
    lying_necklace(O + V(0.1, 0.1, 0.026), M["gold_r"], w=0.06, drop=0.08, gem=M["gem_g"], name="set necklace b")
    for x in (-0.15, -0.05, 0.05, 0.15):
        P.sphere(O + V(x, -0.1, 0.03), 0.009, M["gold"], "earring", scale=(1, 1, 0.5))
    for k in range(2):
        shop.inst(G["bangle"], O + V(-0.06 + k * 0.12, -0.04, 0.03), (0, 0, 0), "set bangle")


TRAY = {"sets": tray_group("Sets", b_sets)}
RING_LOCAL = {}


def b_rings():
    tray, rings = shop.ring_tray(O, M, G, M["velvet_r"], rows=3, cols=8, name="Ring tray", skip=(STOLEN,))
    i, j = STOLEN
    w_, d_ = 0.38, 0.24
    RING_LOCAL["p"] = V(-w_ / 2 + 0.03 + (w_ - 0.06) * j / 7, -d_ / 2 + d_ * (i + 0.5) / 3, 0.038)


TRAY["rings"] = tray_group("Rings", b_rings)
stolen = shop.inst(G["ring_red"], V(0, 0, 0), (0, 0, 0.1), "THE ring")
stolen.scale = (1.5, 1.5, 1.5)
# the clue: while the ring is in her fingers its red stone catches the light (a small red sparkle in the mirror)
glint = P.sphere(V(0, 0, -20), 0.012, P.mat("Ring glint", (1.0, 0.25, 0.2), emit=(1.0, 0.3, 0.25), strength=90.0), "THE ring glint")


def b_bridal():
    P.box(O + V(0, 0, 0.012), (0.46, 0.32, 0.024), M["velvet_b"], "Bridal tray", bevel=0.006)
    P.box(O + V(0, 0, 0.004), (0.47, 0.33, 0.008), M["trim"], "Bridal tray rim")
    lying_necklace(O + V(0, 0.11, 0.026), M["gold"], w=0.1, drop=0.11, gem=M["gem_w"], name="bridal necklace")
    for r_ in range(2):
        for k in range(4):
            shop.inst(G["bangle_r"] if (k + r_) % 2 else G["bangle"], O + V(-0.15 + k * 0.1, -0.06 - r_ * 0.07, 0.03),
                      (0, 0, 0), "bridal bangle")


TRAY["bridal"] = tray_group("Bridal", b_bridal)
# the bangle Mahsa tries (from the sets tray)
try_b = shop.inst(G["bangle"], V(0, 0, 0), (0, 0, 0), "Try bangle")
TRY = (26.9, 27.4, 28.7, 29.2)                     # reach, lifted, put back, hand away
# Mom's handbag (on her left forearm); the flap snaps shut while everyone looks at the door (red herring)
bag = P.empty("Mom bag holder")
mbag = P.mat("Mom bag", (0.28, 0.07, 0.05), 0.4)
P.box((0, 0, 0), (0.26, 0.1, 0.19), mbag, "Mom bag", bevel=0.02).parent = bag
flap_h = P.empty("Mom bag flap hinge", (0, 0, 0.095))
flap_h.parent = bag
P.box((0, -0.05, 0), (0.25, 0.1, 0.008), mbag, "Mom bag flap", bevel=0.003).parent = flap_h
P.box((0, -0.1, -0.03), (0.04, 0.012, 0.03), M["trim"], "Mom bag clasp").parent = flap_h
shop.torus(V(0, 0, 0.17), 0.09, 0.006, mbag, "Mom bag strap", rot=(0, math.pi / 2, 0)).parent = bag
flap_h.rotation_euler = (math.radians(-75), 0, 0)
flap_h.keyframe_insert("rotation_euler", frame=1)
flap_h.keyframe_insert("rotation_euler", frame=fr(37.55))
flap_h.rotation_euler = (0, 0, 0)
flap_h.keyframe_insert("rotation_euler", frame=fr(37.8))

# ------------------------------------------------------------------ hands (IK) + trays + ring per frame
IKT = {}


def ik(ch, side):
    key = (ch.who, side)
    if key not in IKT:
        tg = P.empty(f"{ch.who} hand {side}")
        c = ch.rig.pose.bones[f"lowerarm_{side}"].constraints.new("IK")
        c.target, c.chain_count, c.influence = tg, 2, 0.0
        c.keyframe_insert("influence", frame=1)
        IKT[key] = (tg, c, {})
    return IKT[key]


def tray_at(k, t, carry):
    tp, tc, tl, td = TT[k]
    if t < tp:
        return SRC[k]
    if t < tc:
        return SRC[k].lerp(carry, seg(t, tp, tc))
    if t < tl:
        return carry
    if t < td:
        return carry.lerp(DST[k], seg(t, tl, td))
    return DST[k]


RING_ON = lambda: DST["rings"] + RING_LOCAL["p"]          # noqa: E731
COUNT_X = (42.4, 45.2)
MH_R = {}
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    for w, ch in CH.items():
        fw = body_fwd(ch)
        rt = Vector((fw.y, -fw.x, 0))
        up = V(0, 0, 1)
        shl, shr = bone_head(ch, "upperarm_l"), bone_head(ch, "upperarm_r")
        tl = tr_ = None
        wl = wr = 0.0
        if w == "rezaei":
            carry = (shl + shr) / 2 + fw * 0.4 - up * 0.3
            for k in TRAY:
                pos = tray_at(k, t, carry)
                TRAY[k].location = pos
                TRAY[k].keyframe_insert("location", frame=f)
                tp, tc, tl_, td = TT[k]
                kk = min(seg(t, tp - 0.45, tp), 1 - seg(t, td, td + 0.45))
                if kk > 0:
                    tl, tr_ = pos - rt * 0.19 + up * 0.02, pos + rt * 0.19 + up * 0.02
                    wl = wr = kk
            if COUNT_X[0] - 0.5 <= t <= 46.0:                 # counting: the finger along the front row
                u = seg(t, *COUNT_X)
                tr_ = DST["rings"] + V(0.17 - 0.34 * u, 0.1, 0.17) + V(0, 0, 0.02 * abs(math.sin(t * 9)))
                wr = min(seg(t, COUNT_X[0] - 0.5, COUNT_X[0]), 1 - seg(t, 45.5, 46.0))
        if w == "mahsa":
            # trying a bangle from the sets tray
            r0, r1, r2, r3 = TRY
            bp0 = DST["sets"] + V(0.06, -0.04, 0.03)
            hold = shr + fw * 0.33 - rt * 0.12
            rest = shr + fw * 0.12 - up * 0.45
            grab = bp0 + up * 0.06
            if r0 - 0.5 <= t <= r3 + 0.5:
                if t < r0:
                    tr_ = rest.lerp(grab, seg(t, r0 - 0.5, r0))
                elif t < r1:
                    tr_ = grab.lerp(hold, seg(t, r0 + 0.1, r1))
                elif t < r2:
                    tr_ = hold + up * 0.02 * math.sin((t - r1) * 3)
                elif t < r2 + 0.45:
                    tr_ = hold.lerp(grab, seg(t, r2, r2 + 0.4))
                else:
                    tr_ = grab.lerp(rest, seg(t, r2 + 0.45, r3))
                wr = min(seg(t, r0 - 0.5, r0), 1 - seg(t, r3, r3 + 0.5))
                inhand = r0 + 0.1 <= t <= r2 + 0.45
                try_b.location = tr_ - up * 0.02 if inhand else bp0
                try_b.rotation_euler = (math.radians(70), 0, math.atan2(fw.y, fw.x)) if inhand else (0, 0, 0)
                try_b.keyframe_insert("location", frame=f)
                try_b.keyframe_insert("rotation_euler", frame=f)
            # THE THEFT: right hand -> the ring -> under the left cuff (left forearm across the waist)
            if th0 - 0.6 <= t <= th1 + 0.6:
                # left forearm resting on the counter edge (above the glass, so the mirror shows the cuff)
                wrist = shl + fw * 0.42 + rt * 0.10 - up * 0.12
                tl, wl = wrist, min(seg(t, th0 - 0.6, th0 - 0.2), 1 - seg(t, th1 + 0.2, th1 + 0.6))
                ring = RING_ON()
                rest = shr + fw * 0.12 - up * 0.45
                lift = ring + up * 0.2 - fw * 0.08
                if t < th0 + 0.2:
                    tr_ = rest.lerp(ring + up * 0.03, seg(t, th0 - 0.3, th0 + 0.2))
                elif t < th0 + 0.75:
                    tr_ = (ring + up * 0.03).lerp(lift, seg(t, th0 + 0.25, th0 + 0.55))
                elif t < th1 - 0.05:
                    tr_ = lift.lerp(wrist + rt * 0.03, seg(t, th0 + 0.75, th1 - 0.15))
                else:
                    tr_ = (wrist + rt * 0.03).lerp(rest, seg(t, th1, th1 + 0.4))
                wr = min(seg(t, th0 - 0.4, th0 - 0.1), 1 - seg(t, th1 + 0.2, th1 + 0.6))
        if w == "mahsa":
            MH_R[f] = tr_
        for side, tg_, wv in (("l", tl, wl), ("r", tr_, wr)):
            if tg_ is None and wv == 0.0:
                if (w, side) in IKT:
                    IKT[(w, side)][2][f] = (None, 0.0)
                continue
            e, c, keys = ik(ch, side)
            keys[f] = (tg_, wv)
    # the ring: in the tray until she takes it, in her fingers, gone under her cuff
    if t < th0 + 0.18 or MH_R.get(f) is None:
        stolen.location = RING_ON() + TRAY["rings"].location - DST["rings"] if t < th1 else V(0, 0, -20)
    elif t < th1 - 0.05:
        stolen.location = MH_R[f] - V(0, 0, 0.03)
    else:
        stolen.location = V(0, 0, -20)
    stolen.keyframe_insert("location", frame=f)
    lit = th0 + 0.3 <= t <= th1 - 0.15
    glint.location = stolen.location + V(0, 0.045, 0.02) if lit else V(0, 0, -20)
    glint.keyframe_insert("location", frame=f)
for (w, side), (e, c, keys) in IKT.items():
    for f in sorted(keys):
        tg_, wv = keys[f]
        if tg_ is not None:
            e.location = tg_
            e.keyframe_insert("location", frame=f)
        c.influence = wv
        c.keyframe_insert("influence", frame=f)
for ob_ in (stolen, glint):                          # the ring (and its glint) jump, no sliding in from z -20
    for fc in cast_fcurves(ob_):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"

# Mom's bag on her left forearm
sc.frame_set(fr(1.0))
bpy.context.view_layer.update()
fa = MO.rig.matrix_world @ MO.rig.pose.bones["lowerarm_l"].matrix
fwm = body_fwd(MO)
bag.parent, bag.parent_type, bag.parent_bone = MO.rig, "BONE", "lowerarm_l"
bpy.context.view_layer.update()
bag.matrix_world = Matrix.Translation(fa.translation + (fa.to_3x3() @ Vector((0, 0.12, 0))) - V(0, 0, 0.2)) @ \
    Matrix.Rotation(math.atan2(fwm.y, fwm.x) - math.pi / 2, 4, "Z")

# who is in the shop
for w, vs in VIS.items():
    for o in CH[w].objects:
        if o.type not in ("MESH", "CURVE", "CURVES"):
            continue
        for t, v in vs:
            o.hide_render = not v
            o.keyframe_insert("hide_render", frame=max(1, fr(t)))

# the door: opens for the courier and the woman; the magnetic lock at LOCK
door = S["door"]
for t, a in ((0, 0), (29.9, 0), (30.7, 78), (32.9, 78), (33.9, 0)):
    door.rotation_euler = (0, 0, math.radians(a))
    door.keyframe_insert("rotation_euler", frame=max(1, fr(t)))
led = P.sphere(S["lock"].location + V(-0.07, -0.03, 0), 0.008, P.emit("Lock LED", (1.0, 0.04, 0.03), 40), "Lock LED")
for t, v in ((0, True), (C.LOCK, False)):
    led.hide_render = v
    led.keyframe_insert("hide_render", frame=max(1, fr(t)))

# ------------------------------------------------------------------ heads look at what matters
for o in MESHES:
    o.hide_viewport = True
HP = {w: (lambda ch=ch: head_pos(ch)) for w, ch in CH.items()}
TRAYP = {k: (lambda k=k: TRAY[k].location + V(0, 0, 0.03)) for k in TRAY}
MIRRORP = lambda: V(0.0, 5.9, 1.4)                                      # noqa: E731
DOORP = lambda: V(1.9, 0.0, 1.5)                                        # noqa: E731
MONP = lambda: V(1.6, 5.5, 1.2)                                         # noqa: E731
CASEW = lambda: V(-2.8, 1.9, 1.5)                                       # noqa: E731
GROUP = lambda: V(-0.2, 3.05, 1.55)                                    # noqa: E731
ADDR = {"rezaei": "group", "mom": "rezaei", "mahsa": "rezaei", "arin": "rezaei", "kazemi": "rezaei",
        "courier": "rezaei", "lady": "rezaei"}


def pt(name):
    return GROUP if name == "group" else HP[name]


def look_of(w, t):
    """what w looks at, at time t (a callable -> point, or None = straight ahead)"""
    if w == "kazemi" and (t < 21.5 or 24.4 < t < 31.0):
        return CASEW
    if t < 3.0:
        return MIRRORP if w != "rezaei" else GROUP
    if w == "rezaei":
        for k, (tp, tc, tl, td) in TT.items():
            if tp - 0.6 <= t <= td + 0.2:
                return TRAYP[k]
        if 30.6 <= t < 31.6:
            return DOORP
        if 31.6 <= t < 39.6:
            return HP["courier"] if t < 34.1 or t > 36.3 else HP["lady"]
        if 41.3 <= t < 45.5:
            return TRAYP["rings"]
        if 47.9 <= t < 50.3:
            return HP["courier"]
        if t >= 83.7:
            return MONP
    if w == "mahsa":
        if TRY[0] - 0.3 <= t <= TRY[3]:
            return lambda: try_b.matrix_world.translation
    if 30.4 <= t < 34.0 and w not in ("courier", "lady"):
        return DOORP if t < 31.8 else HP["courier"]
    if 36.3 <= t < 41.0 and w not in ("rezaei", "courier"):              # everyone watches the seller sign
        return HP["courier"] if w != "lady" else HP["rezaei"]
    if 42.0 <= t < 47.9 and w != "rezaei":
        return HP["rezaei"]
    if 47.9 <= t < 50.3 and w != "courier":
        return HP["courier"]
    # the speaker: looks at whom they talk to; everyone else at the speaker
    cur = None
    for a, b, who, _ in C.LINES:
        if a - 0.2 <= t <= b + 0.6:
            cur = who
    if cur is None:
        return None
    if cur == w:
        tgt = ADDR.get(w, "rezaei")
        if w == "rezaei" and t > 75.0:                                   # he scans the suspects
            return [HP["mahsa"], HP["mom"], HP["arin"], HP["kazemi"], HP["lady"]][int((t - 75.2) / 1.1) % 5]
        return pt(tgt)
    return HP[cur]


NECKT = {}
for w, ch in CH.items():
    tg = P.empty(f"{w} look target")
    for bone, infl in (("neck_01", 0.45), ("head", 1.0)):
        pb = ch.rig.pose.bones[bone]
        fwd = pb.bone.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0))
        ax = max((("TRACK_X", fwd.x), ("TRACK_NEGATIVE_X", -fwd.x), ("TRACK_Z", fwd.z), ("TRACK_NEGATIVE_Z", -fwd.z)),
                 key=lambda a_: a_[1])[0]
        c = pb.constraints.new("LOCKED_TRACK")
        c.target, c.lock_axis, c.track_axis, c.influence = tg, "LOCK_Y", ax, infl
    NECKT[w] = tg
prev = {w: None for w in CH}
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    for w, ch in CH.items():
        cur = look_of(w, t)
        hp = head_pos(ch)
        bf = body_fwd(ch)
        p = cur() if cur else None
        want = (p - hp) if p is not None else bf.copy()
        flat = Vector((want.x, want.y, 0))
        if flat.length < 1e-4:
            flat = bf.copy()
        ang = bf.xy.angle_signed(flat.xy)
        ang = max(-math.radians(78), min(math.radians(78), ang))
        c_, s_ = math.cos(-ang), math.sin(-ang)
        d = Vector((bf.x * c_ - bf.y * s_, bf.x * s_ + bf.y * c_, 0)).normalized()
        d.z = max(-0.6, min(0.5, want.normalized().z)) if p is not None else -0.05
        d = d if prev[w] is None else prev[w].lerp(d, 0.25).normalized()
        prev[w] = d
        NECKT[w].location = hp + d * 2.0
        NECKT[w].keyframe_insert("location", frame=f)
for o in MESHES:
    o.hide_viewport = not o["vis"]

# ------------------------------------------------------------------ faces: lips (the user's voices when they arrive)
LS = lipsync.Voices(fps=FPS)
VOICES = os.path.join(HERE, "voices")
HAVE = []
for n, (a, b, who, _) in enumerate(C.LINES, 1):
    pth = os.path.join(VOICES, f"L{n:02d}.wav")
    if os.path.exists(pth):
        LS.add(who, pth, start=a)
        HAVE.append(n)
print("VOICES", HAVE, flush=True)
LN = {w: [(a, b, n) for n, (a, b, who, _) in enumerate(C.LINES, 1) if who == w] for w in CH}


def talking(w, t):
    for a, b, n in LN[w]:
        if a <= t <= b + 1.5:
            if n in HAVE:
                return LS.level(w, t)
            return a <= t <= b
    return False


GONE = 45.5
WORRY = {"rezaei": [(0, 0.0), (42.6, 0.6), (GONE, 2.0), (51.0, 1.5), (75.0, 1.8)],
         "mom": [(0, 0.0), (GONE + 0.3, 1.2), (57.0, 1.6)], "mahsa": [(0, 0.0), (36.6, 0.5), (38.4, 0.0),
                                                                       (GONE + 0.3, 1.3)],
         "arin": [(0, 0.4), (19.0, 0.2), (29.0, 0.8), (31.0, 0.3), (GONE + 0.3, 1.4), (60.0, 1.9)],
         "kazemi": [(0, 0.0), (GONE + 0.5, 0.8), (64.0, 1.4)], "courier": [(0, 0.3), (48.8, 1.3)],
         "lady": [(0, 0.0), (GONE + 0.4, 1.0), (53.0, 1.8)]}
SMILE = {"rezaei": [(0, 0.8), (36.3, 0.3), (42.0, 0.0)], "mom": [(0, 0.7), (GONE, 0.0)],
         "mahsa": [(0, 0.8), (GONE, 0.0)], "arin": [(0, 0.2), (GONE, 0.0)], "kazemi": [(0, 0.0)],
         "courier": [(0, 0.0)], "lady": [(0, 0.3), (GONE, 0.0)]}


def step(Ls, t):
    v = 0.0
    for a_, x in Ls:
        if t >= a_:
            v = x
    return v


for w, ch in CH.items():
    sk = ch.body.data.shape_keys
    for f in FR:
        t = tof(f)
        st = dict(t=t, seed=ch.seed, worry=step(WORRY.get(w, []), t), smile=step(SMILE.get(w, []), t),
                  talking=talking(w, t), zombie=0.0, scream=0.0)
        for kname, val in anim.face(st).items():
            if kname in ch.keys:
                ch._put(sk, f'key_blocks["{kname}"].value', 0, f, max(0.0, min(1.0, val)))
    ch.flush()

# ------------------------------------------------------------------ light: evening shop; the monitor lights his face
mon_l = P.area_light((1.6, 5.2, 1.25), (1.55, 4.9, 1.6), 0.0, size=0.5, size_y=0.3, color=(0.7, 0.82, 1.0),
                     name="Monitor glow")
for t, e in ((0, 0.0), (84.0, 0.0), (85.2, 28.0)):
    mon_l.data.energy = e
    mon_l.data.keyframe_insert("energy", frame=max(1, fr(t)))
arc = bpy.data.objects["Arcade light"]                     # the arcade dims a little after the lock (evening, late)
for t, e in ((0, arc.data.energy), (C.LOCK, arc.data.energy), (C.LOCK + 4.0, arc.data.energy * 0.55)):
    arc.data.energy = e
    arc.data.keyframe_insert("energy", frame=max(1, fr(t)))

# ------------------------------------------------------------------ cameras: the shot list
HC = {w: (lambda ch=ch: head_pos(ch) + Vector((0, 0, -0.08))) for w, ch in CH.items()}


def fwd_of(facing):
    a = math.radians(facing)
    return V(-math.sin(a), math.cos(a))


def face(w, dist=0.95, side=0.22, h=0.02, lens=48, fixed_fwd=None):
    """a close shot of w's face from in front of them (position fixed at the shot start)"""
    def start():
        ch = CH[w]
        fw = fixed_fwd or body_fwd(ch)
        rt = Vector((fw.y, -fw.x, 0))
        return HC[w]() + fw * dist + rt * side + V(0, 0, h)
    return dict(kind="face", start=start, tgt=HC[w], lens=lens)


def fixed(p0, tgt, lens=35, p1=None):
    return dict(kind="fixed", p0=V(*p0), p1=V(*(p1 or p0)), tgt=tgt, lens=lens)


def orbit(c, r, h, a0, a1, lens=30, tgt=None):
    return dict(kind="orbit", c=c, r=r, h=h, a0=a0, a1=a1, lens=lens, tgt=tgt or c)


def L(f_):
    return lambda: f_


SHOTS = [
    (0.0, fixed((3.3, -3.7, 2.3), L(V(0.6, 2.2, 1.9)), 26, p1=(2.0, -0.45, 1.7))),     # the arcade -> the shop
    (3.0, fixed((-0.1, 2.35, 1.72), HC["rezaei"], 45)),                                 # over the customers: welcome
    (5.6, face("mom", side=0.25)),
    (8.6, face("mahsa", side=-0.2)),
    (10.3, orbit(lambda: DST["sets"], 0.45, 0.5, 70, 115, 32)),                     # top-down over the sets tray
    (14.0, face("arin", side=0.22, lens=45)),
    (18.2, fixed((0.4, 3.22, 1.13), HC["rezaei"], 30)),                                 # low, along the counter glass
    (20.4, fixed((0.35, 3.3, 1.42), TRAYP["rings"], 40)),
    (21.6, fixed((-1.5, 3.0, 1.6), HC["kazemi"], 40)),
    (24.0, orbit(lambda: V(-0.6, 3.5, 1.0), 2.3, 1.85, -125, -80, 24)),               # high wide orbit
    (26.6, face("mahsa", dist=0.85, side=0.3, h=-0.12, lens=40)),
    (29.0, face("arin", side=-0.2, lens=50)),
    (30.5, fixed((0.4, 2.3, 1.65), DOORP, 30)),                                         # the door: two people come in
    (31.8, fixed((2.05, 3.95, 1.68), HC["courier"], 38)),                               # the courier walks up
    (34.0, face("lady", side=0.2, lens=48, fixed_fwd=fwd_of(LA_TO))),
    (36.0, fixed((-0.12, 1.8, 2.0), L(V(0.0, 8.35, 1.18)), 95, p1=(-0.12, 2.0, 1.98))),  # THE wide shot: high, right behind
    # Mahsa (her back hides her hands; only the mirror over her head shows them)
    (39.6, fixed((1.3, 2.55, 1.6), HC["rezaei"], 38)),
    (42.0, fixed((0.1, 3.2, 1.78), TRAYP["rings"], 32, p1=(0.1, 3.32, 1.62))),     # top-down: counting
    (45.3, face("rezaei", side=-0.15, lens=50)),
    (47.9, fixed((-0.5, 5.15, 1.85), L(V(1.9, 0.3, 1.3)), 28)),                        # behind him: the whole shop
    (48.6, fixed((0.6, 2.3, 1.75), L(V(2.0, 0.3, 1.6)), 30)),                          # the courier at the locked door
    (50.5, face("courier", side=0.2, fixed_fwd=fwd_of(CO_TO))),
    (53.0, face("lady", side=-0.25, fixed_fwd=fwd_of(LA_TO))),
    (55.1, face("mahsa", side=0.22)),
    (57.0, face("mom", side=-0.2)),
    (60.2, face("arin", dist=1.6, side=0.15, h=-0.3, lens=32)),
    (64.2, face("kazemi", side=0.2, lens=45, fixed_fwd=fwd_of(KA_C))),
    (68.5, face("mahsa", side=-0.25, lens=50)),
    (71.8, dict(face("mom", dist=1.5, side=-0.4, h=0.05, lens=33), tgt=lambda: (HC["mom"]() + bag.matrix_world.translation) / 2)),
    (75.2, face("rezaei", dist=1.0, side=0.15, h=-0.5, lens=30)),                      # low angle: the angry seller
    (80.1, face("kazemi", side=-0.18, lens=55, fixed_fwd=fwd_of(KA_C))),
    (83.5, fixed((0.35, 3.75, 1.75), HC["rezaei"], 35)),
    (85.3, fixed((1.4, 5.24, 1.64), HC["rezaei"], 30, p1=(1.44, 5.2, 1.63))),          # his face in the monitor light
]
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.sensor_width, cam.data.clip_start = 36, 0.03
for o in MESHES:
    o.hide_viewport = True
d_prev = q_prev = None
cur_i, cache = -1, {}
for f in FR:
    t = tof(f)
    sc.frame_set(f)
    i = max(k for k, (a_, _) in enumerate(SHOTS) if t >= a_ - 1e-6)
    a_, sh = SHOTS[i]
    b_ = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END
    u = seg(t, a_, b_) * 0.4 + 0.6 * (t - a_) / max(0.01, b_ - a_)
    cut = i != cur_i
    if cut:
        cur_i = i
        cache = {}
    if sh["kind"] == "face":
        if "p" not in cache:
            cache["p"] = sh["start"]()
        pos = cache["p"]
        tg = sh["tgt"]()
    elif sh["kind"] == "fixed":
        pos = sh["p0"].lerp(sh["p1"], u)
        tg = sh["tgt"]()
    else:
        a = math.radians(sh["a0"] + (sh["a1"] - sh["a0"]) * u)
        c0 = sh["c"]()
        pos = c0 + V(sh["r"] * math.cos(a), sh["r"] * math.sin(a), sh["h"])
        tg = sh["tgt"]()
    pos = pos + Vector((0.003 * math.sin(t * 1.3), 0.002 * math.sin(t * 1.7 + 1), 0.003 * math.sin(t * 1.1 + 2)))
    want = (tg - pos).normalized()
    d = want if (d_prev is None or cut) else d_prev.lerp(want, 0.18).normalized()
    d_prev = d
    q = d.to_track_quat("-Z", "Y")
    if q_prev is not None and q_prev.dot(q) < 0:
        q.negate()
    q_prev = q
    cam.location = pos
    cam.rotation_quaternion = q
    cam.data.lens = sh["lens"]
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
for fc in cast_fcurves(cam) + cast_fcurves(cam.data):     # hard cuts: no blending between two shots
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
for o in MESHES:
    o.hide_viewport = not o["vis"]

# ------------------------------------------------------------------ render settings, stills, save
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.frame_set(F0)
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.use_persistent_data = True
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
if "--probe" in args:
    for tt in args[args.index("--probe") + 1].split(","):
        sc.frame_set(fr(float(tt)))
        for w, ch in CH.items():
            print("PROBE", tt, w, tuple(round(v, 2) for v in head_pos(ch)), round(math.degrees(math.atan2(
                -body_fwd(ch).x, body_fwd(ch).y))), flush=True)
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for item in args[args.index("--still") + 1].split(","):
        tt = float(item)
        sc.frame_set(fr(tt))
        sc.render.filepath = os.path.join(HERE, "test", f"still_{tt:06.2f}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "film.blend"), compress=True)
print("FILM DONE", F0, F1, flush=True)
