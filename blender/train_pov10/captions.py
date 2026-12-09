"""Lines of «واگن آخر ۱۰ — رادیو» (straight on from episode 9: Rahim is saved, all of us on the far bank by the fallen
helicopter, night).  The helicopter's radio comes alive: a voice says the camp is safe — in Rahim's own voice, while
Rahim sits right here.  Times come from times.py (layout.py: from the user's recording, or estimated until it arrives)."""

LINES = [
    ("n1", "Me", "عمو رحیم رو آوردیم این طرف رودخونه...\nولی شب تازه شروع شده بود."),
    ("gran1", "Grandma", "پاش بد زخمی شده...\nتا صبح باید یه جای امن پیدا کنیم."),
    ("rahim1", "Rahim", "من خوبم...\nفقط یه کم استراحت."),
    ("lena1", "Lena", "داداش...\nاون صدا از کجاست؟"),
    ("n2", "Me", "از توی هلیکوپتر بود.\nرادیوش هنوز روشن بود."),
    ("radio1", "Radio", "هر کی صدامو می‌شنوه...\nکمپ امنه... تا صبح بیاید سمت دکل."),
    ("mom1", "Mom", "کمپ!...\nبالاخره!"),
    ("rahim2", "Rahim", "صبر کنید..."),
    ("n3", "Me", "رنگ عمو رحیم پریده بود."),
    ("rahim3", "Rahim", "اون صدا...\nصدای خودمه."),
    ("lena2", "Lena", "ولی تو که اینجایی، عمو..."),
    ("radio2", "Radio", "لنا...\nبیا پیشم... منتظرتم."),
    ("n4", "Me", "پشت هلیکوپتر...\nیه سایه داشت نگاهمون می‌کرد."),
    ("gran2", "Grandma", "فانوس رو خاموش کن...\nهمین الان."),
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
TITLE = "واگن آخر ۱۰ — رادیو"
QUESTION = "اگه تو بودی...\nسمت دکل می‌رفتی؟"
OPTIONS = ("آره، به رادیو اعتماد می‌کنم", "نه، همین‌جا می‌مونیم")
END = END_AT or (max([e for s, e in TIMES.values()], default=70.0) + TAIL)
CARD_SECONDS = 8
NOTIFS = []
