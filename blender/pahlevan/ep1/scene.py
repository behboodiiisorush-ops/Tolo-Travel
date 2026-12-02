"""«پهلوان‌ها — قسمت ۱: گودِ روغنی» — the whole episode in one scene (vertical 1080x1920, EEVEE, soft 3D).
    ../../cast/bpy.sh scene.py --save          -> scene.blend
    ../../cast/bpy.sh scene.py --stills 300,900 -> test/s_0300.png ...
Three sets share one village: A = morning at the spring, B = night at the pit, C = match day. Cuts are hard cuts.
"""
import bpy, sys, os, math, wave, array
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
CASTDIR = os.path.normpath(os.path.join(HERE, "..", "..", "cast"))
sys.path.insert(0, HERE)
sys.path.insert(0, CASTDIR)
bpy.ops.wm.read_factory_settings(use_empty=True)
import pahlevan_people as PP, props as P, cast as C  # noqa: E402
from captions import KEY_OF, CAPTIONS, END  # noqa: E402

FPS = 24
N = int(END * FPS)
CUT_B = KEY_OF["shahrokh3"][0] - 2.0     # morning -> night
CUT_C = KEY_OF["bahram3"][0] - 2.0       # night -> match day
sc = bpy.context.scene


def T(k, i=0):
    return KEY_OF[k][i]


def lerp(a, b, u):
    return a + (b - a) * u


def win(t, a, b, ease=0.0):
    """0 before a, 1 after b, smooth in between."""
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def vlerp(a, b, u):
    return tuple(lerp(x, y, u) for x, y in zip(a, b))


def face_to(src, dst):
    dx, dy = dst[0] - src[0], dst[1] - src[1]
    return math.degrees(math.atan2(-dx, dy))


def path(t, pts):
    """pts: [(time, (x, y)), ...] -> position (smooth between keys)"""
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, p0), (t1, p1) in zip(pts, pts[1:]):
        if t <= t1:
            return vlerp(p0, p1, win(t, t0, t1))
    return pts[-1][1]


def walking(t, pts):
    for (t0, p0), (t1, p1) in zip(pts, pts[1:]):
        if t0 < t < t1 and (abs(p0[0] - p1[0]) + abs(p0[1] - p1[1])) > 0.05:
            return 1.0
    return 0.0


# ======================================================================= talking levels from the clips
def _env(path_):
    w = wave.open(path_)
    sr, n = w.getframerate(), w.getnframes()
    a = array.array("h", w.readframes(n))
    hop = sr // FPS
    rms = []
    for i in range(0, len(a), hop):
        seg = a[i:i + hop]
        rms.append((sum(x * x for x in seg[::8]) / max(1, len(seg[::8]))) ** 0.5)
    top = sorted(rms)[int(len(rms) * 0.95)] or 1.0
    return [min(1.0, r / top) for r in rms]


ENV = {}
for s, e, who, _ in CAPTIONS:
    k = [kk for kk, v in KEY_OF.items() if v == (s, e)][0]
    ENV[k] = (s, who, _env(os.path.join(HERE, "clips", k + ".wav")))


def talk(who, t):
    for k, (s, w, env) in ENV.items():
        if w == who and s <= t < s + len(env) / FPS:
            return env[int((t - s) * FPS)]
    return 0.0


# ======================================================================= materials & set
def m(name, rgb, rough=0.6, metal=0.0, **kw):
    return P.mat(name, rgb, rough, metal, **kw)


M_GROUND = m("Ground", (0.72, 0.58, 0.4), 0.95)
M_GRASS = m("Grass", (0.36, 0.52, 0.22), 0.9)
M_MUD = m("Mud brick", (0.78, 0.6, 0.42), 0.9)
M_MUD2 = m("Mud brick 2", (0.7, 0.5, 0.34), 0.9)
M_WOOD = m("Wood", (0.42, 0.27, 0.15), 0.7)
M_DARK = m("Window", (0.12, 0.08, 0.06), 0.8)
M_STONE = m("Stone", (0.62, 0.6, 0.56), 0.85)
M_WATER = m("Water", (0.12, 0.42, 0.62), 0.05)
M_PIT = m("Pit sand", (0.86, 0.72, 0.5), 0.95)
M_BRICK = m("Pit wall", (0.66, 0.36, 0.24), 0.85)
M_OIL = m("Oil", (0.03, 0.025, 0.02), 0.03)
M_SAND = m("Sand", (0.9, 0.78, 0.56), 1.0)
M_LEAF = m("Leaves", (0.25, 0.5, 0.2), 0.85)
M_TRUNK = m("Trunk", (0.38, 0.25, 0.15), 0.9)
M_MOUNT = m("Mountain", (0.55, 0.5, 0.52), 0.95)
M_SNOW = m("Snow", (0.95, 0.96, 0.98), 0.7)
M_PAPER = m("Parchment", (0.93, 0.85, 0.66), 0.8)
M_INK = m("Ink", (0.15, 0.1, 0.08), 0.8)
M_SEAL = m("Seal", (0.7, 0.08, 0.08), 0.4)
M_SACK = m("Sack", (0.62, 0.48, 0.3), 0.95)
M_JUG = m("Clay jug", (0.62, 0.32, 0.18), 0.6)
M_HAY = m("Hay", (0.86, 0.72, 0.36), 0.95)
M_LAMP = P.emit("Lantern glow", (1.0, 0.7, 0.35), 18.0)

