"""Mix of «هتل هزار اتاق»: the ElevenLabs voices, music cues and sound effects on the real timeline (timing.py).
    python3 sound.py  -> out/mix.wav (+ out/voices.wav, out/music.wav, out/sfx.wav as separate tracks)"""
import os, subprocess, json
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
from timing import W, LINES_REAL, BEATS_REAL as B, PARTS_REAL as P, END_REAL as END
A = os.path.join(HERE, "..", "..", "PERSIAN_VOICE_SYSTEM", "AUDIO_OUTPUT", "HOTEL_1000_ROOMS")
VS = os.path.join(HERE, "..", "..", "PERSIAN_VOICE_SYSTEM")
os.makedirs("out", exist_ok=True)
TOTAL = END + 4.0                       # + the question card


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
                  f"afade=t=in:d=0.03,afade=t=out:st={max(0, mx - 0.5)}:d=0.5,volume={vol:.3f},adelay={int(st * 1000)}:all=1[a{k}]")
    fc = ";".join(fl) + ";" + "".join(f"[a{k}]" for k in range(len(items))) + \
        f"amix=inputs={len(items)}:normalize=0,alimiter=limit=0.95,apad,atrim=duration={total}[o]"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex", fc, "-map", "[o]", out], check=True)


# ---- voices: every line peak-normalised (thoughts a little under the spoken lines)
voices = []
for a, b, who, text, f in LINES_REAL:
    p = os.path.join(VS, f.split("PERSIAN_VOICE_SYSTEM/")[-1]) if "PERSIAN_VOICE_SYSTEM" in f else os.path.join(VS, f)
    g = 10 ** ((-2.5 - maxdb(p)) / 20) * (0.85 if who == "me_t" else 1.0)
    voices.append((p, a, g, 0, b - a + 0.6, False))
mix(voices, "out/voices.wav")
M = lambda n: os.path.join(A, "MUSIC", n + ".mp3")       # noqa: E731
S = lambda n: os.path.join(A, "SFX", n + ".mp3")         # noqa: E731
a0, a1 = P["arrive"]
t0, t1 = P["trial"]
d0, d1 = P["dark"]
music = [(M("01_hook_murder_room199"), B["stab"] - 5.0, 0.9, 0, 10, False),          # its hit is 5.0 s in
         (M("02_lobby_suspense_bed"), a0 + 0.5, 0.33, 0, min(74, t0 - a0 + 1.5), False),
         (M("02_lobby_suspense_bed"), t0 - 1.0, 0.36, 20, min(54, d0 - t0 + 1.0), False),
         (M("03_dark_second_murder"), d0, 0.85, 0, 25, False),
         (M("04_ending_question"), END - 9.5, 0.9, 0, 14, False)]
mix(music, "out/music.wav")
fl2 = W(83.0)
sfx = [(S("corridor_tone"), 0.0, 0.45, 0, P["hook"][1], False),
       (S("door_knock"), B["knock"] - 0.2, 1.6, 1.1, 3.0, False),
       (S("door_creak_open"), B["open"] + 0.3, 0.8, 0, 3.2, False),
       (S("knife_stab"), B["stab"], 1.8, 0, 3, False), (S("victim_groan"), B["stab"] + 0.15, 1.3, 0, 4.0, False),
       (S("body_fall"), B["stab"] + 1.0 - 1.6, 2.5, 0, 3, False),
       (S("title_hit"), B["title"] - 0.3, 0.9, 0, 5, False), (S("door_close_creak"), B["title"] + 1.0, 0.7, 0, 5, False),
       (S("rain_storm"), a0, 0.3, 0, END - a0, True), (S("crowd_murmur"), a0, 0.22, 0, d0 - a0, True),
       (S("tv_on"), B["flood"] - 0.5, 0.6, 0, 4, False), (S("locked_door_rattle"), B["locked"] - 1.6, 0.9, 0, 3.0, False),
       (S("keys"), B["key_gone"] - 0.8, 0.8, 0, 3, False), (S("stairs_group"), B["door199"] - 0.8, 0.7, 0, 4.5, False),
       (S("corridor_tone"), B["door199"], 0.4, 0, P["room"][1] - B["door199"], False),
       (S("heartbeat"), W(66.2), 0.8, 0, W(78.4) - W(66.2), True),
       (S("thunder_crack"), B["thunder"], 1.3, 0, 8, False), (S("power_off"), B["thunder"] + 0.2, 0.9, 7.5, 4.5, False),
       (S("crowd_panic"), B["thunder"] + 1.0, 0.55, 0, 13, False),
       (S("kill_upstairs"), fl2 - 2.0, 0.9, 0, 9, False), (S("thunder_crack"), B["flash1"], 0.8, 0, 6, False),
       (S("thunder_crack"), fl2, 0.9, 0, 6, False), (S("thunder_crack"), B["flash3"], 0.7, 0, 6, False),
       (S("power_on"), B["power"] - 0.2, 0.8, 0, 6, False),
       (S("heartbeat"), W(96.6), 0.8, 0, B["black"] - W(96.6), True),
       (S("end_sting"), B["black"], 1.0, 0, 6, False)]
for tt in (10.5, 22.0, 50.4, 63.9):                         # far thunder with the lightning in the lobby
    sfx.append((S("thunder_crack"), W(tt), 0.3, 0, 6, False))
mix(sfx, "out/sfx.wav")
# ---- master: effects and music duck a little under the voices
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "out/voices.wav", "-i", "out/music.wav", "-i", "out/sfx.wav",
                "-filter_complex",
                "[0:a]asplit=3[v][k1][k2];[1:a][k1]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=500[m];"
                "[2:a][k2]sidechaincompress=threshold=0.04:ratio=3:attack=20:release=400[s];"
                "[v][m][s]amix=inputs=3:normalize=0,alimiter=limit=0.95[o]", "-map", "[o]", "out/mix.wav"], check=True)
json.dump(dict(total=TOTAL), open("out/sound.json", "w"))
print("mix ok", round(TOTAL, 2))
