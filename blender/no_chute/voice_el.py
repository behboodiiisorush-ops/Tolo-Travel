"""Place the ElevenLabs lines of «بدون چتر» (voice/el/lNN.mp3, voices picked by the user: Arin = Arash,
Kian = Amin.GS, bodyguard = Amir Kiani, pilot = Omid) on their caption windows.
Each line: loudnorm I=-16, sped up gently (≤ 1.12x) only if longer than its window; the pilot gets a light
cabin-speaker colour.  -> voice/lines/lNN.f32 (48 kHz mono), voice/lNN.wav (for lips), voice/placed.json"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES_RAW  # noqa: E402
SR = 48000
V = os.path.join(HERE, "voice")
os.makedirs(os.path.join(V, "lines"), exist_ok=True)
placed = {}
for i, (a, b, who, text, _) in enumerate(LINES_RAW, 1):
    src = os.path.join(V, "el", f"l{i:02d}.mp3")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                               capture_output=True, text=True).stdout)
    tempo = min(1.12, max(1.0, dur / (b - a)))
    af = f"atempo={tempo:.3f}," if tempo > 1.001 else ""
    if who == "Pilot":
        af += "highpass=f=220,lowpass=f=5500,"
    af += "loudnorm=I=-16:TP=-1.5:LRA=7"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    x.tofile(os.path.join(V, "lines", f"l{i:02d}.f32"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                    "-i", os.path.join(V, "lines", f"l{i:02d}.f32"), os.path.join(V, f"l{i:02d}.wav")], check=True)
    placed[str(i)] = [a, round(a + len(x) / SR, 3)]
    print(i, who, f"{dur:.2f}s x{tempo:.2f} -> {a:.2f}-{a + len(x) / SR:.2f} (window {a}-{b})")
json.dump(placed, open(os.path.join(V, "placed.json"), "w"), indent=1)
