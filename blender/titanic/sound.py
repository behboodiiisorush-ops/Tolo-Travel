"""Sound of «تایتانیک»: the voices (voices/, ElevenLabs) over ElevenLabs effects (sfx/): the lookout bell, the
iceberg scraping the hull, water flooding in, the crowd at the locked gate, splashing feet, the cold deck, the band
still playing, rockets, the hull groaning as the bow goes down, and my heart at the end.
    python3 sound.py  ->  out/titanic_mix.wav (+ out/titanic_sound_preview.mp3)
"""
import os, subprocess, wave
import numpy as np
import captions as C

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
END = C.FILM_END + 6.0
RT = C.real                               # story beat -> film time
N = int(END * SR)
T = np.arange(N) / SR
rng = np.random.default_rng(7)
L = np.zeros(N)
R = np.zeros(N)
VL = np.zeros(N)
VR = np.zeros(N)


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768


SFX = {f[:-4]: load(os.path.join(HERE, "sfx", f)) for f in os.listdir(os.path.join(HERE, "sfx")) if f.endswith(".mp3")}


def sm(a, b, t):
    x = np.clip((t - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def put(x, t0, gain=1.0, pan=0.0, bus=None):
    BL, BR = bus if bus else (L, R)
    i = int(t0 * SR)
    if i >= N or i + len(x) <= 0:
        return
    j = max(0, -i)
    x = x[j:N - i] * gain
    i = max(i, 0)
    BL[i:i + len(x)] += x * (1 - max(0, pan))
    BR[i:i + len(x)] += x * (1 + min(0, pan))


def bed(name, t0, t1, gain, fade=1.0, pan=0.0, src=0.0):
    x = SFX[name][int(src * SR):]
    n = int((t1 - t0) * SR)
    y = np.tile(x, n // len(x) + 1)[:n]
    tt = np.arange(n) / SR
    y = y * sm(0, fade, tt) * (1 - sm((t1 - t0) - fade, t1 - t0, tt))
    put(y, t0, gain, pan)


def lowpass(x, fc):
    """one-pole low-pass (muffled: heard through steel walls, or far away)"""
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i0 in range(0, len(x), 4096):                 # chunked recursion, fast enough for a few beds
        seg = x[i0:i0 + 4096]
        out = np.empty_like(seg)
        for k, v in enumerate(seg):
            acc = a * acc + (1 - a) * v
            out[k] = acc
        y[i0:i0 + 4096] = out
    return y


def voice(f, t0, who):
    x = load(os.path.join(HERE, "voices", f))
    e = np.abs(x)
    i0 = max(0, int(np.argmax(e > e.max() * 0.05)) - int(0.03 * SR))
    x = x[i0:] / (e.max() + 1e-9)
    x = np.tanh(1.5 * x) / np.tanh(1.5)
    if who == "pa":                                   # the ship's loudspeaker: thin, boxy, a little echo
        x = x - lowpass(x, 500.0)
        x = np.tanh(2.5 * x) / np.tanh(2.5) * 0.85
        x = x + 0.25 * np.concatenate([np.zeros(int(0.09 * SR)), x[:-int(0.09 * SR)]])
    gain = {"man": 0.85, "pa": 0.8, "crew": 0.85}.get(who, 1.0)
    pan = {"man": -0.25, "crew": 0.0, "officer": 0.15, "pa": 0.35}.get(who, 0.0)
    put(x, t0, gain, pan, bus=(VL, VR))


def main():
    below = RT(C.CUT)
    # below decks: engines hum, the bell, the iceberg
    hum = np.sin(2 * np.pi * 48 * T) * 0.08 + np.sin(2 * np.pi * 96 * T) * 0.03
    hum *= (1 - sm(RT(C.CRASH) + 0.5, RT(C.CRASH) + 4.0, T)) * (1 - sm(below - 0.1, below, T))
    L[:] += hum
    R[:] += hum
    put(lowpass(SFX["bell"], 2500.0), RT(C.BELL), 0.7, 0.3)
    put(SFX["crash"], RT(C.CRASH) - 0.2, 1.3)
    bed("groan", RT(C.CRASH) + 6.0, below, 0.35, fade=2.0)
    # water: creeping in, then rushing through the corridor
    bed("flood", RT(13.5), RT(C.DOOR) + 0.6, 0.18, fade=2.0)
    bed("flood", RT(C.DOOR) + 0.6, below, 0.7, fade=0.6, src=3.0)
    # the trapped crowd at the gate (muffled through the cabin door, then all around us)
    gate = SFX["gate_crowd"]
        muff = lowpass(np.tile(gate, 3)[: int((RT(C.DOOR) + 0.6 - 5.0) * SR)], 700.0)
    put(muff * sm(0, 2.0, np.arange(len(muff)) / SR), 5.0, 0.6)
    bed("gate_crowd", RT(C.DOOR) + 0.6, below, 0.85, fade=0.4)
    bed("crowd_screams", RT(C.RUN), below, 0.35, fade=1.0, pan=0.2)
    bed("splash_run", RT(C.RUN), RT(C.GATE) + 0.6, 0.8, fade=0.3)
    bed("splash_run", RT(C.BACK), below - 0.3, 0.6, fade=0.4, src=4.0)
    # the deck: cold air, the crowd, ropes, the band, the ship groaning as the bow sinks
    bed("deck_amb", below, C.BLACK, 0.8, fade=0.3)
    bed("crowd_screams", below + 6.0, C.BLACK, 0.3, fade=2.0, pan=-0.4)
    band = lowpass(np.tile(SFX["band_music"], 2), 3500.0)
    n = int((C.BLACK - below) * SR)
    band = band[:n] * sm(0, 1.5, np.arange(n) / SR) * (0.55 + 0.45 * sm(below, RT(62.0), below + np.arange(n) / SR))
    put(band, below, 0.45, -0.35)
    bed("groan", RT(72.0), C.BLACK, 0.55, fade=3.0, src=5.0)
    for t in (RT(C.FLARE), RT(89.0)):
        put(SFX["rocket"], t - 0.1, 0.9, 0.4)
    for ts, g, p in ((RT(C.CRASH) + 1.0, 0.5, -0.3), (RT(C.RUN) + 2.0, 0.45, 0.4), (RT(36.0), 0.5, 0.3), (RT(75.0), 0.45, -0.5),
                     (RT(C.FLARE) + 2.0, 0.4, 0.5), (RT(95.0), 0.4, -0.4)):
        put(SFX["scream"][: int(3.0 * SR)], ts, g, p)
    # my heart from "you, no, boy" to the cut
    hb = SFX["heartbeat"]
    n0, n1 = int(RT(93.8) * SR), int(C.BLACK * SR)
    h = np.tile(hb, (n1 - n0) // len(hb) + 1)[: n1 - n0] * sm(RT(93.8), RT(100.0), T[n0:n1]) * 1.2
    L[n0:n1] += h
    R[n0:n1] += h
    # a low drone that rises to the end
    drone = (np.sin(2 * np.pi * (55 + 6 * sm(below, C.BLACK, T)) * T) * 0.5 + np.sin(2 * np.pi * 82.5 * T) * 0.25)
    drone *= sm(RT(C.CRASH), RT(C.CRASH) + 6, T) * 0.09 * (0.6 + 0.8 * sm(RT(86.0), C.BLACK, T))
    L[:] += drone
    R[:] += drone
    # voices on their own bus; the world ducks a little under each line
    for a, b, w, t_, f in C.LINES:
        voice(f, a, w)
    env = np.abs(VL) + np.abs(VR)
    k = int(0.25 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    env = np.clip(env / (env.max() * 0.35), 0, 1)
    duck = 1 - 0.3 * env
    L[:] = L * duck + VL * 0.95
    R[:] = R * duck + VR * 0.95
    cut = 1 - sm(C.BLACK, C.BLACK + 0.06, T)
    L[:] *= cut
    R[:] *= cut
    st = np.stack([L, R], 1)
    st = st / np.percentile(np.abs(st), 99.9)
    st = np.tanh(st * 0.85) * 0.95
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    out = os.path.join(HERE, "out", "titanic_mix.wav")
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-b:a", "160k",
                    os.path.join(HERE, "out", "titanic_sound_preview.mp3")], check=True)
    print(out)


if __name__ == "__main__":
    main()
