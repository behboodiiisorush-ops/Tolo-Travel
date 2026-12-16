"""«کی انگشتر رو برداشت؟» — whodunit (1080x1920), Iran: «گالری طلای مهتاب», a gold shop in a Tehran arcade, evening.
New for the channel: the location (gold shop), a free 3D camera (not POV), the clue is a REFLECTION in the back mirror,
the film ends on the seller turning to the CCTV monitor (the footage is never shown).
The answer is NEVER said: Mahsa. While everybody looks at the courier at the door (~37 s), the wide shot from behind the
customers shows, only in the back mirror, Mahsa's hand sliding a ring from the ring tray up her left sleeve.
Red herrings: Mr Kazemi (the thief of «گردنبند»), Arin (the answer of «سکه‌های عروس», can't afford the ring),
Mom (snaps her bag shut), the courier and the woman who came in during the confusion.
Voices: the user records them (one line per speaker); until then the times below are placeholders.
Times in film seconds (the 4 s hook and the intro card come in front, in post)."""
TITLE = "کی انگشتر رو برداشت؟"
INTRO = 7.0            # intro: viewers' comments «آرین!» + a red «درسته! ✅» stamp (the answer of «سکه‌های عروس»)

# (start, end, who, text)
LINES = [
    (3.0, 5.0, "rezaei", "خوش اومدید! بفرمایید، بفرمایید!"),
    (5.6, 8.4, "mom", "وای مهسا! اینو ببین! چقدر نازه!"),
    (8.7, 11.1, "mahsa", "مامان این خیلی قشنگه!"),
    (11.15, 14.2, "rezaei", "این سرویسا تازه رسیده... ببینید چه برقی داره!"),
    (14.3, 18.5, "arin", "آقا... یه انگشترِ نامزدی می‌خوام... زیاد گرون نباشه لطفاً."),
    (18.6, 21.8, "rezaei", "انگشتر نامزدی؟ ای به چشم، الان براتون میارم!"),
    (21.9, 24.2, "kazemi", "نه نه... من فقط دارم نگاه می‌کنم."),
    (24.3, 26.6, "mom", "آقا اون سرویسه رو هم بیارید ببینیم!"),
    (26.7, 28.4, "mahsa", "بذار امتحانش کنم!"),
    (29.0, 30.8, "arin", "اینم گرونه..."),
    (31.8, 33.8, "courier", "آقا امضا کنید لطفاً، عجله دارم!"),
    (34.1, 36.1, "lady", "ببخشید، قیمتِ سکه امروز چنده؟"),
    (36.45, 38.4, "rezaei", "یه لحظه... یه لحظه، الان میام!"),
    (42.0, 47.6, "rezaei", "یک... دو... سه... یکیش نیست! انگشتر نیست!"),
    (47.9, 50.1, "rezaei", "درو ببندید! هیچ‌کس بیرون نره!"),
    (50.6, 52.8, "courier", "یعنی چی درو بستید؟ من باید برم!"),
    (53.2, 55.1, "lady", "وای... منم باید بمونم؟"),
    (55.2, 56.8, "mahsa", "چی؟ گم شده؟"),
    (57.1, 59.9, "mom", "یعنی چی؟ به ما شک دارید؟"),
    (60.3, 63.9, "arin", "من نبودم! به خدا من نبودم! ببینید، دستام خالیه!"),
    (64.3, 68.3, "kazemi", "باز همه به من نگاه می‌کنید؟ چون یه بار اشتباه کردم؟"),
    (68.6, 71.6, "mahsa", "آقا شاید افتاده زیر ویترین! یه نگاه بکنید!"),
    (71.9, 74.9, "mom", "کیف منو چرا نگاه می‌کنید؟ چیزی توش نیست!"),
    (75.3, 79.8, "rezaei", "تا دوربینا رو چک نکردم... هر کی برداشته خودش بیاره بذاره رو میز!"),
    (80.2, 83.2, "kazemi", "دوربینا رو چک کن آقا... منم دلم می‌خواد ببینم."),
    (83.6, 85.8, "rezaei", "خیلی خب... پس خودم نگاه می‌کنم."),
]
NAMES = {"rezaei": "فروشنده", "mom": "مامان", "mahsa": "مهسا", "arin": "آرین", "kazemi": "آقای کاظمی",
         "courier": "پیک", "lady": "خانمِ مشتری"}
VOICE_FILE = None      # set when the user's recordings arrive: LINES[i] -> voices/L{n:02d}.wav

# story events (film seconds)
TRAY_SETS = 11.0       # Rezaei puts the tray of gold sets in front of Mom and Mahsa
TRAY_RINGS = 20.4      # ... the ring tray in front of Arin (Mahsa stands next to it)
TRAY_BANGLES = 25.6    # ... the bangles
DOOR_IN = 31.0         # the courier and the woman come in (door chime)
THEFT = (36.8, 38.0)   # Mahsa's hand: tray -> left sleeve; seen ONLY in the back mirror of the wide shot
COUNT = 42.0           # Rezaei counts the rings
LOCK = 48.2            # the magnetic door lock clicks
MONITOR = 84.6         # he turns to the CCTV monitor
FILM_END = 86.8
END = 92.0             # end card: «به نظرت کار کیه؟» + «جوابش توی فیلمه! با دقت نگاه کن»
HOOK = 42.0            # «یکیش نیست!»
SUSPECTS = ["mahsa", "mom", "arin", "kazemi", "courier", "lady"]
QUESTION = "به نظرت کار کیه؟"
QUESTION2 = "جوابش توی فیلمه! با دقت نگاه کن"

# intro card texts (answer of «سکه‌های عروس»: Arin; the viewers said it in the comments)
INTRO1 = "جوابِ «سکه‌های عروس»"
INTRO2 = "درسته! آرین بود"
INTRO3 = "ولی این یکی... خیلی سخت‌تره!"
COMMENTS = [("نگار", "آرین!"), ("امیر_۲۲", "صددرصد کار آرین بود"), ("سارا.م", "آرین گذاشت توی جیبش!"),
            ("پویا", "کیان؟ نه... آرین!"), ("مریم", "آرینِ ناقلا"), ("حامد", "آرین آرین آرین")]
