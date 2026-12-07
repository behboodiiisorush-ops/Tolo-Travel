"""«قانون‌ها — اتوبوس شب ۲» (~2 min, POV of «من»). Only Mahsa and I are left on the dark bus.
Kian's voice came from his phone, taped under the back seat (a recording). We call the real police: nothing was
reported, there was no checkpoint, no tree, nobody. The number answers: rule 13. A photo on Kian's phone is our clue.
We decide to go after it ourselves.  Times in seconds of the film; the 4 s hook is cut in post from HOOK.
LINES: (start, end, who, text, voice file in voices/ or None)."""
END = 117.0
FILM_END = 112.0
TITLE = "قانون‌ها — اتوبوس شب ۲"
HOOK = 15.6                     # Kian's recorded voice, my hand pulls the taped phone from under the back seat

LINES = [
    (1.5, 3.42, "mahsa", "فقط ما دو تا موندیم... بقیه کجان؟", "mahsa_1.wav"),
    (5.0, 6.64, "me", "صدا از ته اتوبوس بود. بیا.", "me_1.wav"),
    (15.0, 18.2, "kian_rec", "من پشت سرتونم... توی همین اتوبوس.", "../night_bus/voices/kian_2a.mp3"),
    (18.8, 19.83, "mahsa", "از زیر صندلیه!", "mahsa_2.wav"),
    (22.0, 24.07, "me", "گوشیِ کیانه... با چسب چسبوندنش.", "me_2.wav"),
    (25.0, 29.19, "mahsa", "یعنی از قبل اینجا گذاشتنش؟ قبل از اینکه ما سوار شیم؟", "mahsa_3.wav"),
    (29.59, 31.32, "me", "زنگ می‌زنم پلیس. پلیس واقعی.", "me_3.wav"),
    (34.5, 35.32, "police", "پلیس، بفرمایید.", "police_1.wav"),
    (37.0, 44.31, "me", "یه اتوبوس رو توی جاده نگه داشتن. لباس پلیس تنشون بود... ولی پلیس نبودن. مسافرها کنار یه درخت جا موندن.", "me_4.wav"),
    (44.8, 47.87, "police", "آروم باشید. همون‌جا بمونید، گشت رو می‌فرستیم.", "police_2.wav"),
    (52.0, 54.48, "mahsa", "دیدی؟ رد شدن... رفتن سمت درخت.", "mahsa_4.wav"),
    (61.0, 69.47, "police", "ما اونجاییم. نه درختی هست، نه کسی. امشب هیچ گزارشی از این جاده نداشتیم... اصلاً همچین ایستی نبوده.", "police_3.wav"),
    (69.87, 70.86, "me", "ولی ما دیدیمشون!", "me_5.wav"),
    (71.26, 72.73, "police", "پسرم... برید خونه.", "police_4.wav"),
    (80.0, 81.08, "mahsa", "اون... فهمید.", "mahsa_5.wav"),
    (84.0, 85.55, "me", "گوشیِ کیان... یه عکس توشه.", "me_6.wav"),
    (91.5, 92.92, "mahsa", "این عکس ماست... از همین امشب.", "mahsa_6.wav"),
    (96.0, 98.43, "me", "کسی باورمون نمی‌کنه. پس خودمون می‌ریم.", "me_7.wav"),
    (100.5, 102.01, "mahsa", "باشه. با هم.", "mahsa_7.wav"),
]
NAMES = {"me": "من", "mahsa": "مهسا", "police": "پلیس — پشت تلفن", "kian_rec": "صدای کیان — از گوشی"}
PHONE = [(76.0, 79.5, "ناشناس", "قانون ۱۳ — گفتم به پلیس نگو.")]
PHOTO = (87.0, 91.0, "ته خط — پارکینگ اتوبوس‌ها")     # photo of the two of us from behind, taken tonight
CALL = (32.0, 34.4)             # ringing, then the police answer
CALL_BACK = (59.0, 60.8)        # the police call back
PATROL = (49.0, 58.0)           # a real police car passes far away, its lights sweep the windows
GET_OFF = (103.5, 112.0)        # we step off into the dark road
QUESTION = "تو بودی خودت دنبالش می‌رفتی؟"
