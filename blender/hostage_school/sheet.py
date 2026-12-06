"""Character Bible sheets: sheets/main.png (5 main people + the leader) and sheets/attackers.png (the six others),
plus sheets/faces_main.png — each person in a Mixamo pose, Cycles, toon colours.
    ../cast/bpy.sh sheet.py"""
import bpy, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
import hs_cast as HC   # noqa: E402
import mocap           # noqa: E402
import props as P      # noqa: E402
sc = bpy.context.scene
MOC = os.path.join(HERE, "..", "mocap")
ROWS = {
    "main": [("arian", "breathing_idle", 1.0), ("daniel", "head_nod_yes", 0.6), ("sara", "hands_forward_gesture", 1.0),
             ("teacher", "thinking", 1.5), ("leader", "breathing_idle", 2.0)],
    "father": [("arian", "breathing_idle", 1.0), ("father", "breathing_idle", 2.5), ("teacher", "thinking", 1.5),
               ("leader", "breathing_idle", 2.0)],
    "flight": [("kaveh", "nervously_look_around", 1.0), ("bardia", "breathing_idle", 1.0), ("attendant", "hands_forward_gesture", 1.0),
               ("captain", "breathing_idle", 2.0), ("arian", "breathing_idle", 1.0)],
    "attackers": [("a1", "breathing_idle", 1.0), ("a2", "nervously_look_around", 1.0), ("a3", "breathing_idle", 3.0),
                  ("a4", "dismissing_gesture", 0.8), ("a5", "breathing_idle", 5.0), ("a6", "looking_around", 1.0)],
}
which = sys.argv[sys.argv.index("--row") + 1] if "--row" in sys.argv else "main"
ROW = ROWS[which]
clips, chars = {}, []
n = len(ROW)
SP = 0.85
for i, (k, clip, at) in enumerate(ROW):
    if clip not in clips:
        clips[clip] = mocap.load(os.path.join(MOC, clip + ".fbx"))
    ch = HC.spawn(k)
    x = (i - (n - 1) / 2) * SP
    mocap.apply(ch, clips[clip], start=1, length=2, src_from=at, offset=(x, 0, 0), facing=180, in_place=True)
    chars.append(ch)
for c in clips.values():
    bpy.data.objects.remove(c.arm)
sc.frame_set(1)
W = SP * n
for ch in chars:
    HC.finish(ch, look=(ch.rig.location.x * 0.4, -W * 1.35 - 1.5, 1.4))
floor = P.box((0, 0, -0.05), (20, 20, 0.1), HC.PP.toon_mat("floor", (0.86, 0.84, 0.8), 0.25), "Floor")
back = P.box((0, 3.0, 3), (20, 0.1, 6), HC.PP.toon_mat("back", (0.78, 0.8, 0.82), 0.3), "Back")
w = bpy.data.worlds.new("W"); sc.world = w; w.color = (0.7, 0.72, 0.75)
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 3.2; sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); sun.data.angle = math.radians(8)
sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
cam.location = (0, -W * 1.25 - 1.6, 1.0); cam.data.lens = 50; cam.rotation_euler = (math.radians(89), 0, 0)
sc.render.filepath = os.path.join(HERE, "sheets", f"{which}.png"); bpy.ops.render.render(write_still=True)
sc.render.resolution_x, sc.render.resolution_y = 1920, 420
cam.location = (0, -W * 1.5 - 1.6, 1.6); cam.data.lens = 85; cam.rotation_euler = (math.radians(90), 0, 0)
sc.render.filepath = os.path.join(HERE, "sheets", f"faces_{which}.png"); bpy.ops.render.render(write_still=True)
