"""«پرواز بی‌بازگشت» — a «مدرسه‌ی گروگان‌ها» special, ~175 s POV through Arian (aisle seat 6C) on a school-trip flight
Mashhad -> Tehran (the user, 2026-12-06). Two naive young men (Kaveh, Bardia) take the plane with one knife and want to
go to New York; the plane has fuel only to Tehran, maybe Dubai. Arguments, a fight, the knife ends up in my hand, the
fuel runs out over a sea of unknown islands -> question card. Voices: ElevenLabs (eleven_v4), see VOICE below.
Start times are wishes: retime.py pushes lines apart to their real lengths and writes timing.json, which the scene,
audio and post read (T(fn) = start of a line)."""
import json, os
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = {   # fixed voices (blender/voices/VOICES.md)
    "arian": "yPRQMUW8csecd8blHFfA", "daniel": "4Uw730VKF274NsJJmpdv", "sara": "RBEKbcQ62sKk2tsmPsAU",
    "teacher": "UTG6yGbLJfJMpcozj8a5", "s4": "btWlswzMAoBbSI0PWhbz",
    "kaveh": "zfBanOXcD2coG8ktbXsn", "bardia": "4COD2AbGomb4Znu8FPyr",
    "captain": "A61IUh0giTaWzZ84XQwV", "attendant": "qGncbnqZ2F51o1JHj2RD",
}
NAMES = {"arian": "آرین", "daniel": "دانیال", "sara": "سارا", "teacher": "آقای معلم", "s4": "بهراد",
         "kaveh": "کاوه", "bardia": "بردیا", "captain": "خلبان (بلندگو)", "attendant": "مهماندار"}
# (wished start, who, text, file, ElevenLabs tags)
SCRIPT = [
    (6.5, "captain", "مسافران عزیز، سلام. به پرواز مشهد به تهران خوش آمدید. زمان پرواز حدود یک ساعت و ده دقیقه است.", "01_captain_welcome", "[calm, professional, airplane announcement]"),
    (15.0, "daniel", "یه ساعت و ده دقیقه؟ من تا تهران دو تا ساندویچ می‌خورم.", "02_daniel_sandwich", "[joking, cheerful]"),
    (18.6, "sara", "تو همیشه گشنه‌ای دانیال.", "03_sara_hungry", "[laughs softly, teasing]"),
    (24.0, "attendant", "چای، قهوه، آبمیوه؟", "04_att_tea", "[friendly, polite]"),
    (26.2, "daniel", "دو تا ساندویچ، لطفاً!", "05_daniel_two", "[cheerful]"),
    (30.0, "kaveh", "بردیا... مطمئنی؟ من می‌ترسم.", "06_kaveh_sure", "[whispers, nervous]"),
    (33.2, "bardia", "هیس! وقتی چراغ کمربند خاموش شد. نیویورک، یادت نره.", "07_bardia_ny", "[whispers, tense]"),
    (38.0, "arian", "دانیال... اون پسره توی آستینش یه چاقو داره.", "08_arian_knife", "[whispers, alarmed]"),
    (41.6, "daniel", "چاقو؟ توی هواپیما؟ خواب دیدی.", "09_daniel_dream", "[whispers, doubtful]"),
    (47.5, "bardia", "هیچ‌کس تکون نخوره! همه بشینید سر جاتون!", "10_bardia_nomove", "[shouting, aggressive]"),
    (51.5, "attendant", "تو رو خدا... آروم باش... هر چی بخوای!", "11_att_please", "[terrified, crying]"),
    (55.0, "bardia", "در کابین خلبان رو باز کن. همین الان!", "12_bardia_door", "[shouting, threatening]"),
    (58.2, "kaveh", "بردیا... دستم داره می‌لرزه...", "13_kaveh_shake", "[scared, shaky]"),
    (60.6, "bardia", "کاوه، ساکت! برو جلو!", "14_bardia_go", "[angry, hissing]"),
    (66.5, "captain", "مسافران عزیز... لطفاً آرامش خود را حفظ کنید. به درخواست این دو نفر... مسیر ما به سمت نیویورک تغییر کرد.", "15_captain_ny", "[tense, shaky, airplane announcement]"),
    (76.6, "sara", "نیویورک؟! این هواپیما تا نیویورک؟", "16_sara_ny", "[shocked, scared]"),
    (80.0, "teacher", "بچه‌ها، سرتون پایین. هیچ کاری نکنید.", "17_teacher_down", "[whispers, firm]"),
    (85.5, "teacher", "آقا! گوش کن! این هواپیما برای یه پرواز کوتاه سوخت گرفته. تا نیویورک نمی‌رسه!", "18_teacher_fuel", "[loud, urgent]"),
    (91.0, "bardia", "بشین سر جات! ما همه‌چی رو حساب کردیم!", "19_bardia_sit", "[shouting, angry]"),
    (94.5, "kaveh", "بردیا... خلبان می‌گه سوخت فقط تا تهرانه... شاید به زور تا دبی!", "20_kaveh_dubai", "[panicked]"),
    (99.8, "bardia", "دبی؟! ما گفتیم نیویورک! بهش بگو بره!", "21_bardia_dubai", "[furious, shouting]"),
    (103.2, "kaveh", "تو گفتی سوخت هست! تو گفتی همه‌چی آماده‌ست!", "22_kaveh_youSaid", "[shouting, crying]"),
    (106.6, "bardia", "خفه شو کاوه!", "23_bardia_shut", "[screaming]"),
    (109.2, "s4", "الان! بگیریدش!", "24_behrad_now", "[shouting, brave]"),
    (116.5, "sara", "آرین! چاقو! زیر پاته!", "25_sara_knife", "[screaming]"),
    (121.0, "kaveh", "بدش به من! بدش به من بچه!", "26_kaveh_give", "[shouting, desperate]"),
    (124.2, "arian", "نه! جلوتر نیا!", "27_arian_no", "[shouting, scared but firm]"),
    (126.6, "daniel", "آقا معلم! بگیرش!", "28_daniel_grab", "[shouting]"),
    (134.5, "captain", "سوخت تموم شد! موتورها دارن خاموش می‌شن! همه کمربندها رو ببندید!", "29_captain_empty", "[shouting, urgent, airplane announcement]"),
    (141.0, "kaveh", "ما فقط می‌خواستیم بریم... نمی‌خواستیم این‌جوری بشه...", "30_kaveh_sorry", "[crying, broken]"),
    (150.0, "daniel", "آرین... نگاه کن... اون پایین... جزیره‌ست!", "31_daniel_island", "[scared, pointing]"),
    (154.4, "arian", "این جزیره‌ها... روی هیچ نقشه‌ای نیستن...", "32_arian_map", "[whispers, stunned]"),
    (159.2, "captain", "آماده‌ی فرود اضطراری! سرها پایین! سرها پایین!", "33_captain_brace", "[shouting, airplane announcement]"),
]
QUESTION_TEXT = "کی از اول می‌دونست اون جزیره اونجاست؟"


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


END = _E["33_captain_brace"] + 9.0
QUESTION = (END - 4.6, QUESTION_TEXT)


def fr(t):
    return int(round(t * FPS)) + 1
