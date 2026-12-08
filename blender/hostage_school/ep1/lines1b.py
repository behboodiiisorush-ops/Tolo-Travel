"""Episode 1, scene 1 (v2) «حمله» — the user: the story's event must start at second 3.
0-3 s an ordinary class (Daniel's joke), 3 s the gate blows up, the SUVs race in, masked men, under the desks."""
FPS = 24
SHOTS = [
    (0.0, 3.0, "A", "Daniel and Arian two-shot — the quake joke"),
    (3.0, 6.0, "B", "classroom wide — the blast: flash, shake, everyone jumps up"),
    (6.0, 11.0, "C", "the yard: fire and smoke at the gate, three black SUVs race in"),
    (11.0, 14.0, "D", "Arian and Daniel at the window, from outside"),
    (14.0, 19.0, "E", "behind the leader: the masked men walk to the school"),
    (19.0, 22.0, "F", "the leader close, looking up at the windows"),
    (22.0, 27.0, "G", "classroom wide — the teacher: everyone under the desks"),
    (27.0, 36.0, "H", "low, between the desks: Arian, Daniel, Sara"),
]
END = 36.0
BOOM = 3.0
LINES = [
    (0.10, 2.90, "daniel", "هی آرین... اگه الان زلزله بیاد، امتحان کنسل می‌شه؟", "01_daniel_quake"),
    (11.6, 13.2, "daniel", "بچه‌ها... اینا کی‌ان؟!", "06_daniel_who"),
    (22.3, 25.1, "teacher", "همه زیر میز! ساکت! هیچ‌کس صدا نکنه!", "07_teacher_desks"),
    (27.8, 29.4, "daniel", "این... این واقعیه؟", "08_daniel_real"),
    (30.0, 32.1, "sara", "آروم نفس بکش. فقط آروم.", "09_sara_breathe"),
    (32.8, 35.4, "arian", "دنبال یه چیزی‌ان... نه دنبال پول.", "10_arian_money"),
]
NAMES = {"daniel": "دانیال", "arian": "آرین", "sara": "سارا", "teacher": "آقای معلم"}
BW_SHOTS = ("F",)                      # black-and-white with only red (the leader)


def fr(t):
    return int(round(t * FPS)) + 1


def shot_at(t):
    for a, b, s, _ in SHOTS:
        if a <= t < b:
            return s
    return SHOTS[-1][2]
