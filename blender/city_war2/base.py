"""Shared pieces of «شهر در آتش» copied from ../city_war/scene.py (helpers, Arian, Rezaei, fighters, rifles, smoke, cars)."""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pcommon import *  # noqa: F401,F403,E402
from captions import END, KEY_OF  # noqa: E402

N = int(END * FPS)
random.seed(7)


def at(k, i=0):
    return KEY_OF[k][i]


def yaw_to(d):
    return math.degrees(math.atan2(-d.x, d.y)) % 360


def look(pos, target):
    d = Vector(target) - pos
    return yaw_to(d), math.degrees(math.atan2(d.z, d.xy.length))


def lerp_yaw(a, b, u):
    return a + ((b - a + 180) % 360 - 180) * u


def win(t, a, b, ramp=0.4):
    return seg(t, a - ramp, a) * (1 - seg(t, b, b + ramp))


def path(t, keys):
    """piecewise eased path through [(t, Vector), ...]"""
    if t <= keys[0][0]:
        return Vector(keys[0][1])
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t <= t1:
            return Vector(p0).lerp(Vector(p1), seg(t, t0, t1))
    return Vector(keys[-1][1])


def moving(t, keys):
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t0 <= t <= t1 and (Vector(p1) - Vector(p0)).length > 0.2:
            return True, yaw_to(Vector(p1) - Vector(p0))
    return False, None


def odd(t):
    """time of the rendered (odd) frame nearest to t"""
    f = int(round(t * FPS))
    f = f if f % 2 == 1 else f + 1
    return (f - 1) / FPS


AWAY = Vector((0, 0, -60))
# ================================================================== materials
def recolor(mat_name, col):
    m = bpy.data.materials.get(mat_name)
    if not m:
        return
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Base Color"].default_value = (*col, 1)
        if n.type == "EMISSION":
            n.inputs["Color"].default_value = (*col, 1)


def emit(m):
    return m.node_tree.nodes["Emission"].inputs["Strength"]


def key_emit(m, f, v):
    s = emit(m)
    s.default_value = v
    s.keyframe_insert("default_value", frame=f)


# ================================================================== people
def make_arian():
    L = dict(skin=(0.9, 0.68, 0.52), top=(0.16, 0.36, 0.42), pants=(0.22, 0.3, 0.48), shoes=(0.95, 0.95, 0.95),
             hair=(0.1, 0.07, 0.05), iris=(0.3, 0.2, 0.1), lid=0.1, cuff=(0.12, 0.28, 0.33),
             head_shape=(0.98, 0.95, 1.06))
    p = Person("Arian", 0.92, 0.19, L)
    R, hc, head = p.R, p.head_c, p.p["head"]
    hair_cap(p, L["hair"], off=(0, -0.1, 0.14))
    hm = toon("Arian hair", L["hair"])
    for dx in (-0.45, 0.0, 0.42):                    # a messy fringe
        p.add(ball(hc + Vector((dx * R, 0.55 * R, 0.62 * R)), 0.38 * R, hm, "fringe", scale=(1.1, 0.8, 0.6)), head)
    s = p.s                                         # hoodie: a hood bunched at the back of the neck
    p.add(ball((0, -0.12 * s, 0.86 * s + 0.58 * s), 0.17 * s, toon("Arian top", L["top"]), "hood",
               scale=(1.4, 0.8, 0.7)), p.p["torso"])
    return p


