"""Episode 1, scene 1 «شروع عادی» — shots and lines (seconds in the scene). 16:9."""
FPS = 24
# (t0, t1, shot, camera) — every shot is its own camera move
SHOTS = [
    (0.0, 8.0, "1.1", "crane over the yard to the school, «۹:۴۱ صبح»"),
    (8.0, 15.0, "1.2", "dolly along the upstairs corridor"),
    (15.0, 23.0, "1.3", "classroom 203 wide, the teacher writes on the board"),
    (23.0, 29.0, "1.4", "Arian close, looking out of the window"),
    (29.0, 41.0, "1.5", "Daniel and Arian two-shot"),
    (41.0, 47.0, "1.6", "Sara turns round"),
    (47.0, 53.0, "1.7a", "the teacher looks at Arian"),
    (53.0, 57.0, "1.7b", "Arian answers"),
    (57.0, 61.0, "1.8", "the wall clock 9:41"),
    (61.0, 67.0, "1.9", "out of the window: three black cars"),
]
END = 67.0
# (start, end, who, text, voice file)
LINES = [
    (31.0, 33.9, "daniel", "هی آرین... اگه الان زلزله بیاد، امتحان کنسل می‌شه؟", "01_daniel_quake"),
    (35.0, 37.8, "arian", "اگه زلزله بیاد، تو اول از همه فرار می‌کنی.", "02_arian_run"),
    (42.0, 44.1, "sara", "هیس! داره نگاهمون می‌کنه.", "03_sara_shh"),
    (48.0, 50.4, "teacher", "آرین... امروز حواست کجاست؟", "04_teacher_where"),
    (53.8, 55.2, "arian", "ببخشید آقا.", "05_arian_sorry"),
]
NAMES = {"daniel": "دانیال", "arian": "آرین", "sara": "سارا", "teacher": "آقای معلم"}
VOICES = {"arian": "Danesh yPRQMUW8csecd8blHFfA", "daniel": "Farshad 4Uw730VKF274NsJJmpdv",
          "sara": "Rashnow g36FEKq8A536osj4GuaD", "teacher": "Javid TXoBVQ9S1J8PyUCOfL3s",
          "leader": "MohammadHossein qIzr1Kq6CyeYNQkLnWy4"}


def fr(t):
    return int(round(t * FPS)) + 1


def shot_at(t):
    for a, b, s, _ in SHOTS:
        if a <= t < b:
            return s
    return SHOTS[-1][2]
