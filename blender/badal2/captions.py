"""Lines of «بدل ۲» (vertical toon POV, dark).  Times from times.py (layout.py: from the voice clips when they exist,
otherwise estimated from the words)."""

LINES = [
    ("n1", "Me", "دوتا لنا...\nبا یه صدا، با یه خرگوش."),
    ("lenaA1", "Lena", "داداش!\nاون من نیستم!"),
    ("lenaB1", "Lena2", "داداش...\nمن لنام. باور کن."),
    ("mom1", "Mom", "به هیچ‌کدومشون\nنزدیک نشو!"),
    ("n2", "Me", "اسمِ خرگوش رو هم بلد بود...\nهرچی اون آدم می‌دونه رو بلده."),
    ("n3", "Me", "ولی فقط چیزایی که\nقبل از خوردنش بوده."),
    ("me1", "Me", "لنا...\nتو کمد، مامان کفِ دستت چی کشید؟"),
    ("lenaB2", "Lena2", "چی؟...\nهیچی نکشید."),
    ("lenaA2", "Lena", "یه قلب کشید."),
    ("mom2", "Mom", "بدوید تو!"),
    ("momah", "Mom", "آخ!"),
    ("n4", "Me", "خونه‌ی همسایه پر از خون بود...\nاونا رو هم خورده بود."),
    ("n5", "Me", "تا صبح\nتو راه‌پله قایم شدیم."),
    ("mom3", "Mom", "از این به بعد...\nفقط به همدیگه اعتماد می‌کنیم. باشه؟"),
    ("me2", "Me", "باشه مامان."),
    ("n6", "Me", "بعد...\nدستش رو دیدم."),
    ("lena3", "Lena", "مامان...\nدستت چی شده؟"),
    ("mom4", "Mom", "هیچی عزیزم...\nچیزی نیست."),
]
NARRATION_KEYS = {"n1", "n2", "n3", "n4", "n5", "n6"}

TIMES, TAIL, TITLE = {}, 3.0, 2.0
try:
    from times import TIMES, TAIL, TITLE  # noqa: F401
except ImportError:
    pass

CAPTIONS = [(TIMES.get(k, (0, 0))[0], TIMES.get(k, (0, 0))[1], who, text) for k, who, text in LINES]
NARRATION = {TIMES[k][0] for k in NARRATION_KEYS if k in TIMES}
KEY_OF = {k: TIMES.get(k, (0, 0)) for k, _, _ in LINES}
QUESTION = "اگه تو بودی...\nبه مامان می‌گفتی که دیدی؟"
OPTIONS = ("آره، بهش می‌گفتم", "نه، ساکت می‌موندم")
END = max([e for s, e in TIMES.values()], default=100.0) + TAIL
CARD_SECONDS = 8
FILM = "بدل ۲"
# set cuts (dips through black): into the neighbour's flat, then the stairwell at dawn
DIPS = [KEY_OF["n4"][0] - 0.5, KEY_OF["n5"][0] - 0.5]
DIP_HALF = 0.4
