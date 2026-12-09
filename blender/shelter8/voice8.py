"""Voices of «پناهگاه ۸» (the user, 9 Dec: «صداها رو هم درست کن»): ElevenLabs eleven_v3 + language fa
(voice/el/<key>.mp3; Me = Arash, Lena = Sara, Rescuer = Amir Kiani).  The picture is already rendered on the
line times of times.py, so each line is trimmed, pauses compacted, loudnorm I=-16 and fitted into its slot
(sped up at most 30 %, never pitched; started up to 0.5 s early when still long).
-> voice/lines/<key>.f32 (48 kHz mono), voice/placed.json (real audio times)"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, KEY_OF  # noqa: E402
V = os.path.join(HERE, "voice")
SR = 48000
os.makedirs(os.path.join(V, "lines"), exist_ok=True)


def decode(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                        capture_output=True, check=True).stdout, np.float32).copy()


def compact(x, max_gap=0.3, thr_db=-34):
    hop = int(0.01 * SR)
    env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x), hop)])
    on = 20 * np.log10(env + 1e-9) > thr_db + 20 * np.log10(env.max() + 1e-9)
    idx = np.where(on)[0]
    keep, gap = [], 0
    for k in range(idx[0], idx[-1] + 1):
        gap = 0 if on[k] else gap + 1
        if gap * 0.01 <= max_gap:
            keep.append(x[k * hop:(k + 1) * hop])
    y = np.concatenate([np.zeros(int(0.03 * SR), np.float32), *keep, np.zeros(int(0.03 * SR), np.float32)])
    n = int(0.01 * SR)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return y


def ff(x, af):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", af, "-ac", "1",
                        "-ar", str(SR), "-f", "f32le", "-"], input=x.tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


keys = [k for k, _, _ in LINES]
placed, prev_end = {}, 0.0
for j, k in enumerate(keys):
    st, en = KEY_OF[k]
    nxt = KEY_OF[keys[j + 1]][0] if j + 1 < len(keys) else st + 99
    x = compact(decode(os.path.join(V, "el", f"{k}.mp3")))
    room = min(nxt - 0.15, en + 0.6) - st
    tempo = min(max(1.0, len(x) / SR / room), 1.3)
    if tempo > 1.0:
        x = ff(x, f"atempo={tempo:.3f}")
    x = ff(x, "loudnorm=I=-16:TP=-1.5:LRA=7")
    d = len(x) / SR
    start = max(st, prev_end + 0.12)
    if start + d > nxt - 0.1:
        start = max(start - (start + d - (nxt - 0.1)), st - 0.5, prev_end + 0.12)
    placed[k] = [round(start, 3), round(start + d, 3)]
    prev_end = start + d
    x.tofile(os.path.join(V, "lines", f"{k}.f32"))
    print(f"{k:6s} slot {st:6.2f}-{en:6.2f}  audio {start:6.2f}-{start + d:6.2f}  x{tempo:.2f}"
          + (f"  OVER {start + d - nxt:+.2f}" if start + d > nxt else ""))
json.dump(placed, open(os.path.join(V, "placed.json"), "w"), indent=1)
