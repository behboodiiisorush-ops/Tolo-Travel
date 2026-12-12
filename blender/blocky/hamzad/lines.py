"""«همزاد» — shot list and lines. Times in seconds; FPS 24. The camera is the eyes of whoever speaks
(their own hands in frame); an unseen voice stays in the listener's eyes. Exceptions the user asked for:
the logo intro and the opening shot of the house from outside.

Positions (metres): bedroom x -2.15..2.15, y -2.15..2.15 (bed at x -0.75, foot end y 0.05, the door at
x 0.37 on the wall y -2.15); hallway y -4.05..-2.25, x -3.6..5.6 (fridge at the west end, front door on
the east wall x 5.6 at y -3.15)."""
FPS = 24
TITLE = "همزاد"
QUESTION = ["اگه تو بودی،", "اون شب درو باز می‌کردی؟"]

ME_BED = ((-0.75, 0.2, 0.05), 180)            # sitting on the foot end of my bed, facing the door
MOM_DOOR = ((0.37, -2.0, 0), 0)               # Mom in my doorway, facing in
MOM_BED = ((-0.6, -0.95, 0), -8)              # Mom by my bed
ME_HALL_DOOR = ((4.7, -3.15, 0), -90)         # me at the front door (inside), facing it (+X)
ME_BEDROOM_DOOR = ((0.37, -2.3, 0), 0)        # me in my doorway, looking in
HZ_BED = ((0.45, -0.35, 0), 185)               # the double by my bed, facing the door
MOM_FRONT = ((5.15, -3.15, 0), 90)            # Mom just in through the front door, facing -X
ME_TO_MOM = ((3.85, -3.15, 0), -90)           # me in front of Mom
MOM_IN_ROOM = ((0.2, -0.6, 0), 200)           # Mom in my room, looking around
ME_LYING = ((-0.75, 1.45, 0.12), 180)          # sitting up in bed under the blanket
MOM_SIT = ((0.3, 0.45, 0.0), 38)               # on the chair by my bed, facing me
FRIDGE_MOM = ((-2.2, -3.15, 0), 90)           # Mom at the fridge (west end), facing -X

# shot: (name, t0, t1, camera, stage, extra)
#   camera: ("pov", who, look_at)  look_at = a person key or a point
#           ("out", (cam xyz), (look xyz), (end cam xyz))   the house from outside
#   stage: {key: (clip, pos, facing, src_from)}  people not named are put away
SHOTS = [
    ("logo",      0.0,  2.6, None, {}, {}),
    ("outside",   2.6,  7.6, ("out", (-7.5, -13.0, 1.6), (0.8, -2.0, 1.6), (-5.2, -9.4, 1.6)),
     {}, {"bedlamp": 1}),
    ("me_call",   7.6, 10.6, ("pov", "me", (0.37, -2.15, 1.3)), {"me": ("sitting_idle",) + ME_BED + (0,)}, {"bedlamp": 1}),
    ("mom_door", 10.6, 12.6, ("pov", "mom", "me"),
     {"me": ("sitting_idle",) + ME_BED + (1,), "mom": ("breathing_idle",) + MOM_DOOR + (0,)}, {"bedlamp": 1, "hall": 1}),
    ("me_ask",   12.6, 16.4, ("pov", "me", "mom"),
     {"me": ("sitting_idle",) + ME_BED + (2,), "mom": ("breathing_idle",) + MOM_DOOR + (2,)}, {"bedlamp": 1, "hall": 1}),
    ("mom_ok",   16.4, 19.2, ("pov", "mom", "me"),
     {"me": ("sitting_idle",) + ME_BED + (1.5,), "mom": ("head_nod_yes",) + MOM_DOOR + (0,)}, {"bedlamp": 1, "hall": 1}),
    ("fridge",   19.2, 25.4, ("pov", "mom", (-3.4, -3.15, 1.0)),
     {"mom": ("breathing_idle",) + FRIDGE_MOM + (3,)}, {"hall": 1, "fridge": 1}),
    ("alone",    25.4, 28.4, ("pov", "me", (0.37, -2.15, 1.2)), {"me": ("sitting_idle",) + ME_BED + (0.5,)}, {"bedlamp": 1}),
    ("knock",    28.4, 32.6, ("pov", "me", (5.6, -3.15, 1.4)), {"me": ("breathing_idle",) + ME_HALL_DOOR + (0,)}, {"hall": 0.35}),
    ("me_soon",  32.6, 35.0, ("pov", "me", (5.6, -3.15, 1.5)), {"me": ("nervously_look_around",) + ME_HALL_DOOR + (0,)}, {"hall": 0.35}),
    ("peephole", 35.0, 39.0, ("peep",), {"hz": ("breathing_idle", (6.5, -3.15, 0), 90, 1)}, {"redglass_hz": 1, "porch": 1}),
    ("hz_room",  39.0, 42.4, ("pov", "me", "hz"),
     {"me": ("breathing_idle",) + ME_BEDROOM_DOOR + (0,), "hz": ("hands_forward_gesture",) + HZ_BED + (0.8, 0.1)},
     {"redglass_hz": 1, "bedlamp": 1}),
    ("me_red",   42.4, 45.4, ("pov", "me", "hz"),
     {"me": ("terrified",) + ME_BEDROOM_DOOR + (0,), "hz": ("hands_forward_gesture",) + HZ_BED + (0.8, 0.1)},
     {"redglass_hz": 1, "bedlamp": 1}),
    ("hz_drink", 45.4, 47.6, ("pov", "hz", "me"),
     {"me": ("terrified",) + ME_BEDROOM_DOOR + (3,), "hz": ("hands_forward_gesture",) + HZ_BED + (0.8, 0.1)},
     {"redglass_hz": 1, "bedlamp": 1}),
    ("mom_back", 47.6, 51.6, ("pov", "me", "mom"),
     {"me": ("nervously_look_around",) + ME_TO_MOM + (0,), "mom": ("breathing_idle",) + MOM_FRONT + (0,)}, {"hall": 1, "frontdoor": 1}),
    ("mom_calm", 51.6, 54.6, ("pov", "mom", "me"),
     {"me": ("breathing_idle",) + ME_TO_MOM + (3,), "mom": ("hands_forward_gesture",) + MOM_FRONT + (0.8, 0.1)}, {"hall": 1, "frontdoor": 1}),
    ("mom_look", 54.6, 57.6, ("pov", "mom", (-0.75, 1.0, 0.7)),
     {"mom": ("looking_around",) + MOM_IN_ROOM + (0,)}, {"bedlamp": 1}),
    ("me_sure",  57.6, 60.0, ("pov", "me", "mom"),
     {"me": ("breathing_idle",) + ME_BEDROOM_DOOR + (2,), "mom": ("breathing_idle",) + ((0.2, -0.6, 0), 180) + (1,)},
     {"bedlamp": 1}),
    ("mom_milk", 60.0, 63.8, ("pov", "mom", "me"),
     {"me": ("breathing_idle",) + ME_BEDROOM_DOOR + (4,), "mom": ("hands_forward_gesture",) + ((0.2, -1.1, 0), 180) + (0.8, 0.1)},
     {"milk_mom": 1, "bedlamp": 1}),
    ("me_stay",  63.8, 66.6, ("pov", "me", "mom"),
     {"me": ("sitting_idle",) + ME_LYING + (0,), "mom": ("sitting_idle",) + MOM_SIT + (0,)}, {"bedlamp": 1, "milk_stand": 1, "lap": 1}),
    ("mom_night", 66.6, 69.2, ("pov", "mom", "me"),
     {"me": ("sitting_idle",) + ME_LYING + (0.5,), "mom": ("sitting_idle",) + MOM_SIT + (1,)}, {"bedlamp": 1, "milk_stand": 1, "lap": 1}),
    ("hz_night", 69.2, 74.0, ("pov", "hz", "me"),
     {"me": ("sitting_idle",) + ME_LYING + (1,), "hz": ("hands_forward_gesture", (0.05, 0.6, 0), 38, 0.8, 0.08)}, {"bedlamp": 0.4, "red_stand": 1, "lap": 1}),
    ("question", 74.0, 78.0, None, {}, {}),
]
END = SHOTS[-1][2]

