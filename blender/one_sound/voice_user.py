"""The user's own take (voice/user/all_mard_take.mp3, one ElevenLabs v3 dialogue file, 8 Dec), cut into the 25
story lines (voice/user/lNN.f32, 48 kHz mono).  Only the audio is replaced (the user's rule): each line is trimmed,
pauses compacted, loudnorm I=-16, and fitted into the old line's slot from voice/placed.json (sped up with atempo
only when longer, never pitched).  -> voice/lines/lNN.f32, voice/lNN.wav; placed.json and the picture stay."""
import json, os, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
V = os.path.join(HERE, "voice")
SR = 48000


def compact(x, max_gap=0.25, thr_db=-34):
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
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", af,
                        "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], input=x.tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


placed = json.load(open(os.path.join(V, "placed.json")))
order = sorted(placed.items(), key=lambda kv: kv[1][0])
audio, prev_end = {}, 0.0
for j, (n, (st, en)) in enumerate(order):
    i = int(n)
    nxt = order[j + 1][1][0] if j + 1 < len(order) else st + 99
    x = compact(np.fromfile(os.path.join(V, "user", f"l{i:02d}.f32"), np.float32))
    room = min(nxt - 0.1, en + 0.3) - st
    take = len(x) / SR
    tempo = min(max(1.0, take / room), 1.3)            # at most 30 % faster, never pitched
    if tempo > 1.0:
        x = ff(x, f"atempo={tempo:.3f}")
    x = ff(x, "loudnorm=I=-16:TP=-1.5:LRA=7")
    d = len(x) / SR
    start = max(st, prev_end + 0.1)
    if start + d > nxt - 0.08:                         # still long: start up to 0.5 s earlier, into the pause before
        start = max(start - (start + d - (nxt - 0.08)), st - 0.5, prev_end + 0.12)
    audio[n] = [round(start, 3), round(start + d, 3)]
    prev_end = start + d
    x.tofile(os.path.join(V, "lines", f"l{i:02d}.f32"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                    "-i", os.path.join(V, "lines", f"l{i:02d}.f32"), os.path.join(V, f"l{i:02d}.wav")], check=True)
    print(f"{i:2d} slot {st:6.2f}-{en:6.2f}  audio {start:6.2f}-{start + d:6.2f}  x{tempo:.2f}"
          + (f"  late {start - st:+.2f}" if abs(start - st) > 0.05 else ""))
json.dump(audio, open(os.path.join(V, "placed_audio.json"), "w"), indent=1)
