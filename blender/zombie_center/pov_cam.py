"""POV camera — the series is filmed only through Arin's eyes (style law, PROJECT_STATE §0b, 30 Nov 2026).

    import pov_cam
    cam = pov_cam.build(sc, arin, F0, F1)        # replaces every other camera of the scene

The camera sits just in front of his eyes and follows his head (sampled every `step` frames, smoothed so head
jitter from the mocap does not shake the picture), looking where his face points; 'up' follows his crown, so when
he lies down the horizon tilts like a real head. His own head never shows (camera ahead of the eyes, short clip).
Optional `look(f) -> Vector` bends the view toward a target (e.g. the phone in his hands) with weight `look_w`.
"""
import bpy, math
from mathutils import Vector, Matrix


def _eyes(ch, dg):
    e = ch.parts["Eyes"][0]
    me = e.evaluated_get(dg).to_mesh()
    c = sum((e.matrix_world @ v.co for v in me.vertices), Vector()) / len(me.vertices)
    e.evaluated_get(dg).to_mesh_clear()
    return c


def _smooth(vals, k):
    out = []
    for i in range(len(vals)):
        w = vals[max(0, i - k): i + k + 1]
        out.append(sum(w, Vector()) / len(w))
    return out


def _smoothstep(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(sc, ch, f0, f1, step=2, ahead=0.09, smooth=3, lens=22, look=None, look_w=0.0, name="CAM_POV_Arin",
          gaze=None, turn=12, up_world=0.85, keep=None, max_turn=None):
    """gaze: [(frame, target), ...] — from that frame on he looks at target (Vector, callable f->Vector, or None = where
    his face points); each change is a head turn of `turn` frames (eased). up_world blends 'up' toward world Z so a
    lying head does not roll the picture fully sideways."""
    rig = ch.rig
    frames = list(range(f0, f1 + 1, step))
    if frames[-1] != f1:
        frames.append(f1)
    own = {ch.body} | {o for k, v in ch.parts.items() if isinstance(v, list) for o in v}
    pos, fwd, up, face = [], [], [], []
    for f in frames:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        hb = rig.pose.bones["head"]
        h0 = rig.matrix_world @ hb.head
        h1 = rig.matrix_world @ hb.tail
        e = _eyes(ch, dg)
        d = (e - h0)
        crown = (h1 - h0).normalized()
        d = (d - crown * d.dot(crown)).normalized()          # face direction, square to the neck
        fd = d.copy()
        if gaze:
            def gdir(tg):
                if tg is None:
                    return d
                if tg == "ahead":                     # crawling / running: eyes on the way ahead, a little down
                    h = Vector((d.x, d.y, 0)).normalized()
                    return (h - Vector((0, 0, 0.27))).normalized()
                v = tg(f) if callable(tg) else Vector(tg)
                for _ in range(14):                   # his own body must not block the look: lift the aim until clear
                    dd = (v - e).normalized()
                    o0 = e + fd * ahead + dd * 0.03
                    hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, o0, dd, distance=max(0.0, (v - o0).length - 0.18))   # (hands at the target do not count)
                    if not hit or ob is None or ob.original not in own:
                        break
                    v = v + Vector((0, 0, 0.05))
                return (v - e).normalized()
            ks = [k for k in gaze if k[0] <= f] or [gaze[0]]
            cur = ks[-1]
            dc = gdir(cur[1])
            if len(ks) > 1:
                dp = gdir(ks[-2][1]); tw = cur[2] if len(cur) > 2 else turn
                dc = dp.lerp(dc, _smoothstep((f - cur[0]) / tw)).normalized()
            if max_turn is not None:                  # eyes alone cannot turn far from where the face points
                ang = dc.angle(fd) if dc.length > 0 else 0.0
                if ang > math.radians(max_turn):
                    dc = fd.slerp(dc, math.radians(max_turn) / ang) if hasattr(fd, "slerp") else fd.lerp(dc, math.radians(max_turn) / ang).normalized()
            d = dc
        if look is not None and look_w > 0:
            t = look(f)
            if t is not None:
                d = d.lerp((t - e).normalized(), look_w).normalized()
        pos.append(e); fwd.append(d); face.append(fd); up.append(crown.lerp(Vector((0, 0, 1)), up_world).normalized())
    pos, fwd, up, face = _smooth(pos, smooth), _smooth(fwd, smooth), _smooth(up, smooth), _smooth(face, smooth)

    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36; cd.clip_start = 0.08   # his own cheek/arm closer than 8 cm never shows
    cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam)
    cam.rotation_mode = "QUATERNION"
    q_prev = None
    for f, p, d, u, fd in zip(frames, pos, fwd, up, face):
        d = d.normalized(); u = (u - d * u.dot(d)).normalized()
        x = d.cross(u).normalized()
        m = Matrix((x, u, -d)).transposed()                  # camera looks down −Z with +Y up
        cam.location = p + fd.normalized() * ahead + d * 0.02     # in front of the FACE (eyes turn, skull stays)
        q = m.to_quaternion()
        if q_prev is not None and q.dot(q_prev) < 0:         # keep the sign continuous, or the in-between frames spin round
            q.negate()
        q_prev = q.copy()
        cam.rotation_quaternion = q
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    for fc in (cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []):
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"
    keep = keep or []
    olds = {m.camera.name: m.camera for m in sc.timeline_markers if m.camera}
    sc.timeline_markers.clear()                              # one eye, no cuts inside a scene
    sc.camera = cam
    if keep:                                                 # e.g. a memory flash: keeps its own camera
        sc.timeline_markers.new("POV", frame=f0).camera = cam
        for a, b, cname in keep:
            sc.timeline_markers.new(cname, frame=a).camera = olds[cname]
            sc.timeline_markers.new("POV_back", frame=b + 1).camera = cam
    return cam