PIT = (0.0, 0.0)
PIT_R = 2.2
POOL = (0.0, 5.0)
POOL_R = 1.5
TREE = (-3.3, 6.0)
BENCH = (2.9, 5.8)
HAY = (-3.7, -1.3)


def cyl(loc, r, h, mat, name, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(loc[0], loc[1], loc[2] + h / 2), vertices=verts)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def torus(loc, R, r, mat, name, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(location=loc, major_radius=R, minor_radius=r, rotation=rot,
                                     major_segments=64, minor_segments=16)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def rbox(loc, size, mat, name, bevel=0.08):
    o = P.box(loc, size, mat, name)
    b = o.modifiers.new("bev", "BEVEL")
    b.width, b.segments = bevel, 3
    return o


def build_set():
    # ground with grass patches
    P.plane((0, 0, 0), (120, 120), M_GROUND, name="ground")
    for i, (x, y, r) in enumerate([(-6, 3, 2.5), (5.5, 2, 2.0), (6, 9, 3), (-7, 10, 2.6), (3.5, -5, 1.8), (-5, -6, 2.2)]):
        g = cyl((x, y, 0.0), r, 0.02, M_GRASS, f"grass{i}")
        g.scale.y = 0.7
    # mountains far behind, snow caps
    for i, (x, y, r, h) in enumerate([(-30, 70, 22, 26), (5, 85, 30, 34), (38, 72, 24, 24), (-60, 90, 30, 30),
                                      (65, 95, 30, 30)]):
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=0, depth=h, location=(x, y, h / 2 - 1), vertices=10)
        mo = bpy.context.object
        mo.name = f"mountain{i}"
        mo.data.materials.append(M_MOUNT)
        bpy.ops.mesh.primitive_cone_add(radius1=r * 0.3, radius2=0, depth=h * 0.3, location=(x, y, h * 0.85 - 1), vertices=10)
        sn = bpy.context.object
        sn.name = f"snow{i}"
        sn.data.materials.append(M_SNOW)
    # village houses (mud brick, flat roofs, wooden beams, small windows) — nothing that ties it to a real place
    houses = [(-8, 12, 5, 4, 3.2, M_MUD), (-2.5, 13, 4.2, 4, 3.8, M_MUD2), (3, 12.5, 5, 4, 3.0, M_MUD),
              (8.5, 11, 4.5, 4, 3.5, M_MUD2), (-11, 5, 4, 5, 3.0, M_MUD2), (11, 4, 4, 5, 3.2, M_MUD),
              (-10, -3, 4, 4, 2.8, M_MUD), (10.5, -4, 4.5, 4, 3.0, M_MUD2)]
    for i, (x, y, w, d, h, mt) in enumerate(houses):
        rbox((x, y, h / 2), (w, d, h), mt, f"house{i}", 0.15)
        rbox((x, y, h + 0.12), (w + 0.25, d + 0.25, 0.24), M_MUD2 if mt is M_MUD else M_MUD, f"roof{i}", 0.08)
        face_y = y - d / 2 if y > 0 else y + d / 2
        sgn = -1 if y > 0 else 1
        if abs(x) > 9.5:
            face_x = x + (w / 2 if x < 0 else -w / 2)
            rbox((face_x, y, 0.95), (0.08, 0.9, 1.9), M_WOOD, f"door{i}", 0.02)
            rbox((face_x, y + 1.4, 1.7), (0.08, 0.6, 0.6), M_DARK, f"win{i}", 0.02)
        else:
            rbox((x - w * 0.2, face_y, 0.95), (0.9, 0.08, 1.9), M_WOOD, f"door{i}", 0.02)
            rbox((x + w * 0.22, face_y, 1.8), (0.6, 0.08, 0.6), M_DARK, f"win{i}", 0.02)
            for j in range(4):
                P.cyl(Vector((x - w / 2 + 0.6 + j * (w - 1.2) / 3, face_y, h - 0.25)),
                      Vector((x - w / 2 + 0.6 + j * (w - 1.2) / 3, face_y + sgn * 0.35, h - 0.25)), 0.07, M_WOOD, f"beam{i}{j}")
    # the spring: stone basin, water, a spout stone with a trickle
    torus((POOL[0], POOL[1], 0.32), POOL_R, 0.26, M_STONE, "basin rim")
    cyl((POOL[0], POOL[1], -0.4), POOL_R, 0.66, M_STONE, "basin wall", 64)
    water = cyl((POOL[0], POOL[1], 0.0), POOL_R - 0.05, 0.28, M_WATER, "water", 64)
    rbox((POOL[0], POOL[1] + POOL_R + 0.25, 0.7), (0.9, 0.5, 1.4), M_STONE, "spout stone", 0.12)
    P.cyl(Vector((POOL[0], POOL[1] + POOL_R + 0.02, 1.05)), Vector((POOL[0], POOL[1] + POOL_R - 0.4, 1.0)), 0.05, M_STONE, "spout")
    P.cyl(Vector((POOL[0], POOL[1] + POOL_R - 0.42, 1.0)), Vector((POOL[0], POOL[1] + POOL_R - 0.5, 0.28)), 0.035,
          m("Trickle", (0.55, 0.78, 0.95), 0.05), "trickle")
    # big old tree with the scroll nailed on it
    cyl((TREE[0], TREE[1], 0), 0.42, 3.2, M_TRUNK, "trunk", 20)
    for i, (dx, dy, dz, r) in enumerate([(0, 0, 3.6, 1.9), (-1.1, 0.4, 3.1, 1.3), (1.0, 0.2, 3.2, 1.4), (0.2, 0.9, 4.3, 1.3)]):
        P.sphere((TREE[0] + dx, TREE[1] + dy, dz), r, M_LEAF, f"canopy{i}")
    scroll = P.box((TREE[0], TREE[1] - 0.43, 1.75), (0.55, 0.02, 0.75), M_PAPER, "scroll")
    for j in range(5):
        P.box((TREE[0] + (0.06 if j % 2 else 0), TREE[1] - 0.445, 1.98 - j * 0.11), (0.36 - 0.1 * (j % 2), 0.01, 0.025), M_INK, f"scroll line{j}")
    P.sphere((TREE[0] + 0.15, TREE[1] - 0.45, 1.5), 0.05, M_SEAL, "seal")
    # bench stone
    rbox((BENCH[0], BENCH[1], 0.22), (1.6, 0.55, 0.44), M_STONE, "bench", 0.1)
    # the pit (gowd): sunken sand ring with a brick wall
    cyl((PIT[0], PIT[1], 0.0), PIT_R, 0.03, M_PIT, "pit floor", 64)
    torus((PIT[0], PIT[1], 0.18), PIT_R + 0.12, 0.18, M_BRICK, "pit wall")
    oil = cyl((PIT[0], PIT[1], 0.031), 1.75, 0.004, M_OIL, "oil", 64)
    sand = cyl((PIT[0], PIT[1], 0.036), 1.85, 0.004, M_SAND, "sand", 64)
    # haystack Jafar hides behind at night, with a lantern
    P.sphere((HAY[0], HAY[1], 0.45), 0.9, M_HAY, "hay", scale=(1.2, 0.9, 0.65))
    P.sphere((HAY[0] + 0.7, HAY[1] - 0.6, 0.15), 0.07, M_LAMP, "lantern")
    return dict(water=water, oil=oil, sand=sand)


