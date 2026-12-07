"""Lines of «ایستگاه آخر» (story seconds, 0 = first story frame).  Speakers: Me (Arin, POV), Nina, PA
(female loudspeaker voice of the depot).  The film ends at END with the question card."""

TITLE = "ایستگاه آخر"
END = 52.0
QUESTION = "باید چیکار کنیم؟"

# (start, end, speaker, text, delivery tag for the voice script)
LINES_RAW = [
    (1.5, 3.4, "Nina", "آرین، فقط یه ایستگاه دیگه مونده.", "[tired]"),
    (4.0, 5.6, "Me", "آره... امشب همه چقدر خسته‌ان.", "[calm]"),
    (9.2, 10.8, "Nina", "آرین... اون آقاهه خوابش برد.", "[whispers]"),
    (12.2, 13.6, "Me", "همه... همه خوابیدن!", "[scared]"),
    (15.4, 16.8, "Nina", "راننده هم خوابیده!", "[panicked]"),
    (17.6, 19.4, "Nina", "آرین، الان چیکار کنیم؟!", "[shouting]"),
    (19.8, 21.4, "Me", "آقا! آقا، بیدار شو!", "[shouting]"),
    (22.8, 24.3, "Nina", "آرین! داریم می‌خوریم به در!", "[screams]"),
    (24.5, 25.4, "Me", "محکم بگیر!", "[shouting]"),
    (30.4, 33.4, "PA", "ایستگاه آخر. فقط دو نفر پیاده می‌شن.", "[calm, robotic]"),
    (33.8, 34.8, "Me", "دو نفر؟!", "[shocked]"),
    (38.6, 40.6, "Nina", "آرین... اسم ما رو روی شیشه نوشتن!", "[whispers, scared]"),
    (41.2, 42.8, "Me", "یعنی... منتظر ما بودن؟", "[uneasy]"),
    (45.4, 47.0, "Nina", "اون اتوبوس داره میاد سمت ما!", "[screams]"),
    (47.6, 49.2, "Me", "جلومون هم چاله‌ست!", "[panicked]"),
]
# real voice timings (voice.py -> voice/placed.json): captions and ducking follow the actual lines
import json as _json, os as _os
_P = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "voice", "placed.json")
LINES = LINES_RAW
if _os.path.exists(_P):
    _pl = _json.load(open(_P))
    _n = len(LINES_RAW)
    LINES = [(_pl[str(i + 1)][0], min(_pl[str(i + 1)][1] + 0.25, _pl[str(i + 2)][0] - 0.05 if i + 1 < _n else 1e9),
              *ln[2:]) for i, ln in enumerate(LINES_RAW)]
# common.py expects CAPTIONS = (start, end, speaker, text) for mouths
CAPTIONS = [(a, b, w, t) for a, b, w, t, _ in LINES]
