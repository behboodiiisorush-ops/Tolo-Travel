"""«کی پول رو برداشت؟» — unsolved whodunit Short #2 (~44 s, 1080x1920), POV of «من» at the table in Mr Kazemi's flat
(another Tehran flat: sage-green walls, a gilded mirror + candlesticks (آینه‌شمعدان) by the front door, afternoon light).
The single source of truth for lines and events. Times in film seconds (after the 4 s hook and the 4 s intro).
The answer is NEVER revealed: when the doorbell rings everybody (and my eyes) look at the front door. For a few frames
the gilded mirror next to the door shows a hand in a LIGHT-BLUE sleeve sliding the money out from under the vase
(Mahsa — nobody says so; Arin wears dark blue).
Red herrings: Arin just bought a new phone (money motive), Kian has a paper sticking out of his shirt pocket
("a bakery receipt"), Mom zips her handbag shut when we look at her, Mahsa says she never moved.
Mr Kazemi is the victim this time (he was the thief of the previous film — the intro tells the answer of that one).
LINES: (start, end, who, text)."""
TITLE = "کی پول رو برداشت؟"
END = 44.2             # film incl. the end card
FILM_END = 38.2        # last rendered moment; 38.2-44.2 = the question over the four frozen faces (post only)
HOOK = 11.0            # Kazemi finds the vase without the money and screams

# the intro after the hook: the answer of the previous film
INTRO = 6.4            # seconds (the intro voice is ~5.9 s)
INTRO1 = "جواب ویدیوی قبلی: آقای کاظمی بود بچه‌ها!"
INTRO2 = "اگه ندیدی، برو ببین"
INTRO_LINE = ("me", "[laughing] بچه‌ها جوابِ ویدیوی قبلی... آقای کاظمی بود! [excited] اگه ندیدی، برو ببین!")

LINES = [
    (0.3, 3.8, "kazemi", "پول پیش خونه رو گرفتم! گذاشتمش زیر این گلدون، جاش امنه!"),
    (4.0, 6.0, "arin", "منم گوشی جدید خریدم! ببینید!"),
    (7.4, 8.4, "kian", "کیه؟!"),
    (9.6, 10.8, "mom", "کسی پشت در نیست..."),
    (11.4, 13.8, "kazemi", "پولم! پولم زیر گلدون نیست!"),
    (14.0, 16.2, "me", "همه سر جاتون! کسی بیرون نره!"),
    (16.6, 19.0, "arin", "به من چه؟! من داشتم گوشیمو نشونتون می‌دادم!"),
    (19.4, 21.8, "mahsa", "من اصلاً از جام تکون نخوردم..."),
    (22.2, 24.8, "kian", "این کاغذ رسید نونواییه! به من چه!"),
    (25.2, 27.8, "mom", "چرا منو نگاه می‌کنی؟ من فقط کیفمو بستم!"),
    (28.15, 31.0, "me", "اون زنگ... یه نقشه بود. دزد بین ماست."),
    (31.55, 34.6, "kazemi", "پول پیش خونه‌م بود... تو رو خدا پسش بدید!"),
]
TAGS = ["[proud] [excited]", "[excited]", "[shouting]", "[whispers] [scared]", "[screaming] [panicked]",
        "[shouting] [angry]", "[defensive] [panicked]", "[sweet] [calm]", "[defensive] [shouting]", "[offended] [angry]",
        "[suspicious] [intense]", "[crying] [desperate]"]
NAMES = {"me": "من", "mahsa": "مهسا", "kian": "کیان", "mom": "مامان", "arin": "آرین", "kazemi": "آقای کاظمی"}
QUESTION = "دزد بین ماست. کیه؟"
QUESTION2 = "جوابش توی فیلمه! با دقت نگاه کن"

# story events
BELL = (6.2, 9.0)      # the doorbell rings twice (two ElevenLabs takes of one ring)
LOOK_DOOR = (6.4, 11.0)  # everybody looks at the front door (my eyes too)
STEAL = 8.0            # Mahsa's hand reaches the money (8.0 - 0.35 .. 8.0 + 0.4); seen only in the mirror
FREEZE = (34.6, 38.2)  # the camera rests (post freezes the four suspects in a 2x2 grid after FILM_END)
SUSPECTS = [("arin", 17.8), ("mahsa", 20.6), ("kian", 23.5), ("mom", 26.5)]
