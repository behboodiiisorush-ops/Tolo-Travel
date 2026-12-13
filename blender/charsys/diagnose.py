"""Blender diagnostic for the cartoon-character production system.

Run it in Blender:  Scripting workspace -> Text Editor -> Open -> diagnose.py -> Run Script (Alt+P).
Or from a terminal:  blender --background --python diagnose.py

It changes nothing in your file: it works in a temporary scene that it removes at the end.
Results: printed to the System Console, shown in a text block called "DIAGNOSTIC_REPORT" inside Blender,
and saved as diagnostic_report.txt + diagnostic_preview.png in the output folder it reports.
"""
import os
import sys
import tempfile
import traceback

import bpy

LINES = []
PROBLEMS = []


def say(text=""):
    LINES.append(str(text))
    print(text)


def problem(text):
    PROBLEMS.append(text)
    say("  !! " + text)


def step(title, fn):
    """Run one check; a crash in it is reported and the next check still runs."""
    say("")
    say("== " + title)
    try:
        return fn()
    except Exception as e:                       # report, never stop the whole diagnostic
        problem("%s failed: %s: %s" % (title, type(e).__name__, e))
        say(traceback.format_exc())
        return None


# ---------------------------------------------------------------- 1. version
def check_version():
    say("Blender version : " + bpy.app.version_string)
    say("version tuple   : " + str(tuple(bpy.app.version)))
    say("Python          : " + sys.version.split()[0])
    say("binary          : " + str(getattr(bpy.app, "binary_path", "") or "(python module, no binary)"))
    say("background mode : " + str(bpy.app.background))
    say("platform        : " + sys.platform)
    if tuple(bpy.app.version) < (3, 6, 0):
        problem("Blender older than 3.6: the character system needs 3.6 or newer.")
    return tuple(bpy.app.version)


# ---------------------------------------------------------------- 2. render engines + add-ons
def available_engines(scene):
    """Engines this Blender really accepts: try each known name and see whether it sticks."""
    names = []
    try:
        names = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    except Exception:
        names = []
    for n in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES", "BLENDER_WORKBENCH"):
        if n not in names:
            names.append(n)
    keep = scene.render.engine
    ok = []
    for n in names:
        try:
            scene.render.engine = n
            if scene.render.engine == n:
                ok.append(n)
        except Exception:
            pass
    scene.render.engine = keep
    return ok


def check_engines():
    scene = bpy.context.scene
    say("active engine     : " + scene.render.engine)
    engines = available_engines(scene)
    say("available engines : " + ", ".join(engines))
    if not engines:
        problem("No render engine could be selected.")
    return engines


def check_addons():
    import addon_utils
    enabled = set(bpy.context.preferences.addons.keys())
    mods = []
    for m in addon_utils.modules():
        name = m.__name__
        info = getattr(m, "bl_info", {}) or {}
        mods.append((name, str(info.get("name", name)), name in enabled))
    mods.sort(key=lambda x: x[1].lower())
    say("add-ons installed : %d   enabled : %d" % (len(mods), sum(1 for m in mods if m[2])))
    for name, label, on in mods:
        if on:
            say("  [on ] %s  (%s)" % (label, name))
    off = [label for _, label, on in mods if not on]
    if off:
        say("  installed but off: " + ", ".join(off[:60]) + (" ..." if len(off) > 60 else ""))
    return mods


# ---------------------------------------------------------------- 3. Rigify
def check_rigify():
    import addon_utils
    names = [m.__name__ for m in addon_utils.modules()]
    cand = [n for n in names if n == "rigify" or n.endswith(".rigify")]
    if not cand:
        problem("Rigify is not installed in this Blender (it normally ships with Blender; "
                "on 4.2+ it can also be found under Preferences > Get Extensions).")
        return dict(available=False, enabled=False)
    mod = cand[0]
    loaded_default, loaded_state = False, False
    try:
        loaded_default, loaded_state = addon_utils.check(mod)
    except Exception:
        loaded_state = mod in bpy.context.preferences.addons.keys()
    say("Rigify module     : " + mod)
    say("Rigify available  : True")
    say("Rigify enabled    : " + str(bool(loaded_state)))
    if not loaded_state:
        say("  -> to enable: Edit > Preferences > Add-ons > search 'Rigify' > tick the box.")
        say("     (the character system can also enable it itself with addon_utils.enable)")
    has_op = hasattr(bpy.ops, "pose") and "rigify_generate" in dir(bpy.ops.pose)
    say("rigify_generate op: " + str(has_op))
    return dict(available=True, enabled=bool(loaded_state), module=mod)


# ---------------------------------------------------------------- 4. writable folder
def pick_output_dir():
    """First folder we can really write to: next to the .blend, then Blender's temp, then the system temp."""
    cands = []
    if bpy.data.filepath:
        cands.append(os.path.join(os.path.dirname(bpy.data.filepath), "charsys_out"))
    else:
        say("the current .blend is not saved yet (that is fine for this test)")
    here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
    if here and os.path.isdir(here):
        cands.append(os.path.join(here, "charsys_out"))
    cands.append(os.path.join(os.path.expanduser("~"), "charsys_out"))
    for t in (getattr(bpy.app, "tempdir", ""), tempfile.gettempdir()):
        if t:
            cands.append(os.path.join(t, "charsys_out"))
    for d in cands:
        try:
            os.makedirs(d, exist_ok=True)
            p = os.path.join(d, "_write_test.txt")
            with open(p, "w") as f:
                f.write("ok")
            os.remove(p)
            say("writable folder   : " + d)
            return d
        except Exception as e:
            say("  not writable: %s  (%s)" % (d, e))
    problem("No writable folder found.")
    return None


