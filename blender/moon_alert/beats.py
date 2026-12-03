"""Story beats of «به ماه نگاه نکن» (seconds), shared by scene.py (Blender) and make_tv.py (the TV picture)."""
from captions import END, KEY_OF  # noqa: F401


def at(key, k=0):
    return KEY_OF[key][k]


T_GLITCH = 0.3                                   # the cartoon tears into static...
T_ALERT1 = at("tv1") - 0.08                      # ...and the red alert (the beep)
T_ALERT2 = at("tv2") - 0.25
T_LAMP = at("n2") + 0.5                          # I switch the lamp off
T_ALERT3 = at("tv3") - 0.25
T_KNOCKS = [at("st1") - 2.0, at("st1") - 1.55, at("st1") - 1.1]
T_FEET = (at("st1") - 2.2, at("n4") + 1.4)       # two shadows in the light under the front door
T_HANDLE = (at("st2") + 0.7, at("st2", 1) + 0.6)  # the handle goes down, slowly, and up again
T_REMOTE = at("n4") + 0.45                       # click: the TV goes black...
T_TV_ON = at("tv4") - 0.7                        # ...and switches itself back on (static, then the alert)
T_CURTAIN = (at("n4") + 1.6, at("tv4") + 1.0)    # behind our back the curtains open
T_TURN = at("n5") + 0.2                          # we turn to the window
T_EYE = at("n6") - 1.4                           # the moon opens its eye


def tv_state(t):
    """which picture is on the screen at time t"""
    if t < T_GLITCH:
        return "cartoon"
    if t < T_ALERT1:
        return "static"
    if t < T_ALERT2 - 0.12:
        return "alert1"
    if t < T_ALERT2:
        return "static"
    if t < T_ALERT3 - 0.12:
        return "alert2"
    if t < T_ALERT3:
        return "static"
    if t < T_REMOTE:
        return "alert3"
    if t < T_TV_ON:
        return "off"
    if t < T_TV_ON + 0.6:
        return "static"
    return "alert4"
