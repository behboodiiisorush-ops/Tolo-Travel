"""«تایتانیک» — Arian (me, the camera) and Lena on the sinking ship. Same pipeline as blender/armband/.
LINES: (start, end, who, text, voice file in voices/). Beats below are the times film.py / sound.py / post.py share.
Voices (ElevenLabs v4, the 27-voice list): Lena = Amitis, Arian = Javid, officer = Mard, crewman = Farshad,
loudspeaker = Kasra, passenger = Peyman.
"""
FILM_END = 116.0          # cut to black
END = 122.0               # question card until here (post only)

LINES = [
    (2.0, 4.0, "lena", "آرین!", "v01.mp3"),
    (4.4, 7.8, "lena", "این چه صدایی بود؟! کل کشتی لرزید!", "v02.mp3"),
    (8.4, 14.7, "pa", "توجه! توجه! ما به یک کوه یخ برخورد کردیم. همه‌ی مسافران فوراً به عرشه بیایند!", "v03.mp3"),
    (15.2, 19.8, "lena", "آرین، زمین خیسه! آب داره از زیر در میاد تو!", "v04.mp3"),
    (20.2, 23.4, "lena", "مگه نگفته بودن تایتانیک غرق نمی‌شه؟!", "v05.mp3"),
    (23.8, 26.7, "arian", "جلیقه‌ی نجات بپوش! فوراً بریم بیرون!", "v06.mp3"),
    (28.2, 30.9, "arian", "لنا، دستم رو بگیر! بدو!", "v07.mp3"),
    (34.4, 37.3, "lena", "نرده‌ها... قفلشون کردن!", "v08.mp3"),
    (37.7, 41.0, "crew", "مسافران درجه سه این پایین منتظر بمونن!", "v09.mp3"),
    (41.4, 44.9, "arian", "از این‌جا نمی‌تونیم بریم بالا. از راه‌پله‌ها!", "v10.mp3"),
    (46.0, 51.1, "lena", "آب خیلی سرده... پاهام درد می‌کنه!", "v11.mp3"),
    (51.5, 55.2, "arian", "هیچ‌کس توی این آب زیاد دوام نمیاره! حرکت کن!", "v12.mp3"),
    (57.6, 61.6, "lena", "آرین، می‌شنوی؟ اون‌جا موسیقی پخش می‌شه...", "v13.mp3"),
    (62.0, 65.0, "arian", "ارکستر همین‌طوری به نواختن ادامه می‌ده...", "v14.mp3"),
    (65.6, 69.1, "arian", "قایق نجات کافی نیست... برای همه نیست!", "v15.mp3"),
    (69.5, 74.4, "man", "بیست قایق... بیش از دو هزار آدم! خودتون حساب کنید!", "v16.mp3"),
    (74.8, 78.0, "lena", "آرین... کشتی داره به جلو خم می‌شه!", "v17.mp3"),
    (78.6, 82.9, "lena", "نگاه کن! موشک‌ها... کسی میاد کمک؟!", "v18.mp3"),
    (83.3, 86.5, "arian", "اون‌ور یه کشتی هست... ولی جواب نمی‌دن!", "v19.mp3"),
    (86.9, 90.3, "officer", "زن‌ها و بچه‌ها! اول سوار قایق بشن!", "v20.mp3"),
    (90.7, 93.4, "lena", "بیا آرین! هنوز جا هست!", "v21.mp3"),
    (93.8, 97.5, "officer", "تو نه، پسر! تو به اندازه‌ی کافی بزرگ شدی!", "v22.mp3"),
    (97.9, 101.6, "lena", "بدون آرین سوار نمی‌شم!", "v23.mp3"),
    (102.0, 104.8, "arian", "لنا... تو باید بری.", "v24.mp3"),
    (105.2, 109.7, "lena", "نه! یا با من میای... یا همین‌جا می‌مونم!", "v25.mp3"),
    (110.1, 113.6, "officer", "تصمیم بگیر، پسر! داریم قایق رو پایین می‌فرستیم!", "v26.mp3"),
]
NAMES = {"arian": "آرین", "lena": "لنا", "pa": "بلندگوی کشتی", "crew": "خدمه", "man": "یه مسافر", "officer": "افسر"}
QUESTION = "تو آرینی. لنا رو سوار قایق می‌کردی؟"

# beats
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
BLACK = FILM_END

PARTS = {1: (0.0, 23.5), 2: (23.5, 45.0), 3: (45.0, CUT), 4: (CUT, 77.8), 5: (77.8, 96.0), 6: (96.0, FILM_END)}


def speaking(who, t, pad=0.05):
    return any(a - pad <= t <= b + pad for a, b, w, _, _ in LINES if w == who)
