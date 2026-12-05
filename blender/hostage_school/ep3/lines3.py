"""«مدرسه‌ی گروگان‌ها» قسمت ۳ «پدر» — 70 s POV through Arian (the user chose this story, 2026-12-05).
Picks up seconds after ep2: the lights are out, the men ran downstairs after the shot. Daniel groans, Arian crawls to
the open window; below in the yard a man without a mask stands with a gun lowered, the leader and his men around him:
it was Arian's father who fired. «بابا...؟» — the father sees him: «آرین! از پنجره دور شو!». The teacher pulls Arian
down and gives him a flash drive: «پدرت اینو به من سپرد... حتی به اون.» Footsteps on the stairs -> question card.
Voices: the user records them (one line per speaker, voice_script.md)."""
FPS = 24
BOOM = -100.0
END = 70.0
SHOTS = [
    (0.0, 7.0, "A", "dark classroom after the shot; Daniel groans"),
    (7.0, 16.0, "B", "I crawl to the window; Sara: «کجا می‌ری؟»"),
    (16.0, 30.0, "C", "the yard: my father, the leader and his men"),
    (30.0, 44.0, "D", "«بابا...؟» — he sees me: «از پنجره دور شو!» (black-and-white, only red)"),
    (44.0, 60.0, "E", "the teacher pulls me down, gives me the flash drive"),
    (60.0, 70.0, "F", "footsteps on the stairs; question card"),
]
LINES = [
    (2.0, 3.6, "daniel", "آخ... پام...", "01_daniel_ow"),
    (8.6, 10.2, "sara", "آرین! کجا می‌ری؟", "02_sara_where"),
    (22.6, 23.8, "leader", "دیر اومدی.", "03_leader_late"),
    (25.0, 28.6, "father", "پسرم رو ول کنید. چیزی که می‌خواید پیش منه.", "04_father_let"),
    (31.2, 32.4, "arian", "بابا...؟", "05_arian_dad"),
    (33.4, 35.6, "father", "آرین! از پنجره دور شو!", "06_father_away"),
    (46.0, 49.2, "teacher", "نه! اون اومده دنبال فلش... نه دنبال تو!", "07_teacher_flash"),
    (52.0, 56.2, "teacher", "پدرت اینو به من سپرد. به هیچ‌کس نده... حتی به اون.", "08_teacher_gave"),
    (60.5, 62.4, "sara", "آرین... دارن میان بالا!", "09_sara_coming"),
]
NAMES = {"daniel": "دانیال", "arian": "آرین", "sara": "سارا", "teacher": "آقای معلم", "leader": "رهبر",
         "father": "پدر آرین", "a1": "مرد نقاب‌دار", "a2": "مرد لاغر"}
BW_SHOTS = ("D",)
QUESTION = (67.8, "پدر آرین طرف کیه؟")
STEPS = 59.8           # footsteps on the stairs


def fr(t):
    return int(round(t * FPS)) + 1


def shot_at(t):
    for a, b, s, _ in SHOTS:
        if a <= t < b:
            return s
    return SHOTS[-1][2]
