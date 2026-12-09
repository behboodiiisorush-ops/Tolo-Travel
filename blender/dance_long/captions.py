"""Lines + times for «تب رقص» (long). CAPTIONS (start, end, person, text) drive captions and jaws."""
from script import SCRIPT, NAMES
from times import TIMES, END
PERSON = {"arian": "Me", "lena": "Lena", "mom": "Mom", "conductor": "Conductor", "green": "Green",
          "dancer": "Dancer", "young": "Young", "seller": "Seller", "pa": "PA"}
CAPTIONS = [(TIMES[k][0], TIMES[k][1], PERSON[w], x) for k, w, x, d in SCRIPT]
WHO = {k: w for k, w, x, d in SCRIPT}
T = {k: v[0] for k, v in TIMES.items()}
E = {k: v[1] for k, v in TIMES.items()}
CARD_SECONDS = 8
QUESTION = "کدومو می‌کشی این‌ور؟"
OPTIONS = ("مامان", "لنا")
TITLE = "تب رقص"
