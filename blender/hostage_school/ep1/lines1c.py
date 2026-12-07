"""Episode 1, scene 1 v3 (POV through Arian), 70 s (the user: «باید ۷۰ ثانیه باشه»).
0-36 s as lines1b (the blast, the window, under the desks); 36-70 s: footsteps in the corridor, the door is kicked in,
two masked men, «everyone up», the teacher steps in front and is shoved down, Daniel whispers, the thin one shouts
into my face, the big one on the radio: «the boy is here», he walks up to me: «you... are Arian?» -> question card.
Voices: the user records them (voice_script_s1c.md); files go to voices/<fn>.mp3."""
from lines1b import FPS, BOOM, LINES as LINES_B, NAMES as NAMES_B

SHOTS = [
    (0.0, 3.0, "A", "Daniel beside me — the quake joke"),
    (3.0, 6.0, "B", "the blast"),
    (6.0, 11.0, "C", "at the window: the gate burns, the cars race in"),
    (11.0, 14.0, "D", "Daniel beside me at the window"),
    (14.0, 19.0, "E", "the men walk to the school"),
    (19.0, 22.0, "F", "the leader looks up at me (black-and-white, only red)"),
    (22.0, 27.0, "G", "the teacher: under the desks"),
    (27.0, 36.0, "H", "under the desk: Daniel and Sara"),
    (36.0, 52.0, "I", "footsteps, the door is kicked in, the men, the teacher is shoved down"),
    (52.0, 62.0, "J", "Daniel whispers, the thin one shouts at me, the radio"),
    (62.0, 70.0, "K", "the big one walks up to me (black-and-white, only red); question card"),
]
END = 70.0
LINES = LINES_B + [
    (42.6, 44.6, "a1", "همه بلند شید! دستا بالا!", "11_a1_up"),
    (46.4, 49.2, "teacher", "اینا بچه‌ان. هر چی می‌خواین از من بخواین.", "12_teacher_me"),
    (49.4, 50.8, "a2", "برو کنار، پیرمرد.", "13_a2_move"),
    (52.2, 54.4, "daniel", "آرین... من نمی‌خوام بمیرم.", "14_daniel_die"),
    (54.9, 55.8, "a2", "ساکت!", "15_a2_quiet"),
    (58.6, 62.0, "a1", "طبقه‌ی اول تحت کنترله... پسره همین‌جاست.", "16_a1_radio"),
    (65.8, 67.4, "a1", "تو... آرینی؟", "17_a1_arian"),
]
# the user's own recording (voices/user_take, cut by cut.py): where each line starts in the film; captions follow
# the real lengths. Line 01 is cut off by the blast.
USER_START = {"01_daniel_quake": 0.05, "06_daniel_who": 11.5, "07_teacher_desks": 22.2, "08_daniel_real": 27.7,
              "09_sara_breathe": 29.95, "10_arian_money": 32.85, "11_a1_up": 42.5, "12_teacher_me": 46.3,
              "13_a2_move": 49.35, "14_daniel_die": 52.0, "15_a2_quiet": 54.85, "16_a1_radio": 58.5,
              "17_a1_arian": 65.6}


def _user_lines():
    import os, wave
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voices", "user_take")
    out = []
    for a, b, who, text, fn in LINES:
        p = os.path.join(d, fn + ".wav")
        if fn in USER_START and os.path.exists(p):
            with wave.open(p) as w:
                dur = w.getnframes() / w.getframerate()
            a = USER_START[fn]
            b = min(a + dur - 0.04, BOOM - 0.05) if fn == "01_daniel_quake" else a + dur - 0.04
        out.append((a, b, who, text, fn))
    return out


LINES = _user_lines()
NAMES = dict(NAMES_B, a1="مرد نقاب‌دار", a2="مرد لاغر")
BW_SHOTS = ("F", "K")
QUESTION = (67.8, "چرا دنبال آرین‌ان؟")
KICK = 40.5          # the door flies open


def fr(t):
    return int(round(t * FPS)) + 1


def shot_at(t):
    for a, b, s, _ in SHOTS:
        if a <= t < b:
            return s
    return SHOTS[-1][2]
