"""«پیامِ کیان: عروسی» — POV کیان at an Iranian garden wedding at night (vertical 9:16).

    ../cast/bpy.sh scene.py --still 30,250,...      -> test/r_XXXX.jpg
    ../cast/bpy.sh scene.py --render a-b            -> frames/f_XXXX.jpg (skips frames already there)
    ../cast/bpy.sh scene.py --shot dance|back       -> test/shot_dance.jpg / shot_back.jpg (images on the phone)
Set: set_garden.py. Timeline: caps.py.
"""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.join(HERE, "..", "studio")
sys.path.insert(0, HERE)
sys.path.insert(0, STUDIO)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import characters as C  # noqa: E402
import pov             # noqa: E402
import props as P      # noqa: E402
import mpfb_tools as M  # noqa: E402
import set_garden as S  # noqa: E402
from caps import LINES, END, speaking, POWER_OFF, POWER_ON  # noqa: E402

FPS = 24
N = int(END * FPS)
sc = bpy.context.scene
TEX = os.path.join(HERE, "textures")
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv
SHOT = args[args.index("--shot") + 1] if "--shot" in args else None


def fr(t):
    return int(round(t * FPS)) + 1


def seg(t, a, b):
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def lerp(a, b, u):
    return a + (b - a) * u


def facing_of(d):
    return math.degrees(math.atan2(-d[0], d[1]))


def unwrap(a, ref):
    while a - ref > 180:
        a -= 360
    while a - ref < -180:
        a += 360
    return a


class Path:
    def __init__(self, pts):
        self.p = [Vector((x, y, 0)) for x, y in pts]
        self.s = [0.0]
        for a, b in zip(self.p, self.p[1:]):
            self.s.append(self.s[-1] + (b - a).length)
        self.L = max(1e-6, self.s[-1])

    def at(self, s):
        s = min(max(s, 0.0), self.L)
        for i in range(len(self.p) - 1):
            if s <= self.s[i + 1] or i == len(self.p) - 2:
                u = (s - self.s[i]) / max(1e-6, self.s[i + 1] - self.s[i])
                return self.p[i].lerp(self.p[i + 1], min(1.0, u))
        return self.p[-1]

    def facing(self, s, ahead=0.45):
        a, b = self.at(max(0.0, s - 0.05)), self.at(min(self.L, s + ahead))
        if (b - a).length < 1e-4:
            a, b = self.at(self.L - 0.5), self.at(self.L)
        return facing_of(b - a)


def along(path, t, t0, t1, lin=False):
    x = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
    u = x if lin else x * x * (3 - 2 * x)
    s = u * path.L
    return path.at(s), path.facing(s), (1.0 if t0 < t < t1 else 0.0), s


def look(frm, eye_z, tgt, base=0.0):
    d = Vector((tgt[0] - frm[0], tgt[1] - frm[1], 0))
    return unwrap(facing_of(d), base), math.degrees(math.atan2(tgt[2] - eye_z, max(0.05, d.length)))


def blend_keys(t, keys, hs):
    hd, pt = hs[keys[0][1]]
    for k in keys:
        tk, name = k[0], k[1]
        du = k[2] if len(k) > 2 else 0.5
        if t >= tk:
            prev = (hd, pt)
            u = seg(t, tk, tk + du)
            tgt = hs[name]
            hd, pt = lerp(prev[0], unwrap(tgt[0], prev[0]), u), lerp(prev[1], tgt[1], u)
    return hd, pt


# ================================================================== set
H = S.build()
FAR = Vector((0, 0, -60))   # where people wait while they are not in the story

# ================================================================== people
SH = C.SHEET
SH["arash"] = dict(fa="آرش", desc="groom 27, black suit, white shirt, short black hair", gender=1.0, age=0.52, height=0.66,
                   weight=0.5, skin=(0.82, 0.62, 0.47), hair=("short", (0.04, 0.035, 0.03)),
                   clothes={"male_elegantsuit01": (0.05, 0.05, 0.06), "mindfront_shoes_oxford_male": (0.03, 0.03, 0.03)})
SH["negar"] = dict(fa="نگار", desc="bride 24, white dress, dark hair in a bun", gender=0.0, age=0.5, height=0.46, weight=0.4,
                   skin=(0.87, 0.69, 0.56), hair=("bun", (0.1, 0.06, 0.04)),
                   clothes={"toigo_camisole_dress_with_full_skirt": (0.97, 0.96, 0.94), "toigo_ballet_flats": (0.95, 0.94, 0.92)})
SH["g_aunt"] = dict(fa="خاله", desc="woman 55", gender=0.0, age=0.72, height=0.4, weight=0.68, skin=(0.8, 0.6, 0.46),
                    hair=("bun", (0.28, 0.2, 0.15)), clothes={"toigo_halter_dress_midi": (0.08, 0.3, 0.22), "toigo_flats": (0.1, 0.1, 0.1)})
SH["g_uncle"] = dict(fa="عمو", desc="man 60", gender=1.0, age=0.8, height=0.55, weight=0.78, skin=(0.78, 0.58, 0.44),
                     hair=("short", (0.5, 0.5, 0.5)), clothes={"male_casualsuit02": (0.35, 0.35, 0.37), "shoes02": (0.1, 0.07, 0.05)})
SH["g_girl"] = dict(fa="دختر", desc="girl 18", gender=0.0, age=0.38, height=0.44, weight=0.38, skin=(0.9, 0.73, 0.6),
                    hair=("bob", (0.05, 0.04, 0.04)), clothes={"toigo_dress_with_tiered_skirt": (0.7, 0.06, 0.12), "toigo_ballet_flats": (0.1, 0.1, 0.1)})
SH["g_man2"] = dict(fa="مهمان", desc="man 32", gender=1.0, age=0.56, height=0.62, weight=0.58, skin=(0.75, 0.55, 0.4),
                    hair=("messy", (0.15, 0.1, 0.07)), clothes={"male_casualsuit04": (0.1, 0.14, 0.3), "shoes01": (0.05, 0.05, 0.05)})
SH["g_woman3"] = dict(fa="مهمان", desc="woman 35", gender=0.0, age=0.58, height=0.5, weight=0.5, skin=(0.84, 0.64, 0.5),
                      hair=("wavy", (0.2, 0.12, 0.07)), clothes={"toigo_keyhole_neck_dress": (0.4, 0.18, 0.5), "toigo_stiletto_booties": (0.05, 0.05, 0.05)})
SH["g_boy"] = dict(fa="پسربچه", desc="boy 11", gender=1.0, age=0.22, height=0.3, weight=0.4, skin=(0.86, 0.68, 0.54),
                   hair=("short", (0.12, 0.08, 0.05)), clothes={"elvs_male_shirt_tie_tucked1": (0.95, 0.95, 0.95),
                                                                "mindfront_male_trousers_1": (0.06, 0.06, 0.07), "shoes01": (0.04, 0.04, 0.04)})

