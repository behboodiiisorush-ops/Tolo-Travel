"""Lines of «پناهگاه ۶ — دستبند آبی» (vertical POV short).  Times from times.py (layout.py: from the user's own
recording, or estimated from the text until the recording arrives)."""

LINES = [
    ("n1", "Me", "شماره‌ی چهل‌وهفت رو صدا زدن...\nولی من دست لنا رو گرفتم و از درِ پشتی زدیم بیرون."),
    ("lena1", "Lena", "داداش...\nکجا داریم میریم؟"),
    ("me1", "Me", "پیش مامان.\nباید پیداش کنیم."),
    ("n2", "Me", "تهِ راهرو یه درِ آبی بود...\nهمون دری که مامان رو بردن توش."),
    ("n3", "Me", "اون تو صدتا تخت بود... ولی هیچ‌کس نخوابیده بود.\nهمه به دیوار زل زده بودن."),
    ("lena2", "Lena", "مامان!"),
    ("mom1", "Mom", "بچه‌ها؟...\nشما اینجا چی‌کار می‌کنید؟"),
    ("me2", "Me", "مامان...\nدستت چی شده؟"),
    ("mom2", "Mom", "هیچی... یه آمپول زدن.\nگفتن واکسنه."),
    ("n4", "Me", "رگ‌های دستش سیاه شده بود...\nو چشماش داشت بی‌رنگ می‌شد."),
    ("mom3", "Mom", "بهم نزدیک نشو، لنا...\nمامان یه کم مریضه."),
    ("lena3", "Lena", "تو هم...\nداری مثل اونا میشی؟"),
    ("spk1", "Speaker", "شماره‌ی چهل‌وهفت گم شده.\nهمه سرِ جاشون."),
    ("n5", "Me", "آژیر زدن...\nو نورافکن‌ها راهرو رو گشتن."),
    ("mom4", "Mom", "اینو نگه دار، لنا.\nپشتِ آشپزخونه یه دریچه هست... برید!"),
    ("me3", "Me", "بدونِ تو نمیریم!"),
    ("mom5", "Mom", "من دیگه نمی‌تونم بیام...\nولی تا وقتی هنوز خودمم، نمی‌ذارم دستشون بهتون برسه."),
    ("n6", "Me", "دو تا لباس‌سفید اومدن تو...\nمامان جلوی در وایستاد."),
    ("str1", "Stranger 1", "خانم...\nبرید کنار."),
    ("n7", "Me", "یه صدایی از مامان دراومد...\nکه دیگه صدای مامان نبود."),
    ("n8", "Me", "از دریچه خزیدیم بیرون...\nپشتِ دیوار، چراغِ اتوبوس روشن بود."),
    ("resc1", "Rescuer", "سوار شید!\nزود باشید!"),
    ("lena4", "Lena", "پس... مامان چی؟"),
    ("n9", "Me", "لنا مشتش رو باز کرد...\nدستبندِ آبیِ مامان توش بود."),
    ("lena5", "Lena", "گفت اینو نگه دارم...\nکه یادم نره کی بوده."),
]
NARRATION_KEYS = {"n1", "n2", "n3", "n4", "n5", "n6", "n7", "n8", "n9"}
SPEAKER_ORDER = ["Me", "Lena", "Mom", "Speaker", "Stranger 1", "Rescuer"]

TIMES, TAIL, TITLE = {}, 3.5, 2.0
try:
    from times import TIMES, TAIL, TITLE  # noqa: F401
except ImportError:
    pass

CAPTIONS = [(TIMES.get(k, (0, 0))[0], TIMES.get(k, (0, 0))[1], who, text) for k, who, text in LINES]
NARRATION = {TIMES[k][0] for k in NARRATION_KEYS if k in TIMES}
KEY_OF = {k: TIMES.get(k, (0, 0)) for k, _, _ in LINES}
QUESTION = "اگه تو بودی...\nمامان رو اونجا تنها می‌ذاشتی؟"
OPTIONS = ("نه، پیشش می‌موندم", "آره، به خاطرِ لنا")
END = max([e for s, e in TIMES.values()], default=110.0) + TAIL
CARD_SECONDS = 8
_d = lambda k: KEY_OF[k][1] - KEY_OF[k][0]  # noqa: E731
# the dips to black between the sets (scene6.py cuts there; post6.py fades through black):
#   children's hall -> corridor -> adults' hall -> vent -> outside the wall -> inside the bus
DIPS = [KEY_OF["lena1"][0] - 0.6, KEY_OF["n3"][0] - 0.85, KEY_OF["n8"][0] - 0.6,
        KEY_OF["n8"][0] + 0.5 * _d("n8"), KEY_OF["lena4"][0] - 0.6]
DIP_HALF = 0.45
