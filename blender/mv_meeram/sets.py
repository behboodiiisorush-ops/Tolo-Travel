"""«میرم» test sets (photo-real, Cycles):
    ../cast/bpy.sh sets.py platform     -> test/platform.png   station platform at sunset
    ../cast/bpy.sh sets.py street       -> test/street.png     wet street at night in the rain
The singer stands at the origin (feet on z=0), facing the camera; the camera looks toward +Y past him.
"""
import math, os, random, sys
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

OUT = os.path.join(lib.HERE, "test")


# ======================================================================= platform
def platform(view="platform"):
    lib.reset()
    sun, _ = lib.sky("qwantani_sunset_puresky", strength=1.0, sun_azimuth_deg=22 if view == "platform" else 4)
    R = random.Random(3)
    conc = lib.pbr("platform", "concrete_pavement", scale=2.0, rough_mul=1.0)
    edge = lib.pbr("edge", "concrete_floor_worn_001", scale=1.5)
    grav = lib.pbr("ballast", "gravel_stones", scale=1.2, nor=1.5)
    sleep_m = lib.pbr("sleeper", "concrete_floor_worn_001", scale=0.8, tint=(0.75, 0.72, 0.68))
    rust = lib.pbr("rail", "rusty_metal_02", scale=0.5)
    steel = lib.plain("railtop", (0.62, 0.6, 0.58), rough=0.18, metal=1.0)
    paint = lib.plain("pillar", (0.05, 0.09, 0.08), rough=0.45, metal=0.6)
    roofm = lib.plain("roof", (0.06, 0.065, 0.07), rough=0.55, metal=0.7)
    wallm = lib.pbr("pwall", "brick_wall_02", scale=2.0, tint=(0.8, 0.72, 0.65))
    yellow = lib.plain("line", (0.55, 0.42, 0.06), rough=0.7)
    ground = lib.pbr("field", "gravel_stones", scale=4.0, tint=(0.45, 0.4, 0.3))

    # platform slab: top at z=0, track bed at z=-1.05
    L0, L1 = -12, 160
    lib.box("platform", (6.0, L1 - L0, 1.05), (-0.4, (L0 + L1) / 2, -0.525), conc)
    lib.box("edge_band", (0.5, L1 - L0, 0.02), (2.35, (L0 + L1) / 2, 0.005), edge)
    lib.box("safety_line", (0.08, L1 - L0, 0.003), (1.95, (L0 + L1) / 2, 0.012), yellow)
    lib.box("far_ground", (400, 600, 0.1), (0, 200, -1.15), ground)
    for k, tx in enumerate((4.3, 8.6)):
        lib.box(f"ballast{k}", (3.6, L1 - L0 + 200, 0.35), (tx, 90, -0.95), grav)
        y = L0
        while y < L1 + 150:
            lib.box(f"sl{k}_{int(y*10)}", (2.5, 0.24, 0.16), (tx, y, -0.72), sleep_m)
            y += 0.62
        for s in (-0.72, 0.72):
            lib.box(f"rail{k}{s}", (0.07, L1 - L0 + 200, 0.14), (tx + s, 90, -0.57), rust)
            lib.box(f"railtop{k}{s}", (0.072, L1 - L0 + 200, 0.012), (tx + s, 90, -0.497), steel)
    # canopy over the first 46 m
    for y in range(-8, 40, 8):
        p = lib.box(f"pillar{y}", (0.22, 0.22, 4.4), (-1.9, y, 2.2), paint); lib.bevel(p, 0.01)
        lib.box(f"beam{y}", (4.6, 0.18, 0.28), (-0.2, y, 4.32), paint)
    lib.box("roof", (5.2, 48, 0.08), (-0.2, 16, 4.52), roofm)
    lib.box("backwall", (0.3, L1 - L0, 2.6), (-3.55, (L0 + L1) / 2, 1.3), wallm)
    lib.box("gutter", (0.2, 48, 0.2), (2.35, 16, 4.42), paint)
    # catenary masts + wires
    for y in range(-10, 260, 32):
        lib.cyl(f"mast{y}", 0.11, 7.5, (10.9, y, 2.6), paint)
        lib.box(f"arm{y}", (6.2, 0.1, 0.1), (7.9, y, 5.9), paint)
    for tx in (4.3, 8.6):
        lib.cyl(f"wire{tx}", 0.008, 400, (tx, 150, 5.6), steel, rot=(math.pi / 2, 0, 0), verts=6)
        lib.cyl(f"wire2{tx}", 0.006, 400, (tx, 150, 6.3), steel, rot=(math.pi / 2, 0, 0), verts=6)
    # distant train on the near track, headlights on
    body = lib.plain("train", (0.45, 0.47, 0.5), rough=0.3, metal=0.7)
    glass = lib.plain("glass", (0.02, 0.025, 0.03), rough=0.05)
    ty = 118
    t = lib.box("train_body", (3.0, 60, 3.6), (4.3, ty + 30, 1.1), body); lib.bevel(t, 0.35, 4)
    lib.box("train_wind", (2.4, 0.05, 1.0), (4.3, ty - 0.02, 2.0), glass)
    lib.box("train_band", (3.02, 60, 0.35), (4.3, ty + 30, 0.6), lib.plain("band", (0.12, 0.2, 0.32), rough=0.4))
    hl = lib.emission("head", (1.0, 0.92, 0.75), 60)
    for s in (-0.9, 0.9):
        lib.cyl(f"hl{s}", 0.12, 0.05, (4.3 + s, ty - 0.05, 0.25), hl, rot=(math.pi / 2, 0, 0))
    # props: real models
    lib.model("vintage_suitcase", keep=["suitcase_01"], loc=(0.75, -0.25, 0.0), rot_z=math.radians(-75))
    lib.model("painted_wooden_bench", loc=(-1.55, 7.0, 0), rot_z=math.radians(-90), scale=1.3)
    lib.model("painted_wooden_bench", loc=(-1.55, 15.5, 0), rot_z=math.radians(-90), scale=1.3)
    lib.model("metal_trash_can", keep=["metal_trash_can_rust"], loc=(-1.6, 11.0, 0), scale=0.9)
    # far tree line / buildings as dark silhouettes in the haze
    sil = lib.plain("sil", (0.05, 0.05, 0.05), rough=0.9)
    for i in range(40):
        x = R.uniform(-80, 90); y = R.uniform(190, 260)
        lib.box(f"far{i}", (R.uniform(8, 25), R.uniform(6, 15), R.uniform(3, 14)), (x, y, 2), sil)
    lib.volume_box((120, 320, 30), (0, 150, 13), density=0.0012, color=(1.0, 0.92, 0.82), aniso=0.75)
    bpy.context.scene.view_settings.exposure = -0.6
    if view == "tracks":   # standing between the rails, looking down the line toward the sun and the train
        lib.camera((4.3, -4.0, 0.62), (4.3, 40, 0.55), lens=26, fstop=2.8, focus=2.5)
        lib.render(os.path.join(OUT, "tracks.png"))
        return
    lib.camera((-0.35, -5.2, 1.55), (0.55, 20, 1.2), lens=32, fstop=2.2, focus=5.2)
    lib.render(os.path.join(OUT, "platform.png"))


