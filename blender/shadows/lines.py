"""«سایه‌ها» — POV through Arian (the «مدرسه‌ی گروگان‌ها» look: puppets, Cycles toon, camera in Arian's head, fisheye).
Arian stands on the roof of a one-storey building; Lena is down in the empty yard; black shadow-figures come at her from
every side. He throws her the rope, a shadow grabs her foot, he grabs her hand — her foot slips, she hangs from his
hand alone... and a shadow is coming at him from behind. Let go of her, or fight it?
Voices: the user records them (takes/<key>.wav); until then the film has effects only and captions."""
import os, subprocess
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = [   # (start, who, text, key, delivery)  — the user records every line himself (8 Dec)
    (1.0, "lena", "آرین؟... آرین، کجایی؟", "l1", "[scared] [calling out]"),
    (4.6, "arian", "لنا! اینجام، بالا! بیا سمت دیوار!", "a1", "[shouting] [urgent]"),
    (9.6, "lena", "آرین... اونا چین؟!", "l2", "[terrified]"),
    (12.0, "arian", "نگاشون نکن! فقط بدو!", "a2", "[shouting]"),
    (16.6, "arian", "طنابو بگیر! محکم!", "a3", "[shouting] [urgent]"),
    (21.3, "lena", "آرین! پامو گرفت!", "l3", "[screaming]"),
    (23.6, "arian", "دستمو بگیر... بیا بالا!", "a4", "[straining] [out of breath]"),
    (26.1, "lena", "آرین! پام لیز خورد... ولم نکن!", "l4", "[screaming] [crying]"),
    (29.4, "arian", "یکی... یکی پشت سرمه.", "a5", "[whispers] [terrified]"),
    (31.55, "lena", "آرین؟! دستمو ول نکن... خواهش می‌کنم!", "l5", "[crying] [begging]"),
    (35.0, "arian", "اون داره میاد... محکم بگیر!", "a6", "[panicked] [breathing hard]"),
]
NAMES = {"arian": "آرین", "lena": "لنا"}
TITLE = "سایه‌ها"
QUESTION = "دستش رو ول می‌کنی یا زامبی رو می‌کشی؟"
OPTIONS = ("ولش می‌کنم", "زامبی رو می‌کشم")
END = 37.0            # the zombie right behind me: the picture freezes under the question
HOOK_T0 = 25.9        # 4-second hook: her foot slips, I turn — a shadow behind me


def _dur(key, text=""):
    p = os.path.join(HERE, "takes", key + ".wav")          # the user's own recordings, when they arrive
    if not os.path.exists(p):
        return 0.4 + 0.075 * len(text)
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


LINES = [(t, t + _dur(k, text), who, text, k) for t, who, text, k, _ in SCRIPT]
T = {k: a for a, b, w, x, k in LINES}
E = {k: b for a, b, w, x, k in LINES}


def fr(t):
    return int(round(t * FPS)) + 1
