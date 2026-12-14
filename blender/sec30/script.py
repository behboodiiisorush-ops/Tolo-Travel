"""«۳۰ ثانیه» — a Short in the «واگن آخر» toon POV look, a German U-Bahn station at night (German signs, no real place
names). Lena's shoe is stuck in the rails, the train is coming; I get her out and hand her up — then I'm the one left
down there, and a hand reaches for me from an empty platform. The user records the voices (takes/<key>.wav)."""
SCRIPT = [   # (key, speaker, text, delivery)
    ("l1", "lena", "آرین! کمکم کن!", "[screaming, terrified]"),
    ("a1", "arian", "لنا! دستمو بگیر!", "[shouting, panicked]"),
    ("l2", "lena", "پام گیر کرده! نمی‌تونم درش بیارم!", "[crying]"),
    ("a2", "arian", "صبر کن… صبر کن، الان درش میارم!", "[breathless]"),
    ("l3", "lena", "آرین، قطار داره میاد!", "[screaming]"),
    ("m1", "man", "بدش به من! زود باش، پسر!", "[shouting]"),
    ("a3", "arian", "رسیدیم… لنا، حالت خوبه؟", "[breathless, relieved]"),
    ("a4", "arian", "عوضی…!", "[shocked, furious]"),
    ("l4", "lena", "آرین!!", "[screaming]"),
]
NAMES = {"arian": "آرین", "lena": "لنا", "man": "مرد روی سکو"}
if __name__ == "__main__":
    out = ["# «۳۰ ثانیه» — متن صداها (هر نفر یک سطر)", ""]
    for who in ("arian", "lena", "man"):
        ls = [f"{d} {x}" for k, w, x, d in SCRIPT if w == who]
        out += [f"## {NAMES[who]}", "```", f"{NAMES[who]}: " + " | ".join(ls), "```", ""]
    open("voice_script.md", "w").write("\n".join(out))
    print("\n".join(out))
