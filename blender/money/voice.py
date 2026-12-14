"""Generated voices for «کی پول رو برداشت؟» (ElevenLabs eleven_v3, language fa; the user asked Claude to make them).
voices/raw/Lnn.mp3 -> voices/Lnn.wav: tags/silence trimmed, loudness matched, door/phone colour, tempo where needed.
Voices: من Arash · مهسا Sara · کیان Danesh · آرین amir · مامان Hengameh · آقای کاظمی Javid.
    python3 voice.py   (then sound.py mixes them; captions.py LINES carry the same times)"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import captions as C  # noqa: E402
RAW, OUT = os.path.join(HERE, "voices", "raw"), os.path.join(HERE, "voices")
EXTRA = {}
PAUSE = {11: 12}   # L11: keep its '...' pauses to 0.12 s (frames of 10 ms) so it ends before Kazemi's last line
HEAD = {12: 0.85}   # L12 kazemi: skip the long sob before the words


def main():
    import numpy as np
    for k in range(0, len(C.LINES) + 1):
        src = os.path.join(RAW, f"L{k:02d}.mp3")
        x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-f", "f32le", "-ac", "2",
                                          "-ar", "48000", "-"], capture_output=True, check=True).stdout, np.float32)
        x = x.reshape(-1, 2)
        env = np.abs(x).max(1)
        on = np.where(env > 10 ** (-45 / 20))[0]                     # trim silence at both ends
        x = x[max(0, on[0] - 480):min(len(x), on[-1] + 2400)]
        if k in HEAD:                                                # skip a long breathy lead-in
            x = x[int(HEAD[k] * 48000):]
        # shorten pauses longer than 0.35 s (the "..." gaps) to 0.35 s
        fr = 480
        rms = np.sqrt(np.mean(x[:len(x) // fr * fr].reshape(-1, fr, 2) ** 2, axis=(1, 2)))
        quiet = rms < 10 ** (-42 / 20)
        keep = np.ones(len(rms), bool); run = 0
        for i, q in enumerate(quiet):
            run = run + 1 if q else 0
            if run > PAUSE.get(k, 35):
                keep[i] = False
        x = x[:len(rms) * fr].reshape(-1, fr, 2)[keep].reshape(-1, 2)
        # fit the slot: until the next line starts (or the caption end + 0.3 s)
        if k == 0:                                               # intro line: fits the intro card
            slot = C.INTRO - 0.4
        else:
            a, b = C.LINES[k - 1][0], C.LINES[k - 1][1]
            nxt = C.LINES[k][0] if k < len(C.LINES) else b + 0.3
            slot = min(nxt - 0.1, b + 0.4) - a
        tempo = min(1.35 if k == 11 else 1.25, max(1.0, len(x) / 48000 / slot))
        if tempo > 1.01:
            EXTRA[k] = f"atempo={tempo:.3f}"
        af = ([EXTRA[k]] if k in EXTRA else []) + ["loudnorm=I=-16:TP=-1.5", "afade=t=in:d=0.02"]
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", "48000", "-i", "pipe:0",
                        "-af", ",".join(af), "-ar", "48000", "-ac", "2", os.path.join(OUT, f"L{k:02d}.wav")],
                       input=x.astype(np.float32).tobytes(), check=True)
    for k, (a, b, who, text) in enumerate(C.LINES, 1):
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                  os.path.join(OUT, f"L{k:02d}.wav")], capture_output=True, text=True).stdout)
        print(f"L{k:02d} {who:13s} {a:6.2f}-{a + d:6.2f}  caption ends {b:6.2f}")


if __name__ == "__main__":
    main()
