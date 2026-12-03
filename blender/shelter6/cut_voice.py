"""The user's take -> voices/clips/<key>.wav: cut, trimmed, loudness-matched, with the colour of each voice
(stranger 1 behind his glass visor, the loudspeaker voice)."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "user_voice"))
from segments import SEG  # noqa: E402
SRC = os.path.join(HERE, "voices", "user", "mard_all.mp3")
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse")
VISOR = "highpass=f=180,lowpass=f=5200,aecho=0.8:0.5:12|24:0.25|0.15"          # inside a glass helmet
PA = ("highpass=f=450,lowpass=f=3300,acompressor=threshold=-22dB:ratio=8:attack=5:release=80,volume=3,"
      "asoftclip=type=tanh,equalizer=f=1800:t=q:w=1.2:g=6,aecho=0.8:0.55:110|230:0.32|0.18")   # a ceiling loudspeaker in a big hall
LENA = "rubberband=pitch=1.189:formant=preserved"                               # +3 st, child
FX = {"lena1": LENA, "lena2": LENA, "lena3": LENA, "lena4": LENA, "lena5": LENA, "str1": VISOR, "spk1": PA}
out = os.path.join(HERE, "voices", "clips")
os.makedirs(out, exist_ok=True)
for k, a, b in SEG:
    af = [TRIM] + ([FX[k]] if k in FX else []) + ["loudnorm=I=-16:TP=-1.5:LRA=11",
                                                   "afade=t=in:d=0.02,areverse,afade=t=in:d=0.05,areverse"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", SRC, "-af", ",".join(af),
                    "-ar", "48000", "-ac", "1", os.path.join(out, k + ".wav")], check=True)
print("clips ready")
