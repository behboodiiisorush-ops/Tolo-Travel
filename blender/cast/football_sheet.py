"""Reference sheets for «ستاره‌های کوچه» (anime look: EEVEE cel shading + ink outlines):
    bpy.sh football_sheet.py   -> sheets_football/cast.png (the kids + coach), growing_up.png (Arman 12/16/22), faces.png
"""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "studio"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import football_people as FP, props as P, toon_look as TL

OUT = os.path.join(HERE, "sheets_football")
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
row1 = [("omid", "kid", -1.35), ("arman", "kid", -0.45), ("reza", "kid", 0.5), ("nasser", "kid", 1.55)]
row2 = [("arman", "kid", -1.1 + 20), ("arman", "teen", 0.0 + 20), ("arman", "adult", 1.2 + 20)]
chars = []
for key, age, x in row1 + row2:
    ch = FP.spawn(key, age)
    ch.animate(1, 0.0, (x, 0, 0), 180 - 15, arms="rest", worry=0.0)
    ch.flush()
    chars.append(ch)
# pitch: grass with stripes and a white line, sky backdrop
for i in range(-12, 13):
    P.plane((0 + 10 * (i > 50), i * 1.0 + 0.5, 0), (80, 1.0), P.mat(f"grass{i % 2}", (0.2, 0.5, 0.18) if i % 2 else (0.24, 0.56, 0.2), 0.9), name=f"grass{i}")
P.plane((10, -1.5, 0.002), (80, 0.08), P.mat("line", (0.95, 0.95, 0.95), 0.8), name="line")
P.plane((10, 6, 4), (90, 10), P.mat("sky", (0.45, 0.7, 0.95), 1.0), rot=(math.pi / 2, 0, 0), name="sky")
TL.toonify(sc, samples=32)
TL.ink([o for ch in chars for o in ch.objects], thickness=0.007)
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sc.collection.objects.link(sun)
sun.data.energy = 4.0
sun.rotation_euler = (math.radians(45), math.radians(-10), math.radians(-30))
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.6, 0.75, 0.95, 1)
cam = bpy.data.objects.new("C", bpy.data.cameras.new("C"))
sc.collection.objects.link(cam)
sc.camera = cam
sc.frame_set(1)
cam.data.lens = 45
sc.render.resolution_x, sc.render.resolution_y = 1500, 1000
cam.location = (0.05, -6.2, 1.25)
cam.rotation_euler = (math.radians(86), 0, 0)
sc.render.filepath = os.path.join(OUT, "cast.png")
bpy.ops.render.render(write_still=True)
cam.location = (20.05, -6.4, 1.3)
sc.render.filepath = os.path.join(OUT, "growing_up.png")
bpy.ops.render.render(write_still=True)
# faces
sc.render.resolution_x, sc.render.resolution_y = 500, 500
cam.data.lens = 85
for i, ch in enumerate(chars[:4] + chars[5:]):
    hc = ch.rig.matrix_world @ ch.hc
    a = math.radians(12)
    d = 1.6 * ch.R / 0.13
    cam.location = (hc.x + math.sin(a) * d, hc.y - math.cos(a) * d, hc.z + 0.05)
    cam.rotation_euler = (math.radians(90), 0, a)
    sc.render.filepath = os.path.join(OUT, f"face_{i}.png")
    bpy.ops.render.render(write_still=True)
print("SHEETS_DONE")
