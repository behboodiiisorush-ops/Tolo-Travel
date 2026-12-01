"""Every beat of «آخرین تماس», derived from the line times (times.py), so new voice lengths move everything.
Pure Python (no bpy): used by scene.py and the sound mix.

Coordinates: train frame (see sets.py).  Car 3 = y 0..18.  Me: seat row 4 (y 6.2), left window seat x -1.07.
"""
import math

from mathutils import Euler, Vector

import times as TM
from times import CAPTIONS, END, SHOT, at  # noqa: F401

D = math.radians


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def seg(t, a, b):
    return smooth((t - a) / max(1e-6, b - a))


def lerp(a, b, u):
    return a + (b - a) * u


def vlerp(a, b, u):
    return Vector(a).lerp(Vector(b), u)


EYE_STAND, EYE_SIT = 1.68, 1.28
MY_SEAT = Vector((-1.07, 6.2))
BOY_SEAT = Vector((0.62, 10.4))
WOMAN_SEAT = Vector((1.07, 8.3))
OLD_SEAT = Vector((-0.62, 13.55))
FALL_SPOT = Vector((0.0, 2.3))
HP_SPOT = Vector((0.28, 1.6))
MONITOR4 = Vector((-0.78, -21.25, 1.70))
MONITOR5 = Vector((0.0, -21.25, 1.70))
DOUBLE_AT = Vector((0.1, -18.95))

# ------------------------------------------------------------------ scene 1: platform, train arrives, I board
LOOK_UP = 3.2                       # I lift my eyes from the message
ARRIVE = at("a1", 1) + 1.6          # the train stands
CLOCK13 = ARRIVE + 0.6
DOORS_OPEN = (ARRIVE + 1.0, ARRIVE + 2.0)
WALK0 = at("m1", 1) + 0.4
IN_CAR = WALK0 + 3.0                # stepped through the side door
SIT0 = IN_CAR + 2.6                 # at the row, sitting down
SIT1 = SIT0 + 1.0
DOORS_CLOSE = (SIT0 - 0.8, SIT0 + 0.2)
DEPART = SIT1 + 1.5

# ------------------------------------------------------------------ scene 2: riding
WINDOW0, WINDOW1 = at("m2") - 3.5, at("m2", 1) + 3.0
WATCH_GLINT = (WINDOW1 + 0.5, WINDOW1 + 3.0)

# ------------------------------------------------------------------ scene 3: the masked man
DOOR_OPEN = at("x1") - 1.3
MASK_STOP = at("x1") + 1.6          # he stands in the aisle at y 12.2
WOMAN_DOWN = at("x1") + 0.5
OLD_DOWN = at("x1") + 0.9
BOY_UP = at("x1", 1) + 0.2
BOY_RUN0 = BOY_UP + 1.2
SHOT1 = at("x2", 1) + 0.35
DROP = SHOT1 + 0.25
APPROACH = (at("x3") - 4.6, at("x3") - 0.9)
RISE = at("x3", 1) + 0.4
STOOD = RISE + 2.4

# ------------------------------------------------------------------ scene 4: the video, the watch
PHONE0 = at("x5", 1) + 0.4
VIDEO0 = PHONE0 + 0.7
PHONE1 = at("x6") + 0.2
WATCH0, WATCH1 = at("x6") + 1.0, at("x7") - 0.4

# ------------------------------------------------------------------ scene 5: blackout
FLICKER0 = at("x7", 1) + 0.6
LIGHTS_OFF = at("x7", 1) + 1.5
LIGHTS_ON = at("x8", 1) + 1.2
TO_HP = (at("m5", 1) + 0.3, at("m5", 1) + 3.6)
CROUCH = (TO_HP[1], TO_HP[1] + 2.6)

# ------------------------------------------------------------------ scene 6: through car 4 to the staff room
WALK_BACK0 = CROUCH[1] + 0.4
REAR_DOOR = WALK_BACK0 + 3.0        # doors y 0 open
CAR4_MID = REAR_DOOR + 8.0
STAFF_DOOR = CAR4_MID + 7.5         # I push the staff door
IN_STAFF = STAFF_DOOR + 2.5
AT_MON = IN_STAFF + 2.0
FEED_HEAD = at("m6") - 2.4          # the me on monitor 4 lifts his head
# ------------------------------------------------------------------ scene 7: the double
DOUBLE_IN = at("x9") - 5.0          # he stands behind me (I do not see him)
FEED5 = at("x9") - 4.5              # monitor 5 shows the staff-room camera
GLANCE5 = FEED5 + 0.8
TURN = (at("x9", 1) + 0.5, at("x9", 1) + 1.9)
MASK_HAND = (TURN[1] + 1.2, TURN[1] + 2.6)
MASK_T = TURN[1] + 2.4              # the mask comes off
ALARM = at("x13", 1) + 1.1
BRAKE = ALARM + 1.0
VANISH = ALARM + 2.7
STOP = ALARM + 8.0
FEED_START = IN_STAFF - 3.0          # the monitor feeds (feeds/monitorN) are rendered from here to FEED_END
FEED_END = VANISH + 0.5
# ------------------------------------------------------------------ scene 8: police
RUN0, RUN1 = VANISH + 0.8, VANISH + 9.5
TORCHES = RUN1 + 1.0
SIDE_OPEN = at("o1") - 2.6
OFF1_IN = (at("o1") - 2.3, at("o1") - 0.3)
OFF2_IN = (at("o1") + 0.4, at("m10", 1) + 1.0)
HANDS_UP2 = (at("o1") + 0.1, at("m10") + 0.6)
POINT = (at("m10") + 2.6, at("m10", 1) + 0.4)
# ------------------------------------------------------------------ scene 9: the last call
RING = at("x14") - 8.0
PHONE_UP = RING + 1.4
ANSWER = at("x14") - 2.6
TO_EAR = (ANSWER + 0.3, ANSWER + 1.2)