me = pov.POV("kian", name="Kian")
arash = C.spawn("arash", name="Arash")
negar = C.spawn("negar", name="Negar")
man = C.spawn("intruder", name="Man")
GUEST_KEYS = ["nina", "arian", "g_girl", "g_man2", "g_woman3", "mom", "g_aunt", "kazemi", "g_uncle", "g_boy"]
LITE = os.environ.get("LITE") == "1"
guests = {} if LITE else {k: C.spawn(k, name="G_" + k) for k in GUEST_KEYS}
CAST = [me, arash, negar, man] + list(guests.values())

# ---------------------------------------------------------------- places
K0 = Vector((0.2, 1.6, 0))                 # Kian on the dance floor, filming
DF = Vector((0.55, 4.3, 0))                # centre of the dancing: the couple; the guests dance on an arc behind them
RING_R = 2.8
RING_A = [15, 48, 120, 153, 186]           # arc slots (deg), 1.6 m apart; 48..120 stays open for the walks to the stage
STAGE_Z = 0.5
BRIDE = S.BRIDE_SEAT
MAN_GARDEN = Vector((-2.3, -13.2, 0))      # between the cypresses, beyond the pool
KD_OUT = Vector((7.75, S.K_DOOR.y, 0))
NEGAR_HIDE = Vector((13.55, 9.42, 0))
K_HIDE = Vector((12.15, 9.42, 0))
K_FALL = Vector((15.3, 6.0, 0))
MAN_GRAB = Vector((15.3, 6.75, 0))

P_TO_K = Path([(K0.x, K0.y), (4.0, 3.4), (5.0, 6.8), (7.2, 8.6), (KD_OUT.x, KD_OUT.y)])
P_IN = Path([(KD_OUT.x, KD_OUT.y), (9.6, 10.2), (10.9, 9.9), (11.9, 9.5), (K_HIDE.x, K_HIDE.y)])
P_RUN = Path([(K_HIDE.x, K_HIDE.y), (13.65, 9.7), (13.68, 11.75), (14.5, 12.0), (15.3, 11.0), (15.3, 7.2), (K_FALL.x, K_FALL.y - 0.2)])
N_RUN = Path([(NEGAR_HIDE.x, NEGAR_HIDE.y), (13.7, 10.0), (13.7, 11.8), (14.5, 12.0), (15.45, 11.0), (15.45, 3.2)])
M_IN = Path([(7.2, S.K_DOOR.y), (9.3, 10.2), (10.4, 10.7), (11.2, 12.0)])
M_CHASE = Path([(11.2, 12.0), (12.9, 12.1), (14.5, 12.0), (15.25, 11.0), (MAN_GRAB.x, MAN_GRAB.y)])
M_AWAY = Path([(MAN_GRAB.x, MAN_GRAB.y), (15.9, 4.0), (16.0, -6.0)])
A_BACK = Path([(14.4, 12.0), (15.6, 10.6), (16.05, 7.35)])
N_BACK = Path([(15.45, 3.2), (14.7, 5.2), (14.75, 7.25)])

# ================================================================== Kian (POV)
EYE = 1.45


def kian_state(t):
    st = dict(arms="rest")
    rl = 0.0
    # ---- 0 - 26.8: on the dance floor, filming, the messages, the man between the cypresses
    if t < 36.6:
        pos = K0.copy()
        fc = 0.0
        a_face = look(K0, EYE, (arash_pos(t).x, arash_pos(t).y, 1.55))
        hs = {"film": (a_face[0] + 3 * math.sin(t * 0.9), -2), "phone": (0, -24), "left": (38, 2), "right": (-34, 0),
              "back": (176, -2), "scanL": (158, 0), "scanR": (198, -1),
              "man": look(K0, EYE, (MAN_GARDEN.x, MAN_GARDEN.y, 1.6), 180),
              "torch": (178, -12), "stage": look(K0, EYE, (BRIDE.x, BRIDE.y, 1.1), 0),
              "around": (40, 4)}
        keys = [(0, "film"), (7.0, "phone", 0.4), (9.6, "left", 0.6), (10.9, "right", 0.8), (12.6, "phone", 0.4),
                (15.0, "back", 0.9), (16.6, "scanL", 1.4), (18.2, "scanR", 1.4), (19.8, "scanL", 1.2), (21.0, "man", 0.7),
                (27.4, "torch", 0.6), (31.3, "phone", 0.4), (33.3, "stage", 1.0), (35.0, "around", 0.8), (35.9, "stage", 0.6)]
        hd, pt = blend_keys(t, keys, hs)
        if t < 7:
            hs_ = hs["film"]
            hd, pt = hs_
        # the body turns with the head when he turns round
        fc = lerp(0, 180, seg(t, 15.0, 16.0)) * (1 - seg(t, 33.0, 34.0))
        hd = unwrap(hd, fc)
        if 15.0 < t < 16.0:
            st.update(walk=0.4, phase=t * 6)
        return pos, fc, st, hd, pt, rl
    # ---- 36.6 - 44.0: follows the rose petals past the stage to the kitchen door
    if t < 44.0:
        pos, fc, mv, s = along(P_TO_K, t, 36.6, 43.6)
        st.update(walk=mv, phase=s / 0.62 * math.pi)
        hd = fc + 6 * math.sin(t * 1.1)
        pt = -22 + 10 * math.sin(t * 0.8)
        if t > 42.4:
            hd, pt = lerp(hd, 270 + 0 * fc, seg(t, 42.4, 43.4)), lerp(pt, 4, seg(t, 42.4, 43.4))
        return pos, fc, st, unwrap(hd, fc), pt, rl
    # ---- 44.0 - 51.4: pushes the door, walks in with the torch, finds Negar beside the fridge
    if t < 51.6:
        if t < 45.2:
            pos, fc = KD_OUT.copy(), 270.0
            hd, pt = 270.0, -2
            return pos, fc, st, hd, pt, rl
        pos, fc, mv, s = along(P_IN, t, 45.2, 51.0)
        st.update(walk=mv * 0.8, phase=s / 0.55 * math.pi)
        hs = {"fwd": (fc, -8), "pots": (305, -6), "crates": (235, -14), "her": look(K_HIDE, EYE, (NEGAR_HIDE.x, NEGAR_HIDE.y, 0.65), 270)}
        hd, pt = blend_keys(t, [(45.2, "fwd"), (46.6, "pots", 1.0), (48.4, "crates", 1.0), (49.8, "fwd", 0.6), (50.6, "her", 0.6)], hs)
        return pos, fc, st, unwrap(hd, fc), pt, rl
    # ---- 51.6 - 72.2: crouched next to her, torch off, the man comes in with his flashlight
    if t < 72.25:
        pos = K_HIDE.copy()
        fc = 270.0
        cr = seg(t, 52.2, 53.2) * (1 - seg(t, 72.0, 72.25))
        st.update(crouch=cr * 0.85)
        eye = EYE - 0.75 * cr
        hs = {"her": look(K_HIDE, eye, (NEGAR_HIDE.x, NEGAR_HIDE.y, 0.72), 270),
              "door": look(K_HIDE, eye, (S.K_DOOR.x, S.K_DOOR.y, 1.1), 270),
              "man": look(K_HIDE, eye, (man_pos(t).x, man_pos(t).y, 1.4), 270),
              "phone": (270, -42)}
        keys = [(51.6, "her"), (60.6, "door", 0.8), (63.4, "man", 0.6), (69.9, "phone", 0.25), (70.5, "man", 0.3)]
        hd, pt = blend_keys(t, keys, hs)
        if t > 63.4:
            hd, pt = hs["man"] if not (69.9 < t < 70.6) else (hd, pt)
        return pos, fc, st, unwrap(hd, fc), pt, rl
    # ---- 72.25 - 78.6: run (out of the back door, down the alley), trips by the car
    if t < 78.6:
        pos, fc, mv, s = along(P_RUN, t, 72.25, 78.6, lin=True)
        st.update(run=mv, phase=s / 0.9 * math.pi, arms="run")
        hd, pt = fc + 4 * math.sin(t * 9), -8 + 3 * math.sin(t * 11)
        if 75.4 < t < 76.6:                      # a look back over the shoulder: the man right behind him
            back = look(pos, EYE, (man_pos(t).x, man_pos(t).y, 1.5), fc)[0]
            u = math.sin((t - 75.4) / 1.2 * math.pi)
            hd = lerp(fc, back, min(1.0, 1.6 * u))
        return pos, fc, st, unwrap(hd, fc), pt, 4 * math.sin(t * 9)
    # ---- 78.6 - 103: on the ground: the man grabs him, Arash, Negar, the last message
    pos = K_FALL.copy()
    fall = seg(t, 78.6, 79.0)
    fc = 180.0 if t < 79.2 else lerp(180, 360, seg(t, 79.2, 79.9))
    st.update(sit=seg(t, 78.8, 79.4), arms="reach" if 80 < t < 88.6 else "rest", reach=55)
    if t < 79.2:
        hd, pt, rl = 180 + 10 * fall, lerp(-8, -55, fall), 18 * fall
        return pos, 180.0, st, hd, pt, rl
    eye = 0.75
    hs = {"up": look(K_FALL, eye, (MAN_GRAB.x, MAN_GRAB.y - 0.1 * seg(t, 80.0, 80.5), lerp(1.72, 1.08, seg(t, 80.0, 80.5))), 0), "door": look(K_FALL, eye, (14.5, 12.0, 1.6), 0),
          "away": look(K_FALL, eye, (15.95, 0.0, 1.4), 0), "away2": look(K_FALL, eye, (16.0, -5.0, 1.4), 0),
          "negar": look(K_FALL, eye, (14.75, 7.25, 0.95), 0), "arash": look(K_FALL, eye, (16.05, 7.35, 1.0), 0),
          "phone": (0, -40)}
    keys = [(79.2, "up", 0.7), (88.4, "door", 0.35), (89.0, "away", 0.5), (90.4, "away2", 0.8), (91.6, "arash", 0.8),
            (92.6, "negar", 0.7), (96.9, "phone", 0.5)]
    hd, pt = blend_keys(t, keys, hs)
    rl = 18 * (1 - seg(t, 79.2, 79.8))
    if 80.0 < t < 88.4:                           # shaken by the man
        hd += 3.5 * math.sin(t * 17) + 2 * math.sin(t * 29)
        pt += 3 * math.sin(t * 23)
        rl += 4 * math.sin(t * 19)
    return pos, fc, st, unwrap(hd, fc), pt, rl


