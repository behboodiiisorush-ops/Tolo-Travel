"""Lines of «در رو باز نکن» (cartoon POV horror short, the style of «واگن آخر» episode 1).
Times come from times.py (layout.py: from the user's recording, or estimated from the text until it arrives).
Order of recording: narrator (all n lines), Daniel, the child."""

LINES = [
    ("n1", "Me", "در رو باز نکن."),
    ("n2", "Me", "این جمله رو روی دیوار پناهگاه\nبا خون نوشته بودن."),
    ("n3", "Me", "هر کسی که اون جمله رو خونده بود،\nدیگه برنگشته بود."),
    ("n4", "Me", "من و دانیال سه روزه اونجا بودیم.\nآبمون تموم شده بود و خسته شده بودیم."),
    ("n5", "Me", "روز سوم، از پشت در صدای خش‌خش اومد.\nیکی داشت با ناخنش در رو می‌کشید."),
    ("dan1", "Daniel", "کسی اون بیرون نیست...\nاین صدای خود دره."),
    ("n6", "Me", "خش‌خش قطع شد. بعد یه صدای بچه اومد.\nخیلی آروم، خیلی ضعیف."),
    ("kid1", "Child", "خواهرم گم شده...\nدر رو باز کن..."),
    ("n7", "Me", "اشک تو چشمام جمع شد.\nدانیال دستم رو گرفت و گفت:"),
    ("dan2", "Daniel", "نه."),
    ("n8", "Me", "دوباره خش‌خش شروع شد. این بار سریع‌تر.\nانگار یکی عصبانی شده بود\nو داشت با تمام قوت در رو می‌کشید."),
    ("n9", "Me", "دانیال رفت عقب. دستش روی دستگیره بود،\nولی بازش نکرد."),
    ("n10", "Me", "من دوباره به جمله‌ی روی دیوار نگاه کردم."),
    ("n11", "Me", "در رو باز نکن."),
    ("n12", "Me", "اگه اون بچه واقعاً بیرون بود چی؟\nاگه در داشت ما رو امتحان می‌کرد چی؟"),
    ("n13", "Me", "اگه تو بودی چی کار می‌کردی؟"),
]
NARRATION_KEYS = {k for k, who, _ in LINES if who == "Me"}

TIMES, TAIL, TITLE, END_AT = {}, 2.5, 0.0, None
try:
    from times import TIMES  # noqa: F401
    from times import END_AT  # noqa: F401  (set when the voices were fitted to already-rendered frames)
except ImportError:
    pass

_st = [TIMES.get(k, (0, 0))[0] for k, _, _ in LINES] + [1e9]
CAPTIONS = [(TIMES.get(k, (0, 0))[0], min(TIMES.get(k, (0, 0))[1] + 0.8, _st[n + 1] - 0.25), who, text)
            for n, (k, who, text) in enumerate(LINES)]          # hold each caption a moment for reading
NARRATION = {TIMES[k][0] for k in NARRATION_KEYS if k in TIMES}
KEY_OF = {k: TIMES.get(k, (0, 0)) for k, _, _ in LINES}
QUESTION = "اگه تو بودی\nچی کار می‌کردی؟"
OPTIONS = ("در رو باز می‌کردم", "ساکت می‌موندم تا قسمت بعد")
END = END_AT or (max([e for s, e in TIMES.values()], default=70.0) + TAIL)
CARD_SECONDS = 8
NOTIFS = []
