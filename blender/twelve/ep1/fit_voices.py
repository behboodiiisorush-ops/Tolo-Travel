"""Put the chosen emotional v3 takes (voices_new/NNx.mp3) in voices/ for «۱۲ دقیقه» ep1 (the user, 8 Dec 2026:
the voices must be full of excitement, fear and emotion). Each take is trimmed; a take that opens with a gasp or a
sob starts that much before its slot (so the words land on the caption), never over the line before it; a take that
would run into the next line is sped up gently (atempo <= 1.25). Writes voices/<file>.mp3 and voice_offsets.json
(seconds each line starts before its timing.json slot), which audio_t1.py reads. The old takes stay in voices_v1/."""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, "timing.json")))
keys = list(T)
PICK = "01b 02b 03b 04b 05b 06a 07b 08a 09a 10a 11a 12b 13b 14b 15a 16b".split()
LEAD = {"01b": 0.61, "02b": 0.23, "03b": 0.21, "04b": 0.37, "05b": 0.40, "06a": 0.15, "07b": 1.01, "08a": 0.22,
        "09a": 1.45, "10a": 0.38, "11a": 0.15, "12b": 0.30, "13b": 1.59, "14b": 0.15, "15a": 0.23, "16b": 0.28}
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.12,areverse")


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


tmp = os.path.join(HERE, "voices_new", "trim")
offs, prev_end, push = {}, 0.0, 0.0
for i, (k, p) in enumerate(zip(keys, PICK)):
    src = os.path.join(HERE, "voices_new", p + ".mp3")
    t = os.path.join(tmp, p + "_fit.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", TRIM, t], check=True)
    d = dur(t)
    a = T[k][0]
    lead = min(LEAD[p] * 0.9, max(0.0, a - prev_end - 0.1)) if push <= 0 else -push
    start = a - lead
    nxt = T[keys[i + 1]][0] - 0.12 if i + 1 < len(keys) else start + 99
    tempo = min(1.25, max(1.0, d / max(0.5, nxt - start)))
    af = f"atempo={tempo:.3f}" if tempo > 1.001 else "anull"
    out = os.path.join(HERE, "voices", k + ".mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", t, "-af", af, "-c:a", "libmp3lame", "-q:a", "2", out], check=True)
    d2 = dur(out)
    offs[k] = round(lead, 3)
    prev_end = start + d2
    push = min(0.5, prev_end - nxt + 0.08) if prev_end > nxt + 0.15 else 0.0
    print(f"{k:18s} {p} start {start:6.2f} (slot {a:6.2f})  dur {d:.2f} -> {d2:.2f}  tempo {tempo:.2f}  "
          f"next {nxt:6.2f}  over {max(0, prev_end - nxt):.2f}")
json.dump(offs, open(os.path.join(HERE, "voice_offsets.json"), "w"), indent=1)
