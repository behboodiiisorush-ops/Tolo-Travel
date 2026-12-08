"""Camera patch for «پرواز بی‌بازگشت» (the user, 2026-12-06: «میخوام تصویر یک دفعه ای زوم بشه این ور و اون ورش رو
نگاه کنه، وقتی مخصوصا فرود میاد لرزش خاصی داشته باشه»), applied on the built sf.blend (no rebuild):
  * snap zooms: every zoom-in onto a sound source now happens in 3 frames with a small overshoot (crash zoom);
  * quick glances: Arian's head snaps left / right to the panicking cabin in the gaps between lines, then back;
  * the descent: a heavy, growing shake (low rumble + random jolts that drop the head) up to the impact.
Idempotent: the camera's original keys are kept in a custom property and every run starts from them.
    ../../cast/bpy.sh patch_cam_f.py           (opens sf.blend, patches the camera, saves)
    ../../cast/bpy.sh patch_cam_f.py --dry     (prints the glances only)"""
import math, os, random, sys
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import beats as B  # noqa: E402
from lines_f import END, FPS, LINES  # noqa: E402

N = int(END * FPS) - 0
BLEND = os.path.join(HERE, "sf.blend")

# (start, yaw deg [+ = left, toward Daniel/Sara and the window], pitch deg, hold s)
GLANCES = [
    (B.T_GRAB + 1.5, -55, -4, 0.5),     # the scream: the passengers across the aisle
    (75.35, -60, -6, 0.45),             # after «...به سمت نیویورک»: the cabin, frozen
    (B.T_PUNCH + 0.9, 45, -3, 0.25),    # the fight: Daniel and Sara pressed to the window
    (128.75, -60, -5, 0.45),            # after the tackle: everyone is standing
    (129.75, 50, -3, 0.35),
    (B.T_FLICK - 0.15, -50, 2, 0.35),   # the lights flicker
    (139.7, 55, -2, 0.45),              # the engine: out of the window
    (140.45, 25, 32, 0.9),              # the oxygen masks fall from the ceiling
    (146.0, -65, -6, 0.45),             # falling: the cabin
    (147.6, 40, -10, 0.4),
    (148.7, -35, 4, 0.3),
    (158.25, -60, -4, 0.35),            # before «حالت اضطراری»
    (163.55, -50, -2, 0.22),            # brace: left, right, left
    (164.15, 42, -6, 0.22),
    (164.75, -30, -4, 0.2),
]
SNAP_IN, SNAP_OUT = 0.12, 0.2


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def glance(t):
    """yaw, pitch (radians) of the extra head turn at time t: a fast snap with a little overshoot, hold, back."""
    yaw = pitch = 0.0
    for t0, y, p, hold in GLANCES:
        u = t - t0
        if u < 0 or u > SNAP_IN + hold + SNAP_OUT + 0.3:
            continue
        if u < SNAP_IN:
            k = ease(u / SNAP_IN) * 1.08
        elif u < SNAP_IN + 0.1:
            k = 1.08 - 0.08 * ease((u - SNAP_IN) / 0.1)
        elif u < SNAP_IN + hold:
            k = 1.0
        else:
            k = 1.0 - ease((u - SNAP_IN - hold) / SNAP_OUT)
        yaw += math.radians(y) * k
        pitch += math.radians(p) * k
    return yaw, pitch


RND = random.Random(11)
JOLTS = []
_t = B.T_DESCENT + 0.6
while _t < B.T_IMPACT - 0.3:
    g = (_t - B.T_DESCENT) / (B.T_IMPACT - B.T_DESCENT)
    JOLTS.append((_t, (0.25 + 0.75 * g) * RND.uniform(0.7, 1.2), RND.uniform(-1, 1)))
    _t += RND.uniform(0.9, 2.3) * (1.0 - 0.55 * g)


