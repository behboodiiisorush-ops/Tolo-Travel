"""«تایتانیک» — Arian (me, the camera) and Lena on the sinking ship. Same pipeline as blender/armband/.
LINES: (start, end, who, text, voice file in voices/). Beats below are the times film.py / sound.py / post.py share.
Voices (ElevenLabs v4, the 27-voice list): Lena = Amitis, Arian = Javid, officer = Mard, crewman = Farshad,
loudspeaker = Kasra, passenger = Peyman.
"""
STORY_END = 116.0        # film.py works in "story time" (the beats below); frames and sound use real time
FILM_END = 125.66         # real time of the cut to black (the v4 takes are longer: the timeline is stretched)
END = FILM_END + 6.0      # question card until here (post only)

# story time -> real time (piecewise linear; knots = where each line starts)
KNOTS = [(0.0, 0.0), (2.0, 2.0), (4.4, 5.54), (8.4, 10.25), (15.2, 17.09), (20.2, 22.16), (23.8, 26.37), (28.2, 30.77),
         (34.4, 36.97), (37.7, 41.39), (41.4, 45.88), (46.0, 50.48), (51.5, 56.35), (56.4, 61.61), (57.6, 62.81),
         (62.0, 67.21), (65.6, 70.88), (69.5, 75.15), (74.8, 80.45), (78.6, 84.25), (83.3, 89.38), (86.9, 93.16),
         (90.7, 98.51), (93.8, 102.59), (97.9, 106.69), (102.0, 110.8), (105.2, 114.0), (110.1, 119.85),
         (116.0, 125.66), (200.0, 209.66)]


def real(s):
    for (a, ra), (b, rb) in zip(KNOTS, KNOTS[1:]):
        if s <= b:
            return ra + (s - a) * (rb - ra) / (b - a)
    return s + KNOTS[-1][1] - KNOTS[-1][0]


def story(t):
    for (a, ra), (b, rb) in zip(KNOTS, KNOTS[1:]):
        if t <= rb:
            return a + (t - ra) * (b - a) / (rb - ra)
    return t - KNOTS[-1][1] + KNOTS[-1][0]


LINES = [            # real time
    (2.0, 5.39, "lena", "آرین!! آرین!", "v01.mp3"),
    (5.54, 10.1, "lena", "این... این چه صدایی بود؟! کل کشتی لرزید!", "v02.mp3"),
    (10.25, 16.94, "pa", "توجه! توجه! ما به یک کوه یخ برخورد کردیم! همه‌ی مسافران... فوراً به عرشه بیایند!", "v03.mp3"),
    (17.09, 22.01, "lena", "آرین... زمین خیسه! آب داره از زیر در میاد تو!", "v04.mp3"),
    (22.16, 26.22, "lena", "مگه نگفته بودن... تایتانیک غرق نمی‌شه؟!", "v05.mp3"),
    (26.37, 30.18, "arian", "جلیقه‌ی نجات بپوش! زود باش! فوراً بریم بیرون!", "v06.mp3"),
    (30.77, 34.23, "arian", "لنا! دستم رو بگیر! بدو! بدو!", "v07.mp3"),
    (36.97, 41.24, "lena", "نرده‌ها... قفلشون کردن!", "v08.mp3"),
    (41.39, 45.73, "crew", "برگردید عقب! مسافران درجه سه این پایین منتظر بمونن!", "v09.mp3"),
    (45.88, 49.66, "arian", "از این‌جا نمی‌تونیم بریم بالا... لنا! از راه‌پله‌ها!", "v10.mp3"),
    (50.48, 56.2, "lena", "آب... خیلی سرده... آرین، پاهام درد می‌کنه!", "v11.mp3"),
    (56.35, 61.26, "arian", "هیچ‌کس توی این آب زیاد دوام نمیاره! حرکت کن، لنا! حرکت کن!", "v12.mp3"),
    (62.81, 66.88, "lena", "آرین... می‌شنوی؟ اون‌جا موسیقی پخش می‌شه...", "v13.mp3"),
    (67.21, 70.73, "arian", "ارکستر... همین‌طوری به نواختن ادامه می‌ده...", "v14.mp3"),
    (70.88, 75.0, "arian", "قایق نجات کافی نیست... برای همه نیست!", "v15.mp3"),
    (75.15, 80.15, "man", "بیست قایق... بیش از دو هزار آدم! خودتون حساب کنید!", "v16.mp3"),
    (80.45, 83.92, "lena", "آرین!! کشتی داره به جلو خم می‌شه!", "v17.mp3"),
    (84.25, 89.23, "lena", "نگاه کن! موشک‌ها! کسی میاد کمک؟!", "v18.mp3"),
    (89.38, 93.01, "arian", "اون‌ور... یه کشتی هست! ولی جواب نمی‌دن!", "v19.mp3"),
    (93.16, 98.36, "officer", "زن‌ها و بچه‌ها! فقط زن‌ها و بچه‌ها! اول سوار قایق بشن!", "v20.mp3"),
    (98.51, 102.44, "lena", "بیا آرین! بیا! هنوز جا هست!", "v21.mp3"),
    (102.59, 106.32, "officer", "تو نه، پسر! تو به اندازه‌ی کافی بزرگ شدی!", "v22.mp3"),
    (106.69, 110.65, "lena", "نه! بدون آرین سوار نمی‌شم!", "v23.mp3"),
    (110.8, 113.56, "arian", "لنا... تو باید بری.", "v24.mp3"),
    (114.0, 119.7, "lena", "نه!! یا با من میای... یا همین‌جا می‌مونم!", "v25.mp3"),
    (119.85, 123.41, "officer", "تصمیم بگیر، پسر! داریم قایق رو پایین می‌فرستیم!", "v26.mp3"),
]
NAMES = {"arian": "آرین", "lena": "لنا", "pa": "بلندگوی کشتی", "crew": "خدمه", "man": "یه مسافر", "officer": "افسر"}
QUESTION = "تو آرینی. لنا رو سوار قایق می‌کردی؟"

# beats (story time; real(t) gives the film time)
BELL = 0.3                # the lookout bell
CRASH = 1.2               # the iceberg: the whole ship shudders
STAND = 9.0               # I get up from the bunk
VESTS = 24.6              # life jackets on
DOOR = 26.8               # I open the cabin door
RUN = 28.2                # out into the corridor, hand in hand
GATE = 34.0               # the locked gate
BACK = 45.0               # back through the water to the stairs
STAIRS = 51.8             # up the stairs
CUT = 56.4                # cut to the boat deck (dip to black in post)
TILT0 = 58.0              # the deck starts to lean forward
FLARE = 77.8              # distress rockets
BLACK = FILM_END          # real

PARTS = {1: (0.0, 25.5), 2: (25.5, 49.0), 3: (49.0, 61.61), 4: (61.61, 84.0), 5: (84.0, 104.0), 6: (104.0, FILM_END)}   # real


def speaking(who, t, pad=0.05):
    return any(a - pad <= t <= b + pad for a, b, w, _, _ in LINES if w == who)
