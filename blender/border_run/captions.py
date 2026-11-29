"""Lines of «شبِ مرز».  Times come from times.py (layout.py: from the user's recorded voices in voices/clips,
or estimated from the text until the recording arrives)."""

LINES = [
    ("r1", "Raha", "هنوز پشت سرمونن...\nتندتر برو."),
    ("n1", "Me", "از وقتی رها رو دیدم...\nهیچ‌وقت از فرار کردن دست نکشیدیم."),
    ("n2", "Me", "عقربه از صد و چهل رد شده بود...\nو هنوز کم بود."),
    ("r2", "Raha", "بالگرد!\nداره رومون نور میندازه!"),
    ("r3", "Raha", "اون جلو ایست بازرسیه!"),
    ("g1", "Heli", "وایسید!\nهمین الان ماشین رو نگه دارید!"),
    ("r4", "Raha", "ترمز نکن! فقط برو!"),
    ("n3", "Me", "محکم بگیر!"),
    ("r5", "Raha", "تیر زدن به شیشه!\nسرت رو بدزد، لعنتی!"),
    ("n4", "Me", "سه تا گلوله... درست جلوی صورتم.\nولی ما اون طرف مرز بودیم."),
    ("r6", "Raha", "رد شدیم...\nولی هنوز ولمون نکردن."),
    ("r7", "Raha", "چراغ‌ها رو خاموش کن...\nبپیچ تو اون خاکی!"),
    ("r8", "Raha", "پیاده شو. بدو.\nبه نور نگاه نکن."),
    ("n5", "Me", "نورشون از لای درخت‌ها رد می‌شد...\nدرست بالای سرمون."),
    ("r9", "Raha", "اون خونه...\nیکی اون توئه."),
    ("n6", "Me", "یه چراغ روشن، وسط جنگل...\nیا پناهگاه بود... یا تله."),
]
NARRATION_KEYS = {"n1", "n2", "n4", "n5", "n6"}

TIMES = {}
try:
    from times import TIMES  # noqa: F401
except ImportError:
    pass

CAPTIONS = [(TIMES.get(k, (0, 0))[0], TIMES.get(k, (0, 0))[1], who, text) for k, who, text in LINES]
NARRATION = {TIMES[k][0] for k in NARRATION_KEYS if k in TIMES}
KEY_OF = {k: TIMES.get(k, (0, 0)) for k, _, _ in LINES}

TITLE = "شبِ مرز"
QUESTION = "اگه تو بودی...\nدر اون خونه رو می‌زدی\nیا از کنارش رد می‌شدی؟"
END = max([e for s, e in TIMES.values()], default=60.0) + 2.5
CARD_SECONDS = 8
NOTIFS = []
