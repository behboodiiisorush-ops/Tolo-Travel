"""«آرم‌بند سفید» — Lena and Arian in the city when the war starts; fire falls from the sky, everyone runs to a
war shelter; the soldier at the door lets in only people with a white armband. Lena loses hers when she is hurt.
POV: Arian's eyes (the viewer is Arian; the film ends asking him). No flags, emblems, logos or real places.
LINES: (start, end, who, text, voice file in voices/ or None)
"""
END = 100.0          # film ends at 94.5 (black), question card 95-100 (post only)
FILM_END = 94.5

LINES = [
    (2.0, 4.6, "lena", "آرین، بستنی‌ت داره آب می‌شه!", None),
    (5.2, 6.6, "arian", "بیا، نصفش مال تو.", None),
    (11.0, 12.4, "lena", "این صدای چی بود؟", None),
    (15.6, 18.0, "man", "برید پناهگاه! همه برید پناهگاه!", None),
    (19.0, 21.4, "arian", "لنا، دستمو ول نکن!", None),
    (27.0, 29.6, "lena", "آرین... آرم‌بندت هست؟ فقط اینا رو راه می‌دن.", None),
    (30.0, 31.0, "arian", "هست. بدو!", None),
    (36.2, 38.4, "lena", "پام! آرین... پام!", None),
    (40.4, 42.6, "lena", "آرم‌بندم... سوخت. افتاد توی آتیش.", None),
    (43.0, 45.6, "arian", "اشکال نداره. پاشو بریم، پاشو!", None),
    (53.0, 56.0, "soldier", "فقط آرم‌بند سفید! بقیه برگردید عقب!", None),
    (58.6, 61.0, "arian", "لنا، بیا پشت من. نمی‌بینه.", None),
    (65.0, 67.6, "soldier", "تو! آرم‌بندت کو؟ برو بیرون!", None),
    (68.0, 69.6, "lena", "تو رو خدا... پام زخمیه.", None),
    (71.0, 76.4, "soldier", "اگه می‌خوای این اینجا بمونه، آرم‌بندتو بده به اون... و خودت برو بیرون.", None),
    (80.4, 81.8, "lena", "نه آرین... نده.", None),
    (84.0, 85.0, "soldier", "یک...", None),
    (87.0, 88.0, "soldier", "دو...", None),
]
NAMES = {"arian": "آرین", "lena": "لنا", "soldier": "سرباز دمِ در", "man": "یه مرد"}
QUESTION = "تو آرینی. آرم‌بندتو می‌دادی؟"

# beats used by the scene and the sound
WHISTLE = 9.4          # the first whistle in the sky
FIRE = 10.2            # fire starts falling
RUN = 19.0             # we run
HIT = 33.6             # fire lands next to Lena, she falls
UP = 45.6              # back on our feet, she limps on my shoulder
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