SET = build_set()


def key_scale(o, pts):
    for i in range(3):
        C.write_fcurve(o, "scale", i, [(f, v) for f, v in pts])


# oil grows while Shahrokh pours at night; sand spreads after Jafar's throw
OIL0, OIL1 = T("shahrokh3") - 1.5, T("jafar2", 1)
SAND0, SAND1 = T("jafar4", 1) + 0.3, T("jafar4", 1) + 1.9
key_scale(SET["oil"], [(1, 0.001), (int(OIL0 * FPS), 0.001), (int(OIL1 * FPS), 1.0), (N, 1.0)])
key_scale(SET["sand"], [(1, 0.001), (int(SAND0 * FPS), 0.001), (int(SAND1 * FPS), 1.0), (N, 1.0)])

# ======================================================================= cast
bahram, jafar, sadegh, shahrokh = PP.spawn("bahram"), PP.spawn("jafar"), PP.spawn("sadegh"), PP.spawn("shahrokh")
CHARS = dict(bahram=bahram, jafar=jafar, sadegh=sadegh, shahrokh=shahrokh)


def head_h(ch):
    return ch.J["head"].z + ch.R * 1.0


def follow(o, ch, bone, head_tail=0.6, offset=(0, 0, 0)):
    c = o.constraints.new("COPY_LOCATION")
    c.target, c.subtarget, c.head_tail = ch.rig, bone, head_tail
    c.use_offset = True
    o.location = offset
    return c


# props that move: the jug (Shahrokh, night), the sack (Jafar -> Bahram)
jug = P.sphere((0, 0, 0), 0.13, M_JUG, "jug", scale=(1, 1, 1.25))
P.cyl(Vector((0, 0, 0.14)), Vector((0, 0, 0.25)), 0.05, M_JUG, "jug neck").parent = jug
follow(jug, shahrokh, "hand_r", 0.7, (0, -0.05, 0.05))
oilstream = P.cyl(Vector((0, 0, 0)), Vector((0, 0, -1.0)), 0.018, M_OIL, "oil stream")
follow(oilstream, shahrokh, "hand_r", 0.7, (0, -0.12, 0.0))
sack = P.sphere((0, 0, 0), 0.22, M_SACK, "sack", scale=(1, 1, 1.2))
P.sphere((0, 0, 0.27), 0.07, M_SACK, "sack tie").parent = sack
sandstream = P.cyl(Vector((0, 0, 0)), Vector((0, 0, -1.6)), 0.05, M_SAND, "sand stream")
splash = [P.sphere((0, 0, 0), 0.06 + 0.03 * (i % 3), m("Splash", (0.6, 0.82, 0.95), 0.05), f"splash{i}") for i in range(16)]
ripple = torus((POOL[0], POOL[1], 0.29), 0.3, 0.04, m("Ripple", (0.7, 0.88, 1.0), 0.05), "ripple")

# ======================================================================= positions
# set A (morning at the spring)
A_SHA = [(0, (-7.0, 1.5)), (2.6, (-7.0, 1.5)), (4.4, (-3.15, 4.95))]
A_BAH_DRINK = (0.45, 3.25)
A_BAH = [(0, A_BAH_DRINK), (T("bahram1") - 0.3, A_BAH_DRINK), (T("bahram1") + 1.6, (-1.55, 4.0))]
A_JAF = [(0, (1.7, 2.7)), (T("jafar1") - 0.4, (1.7, 2.7)), (T("jafar1") + 0.6, (0.6, 2.9))]
A_SAD = [(0, (BENCH[0], BENCH[1] - 0.45)), (T("sadegh1") - 1.6, (BENCH[0], BENCH[1] - 0.45)),
         (T("sadegh1") + 1.2, (-0.55, 3.2))]
