"""Lines of «پهلوان‌ها — قسمت ۱: گودِ روغنی» (vertical 3D short). Times from times.py (layout.py, clip lengths)."""

LINES = [
    ("shahrokh1", "shahrokh", "از امروز این چشمه مالِ منه!\nهر کی آب بخواد، باید سکه بده."),
    ("jafar1", "jafar", "چی؟!\nچشمه که مالِ همه‌ی ده‌ه!"),
    ("bahram1", "bahram", "هیچ‌کس آبِ مردم رو نمی‌فروشه!\nتا من اینجام، نه!"),
    ("shahrokh2", "shahrokh", "باشه پهلوون... کشتی می‌گیریم.\nاگه بردی، چشمه مالِ مردم. اگه باختی... مالِ من!"),
    ("bahram2", "bahram", "قبول!\nمن تا حالا به هیچ‌کس نباختم!"),
    ("sadegh1", "sadegh", "پسرم... پهلوونی فقط به بازو نیست.\nچشمت رو باز کن."),
    ("shahrokh3", "shahrokh", "یه کم روغن اینجا... یه کم اونجا...\nفردا پهلوون رو زمینه!"),
    ("jafar2", "jafar", "روغن؟!\nداره گود رو چرب می‌کنه!"),
    ("bahram3", "bahram", "ای وای...\nچرا زمین این‌قدر لیزه؟!"),
    ("shahrokh4", "shahrokh", "چی شد پهلوون؟\nپاهات لیز خورد؟"),
    ("jafar3", "jafar", "بهرام! زمین روغنیه!\nکفشِ شاهرخ میخ داره!"),
    ("bahram4", "bahram", "پس که این‌طور...\nجعفر! اون کیسه‌ی خاک رو بده به من!"),
    ("jafar4", "jafar", "بگیر پهلوون!\nاینم خاک!"),
    ("shahrokh5", "shahrokh", "این... این قبول نیست!\nقبول نیست!"),
    ("sadegh2", "sadegh", "دیدی پسرم؟\nپهلوون اونه که زورش رو با فکرش بزنه."),
    ("bahram5", "bahram", "بیا بالا شاهرخ.\nآب مالِ همه‌ست... حتی مالِ تو."),
]
NAMES = {"bahram": "بهرام", "jafar": "جعفر", "sadegh": "بابا صادق", "shahrokh": "شاهرخ"}

TIMES, TAIL, TITLE = {}, 3.0, 2.5
try:
    from times import TIMES, TAIL, TITLE  # noqa: F401
except ImportError:
    pass

CAPTIONS = [(TIMES.get(k, (0, 0))[0], TIMES.get(k, (0, 0))[1], who, text) for k, who, text in LINES]
KEY_OF = {k: TIMES.get(k, (0, 0)) for k, _, _ in LINES}
QUESTION = "اگه جای بهرام بودی\nو می‌فهمیدی زمین روغنیه،\nچی کار می‌کردی؟"
OPTIONS = ("کشتی رو ول می‌کردم", "یه راه زرنگی پیدا می‌کردم")
END = max([e for s, e in TIMES.values()], default=100.0) + TAIL
CARD_SECONDS = 8
FILM = "پهلوان‌ها ۱"