def check_blend_save(out_dir):
    """Can a .blend be written there? Saves a COPY (your open file and its path are untouched)."""
    if not out_dir:
        return False
    p = os.path.join(out_dir, "_save_test.blend")
    bpy.ops.wm.save_as_mainfile(filepath=p, copy=True, check_existing=False)
    ok = os.path.exists(p) and os.path.getsize(p) > 0
    say(".blend save test  : " + ("OK  (%d KB)" % (os.path.getsize(p) // 1024) if ok else "FAILED"))
    if ok:
        os.remove(p)
        for extra in (p + "1",):
            if os.path.exists(extra):
                os.remove(extra)
    else:
        problem("Could not save a .blend into " + out_dir)
    return ok


# ---------------------------------------------------------------- 5. test scene + preview render
def render_preview(out_dir, engines):
    if not out_dir:
        problem("Preview skipped: no writable folder.")
        return None
    import math
    scene = bpy.data.scenes.new("CHARSYS_DIAG")
    made = []

    def add(name, data):
        o = bpy.data.objects.new(name, data)
        scene.collection.objects.link(o)
        made.append(o)
        return o

    def mat(name, rgba):
        m = bpy.data.materials.new(name)
        m.diffuse_color = rgba
        if not m.node_tree:                      # older Blender: nodes are off until asked for
            try:
                m.use_nodes = True
            except Exception:
                pass
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Base Color"].default_value = rgba
        return m

    import bmesh
    me = bpy.data.meshes.new("diag_head")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.5)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    head = add("diag_head", me)
    head.location = (0, 0, 1.0)
    me.materials.append(mat("diag_skin", (0.93, 0.74, 0.62, 1)))
    me2 = bpy.data.meshes.new("diag_body")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me2)
    bm.free()
    body = add("diag_body", me2)
    body.scale = (0.8, 0.5, 0.9)
    body.location = (0, 0, 0.05)
    me2.materials.append(mat("diag_sweater", (0.23, 0.42, 0.85, 1)))
    me3 = bpy.data.meshes.new("diag_floor")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6.0)
    bm.to_mesh(me3)
    bm.free()
    floor = add("diag_floor", me3)
    floor.location = (0, 0, -0.4)
    me3.materials.append(mat("diag_floor", (0.1, 0.1, 0.12, 1)))
    ld = bpy.data.lights.new("diag_key", "AREA")
    ld.energy = 600
    ld.size = 3
    key = add("diag_key", ld)
    key.location = (2.5, -3.0, 3.5)
    key.rotation_euler = (math.radians(50), 0, math.radians(35))
    cd = bpy.data.cameras.new("diag_cam")
    cd.lens = 50
    cam = add("diag_cam", cd)
    cam.location = (0, -5.0, 1.0)
    cam.rotation_euler = (math.radians(88), 0, 0)
    scene.camera = cam
    world = bpy.data.worlds.new("diag_world")
    try:
        world.color = (0.05, 0.05, 0.06)
    except Exception:
        pass
    scene.world = world
    order = [e for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "BLENDER_WORKBENCH", "CYCLES") if e in engines]
    out = os.path.join(out_dir, "diagnostic_preview.png")
    scene.render.resolution_x, scene.render.resolution_y = 640, 360
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = out
    used = None
    for eng in order:
        try:
            scene.render.engine = eng
            if eng == "CYCLES":
                scene.cycles.samples = 16
            if os.path.exists(out):
                os.remove(out)
            bpy.ops.render.render(scene=scene.name, write_still=True)
            if os.path.exists(out) and os.path.getsize(out) > 0:
                used = eng
                break
            say("  %s: rendered but no image file" % eng)
        except Exception as e:
            say("  %s could not render here: %s" % (eng, e))
    if used:
        say("preview engine    : " + used)
        say("preview image     : %s  (%d KB)" % (out, os.path.getsize(out) // 1024))
    else:
        problem("No engine produced a preview image.")
    # clean up: nothing of the test stays in the file
    for o in made:
        data = o.data
        bpy.data.objects.remove(o)
        try:
            if data and data.users == 0:
                {"MESH": bpy.data.meshes, "LIGHT": bpy.data.lights, "CAMERA": bpy.data.cameras}[data.id_type].remove(data)
        except Exception:
            pass
    for m in [m for m in bpy.data.materials if m.name.startswith("diag_") and m.users == 0]:
        bpy.data.materials.remove(m)
    bpy.data.worlds.remove(world)
    bpy.data.scenes.remove(scene)
    return used


# ---------------------------------------------------------------- run
def main():
    say("CHARACTER SYSTEM DIAGNOSTIC")
    step("1. Blender version", check_version)
    engines = step("2a. Render engines", check_engines) or []
    step("2b. Add-ons", check_addons)
    step("3. Rigify", check_rigify)
    out_dir = step("4a. Writable folder", pick_output_dir)
    step("4b. Saving a .blend", lambda: check_blend_save(out_dir))
    step("5. Test scene + preview render", lambda: render_preview(out_dir, engines))
    say("")
    say("== RESULT")
    if PROBLEMS:
        say("%d problem(s):" % len(PROBLEMS))
        for p in PROBLEMS:
            say("  - " + p)
    else:
        say("All checks passed.")
    try:
        if out_dir:
            with open(os.path.join(out_dir, "diagnostic_report.txt"), "w", encoding="utf-8") as f:
                f.write("\n".join(LINES))
            print("report saved to " + os.path.join(out_dir, "diagnostic_report.txt"))
        txt = bpy.data.texts.get("DIAGNOSTIC_REPORT") or bpy.data.texts.new("DIAGNOSTIC_REPORT")
        txt.clear()
        txt.write("\n".join(LINES))
    except Exception as e:
        print("could not store the report:", e)


main()
