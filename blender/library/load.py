"""Load a saved character from the library into the open scene.

    import sys; sys.path.insert(0, "blender/library")
    import load
    objs = load.load("sheet/hero")                 # characters/sheet/hero.blend -> collection CHAR_hero
    objs = load.load("realistic/arian", location=(1, 0, 0))
    load.available()                               # ["cartoon/arian", ...]

Textures are linked (relative) from blender/cast/vendor — run blender/cast/setup.sh once per machine
(the environment's setup script already does it in every new chat).
"""
import os
import glob
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "characters")


def available():
    return sorted(os.path.relpath(p, LIB)[:-6] for p in glob.glob(os.path.join(LIB, "*", "*.blend")))


def load(name, location=None, link=False):
    """Append (or link) the character's collection; returns its objects. The rig is the ARMATURE among them."""
    path = os.path.join(LIB, name + ".blend")
    if not os.path.exists(path):
        raise FileNotFoundError(f"{name}: not in the library ({path}); see INDEX.md")
    with bpy.data.libraries.load(path, link=link) as (src, dst):
        dst.collections = [c for c in src.collections if c.startswith("CHAR_")]
    objs = []
    for col in dst.collections:
        if col is None:
            continue
        bpy.context.scene.collection.children.link(col)
        objs += list(col.all_objects)
    if location is not None:
        for o in objs:
            if o.parent is None:
                o.location = location
    return objs
