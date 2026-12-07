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
    (1.5, 4.0, "mahsa", "فقط ما دو تا موندیم... بقیه کجان؟", None),
    (5.0, 7.2, "me", "صدا از ته اتوبوس بود. بیا.", None),
    (15.0, 18.2, "kian_rec", "من پشت سرتونم... توی همین اتوبوس.", "../night_bus/voices/kian_2a.mp3"),
    (18.8, 20.6, "mahsa", "از زیر صندلیه!", None),
    (22.0, 24.4, "me", "گوشیِ کیانه... با چسب چسبوندنش.", None),
    (25.0, 27.8, "mahsa", "یعنی از قبل اینجا گذاشتنش؟ قبل از اینکه ما سوار شیم؟", None),
    (29.5, 31.5, "me", "زنگ می‌زنم پلیس. پلیس واقعی.", None),
    (34.5, 36.5, "police", "پلیس، بفرمایید.", None),
    (37.0, 44.0, "me", "یه اتوبوس رو توی جاده نگه داشتن. لباس پلیس تنشون بود... ولی پلیس نبودن. مسافرها کنار یه درخت جا موندن.", None),
    (44.8, 47.5, "police", "آروم باشید. همون‌جا بمونید، گشت رو می‌فرستیم.", None),
    (52.0, 54.0, "mahsa", "دیدی؟ رد شدن... رفتن سمت درخت.", None),
    (61.0, 68.5, "police", "ما اونجاییم. نه درختی هست، نه کسی. امشب هیچ گزارشی از این جاده نداشتیم... اصلاً همچین ایستی نبوده.", None),
    (69.0, 70.5, "me", "ولی ما دیدیمشون!", None),
    (71.0, 73.5, "police", "پسرم... برید خونه.", None),
    (80.0, 82.0, "mahsa", "اون... فهمید.", None),
    (84.0, 86.5, "me", "گوشیِ کیان... یه عکس توشه.", None),
    (91.5, 94.5, "mahsa", "این عکس ماست... از همین امشب.", None),
    (96.0, 99.5, "me", "کسی باورمون نمی‌کنه. پس خودمون می‌ریم.", None),
    (100.5, 102.5, "mahsa", "باشه. با هم.", None),
]
NAMES = {"me": "من", "mahsa": "مهسا", "police": "پلیس — پشت تلفن", "kian_rec": "صدای کیان — از گوشی"}
PHONE = [(76.0, 79.5, "ناشناس", "قانون ۱۳ — گفتم به پلیس نگو.")]
PHOTO = (87.0, 91.0, "ته خط — پارکینگ اتوبوس‌ها")     # photo of the two of us from behind, taken tonight
CALL = (32.0, 34.4)             # ringing, then the police answer
CALL_BACK = (59.0, 60.8)        # the police call back
PATROL = (49.0, 58.0)           # a real police car passes far away, its lights sweep the windows
GET_OFF = (103.5, 112.0)        # we step off into the dark road
QUESTION = "تو بودی خودت دنبالش می‌رفتی؟"
