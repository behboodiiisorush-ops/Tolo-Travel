"""«تایتانیک» — the film, first-person POV of Arian (the camera is his eyes; his own hands in frame), in parts.
Story / times: captions.py. Cast: cast_titanic.blend (build_cast.py). Set: ship_set.py. Pipeline = blender/armband/.
    ../cast/bpy.sh film.py --part 3 --still 46,53      test stills (seconds) -> test/p3_<t>.png
    ../cast/bpy.sh film.py --part 3 --save             -> parts/part3.blend   (render_part.py renders it)
"""
import bpy, sys, os, math, random
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
args = sys.argv
PART = int(args[args.index("--part") + 1])
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cast_titanic.blend"))
import mocap              # noqa: E402
import props as P         # noqa: E402
import anim               # noqa: E402
import cast               # noqa: E402
import mpfb_tools as MT   # noqa: E402
import ship_set as S      # noqa: E402
import captions as C      # noqa: E402

FPS = 24
sc = bpy.context.scene
sc.render.fps = FPS
T0, T1 = C.PARTS[PART]
F0 = int(round(T0 * FPS)) + 1
F1 = int(round(T1 * FPS)) if PART < max(C.PARTS) else int(round(C.FILM_END * FPS)) + 1
sc.frame_start, sc.frame_end = F0, F1
FR = range(F0, F1 + 1)
MOC = os.path.join(HERE, "..", "mocap")
RND = random.Random(5)
DX = S.DX


def fr(t):
    """story time -> frame (the timeline is stretched to the voice takes: captions.real)"""
    return int(round(C.real(t) * FPS)) + 1


def tof(f):
    """frame -> story time"""
    return C.story((f - 1) / FPS)


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


CLIP = {}


def clip(name):
    if name not in CLIP:
        CLIP[name] = mocap.load(os.path.join(MOC, name + ".fbx"))
    return CLIP[name]


YAW = {}


def yaw_table(name):
    """the clip's own turning (jog_in_circle runs round a circle), so act() can turn the body back."""
    if name in YAW:
        return YAW[name]
    cl = clip(name)
    arm = cl.arm
    hips = arm.pose.bones[0]
    out, prev, acc = [], None, 0.0
    for f in range(int(cl.first), int(cl.last) + 1):
        bpy.context.scene.frame_set(f)
        v = (arm.matrix_world @ hips.matrix).to_3x3() @ Vector((0, 0, 1))
        a = math.degrees(math.atan2(v.x, v.y))
        if prev is not None:
            acc += (a - prev + 180) % 360 - 180
        prev = a
        out.append(acc)
    YAW[name] = (out, cl.fps, cl.seconds)
    return YAW[name]


def yaw_comp(name, s):
    out, fps_, secs = yaw_table(name)
    s = s % secs
    i = min(len(out) - 1, int(s * fps_))
    return out[i]


# ------------------------------------------------------------------ set
SET = S.build()

# ------------------------------------------------------------------ characters
RIGS = {o["nb_who"]: o for o in bpy.data.objects if o.type == "ARMATURE" and "nb_who" in o}


def objects_of(rig):
    return [o for o in bpy.data.objects if o == rig or o.parent == rig or (o.parent and o.parent.parent == rig)]


def wrap(rig):
    ch = object.__new__(cast.Character)
    ch.key, ch.rig = rig["nb_key"], rig
    ch.body = bpy.data.objects[rig["nb_body"]]
    ch.name, ch.seed = ch.body.name, int(rig["nb_seed"])
    ch.keys = [k.name for k in ch.body.data.shape_keys.key_blocks]
    ch.objects = objects_of(rig)
    ch.d = {}
    return ch


CH = {w: wrap(r) for w, r in RIGS.items()}
CLOSE = ("arian", "lena", "officer", "crew", "pax0")
for w, ch in CH.items():
    lvl = 1 if w in CLOSE else 0
    for o in ch.objects:
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.levels, m.render_levels = 0, lvl
ME = CH["arian"]                  # the camera is Arian's eyes: his head is never seen
for o in list(ME.objects):
    if o.type in ("MESH", "CURVE") and o is not ME.body and not any(s_ in o.name.lower() for s_ in ("sweater", "trousers", "sneaker")):
        bpy.data.objects.remove(o, do_unlink=True)
for o in list(bpy.data.objects):            # surface-deformed brows lose their bind and float near the origin
    if o.type == "MESH" and any(m.type == "SURFACE_DEFORM" and m.target is not CH["lena"].body for m in o.modifiers):
        bpy.data.objects.remove(o, do_unlink=True)
ME.objects = objects_of(ME.rig)
_md = ME.body.modifiers.new("Hide my head", "MASK")
_md.vertex_group, _md.invert_vertex_group, _md.threshold = "head", True, 0.05
PAX = [f"pax{i}" for i in range(6)] + [f"crowd{i}" for i in range(4)]       # passengers (gate, then the deck)
BAND_ = [f"crowd{i}" for i in range(4, 8)]                                   # the band on deck (black)
A, L = CH["arian"], CH["lena"]

