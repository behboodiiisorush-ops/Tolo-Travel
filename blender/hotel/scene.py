"""«هتل هزار اتاق» — every character we have made, each in its own style, shut in one huge hotel by a flood.
Built per part (each part = its own .blend, only the people it needs):

    ../cast/bpy.sh scene.py --part hook --check            -> report/motion_hook.txt (must be CLEAN)
    ../cast/bpy.sh scene.py --part hook --still 40,90      -> test/hook_XXXX.png
    ../cast/bpy.sh scene.py --part hook --save             -> blend/hook.blend (render.py renders from it)
    ../cast/bpy.sh scene.py --part hook --preview a b step -> preview/p_XXXX.png (half size)

Parts: hook (Rezaei opens 199, killed as a shadow), arrive (the guests, the flood, the locked door), room (key 199 gone,
the empty room, the card), trial (the lobby court, the old judge, my notes), dark (lightning, a second shadow kill),
lift (the smudge over the button with no number). POV = «من» except the hook.
Bodies: Mixamo capture through cast/motion.py (Timeline + foot_lock + check); faces per style (guests.py).
facing: 0 = +Y, 90 = -X, 180 = -Y, -90 = +X.
"""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
import motion as MO               # noqa: E402
import props as P                 # noqa: E402
import guests as G                # noqa: E402
import hotel_set as S             # noqa: E402
from captions import LINES, END, BEATS, PARTS, speaking  # noqa: E402
from timing import W, Winv        # noqa: E402  story seconds <-> real seconds (the voices set the real lengths)

args = sys.argv
PART = args[args.index("--part") + 1]
FPS = 24
N = int(W(END) * FPS)
B = BEATS


def frR(tr):
    """frame of a real time"""
    return int(round(tr * FPS)) + 1


def fr(t):
    """frame of a story time (everything below is written in story seconds)"""
    return frR(W(t))


def TS(f):
    """story time of a frame"""
    return Winv((f - 1) / FPS)


T0, T1 = PARTS[PART]
FA, FB = fr(T0), min(N, fr(T1))
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = FA, FB
CLIPS = MO.load(["walking", "breathing_idle", "thinking", "nervously_look_around", "hands_forward_gesture",
                 "dismissing_gesture", "shaking_head_no", "head_nod_yes", "terrified", "reloading",
                 "opening_door_inwards", "double_dagger_stab", "zombie_dying", "getting_smashed", "pushing"])


def hsh(s_):
    return sum(map(ord, s_)) * 7919


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def face_to(p, q):
    return math.degrees(math.atan2(-(q[0] - p[0]), q[1] - p[1]))


# ------------------------------------------------------------------ sets
if PART in ("hook", "room"):
    S.room199()
if PART != "hook":
    S.lobby()
if PART == "lift":
    S.lift_panel()
O = S.OBJ
S.join_static()

# ------------------------------------------------------------------ who is in each part (library key / pahlevan)
KEYS = dict(me="realistic/me", mom="realistic/mom", rezaei="realistic/rezaei", killer="realistic/hunter",
            sadegh="pahlevan/sadegh", bahram="pahlevan/bahram", jafar="pahlevan/jafar", shahrokh="pahlevan/shahrokh",
            nina="studio/nina", elena="zombie_center/zc_elena", arian="realistic/arian", kazemi="realistic/kazemi",
            soldier="realistic/soldier", masked="realistic/masked", kian="cartoon/kian", mahsa="realistic/mahsa",
            # the rest of the guests: every other world we made
            nila="nila/nila", soroush="soroush/soroush", glasses="sheet/glasses", teacher="sheet/teacher",
            tmahsa="toon/mahsa", nika="zombie_center/zc_nika", hero="charsys/hero", elder="realistic/elder",
            child="realistic/child", fire="realistic/firekeeper", parian="puppets/arian")
CENTER = (0.0, 5.8)
LOBBY_ALL = ["me", "mom", "sadegh", "bahram", "jafar", "shahrokh", "nina", "elena", "arian", "kazemi", "soldier",
             "masked", "kian", "mahsa", "nila", "soroush", "glasses", "teacher", "tmahsa", "nika", "hero", "elder",
             "child", "fire", "parian"]
WHO = {"hook": ["rezaei", "killer"],
       "arrive": LOBBY_ALL,
       "room": ["me", "mom", "jafar", "kazemi", "bahram", "arian"],
       "trial": LOBBY_ALL,
       "dark": LOBBY_ALL + ["killer"],
       "lift": ["me"]}[PART]
CH = {}
for k in WHO:
    CH[k] = G.guest(KEYS[k])
    print("GUEST", k, CH[k].kind, flush=True)


def meshes_hidden(flag):
    """while building, frame_set should only evaluate the rigs, not 25 dressed bodies"""
    for g_ in CH.values():
        for o_ in g_.objects:
            if o_.type == "MESH":
                o_.hide_viewport = flag


meshes_hidden(True)

# ------------------------------------------------------------------ blocking helpers
WALK_V = 1.73


class Path:
    def __init__(self, pts):
        self.pts = pts

    def at(self, t):
        p = self.pts
        if t <= p[0][0]:
            return Vector(p[0][1]), p[0][2]
        for (t0, a, fa), (t1, b, fb) in zip(p, p[1:]):
            if t0 <= t <= t1:
                u = (t - t0) / max(1e-6, t1 - t0)
                d = (fb - fa + 180) % 360 - 180
                return Vector(a).lerp(Vector(b), u), fa + d * u
        return Vector(p[-1][1]), p[-1][2]

    def place(self, f0):
        return lambda j: (tuple(self.at(TS(f0 + j))[0]), self.at(TS(f0 + j))[1])


def still(x, y, facing):
    return Path([(0, (x, y, 0), facing), (END, (x, y, 0), facing)])


def walk_speed(path, t0, t1):
    pts = [p for p in path.pts if t0 <= p[0] <= t1]
    a, _ = path.at(t0)
    b, _ = path.at(t1)
    d = sum((Vector(q[1]) - Vector(p[1])).length for p, q in zip(pts, pts[1:])) or (b - a).length
    return max(0.45, min(1.25, d / max(0.1, W(t1) - W(t0)) / WALK_V))


CUTS = {"room": [fr(37.6)]}.get(PART, [])
TL = {k: MO.Timeline(CH[k], FPS, cuts=CUTS) for k in CH}
FACING = {}                           # who -> fn(story t) -> facing in degrees (from the last path given to act())
MOVING = {k: [] for k in CH}          # walking spans (no foot lock there)


def act(who, clip, t0, t1, path, blend=14, **kw):
    """one clip from t0 to t1 (seconds) along a path; long spans are cut into overlapping pieces."""
    t0, t1 = max(t0, T0), min(t1, T1)
    if t1 - t0 < 0.05:
        return
    FACING[who] = lambda t, p=path: p.at(t)[1]
    c = CLIPS[clip]
    sp = kw.get("speed", 1.0)
    src0 = kw.pop("src_from", 0.0)
    walking = (kw.get("in_place") and kw.get("loop")) or kw.pop("nolock", False)
    if walking:
        MOVING[who].append((t0, t1))
    a_r, b_r = W(t0), W(t1)                      # real seconds from here on
    avail = (c.seconds - src0) / sp
    pieces = [(a_r, b_r, src0)]
    if not walking and b_r - a_r > avail - 0.3:
        kw.pop("loop", None)
        piece = max(1.5, min(7.0, (c.seconds - 0.6) / sp))
        pieces, t, k = [], a_r, 0
        while t < b_r - 0.05:
            s0 = src0 if k == 0 else (0.3 + 0.37 * k) % max(0.31, c.seconds - piece * sp - 0.1)
            pieces.append((t, min(b_r, t + piece), s0))
            t += piece - 20 / FPS
            k += 1
    for k, (a, b, s0) in enumerate(pieces):
        f0, f1 = frR(a), min(FB, frR(b) + (20 if k < len(pieces) - 1 else 0))
        kk = dict(kw)
        kk["place"] = path.place(f0)
        bl = (blend if k == 0 else 20) if TL[who].segs else 0
        if f0 in CUTS:
            bl = 0
        TL[who].add(c, f0, f1 - f0 + 1, blend=bl, match=0.5 if bl else 0, src_from=s0, **kk)


