"""The user's own take (user_voice/take1.mp3) -> voices/clips/<key>.wav: cut, trimmed, loudness-matched (I=-16).
The TV lines get a light TV-speaker colour, the voice behind the front door a light muffled colour.
(No generated voices: user rule.)"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "user_voice"))
from segments import SEG  # noqa: E402
SRC = os.path.join(HERE, "user_voice", "take1.mp3")
TRIM = ("silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-50dB,areverse")
TV = "highpass=f=220,lowpass=f=6500,acrusher=bits=13:mix=0.05,aecho=0.8:0.4:12:0.12"
DOOR = "lowpass=f=3200,aecho=0.8:0.45:20:0.2"
FX = {k: TV for k in ("tv1", "tv2", "tv3", "tv4")} | {"st1": DOOR, "st2": DOOR}
out = os.path.join(HERE, "voices", "clips")
os.makedirs(out, exist_ok=True)
for k, a, b in SEG:
    af = [TRIM] + ([FX[k]] if k in FX else []) + ["loudnorm=I=-16:TP=-1.5:LRA=11",
                                                   "afade=t=in:d=0.02,areverse,afade=t=in:d=0.05,areverse"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", SRC, "-af", ",".join(af),
                    "-ar", "48000", "-ac", "1", os.path.join(out, k + ".wav")], check=True)
print("clips ready")
