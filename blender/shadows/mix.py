"""Sound of «سایه‌ها»: ElevenLabs voices (clips/, eleven_v3 fa) + ElevenLabs effects (fx/), placed on the film's events.
    python3 mix.py  ->  out/sfx.wav (effects only), out/voice.wav (voices + effects, effects ducked -13 dB under lines)"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines import LINES, END  # noqa: E402
FX, OUT = os.path.join(HERE, "fx"), os.path.join(HERE, "out")
SR = 48000
CARD = 5.0
N = int((END + CARD) * SR)
EV = json.load(open(os.path.join(OUT, "events.json")))
BLACK = EV["black"]


def load(path, af=None, norm=True):
    flt = "aformat=channel_layouts=mono" + ("," + af if af else "")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", flt, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    return x / max(1e-6, np.abs(x).max()) if norm else x


def fx(name, af=None):
    return load(os.path.join(FX, name + ".mp3"), af)


def peak(x, last=False):
    env = np.convolve(np.abs(x), np.ones(480) / 480, mode="same")
    if last:
        return np.where(env > 0.6 * env.max())[0][-1] / SR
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
    put(buf, x, t - peak(x, last), gain, pan, fade=0.005)


def bed(buf, x, t0, t1, gain, pan=0.0, fade=1.5, ramp=None):
    n, cf = int((t1 - t0) * SR), int(1.0 * SR)
    if n <= 0:
        return
    out = np.zeros(n + len(x), np.float32)
    i = 0
    while i < n:
        s = x.copy()
        s[:cf] *= np.linspace(0, 1, cf)
        s[-cf:] *= np.linspace(1, 0, cf)
        out[i:i + len(s)] += s
        i += len(x) - cf
    out = out[:n]
    if ramp:
        out *= np.linspace(ramp[0], ramp[1], n).astype(np.float32)
    put(buf, out, t0, gain, pan, fade=fade)


def effects():
    b = np.zeros((N, 2), np.float32)
    bed(b, fx("amb"), 0.0, END + CARD, 0.45)                               # the empty yard at dusk
    bed(b, fx("breath"), 0.2, BLACK, 0.3, fade=0.8)                         # my breathing, always there
    bed(b, fx("breath"), EV["up"] - 0.4, EV["fall"] + 4.5, 0.45, fade=0.6)  # out of breath after pulling her up
    bed(b, fx("shadows"), 6.8, 29.7, 0.75, fade=1.0, ramp=(0.25, 1.0))      # the whispers come closer
    bed(b, fx("shuffle"), 7.2, 21.0, 0.45, fade=1.5, ramp=(0.3, 1.0))
    put(b, fx("child_run"), EV["run1"], 0.55, 0.1, length=1.2, fade=0.15)
    put(b, fx("child_run"), EV["run2"], 0.6, 0.1, length=2.3, fade=0.2)
    put(b, fx("rope_throw"), EV["throw"] - 0.25, 0.9, 0.05, fade=0.05)
    bed(b, fx("rope_creak"), EV["throw"] + 2.0, EV["rope_top"] + 0.6, 0.6, fade=0.3)
    hit_at(b, fx("grab"), EV["grab"], 1.0, -0.05)
    hit_at(b, fx("fall_roof"), EV["fall"], 1.0)
    bed(b, fx("rope_creak"), 35.6, BLACK, 0.7, fade=0.4, ramp=(0.4, 1.0))  # the rope moves again...
    bed(b, fx("shadows"), 37.8, BLACK, 0.5, fade=0.8, ramp=(0.2, 1.0))
    hit_at(b, fx("drone_hit"), BLACK, 1.0, last=False)                    # the drone rises into the hit at the cut
    env = np.ones(N, np.float32)                                          # dead silence after the cut, the card is quiet
    i0 = int((BLACK + 0.9) * SR)
    env[i0:] = 0.25
    return b * env[:, None]


def voices():
    b = np.zeros((N, 2), np.float32)
    duck = np.ones(N, np.float32)
    for a, e, who, _, key in LINES:
        x = load(os.path.join(HERE, "clips", key + ".wav"), norm=False)
        if who == "lena" and a < 20.0:                      # down in the yard: a little distance
            x = load(os.path.join(HERE, "clips", key + ".wav"), "aecho=0.8:0.4:40:0.15", norm=False)
        x = x * (10 ** (-16 / 20) / max(1e-6, float(np.sqrt(np.mean(x ** 2)))))
        put(b, x, a, 1.0, {"lena": 0.1}.get(who, 0.0), fade=0.02)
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
