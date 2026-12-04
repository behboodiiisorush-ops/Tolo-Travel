"""«دوباره» — round look (flat colours, thick ink, big round heads), POV: the camera is «من».
A night at home.  I am living the same two minutes for the third time: Mom calls, the TV says tomorrow will rain,
the power goes, Nina goes to light a candle in the kitchen where the gas is on... and everything turns white and starts again at 21:47.
This time I stop her.  The clock passes 21:49.  Then the power goes again and someone knocks: this I have
never seen. I open: nobody. I close the door... and it knocks again.
# (start, end, who, text)"""
LINES = [
    (3.6, 7.6, "me", "این سومین باره که این دو دقیقه رو زندگی می‌کنم."),
    (9.0, 12.4, "me", "نینا... الان گوشیت زنگ می‌خوره. مامانه."),
    (14.6, 17.6, "mom_phone", "نینا جان، کلیدمو جا گذاشتم. بیام درو باز کن."),
    (18.4, 20.6, "nina", "تو... از کجا می‌دونستی؟"),
    (21.0, 22.6, "me", "چون هر دفعه همین می‌شه."),
    (23.0, 26.0, "me", "الان تلویزیون می‌گه فردا هوا بارونیه."),
    (27.0, 30.0, "tv", "و فردا در بیشتر مناطق، هوا بارانی خواهد بود."),
    (30.6, 32.4, "nina", "این دیگه چه جوریه؟!"),
    (32.8, 34.6, "me", "حالا... برق می‌ره."),
    (36.0, 37.2, "nina", "وای! چی شد؟"),
    (37.6, 39.4, "nina", "میرم شمع بیارم."),
    (41.0, 44.0, "me", "دفعه‌ی قبل... همین‌جا همه‌چی سفید شد."),
    (44.6, 46.0, "me", "نینا! روشنش نکن!"),
    (49.4, 51.2, "nina", "گاز باز بود؟!"),
    (53.6, 57.2, "me", "ساعت از نُه و چهل و نه رد شد... تموم شد."),
    (59.0, 62.0, "nina", "تو واقعاً... اینا رو دیده بودی؟"),
    (62.4, 63.6, "me", "سه بار."),
    (65.2, 66.4, "nina", "باز برق رفت؟!"),
    (67.8, 71.0, "me", "اینجاشو... دیگه ندیده بودم."),
    (71.4, 72.8, "nina", "شاید مامانه..."),
    (76.0, 77.4, "me", "هیچ‌کس نیست..."),
]
NAMES = {"me": "من", "nina": "نینا", "mom": "مامان", "mom_phone": "مامان (پشت تلفن)", "tv": "تلویزیون"}
END = 84.0
TITLE = "دوباره"
QUESTION = "تو بودی... دوباره باز می‌کردی؟"
# the clock in the corner (seconds -> shown time) and story beats used by scene, sound and post
CLOCK = [(0.0, "۲۱:۴۷"), (35.0, "۲۱:۴۸"), (47.0, "۲۱:۴۹"), (53.0, "۲۱:۵۰"), (68.0, "۲۱:۵۱")]
BEATS = dict(ring1=13.0, answer=14.2, tv=26.8, flicker=34.6, dark=35.4, to_kitchen=39.4, vision=41.0,
             lighter=43.0, grab=45.2, knob=47.4, window=48.6, clock=53.0, power_back=57.8, dark2=64.6,
             knock1=66.8, to_door=73.0, open=75.2, close=77.6, knock2=80.4, black=81.4)


def speaking(who, t):
    return any(a <= t <= b and w == who for a, b, w, _ in LINES)
