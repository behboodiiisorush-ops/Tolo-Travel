"""«پیامِ کیان ۲» sound -> mix.wav (voices + effects), fx.wav (effects only).
Voices: the user's own takes, untouched (user_voice2/l{i}.wav, cut per line), lines in REUSE come from the
part-1 recording (../kian_msg/user_voice/l{N}.wav). Only Arian ("me") is lowered 4 semitones (the user's wish).
Every effect is a real ElevenLabs effect (el/ here + ../kian_msg/el)."""
import os, subprocess, numpy as np
from caps2 import LINES, END, REUSE

HERE = os.path.dirname(os.path.abspath(__file__))
P1 = os.path.join(HERE, "..", "kian_msg")
SR = 48000
TAIL = 4.0                                   # question card
N = int((END + TAIL) * SR)
ARIAN = f"rubberband=pitch={2 ** (-4 / 12):.5f}:formant=preserved"
ST = lambda n: f"rubberband=pitch={2 ** (n / 12):.5f}:formant=preserved"
EL_CHAIN = {"kian": "anull", "think": "aecho=0.8:0.5:35:0.18", "man": "anull", "me": "anull"}   # eleven_v3 + language fa: no pitch (it bends the accent)
BEHIND = {"danial": -4.0, "kazemi": -4.0, "me": 0.0}   # behind the class door: a little quieter, voice untouched


def load(path, af="anull"):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", af, "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).copy()


