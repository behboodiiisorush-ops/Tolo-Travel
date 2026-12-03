"""
«روپایی» — cartoon shot (the look of «واگن آخر» episode 1): Daniel juggles a football in a courtyard at golden hour.

He holds the ball, drops it onto his foot and keeps it up: right foot, left foot, knees, two headers, then one
big kick high into the air and he catches it with both hands.  The ball flies on real ballistic arcs between
contact points that are read from the posed body (shoe top, knee top, head top), so every touch lands exactly.
Rendered on twos (frame_step 2); post.py doubles the frames.

    ../cast/vendor/venv/bin/python scene.py --still 31,89,169,215        -> test/still_XXXX.png
    ../cast/vendor/venv/bin/python scene.py --save                       -> scene.blend (render.py renders it)
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: F401,F403,E402

random.seed(7)
END = 12.5
N = int(END * FPS)
G = 9.81
BALL_R = 0.11
FACING = 200.0                                   # three-quarter view towards the camera
POS = Vector((0.0, 0.0, 0.0))

# (time, part): the touches.  Rf/Lf = right/left foot, Rk/Lk = knee, H = header
T_RELEASE = 0.95
TOUCHES = [(1.32, "Rf"), (1.90, "Lf"), (2.48, "Rf"), (3.06, "Lf"), (3.70, "Rk"), (4.30, "Lk"), (4.92, "Rf"),
           (5.50, "Lf"), (6.10, "Rf"), (7.02, "H"), (7.76, "H"), (8.66, "Rf")]
T_CATCH = 9.86
GRIP_IN = float(os.environ.get("GRIP_IN", "12"))   # arms in towards the ball
GRIP_EL = float(os.environ.get("GRIP_EL", "50"))


def yaw_to(d):
    return math.degrees(math.atan2(-d.x, d.y)) % 360


def look(pos, target):
    d = Vector(target) - Vector(pos)
    return yaw_to(d), math.degrees(math.atan2(d.z, d.xy.length))


def rel_yaw(a):
    return (a - FACING + 180) % 360 - 180


def bump(t, tc, a=0.26, b=0.26):
    """0 -> 1 at the touch -> 0: the leg swings up into the ball and comes back down"""
    if tc - a <= t <= tc:
        return ease((t - (tc - a)) / a)
    if tc < t <= tc + b:
        return 1 - ease((t - tc) / b)
    return 0.0


def world_top(o, forward=0.0):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    c = sum(pts, Vector()) / 8
    fw = Vector((-math.sin(math.radians(FACING)), math.cos(math.radians(FACING)), 0))
    return Vector((c.x, c.y, max(p.z for p in pts))) + fw * forward


# ================================================================== the set
def build_set():
    asphalt = toon("Asphalt", (0.4, 0.4, 0.43), 0.15)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    finish(bpy.context.object, asphalt, "Ground")
    chalk = toon("Chalk", (0.95, 0.95, 0.9), 0.4)
    # painted court lines on the ground
    box((0, 1.2, 0.003), (6.0, 0.06, 0.006), chalk, "line A")
    box((-3.0, 2.6, 0.003), (0.06, 2.8, 0.006), chalk, "line B")
    box((3.0, 2.6, 0.003), (0.06, 2.8, 0.006), chalk, "line C")
    # the courtyard wall behind him, with a goal painted on it
    brick = toon("Brick wall", (0.72, 0.42, 0.32), 0.2)
    box((0, 4.2, 1.3), (16, 0.3, 2.6), brick, "Wall")
    box((0, 4.2, 2.65), (16.2, 0.4, 0.12), toon("Wall cap", (0.85, 0.8, 0.72), 0.2), "Wall cap")
    for x0, x1, z in ((-1.6, -1.5, 0.95), (1.5, 1.6, 0.95)):
        box(((x0 + x1) / 2, 4.04, z), (0.1, 0.02, 1.9), chalk, "goal post")
    box((0, 4.04, 1.9), (3.2, 0.02, 0.1), chalk, "goal bar")
    # houses beyond the wall (no signs, no flags)
    cols = [(0.93, 0.84, 0.66), (0.86, 0.7, 0.55), (0.95, 0.9, 0.78), (0.8, 0.62, 0.5), (0.9, 0.78, 0.6)]
    win_m = toon("Window", (0.25, 0.32, 0.45), 0.25)
    win_lit = glow_mat("Window lit", (1.0, 0.8, 0.45), 1.5)
    x = -9.0
    i = 0
    while x < 9.5:
        w = random.uniform(3.0, 4.2)
        h = random.uniform(5.0, 9.0)
        box((x + w / 2, 8.5 + random.uniform(-0.6, 0.6), h / 2), (w - 0.2, 4.0, h), toon(f"House {i}", cols[i % 5], 0.2),
            f"House {i}")
        for fz in range(1, int(h / 1.8)):
            for k in range(2):
                box((x + w * (0.3 + 0.4 * k), 6.4, fz * 1.8), (0.7, 0.05, 0.9),
                    win_lit if random.random() < 0.2 else win_m, "window")
        x += w
        i += 1
    # a tree and a bench on the left, a bin on the right
    bark = toon("Bark", (0.42, 0.28, 0.18), 0.15)
    leaf = toon("Leaves", (0.38, 0.6, 0.3), 0.2)
    rod((-3.6, 3.2, 0), (-3.6, 3.2, 2.4), 0.13, bark, "trunk")
    for dx, dy, dz, r in ((0, 0, 3.0, 1.1), (-0.6, 0.2, 2.6, 0.8), (0.6, -0.1, 2.7, 0.85), (0.1, 0.3, 3.6, 0.7)):
        ball((-3.6 + dx, 3.2 + dy, dz), r, leaf, "canopy")
    wood = toon("Bench wood", (0.62, 0.4, 0.22), 0.2)
    iron = toon("Iron", (0.15, 0.15, 0.17), 0.1)
    box((-2.4, 3.6, 0.45), (1.6, 0.4, 0.06), wood, "bench seat")
    box((-2.4, 3.8, 0.75), (1.6, 0.06, 0.3), wood, "bench back")
    for bx in (-3.1, -1.7):
        box((bx, 3.6, 0.22), (0.06, 0.36, 0.44), iron, "bench leg")
    rod((2.7, 3.4, 0), (2.7, 3.4, 0.8), 0.24, toon("Bin", (0.3, 0.45, 0.35), 0.2), "bin", verts=20)
    # warm sun, low, from the back left: long shadows and a rim on him
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 3.2
    sun.color = (1.0, 0.86, 0.68)
    sun.angle = math.radians(3)
    so = bpy.data.objects.new("Sun", sun)
    bpy.context.collection.objects.link(so)
    so.rotation_euler = (math.radians(62), 0, math.radians(215))


def make_ball():
    white = toon("Ball white", (0.97, 0.97, 0.95), 0.35)
    black = toon("Ball black", (0.06, 0.06, 0.07), 0.05)
    b = ball((0, 0, 0), BALL_R, white, "Football", seg=28)
    bpy.ops.object.shade_smooth()
    # pentagon patches: the 12 face centres of an icosahedron's dual (dodecahedron) -> flattened dark discs
    phi = (1 + 5 ** 0.5) / 2
    dirs = []
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            dirs += [Vector((0, s1, s2 * phi)), Vector((s1, s2 * phi, 0)), Vector((s2 * phi, 0, s1))]
    for d in dirs:
        d.normalize()
        p = ball(d * BALL_R * 0.93, BALL_R * 0.36, black, "patch", scale=(1, 1, 0.3), seg=10)
        p.rotation_mode = "QUATERNION"
        p.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
        parent_keep(p, b)
    b.rotation_mode = "XYZ"
    return b


def make_daniel():
    L = dict(skin=(0.88, 0.66, 0.5), top=(0.9, 0.3, 0.22), pants=(0.2, 0.22, 0.3), shoes=(0.95, 0.95, 0.95),
             socks=(0.95, 0.95, 0.95), hair=(0.08, 0.06, 0.05), iris=(0.3, 0.2, 0.1), lid=0.1, brow=1.2,
             cuff=(0.95, 0.95, 0.95), collar=(0.95, 0.95, 0.95))
    p = Person("Daniel", 0.95, 0.2, L)
    hair_cap(p, L["hair"], off=(0, -0.1, 0.16))
    hm = toon("Daniel hair", L["hair"])
    for dx in (-0.4, 0.05, 0.45):
        p.add(ball(p.head_c + Vector((dx * p.R, 0.5 * p.R, 0.65 * p.R)), 0.36 * p.R, hm, "fringe",
                   scale=(1.1, 0.8, 0.6)), p.p["head"])
    return p


# ================================================================== motion
def body(p, f, t, look_at):
    """pose Daniel for frame f; look_at = where the ball is (or None before it is known)"""
    hold = 1 - seg(t, T_RELEASE - 0.05, T_RELEASE + 0.25)          # holding the ball at the start
    catch = seg(t, T_CATCH - 0.35, T_CATCH)                          # hands come up to catch it
    kick = {k: 0.0 for k in ("Rf", "Lf", "Rk", "Lk", "H")}
    for tc, part in TOUCHES:
        kick[part] = max(kick[part], bump(t, tc, 0.34 if part == "H" else 0.26, 0.3))
    head_prep = max([bump(t, tc - 0.18, 0.25, 0.18) for tc, part in TOUCHES if part == "H"] + [0.0])
    big = bump(t, TOUCHES[-1][0], 0.3, 0.35)                         # the last, big kick
    crouch = 0.08 * (kick["Rf"] + kick["Lf"]) + 0.12 * (kick["Rk"] + kick["Lk"]) + 0.3 * head_prep \
        + 0.12 * catch * (1 - seg(t, T_CATCH + 0.1, T_CATCH + 0.6))
    # where he looks: the ball (head pitch limited), straight up for headers, at the camera at the end
    if look_at is not None:
        hp = POS + Vector((0, 0, 1.62))
        yw, pt = look(hp, look_at)
        lk = (max(-40, min(40, rel_yaw(yw))), max(-55, min(50, pt)))
    else:
        lk = (0, -40)
    lk = (lk[0] * (1 - kick["H"]), lk[1] * (1 - kick["H"]) + 26 * kick["H"])
    end = seg(t, T_CATCH + 0.8, T_CATCH + 1.6)
    lk = (lk[0] * (1 - end) + rel_yaw(yaw_to(Vector((1.1, -4.2, 0)) - POS)) * end, lk[1] * (1 - end) + 4 * end)
    p.pose(f, t, POS, FACING, run=0.0, lean=0, look=lk, talk=False, worry=0.15 - 0.45 * end, crouch=crouch,
           z=0.03 * kick["H"])
    P = p.p
    sway = math.sin(2 * math.pi * t * 0.9)
    # balance arms out to the sides, a little wobble
    out = 1 - max(hold, catch)
    for side, sg in (("L", 1), ("R", -1)):
        kk = kick["Rf"] + kick["Rk"] if side == "L" else kick["Lf"] + kick["Lk"]
        P[f"shoulder{side}"].rotation_euler = (math.radians(-10 + 10 * kk + 20 * kick["H"]),
                                               math.radians(sg * (28 + 14 * kk + 6 * sway * sg)) * out, 0)
        P[f"elbow{side}"].rotation_euler = (math.radians(30), 0, 0)
    # holding / catching the ball in front of the chest
    grip = max(hold, catch)
    if grip:
        for side, sg in (("L", 1), ("R", -1)):
            sh = P[f"shoulder{side}"].rotation_euler
            P[f"shoulder{side}"].rotation_euler = (lerp(sh.x, math.radians(62), grip), lerp(sh.y, 0, grip), math.radians(-sg * GRIP_IN) * grip)
            P[f"elbow{side}"].rotation_euler = (math.radians(lerp(30, GRIP_EL, grip)), 0, 0)
    # the end: lowers the ball to his hip and grins at us
    if end:
        P["shoulderR"].rotation_euler = (math.radians(lerp(62, 25, end)), math.radians(-6 * end), math.radians(lerp(GRIP_IN, 0, end)))
        P["elbowR"].rotation_euler = (math.radians(lerp(GRIP_EL, 55, end)), 0, 0)
        P["shoulderL"].rotation_euler = (math.radians(lerp(62, 0, end)), math.radians(10 * end), math.radians(lerp(-GRIP_IN, 0, end)))
        P["elbowL"].rotation_euler = (math.radians(lerp(GRIP_EL, 10, end)), 0, 0)
        P["jaw"].rotation_euler = (math.radians(-4 - 10 * end), 0, 0)
    # the legs: kicks (foot), knee lifts, the big kick
    for side in ("L", "R"):
        fk, kn = kick[f"{side}f"], kick[f"{side}k"]
        if side == "R":
            fk = max(fk, big)
        th = 48 * fk + 95 * kn + 16 * big * (side == "R")
        kb = -44 * fk - 98 * kn + 10 * big * (side == "R")
        P[f"thigh{side}"].rotation_euler = (math.radians(th) + P[f"thigh{side}"].rotation_euler.x * (1 - max(fk, kn)),
                                            0, math.radians((-6 if side == "L" else 6) * max(fk, kn)))
        P[f"knee{side}"].rotation_euler = (math.radians(kb) + P[f"knee{side}"].rotation_euler.x * (1 - max(fk, kn)), 0, 0)
    P["hips"].rotation_euler = (0, math.radians(4 * (kick["Rf"] + kick["Rk"] - kick["Lf"] - kick["Lk"])), 0)
    P["torso"].rotation_euler = (P["torso"].rotation_euler.x - math.radians(8) * kick["H"]
                                 + math.radians(6) * (kick["Rf"] + kick["Lf"]), 0, 0)
    for k, o in P.items():
        if o.type == "EMPTY":
            o.keyframe_insert("rotation_euler", frame=f)
    P["root"].keyframe_insert("location", frame=f)


def contact_point(p, part):
    P = p.p
    if part.endswith("f"):
        return world_top(bpy.data.objects[f"Daniel shoe {part[0]}"], 0.05) + Vector((0, 0, BALL_R - 0.01))
    if part.endswith("k"):
        return world_top(bpy.data.objects[f"Daniel knee {part[0]}"]) + Vector((0, 0, BALL_R - 0.01))
    return world_top(bpy.data.objects["Daniel head"]) + Vector((0, 0, BALL_R + 0.09))


def hands_mid(p):
    a, b = p.hand_world("L"), p.hand_world("R")
    m = (a + b) / 2
    fw = Vector((-math.sin(math.radians(FACING)), math.cos(math.radians(FACING)), 0))
    return m + fw * 0.03 + Vector((0, 0, 0.02))


def frame_of(t):
    return int(round(t * FPS)) + 1


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, N
    scene.frame_step = 2
    build_set()
    p = make_daniel()
    bal = make_ball()

    # pass 1: body without knowing the ball -> contact points
    for f in range(1, N + 1):
        body(p, f, (f - 1) / FPS, None)
    keys = []                                                          # (t, point, kind)
    scene.frame_set(frame_of(T_RELEASE))
    keys.append((T_RELEASE, hands_mid(p), "hold"))
    for tc, part in TOUCHES:
        scene.frame_set(frame_of(tc))
        keys.append(((frame_of(tc) - 1) / FPS, contact_point(p, part), part))
    scene.frame_set(frame_of(T_CATCH))
    keys.append(((frame_of(T_CATCH) - 1) / FPS, hands_mid(p), "catch"))

    def ball_at(t):
        if t <= keys[0][0]:
            return None
        if t >= keys[-1][0]:
            return None
        for (t0, p0, _), (t1, p1, _) in zip(keys, keys[1:]):
            if t0 <= t <= t1:
                T, u = t1 - t0, t - t0
                vz = (p1.z - p0.z) / T + G * T / 2
                xy = p0.xy.lerp(p1.xy, u / T)
                return Vector((xy.x, xy.y, p0.z + vz * u - G * u * u / 2))

    # pass 2: the body again, now looking at the ball; then the ball itself
    events = {"touches": [], "release": T_RELEASE, "catch": keys[-1][0]}
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        b = ball_at(t)
        body(p, f, t, b if b is not None else None)
    spin = 0.0
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        scene.frame_set(f)
        b = ball_at(t)
        if b is None:
            end = seg(t, T_CATCH + 0.8, T_CATCH + 1.6)
            b = hands_mid(p).lerp(p.hand_world("R") + Vector((0.0, 0.0, 0.0)) +
                                  (hands_mid(p) - p.hand_world("R")).normalized() * (BALL_R + 0.03), end)
        else:
            spin += 0.35
        bal.location = b
        bal.rotation_euler = (spin, spin * 0.3, 0)
        bal.keyframe_insert("location", frame=f)
        bal.keyframe_insert("rotation_euler", frame=f)
    for t, pt, part in keys[1:-1]:
        events["touches"].append([round(t, 3), part])

    # camera: three-quarter, low, a slow push-in; tilts up a little with the high ball
    cam = make_camera(scene)
    cam.data.lens = 38
    cam.data.dof.use_dof = False
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        u = ease(t / END)
        up = seg(t, TOUCHES[-1][0] - 0.2, TOUCHES[-1][0] + 0.4) * (1 - seg(t, T_CATCH - 0.3, T_CATCH + 0.4))
        pos = Vector((1.15 - 0.25 * u, -4.3 + 0.6 * u, 1.05))
        tgt = Vector((0, 0.2, 1.2 + 0.55 * up + 0.05 * math.sin(t * 0.8)))
        yw, pt = look(pos, tgt)
        cam.location = pos
        cam.rotation_euler = (math.radians(90 + pt), 0, math.radians(yw))
        cam.data.lens = 38 + 3 * u
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)

    setup_render(scene, samples=int(os.environ.get("SAMPLES", "16")), res=(540, 960), sky=(0.98, 0.74, 0.52),
                 sky_strength=0.9)
    scene.cycles.diffuse_bounces = 2
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "events.json"), "w") as fh:
        json.dump(events, fh, indent=1)
    scene.frame_set(1)
    return scene


if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "test"), exist_ok=True)
    run_cli(build(), "scene.blend")
