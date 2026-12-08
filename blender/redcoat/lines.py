"""«مرد کاپشن قرمز» — POV, the «مدرسه‌ی گروگان‌ها» / «سایه‌ها» look (puppets in Cycles toon, fisheye in post).
One narrator («من»), recorded by the user (takes/<key>.wav). Six places: the airport gate, the café, the street (he is
only in the shop window), the hotel front (the grey car will not open), my phone (a photo of me, from behind, now),
the hotel corridor (my own phone rings inside the room while it rings in my hand). Ends with a question."""
import os, subprocess
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = [   # (start, text, key, delivery)
    (0.8, "سومین باره امروز دیدمش... همون مرد با کاپشن قرمز.", "n1", "[nervous] [quiet]"),
    (4.8, "اولی توی فرودگاه بود، کنار گیت پروازم. فقط از کنارم رد شد. فکر کردم اتفاقه.", "n2", "[uneasy]"),
    (10.6, "دومی توی کافه بود. پشت میز روبرو نشسته بود و داشت دقیقاً همون‌طوری به گوشی نگاه می‌کرد که من نگاه می‌کردم. اون موقع دلم لرزید.", "n3", "[tense]"),
    (20.0, "سومی الان دقیقاً پشت سرمه. برگشتم نگاه کردم... نبود. ولی توی انعکاس شیشه‌ی مغازه دیدمش. اون‌جا وایساده بود و داشت به گوشی من نگاه می‌کرد. گوشی من.", "n4", "[scared] [whispers]"),
    (32.6, "برگشتم هتل. جلو در هتل، همون ماشین خاکستری وایساده بود. سوئیچ رو زدم... در باز نشد.", "n5", "[shaky] [panicked]"),
    (39.8, "همون لحظه یه پیام اومد... عکس جدیدی به گالریت اضافه شد. بازش کردم. عکس خودم بود. همین الان. از پشت سرم. توی راهرو.", "n6", "[whispers] [terrified]"),
    (48.4, "در اتاق رو باز کردم... از توی اتاق صدای گوشی خودم می‌اومد. در حالی که گوشی توی دستم بود... و داشت زنگ می‌خورد. شماره ناشناس.", "n7", "[whispers] [panicked]"),
    (57.4, "اگه تو بودی چی کار می‌کردی؟", "n8", "[quiet] [serious]"),
]
TITLE = "مرد کاپشن قرمز"
QUESTION = "اگه تو بودی چی کار می‌کردی؟"
OPTIONS = ("در رو باز می‌کردم", "زنگ می‌زدم پلیس", "از راهرو فرار می‌کردم")
HOOK_T0 = 24.6        # 4-second hook: the shop window — he is right behind me, looking at my phone
# the six places (start times; the narration is fitted to them)
T_AIR, T_CAFE, T_STREET, T_HOTEL, T_PHONE, T_HALL = 0.0, 10.2, 19.6, 32.2, 39.4, 47.8
END = 60.0


def _dur(key, text=""):
    p = os.path.join(HERE, "takes", key + ".wav")
    if not os.path.exists(p):
        return 0.5 + 0.068 * len(text)
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


LINES = [(t, t + _dur(k, x), "me", x, k) for t, x, k, _ in SCRIPT]
NAMES = {"me": "من"}


def fr(t):
    return int(round(t * FPS)) + 1
