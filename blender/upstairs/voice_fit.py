"""Voices of «صدای طبقه‌ی بالا»: the user's own recordings, cut into one file per line (voice/user/<key>.wav).
The picture is already rendered on the planned slots (captions.PLAN), so each line is trimmed, pauses compacted,
loudnorm I=-16 and fitted into its slot (sped up at most 30 %, never pitched; started up to 0.5 s early when still
long).  Lines heard through the ceiling (night 1, night 3, the next night) get a muffled, boomy colour.
-> voice/lines/<key>.f32 (48 kHz mono), voice/placed.json (real audio times)"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, KEY_OF  # noqa: E402
V = os.path.join(HERE, "voice")
SR = 48000
os.makedirs(os.path.join(V, "lines"), exist_ok=True)
CEILING = {"m1", "n1", "m2", "n2", "m3", "m9"}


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
    src = os.path.join(V, "user", f"{k}.wav")
    if not os.path.exists(src):
        src = os.path.join(V, "el", f"{k}.mp3")      # the user, 19 Dec: «خودت بگیر» -> ElevenLabs v3 + fa
    if not os.path.exists(src):
        print(f"{k:6s} MISSING")
        continue
    x = compact(decode(src))
    room = min(nxt - 0.15, en + 0.6) - st
    tempo = min(max(1.0, len(x) / SR / room), 1.3)
    if tempo > 1.0:
        x = ff(x, f"atempo={tempo:.3f}")
    x = ff(x, "loudnorm=I=-16:TP=-1.5:LRA=7")
    if k in CEILING:                                  # through the concrete ceiling: muffled, a little boomy
        x = ff(x, "lowpass=f=900,lowpass=f=1400,equalizer=f=160:t=q:w=1:g=4,aecho=0.8:0.5:35:0.25,volume=0.8")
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
