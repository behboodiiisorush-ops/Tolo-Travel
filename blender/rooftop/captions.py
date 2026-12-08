"""«پشت بام» — every spoken line (seconds in the story; voices: ElevenLabs eleven_v3, language fa).
Single source for captions, lip sync and the mix.  Me = amir, Arian = Danesh, the leader = Farshad."""
# (start, end, who, text, key)   end = start + clip length (clips/<key>.wav)
LINES = [
    (0.8, 3.71, "arian", "از اینجا کل شهر زیر پامونه.", "a1"),
    (4.3, 7.32, "me", "آره... ولی چرا این وقت شب منو آوردی اینجا؟", "m1"),
    (8.7, 10.37, "leader", "خودشه! بگیریدش!", "l1"),
    (10.5, 12.07, "me", "آرین... برو عقب!", "m2"),
    (12.15, 14.95, "leader", "مراقب باشید... تکواندو کاره!", "l0"),
    (14.95, 16.87, "arian", "مراقب باش! پشتت!", "a2"),
    (20.4, 23.09, "me", "کی... کی شما رو فرستاده؟!", "m3"),
    (23.4, 25.67, "leader", "هنوز نفهمیدی؟", "l2"),
    (25.9, 27.33, "arian", "ببخشید، داداش.", "a3"),
    (27.7, 28.43, "me", "نه!", "m4"),
    (30.6, 32.91, "leader", "تموم شد... مُرد.", "l3"),
    (33.4, 36.25, "arian", "آره... مُرد.", "a4"),
]
NAMES = {"me": "من", "arian": "آرین", "leader": "سردسته"}
TITLE = "پشت بام"
END = 42.0
HOOK_T0 = 26.6                  # the 4-second hook at the start: Arian's push and the fall
QUESTION = "آرین چرا هلش داد؟"
OPTIONS = ("بهش پول داده بودن", "می‌خواست نجاتش بده")


def speaking(who, t):
    return any(a <= t <= b and w == who for a, b, w, _, _ in LINES)