def descent(t):
    """extra (pitch, yaw, roll) radians and head drop (m) while the plane falls: grows to the impact."""
    if t < B.T_DESCENT or t > B.T_IMPACT + 1.5:
        return 0.0, 0.0, 0.0, 0.0
    g = min(1.0, (t - B.T_DESCENT) / (B.T_IMPACT - B.T_DESCENT))
    a = 0.004 + 0.016 * g ** 1.4
    p = a * (math.sin(13.1 * t) + 0.5 * math.sin(29.3 * t + 0.7) + 0.35 * math.sin(4.1 * t + 2.0))
    y = a * 0.8 * (math.sin(11.7 * t + 1.9) + 0.45 * math.sin(23.9 * t))
    r = a * 0.9 * math.sin(2.3 * t + 0.3) + a * 0.3 * math.sin(17.0 * t)
    z = 0.0
    for t0, s, side in JOLTS:
        u = t - t0
        if 0 <= u <= 1.2:
            e = math.exp(-u / 0.22)
            osc = math.sin(2 * math.pi * 7.5 * u)
            p += 0.045 * s * e * osc
            r += 0.03 * s * side * e * math.sin(2 * math.pi * 5.0 * u + 0.5)
            z -= 0.05 * s * e * (1 - math.cos(min(math.pi, u * 14)))
    u = t - B.T_IMPACT
    if 0 <= u <= 1.5:                                   # the impact itself
        e = math.exp(-u / 0.18)
        p += 0.14 * e * math.sin(2 * math.pi * 9 * u)
        r += 0.09 * e * math.sin(2 * math.pi * 6 * u + 1.0)
        z -= 0.12 * e
    return p, y, r, z