def put(bus, x, t, db=0.0, fade_in=0.0, fade_out=0.05, length=None, loop=False):
    i0 = int(t * SR)
    if length is not None:
        n = int(length * SR)
        if loop and len(x) < n:
            x = np.tile(x, n // len(x) + 1)
        x = x[:n].copy()
    else:
        x = x.copy()
    fi, fo = int(fade_in * SR), int(fade_out * SR)
    if fi:
        x[:fi] *= np.linspace(0, 1, fi)
    if fo and fo < len(x):
        x[-fo:] *= np.linspace(1, 0, fo)
    x *= 10 ** (db / 20)
    i1 = min(len(bus), i0 + len(x))
    if i1 > i0:
        bus[i0:i1] += x[:i1 - i0]


voice = np.zeros(N, np.float32)
missing = []
for i, (a, b, who, txt) in enumerate(LINES):
    if who == "msg":
        continue
    p = os.path.join(HERE, "user_voice2", f"l{i}.wav")
    el = os.path.join(HERE, "el_voice", f"l{i}.mp3")       # ElevenLabs take (fixed voice per character)
    af = ARIAN if who == "me" else "anull"
    if not os.path.exists(p) and os.path.exists(el):
        p, af = el, EL_CHAIN[who]
    if not os.path.exists(p) and i in REUSE:
        p = os.path.join(P1, "user_voice", f"l{REUSE[i]}.wav")
    if not os.path.exists(p):
        missing.append(i)
        continue
    x = load(p, af + ",loudnorm=I=-16:TP=-1.5")
    nz = np.nonzero(np.abs(x) > 0.01)[0]
    if len(nz):
        x = x[max(0, nz[0] - int(0.03 * SR)):]
    if p == el:                                            # v3 takes can end with a long silence + a click: cut at the first ≥0.5 s gap
        nz = np.nonzero(np.abs(x) > 0.01)[0]
        gaps = np.nonzero(np.diff(nz) > int(0.5 * SR))[0]
        if len(gaps) and np.abs(x[nz[gaps[0] + 1]:]).max() < 0.15:   # only when what follows is not speech
            x = x[:nz[gaps[0]] + int(0.08 * SR)]
    put(voice, x, a, BEHIND.get(who, 0.0), fade_out=0.02)


def E(n):
    p = os.path.join(HERE, "el", n + ".mp3")
    return p if os.path.exists(p) else os.path.join(P1, "el", n + ".mp3")


fx = np.zeros(N, np.float32)
cues = [  # (file, time, dB, kwargs)
    ("roomL", 0.0, -22, dict(length=5.5, loop=True, fade_out=0.6)),          # empty corridor
    ("steps2", 0.3, -11, {}), ("steps2", 2.3, -11, {}), ("steps2", 4.3, -12, {}),
    ("darkL", 5.0, -21, dict(length=43.6, loop=True, fade_in=1.0, fade_out=1.0)),   # tiled bathroom air
    ("tap", 7.6, -10, {}), ("tap", 8.5, -11, dict(fade_out=0.3)),
    ("bang1", 9.0, -6, {}),
    ("breath", 10.0, -14, {}),
    ("bang2", 13.6, -3, dict(fade_out=0.3)), ("hit", 13.6, -10, {}),
    ("run", 13.9, -6, {}),
    ("stall_shut", 15.65, -2, {}),
    ("climb", 15.95, -6, {}),
    ("heart", 17.0, -14, dict(length=9.0, loop=True, fade_in=1.0, fade_out=1.0)),
    ("buzz", 26.2, -14, {}), ("buzz", 27.6, -14, {}),
    ("boots", 30.4, -16, {}), ("boots", 31.4, -13, {}), ("boots", 32.4, -10, {}), ("boots", 33.4, -8, {}),
    ("heart", 30.6, -9, dict(length=7.2, loop=True, fade_in=0.6, fade_out=0.2)),
    ("breath", 34.6, -12, {}),
    ("kick", 37.75, 0, {}), ("hit", 37.8, -5, {}),
    ("breath", 46.0, -13, {}),
    ("steps2", 48.6, -10, dict(length=12.2, loop=True, fade_out=0.4)),
    ("boots", 49.0, -12, dict(length=11.6, loop=True, fade_out=0.4)),
    ("roomL", 52.0, -24, dict(length=9.0, loop=True, fade_in=1.5, fade_out=0.5)),
    ("handleL", 61.4, -1, {}),
    ("boots", 64.7, -13, {}), ("boots", 65.7, -14, {}),
    ("pull", 66.8, -2, dict(length=1.2, fade_out=0.3)),
    ("fireL", 66.9, -9, dict(length=29.1, loop=True, fade_in=0.05, fade_out=0.4)),
    ("boots", 70.0, -14, {}), ("boots", 71.0, -14, {}),
    ("pound", 77.0, -3, dict(length=5.9, loop=True, fade_out=0.2)),
    ("pound", 88.6, -3, dict(length=0.6, fade_out=0.1)),
    ("type", 89.3, -11, {}), ("type", 90.3, -11, {}), ("type", 91.3, -11, {}), ("type", 92.3, -10, {}),
    ("heart", 89.0, -11, dict(length=7.0, loop=True, fade_in=0.5, fade_out=0.8)),
    ("sirensL", 98.4, -14, dict(length=END + TAIL - 98.4, loop=True, fade_in=3.0, fade_out=1.5)),
    ("heart", 99.0, -10, dict(length=11.0, loop=True, fade_in=0.5, fade_out=1.0)),
    ("hit", 102.2, -6, {}),
    ("drop", 103.6, -3, {}),
    ("drag", 104.3, -5, dict(length=9.7, loop=True, fade_out=1.2)),
    ("vibe", 105.6, -7, {}), ("vibe", 108.2, -7, {}),
    ("breath", 110.4, -11, {}),
]
for name, t, db, kw in cues:
    put(fx, load(E(name)), t, db, **kw)

# ducking: effects about -13 dB under every spoken line
env = np.zeros(N, np.float32)
for a, b, who, _ in LINES:
    if who != "msg":
        env[int(a * SR):int((b + 0.15) * SR)] = 1.0
k = int(0.12 * SR)
env = np.convolve(env, np.ones(k) / k, mode="same")
fxd = fx * 10 ** (-13 * env / 20)

mix = voice + fxd
for bus, name in ((mix, "mix.wav"), (fxd, "fx.wav")):
    pk = np.max(np.abs(bus))
    if pk > 0.97:
        bus *= 0.97 / pk
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    os.path.join(HERE, name)], input=bus.astype(np.float32).tobytes(), check=True)
print("ok", round(len(mix) / SR, 2), "s; lines still without a voice:", missing)
