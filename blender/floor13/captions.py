"""Lines of «طبقه‌ی ۱۳».  Times come from times.py (layout.py, from the voice clips; estimated before the recording)."""

LINES = [
    ("lena1", "Lena", "داداش...\nدکمه‌ی هفت رو زدی؟"),
    ("me1", "Me", "آره... چرا وانمیسه؟"),
    ("lena2", "Lena", "داداش...\nساختمون ما ده طبقه‌ست..."),
    ("n1", "Me", "در باز شد...\nولی این طبقه‌ی ما نبود."),
    ("lena3", "Lena", "اینجا...\nشبیه خونه‌ی خودمونه..."),
    ("voice1", "Voice", "بچه‌ها؟ چرا دیر کردین؟\nبیاین تو..."),
    ("lena4", "Lena", "مامان!"),
    ("me2", "Me", "لنا، صبر کن!"),
    ("n2", "Me", "پیام از مامان بود...\nهنوز سر کار بود."),
    ("me3", "Me", "برگرد تو آسانسور!\nبدو!"),
    ("voice2", "Voice", "کجا میرین؟...\nبیاین تو..."),
    ("lena5", "Lena", "رسیدیم...\nرسیدیم..."),
    ("lena6", "Lena", "خرگوشم...\nخرگوشم کو؟"),
    ("voice3", "Voice", "لنا جان...\nعروسکت اینجا جا موند..."),
]
RECORDED = ["n1", "me1", "me2", "n2", "me3",
            "lena1", "lena2", "lena3", "lena4", "lena5", "lena6",
            "voice1", "voice2", "voice3"]
NARRATION_KEYS = {"n1", "n2"}
PHONE_MSG = ("مامان", "من هنوز سر کارم.\nدر رو برای کسی باز نکنید.")

TIMES = {}
try:
    from times import TIMES  # noqa: F401
except ImportError:
    pass
TIMES_USER = {}
try:
    from times_user import TIMES_USER  # noqa: F401
except ImportError:
    pass
CT = {k: TIMES_USER.get(k, TIMES.get(k, (0, 0))) for k, _, _ in LINES}
CAPTIONS = [(CT[k][0], CT[k][1], who, text) for k, who, text in LINES]
NARRATION = {CT[k][0] for k in NARRATION_KEYS if k in CT}
KEY_OF = {k: TIMES.get(k, (0, 0)) for k, _, _ in LINES}

TITLE = "طبقه‌ی ۱۳"
QUESTION = "اگه تو بودی...\nبرمی‌گشتی دنبال عروسک؟"
END = max([e for s, e in TIMES.values()], default=60.0) + 2.0
CARD_SECONDS = 7
NOTIFS = []
