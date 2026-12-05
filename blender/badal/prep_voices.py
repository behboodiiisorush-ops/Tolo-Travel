"""ElevenLabs v3 takes voices/el/<key>.mp3 -> voices/clips/<key>.wav (trimmed, 48 kHz mono, loudness-matched).
Lena is pitched up gently with formants kept; the fake Mom is a little lower with a faint hollow double;
the second Lena gets the same faint hollow double.   Then layout.py (or fit to the current timeline)."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse")
HOLLOW = "aecho=0.85:0.5:28|55:0.22|0.12"
WHO = {"Lena": "rubberband=pitch=1.12:formant=preserved",
       "Lena2": "rubberband=pitch=1.12:formant=preserved," + HOLLOW,
       "FakeMom": "rubberband=pitch=0.95:formant=preserved," + HOLLOW}
out = os.path.join(HERE, "voices", "clips")
os.makedirs(out, exist_ok=True)
for key, who, _ in LINES:
    af = [TRIM] + ([WHO[who]] if who in WHO else []) + ["loudnorm=I=-16:TP=-1.5:LRA=11",
                                                          "afade=t=in:d=0.02,areverse,afade=t=in:d=0.05,areverse"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(HERE, "voices", "el", key + ".mp3"), "-af",
                    ",".join(af), "-ar", "48000", "-ac", "1", os.path.join(out, key + ".wav")], check=True)
print("clips ready")
# me2 is 0.3 s longer than its place in the rendered timeline: fit it so the picture stays as rendered
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(out, "me2.wav"), "-af", "atempo=1.12",
                os.path.join(out, "me2_.wav")], check=True)
os.replace(os.path.join(out, "me2_.wav"), os.path.join(out, "me2.wav"))
