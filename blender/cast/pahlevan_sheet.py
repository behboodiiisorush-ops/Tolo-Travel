"""Reference sheets for the «پهلوان‌ها» cast (3D look: Cycles, soft light, subsurface skin, no outlines):
    ../cast/bpy.sh pahlevan_sheet.py            -> sheets_pahlevan/lineup.png + faces.png
"""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "studio"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import pahlevan_people as PP, props as P, toon_look as TL

OUT = os.path.join(HERE, "sheets_pahlevan")
os.makedirs(OUT, exist_ok=True)
keys = ["jafar", "bahram", "sadegh", "shahrokh"]
X = {"jafar": -1.5, "bahram": -0.45, "sadegh": 0.55, "shahrokh": 1.45}
sc = bpy.context.scene
chars = []
for k in keys:
    ch = PP.spawn(k)
    lk = PP.LOOKS[k]
    ch.animate(1, 0.0, (X[k], 0, 0), 180 - 18, arms="rest", worry=0.0, lean=lk.get("hunch", 0))
    ch.flush()
    chars.append(ch)

# ground + backdrop: warm sand floor, sky-blue wall (plain studio, nothing tied to a real place)
P.plane((0, 0, 0), (12, 12), P.mat("Floor", (0.78, 0.62, 0.42), 0.9), name="floor")
P.plane((0, 3, 3), (12, 6), P.mat("Back", (0.55, 0.72, 0.85), 0.9), rot=(math.pi / 2, 0, 0), name="back")
sc.render.engine = "CYCLES"
sc.cycles.samples = 64
sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Punchy"
sc.view_settings.exposure = -0.6
for m in bpy.data.materials:        # soft 3D skin: a little subsurface, satin cloth
    b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
    if not b:
        continue
    n = m.name.lower()
    if any(t in n for t in ("skin", "pec", "neck", "hand", "thumb", "head", "jaw", "nose", "ear", "lid")):
        b.inputs["Subsurface Weight"].default_value = 0.25
        b.inputs["Subsurface Radius"].default_value = (0.9, 0.4, 0.25)
        b.inputs["Subsurface Scale"].default_value = 0.03
        b.inputs["Roughness"].default_value = 0.5
    if any(t in n for t in ("trim", "belt", "band")):
        b.inputs["Metallic"].default_value = 0.6 if "trim" in n else 0.2
        b.inputs["Roughness"].default_value = 0.35
    if "top" in n or "pants" in n or "robe" in n or "tunic" in n:
        b.inputs["Sheen Weight"].default_value = 0.4
P.area_light((-2.5, -4.5, 4.5), (0, 0, 1), 1400, 4)            # key
P.area_light((4, -3, 2.5), (0, 0, 1.2), 450, 4, color=(0.85, 0.9, 1.0))   # fill
P.area_light((0, 2.5, 3.5), (0, 0, 1.4), 900, 3)               # rim
sun = bpy.data.lights.new("Sun", "SUN")
sun.energy = 0.8
so = bpy.data.objects.new("Sun", sun)
sc.collection.objects.link(so)
so.rotation_euler = (math.radians(50), math.radians(-15), math.radians(-25))
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.7, 0.75, 0.8, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.9

cam = bpy.data.objects.new("C", bpy.data.cameras.new("C"))
sc.collection.objects.link(cam)
sc.camera = cam
sc.frame_set(1)

# 1) full-body lineup
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
cam.location = (0, -7.0, 1.9)
cam.rotation_euler = (math.radians(82), 0, 0)
cam.data.lens = 45
sc.render.filepath = os.path.join(OUT, "lineup.png")
bpy.ops.render.render(write_still=True)

# 2) faces: one 3/4 close-up each
sc.render.resolution_x, sc.render.resolution_y = 600, 600
cam.data.lens = 85
for ch in chars:
    hc = ch.rig.matrix_world @ ch.hc
    for tag, yaw in (("front", 0), ("side", 30)):
        a = math.radians(yaw)
        d = 1.55 * ch.R / 0.13
        cam.location = (hc.x + math.sin(a) * d, hc.y - math.cos(a) * d, hc.z + 0.04)
        cam.rotation_euler = (math.radians(90), 0, a)
        sc.render.filepath = os.path.join(OUT, f"face_{ch.key}_{tag}.png")
        bpy.ops.render.render(write_still=True)
print("SHEETS_DONE")
