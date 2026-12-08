"""Place the ElevenLabs lines of «فقط یک صدا» (voice/el/lNN.mp3: eleven_v3, language_code "fa"; Arin = Arash,
Lena = Sara, guard = Javid).  Leading/trailing silence trimmed, inner pauses <= 0.2 s, loudnorm I=-16, no pitch
change.  Each line starts at its planned time or right after the line before (never overlapping).
-> voice/lines/lNN.f32 (48 kHz mono), voice/lNN.wav, voice/placed.json"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES_RAW, END  # noqa: E402
SR = 48000
V = os.path.join(HERE, "voice")
os.makedirs(os.path.join(V, "lines"), exist_ok=True)


def decode(path):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le",
                                         "-"], capture_output=True, check=True).stdout, np.float32).copy()


def compact(x, max_gap=0.2, thr_db=-32):
    hop = int(0.01 * SR)
    env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x), hop)])
    on = 20 * np.log10(env + 1e-9) > thr_db + 20 * np.log10(env.max() + 1e-9)
    idx = np.where(on)[0]
    keep, gap = [], 0
    for k in range(idx[0], idx[-1] + 1):
        gap = 0 if on[k] else gap + 1
        if gap * 0.01 <= max_gap:
            keep.append(x[k * hop:(k + 1) * hop])
    pad = np.zeros(int(0.03 * SR), np.float32)
    y = np.concatenate([pad, *keep, pad])
    n = int(0.01 * SR)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return y


def norm(x):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af",
                        "atempo=1.12,loudnorm=I=-16:TP=-1.5:LRA=7", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       input=x.tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


# pause before line i (story beats: the alert, the run, the door, the whimper)
GAP = {3: 2.8, 7: 0.25, 8: 0.9, 10: 0.5, 12: 0.6, 14: 0.35, 15: 0.5, 17: 1.2, 18: 0.4, 21: 0.4, 24: 0.5, 25: 0.4}
placed, prev = {}, 0.0
for i, (a, b, who, text, _) in enumerate(LINES_RAW, 1):
    x = norm(compact(decode(os.path.join(V, "el", f"l{i:02d}.mp3"))))
    start = max(a, prev + GAP.get(i, 0.18))
    end = start + len(x) / SR
    x.tofile(os.path.join(V, "lines", f"l{i:02d}.f32"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                    "-i", os.path.join(V, "lines", f"l{i:02d}.f32"), os.path.join(V, f"l{i:02d}.wav")], check=True)
    placed[str(i)] = [round(start, 3), round(end, 3)]
    prev = end
    print(f"{i:2d} {who:5s} {start:6.2f}-{end:6.2f}  (planned {a})" + ("  <-- late" if start - a > 0.6 else ""))
json.dump(placed, open(os.path.join(V, "placed.json"), "w"), indent=1)
print("last line ends", round(prev, 2), "END", END)