def idle(who, path, t0=None, t1=None, src=0.0):
    act(who, "breathing_idle", T0 if t0 is None else t0, T1 if t1 is None else t1, path, src_from=src)


def walk(who, path, t0, t1, blend=12):
    act(who, "walking", t0, t1, path, in_place=True, loop=True, speed=walk_speed(path, t0, t1), blend=blend)


def gest(who, clip, t0, t1, path, speed=0.72, blend=24, **kw):
    """a gesture plays once over its span (slowed to fit, never cut into looping pieces: that made arms whip)"""
    span = W(min(t1, T1)) - W(max(t0, T0))
    c = CLIPS[clip]
    fit = (c.seconds - kw.get("src_from", 0.0) - 0.4) / max(0.5, span)
    if clip in ("nervously_look_around", "thinking", "reloading"):
        kw.setdefault("nolock", True)      # these captures shift weight and take small real steps: keep their feet
    act(who, clip, t0, t1, path, speed=max(0.4, min(speed, fit)), blend=blend, **kw)


LOOK_AT = {}       # who -> list of (t0, t1, target fn(t) -> Vector) for the head (not "me")
MOOD = {}          # who -> fn(t) -> dict(worry, angry, scream)
HIDE = {}          # who -> list of (t0, t1) invisible to the camera (shadow still cast)
PRESENT = {}       # who -> list of (t0, t1) present at all (render)

# ------------------------------------------------------------------ the parts
if PART == "hook":
    X0 = 40.0
    # he stands clear of the door's swing (hinge x 42.5, leaf 1 m) to open it, then steps into the doorway
    RZ = Path([(0, (43.0, 1.65, 0), 180), (0.3, (43.0, 1.65, 0), 180), (0.85, (43.28, 1.1, 0), 185),
               (1.9, (43.28, 1.1, 0), 185), (2.45, (43.05, 0.4, 0), 180), (3.9, (43.05, 0.4, 0), 180),
               (4.35, (43.0, 0.6, 0), 20), (4.95, (43.0, 1.4, 0), 0), (END, (43.0, 1.4, 0), 0)])
    act("rezaei", "breathing_idle", 0.0, 0.3, RZ)
    walk("rezaei", RZ, 0.3, 0.85)
    act("rezaei", "opening_door_inwards", 0.85, 1.9, RZ, blend=8, speed=1.0, in_place=True)
    walk("rezaei", RZ, 1.9, 2.45, blend=8)
    act("rezaei", "breathing_idle", 2.45, 3.9, RZ, blend=12, src_from=1.0)
    walk("rezaei", RZ, 3.9, 4.95, blend=10)
    act("rezaei", "breathing_idle", 4.95, 6.25, RZ, blend=12, src_from=2.0)       # he stares at the two shadows
    act("rezaei", "zombie_dying", 6.25, T1, RZ, blend=4, src_from=0.25, speed=0.7, nolock=True)
    KL = Path([(0, (39.6, -1.2, 0), -90), (4.7, (39.6, -1.2, 0), -90), (5.1, (41.6, -1.0, 0), -70),
               (5.45, (42.9, -0.3, 0), -15), (5.7, (43.0, 0.42, 0), 0), (END, (43.0, 0.42, 0), 0)])
    idle("killer", KL, 0.0, 4.7)
    walk("killer", KL, 4.7, 5.7, blend=8)                     # his shadow grows on the wall for a long second
    act("killer", "double_dagger_stab", 5.7, 7.6, KL, blend=6, speed=0.65, src_from=0.4, nolock=True)
    act("killer", "breathing_idle", 7.6, T1, KL, blend=16)
    HIDE["killer"] = [(0, END)]
    # POV of the victim: his own body stays (its shadow is on the wall); the head is not collapsed (the shadow
    # needs it): his materials cull back faces and the small head pieces are hidden from the camera only
    MOOD["rezaei"] = lambda t: dict(worry=0.3 if t < 2.6 else 1.2, scream=1.0 if 6.25 < t < 6.9 else 0.0)
    LOOK_AT["rezaei"] = [(0, 4.0, lambda t: Vector((43.0 - 1.8 * math.sin(t * 1.3), -2.0, 1.6)))]
    # the knife (only its shadow is seen), held in the right fist: a big kitchen-knife outline (wide blade, sharp
    # point, cross guard, handle). Two crossed flat profiles, so the shadow reads as a knife from any side.
    def knife_mesh():
        prof = [(-0.012, -0.13), (0.012, -0.13), (0.012, -0.012), (0.055, -0.012), (0.055, 0.008), (0.03, 0.008),
                (0.034, 0.2), (0.0, 0.36), (-0.03, 0.2), (-0.03, 0.008), (-0.055, 0.008), (-0.055, -0.012), (-0.012, -0.012)]
        vs, fs = [], []
        for ax in (0, 1):
            n0 = len(vs)
            vs += [((x, y, 0.0) if ax == 0 else (0.0, y, x)) for x, y in prof]
            fs.append(tuple(range(n0, n0 + len(prof))))
        me_ = bpy.data.meshes.new("Knife")
        me_.from_pydata(vs, [], fs)
        ob_ = bpy.data.objects.new("Knife", me_)
        sc.collection.objects.link(ob_)
        ob_.data.materials.append(P.mat("Blade", (0.8, 0.8, 0.82), 0.2, metal=1.0))
        sd_ = ob_.modifiers.new("thick", "SOLIDIFY")
        sd_.thickness = 0.004
        return ob_
    blade = knife_mesh()
    hilt = blade
    blade.parent, blade.parent_type, blade.parent_bone = CH["killer"].rig, "BONE", "hand_r"
    blade.matrix_parent_inverse.identity()
    kr = [float(v) for v in os.environ.get("KNIFE", "180,0,0").split(",")]
    blade.location = (0.0, -0.02, 0.03)
    blade.rotation_euler = tuple(math.radians(v) for v in kr)
    CH["killer"].objects += [blade]