# ================================================================== others
def arash_pos(t):
    return arash_state(t)[0]


def man_pos(t):
    return man_state(t)[0]


def dance_spot(cx, cy, r, w, t, ph):
    a = w * t + ph
    return Vector((cx + r * math.cos(a), cy + r * math.sin(a), 0))


def arash_dance(t):     # left of the couple, 1.5 m from Negar, sways a little
    return Vector((DF.x - 0.75 + 0.12 * math.sin(t * 0.7), DF.y + 0.1 * math.sin(t * 0.5), 0))


def negar_dance(t):
    return Vector((DF.x + 0.75 + 0.12 * math.sin(t * 0.8 + 1), DF.y + 0.15 + 0.1 * math.cos(t * 0.6), 0))


def arash_state(t):
    """-> pos, facing, st, look_at"""
    if t < 26.8:          # dancing in front of Kian, then with Negar
        p = arash_dance(t)
        fc = 180 + 25 * math.sin(t * 0.6) + (40 if 3.4 < t < 4.8 else 0) * 0
        st = dict(arms="dance", beat=1.1, smile=1.0, talking=speaking("arash", t))
        if 3.4 < t < 4.8:
            st.update(arms="wave")
        return p, fc, st, Vector((K0.x, K0.y, 1.45)) if t < 12 else None
    if t < 46:            # in the dark: looks around, then searches by the stage with his phone torch
        if t < 33.0:
            p = arash_dance(26.8)
            return p, 180 + 60 * math.sin(t * 1.3), dict(arms="rest", worry=1.2), None
        a0 = arash_dance(26.8)
        path = Path([(a0.x, a0.y), (0.3, 6.5), (-0.3, 7.6)])
        p, fc, mv, s = along(path, t, 33.0, 36.8)
        st = dict(walk=mv, phase=s / 0.7 * math.pi, arms="rest", worry=1.8, talking=speaking("arash", t), scream=0.6 if speaking("arash", t) else 0,
                  arm_r=(70, 60))
        if t > 36.8:
            fc = 0 + 70 * math.sin((t - 36.8) * 0.9)
        return p, fc, st, None
    if t < 88.2:
        return FAR, 0, dict(arms="rest"), None
    p, fc, mv, s = along(A_BACK, t, 88.2, 91.3)
    st = dict(run=mv, phase=s / 0.9 * math.pi, arms="run" if mv else "rest", worry=1.8, talking=speaking("arash", t),
              scream=0.8 if speaking("arash", t) else 0)
    if t > 91.3:
        st = dict(crouch=seg(t, 91.3, 92.0) * 0.9, arms="reach", reach=45, worry=1.6)
        fc = facing_of(K_FALL - p)
    return p, fc, st, Vector((K_FALL.x, K_FALL.y, 1.15)) if t > 91.3 else None


