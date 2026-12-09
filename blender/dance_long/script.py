"""«تب رقص» — the long version (~6 min, 16:9) in the «واگن آخر» toon POV look + a vertical Short (the trailer).
A night train in Germany. Mom (a nurse), Arian (POV) and little Lena with her bunny «پشمک». The bistro's rye bread is
poisoned with ergot: a man starts to dance, bleeds, bites; Lena ate one bite. The conductor locks Mom and Lena out
and uncouples the wagon; over the widening gap Arian can pull only one of them across.
SCRIPT: (key, speaker, text, delivery) in story order. The user records every line himself."""
SCRIPT = [
    # 1 — boarding, the bistro (Bordbistro)
    ("m01", "mom", "آرین، بلیت‌ها رو نگه دار. واگن هشت، صندلی چهل و پنج و چهل و شش.", "[warmly]"),
    ("a01", "arian", "باشه مامان… لنا باز خرگوشش رو آورده!", "[teasing]"),
    ("l01", "lena", "اسمش خرگوش نیست! اسمش پشمکه!", "[childlike, offended]"),
    ("m02", "mom", "دعوا نکنید. لنا، گشنته؟ بریم بوفه یه چیزی بگیریم.", "[laughs softly]"),
    ("s01", "seller", "نون تازه‌ست، همین الان از فر اومده. دوتا بدم؟", "[friendly, tired]"),
    ("m03", "mom", "دوتا لطفاً. یکی هم برای صبح.", "[polite]"),
    ("a02", "arian", "مامان، چرا این نون‌ها خال‌خالی‌ان؟ این دونه‌های سیاه چیه؟", "[curious]"),
    ("s02", "seller", "چیزی نیست پسرم، نون چاوداره. همیشه همین‌جوریه.", "[dismissive]"),
    ("l02", "lena", "من گاز می‌زنم! … مممم، خوشمزه‌ست!", "[happy, excited]"),
    ("m04", "mom", "بقیه‌ش رو بذار برای صبح، عزیزم.", "[gently]"),
    # 2 — back in wagon 8: the strange man
    ("a03", "arian", "مامان… اون مرده رو ببین. داره با انگشتاش روی شیشه ضرب می‌گیره.", "[whispers, uneasy]"),
    ("m05", "mom", "شاید آهنگ گوش می‌ده. زل نزن، زشته.", "[calm]"),
    ("d01", "dancer", "هه… هه هه… می‌شنوید؟ موسیقی رو می‌شنوید؟", "[giggling, creepy]"),
    ("g01", "green", "آقا! ساکت باشید لطفاً، بچه‌ها خوابن!", "[annoyed]"),
    ("d02", "dancer", "نمی‌تونم وایسم! پاهام… پاهام خودشون می‌رقصن!", "[laughing, manic]"),
    ("l03", "lena", "آرین… اون مرده توی راهرو داره می‌رقصه… دستاش خونیه!", "[whispers, scared]"),
    ("a04", "arian", "لنا! از راهرو بیا کنار!", "[shouting]"),
    ("y01", "young", "این دیگه چشه؟ صبر کن ازش فیلم بگیرم…", "[nervous laugh]"),
    ("g02", "green", "گازم گرفت! کمک!", "[screaming in pain]"),
    ("y02", "young", "ولش کن! ولش کن دیوونه!", "[shouting]"),
    # 3 — the announcement
    ("p01", "pa", "توجه! از نون و شیرینی‌های بوفه‌ی قطار نخورید. لطفاً سر جاهاتون بمونید.", "[calm but urgent, announcement]"),
    ("m06", "mom", "لنا! تو که اون نون رو خوردی!", "[panicked]"),
    ("l04", "lena", "فقط یه گاز، مامان…", "[small voice, guilty]"),
    ("m07", "mom", "نگاهم کن عزیزم… سرت گیج نمی‌ره؟ دستات چی؟", "[shaky, trying to stay calm]"),
    ("l05", "lena", "یه کم… یه کم سرده.", "[unsure, quiet]"),
    ("a05", "arian", "مامان، یعنی لنا هم مثل اون مرد می‌شه؟", "[scared]"),
    ("m08", "mom", "نه! یه گاز چیزی نیست. من پرستارم، می‌دونم چیکار کنم.", "[firmly]"),
    ("y03", "young", "وای نه… منم خوردم… من یه دونه کامل خوردم!", "[panicked]"),
    ("y04", "young", "چرا… چرا نمی‌تونم جلوی خنده‌م رو بگیرم؟!", "[laughing uncontrollably, terrified]"),
    # 4 — the conductor, the run
    ("k01", "conductor", "همه برید جلو! به همه چی چنگ می‌زنن!", "[shouting]"),
    ("a06", "arian", "دارن از وسط واگن میان!", "[panting, terrified]"),
    ("m09", "mom", "بدو آرین! لنا با من!", "[shouting]"),
    ("l06", "lena", "پشمک! پشمکم افتاد!", "[screaming]"),
    ("m10", "mom", "ولش کن لنا! بیا!", "[shouting]"),
    ("a07", "arian", "صبر کن، من برش می‌دارم! … گرفتمش!", "[shouting, breathless]"),
    ("d03", "dancer", "بیا برقص… بیا با ما برقص…", "[singing, creepy]"),
    ("g03", "green", "درو ببندید!", "[frantic]"),
    # 5 — the glass door
    ("k02", "conductor", "در رو ببند! این مسریه!", "[shouting, panicked]"),
    ("a08", "arian", "نه! مامانم پشت دره!", "[screaming]"),
    ("m11", "mom", "نه! من پرستارم! این ارگوته… یه قارچ توی آرد چاوداره! مسری نیست!", "[desperate, shouting through glass]"),
    ("k03", "conductor", "برام مهم نیست. واگن رو جدا می‌کنم.", "[cold, firm]"),
    ("a09", "arian", "خواهش می‌کنم! درو باز کنید! اونا مریض نیستن!", "[begging]"),
    ("g04", "green", "اون منو گاز گرفت! اگه منم مثل اونا بشم چی؟!", "[hysterical]"),
    ("m12", "mom", "خانم، گاز گرفتن مسری نیست! فقط یه زخمه!", "[urgent, through glass]"),
    ("k04", "conductor", "هیچ‌کس این در رو باز نمی‌کنه!", "[shouting]"),
    # 6 — her fingers burn, they come closer
    ("a10", "arian", "مامان و خواهرم اون تون!", "[desperate shouting]"),
    ("l07", "lena", "آرین… انگشتام داره می‌سوزه…", "[crying, in pain]"),
    ("m13", "mom", "این از سمّه… دست‌ها سرد می‌شن و می‌سوزن.", "[shaky, scared]"),
    ("m14", "mom", "آرین گوش کن! اگه زود بهش دارو برسه، خوب می‌شه. بیمارستان!", "[urgent]"),
    ("g05", "green", "بچه داره می‌لرزه!", "[horrified]"),
    ("m15", "mom", "برو عقب! به بچه‌م دست نزن!", "[screaming, fighting]"),
    ("k05", "conductor", "واگن داره جدا می‌شه. همین الان!", "[yelling]"),
    ("a11", "arian", "نه! نکن!", "[screaming]"),
    # 7 — the gap
    ("a12", "arian", "مامان! بپر این‌ور!", "[screaming]"),
    ("g06", "green", "فاصله خیلی زیاده!", "[screaming]"),
    ("k06", "conductor", "فقط یکی رو می‌تونی بکشی، پسر!", "[shouting over the wind]"),
    ("m16", "mom", "لنا رو بگیر. توی بیمارستان خوب می‌شه.", "[urgent, loving]"),
    ("l08", "lena", "نه! اول مامان!", "[sobbing]"),
    ("g07", "green", "درست پشت سرشونن!", "[screaming]"),
    ("m17", "mom", "آرین، عزیزم… خواهرت رو بکش.", "[softly, tearful]"),
    ("l09", "lena", "مامان رو اونجا ول نکن!", "[screaming, crying]"),
    ("a13", "arian", "مامان… من… من نمی‌تونم…", "[breathless, crying]"),
    ("m18", "mom", "تو می‌تونی. محکم بگیرش. حالا!", "[loving, desperate]"),
]
NAMES = {"arian": "آرین", "lena": "لنا", "mom": "مامان", "conductor": "مأمور قطار", "green": "زن ژاکت سبز",
         "dancer": "مرد رقصان", "young": "مسافر جوان", "seller": "فروشنده‌ی بوفه", "pa": "بلندگوی قطار"}
ORDER = ["arian", "lena", "mom", "conductor", "green", "dancer", "young", "seller", "pa"]

if __name__ == "__main__":
    out = ["# «تب رقص» — لانگ (۶ دقیقه) + شرت — متن صداها", "",
           "هر نفر یک سطر، به ترتیب داستان، جمله‌ها با « | » جدا شده‌اند.", ""]
    for who in ORDER:
        ls = [f"{d} {x}" for k, w, x, d in SCRIPT if w == who]
        out += [f"## {NAMES[who]} ({len(ls)} جمله)", "```", f"{NAMES[who]}: " + " | ".join(ls), "```", ""]
    open("voice_script.md", "w").write("\n".join(out))
    print(len(SCRIPT), "lines")
