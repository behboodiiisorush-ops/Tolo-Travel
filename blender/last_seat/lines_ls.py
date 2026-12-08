"""«آخرین صندلی» — POV through «من». Night, the city is being evacuated. At home the TV says the last bus leaves at
eight and there are few seats; Mom packs a bag, Kian waits on the sofa. At the bus the soldier blocks the door:
only one more seat. Mom gives Kian to me; I put Kian on the bus and stay with Mom. The bus leaves, Kian's hand on
the glass. In my pocket: a note from Kian. Mom leans her head on my shoulder. Question card.
Voices: ElevenLabs eleven_v3 + language fa, the fixed voices of blender/voices/VOICES.md (soldier: Kasra)."""
import os
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = {"anchor": "qIzr1Kq6CyeYNQkLnWy4", "mom": "9HVxKdwDzPJv4huwQfAt", "soldier": "A61IUh0giTaWzZ84XQwV",
         "kian": "fvCP6Z9Dzulf2E6NsM8a", "me": "Mn0jJ3FC9Ijz7lQe8ELI"}
NAMES = {"anchor": "گوینده‌ی اخبار", "mom": "مامان", "soldier": "سرباز", "kian": "کیان", "me": "من"}
# (start, who, text, file, duration of the trimmed take)
SCRIPT = [
    (0.8, "anchor", "آخرین اتوبوسِ خروج از شهر، ساعتِ هشت حرکت می‌کند. جا محدود است.", "01_anchor", 5.28),
    (6.9, "mom", "زود باش! فقط چیزای لازم رو بردار!", "02_mom_hurry", 2.35),
    (22.0, "soldier", "فقط یه نفر! فقط یه نفر دیگه جا داره!", "03_soldier_one", 4.0),
    (26.9, "kian", "داداش... مامان چی؟", "04_kian_mom", 1.93),
    (29.5, "mom", "کیان رو ببر... من خودم میام، قول میدم.", "05_mom_take", 4.08),
    (33.8, "soldier", "تصمیم بگیرید! داره راه میفته!", "06_soldier_decide", 2.38),
    (37.0, "me", "برو کیان... من پیش مامان می‌مونم.", "07_me_go", 2.12),
    (45.4, "kian", "داداش! داداش!", "08_kian_cry", 1.80),
    (49.0, "me", "با اتوبوسِ بعدی میایم. قول میدم.", "09_me_promise", 1.93),
]
LINES = [(a, a + d, who, text, fn) for a, who, text, fn, d in SCRIPT]
_T = {fn: a for a, b, who, text, fn in LINES}
_E = {fn: b for a, b, who, text, fn in LINES}


def T(fn):
    return _T[fn]


def E(fn):
    return _E[fn]


NOTE_TEXT = "داداش، اتوبوس بعدی منتظرتم."
QUESTION_TEXT = "تو بودی کی رو سوار می‌کردی؟"
END = 70.0
QUESTION = (END - 4.4, QUESTION_TEXT)
# story beats (seconds)
CUT = 14.5            # home -> the street at the bus
T_ZIP = 10.0          # Mom zips the bag
T_KIAN_UP = 10.6      # Kian gets up from the sofa
T_LEAVE = 11.6        # we walk to the front door
T_DOOR = 12.8         # the front door opens
T_BLOCK = 21.5        # the soldier puts his arm out
T_BOARD = E("07_me_go") + 0.3     # Kian walks to the door and climbs in
T_SHUT = T_BOARD + 2.6   # the bus door closes behind Kian
T_GO = T_BOARD + 4.2     # the bus starts to move
T_GLASS = T("08_kian_cry") - 0.6  # Kian's hand on the window
T_POCKET = E("09_me_promise") + 1.0   # my hand goes into the pocket
T_NOTE = T_POCKET + 1.0               # the note in front of my eyes
T_NOTE_OFF = T_NOTE + 5.0
T_MOM = T_NOTE_OFF + 0.4              # I look at Mom; she leans on my shoulder
T_BLACK = END - 4.6
T_HOOK = T_BLOCK                      # the 4-second hook starts here


def fr(t):
    return int(round(t * FPS)) + 1
