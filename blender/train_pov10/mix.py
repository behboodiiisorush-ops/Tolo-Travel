"""Sound of «واگن آخر ۱۰ — رادیو»: the user's recorded lines (when they arrive) + ElevenLabs effects (el/fx_*.mp3).
    python3 mix.py  ->  out/sfx.wav (effects only), out/voice.wav (voices + effects, when voices/clips exist)
Event times come from events.json, written by scene.py."""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, END, CARD_SECONDS, KEY_OF  # noqa: E402
EL, OUT = os.path.join(HERE, "el"), os.path.join(HERE, "out")
SR = 48000
N = int((END + CARD_SECONDS) * SR)
S = json.load(open(os.path.join(HERE, "events.json")))


def at(k, i=0):
    return KEY_OF[k][i]


def load(path, af=None, norm=True):
    flt = "aformat=channel_layouts=mono" + ("," + af if af else "")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", flt, "-ac", "1", "-ar", str(SR), "-f", "f32le",
                          "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    return x / max(1e-6, np.abs(x).max()) if norm else x


def fx(name, af=None):
    return load(os.path.join(EL, f"fx_{name}.mp3"), af)


def cut(x, a, b):
    return x[int(a * SR):int(b * SR)].copy()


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
    sb, sc, sd, se = S["shots"]
    bed(b, fx("river"), 0.0, total - 0.3, 0.35)
    put(b, fx("boat_push"), sb + 0.6 - 0.77, 0.75, fade=0.05)                       # pushed off the far ramp
    row = fx("rowing")
    bed(b, row, sb + 1.0, sc + 1.6, 0.5)
    put(b, fx("boat_bump"), S["boat_bump"] - 0.21, 0.85, fade=0.01)                # bow onto the near ramp
    put(b, fx("steps"), S["step_out"], 0.6, fade=0.1)
    dj = fx("door_jam")
    put(b, dj, S["door"][0] + 0.6, 0.8, 0.2, length=S["door"][1] - S["door"][0] - 0.5, fade=0.1)
    put(b, fx("door_open"), S["door"][1] - 0.23, 0.95, 0.2, fade=0.01)
    sh = fx("shadows")
    put(b, sh, S["figs"], 0.75, -0.3, fade=0.4)
    hb = fx("heartbeat")
    bed(b, hb, S["figs"] + 0.5, sd + 4.0, 0.3)
    put(b, fx("run"), S["run"] + 0.8, 0.8, fade=0.05)
    put(b, sh, sd + 0.2, 0.45, 0.0, fade=0.6)                                        # left behind at the water
    put(b, fx("boat_push"), S["push"] - 0.4, 0.6, fade=0.05)
    bed(b, row, S["push"] + 0.8, total - 1.0, 0.5)
    fade = np.ones(N, np.float32)
    nf = int(1.5 * SR)
    fade[-nf:] = np.linspace(1, 0, nf)
    return b * fade[:, None]


def voices():
    b = np.zeros((N, 2), np.float32)
    duck = np.ones(N, np.float32)
    for key, who, _ in LINES:
        a = at(key)
        x = load(os.path.join(HERE, "voices", "clips", key + ".wav"), norm=False)
        put(b, x, a, 1.0, {"Rahim": 0.1, "Lena": -0.1}.get(who, 0.0), fade=0.02)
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
    if not os.path.isdir(os.path.join(HERE, "voices", "clips")):
        sys.exit("no voices yet: out/sfx.wav only")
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
