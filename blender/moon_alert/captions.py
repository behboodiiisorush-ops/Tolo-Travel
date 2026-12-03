"""Lines of «به ماه نگاه نکن» (cartoon POV horror short, the look of «واگن آخر» episode 1, darker).
Times come from times.py (layout.py: from the user's recording, or estimated from the text until it arrives).
Speakers: Me (narrator), TV (the emergency broadcast), Stranger (the voice behind the front door)."""

LINES = [
    ("tv1", "TV", "هشدار اضطراری.\nامشب به هیچ عنوان به ماه نگاه نکنید."),
    ("n1", "Me", "ساعت دوازده شب بود. تنها خونه بودم\nکه تلویزیون خودش رفت روی این پیام."),
    ("tv2", "TV", "پرده‌ها رو بکشید.\nچراغ‌ها رو خاموش کنید."),
    ("n2", "Me", "چراغ رو خاموش کردم. پرده‌ها کشیده بود...\nولی از لای پرده، یه نور سفید افتاده بود روی فرش."),
    ("tv3", "TV", "اگه کسی در زد و گفت مأموره...\nاون مأمور نیست."),
    ("st1", "Stranger", "باز کنید. مأمورم.\nباید همه از خونه بیرون بیان."),
    ("n3", "Me", "جواب ندادم. نفسم رو حبس کردم."),
    ("st2", "Stranger", "می‌دونم خونه‌ای.\nصدای تلویزیونت رو می‌شنوم."),
    ("n4", "Me", "تلویزیون رو خاموش کردم...\nولی صفحه‌ش خاموش نشد."),
    ("tv4", "TV", "اگه به ماه نگاه کردید...\nدیگه دیر شده."),
    ("n5", "Me", "اون موقع فهمیدم...\nپرده دیگه بسته نبود."),
    ("n6", "Me", "اگه تو بودی... نگاه می‌کردی؟"),
]
NARRATION_KEYS = {k for k, who, _ in LINES if who == "Me"}

TIMES, TAIL, TITLE, END_AT = {}, 2.5, 0.0, None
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
QUESTION = "اگه تو بودی\nنگاه می‌کردی؟"
OPTIONS = ("آره، فقط یه نگاه", "نه، چشمامو می‌بستم")
END = END_AT or (max([e for s, e in TIMES.values()], default=70.0) + TAIL)
CARD_SECONDS = 8
NOTIFS = []
