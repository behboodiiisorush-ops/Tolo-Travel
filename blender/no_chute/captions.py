"""Lines of «بدون چتر» (story seconds, 0 = first story frame).  Speakers: Me (Arin, POV), Kian (his cousin),
Guard (Arin's big bodyguard), Pilot (over the cabin speaker).  The film ends at END with the question card."""

TITLE = "بدون چتر"
END = 32.4
QUESTION = "الان باید چیکار کرد؟"

# (start, end, speaker, text, delivery tag for the voice script)
LINES_RAW = [
    (1.0, 3.4, "Kian", "آرین! امروز بالاترین پرش عمرمونه!", "[excited]"),
    (3.9, 5.8, "Me", "فقط قبلش همه‌چی رو چک کنیم، باشه؟", "[calm]"),
    (7.0, 10.0, "Pilot", "ارتفاع چهار هزار متر. آماده‌ی پرش باشید.", "[calm]"),
    (12.0, 14.6, "Guard", "آقا آرین، اول بند سینه، بعد بندای پا.", "[deep, serious]"),
    (15.0, 16.2, "Me", "باشه، الان می‌بندم.", "[calm]"),
    (19.6, 21.0, "Kian", "بیا لب در، اینو ببین!", "[excited]"),
    (24.0, 25.4, "Me", "وای... چقدر بلنده!", "[amazed]"),
    (26.4, 28.2, "Me", "کیان، وایسا! هنوز چترم رو نبستم!", "[scared]"),
    (28.8, 30.6, "Kian", "می‌دونم... همه‌چی مال من میشه.", "[cold, whispers]"),
    (30.7, 31.4, "Guard", "نه!!", "[shouting]"),
    (31.4, 32.4, "Me", "آآآه!", "[screams]"),
]
import json as _json, os as _os
_P = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "voice", "placed.json")
LINES = LINES_RAW
if _os.path.exists(_P):
    _pl = _json.load(open(_P))
    _n = len(LINES_RAW)
    LINES = [(_pl[str(i + 1)][0], min(_pl[str(i + 1)][1] + 0.25, _pl[str(i + 2)][0] - 0.05 if i + 1 < _n else 1e9),
              *ln[2:]) for i, ln in enumerate(LINES_RAW)]
CAPTIONS = [(a, b, w, t) for a, b, w, t, _ in LINES]
