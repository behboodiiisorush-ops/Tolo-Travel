"""Sound of «شبِ مرز»: the user's recording (voices/clips, cut by cut_voices.py; only the helicopter loud-hailer
is coloured) and real ElevenLabs effects (sfx_el/), each placed on its moment.  Effects duck ~13 dB under lines.
    out/sfx.wav     effects only
    out/voiced.wav  voices + effects
"""
import os, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, END, KEY_OF  # noqa: E402
import beats as B  # noqa: E402
FX_DIR, OUT = os.path.join(HERE, "sfx_el"), os.path.join(HERE, "out")
SR = 48000
TOTAL = END + 4.0
PAN = {"Me": 0.0, "Raha": 0.25, "Heli": -0.1}


def load(path, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path] + (["-af", af] if af else [])
    raw = subprocess.run(cmd + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def fx(name, af="loudnorm=I=-18"):
    return load(os.path.join(FX_DIR, name + ".mp3"), af)


def put(buf, x, t, gain=1.0, pan=0.0, length=None, fade=0.05):
    if length is not None:
        x = x[:int(length * SR)].copy()
    x = x * gain
    nf = min(len(x) // 2, int(fade * SR))
    if nf:
        x[:nf] *= np.linspace(0, 1, nf)
        x[-nf:] *= np.linspace(1, 0, nf)
    i = int(t * SR)
    j = min(buf.shape[0], i + len(x))
    if j <= i or i < 0:
        return
    buf[i:j, 0] += x[:j - i] * (1 - max(0, pan))
    buf[i:j, 1] += x[:j - i] * (1 + min(0, pan))


def loop(x, length):
    n = int(length * SR)
    return np.tile(x, int(np.ceil(n / len(x))) + 1)[:n]


def env(n, pts):
    ts = np.arange(n) / SR
    return np.interp(ts, [p[0] for p in pts], [p[1] for p in pts]).astype(np.float32)


def voices(buf):
    win = []
    for key, who, _ in LINES:
        a, b = KEY_OF[key]
        x = load(os.path.join(HERE, "voices", "clips", key + ".wav"))
        put(buf, x, a, 0.9 if who != "Heli" else 1.0, PAN[who])
        win.append((a, a + len(x) / SR))
    return win


def effects(buf, duck=()):
    n = buf.shape[0]
    d = np.ones(n, np.float32)
    for a, b in duck:
        d[max(0, int((a - 0.15) * SR)):int((b + 0.2) * SR)] = 10 ** (-13 / 20)
    d = np.convolve(d, np.ones(5760) / 5760, mode="same").astype(np.float32)
    # the car on the highway: steady, louder when floored, gone at the cut to the dirt track
    eng = loop(fx("engine"), n / SR)
    g = env(n, [(0, 0.7), (B.FLOOR_T, 0.7), (B.FLOOR_T + 0.8, 0.95), (B.BREAK_T + 1, 0.85),
                (B.CUT_T - 0.2, 0.7), (B.CUT_T, 0.0), (TOTAL, 0.0)])
    put(buf, eng * g * d, 0.0, 1.0, fade=1.0)
    put(buf, fx("rev"), B.FLOOR_T - 0.2, 0.9, 0.0, fade=0.3)
    # helicopter overhead from its arrival to the cut; over the forest afterwards
    he = loop(fx("heli_over"), n / SR)
    g = env(n, [(0, 0), (B.HELI_IN, 0.0), (B.SEARCH_T, 0.85), (B.BREAK_T + 2, 0.75), (B.CUT_T - 0.2, 0.6),
                (B.CUT_T, 0.0), (TOTAL, 0.0)])
    put(buf, he * g * (0.45 + 0.55 * d), 0.0, 1.0, -0.2, fade=1.0)
    hf = loop(fx("heli_forest"), n / SR)
    g = env(n, [(0, 0), (B.CUT_T, 0.0), (B.STOP_T, 0.35), (B.EXIT1, 0.6), (B.RUN1, 0.45), (B.BLACK_T, 0.3), (TOTAL, 0.3)])
    put(buf, hf * g * d, 0.0, 1.0, 0.2, fade=1.0)
    # the checkpoint: three real shots, a bullet into the glass after each, the barrier
    shot, hit = fx("shots"), fx("glass_hit")
    for k, st in enumerate(B.SHOTS):
        put(buf, shot[:int(1.2 * SR)], st - 0.05, 0.85, (-0.4, 0.4, -0.4)[k], fade=0.05)
        put(buf, hit, st + 0.04, 1.0, 0.0, fade=0.02)
    put(buf, fx("barrier"), B.BREAK_T - 0.12, 1.0, 0.0, fade=0.05)
    # the indicator, the dirt track, the door, running, the night forest
    ind = fx("indicator")
    put(buf, loop(ind, max(0.5, B.CUT_T + 0.8 - B.BLINK0)), B.BLINK0, 0.6, -0.1, fade=0.1)
    put(buf, fx("dirt_brake"), B.CUT_T - 0.1, 0.9, 0.0, length=min(12.0, B.EXIT0 - B.CUT_T + 1.5), fade=0.6)
    put(buf, fx("door_open"), B.EXIT0 - 0.1, 0.9, -0.4)
    put(buf, fx("run_forest"), B.EXIT1 - 0.2, 0.8, 0.0, length=max(1.0, B.RUN1 - B.EXIT1 + 0.6), fade=0.6)
    fn = loop(fx("forest_night"), n / SR)
    g = env(n, [(0, 0), (B.CUT_T, 0.0), (B.EXIT0, 0.35), (B.RUN1, 0.6), (TOTAL, 0.6)])
    put(buf, fn * g * d, 0.0, 1.0, fade=1.0)
    buf *= env(n, [(0, 1), (B.BLACK_T, 1), (B.BLACK_T + 1.5, 0), (TOTAL, 0)])[:, None]


def write(path, buf):
    buf = buf / max(1e-9, np.abs(buf).max()) * 0.89
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype("<i2").tobytes())
    print(path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    n = int(TOTAL * SR)
    v = np.zeros((n, 2), np.float32)
    win = voices(v)
    e = np.zeros((n, 2), np.float32)
    effects(e)
    write(os.path.join(OUT, "sfx.wav"), e)
    e2 = np.zeros((n, 2), np.float32)
    effects(e2, win)
    write(os.path.join(OUT, "voiced.wav"), e2 * 0.55 + v)
