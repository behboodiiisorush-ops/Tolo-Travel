"""«آخرین تله‌کابین» — FILM-CABLECAR-01. Switzerland (a winter trip), the last gondola of the day, POV of «من».
Single source of times: captions, voices, lips, sound and the animation all read this file. Times are film seconds.
Story: the last cabin leaves the mountain station at dusk in the snow. Half way over the gorge it stops, the light
dies, the intercom only hisses, no signal. The roof clamp creaks — CRACK — the cabin drops and tilts, the door slides
open, Mahsa's phone falls out into the dark, Kian slides towards the gap and my hands catch him; Arin forces the door
shut. Long silence. The lights come back, the cabin rolls down to the valley station. Nobody is there: the booth is
dark, the clock says 18:47, the sign says the last ride was at 17:30. «پس کی کابین رو راه انداخت؟»"""

TITLE = "آخرین تله‌کابین"
FILM_END = 78.0

# (start, end, speaker, text)   speakers: me (POV), arin, mahsa, kian
LINES = [
    (1.0, 3.6, "arin", "آخرین کابینِ امروز! شانس آوردیم!"),
    (6.0, 9.6, "mahsa", "وای... نگاه کن! کلِ دره زیرِ پامونه!"),
    (9.6, 12.2, "kian", "من که پایینو نگاه نمی‌کنم..."),
    (12.6, 16.4, "arin", "کیان! ترسیدی؟ این که امن‌ترین وسیله‌ی دنیاست!"),
    (20.6, 22.6, "mahsa", "آیییی! چی شد؟!"),
    (23.4, 25.6, "arin", "وایساد! چرا وایساد؟!"),
    (30.3, 33.65, "arin", "الو؟! کسی صدامو می‌شنوه؟! الو؟!"),
    (35.0, 38.15, "me", "آنتن نداره... هیچی نداره!"),
    (38.2, 42.5, "kian", "صدا رو شنیدین؟ اون بالا... داره صدا میده!"),
    (45.0, 47.2, "mahsa", "گوشیم! گوشیم افتاد!"),
    (47.6, 49.4, "kian", "دارم می‌افتم! کمک!"),
    (49.6, 53.0, "arin", "گرفتمت! گرفتمت کیان!"),
    (53.1, 55.3, "kian", "آرین! ولم نکن!"),
    (55.4, 58.5, "arin", "مهسا! کمکم کن! زور ندارم!"),
    (58.6, 61.0, "mahsa", "نمی‌تونم... نمی‌تونم!"),
    (60.9, 63.9, "me", "آرین! دارم میام! ولش نکن!"),
    (68.8, 71.0, "mahsa", "آرین... کیان..."),
    (72.2, 74.6, "me", "حالا... حالا چیکار کنیم؟!"),
]
NAMES = {"me": "من", "arin": "آرین", "mahsa": "مهسا", "kian": "کیان"}

# ElevenLabs eleven_v3, language fa — the same voices as the earlier films (VOICES.md)
VOICE = {"me": ("Arash", "Mn0jJ3FC9Ijz7lQe8ELI"), "arin": ("amir", "4COD2AbGomb4Znu8FPyr"),
         "mahsa": ("Sara", "RBEKbcQ62sKk2tsmPsAU"), "kian": ("Danesh", "yPRQMUW8csecd8blHFfA")}
PROMPTS = [
    "[excited] آخرین کابینِ امروز! شانس آوردیم!",
    "[amazed] [breathless] وای... نگاه کن! کلِ دره زیرِ پامونه!",
    "[nervous laugh] من که پایینو نگاه نمی‌کنم...",
    "[teasing] کیان! ترسیدی؟ این که امن‌ترین وسیله‌ی دنیاست!",
    "[screams] آیییی! چی شد؟!",
    "[panicked] وایساد! چرا وایساد؟!",
    "[shouting] [desperate] الو؟! کسی صدامو می‌شنوه؟! الو؟!",
    "[breathless] [scared] آنتن نداره... هیچی نداره!",
    "[terrified] [whispers] صدا رو شنیدین؟ اون بالا... داره صدا میده!",
    "[screaming] گوشیم! گوشیم افتاد!",
    "[screaming] [panicked] دارم می‌افتم! کمک!",
    "[straining] [coughs] گرفتمت! گرفتمت کیان!",
    "[screaming] [terrified] آرین! ولم نکن!",
    "[coughing] [weak] [desperate] مهسا! کمکم کن! زور ندارم!",
    "[crying] [terrified] نمی‌تونم... نمی‌تونم!",
    "[shouting] [desperate] آرین! دارم میام! ولش نکن!",
    "[crying] [whispers] آرین... کیان...",
    "[breathless] [terrified] حالا... حالا چیکار کنیم؟!",
]

# ---------------------------------------------------------------- story events (film seconds)
DOORS_SHUT = (0.4, 2.2)    # the cabin doors slide shut in the mountain station
LEAVE = 3.2                # the cabin leaves the station (accelerates)
PYLON = 16.0               # passing over the pylon: rumble, the cabin rocks
GUST = 18.0                # a wind gust
STOP = 19.6                # the cabin stops dead and swings
LIGHTS_OFF = 20.3          # the cabin light flickers and dies
RED_ON = 21.2              # the red emergency light
DISPLAY = 26.0             # I look at the display: STÖRUNG
NOTRUF = 28.6              # Arin presses the intercom: only static
PHONE_UP = 33.4            # my phone: «Kein Netz»
PHONE_DOWN = 37.8
CREAK = 38.0               # the clamp above creaks (everyone looks up)
CRACK = 42.5               # CRACK: the cabin drops ~1.4 m and tilts towards the door side
DOOR_GAP = (42.7, 43.4)    # the door slides open a gap (0.32 m)
PHONE_DROP = 43.0          # Mahsa's phone leaves her hand, slides and falls out
PHONE_OUT = 44.2
# ---- v2 (the user, 19 Dec: «در کابین باز میشه ... ارین ک اصلا مریض ... اون دو نفر میوفتن ... تله کابین خاموش میشه»)
# everything before 46.8 s is the v1 film unchanged (its frames are reused)
COUGHS = [26.6, 35.6]      # Arin coughs off-screen (he is sick, with a fever)
LURCH = 46.55              # the second lurch (already in v1): the cabin rolls further towards the door side
DOORS_BANG = (46.9, 47.25) # both door leaves bang fully open
KIAN_OUT = (47.2, 48.2)    # Kian is thrown off the bench, slides across the floor and over the sill
HANG = 48.2                # Kian hangs outside, forearms on the sill
ARIN_DIVE = (47.6, 48.6)   # Arin throws himself down on his belly at the door and grabs Kian's wrists
ME_REACH = (57.5, 63.0)    # I crawl from the back of the cabin towards Arin's boots
SLIP = (62.2, 63.4)        # Arin (sick, no strength) is dragged over the sill
FALL = 63.4                # both fall into the gorge
POWER_OFF = 66.0           # all power dies: the red lamp, the display, the hum
TORCH = 67.6               # my phone torch
MOVE2 = 1000.0             # (v1: the cabin moved again; in v2 it never does)
LIGHTS_ON = 1000.0
ARRIVE = DOORS_OPEN = STEP_OUT = BOOTH = 1000.0
END_Q = "به نظرت الان باید چکار کنیم؟"
