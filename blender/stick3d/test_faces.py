# Test sheet for the upgraded characters (fingers, eyelids, nose, ears, brows, tears).
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ashchar
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
ARM = {}
for clip in ["breathing_idle", "hands_forward_gesture"]:
    before = set(sc.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, "..", "mocap", clip + ".fbx"))
    new = [o for o in sc.objects if o not in before]
    for o in new:
        if o.type == "MESH": bpy.data.objects.remove(o)
    ARM[clip] = next(o for o in new if o.type == "ARMATURE")
ash = dict(ashchar.CAST["ash"], detail=True)
machi = dict(skin=(0.62, 0.34, 0.18, 1), top="dress", top_col=(0.04, 0.3, 0.15, 1), bottom=None, hair="long",
             hair_col=(0.03, 0.02, 0.02, 1), shoe_col=(0.1, 0.05, 0.03, 1), lip=(0.6, 0.05, 0.15, 1), detail=True)
A = ashchar.Character(ARM["breathing_idle"], ash, "ash"); Mc = ashchar.Character(ARM["breathing_idle"], machi, "machi")
bpy.ops.mesh.primitive_plane_add(size=20); fl = bpy.context.object
fl.data.materials.append(ashchar.mat("floor", (0.5, 0.42, 0.33, 1), 0.6))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.55, 0.6, 1)
bpy.ops.object.light_add(type="AREA", location=(1.5, -2.5, 3)); L = bpy.context.object; L.data.energy = 600; L.data.size = 3
L.rotation_euler = (math.radians(50), 0, math.radians(30))
bpy.ops.object.camera_add(); C = bpy.context.object; sc.camera = C
def look(p, t, lens):
    C.location = p; C.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); C.data.lens = lens
sc.render.engine = "CYCLES"; sc.cycles.samples = 20; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x, sc.render.resolution_y = 640, 640
out = os.path.join(HERE, "test"); shots = []
def shot(name, setup):
    setup(); sc.render.filepath = os.path.join(out, f"face_{name}.png"); bpy.ops.render.render(write_still=True); shots.append(name)
def pose(worry=0, cry=0, blink=1.0, mouth=0.15, clip="breathing_idle", ct=1.0):
    A.expr = dict(worry=worry, cry=cry, t=0.3); Mc.expr = dict(worry=worry, cry=cry, t=0.6)
    A.pose(ARM[clip], ct, (-0.45, 0), 0.25, True, mouth, blink); Mc.pose(ARM[clip], ct, (0.45, 0), -0.25, True, mouth, blink)
def head_of(ch): return ch.HEAD.matrix_world.translation
shot("full", lambda: (pose(), look((0, -4.2, 1.1), (0, 0, 0.95), 35)))
shot("ash_calm", lambda: (pose(), look(head_of(A) + Vector((0.05, -0.75, 0.02)), head_of(A), 60)))
shot("ash_scared", lambda: (pose(worry=1.5, cry=1, mouth=0.5), look(head_of(A) + Vector((0.05, -0.75, 0.02)), head_of(A), 60)))
shot("machi_calm", lambda: (pose(), look(head_of(Mc) + Vector((-0.05, -0.75, 0.02)), head_of(Mc), 60)))
shot("machi_blink", lambda: (pose(worry=1.0, blink=0.1), look(head_of(Mc) + Vector((-0.05, -0.75, 0.02)), head_of(Mc), 60)))
def hands():
    pose(clip="hands_forward_gesture", ct=1.2); h = Mc.wp("RightHand"); look(h + Vector((0.1, -0.55, 0.15)), h, 55)
shot("hand", hands)