# ======================================================== train motion
def train_y(t):
    """Train position along y while arriving (0 = standing at the platform)."""
    a0, a1 = 0.6, ARRIVE
    if t >= a1:
        return 0.0
    u = max(0.0, (t - a0) / (a1 - a0))
    return -95.0 * (1 - u) ** 2


def travelled(t):
    """Metres since departure (the world outside moves, the train object stays)."""
    if t < DEPART:
        return 0.0
    v, a = 22.0, 0.9
    ta = v / a
    s = 0.0
    t_ = t - DEPART
    te = min(t_, BRAKE - DEPART)
    s = 0.5 * a * te * te if te < ta else 0.5 * a * ta * ta + v * (te - ta)
    if t > BRAKE:
        vb = min(v, a * (BRAKE - DEPART))
        db = vb / max(0.1, STOP - BRAKE)
        tb = min(t - BRAKE, STOP - BRAKE)
        s += vb * tb - 0.5 * db * tb * tb
    return s


def platform_shift(t):
    return travelled(t)


def speed(t):
    return (travelled(t + 0.05) - travelled(t - 0.05)) / 0.1


def side_door_open(t):
    if t < DOORS_CLOSE[0]:
        return seg(t, *DOORS_OPEN)
    if t < SIDE_OPEN:
        return 1 - seg(t, *DOORS_CLOSE)
    return seg(t, SIDE_OPEN, SIDE_OPEN + 1.2)


def door_front_open(t):
    return seg(t, DOOR_OPEN, DOOR_OPEN + 0.35) * (1 - seg(t, LIGHTS_ON - 0.4, LIGHTS_ON))


def door_rear_open(t):
    return max(seg(t, REAR_DOOR - 0.8, REAR_DOOR) * (1 - seg(t, CAR4_MID, CAR4_MID + 1.0)),
               seg(t, RUN0 + 3.0, RUN0 + 3.6) * (1 - seg(t, RUN1 + 1.5, RUN1 + 2.5)))


def staff_door_open(t):
    return max(0.12, seg(t, STAFF_DOOR - 0.3, STAFF_DOOR + 0.8))


# ======================================================== lights
def car3_light(t):
    if t < FLICKER0:
        v = 1.0
    elif t < LIGHTS_OFF:
        v = 1.0 if int(t * 17) % 3 else 0.05
    elif t < LIGHTS_ON:
        v = 0.0
    elif t < LIGHTS_ON + 0.4:
        v = 1.0 if int(t * 20) % 2 else 0.2
    else:
        v = 1.0
    if t >= ALARM:
        v *= 0.32 + (0.1 if int(t * 2) % 2 else 0.0) * (t < STOP)
    return v


def other_light(t):
    v = 1.0
    if LIGHTS_OFF <= t < LIGHTS_ON:
        v = 0.0
    if t >= ALARM:
        v = 0.3
    return v


def red_light(t):
    if t < ALARM:
        return 0.0
    return 1.0 if int((t - ALARM) * 2.2) % 2 == 0 else 0.05


def staff_light(t):
    return 0.0 if t >= ALARM else 1.0


def exposure(t):
    if t < 0.6:
        return -10 + 10.4 * seg(t, 0.0, 0.6)
    if t >= SHOT:
        return -10.0
    return 0.4


