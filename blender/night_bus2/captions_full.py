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
    (1.5, 4.67, "mahsa", "فقط ما دو تا موندیم... بقیه کجان؟", "mahsa_1.wav"),
    (5.0, 7.82, "me", "صدا از ته اتوبوس بود. بیا.", "me_1.wav"),
    (15.0, 18.2, "kian_rec", "من پشت سرتونم... توی همین اتوبوس.", "../../night_bus/voices/kian_2a.mp3"),
    (18.8, 20.81, "mahsa", "از زیر صندلیه!", "mahsa_2.wav"),
    (22.0, 25.08, "me", "گوشیِ کیانه... با چسب چسبوندنش.", "me_2.wav"),
    (25.4, 29.62, "mahsa", "یعنی از قبل اینجا گذاشتنش؟ قبل از اینکه ما سوار شیم؟", "mahsa_3.wav"),
    (30.0, 31.73, "me", "زنگ می‌زنم پلیس. پلیس واقعی.", "me_3.wav"),
    (34.5, 35.75, "police", "پلیس، بفرمایید.", "police_1.wav"),
    (37.0, 44.31, "me", "یه اتوبوس رو توی جاده نگه داشتن. لباس پلیس تنشون بود... ولی پلیس نبودن. مسافرها کنار یه درخت جا موندن.", "me_4.wav"),
    (44.8, 48.05, "police", "آروم باشید. همون‌جا بمونید، گشت رو می‌فرستیم.", "police_2.wav"),
    (52.0, 55.53, "mahsa", "دیدی؟ رد شدن... رفتن سمت درخت.", "mahsa_4.wav"),
    (61.0, 69.55, "police", "ما اونجاییم. نه درختی هست، نه کسی. امشب هیچ گزارشی از این جاده نداشتیم... اصلاً همچین ایستی نبوده.", "police_3.wav"),
    (69.87, 71.23, "me", "ولی ما دیدیمشون!", "me_5.wav"),
    (71.5, 73.4, "police", "پسرم... برید خونه.", "police_4.wav"),
    (80.0, 81.51, "mahsa", "اون... فهمید.", "mahsa_5.wav"),
    (84.0, 86.58, "me", "گوشیِ کیان... یه عکس توشه.", "me_6.wav"),
    (91.5, 94.45, "mahsa", "این عکس ماست... از همین امشب.", "mahsa_6.wav"),
    (96.0, 98.77, "me", "کسی باورمون نمی‌کنه. پس خودمون می‌ریم.", "me_7.wav"),
    (100.5, 102.08, "mahsa", "باشه. با هم.", "mahsa_7.wav"),
]
NAMES = {"me": "من", "mahsa": "مهسا", "police": "پلیس — پشت تلفن", "kian_rec": "صدای کیان — از گوشی"}
PHONE = [(76.0, 79.5, "ناشناس", "قانون ۱۳ — گفتم به پلیس نگو.")]
PHOTO = (87.0, 91.0, "ته خط — پارکینگ اتوبوس‌ها")     # photo of the two of us from behind, taken tonight
CALL = (32.0, 34.4)             # ringing, then the police answer
CALL_BACK = (59.0, 60.8)        # the police call back
PATROL = (49.0, 58.0)           # a real police car passes far away, its lights sweep the windows
GET_OFF = (103.5, 112.0)        # we step off into the dark road
# music: one ElevenLabs track re-cut by music.py (no new credits), ducked ~-13 dB under every line
MUSIC = "sfx/music_full.wav"   # quiet mysterious bed all film, rises to a hit at 69.4 s (music.py)
# police lines: eleven_v3 with language_code fa (Persian lock, 7 Dec)
# kids' lines (v4, scared/whispered) — me_3 and me_4 kept from the clear neutral take (v4 take was garbled in whisper)
QUESTION = "تو بودی خودت دنبالش می‌رفتی؟"

# ------------------------------------------------------------------ beats used by the scene (film.py) and the sound
ME_STAND, ME_WALK = 7.6, 9.9          # I get up and go to the back
MAHSA_STAND, MAHSA_WALK = 8.6, 10.9
PICK = 14.3                           # picking_up starts; the hand is lowest (pulls the phone) 2.25 s later
SIT_DOWN = (28.2, 29.0)               # I step to the back seat and sit (reverse sit_to_stand from 29.0)
MAHSA_SIT = (28.7, 30.1)
EAR = [(31.9, 32.6, 47.9, 48.6), (59.9, 60.6, 73.3, 74.0)]   # my phone at the ear (up from, at, down from, down)
SWAP = [(30.4, "mine"), (83.9, "kian"), (95.5, "mine")]      # which phone is in my right hand
MAHSA_UP, ME_UP = 102.6, 103.8        # we stand up and get off by the middle door
DOOR_OPEN = 104.0
HOLD = 109.6                          # post holds this frame to the end (rendered frames stop here)
RENDER_LAST = int(round(HOLD * 24)) + 2


def speaking(who, t, pad=0.0):
    return any(a - pad <= t <= b + pad for a, b, w, _, _ in LINES if w == who)
