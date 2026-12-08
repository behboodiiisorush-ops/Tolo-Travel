"""Story beats derived from the voice timing (shared by scene_f.py, audio_f.py, post_f.py)."""
from lines_f import T, E, END
T_DOOR = T("14_bardia_go") + 1.6               # the attendant opens the cockpit door
T_ALARM = T("29_captain_empty") - 2.2           # the low-fuel alarm starts
T_FLICK = T("29_captain_empty") - 0.6           # cabin lights flicker
T_KNIFE_LAND = T("24_behrad_now") + 4.6
T_UP = T_KNIFE_LAND + 0.3                       # I stand up
T_PICK0 = T_UP + 2.3
T_PICK = T_PICK0 + 2.6                          # the knife leaves the floor
T_HOLD = T_PICK0 + 4.4
T_SITBACK = T("28_daniel_grab") + 4.2
T_CART0 = T("03_sara_hungry") - 0.6
T_CART1 = T("04_att_tea") - 0.3
T_BACK0 = E("05_daniel_two") + 0.4
T_BACK1 = T_BACK0 + 4.0
T_GRAB = T("10_bardia_nomove") + 1.6
T_BUP = T("10_bardia_nomove") - 1.0
T_DING = T("07_bardia_ny") + 11.2               # the seatbelt sign goes off
T_PUNCH = T("24_behrad_now") + 1.3
T_FLY = T_PUNCH + 0.15
T_KUP = T("12_bardia_door") + 1.5
T_TUP = T("18_teacher_fuel") - 1.6
T_TACKLE = T("28_daniel_grab") + 0.9
T_TURN = T("15_captain_ny") + 3.5               # the bank towards New York
T_DESCENT = T("29_captain_empty") - 1.0
T_BRACE = T("33_captain_brace")
T_IMPACT = END - 6.5                            # black: the impact