def negar_state(t):
    if t < 26.8:
        if t < 17.0:
            p = negar_dance(t)
            return p, 200 + 20 * math.sin(t * 0.7), dict(arms="dance", beat=1.1, seed=3, smile=1.0), None, 0.0
        start = negar_dance(17.0)
        path = Path([(start.x, start.y), (1.25, 6.75), (BRIDE.x, 7.6), (BRIDE.x, BRIDE.y - 0.25)])
        p, fc, mv, s = along(path, t, 17.0, 20.6)
        z = STAGE_Z * seg(s, 2.0, path.L - 0.3) if False else STAGE_Z * min(1.0, max(0.0, (p.y - 7.75) / 0.6))
        if t < 20.6:
            return p, fc, dict(walk=mv, phase=s / 0.6 * math.pi, smile=0.6), None, z
        sit = seg(t, 20.6, 21.4)
        return Vector((BRIDE.x, BRIDE.y - 0.12 * sit, 0)), lerp(fc, 180, sit), dict(sit=sit, smile=0.7, arms="rest"), None, STAGE_Z
    if t < 27.6:
        return Vector((BRIDE.x, BRIDE.y - 0.12, 0)), 180, dict(sit=1, worry=1.4, arms="rest"), None, STAGE_Z
    if t < 72.4:          # hiding beside the fridge
        cry = 1.0 if 54 < t < 58.6 else 0.4
        return NEGAR_HIDE, 90, dict(crouch=0.9, arms="hug", hug=0.6, worry=2.0, talking=speaking("negar", t),
                                    cry=cry), Vector((K_HIDE.x, K_HIDE.y, 0.75)) if t < 61 else Vector((S.K_DOOR.x, S.K_DOOR.y, 1.2)), 0.0
    if t < 91.0:
        p, fc, mv, s = along(N_RUN, t, 72.4, 78.0, lin=True)
        st = dict(run=mv, phase=s / 0.85 * math.pi, arms="run" if mv else "rest", worry=2.0,
                  talking=speaking("negar", t), scream=0.9 if speaking("negar", t) else 0)
        if t > 78.0:
            fc = facing_of(K_FALL - p)
            st.update(arms="reach" if 83.4 < t < 85.2 else "hug", hug=0.5, reach=60)
        return p, fc, st, Vector((MAN_GRAB.x, MAN_GRAB.y, 1.4)) if t > 78 else None, 0.0
    p, fc, mv, s = along(N_BACK, t, 91.0, 92.4)
    # close to the camera here: a small crying mouth (the full "open" key reads like a beard from below)
    mo_ = 0.08 + (0.22 * (0.5 + 0.5 * math.sin(t * 15)) if speaking("negar", t) else 0.0)
    st = dict(walk=mv, phase=s / 0.6 * math.pi, worry=2.0, cry=1.0, talking=speaking("negar", t),
              mouth=dict(open=0.0, frown=0.0, smile=0.0))
    if t > 92.4:
        fc = facing_of(K_FALL - p)
        st.update(crouch=seg(t, 92.4, 93.0) * 0.95, arms="reach", reach=50)
    return p, fc, st, Vector((K_FALL.x, K_FALL.y, 1.15)) if t > 92.4 else None, 0.0


def man_state(t):
    if t < 24.55:         # still, between the cypresses, looking at Kian
        return MAN_GARDEN, facing_of(K0 - MAN_GARDEN), dict(arms="rest"), Vector((K0.x, K0.y, 1.45))
    if t < 63.0:
        return FAR, 0, dict(arms="rest"), None
    if t < 70.6:
        p, fc, mv, s = along(M_IN, t, 63.4, 68.4)
        st = dict(walk=mv * 0.7, phase=s / 0.7 * math.pi, arms="rest", arm_r=(75, 20), talking=speaking("man", t))
        if t > 68.4:
            fc = 200 + 50 * math.sin((t - 68.4) * 1.2)
        return p, fc, st, None
    if t < 72.6:
        p = Vector((11.2, 12.0, 0))
        fc = lerp(200, facing_of(K_HIDE - p), seg(t, 70.0, 70.6))
        return p, fc, dict(arms="rest", arm_r=(75, 20), talking=speaking("man", t)), Vector((K_HIDE.x, K_HIDE.y, 0.8))
    if t < 80.0:
        p, fc, mv, s = along(M_CHASE, t, 72.6, 80.0, lin=True)
        return p, fc, dict(run=mv, phase=s / 0.95 * math.pi, arms="run"), None
    if t < 88.8:          # holding Kian down by the collar
        k_ = seg(t, 80.0, 80.5) * (1 - seg(t, 88.3, 88.8))
        return MAN_GRAB + Vector((0, 0.3 * k_, 0)), 180, dict(crouch=0.95 * k_, arms="reach", reach=62, lean=4, talking=speaking("man", t)), Vector((K_FALL.x, K_FALL.y, 0.8))
    if t < 92.5:
        p, fc, mv, s = along(M_AWAY, t, 88.8, 92.5, lin=True)
        return p, fc, dict(run=mv, phase=s / 0.95 * math.pi, arms="run"), None
    return FAR, 0, dict(arms="rest"), None


# guests: (key) -> state function
def ring(k, i, n=5):
    def f(t):
        def spot(u):          # all slots sway together along the arc (±4°), so the gaps never close
            return dance_spot(DF.x, DF.y, RING_R, 0, 0, math.radians(RING_A[i] + 4 * math.sin(u * 0.6)))
        if t < POWER_OFF:
            p = spot(t)
            fc = facing_of(Vector((DF.x, DF.y, 0)) - p) + 12 * math.sin(t * 0.9 + i)
            return p, fc, dict(arms="dance", beat=1.05 + 0.05 * i, seed=i, smile=1.0), None, 0.0
        p = spot(POWER_OFF)
        fc = facing_of(Vector((DF.x, DF.y, 0)) - p) + 70 * math.sin(t * 0.5 + i)
        st = dict(arms="rest", worry=1.0, seed=i)
        if t > 28.5 + 0.4 * i and i % 2 == 0:
            st.update(arm_r=(80, 55))     # phone torch up
        if k == "g_man2":
            st.update(talking=speaking("guest", t))
        return p, fc, st, None, 0.0
    return f


def clapper(p, fc0, i):
    def f(t):
        if t < POWER_OFF:
            return p, fc0 + 8 * math.sin(t * 0.7 + i), dict(arms="clap", beat=1.05, seed=i, smile=1.0), None, 0.0
        return p, fc0 + 50 * math.sin(t * 0.6 + i), dict(arms="rest", worry=1.2, seed=i), None, 0.0
    return f


def seated(tbl, k, i):
    c, rot = H["tables"][tbl]
    a = math.radians(rot) + k * math.pi / 4
    p = c + Vector((1.12 * math.cos(a), 1.12 * math.sin(a), 0))
    fc = facing_of(c - p)

    def f(t):
        st = dict(sit=1.0, arms="desk" if t < POWER_OFF else "rest", seed=i, talking=(math.sin(t * 0.7 + i) > 0.3) if t < POWER_OFF else 0,
                  smile=0.6 if t < POWER_OFF else 0, worry=0 if t < POWER_OFF else 1.0)
        return p, fc + (0 if t < POWER_OFF else 40 * math.sin(t * 0.4 + i)), st, None, 0.0
    return f


