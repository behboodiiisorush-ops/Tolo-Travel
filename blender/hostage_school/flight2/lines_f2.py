"""«پرواز بی‌بازگشت ۲ — جزیره» (STORY.md), ~3 min POV through Arian, straight after the impact of part 1:
the flooded cabin, the escape slide, the beach, the runway under the sand, Kaveh's confession, the night, the radio,
Bardia at the water. Voices: the fixed ElevenLabs voices of part 1 (eleven_v4), the radio is MohammadHossein (only the 27 fixed voices).
Start times are wishes: retime.py pushes lines apart to their real lengths -> timing.json."""
import json, os
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = {   # fixed voices (blender/voices/VOICES.md)
    "arian": "yPRQMUW8csecd8blHFfA", "daniel": "4Uw730VKF274NsJJmpdv", "sara": "RBEKbcQ62sKk2tsmPsAU",
    "teacher": "UTG6yGbLJfJMpcozj8a5", "s4": "btWlswzMAoBbSI0PWhbz",
    "kaveh": "zfBanOXcD2coG8ktbXsn", "bardia": "4COD2AbGomb4Znu8FPyr",
    "captain": "A61IUh0giTaWzZ84XQwV", "attendant": "qGncbnqZ2F51o1JHj2RD",
    "radio": "qIzr1Kq6CyeYNQkLnWy4",   # MohammadHossein (only the 27 fixed voices, the user 2026-12-07)
}
NAMES = {"arian": "آرین", "daniel": "دانیال", "sara": "سارا", "teacher": "آقای معلم", "s4": "بهراد",
         "kaveh": "کاوه", "bardia": "بردیا", "captain": "خلبان", "attendant": "مهماندار", "radio": "بی‌سیم"}
# scene starts (wishes; retime keeps the order)
SC_CABIN, SC_SLIDE, SC_BEACH, SC_RUNWAY, SC_CONFESS, SC_NIGHT, SC_END = 0.0, 17.0, 40.0, 66.0, 94.0, 126.0, 158.0
SCRIPT = [
    (4.0, "daniel", "آرین! آرین پاشو! آب داره میاد بالا!", "01_daniel_wake", "[shouting, panicked]"),
    (8.6, "arian", "رسیدیم؟", "02_arian_arrived", "[dazed, weak]"),
    (11.2, "sara", "زنده‌ایم. فقط همینو بدون. زنده‌ایم.", "03_sara_alive", "[crying, relieved, shaky]"),
    (19.5, "attendant", "آروم! یکی یکی! کفشاتونو دربیارین، بپرین!", "04_att_jump", "[shouting, commanding]"),
    (26.5, "teacher", "تو با من میای. یه قدم اشتباه برداری، خودم می‌ندازمت تو آب.", "05_teacher_kaveh", "[angry, threatening, low voice]"),
    (32.6, "kaveh", "باشه... باشه. دستمو ول کن، فرار نمی‌کنم. کجا برم؟", "06_kaveh_ok", "[scared, defeated]"),
    (43.0, "captain", "سرشماری کنین. همه رو بشمارین.", "07_captain_count", "[weak, in pain, breathing hard]"),
    (48.0, "attendant", "هفتاد و هفت... هفتاد و هشت نفر بودیم.", "08_att_count", "[worried, counting slowly]"),
    (53.5, "s4", "بردیا نیست.", "09_behrad_missing", "[alarmed, quiet]"),
    (58.5, "daniel", "تو آب نیست... من دیدمش، اول از همه پرید.", "10_daniel_jumped", "[uneasy, confused]"),
    (69.0, "sara", "آرین... این ماسه نیست. این آسفالته.", "11_sara_asphalt", "[whispers, surprised]"),
    (74.0, "arian", "خط باند... یکی اینجا باند ساخته.", "12_arian_runway", "[stunned]"),
    (78.5, "teacher", "هیچ جزیره‌ای این وسط باند نداره. هیچ نقشه‌ای همچین جایی رو نشون نمی‌ده.", "13_teacher_map", "[serious, uneasy]"),
    (86.0, "captain", "برای همین سوختمون دقیقاً همین‌جا تموم شد.", "14_captain_fuel", "[quietly, ominous]"),
    (97.0, "arian", "نیویورک نبود، نه؟ از اول اینجا بود.", "15_arian_notny", "[cold, accusing]"),
    (101.5, "kaveh", "یه کاغذ بهم دادن. یه عدد روش بود. گفتن هواپیما رو برسون به این عدد، بقیه‌اش با ما.", "16_kaveh_paper", "[ashamed, slowly, after a pause]"),
    (110.5, "daniel", "کی؟ کیا بهت گفتن؟", "17_daniel_who", "[urgent, clearly]"),
    (112.5, "kaveh", "نمی‌دونم! صورتشونو ندیدم! بردیا خیال می‌کرد داریم می‌ریم نیویورک... من بهش نگفتم.", "18_kaveh_dontknow", "[crying, desperate]"),
    (120.0, "sara", "تو هشتاد نفرو آوردی وسط دریا، به خاطر یه عدد؟", "19_sara_number", "[angry, disgusted]"),
    (133.5, "s4", "برق... اونجا برق هست.", "20_behrad_power", "[whispers, scared]"),
    (137.0, "teacher", "هیچ‌کس تکون نخوره.", "21_teacher_still", "[whispers, firm]"),
    (143.5, "radio", "پرواز چهار، دو، هفت. خوش اومدین. خیلی وقته منتظرتون بودیم.", "22_radio_welcome", "[calm, slow, mysterious, over a crackling radio]"),
]
QUESTION_TEXT = "اگه اون صدا تو رو صدا می‌زد، می‌رفتی؟"


def _timing():
    p = os.path.join(HERE, "timing.json")
    return json.load(open(p)) if os.path.exists(p) else {}


_TM = _timing()
LINES = []
for t0, who, text, fn, tags in SCRIPT:
    a, b = _TM.get(fn, (t0, t0 + 0.09 * len(text)))
    LINES.append((a, b, who, text, fn))
_T = {fn: a for a, b, who, text, fn in LINES}
_E = {fn: b for a, b, who, text, fn in LINES}


def T(fn):
    return _T[fn]


def E(fn):
    return _E[fn]


END = _E["22_radio_welcome"] + 15.0      # Bardia at the water (7 s), black, the question card
QUESTION = (END - 4.6, QUESTION_TEXT)


def fr(t):
    return int(round(t * FPS)) + 1
