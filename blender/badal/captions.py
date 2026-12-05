"""Lines of «بدل» (vertical toon POV, dark).  Times from times.py (layout.py: from the user's recording when
it exists, otherwise estimated from the words)."""

LINES = [
    ("n1", "Me", "اون شب فهمیدیم این یکی فرق داره...\nگاز نمی‌گیره که تبدیلت کنه."),
    ("n2", "Me", "آدم رو می‌خوره...\nو بعد شکلِ هر کسی که دیده رو به خودش می‌گیره."),
    ("rahim1", "Rahim", "منم! آقا رحیم!\nتو رو خدا باز کنید!"),
    ("mom1", "Mom", "آقا رحیمه!\nصبر کن، الان باز می‌کنم!"),
    ("lena1", "Lena", "مامان...\nآقا رحیم یه ساعت پیش مُرد. خودم دیدم."),
    ("n3", "Me", "از چشمی نگاه کردم...\nچشم‌هاش پلک نمی‌زد."),
    ("rahim2", "Rahim", "چرا باز نمی‌کنید؟\nمن آقا رحیمم."),
    ("mom2", "Mom", "برید تو اتاق!\nزود!"),
    ("n4", "Me", "برق رفت.\nتوی تاریکی، صدای مامان اومد... از دمِ در."),
    ("fake1", "FakeMom", "بچه‌ها... بیاید بیرون.\nرفت."),
    ("mom3", "Mom", "نرید...\nمن اینجام."),
    ("me1", "Me", "اگه مامانی...\nبگو اسمِ خرگوشِ لنا چیه؟"),
    ("mom4", "Mom", "هویج."),
    ("fake2", "FakeMom", "بیاید بیرون...\nبچه‌ها."),
    ("n5", "Me", "از پنجره پریدیم...\nرو بالکنِ همسایه."),
    ("me2", "Me", "مامان؟ لنا؟\nهمه سالمیم؟"),
    ("lena2", "Lena", "آره داداش..."),
    ("lena3", "Lena2", "داداش...\nمن اینجام."),
]
NARRATION_KEYS = {"n1", "n2", "n3", "n4", "n5"}

TIMES, TAIL, TITLE = {}, 2.5, 2.0
try:
    from times import TIMES, TAIL, TITLE  # noqa: F401
except ImportError:
    pass

CAPTIONS = [(TIMES.get(k, (0, 0))[0], TIMES.get(k, (0, 0))[1], who, text) for k, who, text in LINES]
NARRATION = {TIMES[k][0] for k in NARRATION_KEYS if k in TIMES}
KEY_OF = {k: TIMES.get(k, (0, 0)) for k, _, _ in LINES}
QUESTION = "اگه تو بودی...\nکدوم لنا رو باور می‌کردی؟"
OPTIONS = ("لنای کنارِ مامان", "لنای پشتِ سرم")
END = max([e for s, e in TIMES.values()], default=100.0) + TAIL
CARD_SECONDS = 8
FILM = "بدل"
# the peephole view (post draws the round peephole mask) and the set cuts (dips through black)
PEEP = (KEY_OF["n3"][0] + 0.6, KEY_OF["rahim2"][1] + 0.3)
DIPS = [KEY_OF["n4"][0] - 0.4]
DIP_HALF = 0.35