# set B (night): Shahrokh walks round the pit pouring; Jafar behind the hay
B_JAF = (HAY[0] - 0.85, HAY[1] - 0.3)
# set C (match day)
C_BAH0, C_BAH = (-1.9, -2.6), (-0.85, 0.0)
C_SHA0, C_SHA = (1.9, -2.6), (0.9, 0.2)
C_JAF, C_SAD = (-2.95, -1.35), (2.95, -1.45)
T_SLIP0, T_FALL, T_UP = CUT_C + 1.6, T("bahram3", 1) - 0.3, T("shahrokh4") + 1.8
T_THROWSACK0, T_THROWSACK1 = T("jafar4") + 0.9, T("jafar4", 1) - 0.1
T_POUR0, T_POUR1 = SAND0, SAND1
T_GRAB, T_LIFT, T_THROW, T_SPLASH = SAND1 + 0.4, SAND1 + 1.1, SAND1 + 1.9, SAND1 + 2.65
POOL_SIT = (POOL[0], POOL[1] - 0.25)
T_RISE = T("bahram5", 1) - 1.3


def set_of(t):
    return "A" if t < CUT_B else ("B" if t < CUT_C else "C")


def animate_all():
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        S = set_of(t)
        # ---------------- Shahrokh
        tk = talk("shahrokh", t)
        st = dict(talking=tk, arms="rest")
        z_extra, rx, ry = 0.0, 0.0, 0.0
        if S == "A":
            pos = path(t, A_SHA)
            st["walk"] = walking(t, A_SHA)
            st["phase"] = t * 2 * math.pi * 1.0
            if t < 4.4:
                fac = face_to(A_SHA[0][1], A_SHA[-1][1])
            elif t < 5.4:
                fac, st["arms"] = 0, "bang"
            else:
                tgt = path(t, A_BAH) if t > T("bahram1") else (0.0, 0.0)
                fac = face_to(pos, tgt) if t > T("jafar1") else 180
            if T("shahrokh2") < t < T("shahrokh2", 1):     # points at the pit with a sly lean
                st["arm_l"] = (lerp(10, 80, win(t, T("shahrokh2") + 2.5, T("shahrokh2") + 3.3)) *
                               (1 - win(t, T("shahrokh2") + 6.0, T("shahrokh2") + 6.8)), 10)
                st["lean"] = -6
            st["worry"] = 0.0
        elif S == "B":
            a = (t - CUT_B) * 0.42 + 0.6
            rr = 1.15
            pos = (PIT[0] + rr * math.cos(a), PIT[1] + rr * math.sin(a))
            fac = math.degrees(a)            # walks round, the jug held out to the centre
            st.update(walk=1.0 if t < T("jafar2", 1) - 0.4 else 0.0, phase=t * 2 * math.pi * 0.8,
                      arm_r=(55, 40), lean=8)
        else:
            if t < T_GRAB:
                pts = [(CUT_C, C_SHA0), (CUT_C + 1.4, C_SHA)]
                pos = path(t, pts)
                st["walk"] = walking(t, pts)
                st["phase"] = t * 2 * math.pi
                fac = face_to(pos, path(t, [(0, C_BAH)]))
                if T("shahrokh4") - 0.5 < t < T("jafar3"):
                    st["arm_r"] = (70, 15)                 # points and laughs
                if t > T("jafar3"):
                    st["worry"] = 1.4 * win(t, T("jafar3") + 1.0, T("jafar3") + 2.0)
            elif t < T_THROW:                               # grabbed and lifted over Bahram's head
                u = win(t, T_GRAB + 0.1, T_LIFT)
                bp = (C_BAH[0] + 1.0, C_BAH[1] + 0.15)
                pos = vlerp(C_SHA, (bp[0] - 0.95 * u, bp[1]), u)
                z_extra = 2.05 * u
                ry = -90 * u
                fac = 90 - 90 * win(t, T_LIFT + 0.2, T_THROW)
                st.update(worry=2.0, arm_l=(150, 30), arm_r=(150, 30))
            elif t < T_SPLASH:                              # flies into the spring, spinning
                u = (t - T_THROW) / (T_SPLASH - T_THROW)
                p0 = (C_BAH[0] + 1.0 - 0.95, C_BAH[1] + 0.15)
                pos = vlerp(p0, POOL_SIT, u)
                z_extra = lerp(2.05, -0.55, u) + 2.2 * u * (1 - u) * 2
                ry = -90 - 300 * u
                fac = 0
                st.update(worry=2.0, arm_l=(150, 30), arm_r=(150, 30))
            else:                                           # sits in the water, then stands up
                pos = POOL_SIT
                up = win(t, T_RISE, T_RISE + 1.0)
                fac = 180
                st.update(sit=1.0 - up, worry=1.8 * (1 - up) + 0.4 * up)
                z_extra = lerp(-0.55, -0.25, up)
                if t > T("shahrokh5") and t < T("shahrokh5", 1):
                    st["arm_l"] = (60 + 30 * math.sin(t * 9), 40)
                    st["arm_r"] = (60 + 30 * math.sin(t * 9 + 1), 40)
                if t > T_RISE - 1.0 and up < 1:
                    st["arm_r"] = (65, 10)                  # takes Bahram's hand
        shahrokh.animate(f, t, (pos[0], pos[1], 0), fac, z_extra=z_extra, **st)
        shahrokh._put(shahrokh.rig, "rotation_euler", 0, f, math.radians(rx))
        shahrokh._put(shahrokh.rig, "rotation_euler", 1, f, math.radians(ry))
        shahrokh.hide(f, False)
        # ---------------- Bahram
        tk = talk("bahram", t)
        st = dict(talking=tk, arms="rest")
        z_extra, rx, ry = 0.0, 0.0, 0.0
        hidden = False
        if S == "A":
            pos = path(t, A_BAH)
            st["walk"] = walking(t, A_BAH)
            st["phase"] = t * 2 * math.pi * 0.9
            drink = 1 - win(t, T("jafar1") + 0.4, T("bahram1") - 0.3)
            st["crouch"] = 0.75 * drink
            if drink > 0.2:
                fac = 0
                st["arm_r"] = (70, 60)
            else:
                fac = face_to(pos, path(t, A_SHA))
                if t > T("sadegh1") - 0.5:
                    fac = face_to(pos, path(t, A_SAD))
            st["worry"] = 0.0
            if T("bahram1") - 0.3 < t < T("bahram1", 1):
                st["lean"] = 10
            if T("bahram2") < t < T("bahram2", 1) + 0.5:
                st["arms"] = "boost"                        # flexes both arms, laughing
        elif S == "B":
            pos, fac, hidden = (30, 30), 0, True
        else:
            pts = [(CUT_C, C_BAH0), (CUT_C + 1.4, C_BAH)]
            pos = path(t, pts)
            st["walk"] = walking(t, pts)
            st["phase"] = t * 2 * math.pi
            fac = face_to(pos, C_SHA)
            if T_SLIP0 < t < T_UP:                          # slips and windmills, falls on his bottom, gets up
                sl = win(t, T_SLIP0, T_SLIP0 + 0.3) * (1 - win(t, T_FALL, T_FALL + 0.15))
                pos = (pos[0] + 0.25 * math.sin((t - T_SLIP0) * 6.5) * sl, pos[1])
                rx = 14 * math.sin((t - T_SLIP0) * 8) * sl
                st["arm_l"] = (100 + 70 * math.sin(t * 9), 20)
                st["arm_r"] = (100 + 70 * math.sin(t * 9 + 3.1), 20)
                st["worry"] = 1.6
                fall = win(t, T_FALL, T_FALL + 0.2) * (1 - win(t, T_UP - 1.0, T_UP))
                st["sit"] = fall
                z_extra = -0.5 * fall
            if T("bahram4") - 0.8 < t < T("bahram4") + 1.8:
                st["look"] = (-15, 12)                      # stops and thinks
                st["arm_r"] = (95, 125)
            if T("bahram4") + 1.8 < t < T_THROWSACK1:
                fac = face_to(pos, C_JAF)
                st["arms"] = "reach"
                st["reach"] = 60
            if T_THROWSACK1 <= t < T_POUR1 + 0.2:            # pours the sand round the pit
                fac = face_to(pos, C_SHA) + 360 * win(t, T_POUR0, T_POUR1)
                st["arm_l"] = (75, 40)
                st["arm_r"] = (75, 40)
            if T_POUR1 + 0.2 <= t < T_THROW + 0.3:          # walks to Shahrokh, grabs, lifts
                pts2 = [(T_POUR1 + 0.2, C_BAH), (T_GRAB, (C_BAH[0] + 1.0, C_BAH[1] + 0.15))]
                pos = path(t, pts2)
                st["walk"] = walking(t, pts2)
                fac = face_to(C_BAH, C_SHA) if t < T_LIFT + 0.2 else lerp(-90, 0, win(t, T_LIFT + 0.2, T_THROW))
                st["arms"] = "boost" if t > T_GRAB else "reach"
                st["lean"] = 6
            if t >= T_THROW + 0.3:                          # to the spring, then holds out his hand
                p1 = (C_BAH[0] + 1.0, C_BAH[1] + 0.15)
                pts3 = [(T_THROW + 0.3, p1), (T("shahrokh5") + 0.5, p1), (T("shahrokh5") + 2.8, (0.15, 3.05))]
                pos = path(t, pts3)
                st["walk"] = walking(t, pts3)
                fac = 0 if t > T("shahrokh5") else face_to(pos, POOL)
                if t > T("bahram5") - 0.2:
                    st["arm_r"] = (lerp(10, 75, win(t, T("bahram5"), T("bahram5") + 0.8)), 10)
                    st["lean"] = 14
        bahram.animate(f, t, (pos[0], pos[1], 0), fac, z_extra=z_extra, **st)
        bahram._put(bahram.rig, "rotation_euler", 0, f, math.radians(rx))
        bahram.hide(f, hidden)
        # ---------------- Jafar
        tk = talk("jafar", t)
        st = dict(talking=tk, arms="rest")
        z_extra = 0.0
        if S == "A":
            pos = path(t, A_JAF)
            st["walk"] = walking(t, A_JAF)
            st["phase"] = t * 2 * math.pi * 1.2
            fac = face_to(pos, path(t, A_SHA)) if t > T("jafar1") - 0.8 else face_to(pos, POOL)
            st["worry"] = 1.5 if T("jafar1") - 0.5 < t < T("bahram1", 1) else 0.3
        elif S == "B":
            pos = B_JAF
            peek = win(t, T("shahrokh3") + 1.0, T("shahrokh3") + 2.0)
            st["crouch"] = 0.85 - 0.4 * win(t, T("jafar2") - 0.4, T("jafar2"))
            fac = face_to(pos, PIT)
            st["worry"] = 1.8
            st["look"] = (0, 8 * peek)
        else:
            pos = C_JAF
            fac = face_to(pos, C_BAH)
            if T("jafar3") - 0.2 < t < T("jafar3", 1):
                st["arms"] = "wave"
                st["worry"] = 1.6
            if T_THROWSACK0 - 0.6 < t < T_THROWSACK0 + 0.3:
                st["arm_r"] = (lerp(-30, 150, win(t, T_THROWSACK0 - 0.6, T_THROWSACK0 + 0.1)), 20)
            if t > T("shahrokh5") - 1.0:                    # walks to the spring to see
                pts = [(T("shahrokh5") - 1.0, C_JAF), (T("shahrokh5") + 2.0, (-1.5, 3.1))]
                pos = path(t, pts)
                st["walk"] = walking(t, pts)
                fac = face_to(pos, POOL)
                st["talking"] = max(st["talking"], 0.35 * (T("shahrokh5") < t < T("shahrokh5", 1)))
        jafar.animate(f, t, (pos[0], pos[1], 0), fac, z_extra=z_extra, **st)
        jafar.hide(f, False)
        # ---------------- Baba Sadegh
        tk = talk("sadegh", t)
        st = dict(talking=tk, arms="rest", lean=PP.LOOKS["sadegh"]["hunch"])
        z_extra = 0.0
        hidden = False
        if S == "A":
            pos = path(t, A_SAD)
            st["walk"] = walking(t, A_SAD) * 0.7
            st["phase"] = t * 2 * math.pi * 0.7
            seated = 1 - win(t, T("sadegh1") - 2.4, T("sadegh1") - 1.6)
            st["sit"] = seated
            z_extra = -0.02 * seated
            fac = face_to(pos, path(t, A_BAH)) if seated < 0.5 else 200
            if seated > 0.5:
                fac = 205
            st["worry"] = 0.9 if t > T("sadegh1") - 1 else 0.0
        elif S == "B":
            pos, fac, hidden = (30, 33), 0, True
        else:
            pos = C_SAD
            fac = face_to(pos, PIT)
            if t > T("shahrokh5") - 0.5:
                pts = [(T("shahrokh5") - 0.5, C_SAD), (T("shahrokh5") + 3.0, (1.55, 3.0))]
                pos = path(t, pts)
                st["walk"] = walking(t, pts) * 0.7
                st["phase"] = t * 2 * math.pi * 0.7
                fac = face_to(pos, POOL) if t < T("sadegh2") else face_to(pos, (0.15, 3.05))
        sadegh.animate(f, t, (pos[0], pos[1], 0), fac, z_extra=z_extra, **st)
        sadegh.hide(f, hidden)
    for ch in CHARS.values():
        ch.flush()


