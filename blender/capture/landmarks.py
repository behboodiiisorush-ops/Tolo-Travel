"""Turn MediaPipe world landmarks (track.py JSON) into a Mixamo-named source armature that blender/cast/mocap.py
can retarget onto any cast character (mocap.apply).

    import landmarks
    clip = landmarks.load("raw/pose.json", t0=8.93, t1=10.93, loop=True)   # -> mocap.Clip
    mocap.apply(ch, clip, start=1, length=240, loop=True, in_place=True, ...)

MediaPipe world landmarks: metres, origin between the hips, x = image right, y = down, z = away from camera.
Blender (character faces -Y like the Mixamo import): X = x, Y = z, Z = -y.
Smoothing: a Gaussian over time per landmark. loop=True cross-fades the clip's end into its start over one
gait cycle detected from the ankle distance, so a walk loops without a hitch.
"""
import json, math
import bpy
import numpy as np
from mathutils import Vector, Matrix
import mocap

# MediaPipe indices
NOSE, LSH, RSH, LEL, REL, LWR, RWR, LHI, RHI, LKN, RKN, LAN, RAN, LHE, RHE, LFI, RFI = \
    0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32
LEAR, REAR, LIDX, RIDX, LPIN, RPIN = 7, 8, 19, 20, 17, 18


def _gauss(a, sigma):
    if sigma <= 0:
        return a
    r = int(3 * sigma) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    pad = np.pad(a, ((r, r), (0, 0), (0, 0)), mode="edge")
    out = np.zeros_like(a)
    for i in range(len(k)):
        out += k[i] * pad[i:i + len(a)]
    return out


def read(path, t0, t1, sigma=1.6, legs_from_image=True, upright=True):
    d = json.load(open(path))
    fps = d["fps"]
    W, H = d["w"], d["h"]
    fr = [f for f in d["frames"] if t0 * fps <= f["i"] <= t1 * fps and "world" in f]
    P = np.array([f["world"] for f in fr], dtype=float)          # (n, 33, 3)
    B = np.stack([P[..., 0], P[..., 2], -P[..., 1]], axis=-1)   # to Blender axes
    if legs_from_image:
        I = np.array([[[p[0] * W, p[1] * H] for p in f["img"]] for f in fr], dtype=float)
        I = _gauss(I, sigma)
        B = _legs_from_image(_gauss(B, sigma), I)
    B = _gauss(B, sigma)
    if upright:
        B = _upright(B)
    return B, fps


def _legs_from_image(B, I):
    """A camera in front of the walker can't see how far the legs swing towards/away from it, and MediaPipe's
    depth guess there is weak. Rebuild hip->knee->ankle->toe from the image: the on-screen length of each segment
    against its real length gives how much it points towards the camera; the leg whose knee/ankle is lower on
    screen (closer to a camera held above them) is the one in front."""
    n = len(B)
    out = B.copy()
    L = lambda a, b: float(np.median(np.linalg.norm(B[:, a] - B[:, b], axis=1)))
    real = {(LHI, LKN): L(LHI, LKN), (LKN, LAN): L(LKN, LAN), (RHI, RKN): L(RHI, RKN), (RKN, RAN): L(RKN, RAN),
            (LAN, LFI): L(LAN, LFI), (RAN, RFI): L(RAN, RFI)}
    torso_real = float(np.median(np.linalg.norm((B[:, LSH] + B[:, RSH]) / 2 - (B[:, LHI] + B[:, RHI]) / 2, axis=1)))
    for i in range(n):
        im = I[i]
        torso_px = np.linalg.norm((im[LSH] + im[RSH]) / 2 - (im[LHI] + im[RHI]) / 2)
        s = torso_real / max(1e-6, torso_px)                     # metres per pixel at the walker
        front_knee = LKN if im[LKN][1] > im[RKN][1] else RKN
        front_ankle = LAN if im[LAN][1] > im[RAN][1] else RAN
        for hip, kn, an, fi in ((LHI, LKN, LAN, LFI), (RHI, RKN, RAN, RFI)):
            for a, b, sign in ((hip, kn, -1 if kn == front_knee else 1),
                               (kn, an, -1 if an == front_ankle else 1),
                               (an, fi, -1)):
                dx = (im[b][0] - im[a][0]) * s
                dz = -(im[b][1] - im[a][1]) * s
                l2 = math.hypot(dx, dz)
                Lr = real[(a, b)]
                if l2 > Lr:                                      # never longer than the real segment
                    dx, dz, l2 = dx * Lr / l2, dz * Lr / l2, Lr
                dy = sign * math.sqrt(max(0.0, Lr * Lr - l2 * l2))
                out[i, b] = out[i, a] + np.array([dx, dy, dz])
            out[i, hip + 6] = out[i, an] if False else out[i, hip + 6]   # (heels untouched)
    return out