def runner(t):        # the little boy runs round the dancers
    if t < POWER_OFF:
        p = dance_spot(DF.x, DF.y + 0.6, 3.6, 0.55, t, 0.5)
        return p, facing_of(dance_spot(DF.x, DF.y + 0.6, 3.6, 0.55, t + 0.2, 0.5) - p), dict(run=1, phase=t * 9, arms="run", smile=1.0), None, 0.0
    p = dance_spot(DF.x, DF.y + 0.6, 3.6, 0.55, POWER_OFF, 0.5)
    return p, 0, dict(arms="hug", hug=0.4, worry=1.6), None, 0.0


# table indices: tables are listed side by side from y=-19 (0..9 for x<0, 10..19 for x>0); 8/9 and 18/19 are nearest the floor
GSTATE = {"nina": ring("nina", 0), "arian": ring("arian", 1), "g_girl": ring("g_girl", 2), "g_man2": ring("g_man2", 3),
          "g_woman3": ring("g_woman3", 4), "mom": clapper(Vector((-3.7, 2.2, 0)), -60, 5),
          "g_aunt": clapper(Vector((3.6, 2.0, 0)), 60, 6), "kazemi": seated(8, 1, 7), "g_uncle": seated(18, 4, 8), "g_boy": clapper(Vector((2.4, 1.0, 0)), 35, 9)}

# ================================================================== phone (in Kian's left hand)
ph_dark = P.mat("Phone dark", (0.06, 0.06, 0.07), 0.3)
phone = P.empty("Phone", (0, 0, 0))
ph_body = P.box((0, 0, 0), (0.072, 0.15, 0.008), ph_dark, "Phone body", bevel=0.006)
P.parent_keep(ph_body, phone)
lens_ring = P.cyl((0.022, 0.055, -0.0045), (0.022, 0.055, -0.006), 0.007, P.mat("Lens", (0.02, 0.02, 0.02), 0.1), "Phone lens")
lens_ring.parent = phone
SCR = ("ph_rec", "ph_msg1", "ph_photo", "ph_torch", "ph_torch_msg3", "ph_call", "ph_last")
screens = {}
for nm in SCR:
    m = P.image(nm, os.path.join(TEX, nm + ".png"), strength=0.75)
    o = P.plane((0, 0, 0.0045), (0.066, 0.138), m, (0, 0, 0), nm)
    P.parent_keep(o, phone)
    screens[nm] = o
SCREEN_T = [(0, "ph_rec"), (7.2, "ph_msg1"), (13.0, "ph_photo"), (15.4, None), (27.8, "ph_torch"), (31.6, "ph_torch_msg3"),
            (33.6, "ph_torch"), (61.0, None), (69.95, "ph_call"), (72.4, None), (96.9, "ph_last")]
PH_WIN = ((0.0, 15.6), (27.4, 61.2), (69.8, 72.5), (96.7, 103.5))


def phone_up(t):
    w = 0.0
    for a, b in PH_WIN:
        w = max(w, (seg(t, a, a + 0.5) if a > 0 else 1.0) * (1 - seg(t, b - 0.5, b)))
    return w


def phone_pose(t):
    """(x, y, z) in camera space + tilt: filming = a little higher, reading = the usual grip, torch = low and forward"""
    if t < 15.6:
        return (0.02, -0.075, -0.33), -8
    if 51.0 < t < 61.2:                 # hiding with her: phone low in the corner, torch on her from below
        lo = seg(t, 51.0, 51.8)
        return (lerp(0.03, 0.075, lo), lerp(-0.13, -0.17, lo), -0.36), lerp(-26, -34, lo)
    if 27.4 < t < 61.2:
        read = seg(t, 31.2, 31.6) * (1 - seg(t, 33.4, 33.8))
        return (lerp(0.03, 0.02, read), lerp(-0.13, -0.075, read), lerp(-0.35, -0.33, read)), lerp(-26, -8, read)
    return (0.02, -0.075, -0.33), -8


torch = None
if True:
    bpy.ops.object.light_add(type="SPOT", location=(0, 0, 0))
    torch = bpy.context.object
    torch.name = "Phone torch"
    torch.data.energy = 0
    torch.data.spot_size = math.radians(55)
    torch.data.spot_blend = 0.6
    torch.data.color = (1.0, 0.96, 0.9)
    torch.data.shadow_soft_size = 0.01
    torch.parent = phone
    torch.location = (0.0, 0.095, -0.015)
for t_, e in ((0, 0), (27.9, 0), (28.0, 220), (60.9, 220), (61.0, 0)):
    torch.data.energy = e
    torch.data.keyframe_insert("energy", frame=fr(t_))
# her MakeHuman neck reads as a dark "beard" under the cartoon head in the close-ups: cover it with a skin neck
def _neck_cover(ch):
    rig = ch.rig
    nb = next(b for b in rig.data.bones if b.name.startswith("neck"))
    hb = rig.data.bones["head"]
    a_, b_ = rig.matrix_world @ nb.head_local, rig.matrix_world @ (hb.head_local + Vector((0, 0, 0.05)))
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.052, depth=(b_ - a_).length, location=(a_ + b_) / 2)
    o = bpy.context.object
    o.name = f"{ch.name} neck cover"
    o.rotation_euler = (b_ - a_).to_track_quat("Z", "Y").to_euler()
    bpy.ops.object.shade_smooth()
    head = next(x for x in ch.face_objects if x.name.endswith(" head"))
    o.data.materials.append(head.active_material)
    mw = o.matrix_world.copy()
    o.parent = rig
    o.parent_type = "BONE"
    o.parent_bone = nb.name
    o.matrix_world = mw
    return o


_neck_cover(negar)
# soft fill from Kian's side for the end in the alley: the big heads otherwise leave the necks in a black shadow
end_fill = P.area_light((15.3, 6.25, 0.45), (15.4, 7.3, 1.05), 0, 1.4, (1.0, 0.85, 0.7), name="End fill")
for t_, e in ((0, 0), (89.5, 0), (90.5, 14.0)):
    end_fill.data.energy = e
    end_fill.data.keyframe_insert("energy", frame=fr(t_))
# screen glow on his face/hand in the dark
scr_glow = P.area_light((0, 0, 0.03), (0, 0, 1), 0, 0.08, (0.8, 0.85, 1.0), name="Screen glow")
scr_glow.parent = phone
scr_glow.location = (0, 0, 0.03)
scr_glow.rotation_euler = (0, 0, 0)
for t_, e in ((0, 0), (69.9, 0), (70.0, 3.0), (72.4, 3.0), (72.5, 0), (96.8, 0), (97.0, 2.0)):
    scr_glow.data.energy = e
    scr_glow.data.keyframe_insert("energy", frame=fr(t_))