# ======================================================== my camera
def camera_keys():
    """Waypoints (t, pos, yaw, pitch, flag) — flag 'stop' = no velocity through this key."""
    K = []

    def k(t, x, y, z, yaw, pitch, flag=""):
        K.append((t, Vector((x, y, z)), yaw, pitch, flag))

    # 1. platform: looking at the phone, then up at the train coming from the right (-Y) and the clock
    k(0.0, -3.4, 4.65, EYE_STAND - 0.02, 95, -38, "stop")
    k(LOOK_UP, -3.4, 4.65, EYE_STAND, 95, -36, "stop")
    k(LOOK_UP + 1.4, -3.4, 4.65, EYE_STAND, 150, 0)
    k(ARRIVE - 3.0, -3.4, 4.65, EYE_STAND, 120, 2)
    k(ARRIVE - 0.4, -3.35, 4.65, EYE_STAND, 75, 4, "stop")
    k(CLOCK13 + 0.2, -3.35, 4.65, EYE_STAND, 30, 14, "stop")        # the clock turns 02:13
    k(at("m1") - 0.2, -3.35, 4.65, EYE_STAND, 75, -30, "stop")      # one more look at the message
    k(WALK0, -3.35, 4.65, EYE_STAND, -85, -4, "stop")
    k(WALK0 + 1.6, -2.1, 4.65, EYE_STAND, -90, -6)
    k(IN_CAR, -0.4, 4.7, EYE_STAND, -40, -6)
    k(IN_CAR + 1.4, -0.3, 5.7, EYE_STAND, 0, -8)
    k(SIT0, -0.45, 6.45, EYE_STAND, 40, -14, "stop")
    k(SIT1, MY_SEAT.x + 0.02, MY_SEAT.y + 0.02, EYE_SIT, 0, -4, "stop")
    # 2. riding: forward, the reflection in the window, the watch
    k(WINDOW0 - 1.0, MY_SEAT.x, MY_SEAT.y, EYE_SIT, 6, -2, "stop")
    k(WINDOW0, MY_SEAT.x, MY_SEAT.y, EYE_SIT, 78, 0, "stop")
    k(WINDOW1, MY_SEAT.x - 0.02, MY_SEAT.y, EYE_SIT, 82, -2, "stop")
    k(WATCH_GLINT[0], MY_SEAT.x, MY_SEAT.y, EYE_SIT, 20, -50, "stop")
    k(WATCH_GLINT[1], MY_SEAT.x, MY_SEAT.y, EYE_SIT, 18, -48, "stop")
    k(WATCH_GLINT[1] + 1.2, MY_SEAT.x, MY_SEAT.y, EYE_SIT, -12, -6)
    k(DOOR_OPEN - 4.0, MY_SEAT.x, MY_SEAT.y, EYE_SIT, -4, -4, "stop")
    # 3. the door bangs open
    k(DOOR_OPEN + 0.3, MY_SEAT.x + 0.05, MY_SEAT.y + 0.03, EYE_SIT + 0.04, 8, 0, "stop")
    k(at("x1", 1), MY_SEAT.x + 0.05, MY_SEAT.y, EYE_SIT + 0.02, 6, -1, "stop")
    k(BOY_RUN0 + 0.4, MY_SEAT.x + 0.05, MY_SEAT.y, EYE_SIT, -30, -3)            # he runs past me
    k(SHOT1 - 0.1, MY_SEAT.x + 0.08, MY_SEAT.y, EYE_SIT, -150, -6, "stop")
    k(SHOT1 + 0.25, MY_SEAT.x + 0.08, MY_SEAT.y, EYE_SIT, -165, -12, "stop")
    k(DROP + 0.9, -0.6, 6.75, 0.55, -25, -4, "stop")                           # down at the end of my row
    k(APPROACH[0], -0.6, 6.75, 0.53, -15, 0, "stop")
    k(APPROACH[1], -0.6, 6.75, 0.53, -8, 8, "stop")                            # his boots coming
    k(at("x3", 1), -0.6, 6.75, 0.55, -6, 34, "stop")                           # up the gun to the mask
    k(RISE + 1.0, -0.6, 6.68, 1.1, -10, 14)
    k(STOOD, -0.38, 6.6, EYE_STAND, 4, 0, "stop")
    # 4. face to face
    k(at("m3"), -0.38, 6.6, EYE_STAND, 6, -1, "stop")
    k(PHONE0 + 0.4, -0.38, 6.6, EYE_STAND - 0.02, 4, -6, "stop")
    k(at("m4"), -0.38, 6.6, EYE_STAND - 0.03, 3, -8, "stop")
    k(PHONE1 + 0.3, -0.38, 6.6, EYE_STAND, 6, -2, "stop")
    k(WATCH0, -0.38, 6.6, EYE_STAND - 0.04, 12, -36, "stop")
    k(WATCH1, -0.38, 6.6, EYE_STAND - 0.04, 10, -35, "stop")
    k(at("x7"), -0.38, 6.6, EYE_STAND, 6, 0, "stop")
    # 5. blackout and after
    k(LIGHTS_OFF, -0.38, 6.6, EYE_STAND, 4, 2, "stop")
    k(LIGHTS_ON + 0.3, -0.38, 6.6, EYE_STAND, 6, 0, "stop")
    k(LIGHTS_ON + 1.1, -0.36, 6.6, EYE_STAND, 55, 0)
    k(LIGHTS_ON + 2.0, -0.35, 6.6, EYE_STAND, -40, -2)
    k(TO_HP[0], -0.3, 6.5, EYE_STAND, -170, -14, "stop")
    k(TO_HP[1], 0.05, 2.8, EYE_STAND, -178, -30)
    k(CROUCH[0] + 0.8, 0.12, 2.45, 0.95, -176, -62, "stop")
    k(CROUCH[1] - 0.6, 0.12, 2.45, 0.95, -178, -60, "stop")
    k(CROUCH[1], 0.08, 2.5, EYE_STAND, 180, -6, "stop")
    # 6. back through car 4 to the staff room
    k(WALK_BACK0, 0.08, 2.5, EYE_STAND, 180, -4, "stop")
    k(REAR_DOOR, 0.0, 0.6, EYE_STAND, 180, 0)
    k(REAR_DOOR + 2.0, 0.0, -1.8, EYE_STAND, 182, 0)
    k(CAR4_MID - 1.0, 0.0, -8.5, EYE_STAND, 150, -2)
    k(CAR4_MID + 0.6, 0.02, -9.6, EYE_STAND, 215, -2, "stop")
    k(CAR4_MID + 2.0, 0.02, -10.4, EYE_STAND, 180, 0)
    k(STAFF_DOOR - 0.6, 0.0, -17.3, EYE_STAND, 180, -2, "stop")
    k(STAFF_DOOR + 0.6, 0.0, -17.5, EYE_STAND, 180, 0, "stop")
    k(IN_STAFF, 0.0, -19.4, EYE_STAND, 180, 0)
    k(AT_MON, -0.2, -19.9, EYE_STAND, 176, -4, "stop")
    k(FEED_HEAD - 3.0, -0.45, -20.2, EYE_STAND - 0.03, 166, -4, "stop")
    k(at("m6"), -0.55, -20.35, EYE_STAND - 0.05, 163, -4, "stop")
    k(GLANCE5 - 0.4, -0.55, -20.35, EYE_STAND - 0.05, 164, -4, "stop")
    k(GLANCE5 + 0.6, -0.45, -20.35, EYE_STAND - 0.04, 178, -4, "stop")
    # 7. turn round: the double
    k(TURN[0], -0.45, -20.35, EYE_STAND - 0.04, 178, -3, "stop")
    k(TURN[1], -0.45, -20.5, EYE_STAND, 352, 0, "stop")
    k(at("x10"), -0.45, -20.5, EYE_STAND, 356, 1, "stop")
    k(at("x12"), -0.45, -20.45, EYE_STAND, 358, 0, "stop")
    k(ALARM, -0.45, -20.45, EYE_STAND, 356, 0, "stop")
    k(VANISH + 0.5, -0.42, -20.4, EYE_STAND, 362, 1, "stop")
    # 8. run back to car 3, police
    k(RUN0, -0.4, -20.3, EYE_STAND, 360, 0, "stop")
    k(RUN0 + 1.0, 0.0, -18.6, EYE_STAND, 360, 0)
    k(RUN0 + 4.5, 0.0, -9.0, EYE_STAND, 360, -2)
    k(RUN0 + 7.0, 0.0, 0.4, EYE_STAND, 360, 0)
    k(RUN1, -0.1, 6.4, EYE_STAND, 365, -4, "stop")
    k(TORCHES + 1.0, -0.1, 6.4, EYE_STAND, 430, 0, "stop")                     # torches outside, left windows
    k(SIDE_OPEN, -0.1, 6.4, EYE_STAND, 470, 0, "stop")
    k(at("o1"), -0.1, 6.4, EYE_STAND, 500, -2, "stop")                       # he comes in at the side door
    k(POINT[0], -0.1, 6.4, EYE_STAND, 530, -6, "stop")                       # pointing at the rear door
    k(at("o2"), -0.1, 6.4, EYE_STAND, 535, -10, "stop")
    k(at("m11"), -0.1, 6.4, EYE_STAND, 510, -4, "stop")
    k(at("o3"), -0.1, 6.4, EYE_STAND, 500, -2, "stop")
    # 9. the call
    k(PHONE_UP, -0.1, 6.4, EYE_STAND - 0.02, 500, -26, "stop")
    k(ANSWER, -0.1, 6.4, EYE_STAND - 0.02, 500, -24, "stop")
    k(TO_EAR[1], -0.1, 6.4, EYE_STAND, 494, -4, "stop")
    k(at("x15", 1), -0.1, 6.4, EYE_STAND, 498, -2, "stop")
    k(SHOT, -0.1, 6.4, EYE_STAND, 500, -1, "stop")
    k(END, -0.1, 6.4, EYE_STAND, 500, -1, "stop")
    K.sort(key=lambda r: r[0])
    return K


