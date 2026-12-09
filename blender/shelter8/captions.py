"""Lines of «پناهگاه ۸ — خراش» (vertical POV short), straight on from episode 7: night, the bus out of fuel at an
abandoned petrol station.  Voices: the user records them himself (rule of 9 Dec).
Times come from times.py (layout.py: from the recorded clips in voices/clips, or estimated from the text)."""

LINES = [
    ("n1", "Me", "هیچ‌کس حرف نمی‌زد...\nتا اینکه موتور شروع کرد به سرفه کردن."),
    ("resc1", "Rescuer", "بنزین تموم شده.\nاون جلو یه پمپ بنزین هست."),
    ("resc2", "Rescuer", "دو دقیقه.\nهر چی شد، از اتوبوس پیاده نشید."),
    ("resc3", "Rescuer", "اگه چیزی دیدید...\nفقط چراغ‌ها رو روشن کنید."),
    ("n2", "Me", "رفت بیرون. فقط صدای بنزین می‌اومد...\nو جیرجیرک‌ها."),
    ("lena1", "Lena", "داداش...\nجیرجیرک‌ها ساکت شدن."),
    ("n3", "Me", "پشت سرش، توی تاریکی...\nدوتا چشم سفید باز شد."),
    ("lena2", "Lena", "پشت سرته!\nبرگرد!"),
    ("me1", "Me", "چراغ‌ها...\nکدوم دکمه‌ست؟!"),
    ("n4", "Me", "همه‌ی دکمه‌ها رو با هم زدم."),
    ("n5", "Me", "جیغ کشید...\nو برگشت توی تاریکی."),
    ("resc4", "Rescuer", "محکم بشینید!"),
    ("n6", "Me", "دستکشش پاره شده بود."),
    ("lena3", "Lena", "دستت...\nداره خون میاد."),
    ("resc5", "Rescuer", "چیزی نیست.\nفقط یه خراشه."),
    ("n7", "Me", "آستینش رو کشید پایین...\nولی من دیده بودم."),
    ("n8", "Me", "رگ‌های دستش داشتن سیاه می‌شدن...\nدرست مثل مامان."),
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
TITLE = "پناهگاه ۸ — خراش"
QUESTION = "اگه بفهمی کسی که نجاتت داده\nداره عوض میشه... بازم کنارش می‌مونی؟"
OPTIONS = ()   # only the question (the user, 8 Dec: no yes/no buttons)
END = END_AT or (max([e for s, e in TIMES.values()], default=80.0) + TAIL)
CARD_SECONDS = 8
NOTIFS = []
