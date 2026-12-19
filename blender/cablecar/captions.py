"""«آخرین تله‌کابین» — FILM-CABLECAR-01. Switzerland (a winter trip), the last gondola of the day, POV of «من».
Single source of times: captions, voices, lips, sound and the animation all read this file. Times are film seconds.
Story: the last cabin leaves the mountain station at dusk in the snow. Half way over the gorge it stops, the light
dies, the intercom only hisses, no signal. The roof clamp creaks — CRACK — the cabin drops and tilts, the door slides
open, Mahsa's phone falls out into the dark, Kian slides towards the gap and my hands catch him; Arin forces the door
shut. Long silence. The lights come back, the cabin rolls down to the valley station. Nobody is there: the booth is
dark, the clock says 18:47, the sign says the last ride was at 17:30. «پس کی کابین رو راه انداخت؟»"""

TITLE = "آخرین تله‌کابین"
FILM_END = 99.0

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
    (49.6, 52.2, "me", "کیان! دستمو بگیر! ولت نمی‌کنم!"),
    (52.6, 55.3, "arin", "درو ببند! زود باش... هُل بده!"),
    (57.2, 61.2, "mahsa", "می‌خوام برم خونه... خواهش می‌کنم..."),
    (61.35, 64.95, "arin", "آروم باش... الان درستش می‌کنن... حتماً یکی دیده."),
    (65.2, 67.8, "kian", "اگه دوباره سُر بخوره چی؟"),
    (69.4, 71.8, "arin", "راه افتاد! داره راه میفته!"),
    (79.0, 81.6, "me", "ایستگاه رو ببین! داریم می‌رسیم..."),
    (89.0, 91.9, "mahsa", "رسیدیم... رسیدیم..."),
    (92.0, 94.75, "arin", "صبر کن... اینجا که هیچ‌کس نیست..."),
    (95.0, 97.95, "kian", "پس... کی کابینو راه انداخت؟"),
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
    "[shouting] [desperate] کیان! دستمو بگیر! ولت نمی‌کنم!",
    "[straining] [shouting] درو ببند! زود باش... هُل بده!",
    "[crying] [whispers] می‌خوام برم خونه... خواهش می‌کنم...",
    "[shaky] [softly] آروم باش... الان درستش می‌کنن... حتماً یکی دیده.",
    "[whispers] [scared] اگه دوباره سُر بخوره چی؟",
    "[gasps] [relieved] راه افتاد! داره راه میفته!",
    "[breathless] [hopeful] ایستگاه رو ببین! داریم می‌رسیم...",
    "[crying] [relieved] رسیدیم... رسیدیم...",
    "[confused] [whispers] صبر کن... اینجا که هیچ‌کس نیست...",
    "[scared] [whispers] پس... کی کابینو راه انداخت؟",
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
KIAN_SLIDE = 46.8          # Kian slides off the bench towards the gap
GRAB = 49.3                # my hands catch his wrist and jacket
ARIN_DOOR = (51.4, 55.6)   # Arin forces the door shut
DOOR_SHUT2 = 55.4
PULL_BACK = 55.6           # Kian is pulled back in
LIGHTS_ON = 68.2           # the light comes back, the display says BETRIEB
MOVE2 = 68.8               # the cabin moves again
ARRIVE = 85.0              # into the valley station
DOORS_OPEN = 87.0
STEP_OUT = 88.0            # we step out onto the platform
BOOTH = 91.2               # I look at the dark booth: nobody; the clock 18:47
END_Q = "به نظرت کی کابین رو راه انداخت؟"