def body_yaw(t, cam_base):
    """My body turns after my head, never more than 60 degrees apart."""
    yaw_now = cam_base(t)[1]
    acc = 0.0
    for k in range(6):
        acc += cam_base(t - 0.08 * k)[1]
    lag = acc / 6
    d = max(-60.0, min(60.0, yaw_now - lag))
    return yaw_now - d


def shake(t, v):
    """(shake amplitude in degrees, vertical bob in metres)."""
    amp = 0.05
    bob = 0.0
    if v > 0.25:
        bob = 0.018 * math.sin(t * 2 * math.pi * (1.7 + 0.3 * min(3.0, v))) * min(1.0, v)
        amp += 0.1 * min(1.0, v / 2.5)
    s = speed(t)
    amp += 0.06 * min(1.0, s / 20)
    for st_, a, d in ((SHOT1, 2.2, 0.4), (DOOR_OPEN, 0.8, 0.3), (SHOT, 3.0, 0.2), (DROP, 1.6, 0.6),
                      (BRAKE, 0.0, 0.0)):
        if st_ <= t < st_ + d:
            amp += a * (1 - (t - st_) / d)
    if BRAKE <= t < STOP:
        amp += 0.9 * (1 - seg(t, STOP - 1.5, STOP))
    if ARRIVE - 2 <= t < ARRIVE + 0.3:
        amp += 0.15
    return amp, bob


