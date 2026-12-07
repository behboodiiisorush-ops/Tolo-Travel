"""Story beats of part 2, from the voice timing (the same formulas as scene_f2.py; used by audio_f2.py and post_f2.py)."""
from lines_f2 import T, E, END
S_SLIDE = E("03_sara_alive") + 0.9           # I get up
T_DOOR_OUT = E("06_kaveh_ok") + 0.6          # I reach the door: the slide, the beach
CUT1 = T_DOOR_OUT + 2.2                      # blink -> the beach
CUT2 = E("19_sara_number") + 2.4             # blink -> night
T_LAMP = T("20_behrad_power") - 2.2          # the light on the hill comes on
T_RADIO = T("22_radio_welcome") - 1.4        # the radio crackles
T_BARDIA = E("22_radio_welcome") + 0.9       # I turn: Bardia at the water
T_BTURN = T_BARDIA + 3.0                     # ...he turns and looks at me
T_BLACK = T_BARDIA + 6.2                     # black
T_INFL = T("04_att_jump") - 1.2              # the slide inflates
T_REVEAL = T("11_sara_asphalt") - 2.0        # Sara brushes the sand off the asphalt
CUTS = [CUT1, CUT2]