# ------------------------------------------------------------------ life jackets (bound to the chest)
vest_m = P.mat("Life jacket", (0.95, 0.93, 0.86), 0.8)
strap_m = P.mat("Life jacket strap", (0.35, 0.25, 0.15), 0.8)


def life_vest(ch, sx, sy, sz):
    bpy.context.view_layer.update()
    h, tl = MT.bone_world(ch.rig, "spine_03"), MT.bone_world(ch.rig, "spine_03", tail=True)
    c = h.lerp(tl, 0.3)
    parts = []
    fwd = Vector((0, -1, 0))
    for dy, nm in ((-1, "front"), (1, "back")):
        o = P.box(c + Vector((0, dy * sy * 0.5, 0)), (sx, sy * 0.45, sz), vest_m, f"{ch.name} life jacket {nm}", bevel=0.02)
        parts.append(o)
    parts.append(P.box(c + Vector((0, -sy * 0.75, -sz * 0.15)), (sx * 1.02, 0.02, 0.04), strap_m, f"{ch.name} strap"))
    for o in parts:
        MT.attach(o, ch.rig, "spine_03")
        ch.objects.append(o)
    return parts


VEST = {"arian": life_vest(A, 0.36, 0.28, 0.3), "lena": life_vest(L, 0.27, 0.22, 0.24)}

# ------------------------------------------------------------------ tracks: (t, (x, y)) waypoints, piecewise linear
SEAT_A, SEAT_L = (-1.05, -2.45), (1.05, -2.35)
A_TRACK = [(0.0, SEAT_A), (C.STAND + 1.6, SEAT_A), (C.STAND + 2.4, (-0.8, -2.3)), (26.6, (-0.8, -2.3)),
           (27.4, (-0.1, -1.05)), (28.2, (-0.1, -0.9)), (28.9, (-0.25, 0.6)), (C.GATE, (-0.2, 14.9)),
           (C.BACK, (-0.2, 14.9)), (51.0, (0.6, 6.2)), (C.STAIRS, (1.3, 6.2)), (55.8, (6.3, 6.2)),
           (C.CUT, (6.6, 6.2)),
           # the boat deck
           (C.CUT + 0.001, (DX - 4.3, 0.0)), (58.5, (DX - 2.2, 1.8)), (65.4, (DX - 2.2, 1.8)), (72.0, (DX + 2.6, 17.5)),
           (76.0, (DX + 3.0, 18.3)), (92.0, (DX + 3.0, 18.3)), (93.4, (DX + 4.0, 20.2)), (C.STORY_END + 1, (DX + 4.0, 20.2))]
L_TRACK = [(0.0, SEAT_L), (15.8, SEAT_L), (17.2, (0.55, -1.15)), (27.0, (0.55, -1.15)), (28.2, (0.25, -0.5)),
           (28.9, (0.4, 1.0)), (C.GATE, (0.25, 15.0)), (45.6, (0.25, 15.0)), (51.6, (0.55, 7.3)), (52.8, (1.4, 6.3)),
           (C.CUT, (5.2, 6.3)),
           (C.CUT + 0.001, (DX - 4.8, 0.5)), (58.8, (DX - 1.9, 2.9)), (65.8, (DX - 1.9, 2.9)), (72.4, (DX + 2.3, 18.8)),
           (88.4, (DX + 2.3, 18.8)), (90.4, (DX + 5.0, 21.2)), (C.STORY_END + 1, (DX + 5.0, 21.2))]
OFFICER = Vector((DX + 5.5, 22.7, 0))
CREW = Vector((0.1, 17.1, 0))


def stair_h(p):
    """height of the floor under p: the side stairs rise along +x (smoothed ramp, not single steps)"""
    if p.x < 50 and S.ST_Y0 - 0.2 < p.y < S.ST_Y1 + 0.2:
        return max(0.0, min(S.ST_H, (p.x - S.ST_X0 + 0.1) / (S.ST_X1 - S.ST_X0) * S.ST_H))
    return 0.0


def track_at(tr, t):
    if t <= tr[0][0]:
        p = Vector((*tr[0][1], 0))
    else:
        p = Vector((*tr[-1][1], 0))
        for (a, pa), (b, pb) in zip(tr, tr[1:]):
            if t <= b:
                u = (t - a) / max(b - a, 1e-6)
                p = Vector((pa[0] + (pb[0] - pa[0]) * u, pa[1] + (pb[1] - pa[1]) * u, 0))
                break
    p.z = stair_h(p)
    return p


def heading(v, default):
    return math.degrees(math.atan2(-v.x, v.y)) if v.length > 1e-3 else default


def face_to(p, q):
    v = q - p
    return math.degrees(math.atan2(-v.x, v.y))


LIVE0 = max(1, F0 - 48)
JOG_SIGN = float(os.environ.get("JOG_SIGN", "1"))


def overl(t0, t1):
    a, b = max(fr(t0), LIVE0), min(fr(t1), F1)
    return (a, b) if b >= a else None


