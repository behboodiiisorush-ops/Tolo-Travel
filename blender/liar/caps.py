import os, json
"""«یکی دروغ می‌گه» — POV of «من», the detective. Night, rain, a student dorm in Iran.
Kian fell from the roof. Three people were awake: Mahsa, Mr Rezaei the night guard, Arian (Kian's room-mate).
The clue is in plain sight from the first shot: the roof railing was painted green today («رنگ تازه»).
Every time here is film time (the 4 s hook is added in post, before 0)."""
TITLE = "یکی دروغ می‌گه"
HOOK_SUB = "۳ مظنون. ۱ دروغگو. تو پیداش می‌کنی؟"
END = 113.0
QUESTION = "از اول دیده بودی؟\nتو اول کیو انتخاب کردی؟"

NAMES = {"me": "من", "partner": "همکارم", "mahsa": "مهسا", "rezaei": "آقای رضایی", "arian": "آرین"}

# (start, end, who, text)
LINES = [
    (3.6, 5.8, "partner", "سروان! هنوز نفس می‌کشه!"),
    (6.3, 7.9, "me", "آمبولانس کجاست؟!"),
    (8.3, 9.9, "partner", "پنج دقیقه دیگه!"),
    (12.0, 14.6, "me", "سه نفر امشب بیدار بودن..."),
    (15.4, 17.6, "me", "و یکیشون داره دروغ می‌گه."),
    (18.4, 19.8, "me", "تو کجا بودی؟"),
    (20.2, 24.2, "mahsa", "تا ساعت دوازده کتابخونه بودم. بارون گرفت، تا اینجا دویدم!"),
    (29.4, 30.9, "me", "دویدی؟ زیر بارون؟"),
    (31.3, 32.7, "mahsa", "آ... آره."),
    (36.4, 37.8, "me", "آقای رضایی؟"),
    (38.2, 42.0, "rezaei", "من از این اتاقک تکون نخوردم. داشتم فوتبال می‌دیدم."),
    (42.4, 43.4, "me", "نتیجه؟"),
    (43.8, 46.4, "rezaei", "دو-یک! گل آخر، دقیقه‌ی نود!"),
    (54.4, 55.4, "me", "آرین؟"),
    (55.8, 60.2, "arian", "من کل شب تو اتاق بودم! هدفون سرم بود، هیچی نشنیدم!"),
    (63.4, 65.4, "me", "هم‌اتاقیت بود. ناراحت نیستی؟"),
    (65.8, 68.4, "arian", "معلومه که هستم! ولی من کاری نکردم!"),
    (76.4, 78.6, "me", "مهسا... تو دروغ گفتی."),
    (79.0, 80.8, "me", "ولی قاتل تو نیستی."),
    (81.2, 86.0, "mahsa", "بعد از ساعت ورود اومدم... می‌ترسیدم اخراجم کنن!"),
    (87.0, 89.6, "me", "آرین. دستت رو از جیبت دربیار."),
    (90.0, 91.0, "arian", "چ... چرا؟"),
    (91.4, 92.4, "me", "دربیار!"),
    (99.4, 104.6, "arian", "فقط می‌خواستم گوشیش رو بگیرم... لیز خورد... قسم می‌خورم لیز خورد!"),
    (105.0, 107.4, "partner", "دستاتو بیار جلو."),
]
LINES_SLOT = list(LINES)
# real voice timings (written by mix.py after fitting the recorded/generated lines) drive captions and lips
_vt = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice_times.json")
if os.path.exists(_vt):
    LINES = [(s, e, w, x) for (s, e), (_, _, w, x) in zip(json.load(open(_vt)), LINES_SLOT)]

# shots (film time): where the POV is
ROOF = (0.0, 15.0)            # the roof in the rain; Kian below in the courtyard
LOBBY = (15.0, END)           # the dorm lobby, the three suspects
SHOES = (25.6, 29.2)          # I look down at Mahsa's shoes
TV = (46.6, 50.4)             # I look at the little TV in the guard's booth
POCKET = (59.6, 62.4)         # Arian's right hand slides into his pocket
FREEZE = (68.8, 75.8)         # «قاتل کیه؟ ۳ ۲ ۱»  (motion graphics over a held frame)
PALM = (92.6, 99.0)           # he opens his hand: green paint;  95-99 the flashback to the railing (post)
CUFF = (105.0, 110.0)
SIGN = (10.6, 14.6)           # on the roof: the railing and «رنگ تازه — دست نزنید» (frames reused in the flashback)


def speaking(who, t):
    return any(a <= t <= b for a, b, w, _ in LINES if w == who)
