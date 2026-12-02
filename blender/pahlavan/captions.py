"""«پهلوانِ کوه» — every spoken line (key, who, text). Dari (Afghan) dialogue. Times come from times.py (layout from
the voice clips) once the voices exist."""
TITLE = "پهلوانِ کوه"
LINES = [
    ("kaka1", "kaka", "بچیم، پهلوان او نیست که زمین بزنه...\nپهلوان او است که دست بته، که زمین‌خورده بلند شه."),
    ("me1", "me", "کاکا جان، شما هم پهلوان بودین؟"),
    ("kaka2", "kaka", "یک وقتی، بچیم... یک وقتی."),
    ("zor1", "zor", "پهلوان تان کجاست؟!\nاگه مرد است، بیایه میدان!"),
    ("kaka3", "kaka", "من... من استم!"),
    ("zor2", "zor", "تو؟! پیرمرد، تو حتی\nسر پای خود ایستاده نمی‌تانی!"),
    ("me2", "me", "من میرم! من میدان میرم!"),
    ("kaka4", "kaka", "زورت کم است، بچیم...\nولی دلت کلان است."),
    ("zor3", "zor", "خوب. فردا سر آفتاب.\nاگه باختی، گندم شما از ماست!"),
    ("kaka5", "kaka", "با زور نی، بچیم... با سر.\nوقتی آمد، کنار برو."),
    ("zor4", "zor", "بخیز! بخیز، پهلوان کوچک!"),
    ("kaka6", "kaka", "با سر، بچیم! با سر!"),
    ("zor5", "zor", "تو... پهلوان استی، بچه."),
    ("kaka7", "kaka", "حالی تو پهلوان این کوه استی."),
]
NAMES = {"kaka": "کاکا گل", "me": "من", "zor": "زورگو"}
VOICES = {"kaka": "HNH5V0ZmA13Vh84banZM",      # Omid - Afghan Dari Narrator
          "zor": "iHeRnhwgi9L0gzVK2VUe",       # «خشن»
          "me": "Mn0jJ3FC9Ijz7lQe8ELI"}        # Arash
QUESTION = ["اگه تو بودی…", "دست دشمنت رو می‌گرفتی؟"]
TIMES = {}
try:
    from times import TIMES  # noqa: F401
except ImportError:
    pass
END = max([e for s, e in TIMES.values()], default=90.0) + 3.0
