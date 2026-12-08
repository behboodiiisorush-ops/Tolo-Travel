"""«سایه‌ها» — POV through Arian (the «مدرسه‌ی گروگان‌ها» look: puppets, Cycles toon, camera in Arian's head, fisheye).
Arian stands on the roof of a one-storey building; Lena is down in the empty yard; black shadow-figures come at her from
every side. He throws her the rope, a shadow grabs her foot, he pulls her up... and forgets the rope.
Voices: ElevenLabs eleven_v3, language fa (the 27 fixed voices): Arian = Danesh (his voice in the series),
Lena = Sara [childlike voice].  Clips: clips/<key>.wav (trimmed, loudness-matched)."""
import os, subprocess
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = [   # (start, who, text, key)
    (1.0, "lena", "آرین؟... آرین، کجایی؟", "l1"),
    (4.6, "arian", "لنا! اینجام، بالا! بیا سمت دیوار!", "a1"),
    (9.6, "lena", "آرین... اونا چین؟!", "l2"),
    (12.0, "arian", "نگاشون نکن! فقط بدو!", "a2"),
    (16.6, "arian", "طنابو بگیر! محکم!", "a3"),
    (21.3, "lena", "آرین! پامو گرفت!", "l3"),
    (23.6, "arian", "دستمو بگیر... بیا بالا!", "a4"),
    (31.6, "lena", "رفتن؟", "l4"),
    (37.0, "arian", "طناب... طنابو بالا نکشیدم.", "a5"),
]
NAMES = {"arian": "آرین", "lena": "لنا"}
TITLE = "سایه‌ها"
QUESTION = "اگه جای آرین بودی، اول طنابو بالا می‌کشیدی یا لنا رو؟"
OPTIONS = ("طناب", "لنا")
END = 41.5            # the hit and black at 40.8
HOOK_T0 = 19.8        # 4-second hook: the shadows at the wall, one grabs her foot, «پامو گرفت!»


def _dur(key):
    p = os.path.join(HERE, "clips", key + ".wav")
    if not os.path.exists(p):
        return 2.0
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


LINES = [(t, t + _dur(k), who, text, k) for t, who, text, k in SCRIPT]
T = {k: a for a, b, w, x, k in LINES}
E = {k: b for a, b, w, x, k in LINES}


def fr(t):
    return int(round(t * FPS)) + 1
