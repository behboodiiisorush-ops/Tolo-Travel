"""«مدرسه‌ی گروگان‌ها» قسمت ۲ «تماس» — REALISTIC version (the user, 2026-12-05: «قسمت دو رو اینجوری بساز», like the
realistic Blender test): the same blocking, camera and timing as scene2.py, but realistic people (hs_real.py:
MakeHuman SSS skin, real hair, knit balaclavas), realistic materials on the whole set (plaster, wood planks, glass,
metal, car paint, chalkboard — with grime), a real daylight sky (Poly Haven HDRI) and filmic (AgX) Cycles light.
    ../../cast/bpy.sh scene2r.py --still 40,100,...   -> test/r_XXXX.png
    ../../cast/bpy.sh scene2r.py --save               -> s2r.blend (render2r.py renders it)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "scene2.py")).read()
src = src.replace('HERE = os.path.dirname(os.path.abspath(__file__))\nEP1', f'HERE = {HERE!r}\nEP1', 1)
src = src.replace('HERE = os.path.dirname(os.path.abspath(__file__))       #', f'HERE = {HERE!r}       #', 1)
src = src.replace("# ------------------------------------------------------------------ the cast (as ep1 ended)\n",
                  "# ------------------------------------------------------------------ the cast (as ep1 ended)\n"
                  "cast.STYLE = None\nimport hs_real as HC\n", 1)
src = src.replace('sc.view_settings.view_transform = "Standard"', 'sc.view_settings.view_transform = "AgX"')
src = src.replace("sc.view_settings.exposure = -0.35", "sc.view_settings.exposure = float(os.environ.get('EXPO', '0.0'))")
src = src.replace('os.environ.get("SAMPLES", "16")', 'os.environ.get("SAMPLES", "32")')
src = src.replace('"test", f"s_{f:04d}.png"', '"test", f"r_{f:04d}.png"')
src = src.replace('os.path.join(HERE, "s2.blend")', 'os.path.join(HERE, "s2r.blend")')
src = src.replace('\nargs = sys.argv\nif "--still" in args:', '\nexec(open(os.path.join(HERE, "realify.py")).read())\nargs = sys.argv\nif "--still" in args:', 1)
assert "import hs_real as HC" in src and "realify.py" in src and "s2r.blend" in src
exec(compile(src, "scene2_real", "exec"))
