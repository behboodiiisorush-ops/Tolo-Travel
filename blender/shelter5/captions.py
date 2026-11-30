"""Lines of «پناهگاه ۵ — پناهگاه بزرگ» (vertical POV short).  Times from times.py (layout.py, from the user's
own recording cut by cut_voice.py; before the recording arrives layout.py guesses the lengths)."""

LINES = [
    ("n1", "Me", "چشم‌ها از همه طرف نزدیک‌تر می‌شدن...\nو ماشینِ سفید، لنا رو با خودش برد."),
    ("resc1", "Rescuer", "سوار شید!\nچراغا رو روشن می‌کنم!"),
    ("n2", "Me", "فقط یکی از چراغای اتوبوس روشن شد...\nولی اونا از نور عقب کشیدن."),
    ("mom1", "Mom", "دنبالشون برو!\nتو رو خدا دنبالشون برو!"),
    ("n3", "Me", "تا صبح دنبالِ ردّ ماشین رفتیم...\nتا رسیدیم به یه دیوارِ خیلی بلند."),
    ("old1", "Old man", "پناهگاه بزرگ...\nپس واقعیه."),
    ("str2a", "Speaker", "ایست. فقط کسایی وارد میشن\nکه قانون رو قبول کنن."),
    ("resc2", "Rescuer", "من بیرون می‌مونم.\nاگه تا شب برنگشتید... خودم میام تو."),
    ("n4", "Me", "درِ بزرگ باز شد... اون تو برق بود، غذا بود...\nآدما بی‌ترس راه می‌رفتن."),
    ("me1", "Me", "اینجا...\nمثلِ قبل از همه‌چیزه."),
    ("str1a", "Stranger 1", "خوش اومدید.\nاینجا هیچ موجودی بهتون نمی‌رسه."),
    ("str1b", "Stranger 1", "بچه‌ها از این طرف.\nبزرگ‌ترها از اون طرف."),
    ("mom2", "Mom", "نه!\nبچه‌هام رو از من جدا نمی‌کنید!"),
    ("str1c", "Stranger 1", "قانونِ اینجاست، خانم.\nاینجا همه در امانن... جدا از هم."),
    ("old2", "Old man", "اون دفعه هم همینو گفتن."),
    ("n5", "Me", "به مامان یه دستبندِ آبی بستن...\nبه من یه دستبندِ سفید با یه شماره."),
    ("n6", "Me", "شب شد. سالنِ بچه‌ها صدتا تخت داشت...\nو هیچ بچه‌ای حرف نمی‌زد."),
    ("me2", "Me", "لنا! لنا، منم!"),
    ("lena1", "Lena", "گفتن مامان دیگه نمیاد...\nازم خون گرفتن."),
    ("me3", "Me", "هیس... ما از اینجا میریم.\nقول میدم."),
    ("lena2", "Lena", "هر شب یه شماره رو صدا می‌کنن...\nو اون بچه دیگه برنمی‌گرده."),
    ("n7", "Me", "از پنجره‌ی تهِ سالن، پشتِ دیوارِ دوم\nمعلوم بود... قفس‌ها."),
    ("me4", "Me", "توی قفسا...\nهمون موجودا بودن."),
    ("n8", "Me", "روی مچِ یکیشون... یه دستبندِ آبی بود.\nمثلِ دستبندِ مامان."),
    ("str2b", "Speaker", "شماره‌ی چهل‌وهفت.\nبه اتاقِ سفید بیاید."),
    ("lena3", "Lena", "این... شماره‌ی منه."),
    ("me5", "Me", "نه...\nاین دفعه نمی‌ذارم ببرنت."),
]
NARRATION_KEYS = {"n1", "n2", "n3", "n4", "n5", "n6", "n7", "n8"}
# the order the user records them in (one take, speaker by speaker)
SPEAKER_ORDER = ["Me", "Lena", "Mom", "Rescuer", "Old man", "Stranger 1", "Speaker"]

TIMES, TAIL, TITLE = {}, 3.5, 2.0
try:
    from times import TIMES, TAIL, TITLE  # noqa: F401
except ImportError:
    pass

CAPTIONS = [(TIMES.get(k, (0, 0))[0], TIMES.get(k, (0, 0))[1], who, text) for k, who, text in LINES]
NARRATION = {TIMES[k][0] for k in NARRATION_KEYS if k in TIMES}
KEY_OF = {k: TIMES.get(k, (0, 0)) for k, _, _ in LINES}
QUESTION = "اگه تو بودی...\nتوی پناهگاه بزرگ می‌موندی\nیا با لنا فرار می‌کردی؟"
OPTIONS = ("می‌موندم", "فرار می‌کردم")
END = max([e for s, e in TIMES.values()], default=110.0) + TAIL
CARD_SECONDS = 8
# the three dips to black between the sets (scene5.py cuts there; post5.py fades through black)
DIPS = [KEY_OF["n3"][0] - 0.55, KEY_OF["old1"][0] - 0.5, KEY_OF["n6"][0] - 0.85]
DIP_HALF = 0.45