animate_all()


# ---------------- props timing (visibility by scale, constant keys)
def show(o, spans):
    pts = [(1, 0.0)]
    for a, b in spans:
        pts += [(max(1, int(a * FPS)), 1.0), (int(b * FPS), 0.0)]
    for i in range(3):
        C.write_fcurve(o, "scale", i, pts, constant=True)


show(jug, [(CUT_B, CUT_C)])
show(oilstream, [(OIL0, OIL1 - 0.6)])
sandstream.hide_render = False
# sack: hidden, then in Jafar's hand, flies, in Bahram's hands while pouring
sk = []
for f in range(int((CUT_C) * FPS), int((T_POUR1 + 0.3) * FPS)):
    t = (f - 1) / FPS
    if t < T_THROWSACK0:
        p = Vector((C_JAF[0] + 0.25, C_JAF[1] + 0.25, 0.25))
    elif t < T_THROWSACK1:
        u = (t - T_THROWSACK0) / (T_THROWSACK1 - T_THROWSACK0)
        a = Vector((C_JAF[0] + 0.3, C_JAF[1] + 0.3, 1.9))
        b = Vector((C_BAH[0] - 0.05, C_BAH[1] - 0.3, 1.25))
        p = a.lerp(b, u) + Vector((0, 0, 1.6 * u * (1 - u)))
    else:
        ang = 2 * math.pi * win(t, T_POUR0, T_POUR1)
        p = Vector((C_BAH[0] - 0.42 * math.sin(ang), C_BAH[1] - 0.42 * math.cos(ang), 1.2))
    sk.append((f, p))
