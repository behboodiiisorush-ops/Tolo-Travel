"""Story beats of «۱۲ دقیقه» ep1 from the voice timing (the same formulas as film_t1.py; used by audio_t1 / post_t1)."""
from lines_t1 import T, E, END
T_GLASS = 0.5
T_ALARM = T("02_alert") - 0.5
T_CRACK = E("02_alert") - 1.6
T_BREAK = T_CRACK + 0.7
T_CLOCK = T_BREAK + 0.9
T_STAND = E("05_kazemi_run") - 0.6
CUT = 34.6
T_GRAB = T("08_arian_back") - 0.9
HITS = [E("08_arian_back") + 0.2, E("08_arian_back") + 1.5, E("08_arian_back") + 2.8]
T_LOCK = HITS[-1] + 0.45
T_DOOR = T_LOCK + 0.35
T_OUT = T_DOOR + 1.0
T_WAVE = T("09_me_wave") - 1.2
T_RING = T("13_kian_door") - 2.2
T_EAR = T("13_kian_door") - 0.7
T_EAR_OFF = E("14_me_coming") + 0.6
T_BACK = E("16_arian_go") + 0.3
T_BLACK = T_BACK + 4.4
