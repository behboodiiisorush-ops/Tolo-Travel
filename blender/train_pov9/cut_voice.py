"""The user's own take (user_voice/take1.mp3) -> voices/clips/<key>.wav: cut, trimmed, loudness-matched (I=-16).
(No effects: each character already has its own voice in the take.)
(No generated voices: user rule.)"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "user_voice"))
from segments import SEG  # noqa: E402
SRC = os.path.join(HERE, "user_voice", "take1.mp3")
TRIM = ("silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-50dB,areverse")


FX = {}                     # the user's voices are used as they are
out = os.path.join(HERE, "voices", "clips")
os.makedirs(out, exist_ok=True)
for k, a, b in SEG:
    af = [TRIM] + ([FX[k]] if k in FX else []) + ["loudnorm=I=-16:TP=-1.5:LRA=11",
                                                   "afade=t=in:d=0.02,areverse,afade=t=in:d=0.05,areverse"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", SRC, "-af", ",".join(af),
                    "-ar", "48000", "-ac", "1", os.path.join(out, k + ".wav")], check=True)
print("clips ready")
