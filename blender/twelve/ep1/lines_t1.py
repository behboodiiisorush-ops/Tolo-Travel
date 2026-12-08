"""«۱۲ دقیقه» قسمت ۱ «آژیر» — POV through «من» (the user chose this series, 2026-12-08: action + survival, serial).
A school on the hillside under a dam. A glass of water trembles, every phone screams the emergency alert, the dam
far up the valley cracks: 12 minutes until the water reaches the school. Mr Kazemi sends everyone to the roof, the roof
door is locked, Arian smashes the lock with the fire extinguisher; from the roof the wave is closer than anyone thought.
Kian is still in the basement gym; he calls: the door won't open, water under it. Mr Kazemi: nobody goes down.
Arian and I go down. Question card.
The clock (post) starts at 12:00 at T_CLOCK and never stops; the next episode picks up where this one ends."""
import json, os
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = {   # fixed voices (blender/voices/VOICES.md), all among the 27 allowed voices
    "me": "Mn0jJ3FC9Ijz7lQe8ELI", "arian": "yPRQMUW8csecd8blHFfA", "mahsa": "g36FEKq8A536osj4GuaD",
    "kian": "fvCP6Z9Dzulf2E6NsM8a", "kazemi": "UTG6yGbLJfJMpcozj8a5", "alert": "qIzr1Kq6CyeYNQkLnWy4",
}
NAMES = {"me": "من", "arian": "آرین", "mahsa": "مهسا", "kian": "کیان (پشت تلفن)", "kazemi": "آقای کاظمی",
         "alert": "هشدار اضطراری"}
SCRIPT = [   # (wished start, who, text, file, v3 tags)
    (1.0, "arian", "لیوانو ببین... داره می‌لرزه.", "01_arian_glass", "[whispers, uneasy]"),
    (5.0, "alert", "هشدار اضطراری. سد بالادست شکسته است. فوراً به بلندترین نقطه بروید.", "02_alert", "[urgent, formal, loud]"),
    (15.0, "kazemi", "کیفاتونو ول کنید! همه برید پشت‌بوم، زود!", "03_kazemi_roof", "[shouting, commanding]"),
    (18.6, "mahsa", "پشت‌بوم؟ مگه آب تا اینجا می‌رسه؟", "04_mahsa_roof", "[scared, fast]"),
    (21.4, "kazemi", "طبقه‌ی دوم کافی نیست. بدوید!", "05_kazemi_run", "[urgent, shouting]"),
    (37.0, "arian", "قفله! درِ پشت‌بوم قفله!", "06_arian_locked", "[shouting, panicked]"),
    (39.8, "kazemi", "کلیدش دست سرایداره... وقت نداریم!", "07_kazemi_key", "[breathing hard, desperate]"),
    (42.6, "arian", "برین کنار!", "08_arian_back", "[determined, shouting]"),
    (55.0, "me", "اون... اون موجه؟", "09_me_wave", "[stunned, whispers]"),
    (57.6, "kazemi", "خدای من... نزدیک‌تر از اونیه که فکر می‌کردیم.", "10_kazemi_closer", "[quietly, shocked]"),
    (62.0, "mahsa", "کیان کجاست؟ کیان با ما نیومد!", "11_mahsa_kian", "[alarmed, looking around]"),
    (65.0, "arian", "زنگ ورزش داشت... هنوز تو زیرزمینه!", "12_arian_gym", "[realizing, panicked]"),
    (72.5, "kian", "در باز نمی‌شه! آب داره از زیر در میاد بالا!", "13_kian_door", "[terrified, breathing fast]"),
    (76.6, "me", "همون‌جا بمون کیان. داریم میایم!", "14_me_coming", "[urgent, firm]"),
    (79.8, "kazemi", "هیچ‌کس پایین نمی‌ره! شنیدین؟", "15_kazemi_nobody", "[shouting, angry, scared]"),
    (83.0, "arian", "ده دقیقه وقت داریم. بریم.", "16_arian_go", "[low voice, determined]"),
]
QUESTION_TEXT = "تو بودی برمی‌گشتی پایین؟"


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


END = _E["16_arian_go"] + 10.0      # we run back into the stairwell (4 s), black, the question card
QUESTION = (END - 4.4, QUESTION_TEXT)


def fr(t):
    return int(round(t * FPS)) + 1
