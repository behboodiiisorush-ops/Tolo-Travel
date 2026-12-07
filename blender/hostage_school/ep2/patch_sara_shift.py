import bpy
bpy.ops.wm.open_mainfile(filepath="/home/user/Tolo-Travel/blender/hostage_school/ep2/s2.blend")
o = bpy.data.objects["Sara_rig"]
for f, d in ((960, (0, 0, 0)), (961, (0.15, -0.45, 0)), (1201, (0.15, -0.45, 0)), (1202, (0, 0, 0))):
    o.delta_location = d
    o.keyframe_insert("delta_location", frame=f)
for fc in o.animation_data.action.fcurves if not hasattr(o.animation_data.action, "layers") else []:
    pass
def const(act):
    try:
        curves = act.fcurves
    except Exception:
        curves = [c for l in act.layers for s in l.strips for cb in s.channelbags for c in cb.fcurves]
    for c in curves:
        if c.data_path == "delta_location":
            for k in c.keyframe_points:
                k.interpolation = "CONSTANT"
const(o.animation_data.action)
bpy.ops.wm.save_mainfile()
print("shifted")
