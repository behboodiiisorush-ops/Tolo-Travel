"""ElevenLabs lines (voices/raw/<key>.mp3, eleven_multilingual_v2) -> voices/clips/<key>.wav:
trimmed, the boy (Mard) and Lena (Rashnow) pitched up gently with formants kept, Mom's voice through a light radio
colour, the rescuer lightly muffled by his respirator; every line loudness-matched (I=-16)."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
TRIM = ("silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-50dB,areverse")
FX = {"Me": "rubberband=pitch=1.1225:formant=preserved",            # +2 semitones: a teenage boy
      "Lena": "rubberband=pitch=1.1225:formant=preserved",          # +2 semitones: a girl
      "Radio": "highpass=f=300,lowpass=f=3800,acrusher=bits=12:mix=0.08,aecho=0.8:0.3:9:0.1",
      "Rescuer": "lowpass=f=5200,aecho=0.8:0.25:6:0.08"}
os.makedirs(os.path.join(HERE, "voices", "clips"), exist_ok=True)
for k, who, _ in LINES:
    af = [TRIM, FX[who], "loudnorm=I=-16:TP=-1.5:LRA=11", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.05,areverse"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(HERE, "voices", "raw", k + ".mp3"), "-af",
                    ",".join(af), "-ar", "48000", "-ac", "1", os.path.join(HERE, "voices", "clips", k + ".wav")],
                   check=True)
print("clips ready")
