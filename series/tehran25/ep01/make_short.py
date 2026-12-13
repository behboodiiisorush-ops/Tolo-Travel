"""3-minute cut of ep01: 11 images the user already made + 7 new ones. Writes EP01_SHORT.md."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from make_md import STYLE, TEHRAN, C
E = lambda s: s.format(**C)
NEW = {
 'N1': ("Office, Sara and Amir", "{S} rushing toward {N} {Nday} with a paper coffee cup and a dramatic worried face, behind them {A} at his desk smiling calmly and holding up a blue folder, open-plan advertising agency office, monstera plants, big windows over Tehran with Milad Tower in the distance", False),
 'N2': ("Café, two-shot", "{N} {Nday} and {S} sitting at a wooden café table with tea glasses and a slice of cake, Sara leaning in with a hesitant serious face, warm Edison bulbs, rain streaking down the big window, wet Tehran street outside", True),
 'N3': ("Café, Nazanin close-up", "close-up of {N}, frozen in shock, her tea glass stopped halfway to her lips, eyes wide, warm café light, rainy window behind her", False),
 'N4': ("Flashback, Arman leaves", "flashback memory three years ago, desaturated blue tones: {R} walking away alone into a rainy night street in Tehran, seen from behind, wet asphalt reflecting street lights", True),
 'N5': ("Bedroom at night, Nazanin answers", "{N} {Nhome} sitting on her bed at night holding a phone to her ear, cautious and tense face, fairy lights, rain on the window, Milad Tower lit up at night outside", False),
 'N6': ("Phone, incoming call", "close-up of a hand holding a smartphone in a dark bedroom, the screen shows an incoming call from «آرمان» with his small profile photo, a green and a red button, rain light from the window", False),
 'N7': ("Arman under a streetlamp", "{R} standing alone under a streetlamp on an empty Tehran alley at night in the rain, phone to his ear, wet hair, eyes full of regret, dark apartment buildings behind", True),
}
# (image, seconds, camera note, lines)
CUT = [
 ("street wide (your image 9)", 6, "title «تهران؛ ساعت ۲۵ — قسمت ۱: ساعت ۷:۳۰», slow push-in", []),
 ("alarm 07:30 (image 1)", 5, "slow zoom to the clock", [("NAZANIN","[groggy] هوم… [gasps] وای! هفت و نیم شد؟!")]),
 ("stretch (image 4)", 4, "slight push", []),
 ("reading phone (image 2)", 4, "push to her face", []),
 ("phone screen (image 3)", 7, "slow pan down the messages", [("NAZANIN","[reading, shocked] اجاره؟ تا امروز؟! [sighs] آخه از کجا بیارم…")]),
 ("kitchen (image 6)", 10, "slow push-in", [("MAHNAZ","[gentle, suspicious] چی شده مادر؟ باز صاحبخونه پیام داده؟"),("NAZANIN","[sighs] آره مامان… اجاره رو می‌خواد.")]),
 ("kitchen (image 7), close on Mahnaz", 7, "push to Mahnaz", [("MAHNAZ","[warm, reassuring] غصه نخور عزیزم. خدا بزرگه، یه کاریش می‌کنیم.")]),
 ("street + metro sign (image 8)", 5, "tracking", []),
 ("metro (image 11)", 5, "slow push-in", []),
 ("N1", 10, "slight push", [("SARA","[dramatic, fast] دختر کجایی تو؟! رئیس سه بار سراغتو گرفت!"),("AMIR","[calm] نگران نباش. فایلا آماده‌ست.")]),
 ("N2", 12, "slow push-in", [("SARA","[hesitant] یه چیزی بگم، [pause] قول بده عصبانی نشی… [quietly] آرمان برگشته.")]),
 ("N3", 5, "zoom to her eyes", [("NAZANIN","[stunned, whispering] آرمان؟… [pause] بعد از سه سال؟")]),
 ("N4", 6, "flashback look", [("NAZANIN","[bitter] همونی که بدون یه کلمه گذاشت و رفت؟")]),
 ("sunset street (image 10)", 6, "slow pan, day turns to night", []),
 ("N6", 4, "phone vibrates", []),
 ("N5", 5, "slow push-in", [("NAZANIN","[cautious] الو؟")]),
 ("N7", 8, "slow push-in", [("ARMAN","[low, emotional] نازنین… [pause] منم. آرمان. [softly] برگشتم تهران.")]),
 ("N5, close crop", 5, "push to her face", [("NAZANIN","[shaking, angry] تو؟… [pause] چطور جرأت می‌کنی به من زنگ بزنی؟")]),
 ("N7, close crop", 10, "very slow push-in", [("ARMAN","[serious] اون چیزی که سه سال پیش بهت گفتم… [pause] دروغ بود. [whispers] من خودم نرفتم.")]),
 ("N5, extreme close on her eyes", 6, "then black + «ادامه دارد»", [("NAZANIN","[whispers] یعنی چی…؟")]),
]
o = ["# «تهران؛ ساعت ۲۵» — قسمت ۱ «ساعت ۷:۳۰» — نسخهٔ کوتاه (~۳ دقیقه)\n",
     f"{len(CUT)} shots, about {sum(c[1] for c in CUT)} s of picture plus breathing room ≈ 3 minutes.",
     "11 images are already made by the user. Only 7 new images are needed (N1–N7).\n",
     "## New images to make\n"]
for k,(title,desc,teh) in NEW.items():
    o.append(f"### {k} · {title}\n```\n{STYLE}. {E(desc)}" + (f". {TEHRAN}" if teh else "") + "\n```\n")
o.append("## Cut, in order (with voice lines)\n")
for i,(img,sec,cam,lines) in enumerate(CUT,1):
    o.append(f"### {i}. {img} · ~{sec}s · {cam}")
    for sp,t in lines: o.append(f"**{sp}**\n```\n{t}\n```")
    o.append("")
open('EP01_SHORT.md','w').write("\n".join(o))
print(len(CUT), sum(c[1] for c in CUT))
