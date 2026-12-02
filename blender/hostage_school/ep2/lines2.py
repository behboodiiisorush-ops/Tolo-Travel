"""«مدرسه‌ی گروگان‌ها» قسمت ۲ «تماس» — 70 s POV through Arian (the user chose this story, 2026-12-01).
Picks up where ep1 ended: the big one (a1) in front of me: «تو... آرینی؟». Daniel lies for me, a1 shoves him onto
a desk (3 s), the leader walks in, puts a phone on my desk, it rings: «ناشناس». The man on the phone (black-and-white),
Sara secretly records everything, the teacher gets up: «طرف حسابت منم» — «تو هنوز بهش نگفتی، نه؟», a shot downstairs,
the lights die -> question card. Voices: the user records them (one line per speaker, voice_script.md)."""
FPS = 24
BOOM = -100.0          # (scene1 set: the gate blew up long before this episode)
END = 70.0
SHOTS = [
    (0.0, 3.0, "A", "a1 in front of me; Daniel lies for me"),
    (3.0, 9.0, "B", "a1 shoves Daniel onto a desk; the leader walks in"),
    (9.0, 19.5, "C", "the leader: «ولش کن», looks at me, puts a phone on my desk"),
    (19.5, 25.5, "D", "the phone rings: unknown"),
    (25.5, 39.5, "E", "the call (black-and-white, only red)"),
    (39.5, 50.0, "F", "I put the phone down; Sara is recording under her desk; the leader takes the phone"),
    (50.0, 62.0, "G", "the teacher gets up: «طرف حسابت منم» — «تو هنوز بهش نگفتی، نه؟»"),
    (62.0, 70.0, "H", "a shot downstairs, the lights die; question card"),
]
LINES = [   # timed to the user's take (voices/user_take/cut.py, 2026-12-02)
    (0.4, 2.6, "daniel", "نه... اون آرین نیست!", "01_daniel_lie"),
    (9.3, 10.15, "leader", "ولش کن.", "02_leader_leave"),
    (15.3, 17.5, "leader", "یه نفر می‌خواد باهات حرف بزنه.", "03_leader_someone"),
    (25.8, 28.1, "man", "بالاخره پیدات کردم.", "04_man_found"),
    (28.4, 29.95, "arian", "شما کی هستید؟", "05_arian_who"),
    (30.3, 32.3, "man", "پدرت منو خوب می‌شناسه.", "06_man_father"),
    (32.7, 35.45, "arian", "پدرم؟... پدرم چی کار کرده؟", "07_arian_what"),
    (35.8, 38.9, "man", "ازش بپرس... اگه زنده بمونی.", "08_man_ask"),
    (44.3, 46.6, "sara", "هیس... همه‌چی ضبط شد.", "09_sara_recorded"),
    (55.2, 58.45, "teacher", "با بچه کاری نداشته باش. طرف حسابت منم.", "10_teacher_me"),
    (58.8, 61.55, "leader", "تو هنوز بهش نگفتی، نه؟", "11_leader_told"),
    (64.4, 65.3, "leader", "برید پایین!", "12_leader_down"),
]
NAMES = {"daniel": "دانیال", "arian": "آرین", "sara": "سارا", "teacher": "آقای معلم", "leader": "رهبر",
         "man": "مرد پشت تلفن", "a1": "مرد نقاب‌دار", "a2": "مرد لاغر"}
BW_SHOTS = ("E",)
QUESTION = (67.8, "معلم چی رو از آرین پنهون کرده؟")
SHOT_DOWN = 62.0       # the gunshot downstairs; the lights die at +0.3
RING = (19.5, 25.3)    # the phone rings


def fr(t):
    return int(round(t * FPS)) + 1


def shot_at(t):
    for a, b, s, _ in SHOTS:
        if a <= t < b:
            return s
    return SHOTS[-1][2]