elif PART == "arrive":
    ME = Path([(0, (-1.2, 2.4, 0), 0), (26.3, (-1.2, 2.4, 0), 0), (27.1, (-1.2, 2.4, 0), 55),
               (29.4, (-1.2, 2.4, 0), 55), (30.2, (-1.2, 2.4, 0), 170), (31.8, (-1.2, 2.4, 0), 170),
               (32.8, (-1.2, 2.4, 0), 10), (END, (-1.2, 2.4, 0), 10)])
    idle("me", ME, T0, 26.3)
    walk("me", ME, 26.3, 27.1, blend=10)
    idle("me", ME, 27.1, 29.4, src=1.0)
    walk("me", ME, 29.4, 30.2, blend=10)
    idle("me", ME, 30.2, 31.8, src=2.0)
    walk("me", ME, 31.8, 32.8, blend=10)
    idle("me", ME, 32.8, T1, src=3.0)
    MOM = still(-1.85, 2.75, -15)
    idle("mom", MOM, T0, 12.4)
    gest("mom", "thinking", 12.4, 15.4, MOM)
    idle("mom", MOM, 15.4, T1, src=1.5)
    # everyone stands near me (3 - 6 m), in little groups; nobody on a sofa (x +-4.2..5.0, y 3..5 and 7..9)
    POS = dict(sadegh=(0.6, 6.2), bahram=(2.0, 4.9), jafar=(2.9, 5.4), nina=(-2.9, 4.6), elena=(-0.9, 5.5),
               kazemi=(3.6, 3.2), shahrokh=(3.4, 7.4), soldier=(-3.9, 6.3), masked=(-5.6, 5.8), kian=(1.3, 3.5),
               mahsa=(2.2, 3.0), nila=(-2.2, 7.6), soroush=(-7.2, 2.9), glasses=(-3.6, 1.6), teacher=(5.6, 6.2),
               tmahsa=(2.6, 8.6), nika=(-3.4, 8.4), hero=(5.4, 1.4), elder=(-5.8, 9.6), child=(-5.2, 9.4),
               fire=(5.8, 9.4), parian=(6.6, 2.8))
    FACE = dict(kian=face_to(POS["kian"], POS["mahsa"]), mahsa=face_to(POS["mahsa"], POS["kian"]),
                soroush=90, elder=face_to(POS["elder"], POS["child"]), child=face_to(POS["child"], POS["elder"]))
    for k, p in POS.items():
        if k == "arian":
            continue
        fa_ = FACE.get(k, face_to(p, (-1.2, 2.4)))
        pth = still(p[0], p[1], fa_)
        if k == "sadegh":
            idle(k, pth, T0, 15.2)
            gest(k, "hands_forward_gesture", 15.2, 18.2, pth, speed=0.65)
            idle(k, pth, 18.2, T1, src=2.0)
        elif k == "bahram":
            idle(k, pth, T0, 18.0)
            gest(k, "hands_forward_gesture", 18.0, 21.2, pth)
            idle(k, pth, 21.2, T1, src=2.5)
        elif k == "nina":
            idle(k, pth, T0, 21.2)
            gest(k, "thinking", 21.2, 24.0, pth)
            idle(k, pth, 24.0, T1, src=1.0)
        elif k == "elena":
            idle(k, pth, T0, 23.8)
            gest(k, "nervously_look_around", 23.8, 26.6, pth)
            idle(k, pth, 26.6, T1, src=3.0)
        else:
            idle(k, pth, src=(hsh(k) % 50) / 10.0)
    AR = Path([(0, (1.0, 1.4, 0), face_to((1.0, 1.4), (-1.2, 2.4))), (26.5, (1.0, 1.4, 0), face_to((1.0, 1.4), (-1.2, 2.4))),
               (26.9, (1.0, 1.4, 0), 170),
               (28.9, (0.45, -1.35, 0), 180), (30.9, (0.45, -1.35, 0), 180), (31.6, (0.45, -1.2, 0), 20),
               (END, (0.45, -1.2, 0), 20)])
    POS["arian"] = (1.0, 1.4)
    idle("arian", AR, T0, 26.6)
    walk("arian", AR, 26.6, 28.9)
    act("arian", "opening_door_inwards", 28.9, 30.9, AR, blend=10, speed=1.1, in_place=True, nolock=True)
    walk("arian", AR, 30.9, 31.6, blend=10)
    idle("arian", AR, 31.6, T1, src=2.0)
    SPEAK_ORDER = [(12.4, "mom"), (15.2, "sadegh"), (18.0, "bahram"), (21.2, "nina"), (23.8, "elena"),
                   (26.4, "tv"), (29.8, "arian"), (31.6, "me")]

elif PART == "room":
    cut = 37.6
    ME = Path([(0, (2.6, 4.4, 0), -90), (cut - 0.01, (2.6, 4.4, 0), -90), (cut, (42.6, -1.4, 0), 0),
               (END, (42.6, -1.4, 0), 0)])
    idle("me", ME)
    MOM = Path([(0, (2.2, 3.8, 0), -70), (cut - 0.01, (2.2, 3.8, 0), -70), (cut, (41.85, -1.5, 0), 10),
                (END, (41.85, -1.5, 0), 10)])
    idle("mom", MOM, T0, cut)
    gest("mom", "nervously_look_around", cut, T1, MOM, blend=0)
    JF = Path([(0, (8.25, 5.3, 0), 100), (cut - 0.01, (8.25, 5.3, 0), 100), (cut, (43.9, -1.65, 0), 20),
               (END, (43.9, -1.65, 0), 20)])
    gest("jafar", "hands_forward_gesture", T0, cut, JF, speed=0.95, blend=0)
    idle("jafar", JF, cut, T1, src=1.0)
    KZ = Path([(0, (42.6, 2.4, 0), 170), (END, (42.6, 2.4, 0), 170)])
    gest("kazemi", "reloading", T0, 39.8, KZ, speed=0.7, blend=0)
    gest("kazemi", "hands_forward_gesture", 39.8, 42.8, KZ, speed=0.8, blend=18)
    idle("kazemi", KZ, 42.8, T1, src=1.0)
    idle("bahram", still(44.6, -1.05, 15))
    idle("arian", still(41.25, -0.95, -20), src=2.0)
    HIDE["kazemi"] = [(T0, cut)]
    HIDE["bahram"] = [(T0, cut)]
    HIDE["arian"] = [(T0, cut)]
    SPEAK_ORDER = [(T0, "jafar"), (39.6, "kazemi")]

