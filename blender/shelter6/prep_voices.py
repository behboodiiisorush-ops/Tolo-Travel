"""ElevenLabs takes el_voice/<key>.mp3 -> voices/clips/<key>.wav (trimmed, 48 kHz mono, loudness-matched; Lena pitched up
gently with formants kept; stranger 1 inside his glass helmet; the loudspeaker with a light echo).  Then layout.py."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse")
VISOR = "highpass=f=150,lowpass=f=6500,aecho=0.8:0.4:12|24:0.18|0.1"
PA = "highpass=f=250,lowpass=f=5000,aecho=0.8:0.35:60|130:0.15|0.08"
WHO = {"Lena": "rubberband=pitch=1.19:formant=preserved", "Stranger 1": VISOR, "Speaker": PA}
out = os.path.join(HERE, "voices", "clips")
os.makedirs(out, exist_ok=True)
for key, who, _ in LINES:
    af = [TRIM] + ([WHO[who]] if who in WHO else []) + ["loudnorm=I=-16:TP=-1.5:LRA=11",
                                                          "afade=t=in:d=0.02,areverse,afade=t=in:d=0.05,areverse"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(HERE, "el_voice", key + ".mp3"), "-af",
                    ",".join(af), "-ar", "48000", "-ac", "1", os.path.join(out, key + ".wav")], check=True)
print("clips ready")