# the man's flashlight (in his right hand)
bpy.ops.object.light_add(type="SPOT", location=(0, 0, 0))
mtorch = bpy.context.object
mtorch.name = "Man flashlight"
mtorch.data.energy = 0
mtorch.data.spot_size = math.radians(32)
mtorch.data.spot_blend = 0.35
mtorch.data.color = (1.0, 0.95, 0.85)
ft = P.cyl((0, 0, 0), (0, 0, 0.18), 0.022, P.mat("Flashlight", (0.05, 0.05, 0.05), 0.4, 0.5), "Flashlight body")
for t_, e in ((0, 0), (63.2, 0), (63.3, 260), (72.6, 260), (72.7, 0)):
    mtorch.data.energy = e
    mtorch.data.keyframe_insert("energy", frame=fr(t_))

# guests' phone torches after the power cut (on the dancers holding their phones up)
g_torches = []
for k in ([] if LITE else ("nina", "g_girl", "g_woman3")):
    bpy.ops.object.light_add(type="SPOT", location=(0, 0, 0))
    gl = bpy.context.object
    gl.name = "Guest torch " + k
    gl.data.spot_size = math.radians(60)
    gl.data.color = (1.0, 0.96, 0.9)
    gl.data.energy = 0
    gl.data.keyframe_insert("energy", frame=1)
    i = GUEST_KEYS.index(k)
    gl.data.keyframe_insert("energy", frame=fr(28.5 + 0.4 * i))
    gl.data.energy = 35
    gl.data.keyframe_insert("energy", frame=fr(28.6 + 0.4 * i))
    g_torches.append((k, gl))

# ================================================================== power: flicker, off, back on
def power(t):
    if t < 24.35:
        return 1.0
    if t < 24.75:                         # a flicker: the man is gone after it
        return 0.15 if int(t * 20) % 2 else 1.0
    if t < 26.4:
        return 1.0
    if t < POWER_OFF:
        return 0.1 if int(t * 16) % 2 else 1.0
    if t < POWER_ON:
        return 0.0
    if t < POWER_ON + 0.5:
        return 0.2 if int(t * 14) % 2 else 1.0
    return 1.0


lights = [(l, l.data.energy) for l in H["lights"]]
emats = []
for m in H["emit_mats"]:
    nd = [n for n in m.node_tree.nodes if n.type == "EMISSION"][0]
    emats.append((nd, nd.inputs["Strength"].default_value))
for m in bpy.data.materials:              # the welcome/DJ signs and the banner glow too
    if m.name in ("Banner", "DJ sign", "Welcome sign"):
        p = m.node_tree.nodes["Principled BSDF"]
        emats.append((p, p.inputs["Emission Strength"].default_value))
prev = None
for f in range(1, N + 2):
    t = (f - 1) / FPS
    v = power(t)
    if v == prev and f not in (N + 1,):
        continue
    for ff in ((f - 1, prev), (f, v)) if prev is not None else ((f, v),):
        if ff[1] is None:
            continue
        for l, e in lights:
            l.data.energy = e * ff[1]
            l.data.keyframe_insert("energy", frame=ff[0])
        for nd, e in emats:
            key = "Strength" if nd.type == "EMISSION" else "Emission Strength"
            nd.inputs[key].default_value = e * ff[1]
            nd.inputs[key].keyframe_insert("default_value", frame=ff[0])
    prev = v
# moving heads sweep while the music plays
for i, s in enumerate(H["movers"]):
    s.rotation_mode = "XYZ"
    for f in range(1, fr(POWER_OFF) + 2, 6):
        t = (f - 1) / FPS
        s.rotation_euler = (math.radians(20 * math.sin(t * 0.8 + i)), math.radians(25 * math.sin(t * 0.6 + i * 1.7)), 0)
        s.keyframe_insert("rotation_euler", frame=f)

# ---- the bouquet: in Negar's hands, then left on her seat
bq = H["bouquet"]
bq.location = (BRIDE.x + 0.1, BRIDE.y - 0.05, STAGE_Z + 0.5)
bq.rotation_euler = (math.radians(70), 0, math.radians(20))
# ---- rose petals on the way to the kitchen
petal_m = P.mat("Petal", (0.75, 0.05, 0.1), 0.5)
pet = P.cyl((0, 0, 0), (0, 0, 0.002), 0.018, petal_m, "Petal", 8)
pet.scale = (1.0, 0.7, 1.0)
PET = S.proto("Petal", [pet])
rr = random.Random(3)
for i in range(90):
    s_ = rr.uniform(0.25, 1.0) * P_TO_K.L
    p = P_TO_K.at(s_) + Vector((rr.uniform(-0.35, 0.35), rr.uniform(-0.35, 0.35), 0.045 if P_TO_K.at(s_).y < 7.0 else 0.005))
    S.inst(PET, p, rr.uniform(0, 360))

# ================================================================== keyed window (memory: only the frames rendered)
_KEEP = None
if "--render" in args:
    _a, _b = map(int, args[args.index("--render") + 1].split("-"))
    _KEEP = set(range(max(1, _a - 3), _b + 4))
if "--still" in args:
    _KEEP = _KEEP or set()
    for _v in args[args.index("--still") + 1].split(","):
        _KEEP |= set(range(max(1, int(_v) - 3), int(_v) + 4))
if "--overlap" in args:
    _oa, _ob = map(int, args[args.index("--overlap") + 1].split("-"))
    _KEEP = (_KEEP or set()) | set(range(max(1, _oa - 3), _ob + 4))
if SHOT:
    _KEEP = _KEEP or set()
    _KEEP |= set(range(fr(3.0) - 3, fr(3.0) + 4)) | set(range(fr(12.4) - 3, fr(12.4) + 4))
if _KEEP is not None:
    _KEEP.add(1)

    def _windowed(fn):
        def w(frame, *a, **k):
            if frame in _KEEP:
                return fn(frame, *a, **k)
        return w
    for _ch in CAST:
        _ch.animate = _windowed(_ch.animate)

print("animating", N, "frames", flush=True)
cam_keys = []
for f in range(1, N + 2):
    t = (f - 1) / FPS
    if f == 1:
        sc.frame_set(1)
    pos, fc, st, hd, pt, rl = kian_state(t)
    up = phone_up(t)
    zk = -0.42 * seg(t, 78.8, 79.4) if t > 78.6 else 0.0
    me.animate(f, t, pos, fc, z_extra=zk, hands="grip_l" if up > 0.25 else "relaxed", **st)
    eye_up = 0.06
    cam_keys.append((f, hd, pt, rl, eye_up, 0.08))
    p, fc, st, la = arash_state(t)
    arash.animate(f, t, p, fc, look_at=la, **st)
    p, fc, st, la, z = negar_state(t)
    negar.animate(f, t, p, fc, z_extra=z, look_at=la, **st)
    p, fc, st, la = man_state(t)
    man.animate(f, t, p, fc, look_at=la, **st)
    for k, ch in guests.items():
        p, fc, st, la, z = GSTATE[k](t)
        ch.animate(f, t, p, fc, z_extra=z, look_at=la, **st)
    # the bouquet stays on the seat; Negar holds it while she dances (simple: it appears on the seat once she sits)
for ch in CAST:
    ch.flush()