elif PART in ("trial", "dark"):
    POS = dict(me=(-0.8, 2.2), mom=(-1.5, 2.45), nina=(1.1, 2.6), kazemi=(2.3, 3.2), bahram=(3.0, 4.4),
               arian=(3.3, 5.9), shahrokh=(2.8, 7.4), soldier=(1.5, 8.5), sadegh=(0.0, 8.45), elena=(-1.5, 8.5),
               jafar=(-2.7, 8.0), masked=(-3.4, 6.6), kian=(-3.3, 5.0), mahsa=(-2.6, 3.6),
               nila=(-5.0, 9.8), soroush=(5.4, 9.2), glasses=(-5.4, 3.3), teacher=(5.5, 2.9), tmahsa=(5.0, 6.1),
               nika=(-5.0, 6.0), hero=(-5.7, 1.4), parian=(5.8, 1.5), elder=(-5.6, 11.4), child=(-5.0, 11.6),
               fire=(5.7, 11.2))
    if PART == "dark":
        POS["mom"] = (-0.1, 2.35)       # she is on my other side now: the left wall is free for the shadows
    for k, p in POS.items():
        fa_ = face_to(p, CENTER) if k != "sadegh" else 180
        pth = still(p[0], p[1], fa_)
        POS[k] = (p, pth)
    if PART == "trial":
        PLAN = {"bahram": [("hands_forward_gesture", 43.8, 47.0)], "shahrokh": [("dismissing_gesture", 46.9, 49.6),
                                                                                  ("shaking_head_no", 58.4, 60.4),
                                                                                  ("dismissing_gesture", 60.4, 62.6)],
                "soldier": [("hands_forward_gesture", 49.8, 53.2)], "elena": [("dismissing_gesture", 53.2, 55.6)],
                "sadegh": [("hands_forward_gesture", 55.2, 58.4)], "kian": [("dismissing_gesture", 61.4, 63.8)],
                "mom": [("thinking", 64.2, 66.6)], "jafar": [("nervously_look_around", 74.6, 78.6)],
                "masked": [("thinking", 69.2, 72.8)], "arian": [("shaking_head_no", 59.4, 61.4)],
                "mahsa": [("thinking", 46.0, 49.4)], "nina": [("thinking", 52.0, 55.4)],
                "kazemi": [("head_nod_yes", 56.4, 58.6)], "glasses": [("shaking_head_no", 59.0, 61.0)],
                "teacher": [("dismissing_gesture", 62.0, 64.2)]}
        for k, (p, pth) in POS.items():
            t = T0
            for clip, a, b in PLAN.get(k, []):
                idle(k, pth, t, a, src=(hsh(k + str(a)) % 40) / 10.0)
                gest(k, clip, a, b, pth)
                t = b
            idle(k, pth, t, T1, src=(hsh(k) % 40) / 10.0)
        SPEAK_ORDER = [(43.5, "bahram"), (46.8, "shahrokh"), (49.8, "soldier"), (53.2, "elena"), (55.2, "sadegh"),
                       (58.4, "shahrokh"), (61.4, "kian"), (64.2, "mom"), (66.2, "shahrokh"), (69.4, "masked"),
                       (72.2, "elena"), (75.4, "jafar")]
    else:
        # thunder: everyone flinches and looks round in the dark; Nina screams; the masked man is gone at the light
        # one startled look-around from the thunder (played once, slowed to fit), then they stand and stare
        for k, (p, pth) in POS.items():
            if k in ("me",):
                continue
            if k == "nina":
                act(k, "terrified", T0, 87.5, pth, src_from=0.2, speed=0.7, nolock=True)
                idle(k, pth, 87.5, T1, src=1.0)
            elif k == "mahsa":
                gest(k, "nervously_look_around", T0, 87.6, pth)
                gest(k, "hands_forward_gesture", 87.6, 90.6, pth)
                idle(k, pth, 90.6, T1, src=1.0)
            else:
                gest(k, "nervously_look_around", T0, 88.0 + (hsh(k) % 7) * 0.3, pth)
                idle(k, pth, 88.0 + (hsh(k) % 7) * 0.3, T1, src=(hsh(k) % 40) / 10.0)
        idle("me", POS["me"][1])
        # the second shadow: under the left gallery, the killer and the masked man; only their shadows on the wall
        MK = Path([(0, (-8.0, 5.38, 0.0), 180), (END, (-8.0, 5.38, 0.0), 180)])
        KLD = Path([(0, (-8.0, 4.6, 0.0), 0), (END, (-8.0, 4.6, 0.0), 0)])
        HIDE["killer"] = [(0, END)]
        idle("killer", KLD, T0, 82.6)
        act("killer", "double_dagger_stab", 82.6, 85.2, KLD, blend=6, src_from=0.55, speed=0.65, nolock=True)
        act("killer", "breathing_idle", 85.2, T1, KLD, blend=16)
        SPEAK_ORDER = [(79.0, "nina"), (87.6, "mahsa")]
        UP = ("masked", (81.2, 86.8))           # in the dark the masked man is up on the gallery
        HIDE["masked"] = [(81.2, END)]
        PRESENT["masked"] = [(0, 86.9)]

elif PART == "lift":
    ME = Path([(0, (-7.5, 8.45, 0), 110), (T0 + 0.05, (-7.5, 8.45, 0), 110), (95.3, (-8.6, 9.0, 0), 98),
               (96.0, (-9.7, 9.25, 0), 95), (96.9, (-9.7, 9.25, 0), -90), (END, (-9.7, 9.25, 0), -90)])
    walk("me", ME, T0, 96.0, blend=0)
    walk("me", ME, 96.0, 96.9, blend=10)
    idle("me", ME, 96.9, T1, src=1.0)

for k, tl in TL.items():
    tl.build()
print("TIMELINES BUILT", flush=True)

# ------------------------------------------------------------------ the dark part: the masked man goes up to the gallery
if PART == "dark":
    # simpler: a second copy of the masked man stands on the gallery (hidden from the camera), the floor one leaves
    MK2 = G.guest(KEYS["masked"])
    CH["masked_up"] = MK2
    meshes_hidden(True)
    tl2 = MO.Timeline(MK2, FPS)
    TL["masked_up"] = tl2
    MOVING["masked_up"] = [(83.0, END)]
    TL["masked_up"].add(CLIPS["breathing_idle"], FA, fr(83.0) - FA + 1, place=MK.place(FA))
    TL["masked_up"].add(CLIPS["getting_smashed"], fr(83.0), FB - fr(83.0) + 1, blend=4, match=0, src_from=0.2,
                        speed=0.75,
                        place=MK.place(fr(83.0)))
    tl2.build()
    HIDE["masked_up"] = [(0, END)]
    PRESENT["masked_up"] = [(81.2, 86.8)]

# ------------------------------------------------------------------ foot lock (standing spans) + merged IK per foot
STAND = {}
for k in CH:
    spans, t = [], T0
    mv = sorted(MOVING.get(k, []))
    for a, b in mv:
        if a - 0.7 - t > 0.95:
            spans.append((t + (0.0 if t == T0 else 0.75), a - 0.7))
        t = b
    if T1 - t > 0.6:
        spans.append((t + (0.0 if t == T0 else 0.75), T1))
    cuts_ = [TS(c) for c in CUTS]
    sp2 = []
    for a, b in spans:
        cs = [c for c in cuts_ if a < c < b]
        for c in cs:
            if c - a > 0.6:
                sp2.append((a, c - 0.05))
            a = c
        if b - a > 0.6:
            sp2.append((a, b))
    STAND[k] = sp2
# lock windows in frames: the standing spans minus every clip cross-fade (the feet are free while one clip
# melts into the next: both stand in place, and a locked foot through a blend kinked the knee)
WIN = {}
for k, spans in STAND.items():
    w_ = []
    for a, b in spans:
        fa, fb = max(FA, fr(a)), min(FB, fr(b))
        cuts2 = sorted((x - 14, y + 14) for x, y in TL[k].transitions if x - 14 < fb and y + 14 > fa)
        f0 = fa
        for x, y in cuts2:
            if x - f0 >= 24:
                w_.append((f0, x))
            f0 = max(f0, y)
        if fb - f0 >= 24:
            w_.append((f0, fb))
    WIN[k] = w_
LOCKS = {}
for k, spans in WIN.items():
    for fa, fb in spans:
        # the toon-built rigs (pahlevans) keep their feet where they are: their re-plant steps landed with a kink
        MO.foot_lock(CH[k], fa, fb, free=[], cuts=CUTS, ease=int(os.environ.get("EASE", "14")))
        rg = CH[k].rig
        LOCKS.setdefault(k, []).append(dict(fa=fa, fb=fb, ra=0 if fa <= FA or fa in CUTS else 16,
                                            rb=0 if fb >= FB or fb + 1 in CUTS else 16, tg={}, pole={}, angle={}))
        for s_ in "lr":
            ikc = rg.pose.bones[f"calf_{s_}"].constraints[-1]
            LOCKS[k][-1]["tg"][s_], LOCKS[k][-1]["pole"][s_] = ikc.target, ikc.pole_target
            LOCKS[k][-1]["angle"][s_] = ikc.pole_angle
            rg.pose.bones[f"calf_{s_}"].constraints.remove(ikc)
            rg.pose.bones[f"foot_{s_}"].constraints.remove(rg.pose.bones[f"foot_{s_}"].constraints[-1])