def focus(t):
    """(focus distance, f-stop)."""
    if PHONE0 + 0.2 <= t < PHONE1 + 0.3:
        return 0.47, 2.2
    if WATCH0 - 0.2 <= t < WATCH1 + 0.2 or WATCH_GLINT[0] <= t < WATCH_GLINT[1]:
        return 0.42, 2.0
    if APPROACH[1] <= t < LIGHTS_OFF:
        return 1.15, 4.0                     # face to face: he is sharp
    if t < WALK0 - 0.4 and (t < LOOK_UP or at("m1") - 0.2 <= t):
        return 0.4, 2.2
    if PHONE_UP <= t < ANSWER + 0.4:
        return 0.38, 2.2
    if AT_MON <= t < TURN[0]:
        return 0.9, 2.8
    if TURN[1] <= t < VANISH:
        return 1.5, 2.8
    return 2.5, 4.0


# ======================================================== my body and hands
def my_modes():
    """(t0, t1, clip, kw) for my body.  kw: moving=True places the clip under the camera each frame."""
    M = []
    M.append((0.0, WALK0, "breathing_idle", dict(loop=True)))
    M.append((WALK0, SIT0, "walking_3", dict(moving=True, speed=1.05)))
    M.append((SIT0, DROP, "sitting_idle", dict(at=((MY_SEAT.x, MY_SEAT.y - 0.12, 0), 0), loop=True)))
    M.append((DROP, RISE, "pushing", dict(at=((-0.6, 6.45, 0), 0), speed=0.04)))
    M.append((RISE, STOOD, "pushing", dict(at=((-0.6, 6.45, 0), 0), src_from=1.6)))
    M.append((STOOD, TO_HP[0], "breathing_idle", dict(loop=True)))
    M.append((TO_HP[0], CROUCH[0], "walking_3", dict(moving=True)))
    M.append((CROUCH[0], CROUCH[1] - 0.2, "kneeling_idle", dict(loop=True)))
    M.append((CROUCH[1] - 0.2, WALK_BACK0, "breathing_idle", dict(loop=True)))
    M.append((WALK_BACK0, AT_MON, "walking_3", dict(moving=True)))
    M.append((AT_MON, RUN0, "breathing_idle", dict(loop=True)))
    M.append((RUN0, RUN1, "walking_3", dict(moving=True, speed=2.0)))
    M.append((RUN1, END, "breathing_idle", dict(loop=True)))
    for i, (t0, t1, c, kw) in enumerate(M):
        if c in ("breathing_idle", "walking_3", "kneeling_idle") and "at" not in kw and not kw.get("moving"):
            M[i] = (t0, t1, c, dict(kw, moving=False))
    return M


