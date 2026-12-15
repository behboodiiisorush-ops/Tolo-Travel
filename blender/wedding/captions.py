"""«سکه‌های عروس» — whodunit Short (1080x1920), Iran: a Tehran wedding hall at night (new location for the channel).
POV of «من» (the bride's cousin). Told in a new way: after the theft I take three phones (Arin, Mahsa, Kian) and we
watch their three short clips of the same dance from three angles; the viewer is the detective.
The answer is NEVER said: Mr Rezaei says he was outside on the phone from 22:10 to 22:20, but Mahsa's selfie clip shows
the hall clock at 22:14 and, behind the dancers, Mr Rezaei at the bride's table with his hand at the coin box.
Red herrings: Arin filmed the box up close, Mahsa left her seat, Kian's jacket pocket bulges (cake).
Voices: the user's own ElevenLabs take (voices/raw/rezaei.mp3, intro.mp3), used EXACTLY as delivered (cut only).
Times in film seconds (the 4 s hook and the intro card come in front, in post)."""
TITLE = "سکه‌های عروس"
INTRO = 7.4            # intro card after the hook: the answer of the previous film (voice L00, 7.0 s)
INTRO1 = "راستی بچه‌ها، جوابِ فیلم قبلی..."
INTRO2 = "آقای کاظمی بود!"
INTRO3 = "اگه ندیدی، برو ببین"

# (start, end, who, text) — end = start + the recorded length; Lnn.wav number = story number
LINES = [
    (0.4, 3.4, "me", "عروسیِ دخترخاله‌مه! ببین چه خبره!"),                                   # L03
    (3.7, 6.3, "bride", "بچه‌ها بیاید وسط! همه برقصن!"),                                     # L01
    (6.6, 9.8, "rezaei", "مبارک باشه عروس خانم! این هم هدیه‌ی خانواده."),                     # L02
    (10.0, 12.5, "arin", "من از اول دارم فیلم می‌گیرم، نگاه کن!"),                            # L04
    (12.8, 16.3, "mahsa", "وای چه نورایی! بیا از من فیلم بگیر!"),                             # L05
    (16.6, 18.8, "kian", "آقای دی‌جی! بلندترش کن!"),                                         # L06
    (27.3, 30.2, "bride", "سکه‌هام! جعبه‌ی سکه‌هام خالیه!"),                                   # L07
    (30.5, 32.4, "me", "چی؟! جعبه خالیه؟!"),                                                  # L08
    (32.7, 35.0, "me", "همه وایسید! هیچ‌کس از در بیرون نره!"),                                # L09
    (35.3, 38.2, "bride", "اون سکه‌ها یادگاری مادربزرگم بود..."),                              # L10
    (38.5, 42.5, "me", "آرین، مهسا، کیان... گوشی‌هاتون رو بدید! همه‌تون داشتید فیلم می‌گرفتید!"),  # L11
    (55.3, 58.5, "arin", "من فقط از جعبه فیلم گرفتم! دست بهش نزدم!"),                         # L12
    (58.8, 62.1, "mahsa", "من فقط رفتم رژلبمو درست کنم... همین!"),                            # L13
    (62.4, 65.3, "kian", "این توی جیبم کیکه! کیک! ببین!"),                                    # L14
    (65.6, 69.0, "me", "آقای رضایی... شما ساعت ده و ربع کجا بودید؟"),                          # L15
    (69.3, 75.4, "rezaei", "من ساعت ده و ده دقیقه رفتم بیرون، داشتم با تلفن حرف می‌زدم... تا ده و بیست دقیقه اون‌جا بودم."),  # L16
    (75.7, 77.8, "me", "جوابش توی همین سه تا فیلمه..."),                                      # L17
]
VOICE_FILE = [3, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]   # LINES[i] -> voices/L{n:02d}.wav
NAMES = {"me": "من", "bride": "عروس", "rezaei": "آقای رضایی", "arin": "آرین", "mahsa": "مهسا", "kian": "کیان"}

# story events
BOX_ON_TABLE = 8.4     # Mr Rezaei puts the coin box on the bride's table
DANCE = (18.8, 27.0)   # music up, disco lights, everybody dances (POV among the dancers); the theft happens unseen
CLOCK_AT_THEFT = "22:14"
SCREAM = 27.3
PHONES = [             # the three clips, watched on the phone in my hand (film time, clip owner, what it shows)
    (42.8, 46.8, "arin", "close on the box on the bride's table, then he swings to the dancers — clock 22:12"),
    (46.8, 50.8, "mahsa", "selfie dancing; behind her the hall clock shows 22:14 and Mr Rezaei at the bride's table"),
    (50.8, 54.8, "kian", "wide from the DJ booth, everybody dancing; the box is already gone"),
]
FILM_END = 78.5
END = 84.5             # end card: the four suspects + «جوابت رو کامنت کن» + «جوابش توی فیلمه! با دقت نگاه کن»
HOOK = 27.0            # the bride's scream
SUSPECTS = ["arin", "mahsa", "kian", "rezaei"]
QUESTION = "کی سکه‌ها رو برداشت؟"
QUESTION2 = "جوابش توی فیلمه! با دقت نگاه کن"