bq_hide = [o for o in bq.children]
for o in bq_hide:
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=1)
    o.hide_render = False
    o.keyframe_insert("hide_render", frame=fr(27.6))

# ---- camera
me.bind_camera(1)
pov.drive_camera(me, cam_keys)
me.cam.data.lens = 24
me.cam.data.sensor_width = 36
me.cam.data.sensor_fit = "VERTICAL"
sc.camera = me.cam
# a slow push-in when he spots the man between the cypresses (eyes focusing, not a zoom effect)
for t_, L in ((0, 24), (21.0, 24), (22.6, 34), (24.3, 34), (24.9, 24)):
    me.cam.data.lens = L
    me.cam.data.keyframe_insert("lens", frame=fr(t_))

# ---- phone in the left hand
phone.parent = me.cam
phone.rotation_mode = "XYZ"
for f in range(1, N + 2, 2):
    t = (f - 1) / FPS
    w = phone_up(t)
    (x, y, z), tilt = phone_pose(t)
    phone.location = (x, lerp(-0.45, y, w), z)
    phone.rotation_euler = (math.radians(lerp(-45, tilt, w)), 0, math.radians(-3))
    phone.keyframe_insert("location", frame=f)
    phone.keyframe_insert("rotation_euler", frame=f)
    name = [n for tt, n in SCREEN_T if t >= tt][-1]
    for nm, o in screens.items():
        o.hide_render = nm != name
        o.keyframe_insert("hide_render", frame=f)
grip = P.empty("Phone grip")
grip.parent = phone
grip.location = (-0.02, -0.075, -0.038)
_hb = me.rig.data.bones
_M = _hb["hand_l"].matrix_local.to_3x3()
_across = (_hb["index_01_l"].head_local - _hb["pinky_01_l"].head_local)
_t = (_M.transposed() @ _across)
_t.y = 0.0
_t.normalize()
_L = Matrix((_t, Vector((0, 1, 0)), _t.cross(Vector((0, 1, 0))))).transposed()
_F = Vector((0.72, 0.69, 0.0)).normalized()
_T = Vector((-0.69, 0.72, 0.0)).normalized()
_T = (_T - _F * _T.dot(_F)).normalized()
_G = Matrix((_T, _F, _T.cross(_F))).transposed()
palm = P.empty("Phone palm")
palm.parent = phone
palm.matrix_parent_inverse = Matrix.Identity(4)
palm.rotation_mode = "QUATERNION"
palm.rotation_quaternion = (_G @ _L.transposed()).to_quaternion()
_cr = me.rig.pose.bones["hand_l"].constraints.new("COPY_ROTATION")
_cr.target = palm
_cr.influence = 0.0
for a, b in PH_WIN:
    a_ = max(a, 0.3)
    for f_, v in ((max(1, fr(a_ + 0.2) - 8), 0.0 if a > 0 else 1.0), (fr(a_ + 0.5), 1.0), (fr(b - 0.4), 1.0), (fr(b - 0.4) + 8, 0.0)):
        _cr.influence = v
        _cr.keyframe_insert("influence", frame=f_)
for a, b in PH_WIN:
    me.reach("l", max(9, fr(a + 0.2)), max(10, fr(a + 0.5)), grip, fr(b - 0.4))

# ---- kitchen door: his right hand pushes it open (44.2 - 45.0); the man leaves it open; back door: Negar pushes it
kd = H["doors"]["kdoor"]
for t_, a in ((0, 0), (44.3, 0), (45.1, -78), (63.0, -78), (63.4, -95)):
    kd.rotation_euler.z = math.radians(a)
    kd.keyframe_insert("rotation_euler", index=2, frame=fr(t_))
push = P.empty("Door push")
push.parent = kd
push.location = (0.0, 0.75, 1.05)
me.reach("r", fr(44.0), fr(44.35), push, fr(45.0))
bd = H["doors"]["back"]
for t_, a in ((0, 0), (73.6, 0), (74.1, -100)):
    bd.rotation_euler.z = math.radians(a)
    bd.keyframe_insert("rotation_euler", index=2, frame=fr(t_))

# ---- a little dust in the kitchen air so the flashlight beams show
hz = P.box(((S.KX0 + S.KX1) / 2, (S.KY0 + S.KY1) / 2, 1.5), (S.KX1 - S.KX0 - 0.3, S.KY1 - S.KY0 - 0.3, 2.95),
           bpy.data.materials.new("Kitchen dust"), "Kitchen dust")
_m = hz.data.materials[0]
_nt = _m.node_tree
_nt.nodes.remove(_nt.nodes["Principled BSDF"])
_v = _nt.nodes.new("ShaderNodeVolumePrincipled")
_v.inputs["Density"].default_value = 0.022
_v.inputs["Anisotropy"].default_value = 0.4
_nt.links.new(_v.outputs[0], _nt.nodes["Material Output"].inputs["Volume"])
# ---- the man's flashlight: held at chest height in front of him, aimed where he looks (keyed per frame)
for f in range(fr(63.0), fr(73.0) + 1):
    t = (f - 1) / FPS
    p, fc, st, la = man_state(t)
    a_ = math.radians(fc)
    fwd = Vector((-math.sin(a_), math.cos(a_), 0))
    side = Vector((math.cos(a_), math.sin(a_), 0))
    src = p + fwd * 0.42 - side * 0.18 + Vector((0, 0, 1.25))
    if la is not None:
        tgt = Vector(la)
    else:                                   # sweeps the far walls and the corners of the kitchen
        tgt = Vector((13.9, 10.6 + 2.6 * math.sin(t * 0.9), 0.9 + 0.5 * math.sin(t * 1.3)))
    src = src + fwd * 0.15
    dn = (tgt - src).normalized()
    for o in (mtorch, ft):
        o.location = src + dn * (0.13 if o is mtorch else 0.0)
        o.rotation_euler = (tgt - src).to_track_quat("-Z", "Y").to_euler() if o is mtorch else (tgt - src).to_track_quat("Z", "Y").to_euler()
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
ft.location = FAR
ft.keyframe_insert("location", frame=fr(62.9))
ft.keyframe_insert("location", frame=fr(73.1))
# guests' torches: phones held up in front of them
for k, gl in g_torches:
    for f in range(fr(28.0), fr(36.8) + 1, 2):
        t = (f - 1) / FPS
        p, fc, st, la, z = GSTATE[k](t)
        a_ = math.radians(fc)
        fwd = Vector((-math.sin(a_), math.cos(a_), 0))
        gl.location = p + fwd * 0.35 + Vector((0, 0, 1.45))
        gl.rotation_euler = (fwd + Vector((0, 0, -0.25))).to_track_quat("-Z", "Y").to_euler()
        gl.keyframe_insert("location", frame=f)
        gl.keyframe_insert("rotation_euler", frame=f)