def make_rezaei():
    L = dict(skin=(0.86, 0.64, 0.5), top=(0.42, 0.3, 0.2), pants=(0.32, 0.32, 0.34), shoes=(0.2, 0.13, 0.08),
             hair=(0.72, 0.72, 0.7), brow=1.4, brow_col=(0.75, 0.75, 0.72), iris=(0.3, 0.22, 0.12), lid=0.45,
             buttons=(0.8, 0.7, 0.45), nose=(1.25, 1.2, 1.2), belly=0.8, width=1.06, collar=(0.85, 0.82, 0.72))
    p = Person("Rezaei", 1.0, 0.21, L)
    R, hc, head = p.R, p.head_c, p.p["head"]
    grey = toon("Rezaei hair", L["hair"])
    for sx in (-1, 1):
        p.add(ball(hc + Vector((sx * 0.82 * R, -0.25 * R, 0.05 * R)), 0.4 * R, grey, "side hair"), head)
    p.add(ball(hc + Vector((0, -0.6 * R, 0.25 * R)), 0.6 * R, grey, "back hair", scale=(1.2, 0.7, 1.0)), head)
    p.add(ball(hc + Vector((0, 0.94 * R, -0.33 * R)), 0.28 * R, grey, "mustache", scale=(1.9, 0.6, 0.55)), head)
    glasses(p, (0.25, 0.2, 0.15))
    radio = toon("Pocket radio", (0.15, 0.15, 0.16), 0.05)
    hp = p.hand_world("R")
    p.add(box(hp + Vector((0, 0.05, -0.02)), (0.07, 0.03, 0.12), radio, "pocket radio"), p.p["elbowR"])
    return p


def make_stranger():
    L = dict(skin=(0.8, 0.58, 0.44), top=(0.3, 0.34, 0.22), pants=(0.25, 0.22, 0.2), shoes=(0.15, 0.12, 0.1),
             hair=(0.08, 0.06, 0.05), iris=(0.25, 0.18, 0.1), lid=0.3, brow=1.2)
    p = Person("Stranger", 1.03, 0.2, L)
    hair_cap(p, L["hair"], scale=(1, 0.95, 0.9), off=(0, -0.15, 0.18), r=1.03)
    p.add(ball(p.head_c + Vector((0, 0.55 * p.R, -0.55 * p.R)), 0.55 * p.R, toon("Stranger beard", (0.1, 0.07, 0.05)),
               "stubble", scale=(1.2, 0.9, 0.7)), p.p["head"])
    blood = toon("Blood", (0.45, 0.02, 0.03), 0.05)
    s = p.s
    p.blood = p.add(ball((0.04, -0.13 * s, 0.86 * s + 0.36 * s), 0.09 * s, blood, "blood back", scale=(1.3, 0.25, 1.2)),
                    p.p["torso"])
    return p


FIGHTER_LOOKS = [
    dict(top=(0.18, 0.18, 0.2), pants=(0.28, 0.26, 0.22), mask=(0.12, 0.12, 0.13), cap=(0.1, 0.1, 0.1)),
    dict(top=(0.36, 0.3, 0.22), pants=(0.2, 0.2, 0.24), mask=(0.5, 0.12, 0.1), cap=None),
    dict(top=(0.25, 0.3, 0.2), pants=(0.25, 0.22, 0.2), mask=(0.15, 0.15, 0.15), cap=(0.3, 0.28, 0.2)),
    dict(top=(0.4, 0.15, 0.12), pants=(0.15, 0.15, 0.17), mask=(0.12, 0.12, 0.12), cap=None),
    dict(top=(0.22, 0.24, 0.3), pants=(0.3, 0.28, 0.24), mask=(0.32, 0.3, 0.26), cap=(0.12, 0.12, 0.14)),
    dict(top=(0.3, 0.28, 0.26), pants=(0.18, 0.18, 0.2), mask=(0.1, 0.1, 0.1), cap=(0.4, 0.15, 0.1)),
]


