"""Cut the user's own ElevenLabs take (take_man.mp3, all 12 lines in voice-script order, 2026-12-02) into one wav
per line (voices/<fn>.wav). Used exactly as made (the user: «هیچ صدایی تو تغییر نده»): no filters, no pitch, no
per-line loudness change; only cuts at the silences (40 ms margins, 10 ms fades)."""
import os, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "take_man.mp3"), "-ac", "1",
                                  "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
PAD = 0.04
CUTS = [("01_daniel_lie", 0.08, 2.28), ("02_leader_leave", 2.56, 3.38), ("03_leader_someone", 5.26, 7.41),
        ("11_leader_told", 9.28, 12.0), ("12_leader_down", 13.71, 14.56), ("04_man_found", 14.9, 17.15),
        ("06_man_father", 18.83, 20.76), ("08_man_ask", 22.55, 25.58), ("05_arian_who", 26.04, 27.54),
        ("07_arian_what", 28.6, 31.29), ("09_sara_recorded", 31.53, 33.77), ("10_teacher_me", 34.0, 37.23)]
for fn, s, t in CUTS:
    y = x[max(0, int((s - PAD) * SR)):min(len(x), int((t + PAD) * SR))].copy()
    f = int(0.01 * SR)
    y[:f] *= np.linspace(0, 1, f)
    y[-f:] *= np.linspace(1, 0, f)
    with wave.open(os.path.join(HERE, "..", fn + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    print(fn, round(len(y) / SR, 2))
