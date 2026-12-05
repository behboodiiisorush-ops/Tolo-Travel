"""«پیامِ کیان» sound: ElevenLabs voices + ElevenLabs effects -> mix.wav (voices+fx), fx.wav (fx only).
Effect cues are written on the story clock (old timeline) and placed with warp(); lines sit on LINES."""
import os, subprocess, numpy as np
from kcap import LINES, END, warp

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TAIL = 4.0                                   # question card
N = int((END + TAIL) * SR)
TEMPO = 1.0

ST = lambda s: 2 ** (s / 12)
CHAIN = {
    "me": f"rubberband=pitch={ST(2):.5f}:formant=preserved",
    "think": f"rubberband=pitch={ST(2):.5f}:formant=preserved,aecho=0.8:0.5:35:0.18",
    "danial": f"rubberband=pitch={ST(3):.5f}:formant=preserved",
    "sara": "anull",
    "kazemi": "anull",
    "kian": f"rubberband=pitch={ST(3):.5f}:formant=preserved,lowpass=f=1900,highpass=f=120,aecho=0.8:0.6:25:0.25",        # through the closed door
    "pa": "highpass=f=320,lowpass=f=3800,acrusher=bits=12:mix=0.25,aecho=0.8:0.6:70|140:0.3|0.18",
    "police": "highpass=f=330,lowpass=f=3600",                            # light phone colour
}
GAIN = {"kian": -3.0, "pa": -1.0, "police": -2.0, "think": -2.0}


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
for i, (a, b, who, txt) in enumerate(LINES):
    p = os.path.join(HERE, "user_voice", f"l{i}.wav")      # the user's own take, cut per line
    if who == "msg" or not os.path.exists(p):
        continue
    x = load(p)                                             # untouched (the user: «صداهارو دست کاری نکن»)
    # trim leading silence so the mouth and caption start together
    nz = np.nonzero(np.abs(x) > 0.01)[0]
    if len(nz):
        x = x[max(0, nz[0] - int(0.03 * SR)):]
    put(voice, x, a, 0.0, fade_out=0.02)

E = lambda n: os.path.join(HERE, "el", n + ".mp3")
fx = np.zeros(N, np.float32)
W = warp
cues = [  # (file, old time, dB, kwargs)
    ("roomL", 0.0, -19, dict(length=W(20.5), loop=True, fade_out=0.4)),
    ("pen", 0.15, -14, {}), ("pen", 1.0, -15, {}),
    ("bang1", 1.6, -1, {}),
    ("bang2", 14.15, 0, dict(length=W(15.2) - W(14.15) + 0.25, fade_out=0.5)),
    ("hit", 14.1, -9, {}),
    ("chime", 16.55, -8, {}),
    ("switch", 20.35, -3, {}),
    ("scrambleL", 20.9, -5, {}),
    ("scramble", 22.9, -9, {}),
    ("deskL", 24.8, -2, {}),
    ("breath", 27.6, -12, {}),
    ("buzz", 32.85, -6, {}), ("buzz", 35.0, -6, {}),
    ("ring", 40.9, -12, dict(fade_out=0.1)),
    ("steps", 54.2, -7, {}),
    ("heart", 55.5, -10, dict(length=5.0, loop=True, fade_in=0.5, fade_out=0.8)),
    ("handleL", 56.8, 0, {}),
    ("breath", 57.3, -11, {}),
    ("fireL", 63.8, -8, dict(length=W(80.0) - W(63.8), loop=True, fade_in=0.05, fade_out=0.3)),
    ("knockL", 69.25, -4, dict(length=W(81.0) - W(69.25), loop=True, fade_out=0.2)),
    ("drone", None, -6, {}),          # ends with its boom on «باز نکن»
    ("hit", 79.6, -3, {}),
    ("heart", 81.6, -9, dict(length=W(87.4) - W(81.6), loop=True, fade_in=0.3, fade_out=0.6)),
    ("sirensL", 87.0, -13, dict(length=END + TAIL - W(87.0), loop=True, fade_in=3.0, fade_out=1.5)),
    ("breath", 92.6, -12, {}),
]
for name, t_old, db, kw in cues:
    x = load(E(name))
    t = W(t_old) if t_old is not None else W(79.6) - len(x) / SR + 0.35
    put(fx, x, max(0.0, t), db, **kw)
# lockdown room tone from the lights going out to the end
dark = load(E("darkL"))
put(fx, dark, W(20.5), -17, length=END + TAIL - W(20.5), loop=True, fade_in=1.0, fade_out=2.0)

# ducking: effects about -13 dB under every line
env = np.zeros(N, np.float32)
for a, b, who, _ in LINES:
    if who != "msg":
        env[int(a * SR):int((b + 0.15) * SR)] = 1.0
k = int(0.12 * SR)
env = np.convolve(env, np.ones(k) / k, mode="same")
duck = 10 ** (-13 * env / 20)
fxd = fx * duck

mix = voice + fxd
for bus, name in ((mix, "mix.wav"), (fxd, "fx.wav")):
    pk = np.max(np.abs(bus))
    if pk > 0.97:
        bus *= 0.97 / pk
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    os.path.join(HERE, name)], input=bus.astype(np.float32).tobytes(), check=True)
np.save(os.path.join(HERE, "voice_only.npy"), voice)
print("ok", round(len(mix) / SR, 2), "s")