def make_fighter(i):
    """an armed rioter: plain dark clothes, a cloth over nose and mouth (no insignia of any kind)."""
    F = FIGHTER_LOOKS[i]
    L = dict(skin=(0.82 - 0.04 * (i % 3), 0.6, 0.46), top=F["top"], pants=F["pants"], shoes=(0.1, 0.1, 0.1),
             hair=(0.08, 0.06, 0.05), iris=(0.2, 0.15, 0.1), lid=0.5, brow=1.5, gloves=(0.08, 0.08, 0.08))
    name = "Armed man" if i == 0 else f"Fighter{i}"
    p = Person(name, 1.02 + 0.03 * (i % 2), 0.2, L)
    R, hc, head = p.R, p.head_c, p.p["head"]
    hair_cap(p, L["hair"], scale=(1, 0.95, 0.9), off=(0, -0.15, 0.18), r=1.03)
    p.add(ball(hc + Vector((0, 0.42 * R, -0.42 * R)), 0.8 * R, toon(f"{name} mask", F["mask"]), "face cloth",
               scale=(1.18, 0.95, 0.75)), head)
    if F["cap"]:
        p.add(ball(hc + Vector((0, -0.05 * R, 0.5 * R)), 1.05 * R, toon(f"{name} cap", F["cap"]), "beanie",
                   scale=(1, 1, 0.62)), head)
    gun = rifle(f"{name} rifle", hunting=False)
    attach_rifle(p, gun)
    return p, gun


# ================================================================== rifles
def rifle(name, hunting=True):
    """built along +Y with its origin at the pistol grip; returns dict(root, flash, parts)."""
    wood = toon("Rifle wood", (0.36, 0.2, 0.1), 0.05) if hunting else toon("Rifle polymer", (0.08, 0.08, 0.085), 0.02)
    metal = toon("Rifle metal", (0.06, 0.06, 0.065), 0.02)
    root = empty(name)
    parts = [box((0, -0.36, 0.0), (0.045, 0.3, 0.1 if hunting else 0.08), wood, f"{name} stock", bevel=0.012),
             box((0, -0.06, -0.06), (0.035, 0.05, 0.1), wood, f"{name} grip", bevel=0.01),
             box((0, 0.05, 0.02), (0.05, 0.3, 0.065), metal, f"{name} receiver", bevel=0.008),
             box((0, 0.36, 0.0), (0.05, 0.32 if hunting else 0.24, 0.055), wood, f"{name} forend", bevel=0.01),
             rod((0, 0.18, 0.025), (0, 0.86 if hunting else 0.7, 0.025), 0.012, metal, f"{name} barrel", verts=10)]
    if hunting:
        parts += [rod((0, -0.08, 0.085), (0, 0.24, 0.085), 0.022, metal, f"{name} scope", verts=14),
                  rod((0, -0.1, 0.085), (0, -0.07, 0.085), 0.03, metal, f"{name} scope eye", verts=14),
                  rod((0, 0.21, 0.085), (0, 0.25, 0.085), 0.032, metal, f"{name} scope front", verts=14)]
    else:
        parts += [box((0, 0.1, -0.08), (0.03, 0.06, 0.16), metal, f"{name} magazine", bevel=0.006),
                  box((0, 0.0, 0.07), (0.02, 0.08, 0.03), metal, f"{name} sight")]
    tip = 0.9 if hunting else 0.74
    fm = glow_mat(f"{name} flash", (1.0, 0.75, 0.3), 60.0)
    flash = ball((0, tip + 0.08, 0.025), 0.07, fm, f"{name} muzzle flash", scale=(1.0, 2.4, 1.0), seg=10)
    flash.visible_shadow = False
    parts.append(flash)
    for o in parts:
        parent_keep(o, root)
    root.rotation_mode = "XYZ"
    return dict(root=root, flash=flash, parts=parts, tip=Vector((0, tip + 0.1, 0.025)))