print("FOOT LOCKS", {k: len(v) for k, v in LOCKS.items()}, flush=True)


def lock_weight(wn, f):
    if not (wn["fa"] <= f <= wn["fb"]):
        return 0.0
    u = 1.0
    if wn["ra"]:
        u = min(u, (f - wn["fa"]) / wn["ra"])
    if wn["rb"]:
        u = min(u, (wn["fb"] - f) / wn["rb"])
    return MO.smooth(u)


REC = {(k, s_): {"loc": [], "rot": [], "pole": []} for k in LOCKS for s_ in "lr"}
for f in range(FA, FB + 1):
    sc.frame_set(f)
    for k, wins in LOCKS.items():
        wn = next((wn for wn in wins if wn["fa"] <= f <= wn["fb"]), None)
        if wn is None:
            continue
        for s_ in "lr":
            mw = wn["tg"][s_].matrix_world
            REC[(k, s_)]["loc"].append((f, mw.translation.copy()))
            REC[(k, s_)]["rot"].append((f, mw.to_quaternion()))
            REC[(k, s_)]["pole"].append((f, wn["pole"][s_].matrix_world.translation.copy()))
for k, wins in LOCKS.items():
    rg = CH[k].rig
    for s_ in "lr":
        R_ = REC[(k, s_)]
        e_ = P.empty(f"{rg.name}_lock_foot_{s_}")
        e_.rotation_mode = "QUATERNION"
        pe_ = P.empty(f"{rg.name}_lock_knee_{s_}")
        for ob, chans in ((e_, (("location", 3, R_["loc"]), ("rotation_quaternion", 4, R_["rot"]))),
                          (pe_, (("location", 3, R_["pole"]),))):
            ob.animation_data_create()
            act_ = bpy.data.actions.new(ob.name + "Action")
            ob.animation_data.action = act_
            for path_, nc, pts in chans:
                for c in range(nc):
                    MO._fc(ob, act_, path_, c, [(f, v[c]) for f, v in pts])
        ik = rg.pose.bones[f"calf_{s_}"].constraints.new("IK")
        ik.target, ik.chain_count, ik.use_tail, ik.use_rotation = e_, 2, True, False
        ik.pole_target, ik.pole_angle = pe_, wins[0]["angle"][s_]
        cr = rg.pose.bones[f"foot_{s_}"].constraints.new("COPY_ROTATION")
        cr.target = e_
        keys = sorted({f for wn in wins for f in (wn["fa"] - 1, wn["fa"], wn["fa"] + wn["ra"], wn["fb"] - wn["rb"],
                                                 wn["fb"], wn["fb"] + 1) if FA <= f <= FB} |
                      {f for wn in wins for f in range(wn["fa"], wn["fa"] + wn["ra"])} |
                      {f for wn in wins for f in range(wn["fb"] - wn["rb"], wn["fb"] + 1)})
        for c_ in (ik, cr):
            for f in keys:
                c_.influence = max(lock_weight(wn, f) for wn in wins)
                c_.keyframe_insert("influence", frame=f)
print("LOCKS MERGED", flush=True)

# ------------------------------------------------------------------ heads look at whoever speaks (not «من», not hidden ones)
def speaker_at(t):
    s = None
    for a, w in (SPEAK_ORDER if "SPEAK_ORDER" in globals() else []):
        if t >= a:
            s = w
    return s


ADDRESS = {"bahram": "shahrokh", "shahrokh": "masked", "soldier": "elena", "elena": "soldier", "kian": "sadegh",
           "mom": "me", "jafar": "me", "kazemi": "me", "sadegh": "me", "nina": "me", "arian": "me", "mahsa": "me"}
LOOKE = {}
for k, g in CH.items():
    if k in ("me", "killer", "masked_up") or PART == "hook":
        continue
    e_ = P.empty(f"Look {k}")
    LOOKE[k] = e_
    for bn, inf in (("head", 0.5), ("neck_01", 0.2)):
        c_ = g.rig.pose.bones[bn].constraints.new("DAMPED_TRACK")
        c_.target, c_.track_axis, c_.influence = e_, "TRACK_Z", inf
if PART == "hook":
    e_ = P.empty("Look rezaei")
    LOOKE["rezaei"] = e_
    for bn, inf in (("head", 0.5), ("neck_01", 0.2)):
        c_ = CH["rezaei"].rig.pose.bones[bn].constraints.new("DAMPED_TRACK")
        c_.target, c_.track_axis = e_, "TRACK_Z"
        for t_, k_ in ((0, inf), (3.85, inf), (4.0, 0.0)):
            c_.influence = k_
            c_.keyframe_insert("influence", frame=fr(t_))
TV = Vector((-8.9, 3.5, 2.6))
HEAD = {}
for f in range(FA, FB + 1):
    sc.frame_set(f)
    HEAD[f] = {k: (g.rig.matrix_world @ g.rig.pose.bones["head"].head).copy() for k, g in CH.items()}
    for k in CH:
        HEAD[f][k + "_hand_r"] = (CH[k].rig.matrix_world @ CH[k].rig.pose.bones["hand_r"].tail).copy()
        HEAD[f][k + "_foot"] = (CH[k].rig.matrix_world @ CH[k].rig.pose.bones["foot_l"].head).copy()


def H(who, t):
    if who == "tv":
        return TV
    return HEAD[max(FA, min(FB, fr(t)))][who]


prev_look = {}
for f in range(FA, FB + 1):
    t = TS(f)
    s = speaker_at(t)
    for k, e_ in LOOKE.items():
        if k == "rezaei":
            tgt = LOOK_AT["rezaei"][0][2](t)
        else:
            who = s if s and s != k else ADDRESS.get(k, "me")
            if who not in CH and who != "tv":
                who = "me" if "me" in CH else next(iter(CH))
            tgt = H(who, t) if who != k else H("me", t)
            if who == "tv" and k in ("soroush",):
                tgt = TV
        hp = H(k, t)
        fwd_ = FACING[k](t)
        d_ = Vector((tgt.x - hp.x, tgt.y - hp.y))
        if d_.length > 1e-3:
            ang = math.atan2(-d_.x, d_.y) - math.radians(fwd_)
            ang = (ang + math.pi) % (2 * math.pi) - math.pi
            # a neck, not an owl: at most 38 deg to the side and a little up / down; beyond that the eyes do the rest
            lim = math.radians(38)
            ang = max(-lim, min(lim, ang)) + math.radians(fwd_)
            L_ = max(2.0, d_.length)
            dz = max(-0.25, min(0.3, (tgt.z - hp.z) * L_ / max(0.5, d_.length)))
            tgt = Vector((hp.x - math.sin(ang) * L_, hp.y + math.cos(ang) * L_, hp.z + dz))
        p0 = prev_look.get(k)
        tgt = tgt if p0 is None else p0.lerp(tgt, 0.07)
        prev_look[k] = tgt.copy()
        for i in range(3):
            e_.location[i] = tgt[i]
        e_.keyframe_insert("location", frame=f)
