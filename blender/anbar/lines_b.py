"""«انبار آتش‌گرفته» v2 — ONE image: POV of «من» trapped in the burning carton warehouse, my phone in my right hand
(call with آرین, battery dying 5% -> 0%). آرین is only a voice on the phone, never seen. Times fitted to the takes."""
import json, os
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = {"me": "Mn0jJ3FC9Ijz7lQe8ELI", "arian": "yPRQMUW8csecd8blHFfA"}   # VOICES.md: Arash / Danesh (27 list)
NAMES = {"me": "من", "arian": "آرین"}
NODE = ["hIaLgDppWHYQgcUFryJg", "3PDiu4Q7Ah99oSDr56Xx", "qLamUbCBcYiyB6txrtYE", "6G0G6Miwp9NLj9HDkinD",
        "IPtocHhtlrrpvIcS96iV", "V1F95JBxDg9PzjhVMW9K", "LG0lRfprZcqqEeTCcKYk", "hkjvJjvPD6tOL8Nr6hIS",
        "VP8F2h6s7NnOzyjP00jv", "TfdukDS3hhogBpdWTuHT", "CXncIE3jVJDn89nPzXEq", "FiJfRshjKY16NZDhe740",
        "v4ULODhcBnrLXani78x3", "s5WBNBOkN9NlpKeZEEdo"]
SCRIPT = [   # (wished start, who, file, v3 prompt with tags)
    (0.8, "me", "b01_me_cant_see", "[panicking] [coughing] آرین! آرین! صدامو داری؟! [crying] هیچی نمی‌بینم!"),
    (5.0, "arian", "b02_arian_where", "[shouting] [scared] کجایی؟! هنوز توی انباری؟!"),
    (8.4, "me", "b03_me_smoke", "[coughing] [breathless] آره! همه‌جا دوده... [crying] نفسم بالا نمیاد!"),
    (13.2, "arian", "b04_arian_map", "[urgent] [fast] گوش کن! نقشه‌ی انبار جلومه. قفسه‌ی آبی رو می‌بینی؟!"),
    (18.6, "me", "b05_me_blue", "[breathless] آبی؟ [excited] آره! آره! پیداش کردم!"),
    (22.2, "arian", "b06_arian_down", "[shouting] خم شو! دود بالاست! صاف برو جلو، سریع!"),
    (31.5, "me", "b07_me_blocked", "[shouting] نه! نه! قفسه ریخت پایین! راهم بسته شد!"),
    (35.2, "arian", "b08_arian_answer", "[desperate] [shouting] چی شد؟! جواب بده! حالت خوبه؟!"),
    (39.0, "me", "b09_me_two", "[coughing] [scared] آرین... گوشیم دو درصد شارژ داره!"),
    (43.4, "arian", "b10_arian_knock", "[panicked] [fast] پس گوش کن! سمت چپت یه در هست! من از بیرون می‌کوبم، دنبال صدا بیا!"),
    (53.5, "me", "b11_me_hear", "[gasping] می‌شنوم! [crying] صداتو می‌شنوم!"),
    (57.0, "arian", "b12_arian_closer", "[shouting] نزدیکی! وای نسا! ادامه بده!"),
    (61.5, "me", "b13_me_one", "[scared] [breathing heavily] فقط یک درصد مونده! آرین... قطع نکن!"),
    (66.0, "arian", "b14_arian_left", "[shouting] [desperate] دستگیره! دست چپت! الان بکش!"),
]
CAPTION = {fn: p.split("] ")[-1] if False else __import__("re").sub(r"\[[^\]]*\]\s*", "", p).strip() for _, _, fn, p in SCRIPT}
QUESTION_TEXT = "اگه گوشیت فقط ۱٪ شارژ داشت، به کی زنگ می‌زدی؟"


def _timing():
    p = os.path.join(HERE, "timing_b.json")
    return json.load(open(p)) if os.path.exists(p) else {}


_TM = _timing()
LINES = []
for t0, who, fn, p in SCRIPT:
    text = CAPTION[fn]
    a, b = _TM.get(fn, (t0, t0 + 0.085 * len(text)))
    LINES.append((a, b, who, text, fn))
_T = {fn: a for a, b, who, text, fn in LINES}
_E = {fn: b for a, b, who, text, fn in LINES}


def T(fn):
    return _T[fn]


def E(fn):
    return _E[fn]


END = 80.0
