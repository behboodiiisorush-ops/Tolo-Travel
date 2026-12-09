"""Mixes the narration (ElevenLabs, Aidin Podcast) and the ElevenLabs sound effects onto the picture.
    python3 sound.py   (after build.py)  -> out/ep01.mp4 (voice + effects), out/ep01_nosound.mp4,
                                            out/ep01_novoice.mp4 (effects only)"""
import os, json, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, SFX, VOICE = (os.path.join(HERE, d) for d in ("out", "sfx", "voice"))
SR = 44100

# ambience bed under each line (name, gain dB)
BED = {1: [("wind", -14)], 2: [("wind", -15)], 3: [("wind", -18)],
       4: [("city", -18)], 5: [("room", -20)], 6: [("room", -20)], 7: [("traffic", -17)],
       8: [("kitchen", -20)], 9: [("kitchen", -21)], 10: [("city", -19)],
       11: [("room", -20)], 12: [("room", -20)], 13: [("room", -21)], 14: [("room", -22)], 15: [("city", -22)],
       16: [("cafe", -20)], 17: [("parking", -18)], 18: [("parking", -18)], 19: [("city", -22)],
       20: [("kitchen", -22)], 21: [("kitchen", -23)], 22: [("dawn", -20)],
       23: [("kitchen", -21)], 24: [("kitchen", -22)], 25: [("room", -22)],
       26: [("dawn", -19)], 27: [("dawn", -19)], 28: [("bus", -17)], 29: [("village", -18)],
       30: [("barn", -19)], 31: [("barn", -19)],
       32: [("wind", -17), ("snowsteps", -16)], 33: [("wind", -18), ("snowsteps", -17)],
       34: [("wind", -18), ("snowsteps", -17)], 35: [("wind", -20), ("tension", -15)],
       36: [("wind", -21), ("tension", -14)], 37: [("wind", -17), ("tension", -19)],
       38: [("morning", -16)], 39: [("morning", -18)], 40: [("morning", -18)], 41: [("wind", -28)]}
# one-shots: (line, seconds after the line starts, name, gain dB)
HITS = [(22, -0.2, "cardrive", -12), (27, 1.0, "water", -10), (37, 0.0, "run", -11), (39, "رسیدم", "msg", -14)]


def load(p, ch=2):
    a = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "f32le", "-ac", str(ch),
                                 "-ar", str(SR), "-"])
    return np.frombuffer(a, np.float32).reshape(-1, ch).copy()


REF, LIFT = -20.0, 8.0     # effects normalised to REF LUFS, then BED/HITS gains (+LIFT)


def lufs(p):
    o = subprocess.run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(o.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0])


def db(g):
    return 10 ** (g / 20)


def main():
    T = json.load(open(os.path.join(OUT, "timeline.json")))
    total, shots = T["total"], T["shots"]
    N = int(total * SR) + SR
    voice = np.zeros((N, 2), np.float32)
    amb = np.zeros((N, 2), np.float32)
    cache = {}

    def s(name):
        if name not in cache:
            p = os.path.join(SFX, name + ".mp3")
            cache[name] = load(p) * db(REF - lufs(p) + LIFT)   # every effect brought to the same loudness first
        return cache[name]

    for i, sh in enumerate(shots):
        a = 0.0 if i == 0 else sh["start"] - 0.35
        b = shots[i + 1]["start"] - 0.35 if i + 1 < len(shots) else total
        i0, i1 = int(a * SR), int(b * SR)
        fade = int(1.2 * SR)
        for name, g in BED[sh["n"]]:
            src = s(name)
            seg_len = i1 - i0 + fade
            reps = int(np.ceil((i0 + seg_len) / len(src))) + 1
            loop = np.tile(src, (reps, 1))[i0 % len(src):][:seg_len]   # same position in the loop as the clock
            env = np.ones(seg_len, np.float32)
            same_prev = i > 0 and any(n == name for n, _ in BED[shots[i - 1]["n"]])
            if i > 0 and not same_prev:
                env[:fade] = np.linspace(0, 1, fade)
            nxt = BED[shots[i + 1]["n"]] if i + 1 < len(shots) else []
            if any(n == name for n, _ in nxt):
                env[-fade:] = 0           # the next line goes on with the same loop; no overlap
                seg_len -= fade
                loop, env = loop[:seg_len], env[:seg_len]
            else:
                env[-fade:] = np.linspace(1, 0, fade)
            j1 = min(i0 + seg_len, N)
            amb[i0:j1] += (loop[:j1 - i0] * env[:j1 - i0, None]) * db(g)
        if sh.get("voice"):
            v = load(sh["voice"], 1)[:, 0]
            k = int(sh["start"] * SR)
            voice[k:k + len(v)] += v[:, None] * 0.95

    for line, off, name, g in HITS:
        sh = next(x for x in shots if x["n"] == line)
        if isinstance(off, str):   # a word: find it in the ElevenLabs word timings
            w = json.load(open(os.path.join(VOICE, "words", "L%02d.json" % line)))
            off = next(x["end"] for x in w if off in x["text"]) + 0.1
        k = int((sh["start"] + off) * SR)
        src = s(name)
        amb[k:k + len(src)] += src[:N - k] * db(g)

    # duck the ambience a little under the voice
    env = np.abs(voice[:, 0])
    win = int(0.3 * SR)
    env = np.convolve(env, np.ones(win) / win, mode="same")
    duck = 1 - 0.35 * np.clip(env / 0.05, 0, 1)
    amb *= duck[:, None]
    # fade everything in/out with the picture
    fi, fo = int(1.2 * SR), int(3.0 * SR)
    amb[:fi] *= np.linspace(0, 1, fi)[:, None]
    end = int(total * SR)
    amb[end - fo:end] *= np.linspace(1, 0, fo)[:, None]
    amb[end:] = 0

    def write(x, name):
        x = x[:end]
        peak = np.abs(x).max()
        if peak > 0.98:
            x = x * (0.98 / peak)
        p = os.path.join(OUT, name)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        p], input=x.astype(np.float32).tobytes(), check=True)
        return p

    mix = write(voice + amb, "mix.wav")
    fx = write(amb, "fx_only.wav")
    pic = os.path.join(OUT, "ep01_picture.mp4")
    for audio, name in ((mix, "ep01.mp4"), (fx, "ep01_novoice.mp4")):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", pic, "-i", audio, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-shortest", os.path.join(OUT, name)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", pic, "-c", "copy", "-an",
                    os.path.join(OUT, "ep01_nosound.mp4")], check=True)
    print("done")


if __name__ == "__main__":
    main()
