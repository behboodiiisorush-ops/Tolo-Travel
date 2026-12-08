"""Sound of «پشت بام»: ElevenLabs voices (clips/, eleven_v3 fa) + ElevenLabs effects (fx/).
    python3 mix.py  ->  out/sfx.wav (effects only), out/voice.wav (voices + effects, ducked -13 dB under lines)
Hit/fall times come from out/events.json (written by scene.py)."""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, END  # noqa: E402
FX, OUT = os.path.join(HERE, "fx"), os.path.join(HERE, "out")
SR = 48000
CARD = 6.0
N = int((END + CARD) * SR)
S = json.load(open(os.path.join(OUT, "events.json")))


def load(path, af=None, norm=True):
    flt = "aformat=channel_layouts=mono" + ("," + af if af else "")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", flt, "-ac", "1", "-ar", str(SR), "-f", "f32le",
                          "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    return x / max(1e-6, np.abs(x).max()) if norm else x


def fx(name, af=None):
    return load(os.path.join(FX, name + ".mp3"), af)


def peak(x, last=False):
    """time of the loudest transient (or the last strong one)"""
    env = np.convolve(np.abs(x), np.ones(480) / 480, mode="same")
    if last:
        idx = np.where(env > 0.6 * env.max())[0]
        return idx[-1] / SR
    return int(np.argmax(env)) / SR


def put(buf, x, t, gain=1.0, pan=0.0, length=None, fade=0.02):
    if length is not None:
        x = x[:int(length * SR)]
    x = x * gain
    nf = min(len(x) // 2, int(fade * SR))
    if nf:
        x[:nf] *= np.linspace(0, 1, nf)
        x[-nf:] *= np.linspace(1, 0, nf)
    i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    j = min(buf.shape[0], i + len(x))
    if j > i:
        buf[i:j, 0] += x[:j - i] * (1 - max(0, pan))
        buf[i:j, 1] += x[:j - i] * (1 + min(0, pan))


def hit_at(buf, x, t, gain, pan=0.0, last=False):
    """place x so that its main transient lands on t"""
    put(buf, x, t - peak(x, last), gain, pan, fade=0.005)


def bed(buf, x, t0, t1, gain, pan=0.0):
    n, cf = int((t1 - t0) * SR), int(1.0 * SR)
    if n <= 0:
        return
    out = np.zeros(n + len(x), np.float32)
    i = 0
    while i < n:
        seg = x.copy()
        seg[:cf] *= np.linspace(0, 1, cf)
        seg[-cf:] *= np.linspace(1, 0, cf)
        out[i:i + len(seg)] += seg
        i += len(x) - cf
    put(buf, out[:n], t0, gain, pan, fade=1.5)


def effects():
    b = np.zeros((N, 2), np.float32)
    total = END + CARD
    bed(b, fx("amb"), 0.0, S["cross"] + 0.3, 0.35)                     # wind on the roof, the city below
    hit_at(b, fx("door"), S["door"] + 0.1, 0.95, -0.3)                  # the stair door kicked open
    put(b, fx("steps"), 7.7, 0.45, -0.2, length=4.6, fade=0.4)          # three men walking at us
    drums = fx("drums")
    put(b, drums, 11.6, 0.45, length=9.4, fade=0.6)                     # the fight
    hit_at(b, fx("punch"), S["hit1"], 1.0, 0.1)
    hit_at(b, fx("bodyfall"), S["fall1"], 0.8, 0.15)
    hit_at(b, fx("flurry"), S["hit2"], 0.95, -0.15, last=True)
    hit_at(b, fx("bodyfall", "asetrate=48000*0.92,aresample=48000"), S["fall2"], 0.8, -0.2)
    hit_at(b, fx("punch", "asetrate=48000*0.88,aresample=48000"), S["hit3"], 1.0, -0.1)
    hit_at(b, fx("bodyfall", "asetrate=48000*1.06,aresample=48000"), S["fall3"], 0.85, -0.1)
    hit_at(b, fx("punch", "asetrate=48000*1.12,aresample=48000"), S["push"], 0.45)       # Arian's hands on my chest
    put(b, fx("fallwind"), S["cross"] - 0.1, 0.9, length=S["land"] - S["cross"] + 0.1, fade=0.05)
    hit_at(b, fx("land"), S["land"], 1.0)
    bed(b, fx("amb", "lowpass=f=900"), S["land"] + 0.2, total - 0.3, 0.22)   # the city far above, muffled
    put(b, fx("drone"), S["land"] + 0.8, 0.22, fade=1.0)
    put(b, fx("drone"), S["land"] + 11.6, 0.3, fade=1.2)
    fade = np.ones(N, np.float32)
    nf = int(1.5 * SR)
    fade[-nf:] = np.linspace(1, 0, nf)
    return b * fade[:, None]


def voices():
    b = np.zeros((N, 2), np.float32)
    duck = np.ones(N, np.float32)
    for a, e, who, _, key in LINES:
        x = load(os.path.join(HERE, "clips", key + ".wav"), norm=False)
        if key in ("l3", "a4"):              # heard from the roof edge, 12 m up
            x = load(os.path.join(HERE, "clips", key + ".wav"), "aecho=0.8:0.5:60:0.25,highpass=f=150", norm=False)
        x = x * (10 ** (-16 / 20) / max(1e-6, float(np.sqrt(np.mean(x ** 2)))))   # same loudness for every line
        put(b, x, a, 1.0, {"arian": 0.15, "leader": -0.15}.get(who, 0.0), fade=0.02)
        i, j = int((a - 0.15) * SR), int((a + len(x) / SR + 0.15) * SR)
        duck[max(0, i):j] = 10 ** (-13 / 20)
    duck = np.convolve(duck, np.ones(4800) / 4800, mode="same").astype(np.float32)
    return b, duck


def write(path, data):
    data = data / max(1e-6, np.abs(data).max()) * 0.89
    pcm = (np.clip(data, -1, 1) * 32767).astype(np.int16)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                    "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), path], input=pcm.tobytes(), check=True)
    print(path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fxb = effects()
    write(os.path.join(OUT, "sfx.wav"), fxb)
    vo, duck = voices()
    fxd = fxb * duck[:, None]

    def db(x):
        return 20 * np.log10(max(1e-9, float(np.sqrt(np.mean(x ** 2)))))
    g, worst = 0.6, 99.0
    for a, e, _, _, _ in LINES:
        i, j = int(a * SR), int(e * SR)
        worst = min(worst, db(vo[i:j]) - db(fxd[i:j] * g))
    if worst < 12.0:
        g *= 10 ** ((worst - 12.0) / 20)
    print(f"effects gain {g:.3f}; worst speech-over-effects {worst:.1f} dB -> {worst - 20 * np.log10(g / 0.6):.1f} dB")
    write(os.path.join(OUT, "voice.wav"), vo + fxd * g)
