"""«انبار آتش‌گرفته» — 90 s vertical Short, split screen (top: کیان inside a burning carton warehouse, bottom: آرین
outside at night on the phone, a printed warehouse plan on the wall in front of him). A 90 s countdown runs in post.
New location for the channel (warehouse), new structure (real time, two halves), orange smoke vs cold blue night.
Times are fitted to the ElevenLabs takes (timing.json)."""
import json, os
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = {"kian": "fvCP6Z9Dzulf2E6NsM8a", "arian": "yPRQMUW8csecd8blHFfA"}   # VOICES.md: Amin.GS / Danesh (27 list)
NAMES = {"kian": "کیان", "arian": "آرین"}
SCRIPT = [   # (wished start, who, text, file, v3 tags)
    (1.0, "kian", "آرین! صدامو داری؟ هیچی نمی‌بینم!", "01_kian_cant_see", "[panicked, coughing]"),
    (5.2, "arian", "کیان! آروم باش. بگو دورت چی می‌بینی؟", "02_arian_what", "[urgent, trying to stay calm]"),
    (9.6, "kian", "قفسه... کارتن... همه‌جا دوده!", "03_kian_smoke", "[scared, breathing fast]"),
    (14.0, "arian", "نقشه‌ی انبار جلومه. دنبال قفسه‌ی آبی بگرد.", "04_arian_map", "[focused, fast]"),
    (19.6, "kian", "آبیه... پیداش کردم!", "05_kian_blue", "[breathless, relieved]"),
    (23.0, "arian", "حالا مستقیم برو. خم شو، دود بالاست!", "06_arian_straight", "[firm, urgent]"),
    (35.0, "kian", "قفسه افتاد! راه بسته شد!", "07_kian_blocked", "[screaming, terrified]"),
    (38.6, "arian", "کیان! کیان! صدامو داری؟", "08_arian_kian", "[shouting, desperate]"),
    (42.2, "kian", "آره... ولی راه نیست...", "09_kian_noway", "[coughing, weak]"),
    (45.4, "arian", "یه در دیگه هست، سمت چپ. من از بیرون می‌کوبم. دنبال صدا بیا!", "10_arian_knock", "[thinking fast, urgent]"),
    (56.5, "kian", "می‌شنوم... صداتو می‌شنوم!", "11_kian_hear", "[crying, breathing hard]"),
    (60.4, "arian", "نزدیکی! ادامه بده، وای نسا!", "12_arian_closer", "[shouting, encouraging]"),
    (65.0, "kian", "گوشیم... داره خاموش می‌شه...", "13_kian_battery", "[weak, coughing]"),
    (69.0, "arian", "دست چپت... الان! دستگیره رو بکش!", "14_arian_left", "[shouting, desperate]"),
    (84.5, "arian", "کیان...؟", "15_arian_who", "[whispers, trembling]"),
]
QUESTION_TEXT = "اگه جای آرین بودی، چیکار می‌کردی؟"


def _timing():
    p = os.path.join(HERE, "timing.json")
    return json.load(open(p)) if os.path.exists(p) else {}


_TM = _timing()
LINES = []
for t0, who, text, fn, tags in SCRIPT:
    a, b = _TM.get(fn, (t0, t0 + 0.085 * len(text)))
    LINES.append((a, b, who, text, fn))
_T = {fn: a for a, b, who, text, fn in LINES}
_E = {fn: b for a, b, who, text, fn in LINES}


def T(fn):
    return _T[fn]


def E(fn):
    return _E[fn]


END = 94.0                      # 90 s countdown + the question card
QUESTION = (90.4, QUESTION_TEXT)
