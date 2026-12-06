"""One notch darker inside the cabin (the user, 2026-12-06: «یک درجه روشنایی داخل هواپیما رو کم کن، خیلی روشنه»):
cabin + cockpit lights x0.7 (their flicker keys scaled too) and exposure -0.2 -> -0.3. Idempotent (factor stored).
    ../../cast/bpy.sh patch_light_f.py"""
import os, bpy
BLEND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sf.blend")
F, EXPO = 0.7, -0.3
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
n = 0
for o in sc.objects:
    if o.type != "LIGHT" or not o.name.startswith(("Cabin light", "Cockpit light")):
        continue
    d = o.data
    k = F / d.get("dim", 1.0)                          # relative to what was applied before
    d.energy *= k
    ad = d.animation_data
    if ad and ad.action:
        try:
            fcs = list(ad.action.fcurves)
        except AttributeError:
            fcs = [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
        for fc in fcs:
            if fc.data_path == "energy":
                for kp in fc.keyframe_points:
                    kp.co[1] *= k
                    kp.handle_left[1] *= k
                    kp.handle_right[1] *= k
                fc.update()
    d["dim"] = F
    n += 1
sc.view_settings.exposure = EXPO
bpy.ops.wm.save_mainfile(filepath=BLEND)
print("LIGHT_PATCHED", n, "lights")
