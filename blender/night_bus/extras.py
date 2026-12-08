"""Props worn by the «اتوبوس شب» cast: Emma's red beanie, the fake cops' caps (no badge or emblem)."""
import bpy, math
from mathutils import Vector, Matrix
import props as P
import mpfb_tools as M


def _head(ch):
    rig = ch.rig
    b = rig.data.bones["head"]
    h = rig.matrix_world @ b.head_local
    t = rig.matrix_world @ b.tail_local
    return h, t


def _top_of_head(ch):
    """Top of the skull (body mesh) straight above the head bone, in rest pose; and the head bone head."""
    h, t = _head(ch)
    up = (t - h).normalized()
    pts, _ = M.rest_positions(ch.body)
    near = [p for p in pts if ((p - h) - up * (p - h).dot(up)).length < 0.05 and (p - h).dot(up) > 0]
    top = max(near, key=lambda p: (p - h).dot(up))
    return top, h


def beanie(ch, rgb=(0.75, 0.06, 0.06)):
    top, h = _top_of_head(ch)
    m = P.mat("Beanie", rgb, 0.9)
    r = 0.105
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(top.x, top.y + 0.012, top.z - r * 0.62), segments=24,
                                         ring_count=12)
    cap = bpy.context.object
    cap.name = ch.name + " beanie"
    cap.scale = (1.0, 1.08, 0.95)
    # cut the lower half away so it sits on the head like a knit cap
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in cap.data.vertices:
        v.select = v.co.z < -0.25 * r
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.delete(type="VERT")
    bpy.ops.object.mode_set(mode="OBJECT")
    cap.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    band = P.cyl((top.x, top.y + 0.012, top.z - r * 0.62 - 0.03), (top.x, top.y + 0.012, top.z - r * 0.62 + 0.01),
                 r * 1.04, m, ch.name + " beanie band", verts=28)
    for o in (cap, band):
        M.attach(o, ch.rig, "head")
        ch.objects.append(o) if hasattr(ch, "objects") and isinstance(ch.objects, list) else None
    return cap


def cop_cap(ch, rgb=(0.05, 0.06, 0.1)):
    top, h = _top_of_head(ch)
    m = P.mat("Cop cap", rgb, 0.6)
    vis = P.mat("Cop cap visor", (0.02, 0.02, 0.02), 0.2)
    z = top.z - 0.065
    crown = P.cyl((top.x, top.y + 0.01, z), (top.x, top.y + 0.01, z + 0.075), 0.115, m, ch.name + " cap", verts=28)
    crown.scale = (1.0, 1.1, 1.0)
    visor = P.box((top.x, top.y - 0.11, z + 0.005), (0.18, 0.08, 0.012), vis, ch.name + " cap visor")
    visor.rotation_euler = (math.radians(-12), 0, 0)
    for o in (crown, visor):
        M.attach(o, ch.rig, "head")
        ch.objects.append(o) if hasattr(ch, "objects") and isinstance(ch.objects, list) else None
    return crown
