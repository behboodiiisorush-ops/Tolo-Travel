"""Cut the user's own recording (take_all.mp3, all 13 lines in order, 2026-11-29) into one wav per line.
The voices are used exactly as recorded (the user: «هیچ صدایی تو تغییر نده»): no filters, no pitch, no per-line
loudness change; only cuts at the silences (40 ms margins). Line 01 is three phrases with the pauses between them
shortened so it fits before the blast at 3 s.  -> voices/user_take/<fn>.wav"""
import os, subprocess
import numpy as np
import wave
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "take_all.mp3"), "-ac", "1",
                                  "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
PAD = 0.04
# (fn, [(start, end), ...] in the take, gap between pieces in s)
CUTS = [
    ("01_daniel_quake", [(0.19, 1.04), (1.61, 2.96), (3.37, 4.71)], 0.12),
    ("06_daniel_who", [(6.22, 8.32)], 0),
    ("08_daniel_real", [(9.73, 11.65)], 0),
    ("14_daniel_die", [(13.10, 15.69)], 0),
    ("09_sara_breathe", [(16.16, 18.93)], 0),
    ("10_arian_money", [(19.33, None)], 0),          # end: the quiet point before the teacher (found below)
    ("07_teacher_desks", [(None, 25.35)], 0),
    ("12_teacher_me", [(26.38, 29.07)], 0),
    ("11_a1_up", [(29.38, 31.12)], 0),
    ("16_a1_radio", [(32.33, 35.80)], 0),
    ("17_a1_arian", [(37.08, 39.02)], 0),
    ("13_a2_move", [(39.59, 40.80)], 0),
    ("15_a2_quiet", [(41.90, 42.84)], 0),
]
# Arian's last word and the teacher's shout run together: split at the quietest 20 ms between 21.8 and 22.5 s
hop = int(0.02 * SR)
a, b = int(21.8 * SR), int(22.5 * SR)
e = [np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(a, b - hop, hop)]
SPLIT = (a + int(np.argmin(e)) * hop + hop // 2) / SR
print("arian/teacher split at", round(SPLIT, 3))


def piece(s, t):
    s = SPLIT if s is None else s
    t = SPLIT if t is None else t
    i, j = max(0, int((s - PAD) * SR)), min(len(x), int((t + PAD) * SR))
    y = x[i:j].copy()
    f = int(0.01 * SR)
    y[:f] *= np.linspace(0, 1, f)
    y[-f:] *= np.linspace(1, 0, f)
    return y


if __name__ == "__main__":
    for fn, parts, gap in CUTS:
        ys = []
        for k, (s, t) in enumerate(parts):
            if k:
                ys.append(np.zeros(int(gap * SR), np.float32))
            ys.append(piece(s, t))
        y = np.concatenate(ys)
        with wave.open(os.path.join(HERE, fn + ".wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
        print(fn, round(len(y) / SR, 2), "s")