def my_hand(side, t):
    """(IK weight, (right, forward, up) relative to the camera)."""
    if side == "r":
        # phone at the start
        w = 1 - seg(t, WALK0 - 0.6, WALK0 + 0.2)
        if w > 0:
            return w, (0.04, 0.34, -0.1)
        # hands up (scene 4 and 8)
        wu = seg(t, RISE + 1.6, STOOD) * (1 - seg(t, PHONE0 - 0.3, PHONE0 + 0.4))
        wu2 = seg(t, HANDS_UP2[0], HANDS_UP2[0] + 0.5) * (1 - seg(t, HANDS_UP2[1], HANDS_UP2[1] + 0.5))
        if max(wu, wu2) > 0:
            return max(wu, wu2), (0.2, 0.36, -0.01)
        # pointing at the rear door
        wp = seg(t, POINT[0], POINT[0] + 0.4) * (1 - seg(t, POINT[1], POINT[1] + 0.5))
        if wp > 0:
            return wp, (0.22, 0.55, -0.04)
        # the phone rings
        wr = seg(t, RING + 0.6, PHONE_UP)
        if wr > 0:
            ear = seg(t, *TO_EAR)
            near = (0.03, 0.36, -0.03)
            earp = (0.16, 0.05, -0.02)
            return wr, tuple(lerp(a, b, ear) for a, b in zip(near, earp))
        return 0.0, (0.25, 0.3, -0.4)
    # left hand: hands up, the watch
    wu = seg(t, RISE + 1.6, STOOD) * (1 - seg(t, PHONE0 - 0.3, PHONE0 + 0.4))
    wu2 = seg(t, HANDS_UP2[0], HANDS_UP2[0] + 0.5) * (1 - seg(t, HANDS_UP2[1], HANDS_UP2[1] + 0.5))
    if max(wu, wu2) > 0:
        return max(wu, wu2), (-0.2, 0.36, -0.01)
    ww = seg(t, WATCH0 - 0.6, WATCH0) * (1 - seg(t, WATCH1, WATCH1 + 0.5))
    if ww > 0:
        return ww, (-0.03, 0.42, -0.06)
    wg = seg(t, WATCH_GLINT[0] - 0.4, WATCH_GLINT[0]) * (1 - seg(t, WATCH_GLINT[1], WATCH_GLINT[1] + 0.4))
    if wg > 0:
        return wg, (0.0, 0.34, -0.12)
    wd = seg(t, STAFF_DOOR - 0.8, STAFF_DOOR - 0.3) * (1 - seg(t, STAFF_DOOR + 0.6, STAFF_DOOR + 1.1))
    if wd > 0:
        return wd, (-0.12, 0.55, -0.15)
    return 0.0, (-0.25, 0.3, -0.4)


def my_phone_visible(t):
    return t < WALK0 + 0.1 or t >= RING + 0.6


def my_phone_screen(t):
    if t < CLOCK13:
        return "msg"
    if t < WALK0 + 0.3:
        return "lock"
    if t < ANSWER:
        return "ring"
    return "talk"


# ======================================================== the masked man / the double
def masked_visible(t):
    return (DOOR_OPEN + 0.1 <= t < LIGHTS_OFF + 0.6) or (DOUBLE_IN <= t < VANISH)


def masked_modes():
    M = []
    M.append((DOOR_OPEN, MASK_STOP, "pistol_walk",
              dict(in_place=True, loop=True, speed=1.0,
                   place=lambda j: (Vector((0.05, lerp(17.4, 12.2, smooth(j / 24 / (MASK_STOP - DOOR_OPEN))), 0)), 180))))
    M.append((MASK_STOP, APPROACH[0], "pistol_walk", dict(in_place=True, speed=0.02, offset=(0.05, 12.2, 0), facing=180)))
    M.append((APPROACH[0], APPROACH[1], "pistol_walk",
              dict(in_place=True, loop=True, speed=0.8,
                   place=lambda j: (Vector((lerp(0.05, -0.18, smooth(j / 24 / (APPROACH[1] - APPROACH[0]))),
                                            lerp(12.2, 7.7, smooth(j / 24 / (APPROACH[1] - APPROACH[0]))), 0)), 182))))
    M.append((APPROACH[1], LIGHTS_OFF + 0.7, "breathing_idle", dict(in_place=True, loop=True, offset=(-0.18, 7.7, 0),
                                                                     facing=182)))
    M.append((DOUBLE_IN, END, "breathing_idle",
              dict(in_place=True, loop=True,
                   place=lambda j: (Vector((DOUBLE_AT.x, DOUBLE_AT.y + double_back(DOUBLE_IN + j / 24), 0)), 180))))
    return M


