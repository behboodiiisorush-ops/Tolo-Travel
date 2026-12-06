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
from mathutils import Matrix, Quaternion, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import beats as B  # noqa: E402
from lines_f import END, FPS  # noqa: E402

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
        newl.append(loc[k] + Vector((0, 0, dz)))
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
