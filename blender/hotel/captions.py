"""«هتل هزار اتاق» — every spoken line (seconds). Single source for captions, lip sync and the voice script.
People from every world and generation are invited (no name, no signature) to one huge hotel; a flood shuts them in.
Each kill is seen only as a shadow. POV is «من» (with Mom) except the hook.
# (start, end, who, text)   who "me_t" = my thoughts (voice-over, no lips)"""
LINES = [
    (1.4, 2.6, "rezaei", "کیه این وقت شب؟"),
    (2.9, 3.9, "rezaei", "کسی نیست؟"),
    (9.0, 12.0, "me_t", "دعوت‌نامه نه اسم داشت، نه امضا."),
    (12.6, 15.0, "mom", "پای در خونه‌مون بود... نه تمبر داشت، نه اسم."),
    (15.4, 17.8, "sadegh", "هفتاد ساله کسی منو جایی دعوت نکرده بود..."),
    (18.2, 21.0, "bahram", "ما رو از روستا آوردن... با یه درشکه که راننده نداشت!"),
    (21.4, 23.6, "nina", "مال من توی کیفم بود. نمی‌دونم کی گذاشتش."),
    (24.0, 26.2, "elena", "من از یه دنیای دیگه‌م... اینجا چطوری اومدم؟"),
    (26.6, 29.6, "tv", "سیل همه‌ی راه‌ها را بسته است. از ساختمان خارج نشوید."),
    (30.0, 31.2, "arian", "در قفله!"),
    (31.6, 34.6, "me_t", "از هر نسلی یکی... یکی ما رو انتخاب کرده. ولی چرا؟"),
    (35.2, 37.0, "jafar", "کلید ۱۹۹ نیست!"),
    (40.0, 42.6, "kazemi", "یکی از شما این دعوت‌نامه‌ها رو نوشته."),
    (44.0, 46.6, "bahram", "تو از اول اینجا رو می‌شناختی، شاهرخ!"),
    (47.0, 49.6, "shahrokh", "من؟! این نقاب‌دار چرا صورتش رو قایم کرده؟"),
    (50.0, 53.0, "soldier", "تو دکتری... می‌دونی آدم رو چطوری بی‌صدا..."),
    (53.4, 54.8, "elena", "مراقب حرف زدنت باش!"),
    (55.4, 58.2, "sadegh", "آروم باشید! یکی‌یکی حرف بزنید."),
    (58.6, 61.2, "shahrokh", "یه پیرمرد می‌خواد ما رو محاکمه کنه؟!"),
    (61.6, 63.8, "kian", "اون که خودش نمی‌تونه از پله‌ها بالا بره!"),
    (64.4, 65.8, "mom", "پیش من بمون."),
    (66.4, 69.2, "me_t", "کفش‌های شاهرخ خیسه... ولی کسی بیرون نرفته."),
    (69.6, 72.0, "me_t", "نقاب‌دار وقتی در زدن کجا بود؟"),
    (72.4, 75.2, "me_t", "دکتر النا دستکش داره. چرا توی هتل دستکش؟"),
    (75.6, 78.2, "me_t", "جعفر از کجا فهمید کلید ۱۹۹ نیست؟"),
    (80.0, 81.0, "nina", "وای!"),
    (88.0, 90.0, "mahsa", "نقاب‌دار... کجاست؟!"),
    (90.6, 93.6, "me_t", "اون سایه کلاه داشت... یا موهاش بود؟"),
    (97.0, 102.0, "me_t", "کفش‌های خیس... دستکش... سایه‌ی دوم... کلید ۱۹۹..."),
]
NAMES = {"me_t": "من (توی فکرم)", "mom": "مامان", "arian": "آرین", "nina": "نینا", "kian": "کیان", "mahsa": "مهسا",
         "kazemi": "آقای کاظمی", "rezaei": "آقای رضایی", "soldier": "سرباز", "elena": "دکتر النا", "tv": "تلویزیون",
         "bahram": "پهلوان بهرام", "jafar": "جعفر", "sadegh": "بابا صادق", "shahrokh": "شاهرخ"}
END = 106.0
TITLE = "هتل هزار اتاق"
QUESTION = "به نظر شما کی می‌تونه قاتل باشه؟"
# parts (camera shots / sets) and story beats
# episode 1 ends in the lobby (user, 2026-12-05): no lift; the lift and its hidden floor are kept for a later episode
PARTS = dict(hook=(0.0, 9.0), arrive=(9.0, 35.0), room=(35.0, 43.5), trial=(43.5, 79.0), dark=(79.0, END))
BEATS = dict(knock=0.2, open=0.9, shadow=4.3, stab=6.3, title=7.5, flood=26.6, locked=30.0, key_gone=35.2,
             door199=37.6, card=40.0, judge=55.4, thunder=79.0, flash1=81.0, flash2=83.0, flash3=84.6, power=87.0,
             recap=97.0, black=103.6)


def speaking(who, t):
    return any(a <= t <= b and w == who for a, b, w, _ in LINES)
