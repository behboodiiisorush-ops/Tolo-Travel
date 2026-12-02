"""
«در رو باز نکن» — cartoon POV horror short (the look of «واگن آخر» episode 1).

One small concrete shelter room, one candle on the floor.  We sit against the back wall; Daniel sits beside us.
On the left wall, written in blood: «در رو باز نکن».  Scratching behind the steel door, a child's voice, the door
shaking, Daniel's hand on the handle; at the end a new line has appeared under the writing, one knock, the candle
dies.  Every beat follows times.py (the user's recording, or estimates until it arrives).  Rendered on twos.

    ../cast/vendor/venv/bin/python scene.py --still 49,361        -> test/still_XXXX.png
    ../cast/vendor/venv/bin/python scene.py --render --range 1 800
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: F401,F403,E402
from captions import END, KEY_OF  # noqa: E402

random.seed(13)
N = int(END * FPS)


def at(key, k=0):
    return KEY_OF[key][k]


def yaw_to(d):
    return math.degrees(math.atan2(-d.x, d.y)) % 360


def look(pos, target):
    d = Vector(target) - pos
    return yaw_to(d), math.degrees(math.atan2(d.z, d.xy.length))


def lerp_yaw(a, b, u):
    return a + ((b - a + 180) % 360 - 180) * u


def win(t, a, b, ramp=0.4):
    return seg(t, a - ramp, a) * (1 - seg(t, b, b + ramp))


# ================================================================== story times
T_CANDLE = at("n1") - 1.4                     # the candle flickers on in the dark
T_SCRATCH1 = (at("n5") - 0.9, at("dan1", 1) + 0.6)
T_KID_LIGHT = (at("kid1") - 1.2, at("kid1", 1) + 0.4)
T_GRAB = at("n7") + 0.8                       # Daniel takes my hand
T_SCRATCH2 = (at("n8") - 0.6, at("n9", 1))
T_DAN_UP = at("n8") + 0.6                     # Daniel gets up, goes to the door...
T_DAN_BACK = at("n9")                         # ...and steps back, hand still on the handle
T_NEW_TEXT = at("n11") - 0.3                  # a new line under the writing
T_KNOCK = END - 1.6                           # one knock
T_OUT = END - 0.7                             # the candle dies

ROOM_X, ROOM_Y0, ROOM_Y1, ROOM_H = 2.0, -2.5, 2.5, 2.4
DOOR = Vector((0.0, ROOM_Y1, 0))
CAM_SIT = Vector((0.15, -1.95, 0.92))
DAN_SIT = Vector((0.95, -1.75, 0))
CANDLE = Vector((0.35, -0.75, 0))
WRITING = Vector((-1.97, 0.1, 1.45))


# ================================================================== the room
def writing_plane(name, img, loc, w, h):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(img)
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tex.outputs["Color"], dif.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(dif.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=(D(90), 0, D(-90)))
    o = bpy.context.object
    o.scale = (-w, h, 1)          # face the room, letters not mirrored
    bpy.ops.object.transform_apply(scale=True)   # show() keys scale (1,1,1), so bake the size in
    o.name = name
    o.data.materials.append(m)
    o.visible_shadow = False
    nol = bpy.data.collections.get("NoLine") or bpy.data.collections.new("NoLine")
    if nol.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(nol)
    for c in o.users_collection:
        c.objects.unlink(o)
    nol.objects.link(o)
    return o


def build_room(here):
    conc = toon("Shelter concrete", (0.5, 0.5, 0.47), 0.1)
    floor_m = toon("Shelter floor", (0.38, 0.37, 0.35), 0.08)
    box((0, 0, -0.05), (2 * ROOM_X + 0.4, ROOM_Y1 - ROOM_Y0 + 0.4, 0.1), floor_m, "Floor")
    box((0, 0, ROOM_H + 0.05), (2 * ROOM_X + 0.4, ROOM_Y1 - ROOM_Y0 + 0.4, 0.1), conc, "Ceiling")
    for sx in (-1, 1):
        box((sx * (ROOM_X + 0.1), 0, ROOM_H / 2), (0.2, ROOM_Y1 - ROOM_Y0 + 0.4, ROOM_H), conc, "Side wall")
    box((0, ROOM_Y0 - 0.1, ROOM_H / 2), (2 * ROOM_X + 0.4, 0.2, ROOM_H), conc, "Back wall")
    for (a, b) in ((-ROOM_X - 0.2, -0.55), (0.55, ROOM_X + 0.2)):
        box(((a + b) / 2, ROOM_Y1 + 0.1, ROOM_H / 2), (b - a, 0.2, ROOM_H), conc, "Front wall")
    box((0, ROOM_Y1 + 0.1, 2.2), (1.1, 0.2, 0.4), conc, "Door lintel")
    # stains and cracks
    stain = toon("Stain", (0.32, 0.3, 0.27), 0.05)
    for k in range(9):
        x = random.uniform(-1.6, 1.6)
        o = box((x, ROOM_Y0 + 0.005, random.uniform(0.4, 2.0)), (random.uniform(0.2, 0.6), 0.01, random.uniform(0.1, 0.5)),
                stain, "Stain")
    # the steel door: it shakes when something scratches it
    door = empty("Door pivot", (DOOR.x, DOOR.y + 0.05, 0))
    steel = toon("Steel door", (0.36, 0.39, 0.42), 0.12)
    parts = [box((0, DOOR.y + 0.05, 1.04), (1.1, 0.08, 1.92), steel, "Door", bevel=0.02)]
    for k in range(3):
        parts.append(box((0, DOOR.y - 0.0, 0.4 + 0.6 * k), (0.95, 0.03, 0.06), steel, "Door rib"))
    handle_m = toon("Handle", (0.65, 0.62, 0.55), 0.2)
    parts.append(box((-0.38, DOOR.y - 0.06, 1.0), (0.05, 0.06, 0.08), handle_m, "Handle base"))
    parts.append(box((-0.3, DOOR.y - 0.1, 1.0), (0.2, 0.03, 0.04), handle_m, "Handle lever"))
    scratch_m = toon("Scratches", (0.55, 0.55, 0.56), 0.15)
    for k in range(6):                                 # old scratch marks low on the inside
        o = box((-0.3 + 0.1 * k, DOOR.y - 0.02, 0.5 + 0.05 * (k % 2)), (0.012, 0.005, 0.35), scratch_m, "Scratch")
        o.rotation_euler = (0, D(8 - 3 * k), 0)
    for o in parts:
        parent_keep(o, door)
    door.rotation_mode = "XYZ"
    # light under the door (outside): a cold strip that flickers
    gap_m = glow_mat("Door gap light", (0.75, 0.85, 1.0), 0.0)
    gap = box((0, DOOR.y - 0.12, 0.004), (1.05, 0.26, 0.006), gap_m, "Door gap glow")
    box((0, DOOR.y + 0.3, 0.04), (1.2, 0.4, 0.06), gap_m, "Door gap glow outside")
    shadow = box((0, DOOR.y - 0.12, 0.008), (0.3, 0.27, 0.006), toon("Shadow", (0.0, 0.0, 0.0), 0.0), "Gap shadow")
    # props: blankets, empty bottles, a bucket, the candle
    blanket = toon("Blanket", (0.45, 0.2, 0.18), 0.1)
    box((0.6, -2.0, 0.06), (1.8, 0.9, 0.12), blanket, "Blanket", bevel=0.05)
    box((-1.3, -1.6, 0.08), (1.1, 1.6, 0.16), toon("Blanket 2", (0.25, 0.3, 0.42), 0.1), "Blanket 2", bevel=0.05)
    plastic = toon("Empty bottle", (0.75, 0.88, 0.95), 0.25)
    for k, (x, y, lie) in enumerate(((-0.4, -1.1, 1), (-0.2, -1.35, 0), (1.4, -1.0, 1), (1.6, -1.3, 0))):
        if lie:
            rod((x, y, 0.05), (x + 0.28, y + 0.08, 0.05), 0.045, plastic, "Bottle")
        else:
            rod((x, y, 0.0), (x, y, 0.3), 0.045, plastic, "Bottle")
    rod((1.6, 1.5, 0), (1.6, 1.5, 0.35), 0.18, toon("Bucket", (0.3, 0.35, 0.32), 0.1), "Bucket")
    wax = toon("Candle wax", (0.92, 0.88, 0.78), 0.3)
    rod(CANDLE, CANDLE + Vector((0, 0, 0.16)), 0.035, wax, "Candle")
    flame_m = glow_mat("Flame", (1.0, 0.65, 0.2), 0.0)
    flame = ball(CANDLE + Vector((0, 0, 0.2)), 0.025, flame_m, "Flame", scale=(1, 1, 2.0))
    bpy.ops.object.light_add(type="POINT", location=CANDLE + Vector((0, 0, 0.25)))
    light = no_cam(bpy.context.object)
    light.data.energy = 0
    light.data.color = (1.0, 0.62, 0.3)
    light.data.shadow_soft_size = 0.04
    # the writing on the left wall, and the new line that appears at the end
    tex = os.path.join(here, "textures")
    w1 = writing_plane("Wall writing", os.path.join(tex, "wall_writing.png"), WRITING, 2.6, 1.04)
    w2 = writing_plane("Wall writing full", os.path.join(tex, "wall_full.png"), WRITING + Vector((0, 0, -0.32)),
                       2.6, 1.69)
    return door, gap_m, shadow, flame, flame_m, light, (w1, w2)


def make_daniel():
    L = dict(skin=(0.88, 0.66, 0.5), top=(0.25, 0.3, 0.38), pants=(0.2, 0.22, 0.3), shoes=(0.85, 0.85, 0.85),
             hair=(0.08, 0.06, 0.05), iris=(0.3, 0.2, 0.1), lid=0.15, brow=1.2, cuff=(0.2, 0.24, 0.3))
    p = Person("Daniel", 0.95, 0.2, L)
    hair_cap(p, L["hair"], off=(0, -0.1, 0.16))
    hm = toon("Daniel hair", L["hair"])
    for dx in (-0.4, 0.05, 0.45):
        p.add(ball(p.head_c + Vector((dx * p.R, 0.5 * p.R, 0.65 * p.R)), 0.36 * p.R, hm, "fringe",
                   scale=(1.1, 0.8, 0.6)), p.p["head"])
    s = p.s
    p.add(ball((0, -0.12 * s, 0.86 * s + 0.58 * s), 0.17 * s, toon("Daniel top", L["top"]), "hood",
               scale=(1.4, 0.8, 0.7)), p.p["torso"])
    return p


def darken(k):
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "EMISSION" and any(x.type == "BSDF_TOON" for x in m.node_tree.nodes):
                    n.inputs["Strength"].default_value *= k


# ================================================================== build
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, N
    scene.frame_step = 2
    here = os.path.dirname(os.path.abspath(__file__))
    door, gap_m, shadow, flame, flame_m, light, new_line = build_room(here)
    dan = make_daniel()
    cam = make_camera(scene)
    cam.data.lens = 12
    arms = POVArms(cam)
    arms.reach = 1.1
    rnd = random.Random(5)
    shake = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) for _ in range(N + 3)]
    events = dict(candle=T_CANDLE, scratch1=T_SCRATCH1, kid_light=T_KID_LIGHT, grab=T_GRAB, scratch2=T_SCRATCH2,
                  dan_up=T_DAN_UP, new_text=T_NEW_TEXT, knock=T_KNOCK, out=T_OUT)

    for f in range(1, N + 1, 2):
        t = (f - 1) / FPS
        # ---------------- the candle (flickers; low and nervous when the door shakes; dies at the end)
        on = seg(t, T_CANDLE, T_CANDLE + 0.8) * (1 - seg(t, T_OUT, T_OUT + 0.15))
        fear = win(t, *T_SCRATCH2, 0.3) + 0.5 * win(t, *T_SCRATCH1, 0.3)
        flick = 0.82 + 0.12 * math.sin(t * 17.3) * math.sin(t * 5.1) + 0.06 * math.sin(t * 41) \
            - 0.35 * fear * (0.5 + 0.5 * math.sin(t * 29))
        light.data.energy = 11 * on * max(0.2, flick)
        light.data.keyframe_insert("energy", frame=f)
        flame_m.node_tree.nodes["Emission"].inputs["Strength"].default_value = 40 * on * max(0.3, flick)
        flame_m.node_tree.nodes["Emission"].inputs["Strength"].keyframe_insert("default_value", frame=f)
        flame.scale = (1, 1, 2.0 * max(0.3, flick)) if on > 0.05 else (0.001,) * 3
        flame.rotation_euler = (D(10 * fear * math.sin(t * 13)), D(8 * math.sin(t * 3)), 0)
        flame.keyframe_insert("scale", frame=f)
        flame.keyframe_insert("rotation_euler", frame=f)
        # ---------------- light under the door: on while the child speaks, a shadow passes, then out
        gl = win(t, *T_KID_LIGHT, 0.5) * (0.7 + 0.3 * math.sin(t * 9)) + 0.25 * win(t, *T_SCRATCH2, 0.4)
        gap_m.node_tree.nodes["Emission"].inputs["Strength"].default_value = 3.0 * gl
        gap_m.node_tree.nodes["Emission"].inputs["Strength"].keyframe_insert("default_value", frame=f)
        u = seg(t, T_KID_LIGHT[0] + 0.6, T_KID_LIGHT[1] - 0.4)
        shadow.location = (lerp(-0.6, 0.6, u), DOOR.y - 0.12, 0.008 if gl > 0.05 else -1)
        shadow.keyframe_insert("location", frame=f)
        # ---------------- the door shakes (scratching), a jolt at the knock
        sc1 = win(t, *T_SCRATCH1, 0.3)
        sc2 = win(t, *T_SCRATCH2, 0.3) * (0.5 + 0.5 * seg(t, T_SCRATCH2[0], T_SCRATCH2[1]))
        knock = max(0.0, 1 - abs(t - T_KNOCK) / 0.12)
        jit = 0.004 * sc1 * math.sin(t * 61) + 0.012 * sc2 * math.sin(t * 83) + 0.02 * knock
        door.location = (DOOR.x + 0.3 * jit, DOOR.y + 0.05 + jit, 0)
        door.rotation_euler = (0, 0, D(0.6 * sc2 * math.sin(t * 47)))
        door.keyframe_insert("location", frame=f)
        door.keyframe_insert("rotation_euler", frame=f)
        show([new_line[1]], f, t >= T_NEW_TEXT)
        show([new_line[0]], f, t < T_NEW_TEXT)

        # ---------------- Daniel: sits beside us; grabs my hand; gets up, hand on the handle; steps back
        if t < T_DAN_UP:
            grab = win(t, T_GRAB, at("dan2", 1) + 0.8, 0.4)
            dan.pose(f, t, DAN_SIT, facing=lerp_yaw(0, 105, max(win(t, at("dan1"), at("dan1", 1), 0.4), grab)),
                     sit=1, seat_h=0.18, lean=0, worry=lerp(1.4, 2.4, fear),
                     hug=0.4 * (1 - grab), crouch=0.1, look=(0, lerp(5, -10, grab)),
                     reach2=(lerp(10, 60, grab), lerp(0, 40, grab)) if grab > 0.01 else None)
        else:
            u = seg(t, T_DAN_UP, T_DAN_UP + 1.6)
            back = seg(t, T_DAN_BACK, T_DAN_BACK + 1.2)
            near = Vector((-0.25, DOOR.y - 0.75, 0))
            pos = DAN_SIT.lerp(near, u).lerp(near + Vector((0.1, -0.45, 0)), back)
            walking = 0.02 < u < 0.98
            dan.pose(f, t, pos, facing=yaw_to(near - DAN_SIT) if walking else 0, run=0.3 if walking else 0,
                     run_rate=1.1, lean=-4 + 8 * back, worry=2.4, crouch=0.15 + 0.2 * back,
                     look=(0, -5), reach=(lerp(10, 72, seg(t, T_DAN_UP + 1.2, T_DAN_UP + 1.9)), 5))

        # ---------------- the camera (my eyes): sitting on the floor
        pos = CAM_SIT.copy()
        writing = WRITING + Vector((0, 0, -0.05))
        door_c = Vector((0, DOOR.y, 1.0))
        dan_face = dan.p["root"].location + Vector((0, 0, 0.95 if t < T_DAN_UP else 1.55))
        tg = [(-1, at("n4") - 0.3, writing),
              (at("n4") - 0.3, at("n4", 1) + 0.2, Vector((0.9, -1.2, 0.5))),
              (at("n4", 1) + 0.2, at("dan1") - 0.1, door_c),
              (at("dan1") - 0.1, at("dan1", 1) + 0.2, dan_face),
              (at("dan1", 1) + 0.2, T_GRAB - 0.3, door_c + Vector((0, 0, -0.6))),
              (T_GRAB - 0.3, at("dan2", 1) + 0.4, dan_face),
              (at("dan2", 1) + 0.4, at("n10") - 0.2, door_c),
              (at("n10") - 0.2, at("n11", 1) + 0.6, writing + Vector((0, 0.1, -0.35))),
              (at("n11", 1) + 0.6, END + 2, door_c + Vector((0, 0, -0.3)))]
        yaw, pitch = 0.0, 0.0
        for j, (a, b, tgt) in enumerate(tg):
            k = 1.0 if j == 0 else win(t, a, b, 0.6)
            if k <= 0:
                continue
            y_, p_ = look(pos, tgt)
            yaw, pitch = lerp_yaw(yaw, y_, k), lerp(pitch, p_, k)
        # lens: slow creeping push-ins (wall, the child's voice, Daniel's «نه», the end)
        lens = 12 + 6 * win(t, at("n2"), at("n3", 1), 1.5) + 10 * win(t, at("kid1") - 0.8, at("kid1", 1) + 0.5, 1.2) \
            + 8 * win(t, at("dan2") - 0.3, at("dan2", 1) + 0.3, 0.3) + 9 * win(t, at("n11") - 0.2, at("n11", 1) + 0.5, 0.8) \
            + 10 * seg(t, at("n13"), END)
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
        breath = 0.006 * math.sin(t * 2.4 * (1 + 0.6 * fear))
        amp = 0.15 + 0.6 * sc2 + 0.25 * sc1 + 2.5 * knock
        sx_, sy_, sz_ = shake[f]
        cam.location = pos + Vector((0, 0, breath))
        cam.rotation_euler = (D(90 + pitch + sx_ * amp * 0.5), D(sy_ * amp * 0.3), D(yaw + sz_ * amp * 0.5))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        # ---------------- my hands: on my knees, the left one held by Daniel
        grab = win(t, T_GRAB, at("dan2", 1) + 0.8, 0.4) if t < T_DAN_UP else 0.0
        arms.set(f, "R", (0.26, -0.48, -0.5))
        arms.set(f, "L", (-0.26 + 0.38 * grab, -0.48 - 0.05 * grab, -0.5 - 0.1 * grab))

    darken(0.03)
    setup_render(scene, samples=int(os.environ.get("SAMPLES", "16")), res=(540, 960), sky=(0.0, 0.0, 0.0),
                 sky_strength=0.0)
    ls = scene.view_layers[0].freestyle_settings.linesets[0]
    ls.select_by_collection = True
    ls.collection = bpy.data.collections["NoLine"]
    ls.collection_negation = "EXCLUSIVE"
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    with open(os.path.join(here, "events.json"), "w") as fh:
        json.dump(events, fh, indent=1)
    scene.frame_set(1)
    return scene


if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "test"), exist_ok=True)
    run_cli(build(), "scene.blend")
