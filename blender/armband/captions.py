"""«آرم‌بند سفید» — Lena and Arian in the city when the war starts; fire falls from the sky, everyone runs to a
war shelter; the soldier at the door lets in only people with a white armband. Lena loses hers when she is hurt.
POV: Arian's eyes (the viewer is Arian; the film ends asking him). No flags, emblems, logos or real places.
LINES: (start, end, who, text, voice file in voices/ or None)
"""
END = 100.0          # film ends at 94.5 (black), question card 95-100 (post only)
FILM_END = 94.5

LINES = [
    (1.6, 5.3, "lena", "آرین! بستنیت داره آب می‌شه!", "lena_1.mp3"),
    (5.4, 8.1, "arian", "بیا، نصفش مال تو!", "arian_1.mp3"),
    (10.6, 13.7, "lena", "این... این صدای چی بود؟!", "lena_2.mp3"),
    (15.6, 18.1, "man", "برید پناهگاه! همه برید پناهگاه!", "man_1.mp3"),
    (19.0, 21.2, "arian", "لنا! دستمو ول نکن!", "arian_2.mp3"),
    (24.6, 29.8, "lena", "آرین! آرم‌بندت هست؟! فقط اینا رو راه می‌دن!", "lena_3.mp3"),
    (30.0, 32.5, "arian", "هست! بدو! بدو!", "arian_3.mp3"),
    (35.8, 40.0, "lena", "آی! پام! آرین... پام!", "lena_4.mp3"),
    (40.2, 44.9, "lena", "آرم‌بندم... سوخت! افتاد توی آتیش!", "lena_5.mp3"),
    (45.0, 47.4, "arian", "اشکال نداره! پاشو بریم! پاشو!", "arian_4.mp3"),
    (53.0, 56.0, "soldier", "فقط آرم‌بند سفید! بقیه برگردید عقب!", "soldier_1.mp3"),
    (58.4, 61.2, "arian", "لنا! بیا پشت من... نمی‌بینه!", "arian_5.mp3"),
    (65.0, 67.6, "soldier", "تو! آرم‌بندت کو؟ برو بیرون!", "soldier_2.mp3"),
    (68.0, 70.4, "lena", "تو رو خدا! پام زخمیه!", "lena_6.mp3"),
    (71.0, 77.9, "soldier", "اگه می‌خوای این اینجا بمونه، آرم‌بندتو بده به اون... و خودت برو بیرون.", "soldier_3.mp3"),
    (80.2, 83.1, "lena", "نه آرین... نه! نده!", "lena_7.mp3"),
    (84.0, 85.2, "soldier", "یک...", "soldier_4.mp3"),
    (87.0, 88.4, "soldier", "دو...", "soldier_5.mp3"),
]
NAMES = {"arian": "آرین", "lena": "لنا", "soldier": "سرباز دمِ در", "man": "یه مرد"}
QUESTION = "تو آرینی. آرم‌بندتو می‌دادی؟"

# beats used by the scene and the sound
WHISTLE = 9.4          # the first whistle in the sky
FIRE = 10.2            # fire starts falling
RUN = 19.0             # we run
HIT = 33.6             # fire lands next to Lena, she falls
UP = 47.4              # back on our feet, she limps on my shoulder
DOOR = 50.0            # the shelter door and the barrier
PAST = 61.6            # I am past the barrier, Lena hides behind me
SEEN = 64.6            # the soldier sees her
BAND = 78.0            # I look at my armband, my hand starts to pull it off
COUNT = (84.0, 87.0, 89.6)   # one... two... (cut to black before three)
BLACK = 89.6

# render parts (camera holds at the boundaries)
PARTS = {1: (0.0, 19.0), 2: (19.0, 33.6), 3: (33.6, 50.0), 4: (50.0, 64.6), 5: (64.6, FILM_END)}


def speaking(who, t, pad=0.0):
    return any(a - pad <= t <= b + pad for a, b, w, _, _ in LINES if w == who)
