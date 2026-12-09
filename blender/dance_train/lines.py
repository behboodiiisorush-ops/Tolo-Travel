"""«تب رقص» — POV through Arian, a night train in Germany (German signs, Persian dialogue + captions).
A man dances in the aisle with bleeding hands and bites a woman; the bistro bread was poisoned (ergot); the conductor
locks Mom and Lena behind the glass door and uncouples the wagon; the gap over the tracks widens — Arian can pull only
one of them across. Voices: the user records them (takes/<key>.wav); until then effects + captions only."""
import os, subprocess
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = [   # (start, who, text, key, delivery)
    (0.4, "lena", "آرین… اون مرده توی راهرو داره می‌رقصه… دستاش خونیه!", "l1", "[whispers, scared]"),
    (4.8, "arian", "لنا! از راهرو بیا کنار!", "a1", "[shouting]"),
    (6.6, "green", "گازم گرفت! کمک!", "g1", "[screaming in pain]"),
    (9.6, "pa", "توجه! از نون و شیرینی‌های بوفه‌ی قطار نخورید. لطفاً سر جاهاتون بمونید.", "p1", "[calm but urgent, announcement]"),
    (15.3, "mom", "لنا! تو که اون نون رو خوردی!", "m1", "[panicked]"),
    (17.8, "lena", "فقط یه گاز، مامان…", "l2", "[small voice, guilty]"),
    (20.0, "conductor", "همه برید جلو! به همه چی چنگ می‌زنن!", "k1", "[shouting]"),
    (23.6, "arian", "دارن از وسط واگن میان!", "a2", "[panting, terrified]"),
    (25.8, "mom", "بدو آرین! لنا با من!", "m2", "[shouting]"),
    (28.2, "green", "درو ببندید!", "g2", "[frantic]"),
    (29.4, "conductor", "در رو ببند! این مسریه!", "k2", "[shouting, panicked]"),
    (31.4, "mom", "نه! من پرستارم! این ارگوته… یه قارچ توی آرد چاوداره! مسری نیست!", "m3", "[desperate, shouting through glass]"),
    (37.0, "conductor", "برام مهم نیست. واگن رو جدا می‌کنم.", "k3", "[cold, firm]"),
    (40.0, "arian", "مامان و خواهرم اون تون!", "a3", "[desperate shouting]"),
    (42.2, "lena", "آرین… انگشتام داره می‌سوزه…", "l3", "[crying, in pain]"),
    (44.9, "mom", "این از سمّه… دست‌ها سرد می‌شن و می‌سوزن.", "m4", "[shaky, scared]"),
    (48.0, "green", "بچه داره می‌لرزه!", "g3", "[horrified]"),
    (49.6, "conductor", "واگن داره جدا می‌شه. همین الان!", "k4", "[yelling]"),
    (53.4, "arian", "مامان! بپر این‌ور!", "a4", "[screaming]"),
    (55.2, "green", "فاصله خیلی زیاده!", "g4", "[screaming]"),
    (57.0, "conductor", "فقط یکی رو می‌تونی بکشی، پسر!", "k5", "[shouting over the wind]"),
    (59.4, "mom", "لنا رو بگیر. توی بیمارستان خوب می‌شه.", "m5", "[urgent, loving]"),
    (62.5, "lena", "نه! اول مامان!", "l4", "[sobbing]"),
    (63.9, "green", "درست پشت سرشونن!", "g5", "[screaming]"),
    (65.7, "mom", "آرین، عزیزم… خواهرت رو بکش.", "m6", "[softly, tearful]"),
    (68.7, "lena", "مامان رو اونجا ول نکن!", "l5", "[screaming, crying]"),
]
NAMES = {"arian": "آرین", "lena": "لنا", "mom": "مامان", "conductor": "مأمور قطار", "green": "زن ژاکت سبز",
         "pa": "بلندگوی قطار"}
TITLE = "تب رقص"
QUESTION = "کدومو می‌کشی این‌ور؟"
OPTIONS = ("مامان", "لنا")
END = 71.5            # the gap keeps growing: the picture freezes under the question
HOOK_T0 = 52.6        # 4-second hook: the door slides open over the widening gap
# story beats (seconds)
T_PA, T_UP, T_RUN, T_DOOR, T_LEVER, T_CLUNK, T_OPEN = 9.2, 22.0, 22.6, 29.6, 51.0, 51.4, 52.4


def _dur(key, text=""):
    p = os.path.join(HERE, "takes", key + ".wav")
    if not os.path.exists(p):
        return 0.4 + 0.062 * len(text)
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


LINES = [(t, t + _dur(k, text), who, text, k) for t, who, text, k, _ in SCRIPT]
T = {k: a for a, b, w, x, k in LINES}
E = {k: b for a, b, w, x, k in LINES}


def fr(t):
    return int(round(t * FPS)) + 1


def speaking(who, t):
    for a, b, w, x, k in LINES:
        if w == who and a <= t <= b:
            return True
    return False


if __name__ == "__main__":
    prev = 0
    for a, b, w, x, k in LINES:
        print(f"{k:3s} {a:5.1f}-{b:5.1f} {'OVERLAP' if a < prev - 0.3 else ''} {w}: {x}")
        prev = b
