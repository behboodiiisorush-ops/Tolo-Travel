"""Sound of «باران»: only ambience and real ElevenLabs sound effects (el/*.mp3), each placed on its frame.
No character voices (the user records them); effects are ducked ~13 dB under every line window so his voice fits.
    out/baran_story_sfx.wav   story timeline (0 = first story frame), END + card
    out/baran_sfx.wav         delivered timeline: 1 s cover hit + 4 s hook + story + card
"""
import os, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, END, HEAD, HOOK  # noqa: E402
EL, OUT = os.path.join(HERE, "el"), os.path.join(HERE, "out")
SR = 48000
CARD = 5.0


def load(name, af=None, trim=True):
    flt = []
    if trim:
        flt.append("silenceremove=start_periods=1:start_threshold=-50dB")
    if af:
        flt.append(af)
    cmd = ["ffmpeg", "-v", "error", "-i", os.path.join(EL, name + ".mp3")]
    if flt:
        cmd += ["-af", ",".join(flt)]
    raw = subprocess.run(cmd + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    return x / max(1e-6, np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2)) if np.any(np.abs(x) > 1e-4) else 1.0) * 0.1   # same RMS for every clip


def put(buf, x, t, gain=1.0, pan=0.0, length=None, fade=0.05, fade_in=None, loop=False):
    if loop and length:
        x = np.tile(x, int(np.ceil(length * SR / len(x))) + 1)
    if length is not None:
        x = x[:int(length * SR)]
    x = x * gain
    nf = min(len(x) // 2, int(fade * SR)); ni = min(len(x) // 2, int((fade_in if fade_in is not None else fade) * SR))
    if ni:
        x[:ni] *= np.linspace(0, 1, ni)
    if nf:
        x[-nf:] *= np.linspace(1, 0, nf)
    i = int(t * SR); j = min(buf.shape[0], i + len(x))
    if j <= i:
        return
    buf[i:j, 0] += x[:j - i] * (1 - max(0, pan))
    buf[i:j, 1] += x[:j - i] * (1 + min(0, pan))


def effects(b):
    # street, before the rain (0–10 s)
    put(b, load("amb_1", trim=False), 0.0, 0.55, length=11.0, fade=1.5, fade_in=0.2, loop=True)
    put(b, load("walk_2"), 0.0, 0.5, length=9.0, fade=0.4, loop=True)
    put(b, load("drone_1", trim=False), 6.8, 0.75, length=12.0, fade=2.5, fade_in=1.5)
    put(b, load("drop_3"), 9.85, 1.1)                                              # the first drop on the bonnet
    # the rain: out in the street until the shutter is down
    put(b, load("rain_2", trim=False), 9.6, 0.9, length=21.5, fade=0.6, fade_in=2.4, loop=True)
    put(b, load("awning_2", trim=False), 10.6, 0.55, length=6.0, fade=1.0, fade_in=0.8, loop=True)   # under the awning
    put(b, load("crumble_3"), 12.4, 1.0, pan=-0.3)                                 # the man turns to ash
    put(b, load("crumble_2"), 13.3, 0.8, pan=-0.3)
    put(b, load("run_2"), 16.2, 0.9, length=3.0, fade=0.4)                       # running into the shop
    put(b, load("hum_1", trim=False), 17.5, 0.18, length=END - 17.5 + CARD, fade=2.0, fade_in=2.0, loop=True)
    put(b, load("rabbit_2"), 20.35, 0.9, pan=-0.2)                               # the rabbit dashes out
    put(b, load("run_1"), 21.1, 0.6, length=2.4, fade=0.4, pan=-0.2)             # Lena runs after it
    put(b, load("drop_1"), 24.6, 0.8, pan=-0.3)                                   # rain on her hand
    put(b, load("button_3"), 26.25 - 0.47, 1.0)                                   # the keeper presses the red button
    put(b, load("shutter_1", af="atempo=0.75", trim=False), 26.3, 1.1)           # shutter rolls down, slam at 30.4
    put(b, load("shove_1"), 28.0 - 0.1, 0.9, length=2.0, fade=0.3)              # pushed back
    # inside, shutter down: rain on the steel
    put(b, load("rainshut_2", trim=False), 29.8, 0.8, length=END - 29.8 + CARD, fade=2.0, fade_in=1.0, loop=True)
    put(b, load("bang_2"), 33.4, 1.0, length=5.0, fade=0.3)                      # Lena bangs on the shutter
    put(b, load("mesh_2"), 38.85, 0.8, length=0.8, fade=0.2)                     # her hand on the mesh
    put(b, load("heart_1", trim=False), 45.5, 0.45, length=END - 45.5, fade=0.2, fade_in=3.0, loop=True)
    put(b, load("grip_1"), 50.85, 1.2)                                            # the keeper grips his wrist
    put(b, load("riser_1", trim=False), END - 5.6, 0.75, length=5.6, fade=0.05, fade_in=1.0)


def duck(fxbuf, win):
    env = np.ones(fxbuf.shape[0], np.float32)
    for a, b in win:
        env[max(0, int((a - 0.15) * SR)):int((b + 0.15) * SR)] = 0.22          # about -13 dB
    env = np.convolve(env, np.ones(2400) / 2400, mode="same")
    return fxbuf * env[:, None]


def write(path, buf, peak=0.89):
    buf = buf / max(1e-9, np.abs(buf).max()) * peak
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((buf * 32767).astype("<i2").tobytes())
    print(path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    s = np.zeros((int((END + CARD) * SR), 2), np.float32)
    effects(s)
    # freeze at END: everything cuts except a low rain bed under the question card
    i = int(END * SR); s[i:] *= 0.12
    s = duck(s, [(a, b) for a, b, *_ in LINES])
    write(os.path.join(OUT, "baran_story_sfx.wav"), s.copy())
    head = np.zeros((int(1.0 * SR), 2), np.float32)
    put(head, load("hit_2"), 0.0, 1.6, fade=0.2)
    hook = s[int(HOOK[0] * SR):int(HOOK[1] * SR)].copy()
    n0 = int(0.08 * SR); hook[-n0:] *= np.linspace(1, 0, n0)[:, None]
    whole = np.concatenate([head, hook, s])
    put(whole, load("hit_1"), HEAD - 0.05, 0.9, fade=0.3)                        # hit into the flashback
    write(os.path.join(OUT, "baran_sfx.wav"), whole.copy())
    # with the user's voices (voice.py), untouched except for one overall gain
    import json
    pl = os.path.join(HERE, "voice", "placed.json")
    if os.path.exists(pl):
        placed = json.load(open(pl))
        v = np.zeros_like(s)
        for n, (st, en) in placed.items():
            x = np.fromfile(os.path.join(HERE, "voice", "lines", f"l{int(n):02d}.f32"), np.float32)
            j = min(len(v), int(st * SR) + len(x)); v[int(st * SR):j] += x[:j - int(st * SR), None]
        # one gain for all lines: speech peaks sit ~12 dB over the ducked effects
        fx_rms = np.sqrt(np.mean(s[np.abs(v[:, 0]) > 1e-3] ** 2)) + 1e-9
        sp_rms = np.sqrt(np.mean(v[np.abs(v[:, 0]) > 1e-3] ** 2)) + 1e-9
        v = v * (fx_rms * 4.0 / sp_rms)
        # extra ducking where an effect is still loud: effects stay >= 13 dB under each line
        env = np.ones(len(s), np.float32)
        for st, en in placed.values():
            i, j = int(st * SR), int(en * SR)
            g0 = np.sqrt(np.mean(v[i:j] ** 2))
            for c in range(i - int(0.2 * SR), j + int(0.2 * SR), int(0.25 * SR)):
                c = max(0, c); d = c + int(0.25 * SR)
                g = min(1.0, g0 / (np.sqrt(np.mean(s[c:d] ** 2)) * 4.5 + 1e-9))
                env[c:d] = np.minimum(env[c:d], g)
        env = np.convolve(env, np.ones(4800) / 4800, mode="same")
        sv = s * env[:, None] + v
        hook = sv[int(HOOK[0] * SR):int(HOOK[1] * SR)].copy(); hook[-n0:] *= np.linspace(1, 0, n0)[:, None]
        allv = np.concatenate([head, hook, sv])
        put(allv, load("hit_1"), HEAD - 0.05, 0.9, fade=0.3)
        write(os.path.join(OUT, "baran_voice.wav"), allv)
