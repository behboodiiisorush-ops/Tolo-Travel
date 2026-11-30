"""ElevenLabs lines el/<key>.mp3 -> voices/clips/<key>.wav: trimmed, per-character colour (el_voices.VOICES),
loudness-matched (loudnorm I=-16)."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES  # noqa: E402
from el_voices import VOICES  # noqa: E402
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse")
out = os.path.join(HERE, "voices", "clips")
os.makedirs(out, exist_ok=True)
for k, who, _ in LINES:
    fx = VOICES[who][2]
    af = [TRIM] + ([fx] if fx else []) + ["loudnorm=I=-16:TP=-1.5:LRA=11",
                                          "afade=t=in:d=0.02,areverse,afade=t=in:d=0.05,areverse"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(HERE, "el", k + ".mp3"), "-af", ",".join(af),
                    "-ar", "48000", "-ac", "1", os.path.join(out, k + ".wav")], check=True)
print("clips ready")
