"""Lines of «فقط یک صدا» (story seconds, 0 = first story frame).  Speakers: Me (Arin, POV), Lena, Guard.
Planned windows; voice.py places the real ElevenLabs lines (eleven_v3, language fa) and writes voice/placed.json,
which overrides the windows here (LINES)."""
import json as _json, os as _os

TITLE = "فقط یک صدا"
QUESTION = "اگه تو بودی چی کار می‌کردی؟"
VOICES = {"Me": "Mn0jJ3FC9Ijz7lQe8ELI",       # Arash
          "Lena": "RBEKbcQ62sKk2tsmPsAU",     # Sara (the user's pick)
          "Guard": "TXoBVQ9S1J8PyUCOfL3s"}    # Javid

# (start, end, speaker, text, v3 tags)
LINES_RAW = [
    (0.6, 2.2, "Lena", "بنیامین، هیس! پارس نکن!", "[whispers]"),
    (2.6, 4.2, "Me", "لنا، همین الان بغلش کن.", "[whispers, tense]"),
    (8.6, 10.2, "Lena", "آرین، اون بالا یکی وایساده.", "[whispers, scared]"),
    (10.4, 12.2, "Me", "تکون نخور. آروم نفس بکش.", "[whispers]"),
    (12.4, 14.0, "Me", "چشم نداره... لازم هم نداره.", "[whispers]"),
    (14.2, 15.9, "Me", "بیا، خیلی آروم عقب‌عقب بریم.", "[whispers]"),
    (16.4, 17.8, "Me", "بدو! به سمت کتابخونه!", "[whispers, urgent]"),
    (19.4, 20.8, "Lena", "بنیامین! قلاده‌ش گیر کرده!", "[panicked]"),
    (21.0, 22.0, "Guard", "سریع بیا تو!", "[urgent]"),
    (23.0, 24.4, "Guard", "در رو ببند! دیگه هیچی نگو!", "[whispers, harsh]"),
    (24.7, 26.0, "Lena", "اون هنوز بیرونه!", "[crying, whispers]"),
    (27.0, 28.6, "Lena", "هیس... آروم باش کوچولو.", "[whispers]"),
    (29.2, 32.4, "Lena", "آرین، نگاه کن. داره می‌لرزه. زیر نیمکت قایم شده.", "[whispers, shaky]"),
    (33.0, 37.0, "Guard", "قانون این‌جا ساده‌ست: در بسته می‌مونه، هر اتفاقی که بیرون بیفته.", "[whispers, cold]"),
    (37.6, 39.6, "Me", "دارن بیشتر می‌شن... دقیقاً کنارشن!", "[whispers, scared]"),
    (40.0, 43.4, "Lena", "بنیامین، کاملاً آروم باش. لطفاً، لطفاً صدا نکن بنیامین.", "[whispers, pleading]"),
    (44.2, 46.0, "Me", "داره ناله می‌کنه! اونا شنیدنش!", "[whispers, panicked]"),
    (46.6, 48.6, "Lena", "آرین، باید بریم بیاریمش!", "[crying, whispers]"),
    (49.0, 50.8, "Me", "دیوونه شدی؟ اون فقط یه سگه!", "[whispers, angry]"),
    (51.4, 53.0, "Lena", "اون فقط یه سگ نیست!", "[crying]"),
    (53.6, 56.0, "Guard", "هر کی بره بیرون، دیگه برنمی‌گرده تو.", "[whispers, serious]"),
    (56.6, 57.8, "Lena", "فقط بیست متره.", "[whispers]"),
    (58.2, 60.4, "Me", "بیست متر و پنجاه تا از اونا.", "[whispers]"),
    (61.0, 63.0, "Lena", "آرین... داره به ما نگاه می‌کنه.", "[whispers, crying]"),
    (63.4, 66.4, "Guard", "در فقط یک بار باز میشه. تو تصمیم می‌گیری.", "[whispers]"),
]
END = 72.6

_P = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "voice", "placed.json")
if _os.path.exists(_P.replace("placed.json", "placed_audio.json")):   # the user's own take (8 Dec): real audio times
    _P = _P.replace("placed.json", "placed_audio.json")
LINES = LINES_RAW
if _os.path.exists(_P):
    _pl = _json.load(open(_P))
    LINES = [(_pl[str(i + 1)][0], _pl[str(i + 1)][1] + 0.2, *ln[2:]) for i, ln in enumerate(LINES_RAW)]
CAPTIONS = [(a, b, w, t) for a, b, w, t, _ in LINES]