def attach_rifle(p, gun, pose="aim"):
    """put a rifle in a puppet's hands (parented to its torso; the arms are posed with reach in pose())."""
    s, r = p.s, gun["root"]
    hip = 0.86 * s
    if pose == "aim":
        r.location = (0.12 * s, 0.38 * s, hip + 0.47 * s)
        r.rotation_euler = (D(2), 0, D(4))
    elif pose == "low":
        r.location = (0.08 * s, 0.3 * s, hip + 0.22 * s)
        r.rotation_euler = (D(-28), 0, D(18))
    elif pose == "offer":                         # held out across the body in both hands
        r.location = (-0.25 * s, 0.5 * s, hip + 0.25 * s)
        r.rotation_euler = (0, 0, D(-90))
    REST[r.name] = r.location.copy()
    bpy.context.view_layer.update()
    r.parent = p.p["torso"]
    r.matrix_parent_inverse = Matrix.Translation(-REST[p.p["torso"].name])


ARMS_AIM = dict(reach=(84, -12), reach2=(80, 30))
ARMS_LOW = dict(reach=(50, -14), reach2=(55, 28))

def plume(base, n, height, m, rnd, r0):
    """a column of smoke balls (animated: they drift up and swell)."""
    balls = []
    for k in range(n):
        o = ball(base, r0 * (1 + 0.15 * k), m, "Smoke ball", seg=14,
                 scale=(rnd.uniform(0.8, 1.3), rnd.uniform(0.8, 1.3), rnd.uniform(0.7, 1.1)))
        o.visible_shadow = False
        balls.append((o, k, rnd.uniform(0, 6.28)))
    return dict(base=base, balls=balls, n=n, height=height, r0=r0)


def animate_plume(pl, f, t, t0=-100.0, grow=1.0):
    n, h = pl["n"], pl["height"]
    r = pl["r0"] * 3
    for o, k, ph in pl["balls"]:
        u = ((k + t * 0.18) % n) / n                         # each ball rises, then starts again at the bottom
        alive = t > t0 + 0.25 * k
        age = max(0.0, t - t0)
        hh = h * min(1.0, grow * age / 6.0) if t0 > -50 else h
        o.location = pl["base"] + Vector((math.sin(ph + t * 0.3) * 0.15 * r + u * 0.25 * hh, math.cos(ph) * 0.15 * r, u * hh))
        sc = (0.5 + u) * (1.0 if alive else 0.001) * min(1.0, 0.2 + age / 3.0 if t0 > -50 else 1.0)
        o.scale = (sc, sc, sc)
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("scale", frame=f)


def street_props(rnd, origin, burning=True):
    """parked / burnt cars round a point; returns the fire materials."""
    char = toon("Burnt car", (0.07, 0.065, 0.06), 0.02)
    rust = toon("Rust", (0.3, 0.15, 0.08), 0.05)
    glass = toon("Black glass", (0.02, 0.02, 0.03), 0.0)
    tyre = toon("Tyre", (0.03, 0.03, 0.03), 0.0)
    fires = []
    return char, rust, glass, tyre, fires


def car(loc, yaw, body_m, glass, tyre, name="Car", fire=None):
    root = empty(name, loc)
    parts = [box(Vector(loc) + Vector((0, 0, 0.62)), (4.2, 1.75, 0.65), body_m, f"{name} body", bevel=0.12),
             box(Vector(loc) + Vector((-0.2, 0, 1.18)), (2.2, 1.6, 0.55), body_m, f"{name} cabin", bevel=0.12),
             box(Vector(loc) + Vector((-0.2, 0, 1.2)), (2.25, 1.5, 0.42), glass, f"{name} windows")]
    for dx in (-1.35, 1.35):
        for dy in (-0.85, 0.85):
            parts.append(rod(Vector(loc) + Vector((dx, dy - 0.12, 0.34)), Vector(loc) + Vector((dx, dy + 0.12, 0.34)),
                             0.34, tyre, f"{name} wheel", verts=16))
    if fire:
        parts.append(ball(Vector(loc) + Vector((0.8, 0, 1.05)), 0.55, fire, f"{name} flames", scale=(1.2, 1.0, 1.4),
                          seg=12))
    for o in parts:
        parent_keep(o, root)
    root.rotation_euler = (0, 0, D(yaw))
    return root


