"""Dialogue track for «دوباره» from the user's single ElevenLabs recording (audio/rec.mp3, voice Mard).

«من» keeps the recording exactly as it is.  Everyone else is the same voice moved to their own pitch
(formants kept), so they sound like different people.  Lines of the others start where their lips move;
my lines (POV, no lips on screen) slide a little to fit.  Writes out/voice.wav, out/mix.wav (voice + effects)
and out/voice_times.json (post.py puts the captions on these times)."""
import os, sys, json, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, END, QUESTION  # noqa: E402
import wave

SR = 48000


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def snap(x, t, win=0.12):
    """Move a cut point to the quietest 10 ms within +-win s."""
    i0, i1 = max(0, int((t - win) * SR)), min(len(x), int((t + win) * SR))
    hop = int(0.01 * SR)
    best, bi = 1e9, int(t * SR)
    for i in range(i0, i1 - hop, hop // 2):
        e = float(np.mean(x[i:i + hop] ** 2))
        if e < best:
            best, bi = e, i
    return bi


def write(path, data):
    data = np.clip(data, -1, 1)
    pcm = (data * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2 if data.ndim == 2 else 1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def read_wav(path):
    with wave.open(path) as w:
        n, ch, sr = w.getnframes(), w.getnchannels(), w.getframerate()
        a = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
    a = a.reshape(-1, ch)
    if sr != SR:
        idx = np.linspace(0, len(a) - 1, int(len(a) * SR / sr))
        a = np.stack([np.interp(idx, np.arange(len(a)), a[:, c]) for c in range(ch)], 1)
    return a


SRC = os.path.join(HERE, "audio", "rec.mp3")
SFX = os.path.join(HERE, "out", "again_sfx.wav")
TOTAL = END + 4.0
# line number in captions.LINES (1-based) -> (start, end) in the recording; "card" = the closing question
CUTS = {1: (0.20, 3.13), 2: (4.52, 7.84), 3: (55.95, 59.28), 4: (36.10, 38.17), 5: (8.88, 10.40), 6: (11.59, 14.02),
        7: (59.88, 63.84), 8: (39.22, 40.38), 9: (15.07, 16.48), 10: (41.23, 43.20), 11: (44.07, 45.06),
        12: (17.71, 20.60), 13: (21.37, 23.07), 14: (46.19, 47.35), 15: (24.18, 27.26), 16: (48.44, 50.88),
        17: (28.20, 28.88), 18: (51.97, 53.12), 19: (30.35, 32.66), 20: (54.07, 55.19), 21: (34.08, 35.30)}
# one male voice -> a girl (Nina), Mom on the phone, the TV anchor; «من» stays exactly as recorded
VOICE = {"me": "",
         "nina": "rubberband=pitch={p}:formant=shifted:pitchq=quality,highpass=f=180,equalizer=f=3200:t=q:w=1:g=2",
         "mom_phone": "rubberband=pitch={p}:formant=shifted:pitchq=quality,highpass=f=350,lowpass=f=3400,"
                      "acrusher=bits=11:mix=0.2,volume=1.3",
         "tv": "rubberband=pitch={p}:formant=preserved:pitchq=quality,highpass=f=160,lowpass=f=6500,"
               "aecho=0.8:0.5:22:0.18,volume=0.9"}
SEMI = {"me": 0, "nina": 6.0, "mom_phone": 4.0, "tv": -1.0}
FIT = {"me": 1.25}                    # most speed-up allowed (pitch kept); the others 1.2


def ff(seg, af):
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", af, "-f", "f32le", "-"], input=seg.astype(np.float32).tobytes(),
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def tighten(seg, keep=0.30):
    """Shorten pauses inside a line longer than `keep` s (the '...' of the script), so lines fit the film."""
    hop = int(0.01 * SR)
    e = np.array([np.sqrt(np.mean(seg[i:i + hop] ** 2)) for i in range(0, len(seg) - hop, hop)])
    quiet = e < 0.012
    out, i, n = [], 0, len(e)
    while i < n:
        j = i
        while j < n and quiet[j] == quiet[i]:
            j += 1
        a, b = i * hop, j * hop
        if quiet[i] and 0 < i and j < n and (j - i) * 0.01 > keep:
            k = int(keep * SR / 2)
            out += [seg[a:a + k], seg[b - k:b]]
        else:
            out.append(seg[a:b])
        i = j
    out.append(seg[n * hop:])
    return np.concatenate(out)


def cut(src, p):
    s, e = snap(src, max(0, p[0] - 0.04), 0.06), snap(src, p[1] + 0.06, 0.06)
    seg = src[s:e].copy()
    f = int(0.012 * SR)
    seg[:f] *= np.linspace(0, 1, f)
    seg[-f:] *= np.linspace(1, 0, f)
    return tighten(seg)


def main():
    src = decode(SRC)
    src /= max(1e-6, np.max(np.abs(src)))
    N = int(TOTAL * SR)
    track = np.zeros(N, np.float32)
    starts = [l[0] for l in LINES] + [END]
    placed, prev_end = [], 0.0
    for i, (a, b, who, text) in enumerate(LINES, 1):
        seg = cut(src, CUTS[i])
        if VOICE[who]:
            seg = ff(seg, VOICE[who].format(p=f"{2 ** (SEMI[who] / 12):.4f}"))
        a = a - 0.4 if who == "me" else a - 0.1            # POV lines may lead a little
        a = max(a, prev_end + 0.12)
        room = starts[i] - 0.1 - a
        d = len(seg) / SR
        if d > room:
            seg = ff(seg, f"atempo={min(FIT.get(who, 1.2), d / max(0.3, room)):.3f}")
        prev_end = a + len(seg) / SR
        i0 = int(a * SR)
        track[i0:i0 + len(seg)] += seg
        placed.append(dict(line=i, start=round(a, 2), end=round(prev_end, 2), who=who, text=text))
    track /= max(1e-6, np.max(np.abs(track))) / 0.85
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    write(os.path.join(HERE, "out", "voice.wav"), np.stack([track, track], 1))
    sfx = read_wav(SFX)[:N]
    if len(sfx) < N:
        sfx = np.vstack([sfx, np.zeros((N - len(sfx), 2), np.float32)])
    env = np.convolve(np.abs(track), np.ones(int(0.15 * SR)) / int(0.15 * SR), mode="same")
    duck = 1.0 - 0.5 * np.clip(env / 0.08, 0, 1)                      # effects step back under the words
    mix = sfx * duck[:, None] * 0.75 + np.stack([track, track], 1) * 0.95
    mix /= max(1.0, np.max(np.abs(mix)) / 0.95)
    write(os.path.join(HERE, "out", "mix.wav"), mix)
    json.dump(placed, open(os.path.join(HERE, "out", "voice_times.json"), "w"), ensure_ascii=False, indent=1)
    for p in placed:
        late = p["start"] - LINES[p["line"] - 1][0]
        print(f"{p['line']:2d} {p['start']:6.2f}-{p['end']:6.2f} ({late:+.2f}) {p['who']:8s} {p['text']}")


if __name__ == "__main__":
    main()