def _upright(B):
    """Undo the phone's tilt: turn the clip so the average hips->shoulders line is vertical (a walker leans
    forward only ~3 degrees) and the average hip line lies along X."""
    up = ((B[:, LSH] + B[:, RSH]) / 2 - (B[:, LHI] + B[:, RHI]) / 2).mean(axis=0)
    up = Vector(up).normalized()
    q = up.rotation_difference(Vector((0, -math.sin(math.radians(3)), math.cos(math.radians(3)))))
    R = np.array(q.to_matrix())
    B = B @ R.T
    side = (B[:, LHI] - B[:, RHI]).mean(axis=0)
    ang = math.atan2(side[1], side[0])
    Rz = np.array(Matrix.Rotation(-ang, 3, "Z"))
    return B @ Rz.T


def make_loop(B, fps):
    """Find the gait period (two steps) from the ankle distance and cross-fade the last period into the first."""
    dist = np.linalg.norm(B[:, LAN] - B[:, RAN], axis=1)
    x = dist - dist.mean()
    best, per = -1, None
    for p in range(int(0.7 * fps), min(len(x) - 2, int(1.6 * fps))):
        c = np.dot(x[:-p], x[p:]) / (len(x) - p)
        if c > best:
            best, per = c, p
    # ankle distance repeats every step; a full cycle (left+right) is two of them when possible
    if 2 * per < len(B) - 2:
        per *= 2
    n = per
    out = B[:n].copy()
    tail = B[n:2 * n] if len(B) >= 2 * n else B[len(B) - n:]
    m = min(len(tail), n)
    w = np.linspace(0, 1, m)[:, None, None]
    # blend: the start of the loop gradually becomes the frames one period later, so frame n-1 -> frame 0 is smooth
    out[:m] = out[:m] * w + tail[:m] * (1 - w) if m == n else out[:m]
    return out, n / fps


SKEL = [  # bone, head landmark(s), tail landmark(s), parent
    ("Hips", "hipc", "spine_mid", None),
    ("Spine", "spine_mid", "chest", "Hips"),
    ("Spine1", "chest", "chest_hi", "Spine"),
    ("Spine2", "chest_hi", "neck", "Spine1"),
    ("Neck", "neck", "head", "Spine2"),
    ("Head", "head", "head_top", "Neck"),
    ("LeftArm", LSH, LEL, "Spine2"), ("LeftForeArm", LEL, LWR, "LeftArm"), ("LeftHand", LWR, "lhand", "LeftForeArm"),
    ("RightArm", RSH, REL, "Spine2"), ("RightForeArm", REL, RWR, "RightArm"), ("RightHand", RWR, "rhand", "RightForeArm"),
    ("LeftUpLeg", LHI, LKN, "Hips"), ("LeftLeg", LKN, LAN, "LeftUpLeg"), ("LeftFoot", LAN, "lball", "LeftLeg"),
    ("LeftToeBase", "lball", LFI, "LeftFoot"),
    ("RightUpLeg", RHI, RKN, "Hips"), ("RightLeg", RKN, RAN, "RightUpLeg"), ("RightFoot", RAN, "rball", "RightLeg"),
    ("RightToeBase", "rball", RFI, "RightFoot"),
]


def points(f):
    """Named joint positions for one frame (array 33x3)."""
    v = lambda i: Vector(f[i])
    p = {i: v(i) for i in range(33)}
    hipc = (v(LHI) + v(RHI)) / 2
    shc = (v(LSH) + v(RSH)) / 2
    ear = (v(LEAR) + v(REAR)) / 2
    p["hipc"] = hipc
    p["spine_mid"] = hipc.lerp(shc, 0.33)
    p["chest"] = hipc.lerp(shc, 0.62)
    p["chest_hi"] = hipc.lerp(shc, 0.86)
    p["neck"] = shc
    p["head"] = shc.lerp(ear, 0.75)
    up = (ear - shc).normalized()
    p["head_top"] = ear + up * 0.12
    p["lhand"] = (v(LIDX) + v(LPIN)) / 2
    p["rhand"] = (v(RIDX) + v(RPIN)) / 2
    p["lball"] = v(LAN).lerp(v(LFI), 0.7)
    p["rball"] = v(RAN).lerp(v(RFI), 0.7)
    return p


