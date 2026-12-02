"""«باران» voices: the user's own ElevenLabs take (voice/lena_take1.mp3, voice «Sara», all 16 lines in one file).
Used exactly as sent — only cut into lines (10 ms fades against clicks), no pitch/EQ/level change.
Each line is placed at the start of its caption window; if it runs into the next line, the next one moves later.
    voice/lines/lNN.wav     the cut lines (NN = index in captions.LINES, 1-based)
    voice/placed.json       {NN: [start, end]} in story seconds (captions.py reads it)
"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
VD = os.path.join(HERE, "voice")
SR = 48000
# (line number in captions.LINES, cut from, cut to) in the take, by listening + energy minima
CUTS = [(1, 0.00, 3.22), (5, 3.22, 4.10), (7, 4.10, 5.25), (10, 5.80, 9.80), (11, 9.80, 12.27),
        (15, 12.92, 16.76), (16, 17.04, 18.59), (2, 18.76, 20.75), (4, 20.75, 22.45), (6, 22.55, 23.85),
        (8, 23.90, 26.05), (9, 26.05, 28.30), (13, 28.30, 30.58), (14, 30.58, 31.15), (12, 31.15, 34.10),
        (3, 34.10, 35.25)]
EARLY = {8: 26.35}       # «نه! خواهرم بیرونه!» starts as the shutter starts, so the keeper's line stays on the shove


def take():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(VD, "lena_take1.mp3"), "-ac", "1", "-ar",
                          str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def speech_span(x, thr_db=-40):
    h = int(0.01 * SR)
    e = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x) - h, h)])
    on = np.where(20 * np.log10(e + 1e-9) > thr_db)[0]
    return (on[0] * h, (on[-1] + 1) * h) if len(on) else (0, len(x))


def main():
    from captions import LINES_RAW as LINES
    a = take()
    os.makedirs(os.path.join(VD, "lines"), exist_ok=True)
    clips = {}
    for n, t0, t1 in CUTS:
        x = a[int(t0 * SR):int(t1 * SR)].copy()
        s, e = speech_span(x)
        x = x[max(0, s - int(0.03 * SR)):min(len(x), e + int(0.08 * SR))]
        f = int(0.01 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        clips[n] = x
        with open(os.path.join(VD, "lines", f"l{n:02d}.f32"), "wb") as fh:
            fh.write(x.tobytes())
    placed, prev_end = {}, -1.0
    for n in range(1, len(LINES) + 1):
        st = max(EARLY.get(n, LINES[n - 1][0]), prev_end + 0.1)
        en = st + len(clips[n]) / SR
        placed[n] = [round(st, 3), round(en, 3)]
        prev_end = en
        print(f"{n:2d} {LINES[n-1][2]:7s} window {LINES[n-1][0]:5.1f}-{LINES[n-1][1]:5.1f}  placed {st:6.2f}-{en:6.2f}")
    json.dump(placed, open(os.path.join(VD, "placed.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