def act(ch, t0, t1, name, posf, facef, loop=True, blend=6, src=None, speed=1.0, smooth=0.25):
    """one motion segment: clip `name` from t0 to t1, body placed by posf(t) / facef(t) (degrees, 0 = +Y)."""
    o = overl(t0, t1)
    if not o:
        return
    a, b = o
    head = {}
    comp = name in ("jog_in_circle",)
    if comp:
        yaw_table(name)

    def place(j):
        t = tof(a + j)
        want = facef(t)
        if comp:
            want += JOG_SIGN * yaw_comp(name, s0 + j / FPS)
        prev = head.get("f", want)
        dd = (want - prev + 180) % 360 - 180
        head["f"] = prev + dd * smooth if abs(dd) < 120 else want
        p = posf(t)
        return (p.x, p.y, p.z), head["f"]
    s0 = (tof(a) - t0) * abs(speed) + (src if src is not None else (ch.seed % 5) * 0.2)
    if speed < 0:
        s0 = (src if src is not None else clip(name).seconds) - (tof(a) - t0)
    mocap.apply(ch, clip(name), start=a, length=b - a + 1, src_from=s0, loop=loop, in_place=True, place=place,
                blend=blend, speed=speed)


def along(tr, default=0.0):
    """facing along the track's direction of travel (default when standing)."""
    st = {}

    def f(t):
        v = track_at(tr, t + 0.15) - track_at(tr, t - 0.15)
        v.z = 0
        if 0.02 < v.length < 20:
            st["f"] = heading(v, default)
        return st.get("f", default)
    return f


def const(v):
    return lambda t: v


def at(p):
    return lambda t: Vector(p)


MESHES = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o.parent is not None]
for o in MESHES:
    o["vis"] = int(not o.hide_viewport)
    o.hide_viewport = True
print("KEYING bodies", flush=True)

apos = lambda t: track_at(A_TRACK, t)          # noqa: E731
lpos = lambda t: track_at(L_TRACK, t)          # noqa: E731
af = along(A_TRACK, -90.0)
lf = along(L_TRACK, 90.0)
DOOR_PT = Vector((0.0, -0.2, 0))

# --- Arian (me): on the bunk, up, vest, the door, run, the gate, back through the water, up the stairs; the deck
act(A, 0.0, C.STAND, "sitting_idle", apos, const(-90.0))
act(A, C.STAND, C.STAND + 2.3, "sit_to_stand", apos, const(-90.0), loop=False, blend=6, src=0.0)
act(A, C.STAND + 2.3, C.VESTS, "nervously_look_around", apos, lambda t: face_to(apos(t), lpos(t)), blend=8)
act(A, C.VESTS, 26.6, "reloading", apos, lambda t: face_to(apos(t), lpos(t)), blend=6, src=0.3)
act(A, 26.6, 27.4, "walking", apos, const(-20.0), blend=6)
act(A, 27.4, C.RUN, "opening_door_inwards", apos, const(0.0), loop=False, blend=6, src=0.4)
act(A, C.RUN, C.GATE + 0.4, "jog_in_circle", apos, af, blend=6)
act(A, C.GATE + 0.4, C.BACK, "nervously_look_around", apos, const(0.0), blend=8, src=1.0)
act(A, C.BACK, C.STAIRS, "walking", apos, af, blend=8, speed=0.85)
act(A, C.STAIRS, C.CUT + 0.5, "walking", apos, const(-90.0), blend=6)
act(A, C.CUT, 58.5, "walking", apos, af, blend=2)
act(A, 58.5, 65.4, "breathing_idle", apos, const(-20.0), blend=8)
act(A, 65.4, 72.0, "walking", apos, af, blend=6)
act(A, 72.0, 92.0, "breathing_idle", apos, lambda t: face_to(apos(t), OFFICER), blend=8)
act(A, 92.0, 93.4, "walking", apos, af, blend=6)
act(A, 93.4, C.STORY_END + 0.5, "breathing_idle", apos, lambda t: face_to(apos(t), lpos(t)), blend=8)

# --- Lena: on her bunk, up to the door, the vest, run with me, the gate, the water, the stairs; the deck, the boat
act(L, 0.0, 13.5, "sitting_idle", lpos, const(90.0), src=1.0)
act(L, 13.5, 15.8, "sit_to_stand", lpos, const(90.0), loop=False, blend=6, src=0.0)
act(L, 15.8, 17.2, "walking", lpos, lf, blend=6)
act(L, 17.2, C.VESTS, "terrified", lpos, lambda t: face_to(lpos(t), apos(t)) if t > 19.8 else face_to(lpos(t), DOOR_PT),
    blend=8, src=0.0)
