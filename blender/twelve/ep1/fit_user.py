"""«۱۲ دقیقه» ep1 with the user's own ElevenLabs take (2026-12-08, voice Mard, all 16 lines in one file
voices_user/all2.mp3, grouped by speaker). Cuts each line at the middle of the pauses (Whisper segment times),
trims silence, starts a line that opens with a breath/gasp that much before its slot, speeds up gently
(atempo <= 1.25) a line that would run into the next one, writes voices/<file>.mp3 + voice_offsets.json."""
import json, os, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "voices_user", "all2.mp3")
T = json.load(open(os.path.join(HERE, "timing.json")))
keys = list(T)
SR = 44100
# speech start / end of each line in the user's file (s), from the Whisper pass
SEG = {"01": (0.00, 5.52), "06": (5.92, 8.82), "08": (9.24, 10.84), "12": (11.54, 14.90), "16": (15.42, 17.80),
       "03": (18.16, 21.84), "05": (22.14, 25.44), "07": (26.42, 29.22), "10": (29.56, 33.38),
       "15": (33.66, 36.68), "04": (37.14, 40.32), "11": (40.78, 44.24), "09": (45.32, 46.70),
       "14": (47.16, 49.78), "13": (50.18, 54.70), "02": (56.90, 63.10)}
raw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"],
                                   capture_output=True).stdout, np.float32)
order = sorted(SEG, key=lambda k: SEG[k][0])
cut = {}
for i, k in enumerate(order):
    s, e = SEG[k]
    a = (SEG[order[i - 1]][1] + s) / 2 if i else 0.0
    if k == "02":
        a = 56.75            # «صفر دو» (the number read aloud) comes before the alert: cut it off
    b = (e + SEG[order[i + 1]][0]) / 2 if i + 1 < len(order) else len(raw) / SR
    cut[k] = (a, b, s)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


offs, prev_end, push = {}, 0.0, 0.0
tmpd = os.path.join(HERE, "voices_user", "cut")
os.makedirs(tmpd, exist_ok=True)
for i, k in enumerate(keys):
    a, b, s = cut[k[:2]]
    x = raw[int(a * SR):int(b * SR)].copy()
    env = np.convolve(np.abs(x), np.ones(441) / 441, "same")
    on = np.argmax(env > 0.006)
    off = len(x) - np.argmax(env[::-1] > 0.006)
    x = x[max(0, on - 441):min(len(x), off + 2205)]
    x[:441] *= np.linspace(0, 1, 441)
    x[-2205:] *= np.linspace(1, 0, 2205)
    lead_raw = max(0.0, s - (a + max(0, on - 441) / SR))
    t = os.path.join(tmpd, k + ".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", t],
                   input=x.tobytes(), check=True)
    d = len(x) / SR
    slot = T[k][0]
    nxt = T[keys[i + 1]][0] - 0.12 if i + 1 < len(keys) else slot + 99
    need = min(1.0, max(0.0, d - (nxt - slot)))   # a long line may start up to 1 s early, into free time
    lead = min(max(lead_raw, need), max(0.0, slot - prev_end - 0.1)) if push <= 0 else -push
    start = slot - lead
    tempo = min(1.25, max(1.0, d / max(0.5, nxt - start)))
    af = f"atempo={tempo:.3f}" if tempo > 1.001 else "anull"
    out = os.path.join(HERE, "voices", k + ".mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", t, "-af", af, "-c:a", "libmp3lame", "-q:a", "2", out], check=True)
    d2 = dur(out)
    offs[k] = round(lead, 3)
    prev_end = start + d2
    push = min(0.5, prev_end - nxt + 0.08) if prev_end > nxt + 0.15 else 0.0
    print(f"{k:18s} cut {a:6.2f}-{b:6.2f} start {start:6.2f} (slot {slot:6.2f}) dur {d:.2f}->{d2:.2f} "
          f"tempo {tempo:.2f} over {max(0, prev_end - nxt):.2f}")
json.dump(offs, open(os.path.join(HERE, "voice_offsets.json"), "w"), indent=1)
