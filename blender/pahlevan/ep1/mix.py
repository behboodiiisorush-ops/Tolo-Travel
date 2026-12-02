"""Sound of «پهلوان‌ها ۱»: voice clips + ElevenLabs effects (el/fx_*.mp3).
    python3 mix.py  ->  out/sfx.wav (effects only), out/voice.wav (voices + effects)
Event times use the same formulas as scene.py."""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, END, CARD_SECONDS, KEY_OF  # noqa: E402
EL, OUT = os.path.join(HERE, "el"), os.path.join(HERE, "out")
SR = 48000
N = int((END + CARD_SECONDS) * SR)


def at(k, i=0):
    return KEY_OF[k][i]


CUT_B, CUT_C = at("shahrokh3") - 2.0, at("bahram3") - 2.0
OIL0, OIL1 = at("shahrokh3") - 1.5, at("jafar2", 1)
SAND0, SAND1 = at("jafar4", 1) + 0.3, at("jafar4", 1) + 1.9
T_GRAB, T_LIFT, T_THROW, T_SPLASH = SAND1 + 0.4, SAND1 + 1.1, SAND1 + 1.9, SAND1 + 2.65
T_SLIP0, T_FALL = CUT_C + 1.6, at("bahram3", 1) - 0.3
T_THROWSACK0 = at("jafar4") + 0.9


def load(path, af=None, norm=True):
    flt = "aformat=channel_layouts=mono" + ("," + af if af else "")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", flt, "-ac", "1", "-ar", str(SR), "-f", "f32le",
                          "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    return x / max(1e-6, np.abs(x).max()) if norm else x


def fx(name, af=None):
    return load(os.path.join(EL, f"fx_{name}.mp3"), af)


def put(buf, x, t, gain=1.0, pan=0.0, length=None, fade=0.05):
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
    total = END + CARD_SECONDS
    # A: morning at the spring
    bed(b, fx("amb_village"), 0, CUT_B, 0.35)
    bed(b, fx("spring_water"), 0, CUT_B, 0.3)
    put(b, fx("drink_water"), 0.8, 0.45, 0.1)
    put(b, fx("drink_water"), 6.5, 0.3, 0.1)
    put(b, fx("steps_dirt"), 2.6, 0.45, -0.3, length=1.9, fade=0.2)
    put(b, fx("nail_tree"), 4.45, 0.8, -0.2, fade=0.02)
    put(b, fx("steps_dirt"), at("bahram1") - 0.3, 0.5, 0.0, length=1.9, fade=0.2)
    put(b, fx("steps_dirt"), at("sadegh1") - 1.6, 0.35, 0.2, length=2.8, fade=0.3)
    # B: night at the pit
    bed(b, fx("amb_night"), CUT_B, CUT_C, 0.4)
    put(b, fx("steps_dirt"), CUT_B, 0.3, 0.0, length=OIL1 - CUT_B - 0.4, fade=0.4)
    put(b, fx("oil_pour"), OIL0, 0.6, 0.0, length=OIL1 - OIL0 - 0.6, fade=0.4)
    put(b, fx("oil_pour"), OIL0 + 7.5, 0.5, 0.0, length=max(0.5, OIL1 - OIL0 - 8.1), fade=0.4)
    # C: match day
    bed(b, fx("amb_village"), CUT_C, total, 0.25)
    bed(b, fx("drum_match"), CUT_C, T_SPLASH, 0.35)
    bed(b, fx("spring_water"), T_SPLASH, total, 0.25)
    put(b, fx("steps_dirt"), CUT_C, 0.4, 0.0, length=1.4, fade=0.2)
    put(b, fx("slip"), T_SLIP0, 0.8, -0.1, length=T_FALL - T_SLIP0 + 0.1, fade=0.1)
    put(b, fx("butt_fall"), T_FALL + 0.08, 0.95, -0.1, fade=0.01)
    put(b, fx("slip"), at("shahrokh4") + 1.2, 0.5, -0.1, length=1.0, fade=0.1)
    put(b, fx("sack_throw"), T_THROWSACK0, 0.75, -0.2, fade=0.02)
    put(b, fx("sand_pour"), SAND0, 0.7, 0.0, length=SAND1 - SAND0, fade=0.2)
    put(b, fx("lift_effort"), T_GRAB, 0.7, 0.0, fade=0.05)
    put(b, fx("throw_whoosh"), T_THROW, 0.85, 0.0, fade=0.02)
    put(b, fx("big_splash"), T_SPLASH - 0.05, 1.0, 0.0, fade=0.02)
    put(b, fx("wet_slosh"), T_SPLASH + 1.5, 0.5, 0.0, length=at("sadegh2", 1) - T_SPLASH - 1.5, fade=0.5)
    put(b, fx("steps_dirt"), at("shahrokh5") - 1.0, 0.3, -0.2, length=3.0, fade=0.3)
    put(b, fx("wet_slosh"), at("bahram5", 1) - 1.3, 0.6, 0.0, length=2.0, fade=0.3)
    fade = np.ones(N, np.float32)
    nf = int(0.8 * SR)
    fade[-nf:] = np.linspace(1, 0, nf)
    return b * fade[:, None]


def voices():
    b = np.zeros((N, 2), np.float32)
    duck = np.ones(N, np.float32)
    for key, who, _ in LINES:
        a = at(key)
        x = load(os.path.join(HERE, "clips", key + ".wav"), norm=False)
        put(b, x, a, 1.0, 0.0, fade=0.02)
        i, j = int((a - 0.15) * SR), int((a + len(x) / SR + 0.15) * SR)
        duck[max(0, i):j] = 10 ** (-13 / 20)                 # effects -13 dB under every line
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
    for key, _, _ in LINES:
        i, j = int(at(key) * SR), int(at(key, 1) * SR)
        worst = min(worst, db(vo[i:j]) - db(fxd[i:j] * g))
    if worst < 12.0:
        g *= 10 ** ((worst - 12.0) / 20)
    print(f"effects gain {g:.3f}; worst speech-over-effects {worst:.1f} dB -> {worst - 20 * np.log10(g / 0.6):.1f} dB")
    write(os.path.join(OUT, "voice.wav"), vo + fxd * g)