act(L, C.VESTS, 27.0, "reloading", lpos, lambda t: face_to(lpos(t), apos(t)), blend=6, src=0.0)
act(L, 27.0, C.RUN, "walking", lpos, lf, blend=6)
act(L, C.RUN, C.GATE + 0.4, "jog_in_circle", lpos, lf, blend=6, src=0.3)
act(L, C.GATE + 0.4, 45.6, "terrified", lpos, lambda t: face_to(lpos(t), apos(t)) if t > 41.0 else 0.0, blend=8, src=2.0)
act(L, 45.6, C.CUT + 0.5, "walking", lpos, lf, blend=8, speed=0.8)
act(L, C.CUT, 58.8, "walking", lpos, lf, blend=2)
act(L, 58.8, 65.8, "nervously_look_around", lpos, lambda t: face_to(lpos(t), apos(t)), blend=8)
act(L, 65.8, 72.4, "walking", lpos, lf, blend=6)
act(L, 72.4, 77.6, "terrified", lpos, lambda t: face_to(lpos(t), apos(t)), blend=8, src=0.0)
act(L, 77.6, 80.4, "pointing", lpos, const(-60.0), loop=False, blend=6, src=0.0)
act(L, 80.4, 88.4, "nervously_look_around", lpos, lambda t: face_to(lpos(t), apos(t)), blend=8, src=1.0)
act(L, 88.4, 90.4, "walking", lpos, lf, blend=6)
act(L, 90.4, 97.9, "breathing_idle", lpos, lambda t: face_to(lpos(t), apos(t)), blend=8)
act(L, 97.9, C.STORY_END + 0.5, "crying", lpos, lambda t: face_to(lpos(t), apos(t)), blend=10, src=0.0)

# --- the crewman behind the gate, the officer at the boat
CR, OF = CH["crew"], CH["officer"]
act(CR, 0.0, 37.6, "breathing_idle", at(CREW), const(180.0))
act(CR, 37.6, 40.0, "dismissing_gesture", at(CREW), const(180.0), loop=False, blend=6, src=0.0)
act(CR, 40.0, C.STORY_END + 0.5, "looking_around", at(CREW), const(180.0), blend=8, src=0.0)
act(OF, 0.0, 86.8, "looking_around", at(OFFICER), const(95.0))
act(OF, 86.8, 89.9, "hands_forward_gesture", at(OFFICER), const(95.0), loop=False, blend=8, src=0.0)
act(OF, 89.9, 93.6, "breathing_idle", at(OFFICER), lambda t: face_to(OFFICER, lpos(t)), blend=8)
act(OF, 93.6, 96.7, "hands_forward_gesture", at(OFFICER), lambda t: face_to(OFFICER, apos(t)), loop=False, blend=6, src=0.0)
act(OF, 96.7, 110.0, "breathing_idle", at(OFFICER), lambda t: face_to(OFFICER, apos(t)), blend=8)
act(OF, 110.0, 112.3, "dismissing_gesture", at(OFFICER), lambda t: face_to(OFFICER, apos(t)), loop=False, blend=6, src=0.0)
act(OF, 112.3, C.STORY_END + 0.5, "breathing_idle", at(OFFICER), lambda t: face_to(OFFICER, apos(t)), blend=8)

# --- passengers: at the locked gate below, then on the boat deck around the lifeboat
GATE_SPOTS = [(-0.95, 15.6), (-0.6, 15.65), (0.62, 15.65), (0.95, 15.55), (-0.9, 15.05), (0.92, 15.0),
              (-0.85, 14.4), (0.85, 14.3), (-0.75, 13.7), (0.8, 13.6)]       # the middle stays open: we see the crewman
DECK_SPOTS = [(DX + 4.0, 17.0), (DX + 3.6, 20.3), (DX + 4.4, 24.4), (DX + 2.4, 23.0), (DX + 1.4, 20.6),
              (DX + 3.0, 26.0), (DX + 1.6, 16.4), (DX + 0.8, 24.0), (DX + 4.8, 19.0), (DX + 2.2, 14.8)]
GATE_ACTS = ["punching_bag", "terrified", "punching_bag", "nervously_look_around", "punching_bag", "terrified",
             "looking_around", "terrified", "nervously_look_around", "crying"]
DECK_ACTS = ["pointing", "terrified", "crying", "nervously_look_around", "looking_around", "terrified",
             "breathing_idle", "crying", "nervously_look_around", "looking_around"]
for k, w in enumerate(PAX):
    ch = CH[w]
    g, d = Vector((*GATE_SPOTS[k], 0)), Vector((*DECK_SPOTS[k], 0))
    act(ch, 0.0, C.CUT, GATE_ACTS[k], at(g), const(RND.uniform(-12, 12)), src=RND.uniform(0, 3))
    act(ch, C.CUT, C.STORY_END + 0.5, DECK_ACTS[k], at(d),
        const(face_to(d, OFFICER) + RND.uniform(-25, 25) if w != "pax0" else face_to(d, OFFICER)), blend=2,
        src=RND.uniform(0, 3))
for k, w in enumerate(BAND_):                       # the band keeps playing by the deckhouse
    p = Vector((DX - 4.1, 5.0 + k * 0.9, 0))
    act(CH[w], 0.0, C.STORY_END + 0.5, "reloading", at(p), const(-90.0), src=k * 0.7)
_p1 = CH["pax1"].rig                                 # pax1 steps aside so his head is not in my face at the boat
for _f, _d in ((2380, (0, 0, 0)), (2440, (-1.3, -0.8, 0))):
    _p1.delta_location = _d
    _p1.keyframe_insert("delta_location", frame=_f)

