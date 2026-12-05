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