def snap_lens(L):
    """Zoom-ins become crash zooms: hold, then 3 frames to the new lens with ~7 % overshoot, settle in 6 frames.
    Zoom-outs get quicker (4 frames). L: list of lens per frame (index 0 = frame 1)."""
    out = list(L)
    n = len(L)
    i = 1
    while i < n:
        d = L[i] - L[i - 1]
        if abs(d) < 1e-4:
            i += 1
            continue
        a = i - 1
        sgn = 1 if d > 0 else -1
        while i < n and (L[i] - L[i - 1]) * sgn > 1e-4:
            i += 1
        b = i - 1
        la, lb = L[a], L[b]
        if sgn > 0 and lb - la > 3:
            m = a + max(0, (b - a) // 2 - 1)
            for j in range(a, b + 1):
                k = j - m
                if k <= 0:
                    out[j] = la
                elif k <= 3:
                    out[j] = la + (lb * 1.07 - la) * ease(k / 3)
                else:
                    out[j] = lb * 1.07 - lb * 0.07 * ease((k - 3) / 6)
            for j in range(b + 1, min(n, b + 7)):         # finish the settle after the ramp
                k = j - m
                if k <= 9 and abs(L[j] - lb) < 1e-3:
                    out[j] = lb * 1.07 - lb * 0.07 * ease((k - 3) / 6)
        else:
            m = a + max(0, (b - a) // 2 - 2)
            for j in range(a, b + 1):
                out[j] = la + (lb - la) * ease((j - m) / 4)
    return out


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def yaw_pitch(q):
    f = q @ Vector((0, 0, -1))
    return math.degrees(math.atan2(-f.x, f.y)), math.degrees(math.asin(max(-1.0, min(1.0, f.z))))


def aim(d):
    return d.normalized().to_track_quat("-Z", "Y")


RAISE = Vector((0, 0, 0.32))
CAPTAIN_WIN = []
ZPA = 62.0                                         # the lens on the speaker while the captain talks


def fix_views(sc, loc, rot, n):
    """Big cartoon heads: (1) the seatbelt sign / PA speaker Arian looks up at sit right above and behind his head, so
    those looks flipped backward into the seat: look at the sign one row ahead and move the speaker forward;
    (2) Daniel's head is right beside him, so every left look (Sara, Daniel, the window) went through it: lean forward
    and aim at the faces. Returns new (loc, rot)."""
    loc = [l + RAISE for l in loc]                     # see over the seat backs in front (headrests end at 1.29 m)
    spk = [o for o in sc.objects if o.name.startswith(("PA speaker", "PA grille"))]
    for o in spk:
        if "y0" not in o:
            o["y0"] = o.location.y
        o.location.y = o["y0"] + 1.5
        o.location.x = 0.25                            # toward the middle of the ceiling: no panel in front of it
    bpy.context.view_layer.update()

    def centre(o):                                     # the boxes have their transforms applied: use the geometry
        return o.matrix_world @ (sum((Vector(v) for v in o.bound_box), Vector()) / 8)
    pa = centre(bpy.data.objects["PA speaker"])
    sign = centre(bpy.data.objects["Seatbelt sign 4-1"])
    t10 = [a for a, b, who, text, fn in LINES if fn.startswith("10_")][0]
    # faces of the two neighbours, sampled every 4 frames
    lean_back(bpy.data.objects["Daniel_rig"], [0.0] * n, n)   # sample the original poses (the patch is re-run)
    eyes, heads = {}, {}
    for nm in ("Daniel", "Sara"):
        eyes[nm], heads[nm] = [], []
    for f in range(1, n + 1, 4):
        sc.frame_set(f)
        for nm in eyes:
            rg = bpy.data.objects[f"{nm}_rig"]
            heads[nm].append((rg.matrix_world @ rg.pose.bones["head"].matrix).translation + Vector((0, 0, 0.1)))
            ps = []
            for side in ("l", "r"):
                o = bpy.data.objects[f"{nm} eye {side}"]
                c = sum((Vector(v) for v in o.bound_box), Vector()) / 8
                ps.append(o.matrix_world @ c)
            eyes[nm].append((ps[0] + ps[1]) / 2)

    def face(nm, k, tab=None):
        L = (tab or eyes)[nm]
        i = k / 4
        a = min(len(L) - 1, int(i))
        b = min(len(L) - 1, a + 1)
        return L[a].lerp(L[b], i - int(i)) + Vector((0, 0.04, -0.02))

    def lean_of(q):
        y, _ = yaw_pitch(q)
        return smooth((y - 35) / 30) * (1 - smooth((y - 140) / 20)) if y > 0 else 0.0
    LEAN = Vector((0, 0.16, 0.06))                     # a small lean: never into the seat in front
    CRANE = Vector((-0.15, 0.2, 0.15))                 # half standing up: over Daniel's and Sara's heads
    WIN = Vector((-1.83, 3.02, 1.15))                  # Sara's window
    newl, newq = list(loc), list(rot)
    # (2) left looks: per frame clearly held on Daniel, on Sara or outside -> a correction rotation, an eye offset and
    # how far Daniel leans back (so Sara is seen past him); everything in between is interpolated
    D, L, W = [None] * n, [None] * n, [None] * n
    for k in range(n):
        q = rot[k]
        y, _ = yaw_pitch(q)
        if y < 40 or y > 135:
            D[k], L[k], W[k] = Quaternion(), Vector(), 0.0
            continue
        e0 = loc[k]
        d0 = (q @ Vector((0, 0, -1))).normalized()
        best = None
        for nm in eyes:                                # the scene aimed at head bone + 10 cm: classify by that
            h = face(nm, k, heads) - Vector((0, 0.04, -0.02))
            ang = math.degrees(d0.angle(h - e0))
            if best is None or ang < best[0]:
                best = (ang, nm, face(nm, k))
        if best[0] < 3 and best[1] == "Daniel":
            L[k], W[k], tgt = LEAN.copy(), 0.0, best[2]
        elif best[0] < 3:                              # Sara: Daniel leans back, I lean a little
            L[k], W[k] = LEAN * 0.6, 1.0
            tgt = best[2] + Vector((0, 0.05, -0.05))
        elif best[0] > 12:                             # out of the window, over both heads
            L[k], W[k] = CRANE.copy(), 0.0
            tgt = WIN + Vector((0, 0, max(-0.15, min(0.1, d0.z * 0.3))))
        else:
            continue
        D[k] = d0.rotation_difference((tgt - (e0 + L[k])).normalized())
    known = [k for k in range(n) if D[k] is not None]
    j = 0
    for k in range(n):
        if D[k] is None:
            while j + 1 < len(known) and known[j + 1] < k:
                j += 1
            a_, b_ = known[j], known[min(j + 1, len(known) - 1)]
            u = smooth(0.0 if b_ == a_ else (k - a_) / (b_ - a_))
            D[k], L[k], W[k] = D[a_].slerp(D[b_], u), L[a_].lerp(L[b_], u), W[a_] + (W[b_] - W[a_]) * u
        newq[k] = D[k] @ rot[k]
        newl[k] = loc[k] + L[k]
    lean_back(bpy.data.objects["Daniel_rig"], W, n)
    # (1) the overhead looks: runs where the original view swung backward
    k = 0
    while k < n:
        y, _ = yaw_pitch(rot[k])
        if abs(y) <= 120:
            k += 1
            continue
        a = k
        while k < n and abs(yaw_pitch(rot[k])[0]) > 120:
            k += 1
        b = k - 1
        if sum(yaw_pitch(rot[i])[1] for i in range(a, b + 1)) / (b - a + 1) < -30:
            continue                                   # a look down at the floor / the fight: keep it
        t = a / FPS
        tgt = sign if t10 - 3.2 < t < t10 - 0.5 else pa
        qt = aim(tgt - loc[(a + b) // 2])
        a0, b0 = max(0, a - 10), min(n - 1, b + 10)
        qa, qb = newq[a0], newq[b0]
        for i in range(a0, b0 + 1):
            if i < a + 4:
                newq[i] = qa.slerp(qt, smooth((i - a0) / max(1, a + 4 - a0)))
            elif i > b - 4:
                newq[i] = qt.slerp(qb, smooth((i - (b - 4)) / max(1, b0 - (b - 4))))
            else:
                newq[i] = qt
        print("overhead look", a, b, "->", "sign" if tgt is sign else "speaker", tuple(round(v, 2) for v in tgt),
              tuple(round(v, 2) for v in loc[(a + b) // 2]), tuple(round(v, 2) for v in qt @ Vector((0, 0, -1))))
    # (3) the user (2026-12-06): while the captain's voice comes out of the speaker, Arian stares at it, the whole line
    CAPTAIN_WIN.clear()
    for a_t, b_t, who, text, fn in LINES:
        if who != "captain":
            continue
        i0, i1 = max(0, int((a_t - 0.45) * FPS)), int((a_t - 0.05) * FPS)
        j0, j1 = int((b_t + 0.15) * FPS), min(n - 1, int((b_t + 0.6) * FPS))
        CAPTAIN_WIN.append((i0, i1, j0, j1))
        qa, qb = newq[i0], newq[j1]
        for i in range(i0, j1 + 1):                    # sit back down (no lean) while staring up at the speaker
            w = smooth((i - i0) / max(1, i1 - i0)) if i < i1 else (1 - smooth((i - j0) / max(1, j1 - j0)) if i > j0 else 1.0)
            newl[i] = newl[i].lerp(loc[i], w)
        for i in range(i0, j1 + 1):
            qt = aim(pa - newl[i])
            if i < i1:
                newq[i] = qa.slerp(qt, smooth((i - i0) / max(1, i1 - i0)))
            elif i > j0:
                newq[i] = qt.slerp(qb, smooth((i - j0) / max(1, j1 - j0)))
            else:
                newq[i] = qt
        print("captain stare", fn, i0 + 1, j1 + 1)
    return newl, newq, lean_of, LEAN


def lean_back(rig, W, n, deg=16.0):
    """Daniel leans back in his seat (rotation about his hips) by deg * W[k]; idempotent (original keys stored)."""
    def curves(action):
        try:
            return list(action.fcurves)
        except AttributeError:
            return [fc for l in action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    def table():
        return {(fc.data_path, fc.array_index): fc for fc in curves(rig.animation_data.action)
                if fc.data_path in ("location", "rotation_euler")}
    fl = table()
    for path in ("location", "rotation_euler"):          # make sure all six channels are keyed
        for i in range(3):
            if (path, i) not in fl:
                rig.keyframe_insert(path, index=i, frame=1)
    fl = table()
    if "orig_tr" not in rig:
        rows = []
        for f in range(1, n + 1):
            rows += [fl[("location", i)].evaluate(f) for i in range(3)] + [fl[("rotation_euler", i)].evaluate(f) for i in range(3)]
        rig["orig_tr"] = rows
    O = list(rig["orig_tr"])
    vals = []
    for k in range(n):
        lo, ro = Vector(O[k * 6:k * 6 + 3]), Euler(O[k * 6 + 3:k * 6 + 6], "XYZ")
        M = Matrix.Translation(lo) @ ro.to_matrix().to_4x4()
        piv = Vector((lo.x, lo.y + 0.1, 0.45))
        R = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(deg) * W[k], 4, "X") @ Matrix.Translation(-piv)
        M2 = R @ M
        e = M2.to_euler("XYZ", ro)
        vals.append((M2.translation, e))
    for (path, i), fc in fl.items():
        fc.keyframe_points.clear()
        fc.keyframe_points.add(n)
        for k in range(n):
            v = vals[k][0][i] if path == "location" else vals[k][1][i]
            fc.keyframe_points[k].co = (k + 1, v)
            fc.keyframe_points[k].interpolation = "LINEAR"
        fc.update()
    print("Daniel leans back on", sum(1 for w in W if w > 0.5), "frames")


def main():
    if "--dry" in sys.argv:
        for g in GLANCES:
            print(g)
        return
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    cam = bpy.data.objects["Cam POV"]
    act, dact = cam.animation_data.action, cam.data.animation_data.action

    def curves(action):
        try:
            return list(action.fcurves)
        except AttributeError:
            return [fc for l in action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    fl = {(fc.data_path, fc.array_index): fc for fc in curves(act)}
    flens = [fc for fc in curves(dact) if fc.data_path == "lens"][0]
    n = int(max(kp.co[0] for kp in flens.keyframe_points))
    if "orig" not in cam:
        rows = []
        for f in range(1, n + 1):
            rows += [fl[("location", i)].evaluate(f) for i in range(3)]
            rows += [fl[("rotation_quaternion", i)].evaluate(f) for i in range(4)]
            rows.append(flens.evaluate(f))
        cam["orig"] = rows
    O = list(cam["orig"])
    loc = [Vector(O[k * 8:k * 8 + 3]) for k in range(n)]
    rot = [Quaternion(O[k * 8 + 3:k * 8 + 7]) for k in range(n)]
    lens = snap_lens([O[k * 8 + 7] for k in range(n)])
    loc, rot, lean_of, LEAN = fix_views(bpy.context.scene, loc, rot, n)
    for k in range(n):                                 # overhead looks: keep the cabin around the panel in view
        if yaw_pitch(rot[k])[1] > 30:
            lens[k] = min(lens[k], 30.0 + (lens[k] - 30.0) * 0.2) if lens[k] > 30 else lens[k]
    for i0, i1, j0, j1 in CAPTAIN_WIN:                 # a snap zoom onto the speaker, held for the whole line
        base_in, base_out = lens[i0], lens[j1]
        for i in range(i0, j1 + 1):
            if i < i1:
                lens[i] = base_in
            elif i < i1 + 3:
                lens[i] = base_in + (ZPA * 1.07 - base_in) * smooth((i - i1 + 1) / 3)
            elif i < i1 + 9:
                lens[i] = ZPA * 1.07 - ZPA * 0.07 * smooth((i - i1 - 2) / 6)
            elif i <= j0:
                lens[i] = ZPA
            else:
                lens[i] = ZPA + (base_out - ZPA) * smooth((i - j0) / max(1, j1 - j0))
    newl, newq = [], []
    for k in range(n):
        t = k / FPS
        q = rot[k].copy()
        yaw, pitch = glance(t)
        dp, dy, dr, dz = descent(t)
        q = Quaternion((0, 0, 1), yaw + dy) @ q               # turn the head (world up)
        q = q @ Quaternion((1, 0, 0), pitch + dp)              # nod (camera x)
        q = q @ Quaternion((0, 0, 1), dr)                      # roll around the view
        newq.append(q)
        newl.append(loc[k] + LEAN * max(0.0, lean_of(q) - lean_of(rot[k])) + Vector((0, 0, dz)))
    for (path, i), fc in fl.items():
        if path not in ("location", "rotation_quaternion"):
            continue
        vals = newl if path == "location" else newq
        fc.keyframe_points.clear()
        fc.keyframe_points.add(n)
        for k in range(n):
            fc.keyframe_points[k].co = (k + 1, vals[k][i])
            fc.keyframe_points[k].interpolation = "LINEAR"
    flens.keyframe_points.clear()
    flens.keyframe_points.add(n)
    for k in range(n):
        flens.keyframe_points[k].co = (k + 1, lens[k])
        flens.keyframe_points[k].interpolation = "LINEAR"
    for fc in list(fl.values()) + [flens]:
        fc.update()
    bpy.ops.wm.save_mainfile(filepath=BLEND)
    print("CAM_PATCHED", n, "frames;", len(GLANCES), "glances;", len(JOLTS), "jolts")


main()
