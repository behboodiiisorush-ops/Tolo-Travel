"""«دوباره» — round look (flat colours, thick ink, big round heads), POV: the camera is «من».
A night at home.  I am living the same two minutes for the third time: Mom calls, the power goes, Nina goes to
light a candle in the kitchen where the gas is on... and everything turns white and starts again at 21:47.
This time I stop her.  The clock passes 21:49.  Mom rings the bell — and Nina's phone rings: "Mom".
# (start, end, who, text)"""
LINES = [
    (3.6, 7.6, "me", "این سومین باره که این دو دقیقه رو زندگی می‌کنم."),
    (9.0, 12.4, "me", "نینا... الان گوشیت زنگ می‌خوره. مامانه."),
    (14.6, 17.6, "mom_phone", "نینا جان، کلیدمو جا گذاشتم. بیام درو باز کن."),
    (18.4, 20.6, "nina", "تو... از کجا می‌دونستی؟"),
    (21.0, 24.4, "me", "چون هر دفعه همین می‌شه. حالا... برق می‌ره."),
    (25.6, 27.0, "nina", "وای! چی شد؟"),
    (28.0, 31.0, "me", "الان میری آشپزخونه که شمع روشن کنی."),
    (31.4, 33.4, "nina", "خب آره دیگه، تاریکه!"),
    (36.0, 39.4, "me", "دفعه‌ی قبل... همین‌جا همه‌چی سفید شد."),
    (40.4, 42.0, "me", "نینا! روشنش نکن!"),
    (46.0, 48.0, "nina", "گاز باز بود؟!"),
    (51.0, 54.8, "me", "ساعت از نُه و چهل و نه رد شد... تموم شد."),
    (57.0, 60.0, "nina", "تو واقعاً... اینا رو دیده بودی؟"),
    (60.4, 61.6, "me", "سه بار."),
    (64.4, 65.6, "me", "مامانه."),
    (68.6, 71.0, "mom", "سلام! کلیدمو جا گذاشته بودم."),
    (73.0, 76.0, "mom_phone", "نینا جان، کلیدمو جا گذاشتم. بیام درو باز کن."),
]
NAMES = {"me": "من", "nina": "نینا", "mom": "مامان", "mom_phone": "مامان (پشت تلفن)"}
END = 80.0
TITLE = "دوباره"
QUESTION = "اگه تو بودی... کدومش مامان بود؟"
# the clock in the corner (seconds -> shown time) and story beats used by scene, sound and post
CLOCK = [(0.0, "۲۱:۴۷"), (34.0, "۲۱:۴۸"), (50.0, "۲۱:۵۰"), (77.0, "۲۱:۴۷")]
BEATS = dict(ring1=13.0, answer=14.2, flicker=23.6, dark=24.6, to_kitchen=33.6, lighter=38.2, vision=36.0,
             grab=41.2, knob=43.6, window=45.0, clock=50.0, power_back=55.6, bell=63.6, door=66.4,
             ring2=72.4, loop=77.0, black=78.0)


def speaking(who, t):
    return any(a <= t <= b and w == who for a, b, w, _ in LINES)