def _rest_points():
    """A T-pose facing -Y with roughly human proportions (only directions matter for the retarget)."""
    P = {}
    P["hipc"] = Vector((0, 0, 1.0))
    P["spine_mid"] = Vector((0, 0, 1.15)); P["chest"] = Vector((0, 0, 1.3)); P["chest_hi"] = Vector((0, 0, 1.42))
    P["neck"] = Vector((0, 0, 1.5)); P["head"] = Vector((0, 0, 1.6)); P["head_top"] = Vector((0, 0, 1.8))
    for s, X in (("l", 1), ("r", -1)):
        sh, el, wr = (LSH, LEL, LWR) if s == "l" else (RSH, REL, RWR)
        hi, kn, an, fi = (LHI, LKN, LAN, LFI) if s == "l" else (RHI, RKN, RAN, RFI)
        P[sh] = Vector((0.18 * X, 0, 1.45)); P[el] = Vector((0.46 * X, 0, 1.45)); P[wr] = Vector((0.72 * X, 0, 1.45))
        P[s + "hand"] = Vector((0.8 * X, 0, 1.45))
        P[hi] = Vector((0.1 * X, 0, 1.0)); P[kn] = Vector((0.1 * X, 0, 0.55)); P[an] = Vector((0.1 * X, 0, 0.1))
        P[s + "ball"] = Vector((0.1 * X, -0.12, 0.03)); P[fi] = Vector((0.1 * X, -0.18, 0.02))
    return P


def build_armature(frames, fps, name="Capture"):
    """Source armature in T-pose rest; each frame's pose rotates every bone (in world space, parent first)
    so that it points from its head joint to its tail joint. Twist for hips/chest/head from the hip/shoulder line."""
    rest = _rest_points()
    arm_data = bpy.data.armatures.new(name)
    arm = bpy.data.objects.new(name, arm_data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for bn, h, t, par in SKEL:
        eb = arm_data.edit_bones.new(bn)
        eb.head, eb.tail = rest[h], rest[t]
        eb.roll = 0
        if par:
            eb.parent = arm_data.edit_bones[par]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    sc = bpy.context.scene
    side_ref = {"Hips": (LHI, RHI), "Spine": (LHI, RHI), "Spine1": (LSH, RSH), "Spine2": (LSH, RSH),
                "Neck": (LSH, RSH), "Head": (LEAR, REAR)}
    for j, f in enumerate(frames):
        p = points(f)
        # put the hips over the origin at hip height (root motion is not known from a moving phone camera)
        lift = Vector((0, 0, 1.0)) - p["hipc"]
        p = {k: v + lift for k, v in p.items()}
        Rw = {}
        for bn, h, t, par in SKEL:
            b = arm_data.bones[bn]
            rest_m = b.matrix_local.to_3x3()
            d_rest = (rest[t] - rest[h]).normalized()
            d_now = (p[t] - p[h]).normalized()
            q = d_rest.rotation_difference(d_now)
            if bn in side_ref:                        # add the twist around the bone so the side line matches
                a, c = side_ref[bn]
                s_rest = (rest[a] - rest[c]) if bn != "Head" else Vector((1, 0, 0))
                s_now = p[a] - p[c]
                s_r = q @ s_rest
                s_r -= d_now * s_r.dot(d_now)
                s_n = s_now - d_now * s_now.dot(d_now)
                if s_r.length > 1e-6 and s_n.length > 1e-6:
                    q = s_r.normalized().rotation_difference(s_n.normalized()) @ q
            Rw[bn] = q                                 # world-space rotation from rest
            # pose-bone local rotation: parent-relative
            if par:
                local = rest_m.to_quaternion().inverted() @ Rw[par].inverted() @ q @ rest_m.to_quaternion()
                # parent rotation already moves this bone, so remove it: q_local acts in bone space
            else:
                local = rest_m.to_quaternion().inverted() @ q @ rest_m.to_quaternion()
            pb = arm.pose.bones[bn]
            pb.rotation_quaternion = local
            pb.keyframe_insert("rotation_quaternion", frame=j + 1)
            if bn == "Hips":
                pb.location = rest_m.inverted() @ (p["hipc"] - rest["hipc"])
                pb.keyframe_insert("location", frame=j + 1)
    return mocap.Clip(arm, fps, 1, len(frames))


def load(path, t0, t1, loop=False, sigma=1.6, name="Capture"):
    B, fps = read(path, t0, t1, sigma)
    if loop:
        B, per = make_loop(B, fps)
        print(f"loop: {len(B)} frames = {per:.2f} s")
    clip = build_armature(list(B), fps, name)
    clip.arm.hide_render = True
    return clip