# ------------------------------------------------------------------ props in time
def key_vis(o, t_on, t_off):
    for t, v in ((0.0, False), (t_on, True), (t_off, False)):
        o.hide_render = not v
        o.keyframe_insert("hide_render", frame=max(1, fr(t)))


def mocap_fcurves(owner):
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


def noise(owner, path, index, strength, scale=2.0, phase=0.0):
    for fc in mocap_fcurves(owner):
        if fc.data_path == path and fc.array_index == index:
            m = fc.modifiers.new("NOISE")
            m.strength, m.scale, m.phase = strength, scale, phase


# life jackets: on the bunks, then on us
for o in SET["vests_bunk"]:
    key_vis(o, -1.0, C.VESTS + 0.4)
for w, parts in VEST.items():
    for o in parts:
        key_vis(o, C.VESTS + 0.3, C.STORY_END + 2)
        for tt, s_ in ((C.VESTS + 0.3, 0.4), (C.VESTS + 1.1, 1.0)):
            o.scale = (s_, s_, s_)
            o.keyframe_insert("scale", frame=fr(tt))

# the door opens into the cabin; my right hand is on the knob the whole way
hinge = SET["hinge"]
for tt, a_ in ((0.0, 0.0), (27.5, 0.0), (28.3, -100.0)):
    hinge.rotation_euler = (0, 0, math.radians(a_))
    hinge.keyframe_insert("rotation_euler", frame=max(1, fr(tt)))

# water: a puddle that spreads in under the door, then the corridor floods
pud = SET["puddle"]
for tt, s_ in ((0.0, 0.01), (14.0, 0.01), (19.5, 1.0), (27.0, 1.6)):
    pud.scale = (s_, s_, 1)
    pud.keyframe_insert("scale", frame=max(1, fr(tt)))
key_vis(pud, 14.0, C.CUT)
wat = SET["water"]
for tt, z in ((0.0, -0.05), (20.0, -0.05), (27.0, 0.03), (C.GATE, 0.14), (C.BACK, 0.3), (C.STAIRS, 0.46), (C.CUT, 0.55)):
    wat.location.z = z
    wat.keyframe_insert("location", index=2, frame=max(1, fr(tt)))

# lights: the crash makes them flicker; a few corridor lamps die later
for k, li in enumerate(SET["lamps"]):
    e0 = li.data.energy
    for tt, e in ((0.0, e0), (C.CRASH, e0), (C.CRASH + 0.15, e0 * 0.1), (C.CRASH + 0.5, e0 * 0.9)):
        li.data.energy = e
        li.data.keyframe_insert("energy", frame=max(1, fr(tt)))
    noise(li.data, "energy", 0, e0 * 0.35, 0.3 + 0.1 * k, RND.uniform(0, 50))
    if k in (3, 5):
        for tt, e in ((40.0 + k, e0 * 0.9), (40.3 + k, 0.0)):
            li.data.energy = e
            li.data.keyframe_insert("energy", frame=fr(tt))

# outside: the bow goes down (sea, stars and the far ship turn about the deck), distress rockets
out_ = SET["outside"]
for tt, a_ in ((0.0, 0.0), (C.TILT0, 0.0), (C.STORY_END + 1, 7.0)):
    out_.rotation_euler = (math.radians(a_), 0, 0)
    out_.keyframe_insert("rotation_euler", frame=max(1, fr(tt)))
flare_m = P.emit("Rocket", (1.0, 0.95, 0.85), 80.0)
spark_m = P.emit("Rocket star", (1.0, 0.92, 0.8), 40.0)
FLARES = [(C.FLARE, Vector((DX + 6.4, 30.0, 1.0)), Vector((DX + 14.0, 38.0, 58.0))),
          (89.0, Vector((DX + 6.4, 34.0, 1.0)), Vector((DX + 16.0, 44.0, 62.0)))]
for i, (t, a_, b_) in enumerate(FLARES):
    rk = P.sphere(a_, 0.25, flare_m, f"Rocket {i}", scale=(1, 1, 3))
    for tt, q in ((t, a_), (t + 1.6, b_)):
        rk.location = q
        rk.keyframe_insert("location", frame=fr(tt))
    key_vis(rk, t, t + 1.65)
    li = bpy.data.objects.new(f"Rocket light {i}", bpy.data.lights.new(f"Rocket light {i}", "POINT"))
    sc.collection.objects.link(li)
    li.location = b_
    li.data.color, li.data.shadow_soft_size = (1.0, 0.95, 0.85), 3.0
    for tt, e in ((t + 1.6, 0.0), (t + 1.7, 3.0e5), (t + 3.5, 1.4e5), (t + 6.5, 0.0)):
        li.data.energy = e
        li.data.keyframe_insert("energy", frame=fr(tt))
    for j in range(16):
        ang = 2 * math.pi * j / 16
        sp = P.sphere(b_, 0.35, spark_m, f"Rocket star {i}.{j}")
        end = b_ + Vector((math.cos(ang) * 9, math.sin(ang) * 9, RND.uniform(-2, 4)))
        for tt, q, s_ in ((t + 1.6, b_, 0.5), (t + 2.4, end, 1.0), (t + 6.0, end + Vector((0, 0, -14)), 0.2)):
            sp.location, sp.scale = q, (s_, s_, s_)
            sp.keyframe_insert("location", frame=fr(tt))
            sp.keyframe_insert("scale", frame=fr(tt))
        key_vis(sp, t + 1.6, t + 6.0)

