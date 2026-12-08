"""«ایست بازرسی» (~72 s + question card). Times in seconds. LINES: (start, end, who, text, voice wav in vt/).
POV of «من» in the middle of the back seat of a savari taxi, Tehran -> Mashhad, desert between Shahrud and Sabzevar.
"""
FILM_END = 72.0
END = 77.0                     # question card 72-77 (post only)
LINES = [
    (1.0, 4.85, "arian", "از تهران تا اینجا... یه ماشین هم ندیدیم.", "arian_1"),
    (5.4, 8.65, "kian", "ساعت دو شبه، آرین. همه خوابن.", "kian_1"),
    (9.2, 13.13, "me", "پمپ‌بنزین شاهرود هم بسته بود. همه‌ش خاموش.", "me_1"),
    (14.2, 19.56, "pax", "من سی ساله این جاده رو میام... هیچ‌وقت این‌قدر خالی نبوده.", "pax_1"),
    (21.0, 22.9, "me", "گوشیم آنتن نداره.", "me_2"),
    (25.0, 28.51, "driver", "ایست بازرسی؟ اینجا که هیچ‌وقت ایست نبود...", "driver_1"),
    (32.6, 35.06, "officer", "شناسنامه‌ها. همه.", "officer_1"),
    (39.4, 41.87, "arian", "چرا پلک نمی‌زنه؟", "arian_2"),
    (43.6, 45.58, "officer", "تو. باید با ما بیای.", "officer_2"),
    (46.1, 49.29, "kian", "من؟ چرا؟ مگه چی کار کردم؟", "kian_2"),
    (49.8, 51.08, "officer", "اسمت تو لیسته.", "officer_3"),
    (51.5, 53.26, "kian", "کدوم لیست؟!", "kian_3"),
    (54.0, 57.14, "driver", "جناب... این ایست تا دیروز اینجا نبود.", "driver_2"),
    (57.8, 59.25, "officer", "همیشه اینجا بوده.", "officer_4"),
    (59.9, 61.73, "officer", "پیاده شو. همین الان.", "officer_5"),
    (64.3, 66.77, "me", "آرین... موتور هنوز روشنه.", "me_3"),
    (67.4, 69.93, "arian", "اگه در بریم... کیان چی میشه؟", "arian_3"),
]
NAMES = {"me": "من", "arian": "آرین", "kian": "کیان", "pax": "مسافر", "driver": "راننده", "officer": "مأمور"}
FILM = "ایست بازرسی"
QUESTION = "فرار کنیم...\nیا بذاریم کیان رو ببرن؟"
PHONE = [(20.4, 23.4, "بدون آنتن", "")]      # my phone: no signal

# beats
SLOW = 24.0                    # brake starts
STOP = 28.0                    # bus stands still
DOOR_OPEN = 60.3               # the officer opens Kian's door («پیاده شو»)
KIAN_UP = 61.4                 # Kian turns towards the open door (not out yet)
HOOK = (43.4, 47.4)            # 4 s hook: «تو. باید با ما بیای.» -> «من؟ چرا؟»

PARTS = {1: (0.0, 12.0), 2: (12.0, 24.0), 3: (24.0, 36.0), 4: (36.0, 48.0), 5: (48.0, 60.0), 6: (60.0, FILM_END)}


def speaking(who, t, pad=0.0):
    return any(a - pad <= t <= b + pad for a, b, w, _, _ in LINES if w == who)
