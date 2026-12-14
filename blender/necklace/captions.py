"""«کی گردنبند رو برداشت؟» — unsolved whodunit Short (~44 s, 1080x1920), POV of «من» at the family dinner table,
Tehran flat. The single source of truth for lines and events. Times in film seconds (before the 4 s hook).
The answer is NEVER revealed: the only clue is a phone screen lighting up for 2 frames in the dark (FLASH),
showing a brown knitted sleeve taking the necklace (Mr Kazemi's sweater — but nobody says so).
Red herrings: Arin keeps his hands in his pockets, Mahsa "was pouring tea" but her glass is empty, Kian "was in
the bathroom" but stands in the doorway with dry hands, Mr Kazemi is calm and drinks his tea.
LINES: (start, end, who, text)."""
TITLE = "کی گردنبند رو برداشت؟"
END = 44.0             # film incl. the end card
FILM_END = 38.0        # last rendered moment; 38-44 = the question over the four frozen faces (post only)
HOOK = 9.6             # lights come back, the plate is empty, Mom screams

LINES = [
    (0.3, 3.4, "mom", "گردنبندِ طلای مادرم... امشب نشونتون می‌دم."),
    (3.5, 4.9, "kian", "وای! چه برقی می‌زنه!"),
    (10.0, 12.0, "mom", "گردنبندم! گردنبندم کو؟!"),
    (12.3, 14.6, "me", "هیچ‌کس از جاش تکون نخوره!"),
    (15.0, 17.6, "arin", "من تکون نخوردم! دستام تو جیبم بود!"),
    (18.0, 20.6, "mahsa", "من داشتم براتون چای می‌ریختم..."),
    (21.0, 24.0, "kian", "من اصلاً اینجا نبودم! دستشویی بودم!"),
    (24.6, 27.2, "kazemi", "من تو تاریکی... هیچی ندیدم."),
    (28.0, 30.6, "me", "یکی از ما داره دروغ می‌گه."),
    (31.0, 34.2, "mom", "یادگارِ مادرم بود... تو رو خدا پسش بدید."),
]
NAMES = {"me": "من", "mahsa": "مهسا", "kian": "کیان", "mom": "مامان", "arin": "آرین", "kazemi": "آقای کاظمی"}
QUESTION = "دزد بین ماست. کیه؟"
QUESTION2 = "جواب تو تاریکیه... دوباره ببین 👀"

# story events
POWER_CUT = 5.2        # the lights flicker and go out
DARK = (5.6, 9.6)      # darkness (faint moonlight from the balcony only)
FLASH = (7.7, 2)       # (time, frames): the phone on the table lights up for 2 frames
LIGHTS_ON = 9.6
KIAN_DOOR = 9.6        # when the light comes back Kian stands in the hallway doorway, not at his seat
FREEZE = (34.4, 38.0)  # the camera rests on the four suspects (post freezes them in a 2x2 grid after FILM_END)
