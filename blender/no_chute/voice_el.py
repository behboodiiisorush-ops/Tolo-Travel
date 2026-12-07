"""Place the Persian-locked ElevenLabs lines of «بدون چتر» (voice/fa/lNN.mp3: eleven_v3, language_code "fa";
voices picked by the user: Arin = Arash, Kian = Amin.GS, bodyguard = Amir Kiani, pilot = Aidin Podcast).
Each line: inner pauses shortened to <= 0.18 s, loudnorm I=-16; if it does not fit before the next line it starts a
little earlier and/or is sped up gently (<= 1.25x). The pilot gets a light cabin-speaker colour.
-> voice/lines/lNN.f32 (48 kHz mono), voice/lNN.wav, voice/placed.json"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES_RAW  # noqa: E402
SR = 48000
V = os.path.join(HERE, "voice")
PUSH = 30.7
os.makedirs(os.path.join(V, "lines"), exist_ok=True)


def decode(path, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path] + (["-af", af] if af else []) + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()


def compact(x, max_gap=0.12, thr_db=-30):
    hop = int(0.01 * SR)
    env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x), hop)])
    on = 20 * np.log10(env + 1e-9) > thr_db + 20 * np.log10(env.max() + 1e-9)
    idx = np.where(on)[0]
    if not len(idx):
        return x
    keep, gap = [], 0
    for k in range(idx[0], idx[-1] + 1):
        gap = 0 if on[k] else gap + 1
        if gap * 0.01 <= max_gap:
            keep.append(x[k * hop:(k + 1) * hop])
    pad = np.zeros(int(0.03 * SR), np.float32)
    return np.concatenate([pad, *keep, pad])


def run(x, af):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", af,
                        "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], input=x.tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


placed, prev_end = {}, 0.0
n = len(LINES_RAW)
raw = {i: compact(decode(os.path.join(V, "fa", f"l{i:02d}.mp3"))) for i in range(1, n + 1)}
plan = {}                                     # i -> (start, tempo)
# lines 7-9 (at the door, up to the push) are fitted backwards from the push
BLOCK, EARLIEST = (7, 8, 9), 23.3
tot = sum(len(raw[i]) / SR for i in BLOCK) + 0.12 * (len(BLOCK) - 1)
tempo_b = min(1.25, max(1.0, tot / (PUSH - 0.08 - EARLIEST)))
t = PUSH - 0.08
for i in reversed(BLOCK):
    L = len(raw[i]) / SR / tempo_b
    plan[i] = (max(EARLIEST, t - L), tempo_b)
    t = plan[i][0] - 0.12
for i, (a, b, who, text, _) in enumerate(LINES_RAW, 1):
    x = raw[i]
    L = len(x) / SR
    if i in plan:
        start, tempo = plan[i]
    else:
        nxt = plan.get(i + 1, (LINES_RAW[i][0] if i < n else 1e9,))[0] if i < n else 1e9
        start = max(a, prev_end + 0.06)
        deadline = nxt - 0.08 if i < n else 1e9
        tempo = min(1.2, max(1.0, L / max(0.3, deadline - start)))
    af = (f"atempo={tempo:.3f}," if tempo > 1.001 else "") + ("highpass=f=220,lowpass=f=5500," if who == "Pilot" else "")
    x = run(x, af + "loudnorm=I=-16:TP=-1.5:LRA=7")
    x.tofile(os.path.join(V, "lines", f"l{i:02d}.f32"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                    "-i", os.path.join(V, "lines", f"l{i:02d}.f32"), os.path.join(V, f"l{i:02d}.wav")], check=True)
    end = start + len(x) / SR
    placed[str(i)] = [round(start, 3), round(end, 3)]
    prev_end = end
    print(i, who, f"{L:.2f}s x{tempo:.2f} -> {start:.2f}-{end:.2f} (window {a}-{b})")
json.dump(placed, open(os.path.join(V, "placed.json"), "w"), indent=1)
