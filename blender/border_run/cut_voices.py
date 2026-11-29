"""Cut the user's ElevenLabs recording (voices/recording_all.mp3: r1..r9, n1..n6, g1 in that order) into
voices/clips/<key>.wav.  The voices are left as recorded (only trimmed and loudness-matched, loudnorm I=-16);
only g1 — the order from the helicopter's loudspeaker — gets a loud-hailer colour (band-limited, a little drive,
a short slap-back from the ground), kept clear."""
import os, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "voices", "recording_all.mp3")
STARTS = {"r1": 0.0, "r2": 3.24, "r3": 6.12, "r4": 7.94, "r5": 10.16, "r6": 14.0, "r7": 16.92, "r8": 19.4,
          "r9": 22.2, "n1": 24.42, "n2": 29.1, "n3": 32.6, "n4": 33.94, "n5": 39.04, "n6": 42.82, "g1": 48.15}
NORM = "loudnorm=I=-16:TP=-1.5"
FX = {"g1": "highpass=f=300,lowpass=f=4800,acompressor=threshold=-22dB:ratio=4:makeup=3,"
             "aecho=0.9:0.6:110:0.2," + NORM}
SR = 48000


def snap(x, t, w=0.22):
    a, b = int(max(0, t - w) * SR), int(min(len(x) / SR, t + w) * SR)
    e = np.convolve(np.abs(x[a:b]), np.ones(960) / 960, "same")
    return (a + int(np.argmin(e))) / SR


if __name__ == "__main__":
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    keys = sorted(STARTS, key=STARTS.get)
    cuts = [snap(x, STARTS[k]) if STARTS[k] > 0 else 0.0 for k in keys] + [len(x) / SR]
    os.makedirs(os.path.join(HERE, "voices", "clips"), exist_ok=True)
    for i, k in enumerate(keys):
        a, b = cuts[i], cuts[i + 1]
        out = os.path.join(HERE, "voices", "clips", k + ".wav")
        flt = ("silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
               "silenceremove=start_periods=1:start_threshold=-50dB,areverse," + FX.get(k, NORM))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", SRC, "-af", flt,
                        "-ar", str(SR), "-ac", "1", out], check=True)
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                                 capture_output=True, text=True).stdout)
        print(f"{k:4s} {a:6.2f}-{b:6.2f} {d:5.2f}s")