# ------------------------------------------------------------------ necks and look targets
def neck_rig(ch):
    rig = ch.rig
    tgt = P.empty(f"{ch.name} neck target")
    for bone, infl in (("neck_01", 0.45), ("head", 1.0)):
        pb = rig.pose.bones[bone]
        fwd = pb.bone.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0))
        ax = max((("TRACK_X", fwd.x), ("TRACK_NEGATIVE_X", -fwd.x), ("TRACK_Z", fwd.z), ("TRACK_NEGATIVE_Z", -fwd.z)),
                 key=lambda a_: a_[1])[0]
        c = pb.constraints.new("LOCKED_TRACK")
        c.target, c.lock_axis, c.track_axis, c.influence = tgt, "LOCK_Y", ax, infl
    return tgt


def head_pos(ch):
    r = ch.rig
    return (r.matrix_world @ r.pose.bones["head"].matrix).translation + Vector((0, 0, 0.1))


def body_fwd(ch):
    v = ch.rig.matrix_world.to_3x3() @ Vector((0, -1, 0))
    v.z = 0
    return v.normalized() if v.length > 1e-4 else Vector((0, -1, 0))


def bone_pt(ch, bone, tail=False):
    r = ch.rig
    b = r.pose.bones[bone]
    return r.matrix_world @ (b.tail if tail else b.head)


def my_eye():
    hm = ME.rig.matrix_world @ ME.rig.pose.bones["head"].matrix
    return hm.translation + Vector((0, 0, 0.11)) + body_fwd(ME) * 0.09


def P_(v):
    return lambda: Vector(v)


def H_(w):
    return lambda: head_pos(CH[w])


def B_(w, bone="pelvis"):
    return lambda: bone_pt(CH[w], bone)


SPEAKER = Vector((1.5, -0.6, 2.0))
PUDDLE = Vector((0.0, -0.35, 0.0))
COR_AHEAD = Vector((0.0, 16.0, 1.3))
GATE_PT = Vector((0.0, 16.0, 1.1))
STAIR_FOOT = Vector((1.2, 6.2, 0.6))
STAIR_TOP = Vector((7.3, 6.2, 4.6))
BAND_PT = Vector((DX - 4.1, 6.4, 1.5))
BOAT_PT = Vector((DX + 7.5, 22.0, 1.2))
BOW_PT = Vector((DX + 3.0, 70.0, -1.0))
SKY_PT = Vector((DX + 14.0, 40.0, 50.0))
FAR_PT = Vector((DX + 2400.0, 27.0, -14.0))

LOOK = {
    "lena": [(0, "me"), (8.4, SPEAKER), (11.0, "me"), (15.0, PUDDLE), (19.8, "me"), (C.RUN, COR_AHEAD), (34.4, GATE_PT),
             (37.7, H_("crew")), (41.0, "me"), (45.6, None), (C.CUT, BAND_PT), (61.0, "me"), (65.8, None), (72.4, BOAT_PT),
             (74.8, "me"), (C.FLARE, SKY_PT), (82.0, "me"), (86.9, H_("officer")), (90.7, "me"), (93.8, H_("officer")),
             (97.9, "me")],
    "officer": [(0, None), (86.9, Vector((DX + 2.0, 20.0, 1.4))), (89.9, H_("lena")), (93.6, H_("arian")), (98.0, H_("lena")),
                (102.0, H_("arian"))],
    "crew": [(0, Vector((0.0, 14.0, 1.4))), (37.6, H_("arian")), (40.0, Vector((-0.6, 14.0, 1.2)))],
    "pax0": [(0, None), (C.CUT, H_("officer")), (69.3, "me"), (72.0, H_("officer"))],
}

