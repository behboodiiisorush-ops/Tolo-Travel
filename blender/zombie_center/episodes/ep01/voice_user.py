"""Lay the user's own ElevenLabs recording (one file, all lines) onto EP01 — voice UNCHANGED (the user: no change at all):
no filter, no pitch, no gain; only cut at the silences between lines and placed at each line's time."""
import os, sys, subprocess, numpy as np
import post
SR = 48000
SRC = sys.argv[1]
# cut points (s in the source) found at the silences between lines (silencedetect + word timestamps)
CUTS = {"sc001_arin_01": (0.21, 1.14), "sc002_arin_02": (1.58, 4.50), "sc003_arin_03": (4.93, 6.31),
        "sc004_arin_04": (6.64, 8.78), "sc004_arin_05": (8.78, 9.52), "sc005_arin_06": (9.88, 12.33),
        "sc005_arin_07": (12.55, 14.83), "sc002_nika_01": (15.24, 23.65), "sc002_nika_02": (24.32, 27.07),
        "sc002_nika_03": (27.69, 32.79), "sc002_nika_04": (33.21, 35.59), "sc005_mark_01": (35.94, 37.93),
        "sc005_mark_02": (38.56, 46.11), "sc005_mark_03": (46.66, 47.93), "sc005_operator": (48.26, 51.56)}
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
v = np.frombuffer(raw, np.float32)
OUT = post.OUT
for name in ("EP01_final.mp4", "EP01_nocaptions.mp4"):
    mp4 = os.path.join(OUT, name)
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32).copy()
    vo = np.zeros_like(a)
    for nm, who, t0, _ in post.LINES:
        s, e = CUTS[nm]
        seg = v[int(s * SR):int(e * SR)]
        i = int((t0 + post.COVER_S) * SR)
        j = min(len(a), i + len(seg)); vo[i:j] += seg[:j - i]
    print(name, "voice peak", round(float(np.abs(vo).max()), 3))
    # keep the voice untouched: where voice + background would clip, only the BACKGROUND goes down (smoothly)
    over = np.abs(a + vo)
    g = np.ones_like(a)
    m = over > 0.97
    g[m] = np.clip((0.97 - np.abs(vo[m])) / np.maximum(np.abs(a[m]), 1e-6), 0, 1)
    k = SR // 20
    g = -np.convolve(-g, np.ones(1), mode="same")
    from numpy.lib.stride_tricks import sliding_window_view
    gp = np.pad(g, (k, k), constant_values=1.0)
    g = sliding_window_view(gp, 2 * k + 1).min(axis=1)                         # hold the dip a little around each peak
    g = np.convolve(g, np.ones(k) / k, mode="same")
    a = a * g + vo
    print(name, "peak", round(float(np.abs(a).max()), 3))
    wav = os.path.join(OUT, "EP01_voiced_mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", wav],
                   input=a.astype(np.float32).tobytes(), check=True)
    dst = os.path.join(OUT, name.replace("EP01_", "EP01_voiced_"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "256k", "-shortest", dst], check=True)
    print("->", dst)
