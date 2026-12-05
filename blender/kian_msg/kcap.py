"""«پیامِ کیان» — POV آرین in a locked classroom. Every spoken line / phone message (seconds).
who: me (آرین, POV) | sara | danial | kazemi | kian (outside the door) | pa (school loudspeaker)
     | police (110 on the phone) | think (my thought, no lips) | msg (phone message, no lips)"""
LINES_OLD = [
    (2.2, 4.4, "sara", "آرین... شنیدی؟ صدای تیر بود."),
    (4.8, 7.6, "danial", "تیر؟ بابا ترقه‌ست! باز یکی تو دستشویی شیطونی کرده."),
    (7.9, 10.0, "kazemi", "همه بشینید سر جاتون. دانیال، اصلاً خنده‌دار نیست."),
    (11.0, 13.8, "think", "کیان ده دقیقه پیش رفت دستشویی... هنوز برنگشته."),
    (15.2, 16.8, "me", "آقا... این ترقه نیست."),
    (17.0, 20.4, "pa", "توجه! توجه! همه در کلاس‌ها بمانند. درها را قفل کنید. این تمرین نیست."),
    (20.8, 24.0, "kazemi", "همه برید ته کلاس! رو زمین! آرین، دانیال، میزو بذارید پشت در! زود!"),
    (28.6, 30.4, "danial", "ببخشید... فکر کردم ترقه‌ست..."),
    (31.0, 32.8, "sara", "کیان هنوز اون بیرونه..."),
    (33.0, 35.0, "msg", "گروه کلاس — امیر: کجایید؟؟ / رضا: پلیس میاد؟؟"),
    (35.2, 36.8, "msg", "مامان: عزیزم جواب بده تو رو خدا"),
    (37.0, 38.6, "sara", "زنگ بزن ۱۱۰! زنگ بزن!"),
    (38.8, 40.6, "kazemi", "کسی بلند حرف نزنه. گوشی‌ها بی‌صدا."),
    (42.6, 43.8, "police", "پلیس ۱۱۰، بفرمایید."),
    (44.0, 47.6, "me", "مدرسه‌ایم... کلاس طبقه همکف... بیست نفریم. درو بستیم."),
    (47.9, 50.6, "police", "آفرین پسرم. همون‌جا بمونید. پلیس تو راهه. قطع نکن."),
    (51.0, 53.4, "sara", "سه بار به کیان پیام دادم... حتی نمی‌خونه."),
    (59.6, 61.2, "sara", "می‌خواست بیاد تو..."),
    (61.6, 63.0, "danial", "رفت... فکر کنم رفت."),
    (64.4, 66.0, "danial", "آژیر آتیش! باید بریم بیرون!"),
    (66.2, 68.8, "kazemi", "هیچ‌کس بیرون نمی‌ره! شاید همینو می‌خواد!"),
    (70.0, 73.0, "kian", "آرین! آرین! باز کن! منم، کیان! تو رو خدا باز کنید!"),
    (73.2, 74.6, "danial", "کیانه! بازش کنیم!"),
    (74.8, 76.8, "kazemi", "نه! نمی‌دونیم کی باهاشه."),
    (77.0, 79.0, "kian", "تو رو خدا... منو اینجا ول نکنید!"),
    (79.6, 81.4, "msg", "کیان: باز نکن"),
    (81.8, 85.6, "me", "داره داد می‌زنه باز کنید... ولی به من پیام داده باز نکن. یکی کنارشه."),
    (85.9, 87.4, "kazemi", "پس در بسته می‌مونه."),
    (89.4, 92.6, "sara", "دو نفرن... آرین، ما طبقه همکفیم. از پنجره بریم بیرون!"),
    (92.9, 95.4, "police", "الو؟ هنوز اونجایی؟ از جات تکون نخور."),
]
NAMES = {"me": "آرین", "sara": "سارا", "danial": "دانیال", "kazemi": "آقای کاظمی", "kian": "کیان (پشت در)",
         "pa": "بلندگوی مدرسه", "police": "پلیس ۱۱۰", "think": "آرین (تو ذهنش)", "msg": "پیام"}
END_OLD = 97.0
# line lengths (s) of the user's own ElevenLabs take (user_voice/take1.mp3, 5 Dec), cut per line, played untouched
DUR = {0: 3.124, 1: 5.92, 2: 3.688, 3: 3.682, 4: 2.193, 5: 6.16, 6: 5.295, 7: 2.808, 8: 2.594, 11: 2.752, 12: 3.008, 13: 1.743, 14: 5.137, 15: 3.87, 16: 3.383, 17: 1.169, 18: 2.245, 19: 2.055, 20: 2.652, 21: 5.8, 22: 1.607, 23: 1.952, 24: 3.895, 26: 5.775, 27: 1.61, 28: 4.099, 29: 2.883}
TEMPO = 1.0
GAP = 0.2


def _build():
    knots = [(0.0, 0.0)]
    lines = []
    prev_end = 0.0
    for i, (a, b, w, txt) in enumerate(LINES_OLD):
        ko, kn = knots[-1]
        na = kn + (a - ko)                                  # same pace as before since the last knot
        na = max(na, prev_end + GAP)
        d = DUR[i] / TEMPO if i in DUR else (b - a)
        nb = na + max(d, 0.6)
        knots.append((a, na))
        knots.append((b, max(nb, na + (b - a) * 0.6)))
        lines.append((round(na, 3), round(nb, 3), w, txt))
        prev_end = nb if w not in ("msg",) else na
    ko, kn = knots[-1]
    knots.append((END_OLD, kn + (END_OLD - ko)))
    return knots, lines


KNOTS, LINES = _build()
END = KNOTS[-1][1]


def warp(t_old):
    """story clock (old timeline) -> real seconds"""
    for (a0, b0), (a1, b1) in zip(KNOTS, KNOTS[1:]):
        if t_old <= a1:
            return b0 + (t_old - a0) * (b1 - b0) / max(1e-6, a1 - a0)
    return KNOTS[-1][1] + (t_old - KNOTS[-1][0])


def unwarp(t):
    for (a0, b0), (a1, b1) in zip(KNOTS, KNOTS[1:]):
        if t <= b1:
            return a0 + (t - b0) * (a1 - a0) / max(1e-6, b1 - b0)
    return KNOTS[-1][0] + (t - KNOTS[-1][1])
QUESTION = "از پنجره فرار می‌کنی... یا می‌مونی؟"
TITLE = "پیامِ کیان"
SUB = "از نگاه آرین"


def speaking(who, t, pad=0.0):
    return any(a - pad <= t <= b + pad for a, b, w, _ in LINES if w == who)