# ------------------------------------------------------------------ the camera (my eyes) + my hands
CAM = [(0.0, H_("lena"), 0.25), (C.BELL, P_((0.0, -3.9, 1.55)), 0.2), (C.CRASH + 0.4, H_("lena"), 0.45),
       (8.4, P_(SPEAKER), 0.3), (11.6, H_("lena"), 0.3), (15.2, P_(PUDDLE), 0.3), (17.8, H_("lena"), 0.35),
       (23.8, H_("lena"), 0.35), (26.7, "knob", 0.45), (C.RUN, P_(COR_AHEAD), 0.35),
       (29.4, H_("lena"), 0.4), (30.4, P_(COR_AHEAD), 0.35), (34.4, P_(GATE_PT), 0.3), (35.6, H_("lena"), 0.35),
       (37.6, H_("crew"), 0.4), (41.2, H_("lena"), 0.35), (42.6, P_(STAIR_FOOT), 0.3), (46.2, H_("lena"), 0.35),
       (48.4, P_(STAIR_FOOT), 0.3), (C.STAIRS, P_(STAIR_TOP), 0.35), (52.6, H_("lena"), 0.4), (54.6, P_(STAIR_TOP), 0.35),
       (C.CUT, P_((DX + 2.0, 12.0, 1.4)), 1.0), (57.8, H_("lena"), 0.35), (59.4, P_(BAND_PT), 0.3), (63.4, H_("lena"), 0.3),
       (65.6, P_(BOAT_PT), 0.3), (69.4, H_("pax0"), 0.4), (72.4, P_(BOAT_PT), 0.3), (74.8, H_("lena"), 0.35),
       (76.0, P_(BOW_PT), 0.3), (C.FLARE + 0.3, P_(SKY_PT), 0.35), (81.5, H_("lena"), 0.35), (83.3, P_(FAR_PT), 0.3),
       (86.6, H_("officer"), 0.4), (90.5, H_("lena"), 0.4), (93.6, H_("officer"), 0.5), (97.7, H_("lena"), 0.4),
       (110.0, H_("officer"), 0.45), (113.6, H_("lena"), 0.35)]


def resolve(x):
    if x is None:
        return None
    if isinstance(x, str):
        if x == "me":
            return my_eye()
        if x == "vest":
            return my_eye() + body_fwd(ME) * 0.45 + Vector((0, 0, -0.55))
        if x == "knob":
            return SET["knob"].matrix_world.translation.copy()
    if callable(x):
        return x()
    return Vector(x)


cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.lens, cam.data.sensor_width, cam.data.clip_start = 14, 36, 0.04
fill = P.area_light((0, 0, 0), (0, 1, 0), 30, 1.2, (1.0, 0.85, 0.7), name="Face fill")
fill.parent = cam
fill.location = (0, 0.25, 0.1)
fill.rotation_euler = (0, 0, 0)

ik_r = ME.rig.pose.bones["lowerarm_r"].constraints.new("IK")
ik_l = ME.rig.pose.bones["lowerarm_l"].constraints.new("IK")
tg_r, tg_l = P.empty("My right hand target"), P.empty("My left hand target")
ik_r.target, ik_r.chain_count = tg_r, 2
ik_l.target, ik_l.chain_count = tg_l, 2
R_ON = [(0.0, 0.0), (27.2, 0.0), (27.6, 1.0), (C.GATE + 0.3, 1.0), (C.GATE + 0.8, 0.0), (45.2, 0.0), (45.8, 1.0),
        (C.CUT - 0.3, 1.0), (C.CUT, 0.0), (102.0, 0.0), (102.6, 1.0), (104.6, 1.0), (105.4, 0.0)]
L_ON = [(0.0, 0.0)]
for lst, c in ((R_ON, ik_r), (L_ON, ik_l)):
    for t, v in lst:
        c.influence = v
        c.keyframe_insert("influence", frame=max(1, fr(t)))

NECK = {w: neck_rig(CH[w]) for w in LOOK}
d_prev = q_prev = None
print("KEYING camera, hands, necks", flush=True)
for f in range(LIVE0, F1 + 1):
    t = tof(f)
    sc.frame_set(max(f, 1))
    cur, sp = CAM[0][1], CAM[0][2]
    for a_, x, s_ in CAM:
        if t >= a_:
            cur, sp = x, s_
    eye = my_eye()
    run = seg(t, C.RUN, C.RUN + 0.6) * (1 - seg(t, C.GATE, C.GATE + 0.4)) + 0.35 * seg(t, C.BACK, C.BACK + 0.5) * (1 - seg(t, C.CUT - 0.3, C.CUT))
    eye += Vector((0.025 * math.sin(t * 9.0), 0, 0.03 * abs(math.sin(t * 9.0)))) * run
    shake = math.sin(math.pi * seg(t, C.CRASH, C.CRASH + 1.6)) * 0.05
    eye += Vector((shake * math.sin(t * 61.0), shake * math.sin(t * 47.0), shake * 0.6 * math.sin(t * 53.0)))
    tp = resolve(cur)
    want = (tp - eye).normalized()
    low = -0.9 if cur in ("vest", "knob") or cur is CAM[5][1] else -0.5
    if 15.0 <= t <= 17.8:
        low = -0.85
    if want.z < low:
        hz = Vector((want.x, want.y, 0))
        hz = hz.normalized() if hz.length > 1e-4 else Vector((0, 1, 0))
        want = (hz * math.sqrt(1 - low * low) + Vector((0, 0, low))).normalized()
    if f == fr(C.CUT) or d_prev is None:
        d = want
    else:
        d = d_prev.lerp(want, sp).normalized()
    d_prev = d
    if f >= F0 - 1:
        cam.location = eye
        q = d.to_track_quat("-Z", "Y")
        if q_prev is not None and q_prev.dot(q) < 0:
            q.negate()
        q_prev = q
        cam.rotation_quaternion = q
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
    # my right hand: the knob, Lena's hand (running / wading / stairs), reaching for her at the boat
    if 27.0 <= t < 28.6:
        r = SET["knob"].matrix_world.translation + Vector((0, 0.03, 0))
    elif t < C.CUT:
        r = bone_pt(L, "hand_l", tail=True)
    else:
        r = bone_pt(L, "hand_r", tail=True).lerp(my_eye(), 0.25)
    tg_r.location = r
    tg_r.keyframe_insert("location", frame=max(f, 1))
    flat = Vector((d.x, d.y, 0)).normalized() if Vector((d.x, d.y, 0)).length > 1e-3 else Vector((0, 1, 0))
    tg_l.location = eye + flat * 0.3 + Vector((0, 0, -0.5))
    tg_l.keyframe_insert("location", frame=max(f, 1))
    # necks
    for w, tgt in NECK.items():
        cur_l = None
        for a_, x in LOOK[w]:
            if t >= a_:
                cur_l = x
        hp = head_pos(CH[w])
        p_ = resolve(cur_l)
        bf = body_fwd(CH[w])
        wv = (p_ - hp) if p_ is not None else bf.copy()
        fl_ = Vector((wv.x, wv.y, 0))
        if fl_.length < 1e-4:
            fl_ = bf.copy()
        ang = max(-math.radians(75), min(math.radians(75), bf.xy.angle_signed(fl_.xy)))
        c_, s2 = math.cos(-ang), math.sin(-ang)
        dd = Vector((bf.x * c_ - bf.y * s2, bf.x * s2 + bf.y * c_, 0)).normalized()
        dd.z = max(-0.6, min(0.6, wv.normalized().z)) if p_ is not None else 0.0
        tgt.location = hp + dd * 2.0
        tgt.keyframe_insert("location", frame=max(f, 1))