for i in range(3):
    C.write_fcurve(sack, "location", i, [(f, p[i]) for f, p in sk])
show(sack, [(CUT_C, T_POUR1 + 0.3)])
for i in range(3):
    C.write_fcurve(sandstream, "location", i, [(f, p[i] + (0, 0, -0.2)[i]) for f, p in sk])
show(sandstream, [(T_POUR0, T_POUR1)])
# splash drops + ripple
import random  # noqa: E402
rnd = random.Random(4)
for o in splash:
    a = rnd.uniform(0, 2 * math.pi)
    v = rnd.uniform(1.2, 2.4)
    vz = rnd.uniform(2.5, 4.5)
    pts = {0: [], 1: [], 2: []}
    for f in range(int(T_SPLASH * FPS), int((T_SPLASH + 1.0) * FPS)):
        tt = (f - 1) / FPS - T_SPLASH
        p = (POOL_SIT[0] + math.cos(a) * v * tt, POOL_SIT[1] + math.sin(a) * v * tt,
             max(-0.3, 0.3 + vz * tt - 4.9 * tt * tt))
        for i in range(3):
            pts[i].append((f, p[i]))
    for i in range(3):
        C.write_fcurve(o, "location", i, pts[i])
    show(o, [(T_SPLASH, T_SPLASH + 1.0)])
