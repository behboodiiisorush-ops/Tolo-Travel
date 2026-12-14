"""Generated voices for «شبی که صبح نشد» (ElevenLabs eleven_v3, language fa; the user asked Claude to make them).
voices/raw/Lnn.mp3 -> voices/Lnn.wav: tags/silence trimmed, loudness matched, door/phone colour, tempo where needed.
Voices: من Arash · مهسا Sara · کیان Danesh · آرین amir · مامان Hengameh · آقای کاظمی Javid.
    python3 voice.py   (then sound.py mixes them; captions.py LINES carry the same times)"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import captions as C  # noqa: E402
RAW, OUT = os.path.join(HERE, "voices", "raw"), os.path.join(HERE, "voices")
DOOR = "lowpass=f=1500,aecho=0.6:0.5:35:0.25,volume=-3dB"          # muffled, behind the front door
PHONE = "highpass=f=320,lowpass=f=3400,acompressor=threshold=-20dB:ratio=3"   # light phone colour
EXTRA = {7: DOOR, 9: DOOR, 8: PHONE, 11: "atempo=1.15"}


def main():
    import numpy as np
    for k in range(1, 15):
        src = os.path.join(RAW, f"L{k:02d}.mp3")
        x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-f", "f32le", "-ac", "2",
                                          "-ar", "48000", "-"], capture_output=True, check=True).stdout, np.float32)
        x = x.reshape(-1, 2)
        env = np.abs(x).max(1)
        on = np.where(env > 10 ** (-45 / 20))[0]                     # trim silence at both ends
        x = x[max(0, on[0] - 480):min(len(x), on[-1] + 2400)]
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