print("LOOKS", flush=True)

# ------------------------------------------------------------------ faces, presence, hidden-from-camera
for k, g in CH.items():
    mood = MOOD.get(k, lambda t: {})
    for f in range(FA, FB + 1):
        t = TS(f)
        st = dict(worry=0.5 if PART in ("trial", "dark") else 0.25)
        if PART == "dark" and t > 79.2:
            st["worry"] = 1.3
        st.update(mood(t))
        lk = LOOKE[k].location if k in LOOKE else None
        g.face(f, t, talking=speaking(k, t) or (k == "masked_up" and False), look=None if lk is None else lk.copy(),
               worry=st.get("worry", 0), scream=st.get("scream", 0) or (0.8 if (k == "nina" and 80.0 <= t <= 81.0) else 0))
    pres = PRESENT.get(k)
    if pres is not None:
        for f in range(FA, FB + 1):
            t = TS(f)
            on = any(a <= t < b for a, b in pres)
            t1 = TS(f - 1)
            on1 = any(a <= t1 < b for a, b in pres)
            if f == FA or on != on1:
                g.hide(f, not on)
    g.flush()
    for a, b in HIDE.get(k, []):
        for o in g.objects:
            if o.type != "MESH":
                continue
            o.visible_camera = True
            if a > T0:
                o.keyframe_insert("visible_camera", frame=FA)
            o.visible_camera = False
            o.keyframe_insert("visible_camera", frame=max(FA, fr(a)))
            if b < T1:
                o.visible_camera = True
                o.keyframe_insert("visible_camera", frame=fr(b))
            for fc in (o.animation_data.action.fcurves if o.animation_data and o.animation_data.action and
                       hasattr(o.animation_data.action, "fcurves") else []):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
print("FACES", flush=True)

# ------------------------------------------------------------------ props in hands
CARD_M = bpy.data.materials.get("Invitation") or S._img_mat("Invitation", os.path.join(S.TEX, "invitation.png"),
                                                             emit=0.15, rough=0.4)


def in_hand(name, who, local, size, m, hand="hand_l", rot=(0, 0, 0)):
    """a flat prop parented to a hand bone (bone parenting: no CHILD_OF jumps)."""
    rig = CH[who].rig
    o = P.plane((0, 0, 0), size, m, name=name)
    o.parent, o.parent_type, o.parent_bone = rig, "BONE", hand
    o.location = local
    o.rotation_euler = rot
    CH[who].objects.append(o)
    return o


def arm_ik(who, side, keys, target_fn, pole_off, name):
    """the forearm reaches a target (IK, chain 2) with eased influence keys [(t, w)]."""
    rig = CH[who].rig
    tg = P.empty(f"{name} target")
    pl = P.empty(f"{name} pole")
    for f in range(FA, FB + 1):
        t = TS(f)
        sc.frame_set(f)
        p = target_fn(t)
        tg.location = p
        tg.keyframe_insert("location", frame=f)
        hm = rig.matrix_world @ rig.pose.bones["head"].head
        pl.location = hm + rig.matrix_world.to_3x3() @ Vector(pole_off)
        pl.keyframe_insert("location", frame=f)
    ik = rig.pose.bones[f"lowerarm_{side}"].constraints.new("IK")
    ik.target, ik.chain_count, ik.use_tail, ik.pole_target = tg, 2, True, pl
    ik.pole_angle = math.radians(-90 if side == "r" else 90)
    for t_, w in keys:
        ik.influence = w
        ik.keyframe_insert("influence", frame=max(FA, min(FB, fr(t_))))
    return ik


def fwd_of(who, t, d=0.4, down=0.3, side=0.0):
    """a point in front of someone's chest, in their facing."""
    rig = CH[who].rig
    if sc.frame_current != fr(t):
        sc.frame_set(fr(t))
    m = rig.matrix_world.to_3x3()
    fwd = m @ Vector((0, -1, 0))
    rgt = m @ Vector((-1, 0, 0))
    return H(who, t) + Vector((fwd.x, fwd.y, 0)).normalized() * d + Vector((0, 0, -down)) + rgt * side


# (the invitation in my hand is shown by post as an insert over the first seconds of the lobby: the 3D arm
#  filled the lens and its release never passed the motion check)
if PART == "room":
    card = in_hand("Kazemi card", "kazemi", (0.0, 0.08, -0.04), (0.12, 0.17), CARD_M, hand="hand_r",
                   rot=(math.radians(90), 0, 0))
    O["card_bed"].hide_render = True
    arm_ik("kazemi", "r", [(T0, 0.0), (39.9, 0.0), (40.4, 1.0), (42.7, 1.0), (43.2, 0.0)],
           lambda t: fwd_of("kazemi", t, 0.42, -0.05, -0.12), (-0.4, 0.3, -0.4), "Kazemi card arm")

# ------------------------------------------------------------------ doors, lights, flood, lightning
if PART == "hook":
    d = O["door199"]
    for t_, a_ in ((0.0, 0), (1.15, 0), (1.9, 82), (6.4, 82), (8.7, 4), (END, 4)):
        d.rotation_euler.z = math.radians(a_)
        d.keyframe_insert("rotation_euler", index=2, frame=fr(t_))
    O["room_lamp"].data.energy = 18
    sp = O["corridor_spot"]
    for t_, e in ((0, 900), (B["title"] + 0.3, 900), (B["title"] + 0.6, 0)):
        sp.data.energy = e
        sp.data.keyframe_insert("energy", frame=fr(t_))
if PART == "room":
    d = O["door199"]
    d.rotation_euler.z = math.radians(88)
    d.keyframe_insert("rotation_euler", index=2, frame=FA)
    O["corridor_spot"].data.energy = 250
if PART in ("arrive", "trial", "dark", "lift"):
    tv = O["tv"]
    if PART == "arrive":
        tv.data.materials[0] = S._img_mat("TV flood", os.path.join(S.TEX, "tv_flood.png"), emit=1.6)
    # rising water outside (the box's top starts at 1.1 m)
    fl = bpy.data.objects["Flood"]
    za, zb = {"arrive": (0.6, 0.8), "trial": (0.9, 1.05), "dark": (1.1, 1.2), "lift": (1.25, 1.3)}[PART]
    for f_, z_ in ((FA, za), (FB, zb)):
        fl.location.z = 0.55 + z_ - 1.1
        fl.keyframe_insert("location", index=2, frame=f_)
    lt = O["lightning"]
    flashes = {"arrive": [10.5, 22.0, 26.4], "trial": [50.4, 63.9], "dark": [79.0, 81.0, 83.0, 84.6, 91.0],
               "lift": []}[PART]
    lt.data.energy = 0
    lt.data.keyframe_insert("energy", frame=FA)
    for t_ in flashes:
        for dt, e in ((-0.05, 0), (0.0, 9000), (0.06, 1500), (0.12, 7000), (0.35, 0)):
            if T0 <= t_ + dt <= T1:
                lt.data.energy = e
                lt.data.keyframe_insert("energy", frame=fr(t_ + dt))
