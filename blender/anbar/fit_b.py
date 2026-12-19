"""Trim each ElevenLabs take (silence at both ends), loudness-match to -16 LUFS, and write timing_b.json
(line start/end on the film timeline = wished start from lines_a.SCRIPT, never overlapping the previous line)."""
import json, os, subprocess
from lines_b import SCRIPT
os.makedirs("voices_fit_b", exist_ok=True)
tm, last = {}, 0.0
for t0, who, fn, p in SCRIPT:
    src, out = f"voices_b/{fn}.mp3", f"voices_fit_b/{fn}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af",
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,"
        "afade=t=in:d=0.03,areverse,afade=t=in:d=0.01,loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "1", out], check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                             capture_output=True, text=True).stdout)
    a = max(t0, last + 0.25)
    tm[fn] = (round(a, 3), round(a + d, 3))
    last = a + d
    print(f"{fn:20s} {a:6.2f} {a+d:6.2f} ({d:.2f})")
json.dump(tm, open("timing_b.json", "w"), indent=1)