def double_back(t):
    """He steps back one pace in every red flash after the alarm."""
    if t < ALARM:
        return 0.0
    n = int((t - ALARM) * 2.2)
    return min(3, (n + 1) // 2) * 0.35


def his_phone(t, eye, yaw):
    """(weight, world position of his phone)."""
    w = seg(t, PHONE0 - 0.5, PHONE0 + 0.2) * (1 - seg(t, PHONE1, PHONE1 + 0.6))
    f = Vector((-math.sin(D(yaw)), math.cos(D(yaw)), 0))
    p = eye + f * 0.47 + Vector((0, 0, -0.05))
    if w < 1:
        rest = Vector((-0.4, 7.2, 1.0))
        p = rest.lerp(p, w)
    return w, p


def his_phone_screen(t):
    return "video" if VIDEO0 <= t < PHONE1 + 0.2 else "off"


def his_aim(t, eye):
    """(weight, world target of his right hand): the gun points at my head / the boy."""
    if t < LIGHTS_OFF + 0.8 and t >= MASK_STOP - 0.3:
        w = 0.85
        if t < APPROACH[0]:
            tgt = Vector((0.0, 3.0, 1.2)) if BOY_RUN0 <= t < SHOT1 + 0.5 else Vector((0.0, 9.0, 1.3))
            return w, Vector((0.05, 11.75, 1.42)).lerp(tgt, 0.06)
        if t < STOOD:
            return w, Vector((-0.35, 7.05, 1.0))
        return w * (1 - 0.6 * seg(t, PHONE0 - 0.3, PHONE0 + 0.3) * (1 - seg(t, PHONE1, PHONE1 + 0.6))), \
            Vector((-0.28, 7.3, 1.36))      # gun at my chest, not in the lens: his face stays visible
    if MASK_HAND[0] - 0.3 <= t < MASK_HAND[1] + 0.4 and t >= DOUBLE_IN:
        u = seg(t, MASK_HAND[0], MASK_T) * (1 - seg(t, MASK_T + 0.1, MASK_HAND[1] + 0.4))
        top = Vector((DOUBLE_AT.x - 0.05, DOUBLE_AT.y - 0.05, 1.86 + 0.12 * seg(t, MASK_T - 0.25, MASK_T + 0.2)))
        return u, top
    return 0.0, Vector((0, 0, 1))


def masked_look(t, eye):
    if t < STOOD and t >= BOY_RUN0 - 0.3 and t < SHOT1 + 1.0:
        return Vector((0.0, 3.0, 1.0))
    return eye


# ======================================================== the reflection
def mirror_visible(t):
    return WINDOW0 - 0.6 <= t < WINDOW1 + 0.6


def mirror_modes():
    # sits outside the window, mirrored (scene.py sets scale.x = -1), looking back at me
    return [(0.0, END, "sitting_idle", dict(in_place=True, loop=True, offset=(-1.87, MY_SEAT.y - 0.12, 0), facing=0))]


def mirror_look(t, eye):
    return Vector((eye.x, eye.y, eye.z)) + Vector((0.0, 0.0, 0.0))


# ======================================================== passengers
def boy_visible(t):
    return t < LIGHTS_ON - 0.3


def boy_modes():
    def run_place(j):
        u = (j / 24) / (SHOT1 - BOY_RUN0)
        if u < 0.12:
            p = vlerp((BOY_SEAT.x - 0.2, BOY_SEAT.y), (0.0, BOY_SEAT.y - 0.4), u / 0.12)
        else:
            p = vlerp((0.0, BOY_SEAT.y - 0.4), (FALL_SPOT.x, FALL_SPOT.y + 0.3), (u - 0.12) / 0.88)
        return Vector((p.x, p.y, 0)), lerp(90, 180, min(1.0, u / 0.14))

    return [(0.0, BOY_UP, "sitting_idle", dict(in_place=True, loop=True, offset=(BOY_SEAT.x, BOY_SEAT.y - 0.12, 0),
                                                 facing=0)),
            (BOY_UP, BOY_RUN0, "sit_to_stand", dict(in_place=True, offset=(BOY_SEAT.x, BOY_SEAT.y - 0.12, 0), facing=20,
                                                    speed=2.0)),
            (BOY_RUN0, SHOT1, "walking_3", dict(in_place=True, loop=True, speed=2.6, place=run_place)),
            (SHOT1, SHOT1 + 3.0, "zombie_death", dict(in_place=True, offset=(FALL_SPOT.x, FALL_SPOT.y, 0), facing=180)),
            (SHOT1 + 3.0, LIGHTS_ON, "zombie_death", dict(in_place=True, offset=(FALL_SPOT.x, FALL_SPOT.y, 0),
                                                          facing=180, src_from=2.95, speed=0.001))]


def boy_look(t, eye):
    if t < at("x1"):
        return Vector((BOY_SEAT.x, BOY_SEAT.y + 3, 1.0))
    if t < BOY_RUN0:
        return Vector((0.05, 12.5, 1.6))
    return Vector((0.0, -3.0, 1.3))


def headphones(t):
    """(location, rotation) of the headphones once they fall off the boy, None before."""
    if t < SHOT1 + 0.35 or t >= RUN0 + 3.0:
        return None
    u = seg(t, SHOT1 + 0.35, SHOT1 + 1.2)
    p = Vector((0.0, 2.1, 1.3)).lerp(Vector((HP_SPOT.x, HP_SPOT.y, 0.012)), u)
    p.z += 0.25 * math.sin(math.pi * u)
    return p, (D(90) * (1 - u), 0, D(40 * u))


def woman_visible(t):
    return t < WALK_BACK0 + 6.0


def woman_modes():
    return [(0.0, WOMAN_DOWN, "sitting_idle", dict(in_place=True, loop=True,
                                                    offset=(WOMAN_SEAT.x, WOMAN_SEAT.y - 0.12, 0), facing=0)),
            (WOMAN_DOWN, END, "kneeling_idle", dict(in_place=True, loop=True, offset=(0.82, WOMAN_SEAT.y + 0.52, 0),
                                                    facing=-60))]


def woman_look(t, eye):
    if t < at("x1") - 0.6:
        return Vector((WOMAN_SEAT.x - 1.5, WOMAN_SEAT.y + 3, 1.2))
    if t < SHOT1 + 1.0:
        return Vector((0.05, 12.5, 1.4))
    return Vector((0.6, WOMAN_SEAT.y + 1.0, 0.0))


def woman_scream(t):
    return seg(t, at("x1") + 0.3, at("x1") + 0.5) * (1 - seg(t, at("x1") + 1.6, at("x1") + 2.2)) + \
        seg(t, SHOT1, SHOT1 + 0.1) * (1 - seg(t, SHOT1 + 1.2, SHOT1 + 1.8))


def old_visible(t):
    return t < WALK_BACK0 + 6.0


def old_modes():
    return [(0.0, OLD_DOWN, "sitting_idle", dict(in_place=True, loop=True, offset=(OLD_SEAT.x, OLD_SEAT.y - 0.12, 0),
                                                  facing=0)),
            (OLD_DOWN, END, "kneeling_idle", dict(in_place=True, loop=True, offset=(-0.75, OLD_SEAT.y + 0.5, 0),
                                                  facing=60))]


def old_look(t, eye):
    if t < at("x1"):
        return Vector((OLD_SEAT.x, OLD_SEAT.y + 0.6, 0.9))
    return Vector((0.05, 14.5, 1.0))


def newspaper(t):
    held = Vector((OLD_SEAT.x, OLD_SEAT.y + 0.38, 0.98))
    floor = Vector((OLD_SEAT.x + 0.3, OLD_SEAT.y + 0.6, 0.01))
    u = seg(t, OLD_DOWN - 0.2, OLD_DOWN + 0.5)
    p = held.lerp(floor, u)
    p.z += 0.15 * math.sin(math.pi * u)
    return p, (D(70 * (1 - u)), D(25 * u), D(30 * u))


def off1_visible(t):
    return t >= OFF1_IN[0] - 0.4


def off2_visible(t):
    return t >= OFF2_IN[0] - 0.4


def _door_path(j, t0, t1, a, b, fac):
    u = smooth((j / 24) / (t1 - t0))
    return Vector((lerp(a[0], b[0], u), lerp(a[1], b[1], u), 0)), fac


OFF1_STAND = (-0.75, 4.75)
OFF2_PATH = ((-2.4, 4.4), (-0.6, 4.4), (0.15, 2.7))


def off1_modes():
    fac = math.degrees(math.atan2(-(-0.1 - OFF1_STAND[0]), 6.4 - OFF1_STAND[1]))
    return [(OFF1_IN[0], OFF1_IN[1], "pistol_walk",
             dict(in_place=True, loop=True, place=lambda j: _door_path(j, *OFF1_IN, (-2.5, 4.75), OFF1_STAND, -80))),
            (OFF1_IN[1], END, "pistol_walk", dict(in_place=True, speed=0.02, offset=(OFF1_STAND[0], OFF1_STAND[1], 0),
                                                  facing=fac))]


def off2_modes():
    t0, t1 = OFF2_IN
    tm = lerp(t0, t1, 0.45)
    return [(t0, tm, "walking_3", dict(in_place=True, loop=True,
                                       place=lambda j: _door_path(j, t0, tm, OFF2_PATH[0], OFF2_PATH[1], -90))),
            (tm, t1, "walking_3", dict(in_place=True, loop=True,
                                       place=lambda j: _door_path(j, tm, t1, OFF2_PATH[1], OFF2_PATH[2], 175))),
            (t1, END, "looking_around", dict(in_place=True, loop=True, offset=(OFF2_PATH[2][0], OFF2_PATH[2][1], 0),
                                             facing=175))]


def off1_look(t, eye):
    return eye


def off2_look(t, eye):
    if t < at("o2", 1):
        return Vector((0.1, 1.6, 0.0))
    return eye


def torch_target(name, t, eye):
    if name == "Officer1":
        return eye + Vector((0, 0, -0.1))
    if t < at("o2", 1) + 0.5:
        return Vector((0.2 + 0.4 * math.sin(t * 1.3), 1.8, 0.0))
    return eye + Vector((0, 0, -0.4))


def my_body_hidden(t):
    """On the floor and crouching the camera sits inside my own body: hide it there."""
    return DROP - 0.05 <= t < STOOD - 0.8 or CROUCH[0] - 0.5 <= t < CROUCH[1] + 0.1
