"""Lines of «صدای طبقه‌ی بالا» (vertical POV short, Iran, ~2 min).  Every night «آخ... اوخ...» comes through my
ceiling; I think the worst about the couple upstairs, go up to complain — and find Nasrin pulling physio tape off
her husband Majid's hairy legs (he hasn't felt his legs since an accident).  My pull makes him feel it: his first
«آخ» in three months, then his first step.  Voices: the user records them himself (rule of 9 Dec).
TIMES are the planned slots (seconds); voice_fit.py later moves them onto the real recordings."""

LINES = [
    ("m1", "Majid", "آخ!... اوخ!...\nآخ آخ آخ!"),
    ("me1", "Me", "باز شروع شد...\nساعت دوازده شبه!"),
    ("n1", "Nasrin", "تحمل کن مجید...\nالان تموم میشه!"),
    ("m2", "Majid", "یواش‌تر نسرین!\nیواش‌تر! اوووخ!"),
    ("me2", "Me", "وای... اینا دیگه\nچه‌جور زن و شوهری‌ان؟! هر شب؟!"),
    ("n2", "Nasrin", "یکی دیگه مونده...\nمحکم بکشم؟"),
    ("m3", "Majid", "نه! نه! صبر کن...\nآآآخ!"),
    ("me3", "Me", "بسه دیگه!\nامشب میرم بالا!"),
    ("me4", "Me", "با احترام... با احترام می‌گم...\nفقط یه کم آروم‌تر..."),
    ("n3", "Nasrin", "سلام!...\nببخشید، صدامون میاد پایین؟"),
    ("me5", "Me", "آره... هر شب...\nراستش من فکر کردم شما دارین..."),
    ("me6", "Me", "...اپیلاسیون؟!"),
    ("m4", "Majid", "سلام همسایه...\nفیزیوتراپ گفته چسبا باید رو پوست صاف بچسبه!"),
    ("n4", "Nasrin", "از تصادف تا حالا پاهاش حس نداره...\nهر شب چسبا رو عوض می‌کنیم. با این همه مو!"),
    ("n5", "Nasrin", "حالا که اومدی...\nاین یکی رو تو بکش!"),
    ("me7", "Me", "من؟!"),
    ("m5", "Majid", "آآآآآآخ!"),
    ("m6", "Majid", "نسرین...\nاینو حس کردم! حس کردم!"),
    ("n6", "Nasrin", "حس کردی؟...\nسه ماهه منتظر همین یه آخ بودیم..."),
    ("m7", "Majid", "کمکم کنید...\nمی‌خوام وایسم."),
    ("me8", "Me", "آروم...\nمن گرفتمت."),
    ("n7", "Nasrin", "مجید!\nقدم برداشتی!"),
    ("m8", "Majid", "همسایه...\nببخشید این همه شب بیدارت کردیم."),
    ("me9", "Me", "نه بابا...\nاز این به بعد بلندتر آخ بگو!"),
    ("m9", "Majid", "آخ!... اوخ!"),
    ("me10", "Me", "آخ بگو همسایه...\nآخ بگو."),
]

PLAN = {
    "m1": (1.5, 4.5), "me1": (5.0, 7.5), "n1": (8.0, 10.5), "m2": (10.8, 13.0), "me2": (13.5, 17.0),
    "n2": (20.0, 22.3), "m3": (22.6, 24.6), "me3": (25.0, 27.4),
    "me4": (33.0, 36.5), "n3": (41.0, 43.5), "me5": (44.0, 47.5),
    "me6": (50.0, 51.6), "m4": (52.0, 56.0), "n4": (56.5, 61.5), "n5": (62.0, 64.5), "me7": (65.0, 66.2),
    "m5": (67.6, 69.4), "m6": (71.0, 74.0), "n6": (74.6, 79.0), "m7": (79.6, 82.4), "me8": (85.0, 87.0),
    "n7": (92.6, 95.0), "m8": (95.4, 98.6), "me9": (99.0, 102.2),
    "m9": (106.0, 108.0), "me10": (108.6, 111.6),
}
TIMES = dict(PLAN)
try:
    from times import TIMES  # noqa: F811  (written by voice_fit.py from the user's recordings)
except ImportError:
    pass

_st = [TIMES[k][0] for k, _, _ in LINES] + [1e9]
CAPTIONS = [(TIMES[k][0], min(TIMES[k][1] + 0.5, _st[n + 1] - 0.2), who, text) for n, (k, who, text) in enumerate(LINES)]
KEY_OF = {k: TIMES[k] for k, _, _ in LINES}
TITLE = "صدای طبقه‌ی بالا"
QUESTION = "تو جای من بودی...\nاول چه فکری می‌کردی؟"
OPTIONS = ()
END = 114.0
CARD_SECONDS = 6
NOTIFS = []
