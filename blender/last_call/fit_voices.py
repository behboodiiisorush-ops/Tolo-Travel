"""Fit every line (voices/el/<key>.mp3 from ElevenLabs, or the user's own recording later) to its frozen slot in
times.py: trim silence, tempo-stretch with rubberband (0.85..1.25, pitch kept), loudnorm.  -> voices/clips/<key>.wav
    python3 fit_voices.py [src_dir]
"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import times as TM
from captions import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "voices", "el")
OUT = os.path.join(HERE, "voices", "clips")
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


os.makedirs(OUT, exist_ok=True)
for k, who, text, _ in LINES:
    src = next((os.path.join(SRC, k + e) for e in (".mp3", ".wav") if os.path.exists(os.path.join(SRC, k + e))), None)
    if not src:
        print("missing", k)
        continue
    tmp = os.path.join(OUT, k + "_trim.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", TRIM, "-ac", "1", "-ar", "48000", tmp], check=True)
    a, b, _ = TM.T[k]
    slot = b - a
    have = dur(tmp)
    tempo = max(0.85, min(1.25, have / slot))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                    f"rubberband=tempo={tempo:.4f}:pitchq=quality,loudnorm=I=-16:TP=-1.5", "-ar", "48000",
                    os.path.join(OUT, k + ".wav")], check=True)
    os.remove(tmp)
    print(f"{k:4s} slot {slot:5.2f}  voice {have:5.2f}  tempo {tempo:.2f}  -> {have / tempo:5.2f}")