# ================================================================== render settings
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.cycles.diffuse_bounces = 3
sc.cycles.glossy_bounces = 3
sc.cycles.transmission_bounces = 6
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.cycles.light_sampling_threshold = 0.01
sc.render.resolution_x, sc.render.resolution_y = (270, 480) if LITE else (540, 960)
sc.render.fps = FPS
sc.render.use_persistent_data = False
sc.render.use_simplify = True
sc.cycles.texture_limit_render = "1024"
sc.render.simplify_subdivision_render = int(os.environ.get("SUBDIV", "1"))
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = float(os.environ.get("EXPO", "0.4"))
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 93
sc.frame_start, sc.frame_end = 1, N

if SHOT:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    keep_cam = sc.camera
    vis = {o: o.hide_render for o in [phone, ph_body, lens_ring] + list(screens.values()) + list(me.face_objects)}
    for o in [phone, ph_body, lens_ring] + list(screens.values()):
        o.hide_render = True
    for shot in SHOT.split(","):
        if shot == "dance":             # what Kian's phone camera sees at t=3: the camera itself, without the phone
            sc.camera = keep_cam
            sc.frame_set(fr(3.0))
            for o in [phone, ph_body, lens_ring] + list(screens.values()) + me.objects:
                o.animation_data_clear() if o in screens.values() else None
                o.hide_render = True
            sc.render.filepath = os.path.join(HERE, "test", "shot_dance.jpg")
        else:                           # the stranger's photo of Kian from behind (t=12.4), his head is in it
            for o in me.face_objects:
                o.hide_render = False
            c2 = bpy.data.objects.new("Photo cam", bpy.data.cameras.new("Photo cam"))
            sc.collection.objects.link(c2)
            c2.data.lens = 30
            c2.data.sensor_fit = "VERTICAL"
            c2.location = (-1.6, -4.4, 1.62)
            c2.rotation_euler = (Vector((K0.x + 0.2, K0.y + 1.5, 1.25)) - c2.location).to_track_quat("-Z", "Y").to_euler()
            sc.camera = c2
            sc.frame_set(fr(12.4))
            sc.render.filepath = os.path.join(HERE, "test", "shot_back.jpg")
        bpy.ops.render.render(write_still=True)
    sc.camera = keep_cam
    for o, v in vis.items():
        o.hide_render = v
if "--still" in args:
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    for _o in bpy.data.objects:          # diagnostics: DIAG_HIDE="name part" hides those objects
        if "Negar" in _o.name and os.environ.get("DIAG_HIDE"):
            print("DIAGNAME", _o.name, _o.type, flush=True)
        if os.environ.get("DIAG_HIDE") and _o.name in os.environ["DIAG_HIDE"].split(","):
            print("DIAG hide", _o.name, _o.type)
            _o.hide_render = True
    for v in args[args.index("--still") + 1].split(","):
        f = int(v)
        sc.frame_set(f)
        cm = me.cam.matrix_world
        print("MANHEAD", f, tuple(round(v, 2) for v in man.rig.matrix_world @ man.rig.pose.bones["head"].head), flush=True)
        print("TORCH", torch.data.energy, tuple(round(v, 2) for v in torch.matrix_world.translation), tuple(round(v, 2) for v in (torch.matrix_world.to_3x3() @ Vector((0, 0, -1)))))
        dg = bpy.context.evaluated_depsgraph_get()
        for dv in ((0, 0, -1), (0, -0.3, -1), (0.3, 0, -1), (-0.3, 0, -1), (0, 0.3, -1)):
            d_ = (cm.to_3x3() @ Vector(dv)).normalized()
            o0 = cm.translation.copy()
            out = []
            for _k in range(4):
                hit = sc.ray_cast(dg, o0, d_)
                if not hit[0]:
                    break
                out.append((hit[4].name, hit[4].hide_render, round((hit[1] - cm.translation).length, 2)))
                o0 = hit[1] + d_ * 0.002
            print("RAY", dv, out)
        mw = mtorch.matrix_world
        dd = (mw.to_3x3() @ Vector((0, 0, -1))).normalized()
        hh = sc.ray_cast(dg, mw.translation, dd)
        print("MTE", mtorch.data.energy, mtorch.hide_render, mtorch.data.type, hh[0], hh[4].name if hh[0] else None, round((hh[1] - mw.translation).length, 2) if hh[0] else None)
        print("MT", tuple(round(v, 2) for v in mw.translation), tuple(round(v, 2) for v in (mw.to_3x3() @ Vector((0, 0, -1)))),
              "negar", tuple(round(v, 2) for v in negar.rig.location), "arash", tuple(round(v, 2) for v in arash.rig.location))
        print("DBG", f, "cam", tuple(round(v, 2) for v in cm.translation), "fwd", tuple(round(v, 2) for v in (cm.to_3x3() @ Vector((0, 0, -1)))),
              "man", tuple(round(v, 2) for v in man.rig.location), "kian", tuple(round(v, 2) for v in me.rig.location), flush=True)
        sc.render.filepath = os.path.join(HERE, "test", f"r_{f:04d}.jpg")
        bpy.ops.render.render(write_still=True)
if "--render" in args:
    a, b = map(int, args[args.index("--render") + 1].split("-"))
    sc.frame_start, sc.frame_end = a, b
    sc.frame_step = 2
    sc.render.filepath = os.path.join(HERE, "frames", "f_")
    os.makedirs(os.path.join(HERE, "frames"), exist_ok=True)
    sc.render.use_overwrite = False
    sc.render.use_placeholder = True
    bpy.ops.render.render(animation=True)


if "--overlap" in args:                      # do two people go into each other? bone points closer than 0.17 m
    from mathutils.kdtree import KDTree
    _oa, _ob = map(int, args[args.index("--overlap") + 1].split("-"))
    chars = [c for c in CAST if c.rig]
    bad = 0
    for f in range(_oa, _ob + 1, 4):
        sc.frame_set(f)
        pts = []
        for ci, c in enumerate(chars):
            mw = c.rig.matrix_world
            for pb in c.rig.pose.bones:
                if any(k in pb.name for k in ("eye", "jaw", "tongue", "lip", "brow", "cheek", "nose", "ear", "lid", "teeth")):
                    continue
                for u in (0.0, 0.5, 1.0):
                    pts.append((mw @ pb.head.lerp(pb.tail, u), ci, pb.name))
        kd = KDTree(len(pts))
        for i, (p, ci, n) in enumerate(pts):
            kd.insert(p, i)
        kd.balance()
        hits = {}
        for p, ci, n in pts:
            for q, j, d in kd.find_range(p, 0.17):
                cj = pts[j][1]
                if cj != ci:
                    key = tuple(sorted((chars[ci].rig.name, chars[cj].rig.name)))
                    if key not in hits or d < hits[key][0]:
                        hits[key] = (d, n, pts[j][2])
        for key, (d, n1, n2) in hits.items():
            bad += 1
            print("OVERLAP", f, round((f - 1) / 24, 2), key, round(d, 3), n1, n2, flush=True)
    print("OVERLAP_DONE", bad, flush=True)