if PART == "dark":
    # the power: flicker at the thunder, out until 87, flicker back
    lights = [O["chandelier"]] + O["fills"] + O["under"]
    base = {l.name: l.data.energy for l in lights}
    emit_mats = [m for m in bpy.data.materials if m.name.startswith(("Crystal", "Sconce", "Wall sconce", "Sconce bulb"))]
    keys = [(T0, 1), (79.1, 1), (79.2, 0.2), (79.3, 1), (79.45, 0.05), (79.55, 0.7), (79.7, 0), (86.9, 0),
            (87.0, 0.6), (87.1, 0), (87.25, 1), (END, 1)]
    for l in lights:
        for t_, k_ in keys:
            if T0 <= t_ <= T1 + 0.01:
                l.data.energy = base[l.name] * k_
                l.data.keyframe_insert("energy", frame=fr(min(t_, T1)))
    for m in emit_mats:
        p_ = m.node_tree.nodes["Principled BSDF"]
        s0 = p_.inputs["Emission Strength"].default_value
        for t_, k_ in keys:
            if T0 <= t_ <= T1 + 0.01:
                p_.inputs["Emission Strength"].default_value = s0 * k_
                p_.inputs["Emission Strength"].keyframe_insert("default_value", frame=fr(min(t_, T1)))
    # the flash that throws the gallery shadows (only at the lightning)
    bpy.ops.object.light_add(type="SPOT", location=(-6.6, 5.0, 0.6))
    fs = bpy.context.object
    fs.name = "Flash spot"
    fs.data.spot_size, fs.data.shadow_soft_size, fs.data.color = math.radians(95), 0.02, (0.8, 0.86, 1.0)
    fs.rotation_euler = (Vector((-9.0, 5.0, 1.9)) - fs.location).to_track_quat("-Z", "Y").to_euler()
    fs.data.energy = 0
    fs.data.keyframe_insert("energy", frame=FA)
    for t_, e in ((82.75, 0), (82.8, 2600), (82.9, 500), (83.0, 2600), (83.2, 900), (84.5, 800), (84.6, 2600),
                  (84.7, 600), (84.8, 2400), (85.1, 800), (85.35, 0)):
        fs.data.energy = e
        fs.data.keyframe_insert("energy", frame=fr(t_))
