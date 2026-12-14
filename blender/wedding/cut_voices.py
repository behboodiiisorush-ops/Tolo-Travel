"""Cut the user's one-take ElevenLabs file (voices/raw/rezaei.mp3, Mard voice, all 17 lines in script order)
into voices/Lnn.wav (story order), at the quietest point near each Whisper boundary. The user checked every line:
NO processing at all (no pitch, no loudness change) — only the cut."""
import os, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
SRC = os.path.join(HERE, "voices", "raw", "rezaei.mp3")
# (start, end in the take, story number, who)
SEGS = [(0.0, 3.2, 3, "me"), (3.2, 5.22, 8, "me"), (5.22, 7.64, 9, "me"), (7.64, 12.1, 11, "me"),
        (12.1, 15.8, 15, "me"), (15.8, 18.46, 17, "me"),
        (19.6, 22.2, 1, "bride"), (22.2, 25.42, 7, "bride"), (25.42, 28.78, 10, "bride"),
        (28.78, 31.94, 4, "arin"), (31.94, 35.2, 12, "arin"),
        (35.2, 38.84, 5, "mahsa"), (38.84, 42.48, 13, "mahsa"),
        (42.48, 44.82, 6, "kian"), (44.82, 48.06, 14, "kian"),
        (48.06, 51.5, 2, "rezaei"), (51.5, 58.2, 16, "rezaei")]
# semitones (+ formant handling): the same voice made a little different per character
COLOUR = {"me": "", "rezaei": "rubberband=pitch=0.944:formant=preserved",
          "arin": "rubberband=pitch=1.06:formant=preserved", "kian": "rubberband=pitch=1.12:formant=preserved",
          "bride": "rubberband=pitch=1.19:formant=shifted", "mahsa": "rubberband=pitch=1.26:formant=shifted"}
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                 capture_output=True, check=True).stdout, np.float32)
fr = int(0.02 * SR)
rms = np.sqrt(np.convolve(x ** 2, np.ones(fr) / fr, mode="same"))


def quiet(t, w=0.15):
    a, b = max(0, int((t - w) * SR)), min(len(x), int((t + w) * SR))
    return (a + int(np.argmin(rms[a:b]))) / SR


bounds = sorted(set([s for s, e, n, w in SEGS] + [e for s, e, n, w in SEGS]))
snap = {t: (quiet(t) if 0 < t < len(x) / SR - 0.1 else t) for t in bounds}
os.makedirs(os.path.join(HERE, "voices"), exist_ok=True)
for s, e, n, who in SEGS:
    a, b = int(snap[s] * SR), int(snap[e] * SR)
    seg = x[a:b]
    on = np.where(np.abs(seg) > 10 ** (-42 / 20))[0]
    seg = seg[max(0, on[0] - 480):on[-1] + 2400]
    af = ["afade=t=in:d=0.005"]   # only a 5 ms click guard
    out = os.path.join(HERE, "voices", f"L{n:02d}.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-i", "pipe:0", "-af",
                    ",".join(af), "-ac", "2", "-ar", str(SR), out], input=seg.tobytes(), check=True)
    print(f"L{n:02d} {who:7s} {len(seg) / SR:5.2f}s")
