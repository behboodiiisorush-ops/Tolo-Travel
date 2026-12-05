"""Lines of «پناهگاه ۷ — صدای مامان» (vertical POV short), straight on from episode 6: night, the bus on the road
away from the big shelter; Mom stayed behind, turning.  Voices: ElevenLabs (the user asked for it for this episode).
Times come from times.py (layout.py: from the generated clips in voices/clips, or estimated from the text)."""

LINES = [
    ("radio1", "Radio", "لنا... برگرد.\nمن خوب شدم... مامان منتظرته."),
    ("lena1", "Lena", "مامانه!\nداداش، صدای مامانه!"),
    ("n1", "Me", "از وقتی از پناهگاه بزرگ فرار کرده بودیم...\nهیچ‌کس نخوابیده بود."),
    ("resc1", "Rescuer", "اون مامانت نیست، دخترم.\nاونا صدای آدما رو ضبط می‌کنن..."),
    ("resc2", "Rescuer", "که بچه‌ها خودشون پاشن برگردن."),
    ("me1", "Me", "تو از کجا می‌دونی؟"),
    ("n2", "Me", "آستینش رو زد بالا. روی مچش جای یه دستبندِ سفید بود...\nبا شماره‌ی یک."),
    ("resc3", "Rescuer", "من اولین بچه‌ای بودم\nکه از اونجا فرار کرد."),
    ("radio2", "Radio", "شماره‌ی چهل‌وهفت...\nمامانت داره صدات می‌کنه."),
    ("n3", "Me", "یهو موتور خاموش شد...\nفقط یکی از چراغا روشن موند."),
    ("resc4", "Rescuer", "تکون نخورید.\nاز نور می‌ترسن."),
    ("n4", "Me", "از تاریکی اومدن...\nده‌تا... بیست‌تا."),
    ("lena2", "Lena", "داداش...\nاونی که جلوئه..."),
    ("n5", "Me", "روی مچش...\nیه دستبندِ آبیِ پاره بود."),
    ("n6", "Me", "جلوی بقیه وایستاد...\nو هلشون داد عقب."),
    ("lena3", "Lena", "مامان...؟"),
    ("n7", "Me", "یه لحظه به ما نگاه کرد...\nبعد برگشت توی تاریکی."),
    ("resc5", "Rescuer", "روشن شد!\nمحکم بشینید!"),
    ("lena4", "Lena", "هنوز یادشه...\nما کی هستیم."),
]
NARRATION_KEYS = {k for k, who, _ in LINES if who == "Me" and k.startswith("n")}

TIMES, TAIL, END_AT = {}, 3.0, None
try:
    from times import TIMES  # noqa: F401
    from times import END_AT  # noqa: F401
except ImportError:
    pass

_st = [TIMES.get(k, (0, 0))[0] for k, _, _ in LINES] + [1e9]
CAPTIONS = [(TIMES.get(k, (0, 0))[0], min(TIMES.get(k, (0, 0))[1] + 0.8, _st[n + 1] - 0.25), who, text)
            for n, (k, who, text) in enumerate(LINES)]
NARRATION = {TIMES[k][0] for k in NARRATION_KEYS if k in TIMES}
KEY_OF = {k: TIMES.get(k, (0, 0)) for k, _, _ in LINES}
TITLE = "پناهگاه ۷ — صدای مامان"
QUESTION = "اگه اون موجود مامان بود...\nبهش نزدیک می‌شدی؟"
OPTIONS = ("آره، بغلش می‌کردم", "نه، از دور نگاهش می‌کردم")
END = END_AT or (max([e for s, e in TIMES.values()], default=80.0) + TAIL)
CARD_SECONDS = 8
NOTIFS = []

# Voices v2 (user-approved 5 Dec 2026): ElevenLabs eleven_v4, Tehrani accent, used as heard.
# Me = "amir" 4COD2AbGomb4Znu8FPyr · Lena = "Sara" RBEKbcQ62sKk2tsmPsAU [childlike voice] · Mom/Radio = "Sara" [warmly]
# Rescuer = "Meisam" btWlswzMAoBbSI0PWhbz [tired] [deep voice].  Fitted onto the rendered beats by fit_locked.py.