# ======================================================================= street
def street():
    lib.reset()
    lib.sky("kloppenheim_07_puresky", strength=0.35)
    R = random.Random(7)
    asph = lib.pbr("asphalt", "asphalt_02", scale=2.5, rough_mul=0.45, wet=(0.35, 0.65))
    walk = lib.pbr("sidewalk", "pavement_02", scale=1.6, rough_mul=0.5, wet=(0.6, 0.4))
    curb = lib.pbr("curb", "concrete_floor_worn_001", scale=1.0, rough_mul=0.5)
    brick = lib.pbr("brick", "brick_wall_02", scale=2.2, tint=(0.75, 0.7, 0.65))
    dark_glass = lib.plain("dglass", (0.01, 0.012, 0.015), rough=0.05)
    frame_m = lib.plain("frame", (0.03, 0.03, 0.03), rough=0.4, metal=0.5)
    warm_win = [lib.emission(f"win{i}", c, s) for i, (c, s) in enumerate(
        [((1.0, 0.72, 0.42), 2.5), ((1.0, 0.82, 0.6), 1.6), ((0.8, 0.85, 1.0), 1.2), ((1.0, 0.6, 0.3), 3.0)])]
    shop = lib.emission("shop", (1.0, 0.78, 0.5), 6)

    # road 8 m wide along Y, sidewalks 3 m each side
    lib.box("road", (8, 220, 0.1), (0, 90, -0.05 - 0.15), asph)
    for s in (-1, 1):
        lib.box(f"walk{s}", (3.2, 220, 0.15), (s * 5.6, 90, -0.075), walk)
        lib.box(f"curb{s}", (0.18, 220, 0.16), (s * 4.05, 90, -0.08), curb)
    # buildings: blocks on both sides with window grids
    for s in (-1, 1):
        y = -10
        while y < 190:
            w = R.uniform(9, 16); h = R.uniform(9, 22); x = s * (7.2 + 4)
            lib.box(f"bld{s}_{int(y)}", (8, w - 0.3, h), (x, y + w / 2, h / 2), brick)
            face = x - s * 4.0
            for fz in range(1, int(h / 3.2)):
                for k in range(int(w / 2.6)):
                    wy = y + 1.4 + k * 2.6
                    if wy > y + w - 1.0: break
                    lit = R.random() < 0.38
                    m = R.choice(warm_win) if lit else dark_glass
                    lib.box("w", (0.05, 1.3, 1.7), (face - s * 0.02, wy, fz * 3.2 + 0.4), m)
                    lib.box("wf", (0.04, 1.45, 1.85), (face - s * 0.005, wy, fz * 3.2 + 0.4), frame_m)
            if R.random() < 0.55:   # glowing shopfront, no signs
                lib.box("shop", (0.05, w * 0.6, 2.4), (face - s * 0.03, y + w / 2, 1.4), shop)
            y += w
    # street lamps both sides every 16 m, with real lights in the heads
    for s in (-1, 1):
        for y in range(-4, 150, 16):
            yy = y + (8 if s > 0 else 0)
            lib.model("street_lamp_01", loc=(s * 4.6, yy, 0), rot_z=math.radians(90 if s < 0 else -90), scale=1.45)
            ld = bpy.data.lights.new("lamp", "POINT"); ld.energy = 900; ld.color = (1.0, 0.68, 0.38); ld.shadow_soft_size = 0.12
            lo = bpy.data.objects.new("lamp", ld); bpy.context.scene.collection.objects.link(lo)
            lo.location = (s * 4.6 - s * 0.25, yy, 5.35)
    lib.model("fire_hydrant", keep=["fire_hydrant_aged", "cap_01_aged", "cap_02_aged", "cap_03_aged", "chain_aged"],
              loc=(4.55, 3.5, 0), rot_z=math.radians(90), scale=1.0)
    lib.model("metal_trash_can", keep=["metal_trash_can_rust"], loc=(-4.7, 6.0, 0), scale=0.9)
    # distant cars: only their lights, out of focus
    tail = lib.emission("tail", (1.0, 0.05, 0.02), 25); head = lib.emission("headl", (1.0, 0.9, 0.75), 40)
    for y, s, m in ((55, -1.8, tail), (80, 2.0, head), (110, -2.0, tail), (140, 1.8, head)):
        for d in (-0.7, 0.7):
            lib.cyl("carl", 0.09, 0.05, (s + d, y, 0.7), m, rot=(math.pi / 2, 0, 0))
    # rain: thin streaks in front of the camera
    rain_m = lib.emission("rain", (0.85, 0.88, 0.95), 0.8)
    rm = lib.plain("rainglass", (0.9, 0.9, 0.95), rough=0.0, transmission=1.0)
    for i in range(2500):
        x = R.uniform(-6, 6); y = R.uniform(-4.5, 30); z = R.uniform(-0.1, 8)
        o = lib.cyl("drop", 0.0035, R.uniform(0.25, 0.5), (x, y, z), rain_m if R.random() < 0.5 else rm,
                    rot=(math.radians(R.uniform(-4, 4)), math.radians(8), 0), verts=4)
    lib.volume_box((30, 200, 20), (0, 90, 9.5), density=0.012, color=(0.8, 0.85, 0.95), aniso=0.55)
    lib.camera((0.3, -5.0, 1.5), (-0.2, 25, 2.0), lens=35, fstop=1.8, focus=5.0)
    lib.render(os.path.join(OUT, "street.png"))


if __name__ == "__main__":
    {"platform": platform, "street": street, "tracks": lambda: platform("tracks")}[sys.argv[-1]]()
