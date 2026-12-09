"""«قانون‌ها — اتوبوس شب» (10 s clip) — every spoken line and phone message (seconds).
Single source for captions (post.py), lip movement (scene.py, talking=True) and the voice script.
POV: the camera is «من»'s eyes (his arms / phone in frame)."""
# (start, end, who, text)   who: me | arian | cop (megaphone outside) | rule (phone message, no voice)
LINES = [
    (1.4, 3.1, "arian", "چرا یهو وایستاد؟"),
    (3.1, 5.3, "cop", "پلیس! هیچ‌کس تکون نخوره!"),
    (5.7, 8.2, "rule", "قانون ۸ — از صندلیت بلند نشو."),
    (8.5, 9.95, "arian", "باز همون شماره‌ست؟"),
]
NAMES = {"me": "من", "arian": "آرین", "cop": "بلندگوی بیرون", "rule": "پیام"}
END = 10.0
# phone notification shown big on screen in post: (start, end, header, text)
PHONE = [(5.6, 8.3, "ناشناس", "قانون ۸ — از صندلیت بلند نشو.")]


def speaking(who, t, pad=0.0):
    return any(a - pad <= t <= b + pad for a, b, w, _ in LINES if w == who)
