"""Lines of «شهر در آتش» — قسمت ۱ (vertical POV short).  Times from times.py (layout.py): estimated from the text
until the user's recording arrives, then from the real clips."""

LINES = [
    ("arian1", "Arian", "داداش! گوشیت...\nببین چی نوشته!"),
    ("me1", "Me", "این صدای چی بود؟!"),
    ("arian2", "Arian", "اونجا رو ببین...\nداره میسوزه!"),
    ("n1", "Me", "اون روز صبح...\nشهر ما دیگه شهر نبود."),
    ("news1", "Radio", "توجه... توجه...\nیک انفجار بزرگ در مرکز شهر رخ داده."),
    ("news2", "Radio", "برق و تلفن در بیشتر مناطق قطع شده...\nاز خانه‌هاتون بیرون نیاید."),
    ("me2", "Me", "آرین! از پنجره فاصله بگیر!"),
    ("me3", "Me", "همه تفنگ دارن... همه."),
    ("arian3", "Arian", "ما رو هم می‌کشن؟"),
    ("rez1", "Rezaei", "درو باز کنید! زود باشید!"),
    ("rez2", "Rezaei", "دارن میان تو ساختمون‌ها...\nهمه‌جا رو غارت می‌کنن."),
    ("n2", "Me", "هیچ‌کس نمی‌دونست کی دوسته...\nکی دشمن."),
    ("rez3", "Rezaei", "بریم زیرزمین.\nاونجا امن‌تره."),
    ("news3", "Radio", "گزارش‌ها از درگیری مسلحانه\nدر خیابان‌ها..."),
    ("rez4", "Rezaei", "اینو بگیر... تفنگ شکاری بابامه.\nبلدی باهاش کار کنی؟"),
    ("me4", "Me", "فقط تو سربازی...\nولی بلدم."),
    ("arm1", "Armed man", "همه‌جا رو بگردید!\nهر چی دارن بیارید!"),
    ("arian4", "Arian", "دارن میان پایین..."),
    ("me5", "Me", "هیس...\nصدامون رو نشنون."),
    ("arm2", "Armed man", "اونجان!\nنذارید فرار کنن!"),
    ("me6", "Me", "برید! از در پشتی!"),
    ("str1", "Stranger", "از این طرف...\nاین کوچه به خیابون اصلی می‌رسه!"),
    ("arian5", "Arian", "داداش! زدنش!"),
    ("me7", "Me", "نه... نه!"),
    ("n3", "Me", "یه لحظه قبل\nداشت کنار من راه می‌رفت..."),
    ("me8", "Me", "بدوید!\nسرتون رو پایین بگیرید!"),
    ("rez5", "Rezaei", "پام! پام تیر خورد!"),
    ("me9", "Me", "سرت رو بدزد!\nدارم شلیک می‌کنم!"),
    ("me10", "Me", "آقای رضایی!\nدستت رو بده به من!"),
    ("rez6", "Rezaei", "منو ول کنید...\nخودتون برید."),
    ("arian6", "Arian", "نه...\nدیگه نمی‌ذارم کسی به ما دست بزنه."),
    ("arian7", "Arian", "اگه کسی بیاد سمتمون...\nشلیک می‌کنم."),
    ("n4", "Me", "اون لحظه...\nبرادر کوچیکم دیگه بچه نبود."),
    ("n5", "Me", "حالا هر دومون تفنگ داشتیم...\nو هنوز صبح بود."),
]
NARRATION_KEYS = {"n1", "n2", "n3", "n4", "n5"}

TIMES, TAIL, TITLE = {}, 3.0, 0.0
try:
    from times import TIMES, TAIL, TITLE  # noqa: F401
except ImportError:
    pass

CAPTIONS = [(TIMES.get(k, (0, 0))[0], TIMES.get(k, (0, 0))[1], who, text) for k, who, text in LINES]
NARRATION = {TIMES[k][0] for k in NARRATION_KEYS if k in TIMES}
KEY_OF = {k: TIMES.get(k, (0, 0)) for k, _, _ in LINES}
QUESTION = "اگه تو بودی...\nشلیک می‌کردی،\nیا تفنگ رو مینداختی و فرار می‌کردی؟"
OPTIONS = ("شلیک می‌کردم", "فرار می‌کردم")
END = max([e for s, e in TIMES.values()], default=150.0) + TAIL
CARD_SECONDS = 8
# the emergency alert on the phone at the start (post overlay): (t0, t1, app, colour, title, body)
NOTIFS = [(0.4, 6.0, "هشدار اضطراری", (210, 40, 40), "⚠ هشدار اضطراری",
           "انفجار در مرکز شهر. از خانه خارج نشوید.")]
