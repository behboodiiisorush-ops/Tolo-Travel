"""«پیامِ کیان: عروسی» sound -> fx.wav (ElevenLabs effects + music) and, when the user's recordings are in
user_voice/l{i}.wav (i = index in caps.LINES), mix.wav (voices + effects ducked under every line).
Every sound is a real ElevenLabs clip in sfx/ (eleven_text_to_sound_v3 / eleven_music_v2)."""
import os, subprocess, numpy as np
from caps import LINES, END, POWER_OFF, POWER_ON, BUZZ

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TAIL = 4.0                                   # question card
N = int((END + TAIL) * SR)


def load(path, af="anull"):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", af, "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).copy()


def put(bus, x, t, db=0.0, fade_in=0.0, fade_out=0.05, length=None, loop=False, skip=0.0):
    i0 = int(t * SR)
    x = x[int(skip * SR):]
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


_c = {}


def S(name, af="anull"):
    k = (name, af)
    if k not in _c:
        # ElevenLabs clips come at very different levels (-20 .. -50 dB): bring each to -20 LUFS first
        _c[k] = load(os.path.join(HERE, "sfx", name + ".mp3"), af + ",loudnorm=I=-20:TP=-2:LRA=11")
    return _c[k]


fx = np.zeros(N, np.float32)
OFF, ON = POWER_OFF, POWER_ON
cues = [  # (clip, time, dB, kwargs[, filter])
    ("music", 0.0, -9, dict(length=OFF + 0.05, fade_in=0.3, fade_out=0.04)),          # live band, cut by the outage
    ("clapping", 0.0, -16, dict(length=OFF, loop=True, fade_in=0.5, fade_out=0.05)),
    ("flicker", 24.25, -5, dict(length=0.7, fade_out=0.15)),                               # lights flicker, the man is gone
    ("flicker", 26.5, -6, dict(length=0.4, fade_out=0.05)),
    ("outage", OFF, -2, dict(fade_out=1.0)),
    ("murmur", OFF + 1.6, -13, dict(length=44.6 - OFF - 1.6, loop=True, fade_in=1.2, fade_out=2.0)),
    ("drone", 20.6, -17, dict(length=OFF - 20.6, fade_in=0.8, fade_out=0.05)),            # the man between the cypresses
    ("drone", 33.0, -17, dict(length=ON - 33.0, loop=True, fade_in=3.0, fade_out=1.5)),
    ("steps_brick", 36.6, -12, dict(length=7.0, fade_out=0.4)),                            # follows the petals
    ("door_creak", 44.2, -4, dict(fade_out=0.6)),                                          # pushes the kitchen door
    ("steps_brick", 45.2, -17, dict(length=5.8, fade_in=0.2, fade_out=0.4, skip=3.0)),     # quiet steps on the tiles
    ("boots", 62.8, -8, dict(length=9.8, fade_in=0.3, fade_out=0.3)),                      # the man searches the kitchen
    ("hook_hit", 63.3, -11, dict(fade_out=1.0)),                                           # his flashlight comes on
    ("ringtone", 69.8, -3, dict(length=2.6, fade_out=0.1)),                                # Kian's phone rings
    ("door_slam", 74.0, -2, {}),                                                           # back door bangs open
    ("chase", 72.3, -5, dict(length=6.5, fade_in=0.1, fade_out=0.2)),
    ("alley", 74.0, -19, dict(length=END + TAIL - 74.0, loop=True, fade_in=1.0, fade_out=2.0)),
    ("fall", 78.7, -1, {}),
    ("struggle", 79.4, -5, dict(length=ON + 1.0 - 79.4, loop=True, fade_out=0.6)),
    ("power_back", ON, -6, dict(length=END + TAIL - ON, loop=True, fade_out=2.5)),         # lights + far music again
    ("music", ON + 0.8, -27, dict(length=END - ON - 0.8, fade_in=2.0, fade_out=1.5), "lowpass=f=700"),
    ("hook_hit", 97.4, -10, dict(fade_out=1.2)),                                           # «این فقط شروع بود»
    ("drone", END - 2.0, -15, dict(length=TAIL + 2.0, fade_in=1.0, fade_out=1.5)),
]
for b in BUZZ:
    if b != 70.0:                                                                          # 70.0 = the ringtone
        cues.append(("vibrate", b - 0.15, -5, dict(fade_out=0.1)))
for c in cues:
    name, t, db, kw = c[:4]
    put(fx, S(name, c[4] if len(c) > 4 else "anull"), t, db, **kw)

# the user's recordings (user_voice/l{i}.wav) or the ElevenLabs lines (el_voice/l{i}.mp3)
EL_SKIP = {0: 0.9}                                  # l0: keep only the end of the laugh
voice = np.zeros(N, np.float32)
missing = []
for i, (a, b, who, txt) in enumerate(LINES):
    if who == "msg":
        continue
    p = os.path.join(HERE, "user_voice", f"l{i}.wav")
    if not os.path.exists(p):                      # ElevenLabs v3 (fa) line, used as it is
        p = os.path.join(HERE, "el_voice", f"l{i}.mp3")
    if not os.path.exists(p):
        missing.append(i)
        continue
    x = load(p, "loudnorm=I=-16:TP=-1.5")
    x = x[int(EL_SKIP.get(i, 0.0) * SR):]
    nz = np.nonzero(np.abs(x) > 0.01)[0]
    if len(nz):
        x = x[max(0, nz[0] - int(0.03 * SR)):nz[-1] + int(0.1 * SR)]
    put(voice, x, a, -2.0 if who in ("man", "guest") else 0.0, fade_out=0.02)

# ducking: effects about -13 dB under every spoken line (only where a voice is really there)
env = np.zeros(N, np.float32)
for i, (a, b, who, _) in enumerate(LINES):
    if who != "msg" and i not in missing:
        env[int(a * SR):int((b + 0.15) * SR)] = 1.0
k = int(0.12 * SR)
env = np.convolve(env, np.ones(k) / k, mode="same")
fxd = fx * 10 ** (-13 * env / 20)

outs = [(fx.copy(), "fx.wav")]
if len(missing) < sum(1 for l in LINES if l[2] != "msg"):
    outs.append((voice + fxd, "mix.wav"))
for bus, name in outs:
    pk = np.max(np.abs(bus))
    if pk > 0.97:
        bus *= 0.97 / pk
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-af", "loudnorm=I=-15:TP=-1.5:LRA=14", "-ar", str(SR), os.path.join(HERE, name)], input=bus.astype(np.float32).tobytes(), check=True)
print("ok", round(N / SR, 2), "s; lines without a voice:", missing)
