"""Lines of «واگن آخر ۹ — قایق» (straight on from episode 8: the bridge is gone, Mom is found, the train's lights
went out across the river).  Rahim kept Lena and me alive all the way here — now we go back for him in an old boat.
Times come from times.py (layout.py: from the user's recording, or estimated from the text until it arrives)."""

LINES = [
    ("n1", "Me", "عمو رحیم ما رو تا اینجا زنده نگه داشت...\nحالا نوبت ما بود."),
    ("gran1", "Grandma", "پایین رودخونه یه قایق هست...\nماهیگیرا جاش گذاشتن."),
    ("mom1", "Mom", "برید...\nولی قول بدید برگردید."),
    ("lena1", "Lena", "قول می‌دیم مامان!"),
    ("n2", "Me", "قایق کهنه بود...\nولی هنوز روی آب می‌موند."),
    ("lena2", "Lena", "داداش...\nقطار خیلی ساکته."),
    ("n3", "Me", "رسیدیم اون طرف.\nهمه‌ی چراغ‌های قطار خاموش بودن."),
    ("lena3", "Lena", "عمو رحیم؟...\nصدامو می‌شنوی؟"),
    ("rahim1", "Rahim", "لنا...؟ اومدید...؟\nنباید میومدید..."),
    ("n4", "Me", "در لوکوموتیو گیر کرده بود.\nبا همه‌ی زورم کشیدمش."),
    ("rahim2", "Rahim", "اونا هنوز اینجان...\nزود باشید!"),
    ("n5", "Me", "سایه‌ها از بین واگن‌ها بیرون اومدن."),
    ("lena4", "Lena", "بدوید! به قایق!"),
    ("n6", "Me", "پارو زدم...\nتا وقتی دستام دیگه حس نداشت."),
    ("rahim3", "Rahim", "اونا نمی‌تونن بیان تو آب...\nتموم شد بچه‌ها."),
    ("n7", "Me", "عمو رحیم بارها ما رو نجات داده بود...\nاین بار ما نجاتش دادیم."),
    ("lena5", "Lena", "مامان!...\nآوردیمش!"),
]
NARRATION_KEYS = {k for k, who, _ in LINES if who == "Me"}

TIMES, TAIL, END_AT = {}, 2.5, None
try:
    from times import TIMES  # noqa: F401
    from times import END_AT  # noqa: F401
except ImportError:
    pass

_st = [TIMES.get(k, (0, 0))[0] for k, _, _ in LINES] + [1e9]
CAPTIONS = [(TIMES.get(k, (0, 0))[0], min(TIMES.get(k, (0, 0))[1] + 0.8, _st[n + 1] - 0.25), who, text)
            for n, (k, who, text) in enumerate(LINES)]          # hold each caption a moment for reading
NARRATION = {TIMES[k][0] for k in NARRATION_KEYS if k in TIMES}
KEY_OF = {k: TIMES.get(k, (0, 0)) for k, _, _ in LINES}
TITLE = "واگن آخر ۹ — قایق"
QUESTION = "اگه تو بودی...\nحالا کجا می‌رفتی؟"
OPTIONS = ("می‌رفتیم سمت کمپ", "کنار رودخونه می‌موندیم")
END = END_AT or (max([e for s, e in TIMES.values()], default=70.0) + TAIL)
CARD_SECONDS = 8
NOTIFS = []
