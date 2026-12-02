"""Fit the user's narrator recording (voices/narrator_full.mp3, one take of the whole script) to the film:
split at the long pauses into the 8 lines + the card line, shorten long pauses inside a line, speed up a little
only where a line is longer than its shot, place each line in its shot -> out/fire_voice.wav and voices/timing.json
(post.py times the subtitles from timing.json)."""
import json, os, re, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
SRC = os.path.join(HERE, "voices", "narrator_full.mp3")
# windows the line may use: (earliest start, latest end) inside each shot, card at the end
WIN = [(0.5, 7.6), (8.4, 15.6), (16.3, 25.8), (26.4, 35.7), (36.4, 47.6), (48.3, 57.7), (58.4, 69.7), (70.4, 79.6),
       (80.4, 84.8)]
TOTAL = 85.0


def load():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def silences(x, thr_db=-38, min_len=0.25):
    win = int(0.02 * SR)
    e = np.sqrt(np.convolve(x * x, np.ones(win) / win, "same"))
    quiet = e < 10 ** (thr_db / 20)
    out, i, n = [], 0, len(x)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) / SR >= min_len:
                out.append((i, j))
            i = j
        else:
            i += 1
    return out


def tempo(x, f):
    if abs(f - 1) < 1e-3:
        return x
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", f"atempo={f:.4f}", "-f", "f64le", "-"], input=x.tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float64)


def main():
    x = load()
    sil = silences(x)
    # the 8 longest pauses split the take into 9 lines
    big = sorted(sorted(sil, key=lambda s: s[1] - s[0])[-8:])
    cuts = [0] + [(a + b) // 2 for a, b in big] + [len(x)]
    out = np.zeros(int(TOTAL * SR))
    timing = []
    for k in range(9):
        seg = x[cuts[k]:cuts[k + 1]]
        # trim edges
        nz = np.where(np.abs(seg) > 10 ** (-40 / 20))[0]
        seg = seg[max(0, nz[0] - int(0.05 * SR)): nz[-1] + int(0.12 * SR)]
        # shorten long pauses inside the line to 0.55 s
        parts, last = [], 0
        for a, b in silences(seg, min_len=0.6):
            parts.append(seg[last:a + int(0.27 * SR)])
            last = b - int(0.28 * SR)
        parts.append(seg[last:])
        seg = np.concatenate(parts)
        a, b = WIN[k]
        room = b - a
        f = max(1.0, len(seg) / SR / room)
        if f > 1.0:
            seg = tempo(seg, min(f, 1.18))
        dur = len(seg) / SR
        t0 = a + max(0.0, (room - dur) * 0.15)
        i = int(t0 * SR)
        seg = seg[: len(out) - i]
        out[i:i + len(seg)] += seg
        timing.append([round(t0, 2), round(t0 + dur, 2), round(f, 3)])
        print(f"line {k + 1}: {t0:5.2f}-{t0 + dur:5.2f}  ({dur:4.1f}s in {room:4.1f}s, tempo {f:.2f})")
    out /= max(1e-9, np.abs(out).max()) / 0.9
    pcm = (np.clip(np.stack([out, out], 1), -1, 1) * 32767).astype(np.int16)
    import wave
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    with wave.open(os.path.join(HERE, "out", "fire_voice.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    json.dump(timing, open(os.path.join(HERE, "voices", "timing.json"), "w"))


if __name__ == "__main__":
    main()
