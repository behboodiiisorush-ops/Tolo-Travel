"""«شبی که صبح نشد» — Short (~108 s, 1080x1920), first-person POV of «من», Yalda night in a Tehran flat.
Night-bus style (charsys cast). The single source of truth for lines, phone rule messages, motion graphics and events.
Times in seconds of the film (before the 4 s hook is prepended in post).
LINES: (start, end, who, text)."""
TITLE = "شبی که صبح نشد"
END = 108.0            # film incl. the end card
FILM_END = 102.0       # last rendered moment; 102-108 = question card (post only)
HOOK = 53.5            # the voice behind the door + the handle turning

LINES = [
    (1.0, 3.2, "mahsa", "یه فال بگیرم برای همه‌مون؟"),
    (11.0, 14.2, "me", "باز همون شماره‌ست... همونی که تو اتوبوس پیام می‌داد."),
    (14.6, 17.0, "kian", "بی‌خیال! هندونه رو از بالکن بیارم."),
    (17.2, 18.4, "mom", "کیان، وایسا—"),
    (28.5, 31.0, "kian", "بیرون... صبح شده بود."),
    (33.5, 35.6, "arin", "ساعت... داره عقب می‌ره!"),
    (38.5, 41.5, "kazemi_door", "مادر، برقتون رفته؟ شمع آوردم."),
    (49.0, 53.0, "kazemi_phone", "الو؟ من مشهدم پسرم... چیزی شده؟"),
    (53.5, 56.0, "kazemi_door", "باز کن مادر... سرده."),
    (66.0, 73.0, "mahsa", "دوش وقت سحر از غصه نجاتم دادند... واندر آن ظلمت شب آب حیاتم دادند..."),
    (73.5, 77.5, "kian", "صبح بیرونه... یکی باید درِ صبح رو باز کنه."),
    (78.0, 81.5, "mom", "فالِ امشب مال من بود... مواظب کیان باش."),
    (82.0, 83.2, "me", "مامان نه!"),
    (99.0, 101.5, "mom", "صبح بخیر... کیان جان."),
]
NAMES = {"me": "من", "mahsa": "مهسا", "kian": "کیان", "mom": "مامان", "arin": "آرین",
         "kazemi_door": "پشت در", "kazemi_phone": "آقای کاظمی (تلفن)"}

# phone rule messages (motion-graphic notification + my phone in hand): (start, end, rule number, text)
MSGS = [
    (6.5, 10.6, 1, "امشب تا صبح، هیچ‌کس از این اتاق بیرون نره."),
    (31.0, 33.4, 2, "هر کی بره بیرون، شبِ شما طولانی‌تر می‌شه."),
    (42.0, 46.2, 3, "در رو باز نکن. آقای کاظمی امشب خونه نیست."),
    (62.0, 65.8, 4, "حافظ بخونید. بلند."),
    (92.0, 96.5, 5, "به مامانت نگو دیشب چی شد."),
]
CALL = (46.5, 53.2)            # I call Mr Kazemi (phone at my ear, call UI overlay)
QUESTION = "اونی که صبح برگشت... واقعاً مامان بود؟"

# story events
POWER_CUT = 5.0                # the lights go out (clock 23:59)
KIAN_UP, KIAN_OUT, KIAN_TAP, KIAN_IN = 15.5, 20.6, 24.5, 25.6
CLOCK_BACK = (31.5, 34.0)      # hands spin backwards 23:59 -> 23:40
KNOCK = 36.0
MOM_UP = 41.3                  # she starts to stand for the door, sits back at the rule
HANDLE = (56.0, 58.0)
ARIN_DOOR = 57.4               # Arin jumps up and holds the door shut
CANDLES_OUT = (59.0, 62.0)
MOM_GO = 83.4                  # she walks to the balcony door
WHITE = (87.6, 90.0)           # white morning light floods the room
MORNING = 90.0
MOM_TRAY = 96.6                # she comes from the kitchen with tea

# motion graphics drawn in post (post.py)
MG = [
    (0.0, 3.0, "title"),            # the film's name over the korsi, pomegranate seeds falling
    (4.0, 5.2, "clock", "۲۳:۵۹"),
    (31.5, 34.2, "clock_back", "۲۳:۴۰"),
    (46.5, 53.2, "call", "آقای کاظمی"),
    (66.0, 73.0, "verse"),          # Hafez verse, golden calligraphy word by word
    (87.6, 90.0, "white"),
    (90.0, 93.0, "time", "صبح · ۷:۱۰"),
]
