"""«واگن آخر ۶ — علامت».  Continues episode 5: dawn, the train has just got out of the dead city with
Jalal left behind, and a helicopter with no markings appears.  Comic look + Mixamo (like «دیوار»).

Me (POV, the narrator's inner voice), Lena (8), Rahim (the driver).  Mom is heard only through the
helicopter's loudspeaker.  The story does not depend on the episode-5 question: we hide.

LINES: (key, speaker, text, delivery).  `delivery` = ElevenLabs v4 audio tags, in English.
Times come from the generated voices (timing.py); STORY gives a first estimate in seconds.
"""

LINES = [
    ("n1", "me_t", "بالگرد درست بالای سرمون بود...\nهیچ نشونی روش نبود.", "[quietly, tense]"),
    ("lena1", "lena", "اومدن نجاتمون بدن! دست تکون بدیم!", "[excited]"),
    ("rahim1", "rahim", "نه! از پنجره دور شید! بخوابید زمین!", "[shouting]"),
    ("lena2", "lena", "چرا؟ اونا که اومدن کمک...", "[confused]"),
    ("rahim2", "rahim", "هر کی بی‌نشون میاد... کمک نمیاد.", "[low, serious]"),
    ("n2", "me_t", "نورش از پنجره‌ها رد می‌شد... یکی‌یکی.", "[whispers]"),
    ("lena3", "lena", "شال مامان‌بزرگ...!", "[whispers, scared]"),
    ("me1", "me", "تکون نخور، لنا!", "[whispers urgently]"),
    ("n3", "me_t", "نور... روی شال ایستاد.", "[whispers]"),
    ("rahim3", "rahim", "دارن جلوی قطار می‌شینن...", "[tense]"),
    ("mom1", "mom_speaker", "لنا... پسرم... اگه صدامو می‌شنوید، بیاید بیرون.", "[emotional, pleading]"),
    ("lena4", "lena", "مامانه! مامانه!", "[gasps, overjoyed]"),
    ("me2", "me", "صبر کن...", "[whispers]"),
    ("n4", "me_t", "صدای مامان بود...\nولی مامان از کجا می‌دونست ما توی این قطاریم؟", "[slowly, suspicious]"),
]
SPEAKER_FA = {"me": "من", "me_t": "من (توی فکرم)", "lena": "لنا", "rahim": "عمو رحیم", "mom_speaker": "بلندگو"}
QUESTION = "اگه تو بودی، از قطار پیاده می‌شدی...\nیا فکر می‌کردی تله‌ست؟"
TITLE = "واگن آخر ۶ — علامت"

# ------------------------------------------------------------------ timing from the generated voices
import json as _json
import os as _os
GAP_BEFORE = {"n1": 1.2, "lena1": 0.5, "rahim1": 0.25, "lena2": 0.4, "rahim2": 0.35, "n2": 1.4, "lena3": 1.0,
              "me1": 0.15, "n3": 0.7, "rahim3": 1.9, "mom1": 0.9, "lena4": 0.5, "me2": 0.15, "n4": 0.9}
TAIL = 1.6
_MAN = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", "PERSIAN_VOICE_SYSTEM", "AUDIO_OUTPUT",
                     "LAST_WAGON", "S01_E06", "manifest.json")
DUR = {m["key"]: m["duration"] for m in _json.load(open(_MAN))}
FILE = {m["key"]: m["file"] for m in _json.load(open(_MAN))}
TIMES, _t = {}, 0.0
for _k, _w, _x, _d in LINES:
    _t += GAP_BEFORE[_k]
    TIMES[_k] = (round(_t, 2), round(_t + DUR[_k], 2))
    _t += DUR[_k]
END = round(_t + TAIL, 2)
CAPTIONS = [(TIMES[k][0], TIMES[k][1], w, x) for k, w, x, d in LINES]


def speaking(who, t):
    return any(a - 0.05 <= t <= b and w == who for a, b, w, _ in CAPTIONS)


def tk(k):
    return TIMES[k][0]


def te(k):
    return TIMES[k][1]
