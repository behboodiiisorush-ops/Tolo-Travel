"""«باران» — the lines (the user records every voice himself), in STORY seconds (0 = first story frame).
In the delivered video the story starts at HEAD = 1 s cover + 4 s hook, so add HEAD for the video time."""
TITLE = "باران"
END = 66.0                    # story length (s); the question card follows
HEAD = 5.0                    # 1 s hook cover + 4 s hook (story 49.5–53.5 s) before the story starts
HOOK = (49.5, 53.5)
QUESTION = ["اگه جای آرین بودی،", "دکمه رو می‌زدی؟"]
FLASH = "۵۰ ثانیه قبل…"       # shown over the first seconds of the story, after the hook

# (start, end, who, text, delivery tags for ElevenLabs/the user)
LINES_RAW = [
    (2.4, 4.4, "lena", "آرین، ببین برفی چقدر آرومه!", "[cheerful]"),
    (7.7, 9.3, "arin", "آسمون چرا این رنگی شده؟", "[uneasy]"),
    (11.6, 13.0, "man", "آآآه!", "[screams in pain]"),
    (15.8, 16.7, "arin", "لنا، بدو!", "[shouting]"),
    (20.4, 21.2, "lena", "برفی!", "[panicked]"),
    (21.3, 22.4, "arin", "لنا، نرو!", "[shouting]"),
    (24.8, 25.6, "lena", "آآآی!", "[screams]"),
    (26.6, 27.5, "arin", "نه! خواهرم بیرونه!", "[desperate, shouting]"),
    (27.6, 28.9, "keeper", "برو عقب! همه‌مون می‌میریم!", "[angry, shouting]"),
    (33.6, 37.6, "lena", "آرین! باز کن! تو رو خدا باز کن!", "[crying, begging]"),
    (39.4, 41.8, "lena", "دستم… داره می‌سوزه…", "[whimpering]"),
    (43.8, 45.6, "woman", "نزدیکش نشو! شاید واگیر داشته باشه!", "[scared, shouting]"),
    (46.3, 48.0, "keeper", "اگه بازش کنی، همه‌مون تمومیم.", "[cold, firm]"),
    (50.9, 51.7, "keeper", "نه!", "[sharp]"),
    (52.4, 56.4, "lena", "آرین… تو قول داده بودی همیشه مواظبم باشی…", "[crying softly]"),
    (60.4, 62.2, "lena", "برفی هم می‌ترسه…", "[whispers]"),
]

# real voice timings (voice.py → voice/placed.json): captions follow the actual lines
import json as _json, os as _os
_P = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "voice", "placed.json")
LINES = LINES_RAW
if _os.path.exists(_P):
    _pl = _json.load(open(_P))
    _n = len(LINES_RAW)
    LINES = [(_pl[str(i + 1)][0],
              min(_pl[str(i + 1)][1] + 0.25, _pl[str(i + 2)][0] - 0.05 if i + 1 < _n else 1e9), *ln[2:])
             for i, ln in enumerate(LINES_RAW)]

NAMES = {"arin": "آرین", "lena": "لنا", "keeper": "مغازه‌دار", "woman": "زن", "man": "مرد رهگذر"}
COL = {"arin": (120, 200, 255), "lena": (255, 160, 190), "keeper": (255, 210, 110), "woman": (200, 255, 170),
       "man": (220, 220, 220)}
