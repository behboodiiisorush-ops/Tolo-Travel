"""History channel, episode 1 — «آتش: اولین جرقه». One narrator, no dialogue. Persian (the user asked for Persian text);
the earlier English text is kept below as *_EN. Single source for the subtitles (post.py) and the narrator script. Seconds."""
# (start, end, text)
LINES = [
    (0.6, 7.2, "صدها هزار سال، شب مال ما نبود. شب مال آن‌ها بود."),
    (8.4, 14.6, "تا اینکه آسمان چیز تازه‌ای پایین فرستاد. چیزی که می‌سوخت."),
    (16.4, 25.2, "همه‌ی حیوان‌ها از آتش فرار می‌کردند. اما یکی از نیاکان ما کاری کرد که هیچ حیوانی نکرده بود. "
                 "آتش را برداشت."),
    (26.8, 34.8, "حدود یک میلیون سال پیش، نیاکان ما یاد گرفتند آتش را نگه دارند. آتش تاریکی را عقب راند، "
                 "و شکارچی‌های شب دور ماندند."),
    (36.6, 46.8, "کنار شعله‌ها، غذا عوض شد. گوشت و ریشه‌ی پخته نرم‌تر بود و راحت‌تر خورده می‌شد. "
                 "خیلی از دانشمندان فکر می‌کنند همین به بزرگ‌تر شدن مغز ما کمک کرد."),
    (48.4, 57.0, "مدت‌ها آتش را فقط می‌شد از طبیعت قرض گرفت. بعد آدم‌ها یاد گرفتند خودشان آن را بسازند. "
                 "جرقه به جرقه."),
    (58.6, 68.6, "آتش شد اولین جای دور هم جمع شدن. اولین جای قصه گفتن. اولین خانه."),
    (70.4, 78.6, "هر نوری که از آن روز روشن شده، با جرقه‌ای مثل همین شروع شد."),
]
END = 80.0            # picture ends, then the question card
CARD = 5.0
TITLE = "آتش"
SUBTITLE = "اولین جرقه"
QUESTION = "تو جرئتش را داشتی که برش داری؟"
SERIES = "داستان انسان · قسمت ۱"

# earlier English version
LINES_EN = [
    (0.6, 7.2, "For hundreds of thousands of years, the night did not belong to us. It belonged to them."),
    (8.4, 14.6, "Then the sky threw down something new. Something that burned."),
    (16.4, 25.2, "Every animal ran from fire. But one of our ancestors did something no animal had ever done. "
                 "She picked it up."),
    (26.8, 34.8, "About a million years ago, our ancestors began to keep fire. It pushed back the dark, "
                 "and the hunters of the night stayed away."),
    (36.6, 46.8, "Around the flames, food changed. Cooked meat and roots were softer and easier to eat. "
                 "Many scientists think this helped our brains grow."),
    (48.4, 57.0, "For a long time, fire could only be borrowed from nature. Then people learned to make it "
                 "themselves. Spark by spark."),
    (58.6, 68.6, "The fire became the first place to gather. The first place for stories. The first home."),
    (70.4, 78.6, "Every light that has burned since then began with a spark like this one."),
]
TITLE_EN, SUBTITLE_EN = "FIRE", "The First Spark"
QUESTION_EN = "Would you have been brave enough to pick it up?"
SERIES_EN = "The Human Story · Episode 1"