rp = [(1, 0.001), (int(T_SPLASH * FPS), 0.001), (int(T_SPLASH * FPS) + 1, 1.0), (int((T_SPLASH + 1.6) * FPS), 4.6),
      (int((T_SPLASH + 1.7) * FPS), 0.001)]
for i in (0, 1):
    C.write_fcurve(ripple, "scale", i, rp)
C.write_fcurve(ripple, "scale", 2, [(1, 1.0)])

# ======================================================================= light: morning / night / match day
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
sun.data.angle = math.radians(6)
moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
sc.collection.objects.link(moon)
moon.rotation_euler = (math.radians(40), 0, math.radians(140))
moon.data.color = (0.55, 0.65, 1.0)
lamp = bpy.data.objects.new("Lamp", bpy.data.lights.new("Lamp", "POINT"))
sc.collection.objects.link(lamp)
lamp.location = (HAY[0] + 0.7, HAY[1] - 0.6, 0.5)
lamp.data.color = (1.0, 0.65, 0.3)
lamp.data.shadow_soft_size = 0.2
fill = bpy.data.objects.new("Fill", bpy.data.lights.new("Fill", "SUN"))
sc.collection.objects.link(fill)
fill.rotation_euler = (math.radians(60), 0, math.radians(160))
fill.data.color = (0.75, 0.85, 1.0)
w = bpy.data.worlds.new("Sky")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
cb, cc = int(CUT_B * FPS), int(CUT_C * FPS)


def kconst(owner, path_, idx, vals):
    C.write_fcurve(owner, path_, idx, [(1, vals[0]), (cb, vals[1]), (cc, vals[2])], constant=True)


kconst(sun.data, "energy", 0, (4.2, 0.0, 4.6))
kconst(moon.data, "energy", 0, (0.0, 2.2, 0.0))
kconst(lamp.data, "energy", 0, (0.0, 400.0, 0.0))
kconst(fill.data, "energy", 0, (1.0, 0.6, 1.1))
def fcurves_of(owner):
    ad = owner.animation_data
    if not ad or not ad.action:
        return []
    act_ = ad.action
    if hasattr(act_, "fcurves") and len(act_.fcurves):
        return list(act_.fcurves)
    out = []
    for layer in getattr(act_, "layers", []):
        for strip in layer.strips:
            for cbag in getattr(strip, "channelbags", []):
                out += list(cbag.fcurves)
    return out


for fr, col, stg in ((1, (0.58, 0.74, 0.98, 1), 1.0), (cb, (0.06, 0.09, 0.2, 1), 1.0), (cc, (0.62, 0.78, 1.0, 1), 1.0)):
    bg.inputs[0].default_value = col
    bg.inputs[1].default_value = stg
    bg.inputs[0].keyframe_insert("default_value", frame=fr)
    bg.inputs[1].keyframe_insert("default_value", frame=fr)
for fc in fcurves_of(w.node_tree):
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT"
# night: water and oil glint under the moon; the oil isn't there in the morning anyway

# ======================================================================= cameras (vertical)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.sensor_fit = "HORIZONTAL"
cam.data.sensor_width = 24


def hp(ch, pos, dz=0.0):
    return (pos[0], pos[1], head_h(ch) + dz)


def at(t, pts):
    return path(t, pts)


SHOTS = []   # (t0, t1, fn(t) -> (loc, target, lens))


def shot(t0, t1, loc0, loc1, tgt0, tgt1, lens):
    SHOTS.append((t0, t1, lambda t, a=loc0, b=loc1, c=tgt0, d=tgt1, l=lens, s=t0, e=t1:
                  (vlerp(a, b, win(t, s, e)), vlerp(c, d, win(t, s, e)), l)))


B_SHA = (0.0, 0.0)
# A
shot(0, 4.6, (1.5, -15, 7.5), (0.8, -10.5, 4.2), (0, 4, 1.0), (-1.6, 4.5, 1.4), 26)
shot(4.6, T("jafar1") - 0.3, (-1.7, 3.0, 1.6), (-1.9, 3.3, 1.65), (-3.15, 4.95, 1.75), (-3.15, 4.95, 1.75), 32)
shot(T("jafar1") - 0.3, T("bahram1") - 0.4, (-2.4, 4.3, 1.75), (-2.2, 4.2, 1.75), (1.2, 2.8, 1.75), (0.6, 2.9, 1.8), 40)
shot(T("bahram1") - 0.4, T("shahrokh2") - 0.2, (-2.5, 5.7, 1.8), (-2.6, 5.6, 1.8), (0.2, 3.4, 1.4), (-1.55, 4.0, 1.9), 28)
shot(T("shahrokh2") - 0.2, T("bahram2") - 0.3, (-1.95, 3.05, 1.9), (-2.05, 3.25, 1.9), (-3.15, 4.95, 1.75), (-3.15, 4.95, 1.75), 34)
shot(T("bahram2") - 0.3, T("sadegh1") - 1.8, (-2.75, 4.8, 0.9), (-2.85, 4.9, 0.85), (-1.55, 4.0, 1.9), (-1.55, 4.0, 2.0), 22)
shot(T("sadegh1") - 1.8, CUT_B, (-0.4, 0.4, 1.5), (-0.7, 0.8, 1.45), (0.6, 4.0, 1.2), (-0.9, 3.6, 1.4), 28)
# B night
shot(CUT_B, T("jafar2") - 0.6, (0.5, -4.6, 2.5), (0.3, -3.7, 2.0), (0, 0.2, 0.8), (0, 0.3, 0.9), 28)
shot(T("jafar2") - 0.6, CUT_C, (-2.5, -0.6, 1.25), (-2.7, -0.7, 1.2),
     (B_JAF[0], B_JAF[1], 1.1), (B_JAF[0], B_JAF[1], 1.25), 34)
