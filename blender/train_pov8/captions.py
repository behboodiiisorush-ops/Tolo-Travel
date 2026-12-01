"""Lines of «واگن آخر ۸ — سه ضربه».  Times come from times.py (layout.py, from the user's recording cut into voices/clips)."""

LINES = [
    ("n1", "Me", "سایه داشت میومد طرفمون...\nآروم... لنگ‌لنگان."),
    ("lena1", "Lena", "برگردیم؟...\nبیا برگردیم!"),
    ("n2", "Me", "ولی پشت سرمون...\nفقط قطار بود و تاریکی."),
    ("lena2", "Lena", "سه تا!...\nمامان‌بزرگ!"),
    ("gran1", "Grandma", "یواش بیاید بچه‌ها...\nپل داره می‌لرزه."),
    ("lena3", "Lena", "بوق قطار!...\nعمو رحیم!"),
    ("n3", "Me", "برگشتم...\nروی پل، پشت سرمون، سایه‌ها بودن."),
    ("gran2", "Grandma", "ندوید!...\nپاتونو جای محکم بذارید!"),
    ("lena4", "Lena", "داداش!!"),
    ("me1", "Me", "دستتو بده!\nمحکم بگیر!"),
    ("gran3", "Grandma", "بکشش بالا!\nمن طنابو دارم!"),
    ("n4", "Me", "پل پشت سرمون ریخت...\nو اونا اون طرف موندن."),
    ("gran4", "Grandma", "مادرتون...\nاونجاست. کنار بالگرد."),
    ("lena5", "Lena", "مامان!... مامان!"),
    ("mom1", "Mom", "لنا؟... پسرم؟...\nگفتم که منتظرتونم..."),
    ("lena6", "Lena", "پات...\nپات گیر کرده!"),
    ("mom2", "Mom", "خوب می‌شم...\nفقط بغلم کنید."),
    ("n5", "Me", "برای یه لحظه...\nهمه‌مون دوباره با هم بودیم."),
    ("gran5", "Grandma", "بوق...\nقطع شد."),
    ("lena7", "Lena", "عمو رحیم...؟"),
    ("n6", "Me", "اون طرف آب...\nرحیم هنوز تنها بود."),
]
# the order the user records them in (one file: Me, Lena, Grandma, Mom)
RECORDED = ["n1", "n2", "n3", "me1", "n4", "n5", "n6",
            "lena1", "lena2", "lena3", "lena4", "lena5", "lena6", "lena7",
            "gran1", "gran2", "gran3", "gran4", "gran5",
            "mom1", "mom2"]
NARRATION_KEYS = {"n1", "n2", "n3", "n4", "n5", "n6"}

TIMES = {}
try:
    from times import TIMES  # noqa: F401
except ImportError:
    pass

TIMES_USER = {}
try:
    from times_user import TIMES_USER  # noqa: F401  (the user's recording: captions + voices follow it)
except ImportError:
    pass
CT = {k: TIMES_USER.get(k, TIMES.get(k, (0, 0))) for k, _, _ in LINES}
CAPTIONS = [(CT[k][0], CT[k][1], who, text) for k, who, text in LINES]
NARRATION = {CT[k][0] for k in NARRATION_KEYS if k in CT}
KEY_OF = {k: TIMES.get(k, (0, 0)) for k, _, _ in LINES}

TITLE = "واگن آخر ۸ — سه ضربه"
QUESTION = "اگه تو بودی...\nبرمی‌گشتی دنبال رحیم\nیا پیش مامان می‌موندی؟"
END = max([e for s, e in TIMES.values()], default=60.0) + 2.5   # the picture length (rendered)
CARD_SECONDS = 8
NOTIFS = []