# lines: (t0, t1, who, text)
LINES = [
    (7.9, 10.4, "me", "مامان... مامان..."),
    (10.8, 12.4, "mom", "چیه عزیزم؟"),
    (12.8, 16.2, "me", "خوابم نمی‌بره. می‌شه برام یه لیوان شیر بیاری؟"),
    (16.6, 19.0, "mom", "باشه عزیزم، الان برات میارم."),
    (19.6, 25.2, "mom", "ای وای، شیر تموم شده! می‌رم سرِ کوچه می‌گیرم، زود برمی‌گردم. درو رو کسی باز نکنیا!"),
    (29.4, 32.4, "hz", "منم عزیزم. کلیدمو جا گذاشتم... درو باز کن."),
    (32.8, 34.8, "me", "مامان؟ ...چه زود اومدی؟"),
    (35.6, 38.8, "hz", "باز کن... شیرتو آوردم."),
    (39.8, 42.2, "hz", "بیا... بخورش."),
    (42.6, 45.2, "me", "این... این که شیر نیست. قرمزه!"),
    (45.6, 47.4, "hz", "بخور!"),
    (48.4, 51.4, "me", "مامان! یکی تو اتاقمه... دقیقاً شبیهِ توئه!"),
    (51.8, 54.4, "mom", "آروم باش عزیزم... بذار ببینم."),
    (55.0, 57.4, "mom", "ببین، هیچ‌کس اینجا نیست."),
    (57.8, 59.8, "me", "مطمئنی؟ همه‌جا رو دیدی؟"),
    (60.2, 63.6, "mom", "من اینجام، دیگه نترس. شیرتو بخور و بخواب."),
    (64.0, 66.4, "me", "می‌شه امشب پیشم بمونی؟"),
    (66.8, 69.0, "mom", "آره عزیزم. شب بخیر."),
    (71.0, 73.6, "hz", "شب بخیر... عزیزم."),
]
NAMES = {"me": "من", "mom": "مامان", "hz": "مامان"}


def fr(t):
    return int(round(t * FPS)) + 1


def shot_at(t):
    for s in SHOTS:
        if s[1] <= t < s[2]:
            return s
    return SHOTS[-1]
