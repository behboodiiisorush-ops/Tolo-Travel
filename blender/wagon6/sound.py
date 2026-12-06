"""Mix of «واگن آخر ۶»: the ElevenLabs voices, the music cue and the sound effects on the film's timeline.
    python3 sound.py  -> out/mix.wav (+ out/voices.wav, out/music.wav, out/sfx.wav as separate tracks)"""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
from captions import LINES, TIMES, FILE, END, tk, te  # noqa: E402
A = os.path.join(HERE, "..", "..", "PERSIAN_VOICE_SYSTEM", "AUDIO_OUTPUT", "LAST_WAGON", "S01_E06")
CARD = 4.0
TOTAL = END + CARD
os.makedirs("out", exist_ok=True)
B = dict(stand_down=te("rahim2") - 0.6, beam_stop=tk("n3") + 0.3, beam_go=te("n3") + 0.9, brake_a=te("n3") - 2.0,
         stop=tk("rahim3") + 0.4, land=tk("mom1") - 0.3)


def maxdb(f):
    e = subprocess.run(["ffmpeg", "-i", f, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(e.split("max_volume: ")[1].split(" ")[0])


def mix(items, out, total=TOTAL):
    """items: (file, start, volume, trim_start, max_dur, loop)"""
    ins, fl = [], []
    for k, (f, st, vol, tr, mx, loop) in enumerate(items):
        ins += (["-stream_loop", "-1"] if loop else []) + ["-i", f]
        st = max(0.0, st)
        fl.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=start={tr}:duration={mx},asetpts=PTS-STARTPTS,"
                  f"afade=t=in:d=0.3,afade=t=out:st={max(0, mx - 0.8)}:d=0.8,volume={vol:.3f},adelay={int(st * 1000)}:all=1[a{k}]")
    fc = ";".join(fl) + ";" + "".join(f"[a{k}]" for k in range(len(items))) + \
        f"amix=inputs={len(items)}:normalize=0,alimiter=limit=0.95,apad,atrim=duration={total}[o]"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex", fc, "-map", "[o]", out], check=True)


if __name__ == "__main__":
    voices = []
    for key, who, text, tag in LINES:
        p = os.path.join(A, FILE[key])
        g = 10 ** ((-2.5 - maxdb(p)) / 20) * (0.85 if who == "me_t" else 1.0)
        a, b = TIMES[key]
        voices.append((p, a, g, 0, b - a + 0.6, False))
    mix(voices, "out/voices.wav")
    mix([(os.path.join(A, "MUSIC", "01_signal_suspense.mp3"), 0.0, 0.55, 0, END + 1.0, False)], "out/music.wav")
    S = lambda n: os.path.join(A, "SFX", n + ".mp3")       # noqa: E731
    sfx = [(S("train_clatter"), 0.0, 0.55, 0, B["stop"] - 0.2, True),
           (S("heli_alongside"), 0.0, 0.75, 0, B["beam_go"] + 2.5, True),
           (S("train_brake"), B["stop"] - 5.4, 0.9, 0, 6.0, False),
           (S("heli_landing"), B["land"] - 2.5, 0.65, 0, END - B["land"] + 2.5 + 1.0, True)]
    mix(sfx, "out/sfx.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "out/voices.wav", "-i", "out/music.wav", "-i", "out/sfx.wav",
                    "-filter_complex",
                    "[0:a]asplit=3[v][k1][k2];[1:a][k1]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=500[m];"
                    "[2:a][k2]sidechaincompress=threshold=0.04:ratio=4:attack=20:release=400[s];"
                    "[v][m][s]amix=inputs=3:normalize=0,alimiter=limit=0.95[o]", "-map", "[o]", "out/mix.wav"], check=True)
    print("mix ok", round(TOTAL, 2))