def hide_head(ch):
    """His own hair/eyes/brows/lashes/teeth never reach the camera (they still cast shadows)."""
    for k in ("Hair", "Eyes", "Eyebrows", "Eyelashes", "Teeth", "Tongue"):
        for o in ch.parts.get(k, []):
            o.visible_camera = False
    for o in bpy.data.objects:                       # strand hair curves parented to his head bone
        if o.parent == ch.rig and o.parent_bone == "head":
            o.visible_camera = False


def hook(sc, ch, out, f0=None, f1=None, **kw):
    """Scene scripts call this right before their render modes. With ZC_POV=1 every camera of the scene is replaced
    by Arin's eyes and frames go to <out>_pov. ZC_POVTEST=N renders every Nth frame at 480x270 (EEVEE) and exits."""
    import os, sys
    if os.environ.get("ZC_POV") != "1":
        return out
    f0 = sc.frame_start if f0 is None else f0
    f1 = sc.frame_end if f1 is None else f1
    build(sc, ch, f0, f1, **kw)
    hide_head(ch)
    out = out.rstrip("/") + "_pov"; os.makedirs(out, exist_ok=True)
    if os.environ.get("ZC_PICK"):                       # which object is at these pixels of the POV view?
        for f in [int(x) for x in os.environ["ZC_PICK"].split(",")]:
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera
            fr = [cam.matrix_world @ p for p in cam.data.view_frame(scene=sc)]
            tl, tr, br, bl = fr[3], fr[0], fr[1], fr[2]
            for u, v in ((0.25, 0.25), (0.5, 0.5), (0.75, 0.5), (0.5, 0.8), (0.9, 0.5)):
                p = tl.lerp(tr, u).lerp(bl.lerp(br, u), v); o = cam.matrix_world.translation; dd = (p - o).normalized()
                hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, o + dd * 0.08, dd, distance=50)
                print("PICK", f, (u, v), ob.name if hit else None, round((loc - o).length, 2) if hit else None)
        sys.exit(0)
    n = int(os.environ.get("ZC_POVTEST", "0"))
    if n:
        sc.render.engine = "BLENDER_EEVEE"
        sc.eevee.taa_render_samples = 6
        sc.render.resolution_x, sc.render.resolution_y = 480, 270
        a = int(os.environ.get("PREV_START", f0)); b = int(os.environ.get("PREV_END", f1))
        for f in range(a, b + 1, n):
            sc.frame_set(f)
            sc.render.filepath = os.path.join(out, f"povt_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
        sys.exit(0)
    return out
