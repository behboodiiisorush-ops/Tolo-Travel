"""Story beats of «شبِ مرز» without bpy (same formulas as scene.py) for el_mix.py."""
from captions import KEY_OF as T


def at(key, k=0):
    return T[key][k]


HELI_IN = at("r2") - 1.4
SEARCH_T = at("r2") - 0.3
SHOTS = [at("r5") - 1.8, at("r5") - 1.3, at("r5") - 0.75]
BREAK_T = at("n4") - 1.2
LIGHTS_OFF = at("r7", 1) + 0.3
BLINK0 = at("r7") + 0.4
CUT_T = at("r8") - 4.0 + 1.6
STOP_T = at("r8") - 0.4
EXIT0, EXIT1 = at("r8", 1) + 0.1, at("r8", 1) + 1.7
RUN1 = at("r9") - 1.2
BLACK_T = at("n6", 1) + 0.4
FLOOR_T = at("r4")