# C match day
shot(CUT_C, CUT_C + 1.9, (0.3, -7.4, 2.8), (0.2, -6.6, 2.4), (0, 0.2, 0.9), (-0.2, 0.2, 1.0), 28)
shot(CUT_C + 1.9, T("shahrokh4") - 0.4, (-0.2, -3.3, 1.4), (-0.3, -3.0, 1.3), (-0.85, 0.0, 1.2), (-0.85, 0.0, 1.0), 28)
shot(T("shahrokh4") - 0.4, T("jafar3") - 0.3, (-0.7, -0.5, 1.7), (-0.6, -0.4, 1.7), (0.9, 0.2, 1.75), (0.9, 0.2, 1.75), 34)
shot(T("jafar3") - 0.3, T("bahram4") - 0.6, (-1.5, -0.6, 1.7), (-1.6, -0.7, 1.7), (-2.95, -1.35, 1.95), (-2.95, -1.35, 1.95), 32)
shot(T("bahram4") - 0.6, T("jafar4") - 0.3, (0.6, -0.7, 1.9), (0.5, -0.6, 1.9), (-0.85, 0.0, 1.95), (-0.85, 0.0, 1.95), 30)
shot(T("jafar4") - 0.3, SAND0, (0.4, -6.6, 2.4), (0.2, -6.2, 2.3), (-1.6, -0.6, 1.2), (-1.0, -0.2, 1.2), 26)
shot(SAND0, T_THROW - 0.2, (1.6, -4.8, 1.3), (1.4, -4.4, 1.5), (-0.4, 0.1, 1.0), (0.0, 0.1, 2.0), 24)
shot(T_THROW - 0.2, T("shahrokh5") - 0.2, (7.0, 1.4, 2.4), (6.8, 1.8, 2.5), (0.0, 2.6, 1.6), (0.0, 4.2, 0.9), 26)
shot(T("shahrokh5") - 0.2, T("sadegh2") - 0.3, (0.0, 2.3, 1.05), (0.0, 2.6, 1.0), (0, 5.0, 0.75), (0, 5.0, 0.75), 36)
shot(T("sadegh2") - 0.3, T("bahram5") - 0.5, (0.5, 1.7, 1.45), (0.6, 1.8, 1.45), (1.55, 3.0, 1.45), (1.55, 3.0, 1.45), 34)
shot(T("bahram5") - 0.5, T("bahram5", 1) + 0.4, (2.5, 5.9, 1.7), (2.3, 5.8, 1.7), (0.1, 3.7, 1.3), (0.1, 3.7, 1.4), 28)
shot(T("bahram5", 1) + 0.4, END + 0.1, (0.0, -3.5, 2.2), (0.0, -8.0, 6.0), (0.0, 3.6, 1.0), (0.0, 3.6, 1.0), 26)

cl, cr, cf = {0: [], 1: [], 2: []}, {0: [], 1: [], 2: [], 3: []}, []
prevq = None
for f in range(1, N + 1):
    t = (f - 1) / FPS
    for t0, t1, fn in SHOTS:
        if t0 <= t < t1:
            loc, tgt, lens = fn(t)
            break
    loc, tgt = Vector(loc), Vector(tgt)
    q = (tgt - loc).to_track_quat("-Z", "Y")
    if prevq is not None and prevq.dot(q) < 0:
        q.negate()
    prevq = q
    for i in range(3):
        cl[i].append((f, loc[i]))
    for i in range(4):
        cr[i].append((f, q[i]))
    cf.append((f, lens))
cam.rotation_mode = "QUATERNION"
for i in range(3):
    C.write_fcurve(cam, "location", i, cl[i])
for i in range(4):
    C.write_fcurve(cam, "rotation_quaternion", i, cr[i])
C.write_fcurve(cam.data, "lens", 0, cf)

# ======================================================================= render settings + soft 3D look
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 32
try:
    sc.eevee.use_shadows = True
    sc.eevee.use_raytracing = True
except Exception:
    pass
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Punchy"
sc.view_settings.exposure = -0.3
for mt in bpy.data.materials:
    b = mt.node_tree.nodes.get("Principled BSDF") if mt.use_nodes else None
    if not b:
        continue
    n = mt.name.lower()
    if any(k in n for k in ("skin",)):
        b.inputs["Subsurface Weight"].default_value = 0.25
        b.inputs["Subsurface Radius"].default_value = (0.9, 0.4, 0.25)
        b.inputs["Subsurface Scale"].default_value = 0.03
    if "trim" in n:
        b.inputs["Metallic"].default_value = 0.6
        b.inputs["Roughness"].default_value = 0.35
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
sc.render.image_settings.file_format = "PNG"

if "--save" in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "scene.blend"))
if "--stills" in sys.argv:
    fr = [int(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
    os.makedirs(os.path.join(HERE, "test"), exist_ok=True)
    sc.render.resolution_percentage = int(os.environ.get("PCT", "50"))
    for f in fr:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(HERE, "test", f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
print("SCENE_OK", N)