for o in MESHES:
    o.hide_viewport = not o["vis"]

# faces: fear + lips on their lines (copies share the face of their original)
WORRY = {"lena": [(0, 0.0), (C.CRASH, 1.4), (15.2, 1.8), (C.CUT, 1.6), (74.8, 1.9), (97.9, 2.0)],
         "officer": [(0, 0.6)], "crew": [(0, 0.3)], "pax0": [(0, 1.2)]}
SPEAK = {"lena": "lena", "officer": "officer", "crew": "crew", "pax0": "man"}
for w in ("lena", "officer", "crew") + tuple(f"pax{i}" for i in range(6)):
    ch = CH[w]
    sk = ch.body.data.shape_keys
    for f in FR:
        t = tof(f)
        v = 0.0
        for a_, x in WORRY.get(w, [(0, 0.6), (C.CRASH, 1.6)]):
            if t >= a_:
                v = x
        st = dict(t=t, seed=ch.seed, worry=v, talking=C.speaking(SPEAK.get(w, "-"), (f - 1) / FPS), zombie=0.0)
        for kname, val in anim.face(st).items():
            if kname in ch.keys:
                ch._put(sk, f'key_blocks["{kname}"].value', 0, f, max(0.0, min(1.0, val)))
    ch.flush()

# ------------------------------------------------------------------ light: warm cabin bulbs below; a cold night on deck
w_ = bpy.data.worlds.new("Night")
sc.world = w_
w_.use_nodes = True
bg = w_.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.012, 0.02, 0.05, 1.0)
bg.inputs["Strength"].default_value = 1.0
moon = bpy.data.objects.new("Moonlight", bpy.data.lights.new("Moonlight", "SUN"))
sc.collection.objects.link(moon)
moon.rotation_euler = (math.radians(55), 0, math.radians(-120))
moon.data.color = (0.55, 0.68, 1.0)
for tt, e in ((0.0, 0.0), (C.CUT - 0.05, 0.0), (C.CUT, 0.35)):
    moon.data.energy = e
    moon.data.keyframe_insert("energy", frame=max(1, fr(tt)))
deckfill = P.area_light((DX + 0.5, 20.0, 9.0), (DX + 0.5, 20.0, 0.0), 2200.0, 14.0, (0.75, 0.82, 1.0), name="Deck sky fill",
                        size_y=40.0)

# ------------------------------------------------------------------ render settings, stills, save
if os.environ.get("OBJCHK"):
    sc.frame_set(fr(float(os.environ["OBJCHK"])))
    dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.hide_render and any(k in o.name.lower() for k in ("brow", "lash", "hair")):
            oe = o.evaluated_get(dg)
            vs = [oe.matrix_world @ v.co for v in oe.data.vertices[:400]]
            if vs:
                c = sum(vs, Vector()) / len(vs)
                print("OBJ", o.name, tuple(round(x, 2) for x in c), flush=True)
sc.frame_set(F0)
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.render.use_persistent_data = True
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for tt in [float(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(fr(tt))
        sc.render.filepath = os.path.join(HERE, "test", f"p{PART}_{tt:06.2f}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    os.makedirs(os.path.join(HERE, "parts"), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "parts", f"part{PART}.blend"))
print("FILM PART DONE", PART, F0, F1, flush=True)
