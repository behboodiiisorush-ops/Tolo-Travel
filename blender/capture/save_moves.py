"""Build moves.blend: the saved moves as actions with a fake user (see moves.py)."""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
import me3d, moves
bpy.context.scene.render.fps = 24
ch = me3d.spawn()
speed = moves.treadmill_walk(ch, start=1, length=25)
a = ch.rig.animation_data.action
a.name = "soroush_treadmill_walk"
a.use_fake_user = True
a["belt_speed_mps"] = speed
a["note"] = "Mixamo walking_3 in place, 1 s cycle (frames 1-24), feet on a 0.2 m deck"
clip = moves.video_walk()
b = clip.arm.animation_data.action
b.name = "capture_IMG3974_walk"
b.use_fake_user = True
b["note"] = "walk tracked from the user's phone video IMG_3974 (MediaPipe), looped; Mixamo bone names"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "moves.blend"), compress=True)
print("saved moves.blend, belt", round(speed, 2))