if PART == "lift":
    a_, b_ = O["liftdoor_a"], O["liftdoor_b"]
    for o, s in ((a_, -1), (b_, 1)):
        y0 = o.location.y
        for t_, u in ((T0, 1.0), (96.15, 1.0), (97.0, 0.0), (END, 0.0)):
            o.location.y = y0 + s * 0.58 * u
            o.keyframe_insert("location", index=1, frame=fr(min(t_, T1)))
    sm = O["smudge"]
    for t_, s_ in ((T0, 1.0), (104.3, 1.0), (104.7, 0.75), (105.0, 0.45), (105.3, 0.15), (105.5, 0.0), (END, 0.0)):
        sm.scale = (1.35 * max(0.001, s_), 0.1, max(0.001, s_))
        sm.keyframe_insert("scale", frame=fr(min(t_, T1)))
    hb = bpy.data.materials["Hidden button"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for t_, e in ((T0, 0.0), (B["glow"], 0.0), (B["glow"] + 0.15, 6.0), (B["glow"] + 0.3, 1.0), (B["glow"] + 0.5, 9.0),
                  (END, 9.0)):
        hb.default_value = e
        hb.keyframe_insert("default_value", frame=fr(min(t_, T1)))
    # my right hand wipes the smudge (104.2 - 105.5)
    SMP = Vector((-9.6, 8.27, 1.74))
    arm_ik("me", "r", [(T0, 0.0), (103.6, 0.0), (104.2, 1.0), (105.5, 1.0), (106.2, 0.0), (END, 0.0)],
           lambda t: SMP + Vector((0.05 * math.sin((t - 104.2) * 15.0) if 104.2 < t < 105.5 else 0.0, 0.02, 0.0)),
           (0.4, -0.3, -0.5), "My wipe arm")

# ------------------------------------------------------------------ my head never fills the lens (POV parts)
if "me" in CH:
    ls = CH["me"].rig.pose.bones["head"].constraints.new("LIMIT_SCALE")
    ls.use_max_x = ls.use_max_y = ls.use_max_z = True
    ls.max_x = ls.max_y = ls.max_z = 0.001
    ls.owner_space = "LOCAL"

# ------------------------------------------------------------------ cameras
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_start = 0.05


def aim(f, loc, tgt, lens):
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.lens = lens
    cam.data.keyframe_insert("lens", frame=f)


if False:        # (the hook used outside cameras; it is the victim's POV now)
    for f in range(FA, FB + 1):
        t = TS(f)
        if t < B["shadow"]:
            u = ease(t / 4.0)
            aim(f, (44.15, 3.9 - 0.25 * u, 1.62), (43.0, 0.0, 1.35 - 0.1 * u), 24 + 4 * u)       # slow push in
        elif t < B["title"]:
            u = ease((t - 4.0) / 2.0)
            aim(f, (42.0, 2.0, 1.55), (43.3, 5.0, 1.95 + 0.1 * u), 38 + 4 * u)                    # the back wall
        else:
            u = ease((t - 6.0) / 3.0)
            aim(f, (44.9 - 0.5 * u, -1.75, 1.55), (43.0, 0.0, 1.5), 30 + 8 * u)                   # door 199 shuts
else:
    def target(t):
        if PART == "hook":
            if t < 1.9:
                return Vector((43.3, 0.0, 1.15))                                   # the door, the handle
            if t < 3.9:
                return Vector((43.0 - 2.6 * math.sin((t - 1.9) * 2.0), -2.1, 1.5))  # the empty corridor, left and right
            if t < B["stab"] + 0.05:
                return Vector((43.0, 5.0, 1.75))                                   # back into the room: the shadows
            return Vector((43.2, 5.0, 0.2))                                        # falling
        if PART == "arrive":
            if t < 12.2:                                                              # a slow look over the lobby
                u = ease((t - T0) / (12.2 - T0))
                return Vector((-4.5 + 8.0 * u, 7.0, 1.7 + 1.2 * (1 - u)))
            if t < 26.4:
                s = speaker_at(t)
                return H(s or "mom", t) + Vector((0, 0, -0.05))
            if t < 29.8:
                return TV
            if t < 31.6:
                return H("arian", t)
            # thinking: my eyes go over everyone (left to right)
            u = (t - 31.6) / (T1 - 31.6)
            seq = ["nina", "masked", "soldier", "elena", "sadegh", "shahrokh", "jafar", "bahram", "kazemi"]
            return H(seq[min(len(seq) - 1, int(u * len(seq)))], t)
        if PART == "room":
            if t < 37.6:
                return Vector((8.95, 4.88, 2.1)) if t < 36.1 or t > 37.0 else H("jafar", t)
            if t < 39.6:
                return Vector((42.6, 2.6, 1.2))
            return H("kazemi", t) + Vector((0, 0, -0.2 if 40.3 < t < 41.6 else 0.0))
        if PART == "trial":
            if 66.2 <= t < 69.4:
                return H("shahrokh_foot", t) + Vector((0, 0, 0.05))                  # wet shoes
            if 69.4 <= t < 72.2:
                return H("masked", t)
            if 72.2 <= t < 75.4:
                return H("elena_hand_r", t)                                          # gloves
            if 75.4 <= t < 79.0:
                return H("jafar", t)
            s = speaker_at(t)
            if s == "mom":
                return H("mom", t)
            return H(s, t) if s else H("sadegh", t)
        if PART == "dark":
            if t < 80.0:
                return Vector((0.0, 7.5, 9.6))                                       # the chandelier dies
            if t < 81.6:
                return H("nina", t)
            if t < 82.6:
                return Vector((3.0, 6.0, 1.6))
            if t < 85.6:
                return Vector((-9.0, 5.0, 1.95))                                     # the left wall: the shadows
            if t < 87.6:
                return Vector((-2.0, 6.0, 1.6))
            if t < 90.6:
                return H("mahsa", t) if t < 89.0 else H("masked", min(t, 86.8)) if False else Vector((-3.4, 6.6, 1.2))
            if t < 96.6:
                return Vector((-9.0, 5.0, 1.6))
            u = (t - 96.6) / (102.6 - 96.6)
            seq = ["shahrokh_foot", "elena_hand_r", None, "jafar", "sadegh"]
            w_ = seq[min(len(seq) - 1, int(max(0.0, u) * len(seq)))]
            return Vector((-9.0, 5.0, 1.6)) if w_ is None else H(w_, t)
        if PART == "lift":
            if t < 96.0:
                return Vector((-9.7, 9.2, 1.5))
            if t < 97.2:
                return Vector((-8.9, 9.0, 1.5))
            if t < 102.6:
                return Vector((-8.9, 9.0 - 0.3 * math.sin((t - 97.2) * 0.4), 1.45))   # the closed doors, thinking
            if t < 103.0:
                return Vector((-9.6, 8.22, 1.4))
            return Vector((-9.6, 8.22, 1.72 if t > 103.4 else 1.55))
        return H("sadegh", t)

    LENS = {"lift": lambda t: 26 + 14 * ease((t - 102.8) / 1.0) + 6 * ease((t - 107.0) / 3.0),
            "room": lambda t: 24 if t >= 37.6 else 30,
            "dark": lambda t: 24 + 22 * ease((t - 82.3) / 0.6) - 22 * ease((t - 85.5) / 0.8), "hook": lambda t: 22}.get(PART, lambda t: 24)
    POV = "rezaei" if PART == "hook" else "me"
    if PART == "hook":
        cam.data.clip_start = 0.22          # his own face is inside this distance; chest and arms are beyond it
        O["card_bed"].hide_render = True
        for o_ in CH["rezaei"].objects:
            if o_.type != "MESH":
                continue
            if any(k_ in o_.name.lower() for k_ in ("high-poly", "eyebrow", "eyelash", "teeth", "short", "hair", "tongue")):
                o_.visible_camera = False
            for m_ in o_.data.materials:
                if m_:
                    m_.use_backface_culling = True
    yaw = pitch = None
    prev_h = None
    for f in range(FA, FB + 1):
        t = TS(f)
        hh = H(POV, t)
        if f in CUTS:
            prev_h = yaw = None
        hh = hh if prev_h is None else prev_h.lerp(hh, 0.45)
        prev_h = hh.copy()
        g = target(t) - hh
        ty = math.atan2(-g.x, g.y)
        tp = math.atan2(g.z, Vector((g.x, g.y)).length)
        if yaw is None:
            yaw, pitch = ty, tp
        k = 0.16
        dyaw = (ty - yaw + math.pi) % (2 * math.pi) - math.pi
        yaw += dyaw * k
        pitch += (tp - pitch) * k
        fwd = Vector((-math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
        cam.location = hh + Vector((0, 0, 0.04)) + Vector((fwd.x, fwd.y, 0)).normalized() * 0.1
        roll = 0.0
        if PART == "hook" and t >= B["stab"]:
            d_ = t - B["stab"]                       # the blow: a jolt, then the world tips over as he falls
            cam.location = cam.location + Vector((0.02 * math.sin(d_ * 70), 0, 0.025 * math.sin(d_ * 55))) * max(0.0, 1 - d_ / 0.5)
            roll = math.radians(65) * ease(d_ / 1.0)
        cam.rotation_euler = (math.pi / 2 + pitch, roll, yaw)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.lens = LENS(t)
        cam.data.keyframe_insert("lens", frame=f)

# ------------------------------------------------------------------ look
meshes_hidden(False)
for o_ in bpy.data.objects:                 # Kian's backpack: a calm dark green instead of a bright box
    if o_.name.startswith("Backpack") and o_.type == "MESH":
        for m_ in o_.data.materials:
            n_ = m_.node_tree.nodes.get("Principled BSDF") if m_ and m_.node_tree else None
            if n_:
                n_.inputs["Base Color"].default_value = (0.03, 0.09, 0.05, 1)
G.finish_looks()
if PART == "dark":
    # comic (cel) guests are shaded by an emission node: without this they glow in the black-out
    ckeys = [(T0, 1), (79.1, 1), (79.2, 0.3), (79.3, 1), (79.45, 0.15), (79.55, 0.7), (79.7, 0.05)]
    for t_ in (81.0,):
        ckeys += [(t_ - 0.05, 0.05), (t_, 0.8), (t_ + 0.12, 0.7), (t_ + 0.35, 0.05)]
    ckeys += [(86.9, 0.05), (87.0, 0.6), (87.1, 0.05), (87.25, 1), (END, 1)]
    seen = set()
    for g_ in G.ALL:
        for o_ in g_.objects:
            if o_.type != "MESH":
                continue
            for m_ in o_.data.materials:
                if not m_ or m_.name in seen or not m_.use_nodes:
                    continue
                seen.add(m_.name)
                for n_ in m_.node_tree.nodes:
                    if n_.type == "EMISSION":
                        sk_ = n_.inputs[1]
                    elif n_.type == "BSDF_PRINCIPLED" and n_.inputs["Emission Strength"].default_value > 0:
                        sk_ = n_.inputs["Emission Strength"]
                    else:
                        continue
                    if sk_.is_linked:
                        continue
                    s0_ = sk_.default_value
                    for t_, k_ in ckeys:
                        if T0 <= t_ <= T1 + 0.01:
                            sk_.default_value = s0_ * k_
                            sk_.keyframe_insert("default_value", frame=fr(min(t_, T1)))
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (0.008, 0.01, 0.016, 1)
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = int(os.environ.get("SAMPLES", "8"))
for attr, v in (("use_raytracing", False), ("shadow_ray_count", 1), ("shadow_step_count", 4)):
    if hasattr(sc.eevee, attr):
        setattr(sc.eevee, attr, v)
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.film_transparent = False

# ------------------------------------------------------------------ outputs
os.makedirs(os.path.join(HERE, "report"), exist_ok=True)
if "--check" in args:
    meshes_hidden(True)               # the check only needs the rigs
    rep = []
    for k, spans in WIN.items():
        r_ = []
        for fa, fb in spans:
            r_ += MO.check(CH[k], fa, fb, cuts=CUTS)
        rep.append(f"== {k}: {len(r_)} findings")
        if r_:
            rep.append(f"   windows {spans}  transitions {TL[k].transitions}")
        rep += [str(x) for x in r_[:30]]
    open(os.path.join(HERE, "report", f"motion_{PART}.txt"), "w").write("\n".join(rep) + "\n")
    print("\n".join(rep[:80]))
    meshes_hidden(False)
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for f in [int(v) for v in args[args.index("--still") + 1].split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"{PART}_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    os.makedirs(os.path.join(HERE, "blend"), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "blend", f"{PART}.blend"))
if "--preview" in args:
    i = args.index("--preview")
    a, b, st_ = int(args[i + 1]), int(args[i + 2]), int(args[i + 3])
    sc.render.resolution_percentage = 50
    os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
    for f in range(a, b + 1, st_):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "preview", f"p_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
